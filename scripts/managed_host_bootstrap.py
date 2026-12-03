"""Operator-attended, non-serving Runner-MCP first-host stage.

This local-only script is NOT an MCP tool, a host enrollment credential or
remote execution authority. It deliberately cannot activate a service.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import re
import stat
import subprocess
import sys
import tarfile
import tempfile
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

_SCHEMA = "runner-mcp/local-host-bootstrap/v1"
_MANIFEST_FIELDS = frozenset({
    "schema_version", "asset_id", "runner_subject", "machine_id_sha256",
    "source_commit", "installer_sha256",
})
_HEX40 = re.compile(r"[0-9a-f]{40}\Z")
_HEX64 = re.compile(r"[0-9a-f]{64}\Z")
_ASSET = re.compile(r"AF-(?:HOST|VM)-[0-9]{4}\Z")
_SUBJECT = re.compile(r"runner:[a-z0-9][a-z0-9._:-]{0,119}\Z")
_ORIGINS = frozenset({
    "https://github.com/Blacksp1d3r/runner-mcp.git",
    "git@github.com:Blacksp1d3r/runner-mcp.git",
})
_STAGE_SCHEMA = "runner-mcp/local-host-stage-result/v1"


class LocalBootstrapError(RuntimeError):
    """A categorical local-only preflight or stage refusal."""


@dataclass(frozen=True, slots=True)
class HostManifest:
    asset_id: str
    runner_subject: str
    machine_id_sha256: str
    source_commit: str
    installer_sha256: str

    @classmethod
    def load(cls, path: Path) -> HostManifest:
        if not isinstance(path, Path) or not path.is_absolute():
            raise LocalBootstrapError("manifest_path_invalid")
        _reject_symlink_ancestors(path)
        try:
            metadata = path.lstat()
            if (not stat.S_ISREG(metadata.st_mode) or
                    metadata.st_uid != os.geteuid() or
                    metadata.st_mode & 0o077 or
                    not 0 < metadata.st_size <= 4096):
                raise LocalBootstrapError("manifest_custody_invalid")
            raw = path.read_bytes()
            if len(raw) > 4096:
                raise LocalBootstrapError("manifest_custody_invalid")
            value = json.loads(raw)
        except (OSError, ValueError, UnicodeError) as exc:
            raise LocalBootstrapError("manifest_unavailable_or_invalid") from exc
        if not isinstance(value, dict) or frozenset(value) != _MANIFEST_FIELDS:
            raise LocalBootstrapError("manifest_shape_invalid")
        if value["schema_version"] != _SCHEMA:
            raise LocalBootstrapError("manifest_schema_invalid")
        for key, expression in (
            ("asset_id", _ASSET), ("runner_subject", _SUBJECT),
            ("machine_id_sha256", _HEX64), ("source_commit", _HEX40),
            ("installer_sha256", _HEX64),
        ):
            if type(value[key]) is not str or expression.fullmatch(value[key]) is None:
                raise LocalBootstrapError("manifest_field_invalid")
        return cls(**{key: value[key] for key in _MANIFEST_FIELDS if key != "schema_version"})


@dataclass(frozen=True, slots=True)
class LocalStagePlan:
    digest: str
    source_commit: str
    runner_subject: str
    asset_id: str
    stage_root: Path

    def public_dict(self) -> dict[str, str | bool]:
        return {
            "schema_version": "runner-mcp/local-host-stage-plan/v1",
            "asset_id": self.asset_id,
            "runner_subject": self.runner_subject,
            "source_commit": self.source_commit,
            "plan_sha256": self.digest,
            "stage_only": True,
            "service_activation": False,
            "relay_enrollment": False,
            "original_client_ack": False,
        }


def _reject_symlink_ancestors(path: Path) -> None:
    if not path.is_absolute():
        raise LocalBootstrapError("path_not_absolute")
    current = Path(path.anchor)
    for part in path.parts[1:]:
        current = current / part
        if current.is_symlink():
            raise LocalBootstrapError("symlink_path_denied")


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def host_identity_digest(*, machine_id_file: Path = Path("/etc/machine-id")) -> str:
    """A LOCAL fingerprint, never upload or treat as independent attestation."""
    try:
        raw = machine_id_file.read_text(encoding="ascii").strip()
    except (OSError, UnicodeError) as exc:
        raise LocalBootstrapError("machine_identity_unavailable") from exc
    if re.fullmatch(r"[0-9a-f]{32}", raw) is None or raw == "0" * 32:
        raise LocalBootstrapError("machine_identity_invalid")
    return _sha256(raw.encode("ascii"))


def _git(source: Path, *args: str) -> str:
    env = {
        "PATH": "/usr/bin:/bin", "HOME": "/",
        "LC_ALL": "C", "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_TERMINAL_PROMPT": "0",
        "GIT_OPTIONAL_LOCKS": "0",
    }
    try:
        proc = subprocess.run(
            ["/usr/bin/git", "-C", str(source), *args],
            env=env, cwd="/", stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            text=True, timeout=10, check=False,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        raise LocalBootstrapError("source_git_unavailable") from exc
    if proc.returncode != 0 or len(proc.stdout) > 8192:
        raise LocalBootstrapError("source_git_invalid")
    return proc.stdout.strip()


def _verify_source(source_root: Path, manifest: HostManifest) -> None:
    if not source_root.is_absolute():
        raise LocalBootstrapError("source_path_invalid")
    _reject_symlink_ancestors(source_root)
    try:
        source = source_root.resolve(strict=True)
        if not source.is_dir():
            raise LocalBootstrapError("source_path_invalid")
        installer = source / "install.sh"
        _reject_symlink_ancestors(installer)
        raw = installer.read_bytes()
    except OSError as exc:
        raise LocalBootstrapError("installer_unavailable") from exc
    if not 0 < len(raw) <= 64 * 1024 or _sha256(raw) != manifest.installer_sha256:
        raise LocalBootstrapError("installer_digest_mismatch")
    if _git(source, "rev-parse", "--show-toplevel") != str(source):
        raise LocalBootstrapError("source_checkout_mismatch")
    if _git(source, "rev-parse", "--verify", "HEAD") != manifest.source_commit:
        raise LocalBootstrapError("source_revision_mismatch")
    if _git(source, "remote", "get-url", "origin") not in _ORIGINS:
        raise LocalBootstrapError("source_origin_unapproved")
    if _git(source, "status", "--porcelain", "--untracked-files=all", "--ignored=matching"):
        raise LocalBootstrapError("source_dirty")



def _pinned_build_copy(source: Path, destination: Path, commit: str) -> Path:
    """Extract only the pinned Git tree into an isolated, private build location.

    pip/setuptools can create build/ and *.egg-info. They MUST NOT mutate the
    original checkout because the final immutable-source gate checks it again.
    No floating branch, shell, symlink extraction or arbitrary destination.
    """
    build = destination / "build-source"
    _reject_symlink_ancestors(build)
    build.mkdir(mode=0o700)
    env = {
        "PATH": "/usr/bin:/bin", "HOME": "/", "LC_ALL": "C",
        "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null",
        "GIT_TERMINAL_PROMPT": "0", "GIT_OPTIONAL_LOCKS": "0",
    }
    try:
        proc = subprocess.run(
            ["/usr/bin/git", "-C", str(source), "archive", "--format=tar", commit],
            env=env, cwd="/", stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            timeout=35, check=False,
        )
        if proc.returncode != 0 or not 0 < len(proc.stdout) <= 96 * 1024 * 1024:
            raise LocalBootstrapError("stage_source_archive_unavailable")
        with tarfile.open(fileobj=io.BytesIO(proc.stdout), mode="r:") as archive:
            count = 0
            total_bytes = 0
            for member in archive:
                count += 1
                if count > 4000:
                    raise LocalBootstrapError("stage_source_archive_unsafe")
                parts = PurePosixPath(member.name).parts
                if (not parts or member.name.startswith("/") or
                        any(part in ("", ".", "..") for part in parts)):
                    raise LocalBootstrapError("stage_source_archive_unsafe")
                target = build.joinpath(*parts)
                _reject_symlink_ancestors(target.parent)
                if member.isdir():
                    target.mkdir(parents=True, exist_ok=True, mode=0o700)
                elif member.isfile():
                    if member.size < 0 or member.size > 48 * 1024 * 1024:
                        raise LocalBootstrapError("stage_source_archive_unsafe")
                    total_bytes += member.size
                    if total_bytes > 96 * 1024 * 1024:
                        raise LocalBootstrapError("stage_source_archive_unsafe")
                    target.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
                    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
                    if hasattr(os, "O_NOFOLLOW"):
                        flags |= os.O_NOFOLLOW
                    data = archive.extractfile(member)
                    if data is None:
                        raise LocalBootstrapError("stage_source_archive_unsafe")
                    fd = os.open(target, flags, 0o600)
                    with os.fdopen(fd, "wb") as stream, data:
                        remaining = member.size
                        while remaining:
                            piece = data.read(min(65536, remaining))
                            if not piece:
                                raise LocalBootstrapError("stage_source_archive_unsafe")
                            stream.write(piece)
                            remaining -= len(piece)
                else:
                    # No symlink, device, FIFO or hard-link inside the stage.
                    raise LocalBootstrapError("stage_source_archive_unsafe")
            if not count:
                raise LocalBootstrapError("stage_source_archive_unsafe")
    except LocalBootstrapError:
        raise
    except (OSError, subprocess.SubprocessError, tarfile.TarError, ValueError) as exc:
        raise LocalBootstrapError("stage_source_archive_unavailable") from exc
    return build


def _offline_wheelhouse_sha256(directory: Path) -> str:
    """Read-only admission of one owner-private, bounded local wheel set.

    The digest binds the caller's plan to the exact wheel names and bytes,
    not to mutable ambient pip configuration or any network package index.
    """
    if not directory.is_absolute():
        raise LocalBootstrapError("offline_wheelhouse_path_invalid")
    _reject_symlink_ancestors(directory)
    try:
        root = directory.lstat()
        if (not stat.S_ISDIR(root.st_mode) or root.st_uid != os.geteuid()
                or root.st_mode & 0o077):
            raise LocalBootstrapError("offline_wheelhouse_custody_invalid")
        names_and_hashes: list[tuple[str, int, str]] = []
        total = 0
        for entry in sorted(directory.iterdir()):
            if len(names_and_hashes) >= 128:
                raise LocalBootstrapError("offline_wheelhouse_limit_exceeded")
            metadata = entry.lstat()
            if (not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.+-]*\.whl", entry.name)
                    or not stat.S_ISREG(metadata.st_mode)
                    or metadata.st_uid != os.geteuid()
                    or metadata.st_mode & 0o077 or metadata.st_nlink != 1):
                raise LocalBootstrapError("offline_wheelhouse_custody_invalid")
            if not 0 < metadata.st_size <= 128 * 1024 * 1024:
                raise LocalBootstrapError("offline_wheelhouse_size_invalid")
            total += metadata.st_size
            if total > 512 * 1024 * 1024:
                raise LocalBootstrapError("offline_wheelhouse_limit_exceeded")
            digest = hashlib.sha256()
            flags = os.O_RDONLY
            if hasattr(os, "O_NOFOLLOW"):
                flags |= os.O_NOFOLLOW
            fd = os.open(entry, flags)
            with os.fdopen(fd, "rb") as stream:
                opened = os.fstat(stream.fileno())
                if (not stat.S_ISREG(opened.st_mode)
                        or opened.st_ino != metadata.st_ino
                        or opened.st_dev != metadata.st_dev
                        or opened.st_size != metadata.st_size):
                    raise LocalBootstrapError("offline_wheelhouse_changed")
                for chunk in iter(lambda: stream.read(65536), b""):
                    digest.update(chunk)
            names_and_hashes.append((entry.name, metadata.st_size, digest.hexdigest()))
        if not names_and_hashes:
            raise LocalBootstrapError("offline_wheelhouse_empty")
        return _sha256(
            json.dumps(names_and_hashes, separators=(",", ":")).encode("ascii")
        )
    except LocalBootstrapError:
        raise
    except (OSError, ValueError) as exc:
        raise LocalBootstrapError("offline_wheelhouse_unavailable") from exc



def _pinned_pip_bootstrap_wheel(directory: Path | None, expected_sha256: str | None) -> Path | None:
    """Admit exactly one private pip wheel; the plan binds its exact bytes.

    This is an optional bootstrap *dependency*, never a package-index lookup.
    Version and filename are not a trust root: independently approved SHA-256
    is mandatory, in addition to the complete wheelhouse plan hash.
    """
    if expected_sha256 is None:
        return None
    if (type(expected_sha256) is not str
            or _HEX64.fullmatch(expected_sha256) is None
            or not isinstance(directory, Path)):
        raise LocalBootstrapError("pip_bootstrap_pin_invalid")
    _offline_wheelhouse_sha256(directory)
    candidates = []
    for entry in directory.iterdir():
        version = re.fullmatch(
            r"pip-([0-9]+)\.([0-9]+)(?:\.([0-9]+))?-py3-none-any\.whl",
            entry.name,
        )
        if version is not None:
            candidates.append((entry, version))
    if len(candidates) != 1:
        raise LocalBootstrapError("pip_bootstrap_wheel_ambiguous")
    wheel, version = candidates[0]
    if (int(version[1]), int(version[2])) < (23, 2):
        raise LocalBootstrapError("pip_bootstrap_version_unsupported")
    try:
        metadata = wheel.lstat()
        if (not stat.S_ISREG(metadata.st_mode) or metadata.st_uid != os.geteuid()
                or metadata.st_mode & 0o077 or metadata.st_nlink != 1
                or not 0 < metadata.st_size <= 128 * 1024 * 1024):
            raise LocalBootstrapError("pip_bootstrap_custody_invalid")
        flags = os.O_RDONLY
        if hasattr(os, "O_NOFOLLOW"):
            flags |= os.O_NOFOLLOW
        fd = os.open(wheel, flags)
        with os.fdopen(fd, "rb") as stream:
            opened = os.fstat(stream.fileno())
            if ((opened.st_dev, opened.st_ino, opened.st_size, opened.st_mtime_ns)
                    != (metadata.st_dev, metadata.st_ino, metadata.st_size,
                        metadata.st_mtime_ns)):
                raise LocalBootstrapError("pip_bootstrap_wheel_changed")
            digest = hashlib.sha256()
            for chunk in iter(lambda: stream.read(65536), b""):
                digest.update(chunk)
            final = os.fstat(stream.fileno())
            if (final.st_size, final.st_mtime_ns) != (
                opened.st_size, opened.st_mtime_ns
            ):
                raise LocalBootstrapError("pip_bootstrap_wheel_changed")
        if digest.hexdigest() != expected_sha256:
            raise LocalBootstrapError("pip_bootstrap_digest_mismatch")
    except LocalBootstrapError:
        raise
    except OSError as exc:
        raise LocalBootstrapError("pip_bootstrap_wheel_unavailable") from exc
    return wheel


def plan_local_stage(
    manifest_path: Path, source_root: Path, *,
    home: Path | None = None, machine_digest: str | None = None,
    wheelhouse: Path | None = None,
    pip_bootstrap_sha256: str | None = None,
) -> LocalStagePlan:
    if sys.version_info < (3, 12) or sys.platform != "linux":
        raise LocalBootstrapError("runtime_unsupported")
    if os.geteuid() == 0:
        raise LocalBootstrapError("root_operator_denied")
    manifest = HostManifest.load(manifest_path)
    observed = machine_digest if machine_digest is not None else host_identity_digest()
    if observed != manifest.machine_id_sha256:
        raise LocalBootstrapError("wrong_physical_host")
    _verify_source(source_root, manifest)
    local_home = Path.home() if home is None else home
    if not local_home.is_absolute():
        raise LocalBootstrapError("home_invalid")
    stage_root = (
        local_home / ".local" / "share" / "runner-mcp-bootstrap" /
        manifest.source_commit
    )
    _reject_symlink_ancestors(stage_root)
    if stage_root.exists() or stage_root.is_symlink():
        raise LocalBootstrapError("stage_already_present")
    canonical = {
        "schema_version": _SCHEMA, "asset_id": manifest.asset_id,
        "runner_subject": manifest.runner_subject,
        "machine_id_sha256": manifest.machine_id_sha256,
        "source_commit": manifest.source_commit,
        "installer_sha256": manifest.installer_sha256,
        "stage_only": True,
    }
    if wheelhouse is not None:
        canonical["offline_wheelhouse_sha256"] = _offline_wheelhouse_sha256(wheelhouse)
    if pip_bootstrap_sha256 is not None:
        _pinned_pip_bootstrap_wheel(wheelhouse, pip_bootstrap_sha256)
        canonical["pip_bootstrap_sha256"] = pip_bootstrap_sha256
    digest = _sha256(json.dumps(canonical, sort_keys=True, separators=(",", ":")).encode())
    return LocalStagePlan(
        digest=digest, source_commit=manifest.source_commit,
        runner_subject=manifest.runner_subject, asset_id=manifest.asset_id,
        stage_root=stage_root,
    )



def _preflight_real_venv_pip(pip_bootstrap_wheel: Path | None = None) -> None:
    """Prove that actual isolated venv creation and pip >=23.2 work.

    venv --help alone is insufficient on Ubuntu without python3.12-venv.
    An explicitly pinned pip wheel may bootstrap a --without-pip venv.
    Temporary probe is entirely separate from the immutable stage prefix.
    """
    env = {
        "PATH": "/usr/bin:/bin", "HOME": str(Path.home()),
        "LANG": "C.UTF-8", "PYTHONDONTWRITEBYTECODE": "1",
        "PIP_DISABLE_PIP_VERSION_CHECK": "1", "PIP_NO_INPUT": "1",
        "PIP_NO_CACHE_DIR": "1",
    }
    try:
        with tempfile.TemporaryDirectory(prefix="runner-mcp-venv-preflight-") as temp:
            venv = Path(temp) / "venv"
            created = subprocess.run(
                ["/usr/bin/python3", "-m", "venv",
                 *(["--copies", "--without-pip"] if pip_bootstrap_wheel else []),
                 str(venv)],
                cwd="/", env=env, stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                timeout=90, check=False,
            )
            if created.returncode != 0:
                raise LocalBootstrapError("venv_creation_unavailable")
            if pip_bootstrap_wheel is not None:
                # Run pip only from the verified wheel into this temporary venv;
                # no APT, ensurepip, global pip or package-index fallback.
                wheel_env = dict(env, PYTHONPATH=str(pip_bootstrap_wheel),
                                 PIP_NO_INDEX="1", PIP_CONFIG_FILE="/dev/null")
                bootstrapped = subprocess.run(
                    [str(venv / "bin/python"), "-B", "-m", "pip",
                     "install", "--no-index", "--no-deps",
                     str(pip_bootstrap_wheel)],
                    cwd="/", env=wheel_env, stdin=subprocess.DEVNULL,
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                    timeout=90, check=False,
                )
                if bootstrapped.returncode != 0:
                    raise LocalBootstrapError("pip_wheel_bootstrap_unavailable")
            checked = subprocess.run(
                [str(venv / "bin/python"), "-B", "-m", "pip", "--version"],
                cwd="/", env=env, stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                timeout=25, check=False,
            )
            if checked.returncode != 0 or len(checked.stdout) > 512:
                raise LocalBootstrapError("venv_pip_unavailable")
            match = re.match(rb"pip ([0-9]+)\.([0-9]+)(?:\.[0-9]+)? ", checked.stdout)
            if match is None:
                raise LocalBootstrapError("venv_pip_unverified")
            major, minor = int(match[1]), int(match[2])
            if (major, minor) < (23, 2):
                raise LocalBootstrapError("venv_pip_too_old")
    except LocalBootstrapError:
        raise
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        raise LocalBootstrapError("venv_prerequisite_probe_unavailable") from exc


def _stage_onboarding_advisory(
    executable: Path, *, home: Path, environment: dict[str, str],
    source_commit: str, runner: Callable[..., subprocess.CompletedProcess[bytes]],
) -> dict[str, object]:
    """Reuse the staged CLI's existing read-only configuration check.

    This optional closeout is local guidance, not an authorization receipt.
    It must never alter the canonical v1 stage marker or run setup itself.
    """
    import pwd

    uid = os.geteuid()
    try:
        owner = pwd.getpwuid(uid).pw_name
    except (KeyError, OSError):
        owner = None
    advisory: dict[str, object] = {
        "operator_uid": uid,
        "operator_user": owner,
        "stage_source_commit": source_commit,
        "base_config_scope": "default_owner_home",
        "base_config": "UNKNOWN",
        "relay_configuration": "UNKNOWN",
        "next_action": "REVIEW_EXISTING_CONFIGURATION",
        "setup_performed": False,
        "activation_authorized": False,
        "original_client_ack": False,
    }
    # Never substitute the default directory for a user's explicit config.
    # Do not echo or open the supplied path here.
    if os.environ.get("RUNNER_MCP_CONFIG_DIR", "").strip():
        advisory["base_config_scope"] = "explicit_override_not_inspected"
        return advisory

    probe_environment = dict(environment, HOME=str(home))
    try:
        result = runner(
            [str(executable), "--config-dir", str(home / ".config" / "runner-mcp"),
             "agent-bus", "status"],
            cwd="/", env=probe_environment, stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            timeout=15, check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return advisory
    # Accept only the exact existing CLI outputs, never forward raw text.
    # A failed or older CLI, partial/unsafe config or unfamiliar output remains
    # UNKNOWN, not permission to overwrite or initialize anything.
    if result.returncode != 0 or type(result.stdout) is not bytes:
        return advisory
    if result.stdout == (
        b"base_config_not_initialized\n"
        b"Next: run runner-mcp setup locally with an approved real project.\n"
    ):
        advisory.update(
            base_config="NOT_INITIALIZED",
            relay_configuration="NOT_CONFIGURED",
            next_action="OWNER_LOCAL_SETUP_WITH_APPROVED_REAL_PROJECT",
        )
    elif result.stdout in (b"not configured\n", b"configured\n"):
        advisory.update(
            base_config="INITIALIZED",
            relay_configuration=(
                "CONFIGURED" if result.stdout == b"configured\n" else "NOT_CONFIGURED"
            ),
            next_action="REVIEW_EXISTING_CONFIGURATION",
        )
    return advisory


def stage_local_runner_mcp(
    manifest_path: Path, source_root: Path, *, accept_digest: str,
    home: Path | None = None, machine_digest: str | None = None,
    runner: Callable[..., subprocess.CompletedProcess[bytes]] = subprocess.run,
    wheelhouse: Path | None = None,
    pip_bootstrap_sha256: str | None = None,
    with_onboarding_status: bool = False,
) -> dict[str, object]:
    """Stage via the EXISTING installer; no service or control-plane activation."""
    if type(accept_digest) is not str or _HEX64.fullmatch(accept_digest) is None:
        raise LocalBootstrapError("explicit_plan_confirmation_required")
    plan = plan_local_stage(
        manifest_path, source_root, home=home, machine_digest=machine_digest,
        wheelhouse=wheelhouse, pip_bootstrap_sha256=pip_bootstrap_sha256,
    )
    bootstrap_wheel = _pinned_pip_bootstrap_wheel(wheelhouse, pip_bootstrap_sha256)
    expected_wheelhouse_sha256 = (
        _offline_wheelhouse_sha256(wheelhouse) if wheelhouse is not None else None
    )
    initial_manifest = HostManifest.load(manifest_path)
    if plan.digest != accept_digest:
        raise LocalBootstrapError("plan_confirmation_mismatch")

    # No stage directories or launcher mutations before a REAL venv/pip probe.
    if bootstrap_wheel is None:
        _preflight_real_venv_pip()
    else:
        _preflight_real_venv_pip(bootstrap_wheel)
    stage_root = plan.stage_root
    parent = stage_root.parent
    parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    _reject_symlink_ancestors(parent)
    if parent.stat().st_uid != os.geteuid() or parent.stat().st_mode & 0o077:
        raise LocalBootstrapError("stage_parent_custody_invalid")
    try:
        stage_root.mkdir(mode=0o700)
        (stage_root / "bin").mkdir(mode=0o700)
    except FileExistsError as exc:
        raise LocalBootstrapError("stage_already_present") from exc
    except OSError as exc:
        raise LocalBootstrapError("stage_creation_failed") from exc

    # Nothing from the caller's environment can redirect installer/runtime
    # paths, Python imports, Git credential helpers, or shell startup.
    environment = {
        "PATH": "/usr/bin:/bin", "HOME": str(Path.home()),
        "LANG": "C.UTF-8", "PYTHONDONTWRITEBYTECODE": "1",
        "RUNNER_MCP_INSTALL_ROOT": str(stage_root / "runtime"),
        "RUNNER_MCP_BIN_DIR": str(stage_root / "bin"),
        "RUNNER_MCP_PYTHON": "/usr/bin/python3",
        "PIP_DISABLE_PIP_VERSION_CHECK": "1",
        "PIP_NO_INPUT": "1",
        "PIP_NO_CACHE_DIR": "1",
    }
    if wheelhouse is not None:
        # The EXISTING install.sh uses pip; no new installer or network route.
        # Ambient pip configuration is excluded even for this local option.
        environment["PIP_NO_INDEX"] = "1"
        environment["PIP_FIND_LINKS"] = str(wheelhouse)
        environment["PIP_CONFIG_FILE"] = "/dev/null"
    if bootstrap_wheel is not None:
        # Only the existing installer receives this already-plan-pinned wheel.
        environment["RUNNER_MCP_PIP_BOOTSTRAP_WHEEL"] = str(bootstrap_wheel)
        environment["RUNNER_MCP_PIP_BOOTSTRAP_SHA256"] = pip_bootstrap_sha256
    try:
        build_source = _pinned_build_copy(source_root, stage_root, plan.source_commit)
        if bootstrap_wheel is not None:
            _pinned_pip_bootstrap_wheel(wheelhouse, pip_bootstrap_sha256)
        result = runner(
            ["/usr/bin/bash", str(build_source / "install.sh")],
            cwd=str(build_source), env=environment,
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL, timeout=1300, check=False,
        )
        if result.returncode != 0:
            raise LocalBootstrapError("existing_installer_failed")
        executable = stage_root / "runtime" / "venv" / "bin" / "runner-mcp"
        launcher = stage_root / "bin" / "runner-mcp"
        python = stage_root / "runtime" / "venv" / "bin" / "python"
        if not executable.is_file() or not os.access(executable, os.X_OK):
            raise LocalBootstrapError("stage_executable_missing")
        if not launcher.is_symlink() or launcher.resolve(strict=True) != executable:
            raise LocalBootstrapError("stage_launcher_mismatch")
        for args in ([str(python), "-m", "pip", "check"], [str(executable), "--help"]):
            checked = runner(
                args, cwd="/", env=environment, stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                timeout=40, check=False,
            )
            if checked.returncode != 0:
                raise LocalBootstrapError("stage_runtime_check_failed")
        # This is a second TOCTOU fence. The source can never be promoted
        # after any observed checkout mutation during staging.
        current_manifest = HostManifest.load(manifest_path)
        if current_manifest != initial_manifest:
            raise LocalBootstrapError("manifest_changed_during_stage")
        if wheelhouse is not None and (
            _offline_wheelhouse_sha256(wheelhouse) != expected_wheelhouse_sha256
        ):
            raise LocalBootstrapError("offline_wheelhouse_changed")
        if bootstrap_wheel is not None:
            _pinned_pip_bootstrap_wheel(wheelhouse, pip_bootstrap_sha256)
        _verify_source(source_root, current_manifest)
        if (machine_digest if machine_digest is not None else host_identity_digest()) != (
            current_manifest.machine_id_sha256
        ):
            raise LocalBootstrapError("host_identity_changed")
        state = {
            "schema_version": _STAGE_SCHEMA, "plan_sha256": plan.digest,
            "source_commit": plan.source_commit,
            "asset_id": plan.asset_id, "runner_subject": plan.runner_subject,
            "stage_complete": True, "service_activation": False,
            "relay_enrollment": False, "original_client_ack": False,
        }
        marker = stage_root / "stage-result.json"
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
        if hasattr(os, "O_NOFOLLOW"):
            flags |= os.O_NOFOLLOW
        fd = os.open(marker, flags, 0o600)
        try:
            with os.fdopen(fd, "wb") as stream:
                stream.write(json.dumps(state, sort_keys=True).encode() + b"\n")
                stream.flush()
                os.fsync(stream.fileno())
        except BaseException:
            marker.unlink(missing_ok=True)
            raise
        if with_onboarding_status:
            # Only after the existing immutable success marker is persisted.
            # A config observation is advisory and is not part of stage custody.
            return {
                "schema_version": "runner-mcp/local-host-stage-closeout/v1",
                "stage_result": state,
                "onboarding": _stage_onboarding_advisory(
                    executable,
                    home=Path.home() if home is None else home,
                    environment=environment,
                    source_commit=plan.source_commit,
                    runner=runner,
                ),
            }
        return state
    except LocalBootstrapError:
        # Do not remove or retry an incomplete stage; retain it for diagnosis.
        raise
    except (OSError, subprocess.SubprocessError) as exc:
        raise LocalBootstrapError("stage_execution_unavailable") from exc



def _stage_entry_kind(path: Path) -> str:
    """Inspect only lstat metadata; never follow a partial install's links."""
    try:
        mode = path.lstat().st_mode
    except FileNotFoundError:
        return "absent"
    except OSError as exc:
        raise LocalBootstrapError("stage_diagnosis_unavailable") from exc
    if stat.S_ISLNK(mode):
        return "symlink"
    if stat.S_ISDIR(mode):
        return "directory"
    if stat.S_ISREG(mode):
        return "regular"
    return "other"


