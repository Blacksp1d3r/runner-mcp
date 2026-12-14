"""B1: installer-owned, per-release local provenance for the running Runner-MCP.

This proves a LOCAL, CURRENT serving process/wheel relationship, not an
independent host, signer, fleet authority, authorization or rollback. The
original F35/A7 owner attestation remains a separate optional stronger gate.
Nothing is inferred from historical self-update metadata or Git HEAD.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import stat
import sys
import zipfile
from dataclasses import dataclass
from importlib.metadata import distributions, version
from pathlib import Path

from .active_build_provenance import (
    _current_python_imports_are_installed,
    _installed_files_predate_process,
    _loaded_code_matches_installed_sources,
    _process_generation,
    _wheel_record_matches,
)
from .offline_installed_record_preflight import offline_installed_record_preflight
from .serving_process_readonly import observe_current_process_modules

SCHEMA = "runner-mcp/release-manifest/v1"
_COMMIT = re.compile(r"[a-f0-9]{40}\Z")
_SHA = re.compile(r"[a-f0-9]{64}\Z")
_WHEEL = re.compile(r"aifordable_runner_mcp-[A-Za-z0-9_.-]+\.whl\Z")
_MAX_MANIFEST = 4096
_MAX_WHEEL = 100 * 1024 * 1024
_MAX_RECORD = 1024 * 1024


class LocalReleaseManifestError(ValueError):
    """The installer cannot publish a valid local release manifest."""


@dataclass(frozen=True)
class LocalReleaseProof:
    source_revision: str
    artifact_digest: str
    record_sha256: str
    build_version: str
    manifest_sha256: str
    serving_epoch: str
    selected_loaded_code_sha256: str


def _safe_regular(path: Path) -> bool:
    info = path.lstat()
    return (
        stat.S_ISREG(info.st_mode) and info.st_nlink == 1
        and not info.st_mode & (stat.S_IWGRP | stat.S_IWOTH)
    )


def _safe_release(release_root: Path, commit: str) -> bool:
    if (
        not isinstance(release_root, Path) or not release_root.is_absolute()
        or not isinstance(commit, str) or _COMMIT.fullmatch(commit) is None
        or release_root.name != commit
    ):
        return False
    try:
        # Do not silently follow a managed release alias or replace an old slot.
        return (
            release_root.resolve(strict=True) == release_root
            and release_root.is_dir() and not release_root.is_symlink()
            and not release_root.stat().st_mode & (stat.S_IWGRP | stat.S_IWOTH)
        )
    except OSError:
        return False


def _installed_release_root(executable: Path, package: Path) -> Path | None:
    """Bind the interpreter's lexical venv path to this very package import."""
    try:
        if (
            not executable.is_absolute() or not executable.is_file()
            or executable.parent.name != "bin"
            or executable.parent.parent.name != "venv"
        ):
            return None
        release = executable.parents[2]
        parts = package.relative_to(release).parts
        if (
            len(parts) != 5 or parts[0] != "venv"
            or parts[1] != "lib" or not parts[2].startswith("python")
            or parts[3:] != ("site-packages", "runner_mcp")
            or package.resolve(strict=True) != package
            or not _safe_release(release, release.name)
        ):
            return None
        return release
    except (OSError, ValueError):
        return None


def _target_installed_version(package: Path) -> str | None:
    """Read the TARGET venv metadata, never the older installer process version."""
    try:
        site = package.parent
        if (
            package.name != "runner_mcp" or not package.is_dir()
            or site.name != "site-packages" or site.is_symlink()
        ):
            return None
        matches = [
            dist for dist in distributions(path=[str(site)])
            if str(dist.metadata.get("Name", "")).lower().replace("_", "-")
            == "aifordable-runner-mcp"
        ]
        if len(matches) != 1:
            return None
        candidate = matches[0].version
        if type(candidate) is not str or re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", candidate) is None:
            return None
        metadata = site / f"aifordable_runner_mcp-{candidate}.dist-info" / "METADATA"
        if not _safe_regular(metadata) or metadata.stat().st_size > 64 * 1024:
            return None
        return candidate
    except (OSError, RuntimeError, TypeError, ValueError, LookupError, AttributeError):
        return None


def _wheel_record_digest(wheel: Path) -> str | None:
    try:
        if not _safe_regular(wheel) or not 100 <= wheel.stat().st_size <= _MAX_WHEEL:
            return None
        with zipfile.ZipFile(wheel) as archive:
            records = [name for name in archive.namelist()
                       if name.endswith(".dist-info/RECORD")]
            if len(records) != 1 or archive.getinfo(records[0]).file_size > _MAX_RECORD:
                return None
            return hashlib.sha256(archive.read(records[0])).hexdigest()
    except (OSError, KeyError, ValueError, zipfile.BadZipFile, zipfile.LargeZipFile):
        return None


def _decode_manifest(raw: bytes) -> dict[str, str] | None:
    if not raw or len(raw) > _MAX_MANIFEST:
        return None
    try:
        def unique(pairs: list[tuple[str, object]]) -> dict[str, object]:
            result: dict[str, object] = {}
            for key, value in pairs:
                if key in result:
                    raise ValueError("duplicate key")
                result[key] = value
            return result
        data = json.loads(raw, object_pairs_hook=unique)
        if (
            type(data) is not dict
            or set(data) != {
                "schema", "project", "commit", "version",
                "wheel_sha256", "record_sha256",
            }
            or data["schema"] != SCHEMA or data["project"] != "runner-mcp"
            or type(data["commit"]) is not str
            or _COMMIT.fullmatch(data["commit"]) is None
            or type(data["wheel_sha256"]) is not str
            or _SHA.fullmatch(data["wheel_sha256"]) is None
            or type(data["record_sha256"]) is not str
            or _SHA.fullmatch(data["record_sha256"]) is None
            or type(data["version"]) is not str
            or not 1 <= len(data["version"]) <= 64
            or not data["version"].isascii()
        ):
            return None
        return data
    except (UnicodeError, ValueError, TypeError):
        return None


def _release_material(
    release_root: Path, installed_package: Path, expected_version: str,
) -> tuple[dict[str, str], Path, str] | None:
    """Return matched disk evidence only; never assert live code from disk."""
    try:
        manifest = release_root / "release-manifest.json"
        if not _safe_regular(manifest) or manifest.stat().st_size > _MAX_MANIFEST:
            return None
        raw = manifest.read_bytes()
        data = _decode_manifest(raw)
        if (
            data is None or not _safe_release(release_root, data["commit"])
            or data["version"] != expected_version
            or _target_installed_version(installed_package) != expected_version
        ):
            return None
        wheel_dir = release_root / "wheels"
        if wheel_dir.is_symlink() or not wheel_dir.is_dir():
            return None
        candidates = list(wheel_dir.iterdir())
        if (
            len(candidates) != 1
            or _WHEEL.fullmatch(candidates[0].name) is None
            or not _safe_regular(candidates[0])
            or candidates[0].stat().st_size > _MAX_WHEEL
        ):
            return None
        wheel = candidates[0]
        if (
            hashlib.sha256(wheel.read_bytes()).hexdigest() != data["wheel_sha256"]
            or _wheel_record_digest(wheel) != data["record_sha256"]
            or not _wheel_record_matches(wheel, data["wheel_sha256"])
            or offline_installed_record_preflight(
                wheel, installed_package, data["wheel_sha256"],
            ).get("state") != "offline_installed_record_match"
        ):
            return None
        return data, wheel, hashlib.sha256(raw).hexdigest()
    except (OSError, ValueError, TypeError, KeyError):
        return None


def observe_local_serving_release(
    *, loaded_version: str, serving_epoch: str,
    executable: Path | None = None, installed_package: Path | None = None,
) -> LocalReleaseProof | None:
    """Fail closed on stale imports, in-place pip, malformed manifest or wheel."""
    try:
        if (
            type(loaded_version) is not str
            or type(serving_epoch) is not str
            or re.fullmatch(r"[a-f0-9]{32}", serving_epoch) is None
        ):
            return None
        package = installed_package if installed_package is not None else Path(__file__).parent
        exe = executable if executable is not None else Path(sys.executable)
        release = _installed_release_root(exe, package)
        if release is None or version("aifordable-runner-mcp") != loaded_version:
            return None
        generation = _process_generation()
        if generation is None:
            return None
        started = generation[1]
        disk = _release_material(release, package, loaded_version)
        if disk is None:
            return None
        data, _wheel, manifest_digest = disk
        # A manifest installed while this process was already serving does not
        # authenticate an older imported generation: restart before reporting.
        if (release / "release-manifest.json").stat().st_ctime_ns > started:
            return None
        if not _installed_files_predate_process(package, started):
            return None
        modules = sys.modules
        if not _current_python_imports_are_installed(package, modules):
            return None
        if not _loaded_code_matches_installed_sources(package, modules):
            return None
        observation = observe_current_process_modules(
            imported_version=loaded_version,
            installed_distribution_version=loaded_version,
            modules=modules,
        )
        digest = observation.get("loadedCodeObjectDigest")
        if (
            observation.get("loadedCodeObservationComplete") is not True
            or observation.get("moduleRosterComplete") is not True
            or observation.get("loadedVersionMatchesInstalled") is not True
            or type(digest) is not str or _SHA.fullmatch(digest) is None
        ):
            return None
        # The kernel's /proc start-ticks are a stable process-generation
        # identity. The separately sampled wall/CLOCK_BOOTTIME-derived
        # nanosecond lower bound can differ between reads even for SAME PID.
        # An exact equality of that estimate wrongly denies live .249.
        current_generation = _process_generation()
        if (
            current_generation is None
            or current_generation[0] != generation[0]
            or _release_material(release, package, loaded_version) != disk
            or not _loaded_code_matches_installed_sources(package, modules)
            or observe_current_process_modules(
                imported_version=loaded_version,
                installed_distribution_version=loaded_version,
                modules=modules,
            ) != observation
        ):
            return None
        return LocalReleaseProof(
            source_revision=data["commit"],
            artifact_digest=data["wheel_sha256"],
            record_sha256=data["record_sha256"],
            build_version=loaded_version,
            manifest_sha256=manifest_digest,
            serving_epoch=serving_epoch,
            selected_loaded_code_sha256=digest,
        )
    except (OSError, RuntimeError, TypeError, ValueError, LookupError, AttributeError):
        return None