def diagnose_failed_stage(
    manifest_path: Path, *,
    home: Path | None = None, machine_digest: str | None = None,
) -> dict[str, object]:
    """Read metadata only. Existing stage is NEVER run, modified or retried.

    Can be invoked from a *new* clean source checkout because it diagnoses
    the original manifest-pinned revision rather than staging this revision.
    It does not prove that an optional venv pip package is importable.
    """
    if sys.platform != "linux" or sys.version_info < (3, 12):
        raise LocalBootstrapError("runtime_unsupported")
    if os.geteuid() == 0:
        raise LocalBootstrapError("root_operator_denied")
    manifest = HostManifest.load(manifest_path)
    actual = machine_digest if machine_digest is not None else host_identity_digest()
    if manifest.machine_id_sha256 != actual:
        raise LocalBootstrapError("wrong_physical_host")
    local_home = Path.home() if home is None else home
    if not local_home.is_absolute():
        raise LocalBootstrapError("home_invalid")
    root = (
        local_home / ".local" / "share" / "runner-mcp-bootstrap" /
        manifest.source_commit
    )
    _reject_symlink_ancestors(root)
    if _stage_entry_kind(root) != "directory":
        raise LocalBootstrapError("failed_stage_not_found")
    try:
        metadata = root.lstat()
    except OSError as exc:
        raise LocalBootstrapError("stage_diagnosis_unavailable") from exc
    if metadata.st_uid != os.geteuid() or metadata.st_mode & 0o077:
        raise LocalBootstrapError("stage_custody_invalid")

    # Verify all directory components before inspecting a nested child.
    # No symlinks are followed, including symlinked site-packages.
    for relative in (
        "runtime", "runtime/venv", "runtime/venv/bin",
        "runtime/venv/lib",
        f"runtime/venv/lib/python{sys.version_info.major}.{sys.version_info.minor}",
        f"runtime/venv/lib/python{sys.version_info.major}.{sys.version_info.minor}/site-packages",
        f"runtime/venv/lib/python{sys.version_info.major}.{sys.version_info.minor}/site-packages/pip",
        "bin",
    ):
        part = root / relative
        kind = _stage_entry_kind(part)
        if kind not in ("directory", "absent"):
            raise LocalBootstrapError("stage_layout_unsafe")
        if kind == "directory":
            try:
                owner = part.lstat().st_uid
            except OSError as exc:
                raise LocalBootstrapError("stage_diagnosis_unavailable") from exc
            if owner != os.geteuid():
                raise LocalBootstrapError("stage_custody_invalid")
    site = f"runtime/venv/lib/python{sys.version_info.major}.{sys.version_info.minor}/site-packages"
    marker_kind = _stage_entry_kind(root / "stage-result.json")
    return {
        "schema_version": "runner-mcp/local-stage-diagnosis/v1",
        "state": (
            "marker_present_unverified" if marker_kind == "regular"
            else "failed_or_incomplete"
        ),
        "source_commit": manifest.source_commit,
        "venv_python_kind": _stage_entry_kind(root / "runtime/venv/bin/python"),
        "venv_pip_file_kind": _stage_entry_kind(root / site / "pip/__init__.py"),
        "runner_cli_kind": _stage_entry_kind(root / "runtime/venv/bin/runner-mcp"),
        "launcher_kind": _stage_entry_kind(root / "bin/runner-mcp"),
        "stage_marker_kind": marker_kind,
        "installer_error_cause": "undetermined",
        "diagnostic_method": "filesystem_metadata_only",
        "mutation_authorized": False,
        "service_activation_verified": False,
        "relay_enrollment_verified": False,
        "original_client_ack_verified": False,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Operator-local, non-serving Runner-MCP stage")
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("identity", help="Display LOCAL machine identity SHA-256 only")
    for name in ("plan", "stage", "diagnose"):
        command = sub.add_parser(name)
        command.add_argument("--manifest", type=Path, required=True)
        if name != "diagnose":
            command.add_argument("--source", type=Path, required=True)
            command.add_argument("--wheelhouse", type=Path)
            command.add_argument(
                "--pip-bootstrap-sha256",
                help="Opt-in offline ensurepip-free venv, approved pip wheel SHA-256",
            )
        if name == "stage":
            command.add_argument("--accept-plan", required=True)
            command.add_argument(
                "--with-onboarding-status", action="store_true",
                help="Include local read-only setup guidance in a separate closeout envelope",
            )
    args = parser.parse_args(argv)
    try:
        if args.action == "identity":
            print(json.dumps({"machine_id_sha256": host_identity_digest()}))
        elif args.action == "plan":
            plan = plan_local_stage(
                args.manifest, args.source, wheelhouse=args.wheelhouse,
                pip_bootstrap_sha256=args.pip_bootstrap_sha256,
            )
            print(json.dumps(plan.public_dict(), sort_keys=True))
        elif args.action == "diagnose":
            print(json.dumps(diagnose_failed_stage(args.manifest), sort_keys=True))
        else:
            state = stage_local_runner_mcp(
                args.manifest, args.source, accept_digest=args.accept_plan,
                wheelhouse=args.wheelhouse,
                pip_bootstrap_sha256=args.pip_bootstrap_sha256,
                with_onboarding_status=args.with_onboarding_status,
            )
            print(json.dumps(state, sort_keys=True))
        return 0
    except LocalBootstrapError as exc:
        print(json.dumps({"state": "BLOCKED", "reason_code": str(exc)}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