def publish_release_manifest(
    *, release_root: Path, source_revision: str, wheel: Path,
    installed_package: Path, expected_wheel_sha256: str,
) -> str:
    """Installer-only handoff: publish once, never overwrite an old manifest.

    Caller must obtain the wheel SHA from independently trusted CI/installer
    custody. This does not install code, activate a service or grant approval.
    """
    if not _safe_release(release_root, source_revision):
        raise LocalReleaseManifestError("release directory does not match commit")
    package = installed_package
    executable = release_root / "venv" / "bin" / "python"
    if _installed_release_root(executable, package) != release_root:
        raise LocalReleaseManifestError("installed release layout mismatch")
    if type(expected_wheel_sha256) is not str or _SHA.fullmatch(expected_wheel_sha256) is None:
        raise LocalReleaseManifestError("installer wheel pin missing")
    if not isinstance(wheel, Path) or not wheel.is_absolute() or wheel.is_symlink():
        raise LocalReleaseManifestError("installer wheel invalid")
    try:
        if not _safe_regular(wheel) or wheel.stat().st_size > _MAX_WHEEL:
            raise LocalReleaseManifestError("installer wheel invalid")
        raw_wheel = wheel.read_bytes()
        if hashlib.sha256(raw_wheel).hexdigest() != expected_wheel_sha256:
            raise LocalReleaseManifestError("installer wheel SHA mismatch")
        if not _wheel_record_matches(wheel, expected_wheel_sha256):
            raise LocalReleaseManifestError("installer wheel RECORD invalid")
        record_sha = _wheel_record_digest(wheel)
        if record_sha is None:
            raise LocalReleaseManifestError("installer RECORD unavailable")
        if offline_installed_record_preflight(
            wheel, package, expected_wheel_sha256,
        ).get("state") != "offline_installed_record_match":
            raise LocalReleaseManifestError("installed RECORD mismatch")
        installed_version = _target_installed_version(installed_package)
        if installed_version is None:
            raise LocalReleaseManifestError("target installed version unavailable")
        payload = {
            "schema": SCHEMA, "project": "runner-mcp",
            "commit": source_revision, "version": installed_version,
            "wheel_sha256": expected_wheel_sha256,
            "record_sha256": record_sha,
        }
        raw = (json.dumps(payload, sort_keys=True, separators=(",", ":")) + "\n").encode()
        wheel_dir = release_root / "wheels"
        wheel_dir.mkdir(mode=0o700, exist_ok=True)
        if wheel_dir.is_symlink() or len(list(wheel_dir.iterdir())) != 0:
            raise LocalReleaseManifestError("release wheel custody already occupied")
        if _WHEEL.fullmatch(wheel.name) is None:
            raise LocalReleaseManifestError("wheel filename invalid")
        destination = wheel_dir / wheel.name
        # The release is not yet activated. Exclusive creates never overwrite
        # preexisting artifact or manifest bytes; an interrupted install denies.
        with destination.open("xb") as stream:
            stream.write(raw_wheel)
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(destination, 0o600)
        if _release_material(release_root, package, installed_version) is not None:
            raise LocalReleaseManifestError("manifest already present")
        manifest = release_root / "release-manifest.json"
        with manifest.open("xb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(manifest, 0o600)
        directory_fd = os.open(release_root, os.O_RDONLY)
        try:
            os.fsync(directory_fd)
        finally:
            os.close(directory_fd)
        if _release_material(release_root, package, installed_version) is None:
            raise LocalReleaseManifestError("release manifest readback failed")
        return hashlib.sha256(raw).hexdigest()
    except LocalReleaseManifestError:
        raise
    except (OSError, ValueError, TypeError, zipfile.BadZipFile) as exc:
        raise LocalReleaseManifestError("release manifest publish failed") from exc
