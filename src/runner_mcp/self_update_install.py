from __future__ import annotations

import fcntl
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from .artifact_custody import ArtifactCustodyError, ContentAddressedArtifactCustody
from .artifact_receipt_capture import (
    WheelReceiptCaptureError,
    capture_candidate_wheel_receipt,
)
from .artifact_receipt_preflight import offline_artifact_receipt_preflight
from .offline_installed_record_preflight import offline_installed_record_preflight
from .self_update_candidate_admission import SealedTarget

_COMMIT_RE = re.compile(r"^[0-9a-f]{40}$")
_JOB_ID_RE = re.compile(r"^[0-9a-f]{32}$")
_SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
_WHEEL_LABELS = {"baseline", "target"}
_TRANSACTION_FILENAME = "self-update-install-transaction.json"


def _wheel_failure_category(
    completed: subprocess.CompletedProcess[str],
) -> str:
    """Map private pip output to one bounded, non-sensitive category."""

    output = "\n".join(
        part
        for part in (completed.stdout, completed.stderr)
        if isinstance(part, str)
    ).casefold()

    if "no module named pip" in output:
        return "pip_unavailable"
    if any(
        marker in output
        for marker in (
            "no module named 'setuptools'",
            'no module named "setuptools"',
            "cannot import 'setuptools.build_meta'",
            'cannot import "setuptools.build_meta"',
            "backendunavailable",
        )
    ):
        return "build_backend_unavailable"
    if any(
        marker in output
        for marker in (
            "invalid command 'bdist_wheel'",
            'invalid command "bdist_wheel"',
            "setuptools is too old",
            "requires setuptools>=",
            "unsupported metadata version",
        )
    ):
        return "build_tooling_incompatible"
    if "permission denied" in output:
        return "permission_denied"
    if "no space left on device" in output or "disk quota exceeded" in output:
        return "storage_exhausted"
    if any(
        marker in output
        for marker in (
            "invalid pyproject.toml",
            "pyproject.toml configuration error",
            "configuration error:",
        )
    ):
        return "invalid_project_metadata"
    return "unknown"


class PackageInstallError(RuntimeError):
    """Safe package-install failure without private path or process output."""

@contextmanager
def _exclusive_install_transaction_lock(path: Path) -> Iterator[None]:
    """Serialiseer BEGIN/CLEAR van de BESTAANDE recoverytransactie op deze host.

    Linux flock houdt dezelfde owner-private lock vast tot na de daadwerkelijke
    bestandswijziging; een crash geeft de kernel-lock automatisch vrij. Het
    lockbestand blijft bestaan, zodat twee processen nooit verschillende
    lock-inodes krijgen door verwijderen en opnieuw creëren. Onveilige eigenaar,
    alias, permissies of ontbrekende flock => weigeren zonder transactionele
    fallback. Geen nieuwe updater, scheduler, relay of herstelregister.
    """
    lock = path.with_name(path.name + ".lock")
    flags = os.O_RDWR | os.O_CREAT
    if not hasattr(os, "O_NOFOLLOW"):
        raise PackageInstallError("Self-update install transaction locking is unsupported")
    flags |= os.O_NOFOLLOW
    if hasattr(os, "O_CLOEXEC"):
        flags |= os.O_CLOEXEC
    try:
        fd = os.open(lock, flags, 0o600)
    except OSError as exc:
        raise PackageInstallError("Self-update install transaction lock is unavailable") from exc

    try:
        opened = os.fstat(fd)
        name = lock.lstat()
        if (
            not stat.S_ISREG(opened.st_mode)
            or opened.st_uid != os.geteuid()
            or stat.S_IMODE(opened.st_mode) != 0o600
            or opened.st_nlink != 1
            or (opened.st_dev, opened.st_ino) != (name.st_dev, name.st_ino)
        ):
            raise PackageInstallError("Self-update install transaction lock is unsafe")
        # Niet blokkeren op een vastgelopen buurproces: onbeschikbare lock
        # betekent gecontroleerd STOP, niet 'dan maar zonder lock'.
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        name = lock.lstat()
        if (opened.st_dev, opened.st_ino) != (name.st_dev, name.st_ino):
            raise PackageInstallError("Self-update install transaction lock changed")
    except OSError as exc:
        os.close(fd)
        raise PackageInstallError("Self-update install transaction lock is unavailable") from exc
    except BaseException:
        os.close(fd)
        raise

    try:
        yield
    finally:
        # Sluiten geeft de kernel-lock óók vrij na een abrupt procesverlies.
        # Het lockbestand zelf wordt bewust NOOIT verwijderd.
        os.close(fd)



def _read_transaction_path(path: Path) -> dict[str, Any] | None:
    if path.is_symlink():
        raise PackageInstallError("Self-update install transaction is unsafe")
    if not path.exists():
        return None
    if not path.is_file():
        raise PackageInstallError("Self-update install transaction is unsafe")
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise PackageInstallError("Self-update install transaction is invalid") from exc
    original_keys = {"job_id", "target_commit", "baseline_commit", "rollback_capable"}
    if not isinstance(raw, dict) or set(raw) not in (
        original_keys, original_keys | {"baseline_wheel_sha256"}
    ):
        raise PackageInstallError("Self-update install transaction is invalid")
    job_id = raw.get("job_id")
    target_commit = raw.get("target_commit")
    baseline_commit = raw.get("baseline_commit")
    rollback_capable = raw.get("rollback_capable")
    if not isinstance(job_id, str) or not _JOB_ID_RE.fullmatch(job_id):
        raise PackageInstallError("Self-update install transaction is invalid")
    if not isinstance(target_commit, str) or not _COMMIT_RE.fullmatch(target_commit):
        raise PackageInstallError("Self-update install transaction is invalid")
    if baseline_commit is not None and (
        not isinstance(baseline_commit, str)
        or not _COMMIT_RE.fullmatch(baseline_commit)
    ):
        raise PackageInstallError("Self-update install transaction is invalid")
    if not isinstance(rollback_capable, bool):
        raise PackageInstallError("Self-update install transaction is invalid")
    if rollback_capable != (baseline_commit is not None):
        raise PackageInstallError("Self-update install transaction is invalid")
    if "baseline_wheel_sha256" in raw:
        digest = raw["baseline_wheel_sha256"]
        if (
            baseline_commit is None
            or type(digest) is not str
            or _SHA256_RE.fullmatch(digest) is None
        ):
            raise PackageInstallError("Self-update install transaction is invalid")
    return raw


def install_recovery_state(config_dir: Path) -> str:
    path = config_dir.expanduser() / _TRANSACTION_FILENAME
    try:
        transaction = _read_transaction_path(path)
    except PackageInstallError:
        return "invalid"
    return "pending" if transaction is not None else "clear"


@dataclass(frozen=True)
class OriginalCommittedActivation:
    """Fixed authorized owner result, NOT a user-supplied attestation.

    The injected owner reader MUST have independently authenticated all
    original SQL/A6/A7 receipts and served process on the same campaign.
    This record only binds that decision to the exact local transaction.
    """

    job_id: str
    target_commit: str
    baseline_commit: str
    baseline_wheel_sha256: str
    sql_terminal_digest: str
    original_requester_ack_digest: str
    remote_a6_digest: str
    a7_committed_digest: str
    serving_generation_digest: str
    owner_epoch: str
    # Original AF585 F35 API-only result / ACK / after-ACK GET correlation.
    # These are mandatory owner-verified fields, never an MCP/public assertion.
    f35_plan_digest: str
    f35_request_id: str
    f35_result_digest: str
    f35_result_version: int
    f35_ack_request_id: str
    f35_ack_result_digest: str
    f35_ack_result_version: int
    f35_post_ack_request_id: str
    f35_post_ack_result_digest: str
    f35_post_ack_result_version: int
    f35_post_ack_requester_acknowledged: bool
    f35_operation: str
    f35_requested_by_subject: str
    f35_requested_by_auth_strength: str
    f35_terminal_state: str
    f35_result_code: str
    f35_post_ack_terminal_state: str
    f35_post_ack_result_code: str
    sql_terminal_state: str
    requester_ack_state: str
    a7_state: str


def _validate_committed_activation(proof: OriginalCommittedActivation) -> None:
    if type(proof) is not OriginalCommittedActivation:
        raise PackageInstallError("Original A7 committed owner receipt unavailable")
    raw = asdict(proof)
    f35_non_string = frozenset({
        "f35_result_version", "f35_ack_result_version",
        "f35_post_ack_result_version", "f35_post_ack_requester_acknowledged",
    })
    expected_f35_request_id = (
        "f35:api:" + proof.f35_plan_digest[:32]
        if type(proof.f35_plan_digest) is str else None
    )
    if (
        any(
            type(value) is not str
            for key, value in raw.items() if key not in f35_non_string
        )
        or type(proof.f35_post_ack_requester_acknowledged) is not bool
        or proof.f35_post_ack_requester_acknowledged is not True
        or any(
            type(raw[key]) is not int or raw[key] < 1
            for key in (
                "f35_result_version", "f35_ack_result_version",
                "f35_post_ack_result_version",
            )
        )
        or any(
            _SHA256_RE.fullmatch(raw[key]) is None
            for key in (
                "f35_plan_digest", "f35_result_digest",
                "f35_ack_result_digest", "f35_post_ack_result_digest",
            )
        )
        or proof.f35_request_id != expected_f35_request_id
        or proof.f35_ack_request_id != expected_f35_request_id
        or proof.f35_post_ack_request_id != expected_f35_request_id
        or proof.f35_result_digest != proof.f35_ack_result_digest
        or proof.f35_result_digest != proof.f35_post_ack_result_digest
        or proof.f35_result_version != proof.f35_ack_result_version
        or proof.f35_result_version != proof.f35_post_ack_result_version
        or proof.f35_operation != "f35_api_only_mpn_serving"
        or proof.f35_requested_by_subject != "runner:control"
        or proof.f35_requested_by_auth_strength != "machine"
        or proof.f35_terminal_state != "completed"
        or proof.f35_result_code != "ok"
        or proof.f35_post_ack_terminal_state != "completed"
        or proof.f35_post_ack_result_code != "ok"
        or _JOB_ID_RE.fullmatch(proof.job_id) is None
        or _COMMIT_RE.fullmatch(proof.target_commit) is None
        or _COMMIT_RE.fullmatch(proof.baseline_commit) is None
        or any(
            _SHA256_RE.fullmatch(raw[field]) is None
            for field in (
                "baseline_wheel_sha256", "sql_terminal_digest",
                "original_requester_ack_digest", "remote_a6_digest",
                "a7_committed_digest", "serving_generation_digest",
            )
        )
        or proof.sql_terminal_state != "TERMINAL"
        or proof.requester_ack_state != "DURABLE"
        or proof.a7_state != "COMMITTED"
        or not 1 <= len(proof.owner_epoch) <= 128
        or any(
            not (char.isascii() and (char.isalnum() or char in "-_."))
            for char in proof.owner_epoch
        )
    ):
        raise PackageInstallError("Original A7 committed owner receipt invalid")


class SelfUpdatePackageInstaller:
    """Stage fixed local wheels and track fail-closed in-place installation."""

    def __init__(
        self,
        *,
        config_dir: Path,
        python_executable: Path,
        runner: Callable[..., subprocess.CompletedProcess[str]] = subprocess.run,
    ) -> None:
        executable = python_executable
        try:
            resolved_executable = executable.resolve(strict=True)
        except OSError as exc:
            raise PackageInstallError("Runner MCP Python runtime is unavailable") from exc
        if (
            not executable.is_absolute()
            or not resolved_executable.is_file()
            or not os.access(resolved_executable, os.X_OK)
        ):
            raise PackageInstallError("Runner MCP Python runtime is unavailable")
        self.python_executable = executable
        self._runner = runner

        root = config_dir / "self-update-install-artifacts"
        if root.is_symlink():
            raise PackageInstallError("Self-update install artifact storage is unsafe")
        try:
            root.mkdir(parents=True, exist_ok=True)
            if not root.is_dir():
                raise PackageInstallError(
                    "Self-update install artifact storage is unsafe"
                )
            os.chmod(root, 0o700)
            self.artifacts_root = root.resolve(strict=True)
        except OSError as exc:
            raise PackageInstallError(
                "Self-update install artifact storage is unavailable"
            ) from exc

        self.transaction_path = config_dir / _TRANSACTION_FILENAME

    @staticmethod
    def _environment() -> dict[str, str]:
        environment = {
            "PATH": "/usr/local/bin:/usr/bin:/bin",
            "LANG": "C.UTF-8",
            "LC_ALL": "C.UTF-8",
            "PIP_DISABLE_PIP_VERSION_CHECK": "1",
            "PIP_NO_INDEX": "1",
            "PIP_NO_INPUT": "1",
            "PYTHONNOUSERSITE": "1",
        }
        home = os.environ.get("HOME", "").strip()
        if home and Path(home).is_absolute():
            environment["HOME"] = home
        return environment

    def _job_root(self, job_id: str) -> Path:
        if not _JOB_ID_RE.fullmatch(job_id):
            raise PackageInstallError("Invalid self-update install job identifier")
        return self.artifacts_root / job_id

    def _preflight_packaging(self) -> None:
        checks = (
            (
                [
                    str(self.python_executable),
                    "-m",
                    "pip",
                    "--version",
                ],
                "pip_unavailable",
            ),
            (
                [
                    str(self.python_executable),
                    "-c",
                    "import setuptools.build_meta",
                ],
                "build_backend_unavailable",
            ),
        )
        for command, category in checks:
            try:
                completed = self._runner(
                    command,
                    cwd=str(self.artifacts_root),
                    env=self._environment(),
                    stdin=subprocess.DEVNULL,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    timeout=30,
                    check=False,
                    shell=False,
                )
            except (OSError, subprocess.SubprocessError) as exc:
                raise PackageInstallError(
                    f"Runner MCP wheel staging failed ({category})"
                ) from exc
            if completed.returncode != 0:
                raise PackageInstallError(
                    f"Runner MCP wheel staging failed ({category})"
                )

    def build_wheel(self, *, source_root: Path, job_id: str, label: str) -> Path:
        if label not in _WHEEL_LABELS:
            raise PackageInstallError("Invalid self-update wheel stage")
        if source_root.is_symlink():
            raise PackageInstallError("Self-update source is unsafe")
        try:
            source = source_root.resolve(strict=True)
        except OSError as exc:
            raise PackageInstallError("Self-update source is unavailable") from exc
        if not source.is_dir():
            raise PackageInstallError("Self-update source is unsafe")

        job_root = self._job_root(job_id)
        if job_root.is_symlink():
            raise PackageInstallError("Self-update install artifact storage is unsafe")

        self._preflight_packaging()

        try:
            job_root.mkdir(mode=0o700, parents=False, exist_ok=True)
            if not job_root.is_dir():
                raise PackageInstallError(
                    "Self-update install artifact storage is unsafe"
                )
            os.chmod(job_root, 0o700)
        except OSError as exc:
            raise PackageInstallError(
                "Self-update install artifact storage is unavailable"
            ) from exc

        destination = job_root / label
        if destination.is_symlink() or destination.exists():
            raise PackageInstallError("Self-update wheel stage already exists")
        try:
            destination.mkdir(mode=0o700)
        except OSError as exc:
            raise PackageInstallError("Self-update wheel stage is unavailable") from exc

        command = [
            str(self.python_executable),
            "-m",
            "pip",
            "wheel",
            "--no-input",
            "--disable-pip-version-check",
            "--no-deps",
            "--no-build-isolation",
            "--wheel-dir",
            str(destination),
            str(source),
        ]
        try:
            completed = self._runner(
                command,
                cwd=str(source),
                env=self._environment(),
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                timeout=300,
                check=False,
                shell=False,
            )
        except (OSError, subprocess.SubprocessError) as exc:
            raise PackageInstallError("Runner MCP wheel staging failed") from exc
        if completed.returncode != 0:
            category = _wheel_failure_category(completed)
            raise PackageInstallError(
                f"Runner MCP wheel staging failed ({category})"
            )

        try:
            wheels = [
                candidate
                for candidate in destination.iterdir()
                if candidate.suffix == ".whl"
            ]
        except OSError as exc:
            raise PackageInstallError("Runner MCP wheel stage is unavailable") from exc
        if len(wheels) != 1:
            raise PackageInstallError("Runner MCP wheel staging produced invalid output")
        wheel = wheels[0]
        if wheel.is_symlink() or not wheel.is_file():
            raise PackageInstallError("Runner MCP wheel staging produced unsafe output")
        try:
            os.chmod(wheel, 0o600)
            resolved = wheel.resolve(strict=True)
        except OSError as exc:
            raise PackageInstallError("Runner MCP wheel staging produced unsafe output") from exc
        if not resolved.is_relative_to(self.artifacts_root):
            raise PackageInstallError("Runner MCP wheel staging produced unsafe output")
        return resolved

    def stage_original_installed_baseline(
        self, *, wheel: Path, owner_digest: str, job_id: str,
    ) -> Path:
        """Copy the existing ORIGINAL-owner verified wheel, never rebuild OLD.

        The qualified active-build owner has already authenticated wheel,
        installed RECORD, loaded imports and the actual serving generation.
        Recheck the same original inode and SHA before/after copying to the
        existing job-scoped private wheel custody. No pip or native service
        effect is performed by this bounded staging method.
        """
        if (
            not isinstance(wheel, Path)
            or not wheel.is_absolute()
            or type(owner_digest) is not str
            or _SHA256_RE.fullmatch(owner_digest) is None
            or not re.fullmatch(r"[a-zA-Z0-9_.-]{1,180}\.whl", wheel.name)
            or not hasattr(os, "O_NOFOLLOW")
        ):
            raise PackageInstallError("Original serving baseline wheel invalid")
        try:
            original = wheel.lstat()
            if (
                not stat.S_ISREG(original.st_mode)
                or original.st_nlink != 1
                or original.st_uid not in (0, os.geteuid())
                or original.st_mode & (stat.S_IWGRP | stat.S_IWOTH)
                or not 0 < original.st_size <= 128 * 1024 * 1024
            ):
                raise PackageInstallError("Original serving baseline wheel unsafe")
            flags = os.O_RDONLY | os.O_NOFOLLOW
            if hasattr(os, "O_CLOEXEC"):
                flags |= os.O_CLOEXEC
            with os.fdopen(os.open(wheel, flags), "rb") as source:
                opened = os.fstat(source.fileno())
                generation = (
                    original.st_dev, original.st_ino, original.st_mode,
                    original.st_uid, original.st_nlink, original.st_size,
                    original.st_mtime_ns, original.st_ctime_ns,
                )
                def identity(info: os.stat_result) -> tuple[int, ...]:
                    return (
                        info.st_dev, info.st_ino, info.st_mode, info.st_uid,
                        info.st_nlink, info.st_size, info.st_mtime_ns,
                        info.st_ctime_ns,
                    )
                if identity(opened) != generation:
                    raise PackageInstallError("Original serving baseline wheel changed")
                if hashlib.file_digest(source, "sha256").hexdigest() != owner_digest:
                    raise PackageInstallError("Original serving baseline digest mismatch")
                source.seek(0)
                job_root = self._job_root(job_id)
                if job_root.is_symlink():
                    raise PackageInstallError("Original baseline job storage unsafe")
                job_root.mkdir(mode=0o700, parents=False, exist_ok=True)
                os.chmod(job_root, 0o700)
                destination_dir = job_root / "baseline"
                destination_dir.mkdir(mode=0o700)
                target = destination_dir / wheel.name
                write_flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
                if hasattr(os, "O_CLOEXEC"):
                    write_flags |= os.O_CLOEXEC
                with os.fdopen(os.open(target, write_flags, 0o600), "wb") as saved:
                    while True:
                        block = source.read(1024 * 1024)
                        if not block:
                            break
                        saved.write(block)
                    saved.flush()
                    os.fsync(saved.fileno())
                if (
                    identity(os.fstat(source.fileno())) != generation
                    or identity(wheel.lstat()) != generation
                    or self.staged_wheel_sha256(job_id=job_id, label="baseline")
                    != owner_digest
                ):
                    raise PackageInstallError("Original baseline staging changed")
                return self.staged_wheel(job_id=job_id, label="baseline")
        except OSError as exc:
            raise PackageInstallError("Original baseline wheel custody unavailable") from exc

    def staged_wheel(self, *, job_id: str, label: str) -> Path:
        if label not in _WHEEL_LABELS:
            raise PackageInstallError("Invalid self-update wheel stage")
        job_root = self._job_root(job_id)
        if job_root.is_symlink():
            raise PackageInstallError("Self-update install artifact storage is unsafe")
        destination = job_root / label
        if destination.is_symlink():
            raise PackageInstallError("Self-update wheel stage is unsafe")
        if not destination.exists() or not destination.is_dir():
            raise PackageInstallError("Self-update wheel stage is unavailable")
        try:
            wheels = [
                candidate
                for candidate in destination.iterdir()
                if candidate.suffix == ".whl"
            ]
        except OSError as exc:
            raise PackageInstallError("Self-update wheel stage is unavailable") from exc
        if len(wheels) != 1:
            raise PackageInstallError("Self-update wheel stage is invalid")
        wheel = wheels[0]
        if wheel.is_symlink() or not wheel.is_file():
            raise PackageInstallError("Self-update wheel stage is unsafe")
        try:
            resolved = wheel.resolve(strict=True)
        except OSError as exc:
            raise PackageInstallError("Self-update wheel stage is unavailable") from exc
        if not resolved.is_relative_to(self.artifacts_root):
            raise PackageInstallError("Self-update wheel stage is unsafe")
        return resolved

    def staged_wheel_sha256(self, *, job_id: str, label: str) -> str | None:
        """Seal one retained wheel inode; never attest loaded code or A7.

        Alle controles gebruiken exact dezelfde geopende inode. Ook rechten,
        eigenaar, linkaantal en wijzigingsgeneratie moeten voor en na het
        hashen gelijk blijven. Bij een padwissel of ontbrekende NOFOLLOW-steun
        levert deze lokale herstelcontrole geen goedkeurend digest op.
        """
        def generation(info: os.stat_result) -> tuple[int, ...]:
            return (
                info.st_dev, info.st_ino, info.st_mode, info.st_uid,
                info.st_gid, info.st_nlink, info.st_size, info.st_mtime_ns,
                info.st_ctime_ns,
            )

        try:
            wheel = self.staged_wheel(job_id=job_id, label=label)
            before = wheel.lstat()
            if (
                not stat.S_ISREG(before.st_mode)
                or before.st_uid != os.geteuid()
                or before.st_nlink != 1
                or before.st_mode & (stat.S_IWGRP | stat.S_IWOTH)
                or not 0 < before.st_size <= 128 * 1024 * 1024
                or not hasattr(os, "O_NOFOLLOW")
            ):
                return None
            flags = os.O_RDONLY | os.O_NOFOLLOW
            if hasattr(os, "O_CLOEXEC"):
                flags |= os.O_CLOEXEC
            with os.fdopen(os.open(wheel, flags), "rb") as handle:
                opened = os.fstat(handle.fileno())
                if generation(opened) != generation(before):
                    return None
                digest = hashlib.file_digest(handle, "sha256").hexdigest()
                if generation(os.fstat(handle.fileno())) != generation(before):
                    return None
            # Een andere kandidaat mag dezelfde bestandsnaam niet vervangen.
            # De live pathname moet NOG naar de vastgehouden wheel-inode wijzen.
            if generation(wheel.lstat()) != generation(before):
                return None
            return digest
        except (OSError, PackageInstallError, ValueError):
            return None

    def retain_installed_wheel_provenance(
        self, *, job_id: str, target_commit: str,
        baseline_commit: str | None, baseline_wheel_sha256: str | None,
        installed_package: Path,
    ) -> dict[str, object]:
        """Retain the EXACT newly installed wheel in existing artifact-custody.

        This runs AFTER the actual pip installation and its subprocess import
        smoke, but BEFORE the SelfUpdateManager clears the recovery transaction
        or removes the temporary wheel. It reuses the existing content-addressed
        object, installer wheel receipt and installed RECORD comparator. No new
        service, update/ACK route or independent publisher trust is created.

        The receipt is immutable and the job lineage is stored next to the
        retained digest object under the SAME private artifact-custody tree.
        Both are only local byte claims. Active/loaded identity still requires
        the existing external owner verifier after the NEW server starts.
        """
        if (
            type(job_id) is not str or _JOB_ID_RE.fullmatch(job_id) is None
            or type(target_commit) is not str
            or _COMMIT_RE.fullmatch(target_commit) is None
            or (baseline_commit is not None and (
                type(baseline_commit) is not str
                or _COMMIT_RE.fullmatch(baseline_commit) is None
            ))
            or (baseline_wheel_sha256 is not None and (
                type(baseline_wheel_sha256) is not str
                or _SHA256_RE.fullmatch(baseline_wheel_sha256) is None
            ))
            or (baseline_commit is None) != (baseline_wheel_sha256 is None)
            or not isinstance(installed_package, Path)
            or not installed_package.is_absolute()
            or installed_package.name != "runner_mcp"
        ):
            raise PackageInstallError("Self-update wheel provenance input invalid")
        try:
            wheel = self.staged_wheel(job_id=job_id, label="target")
            digest = self.staged_wheel_sha256(job_id=job_id, label="target")
            if digest is None:
                raise PackageInstallError("Self-update target wheel identity unavailable")
            custody = ContentAddressedArtifactCustody(config_dir=self.artifacts_root.parent)
            stored = custody.publish(
                trusted_source=wheel, expected_sha256=digest,
                expected_size_bytes=wheel.stat().st_size,
            )
            if offline_installed_record_preflight(
                stored.path, installed_package, digest,
            ).get("state") != "offline_installed_record_match":
                raise PackageInstallError("Self-update installed RECORD mismatch")
            receipt = stored.path.with_name(digest + ".receipt.json")
            if receipt.exists() or receipt.is_symlink():
                if offline_artifact_receipt_preflight(
                    receipt, stored.path, installed_package,
                ).get("state") != "offline_bytes_match":
                    raise PackageInstallError("Self-update wheel receipt conflict")
                raw_receipt = json.loads(receipt.read_text(encoding="utf-8"))
                if (
                    raw_receipt.get("source_revision") != target_commit
                    or raw_receipt.get("wheel_sha256") != digest
                ):
                    raise PackageInstallError("Self-update wheel source claim conflict")
            else:
                capture_candidate_wheel_receipt(
                    wheel=stored.path, installed_package=installed_package,
                    receipt=receipt, source_revision=target_commit,
                )
            receipt_sha = hashlib.sha256(receipt.read_bytes()).hexdigest()
            record: dict[str, object] = {
                "schema_version": "runner-mcp/self-update-wheel-lineage/v1",
                "job_id": job_id,
                "source_revision": target_commit,
                "artifact_digest": digest,
                "receipt_sha256": receipt_sha,
                "baseline_revision": baseline_commit,
                "baseline_wheel_sha256": baseline_wheel_sha256,
            }
            encoded = (json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n").encode()
            if len(encoded) > 2048:
                raise PackageInstallError("Self-update wheel lineage too large")
            lineage = stored.path.with_name(digest + "." + job_id + ".lineage.json")
            if lineage.is_symlink():
                raise PackageInstallError("Self-update wheel lineage unsafe")
            if lineage.exists():
                info = lineage.lstat()
                if (
                    not stat.S_ISREG(info.st_mode) or info.st_uid != os.geteuid()
                    or info.st_nlink != 1 or info.st_mode & 0o077
                    or lineage.read_bytes() != encoded
                ):
                    raise PackageInstallError("Self-update wheel lineage conflict")
            else:
                if not hasattr(os, "O_NOFOLLOW"):
                    raise PackageInstallError("Self-update wheel lineage nofollow unavailable")
                flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
                if hasattr(os, "O_CLOEXEC"):
                    flags |= os.O_CLOEXEC
                with os.fdopen(os.open(lineage, flags, 0o600), "wb") as handle:
                    handle.write(encoded)
                    handle.flush()
                    os.fsync(handle.fileno())
                parent_fd = os.open(lineage.parent, os.O_RDONLY | os.O_DIRECTORY)
                try:
                    os.fsync(parent_fd)
                finally:
                    os.close(parent_fd)
            # Repeat both independent byte checks after creating the durable
            # lineage: neither owner nor current process is authorized here.
            if (
                offline_artifact_receipt_preflight(
                    receipt, stored.path, installed_package,
                ).get("state") != "offline_bytes_match"
                or offline_installed_record_preflight(
                    stored.path, installed_package, digest,
                ).get("state") != "offline_installed_record_match"
            ):
                raise PackageInstallError("Self-update wheel provenance changed")
            return {
                "state": "retained_installer_bytes_only",
                "source_revision": target_commit,
                "artifact_digest": digest,
                "job_id": job_id,
                "baseline_revision": baseline_commit,
                "receipt_sha256": receipt_sha,
                "owner_verified": False,
                "loaded_process_verified": False,
            }
        except (
            ArtifactCustodyError, WheelReceiptCaptureError,
            OSError, ValueError, TypeError, KeyError, json.JSONDecodeError,
        ) as exc:
            raise PackageInstallError(
                "Self-update installed wheel provenance unavailable"
            ) from exc

    def install_wheel(self, wheel: Path) -> None:
        if wheel.is_symlink():
            raise PackageInstallError("Self-update wheel is unsafe")
        try:
            resolved = wheel.resolve(strict=True)
        except OSError as exc:
            raise PackageInstallError("Self-update wheel is unavailable") from exc
        if not resolved.is_file() or not resolved.is_relative_to(self.artifacts_root):
            raise PackageInstallError("Self-update wheel is unsafe")

        command = [
            str(self.python_executable),
            "-m",
            "pip",
            "install",
            "--no-input",
            "--disable-pip-version-check",
            "--no-index",
            "--no-deps",
            "--force-reinstall",
            str(resolved),
        ]
        try:
            completed = self._runner(
                command,
                cwd=str(self.artifacts_root),
                env=self._environment(),
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                timeout=300,
                check=False,
                shell=False,
            )
        except (OSError, subprocess.SubprocessError) as exc:
            raise PackageInstallError("Runner MCP package installation failed") from exc
        if completed.returncode != 0:
            raise PackageInstallError("Runner MCP package installation failed")

    def install_sealed_target(self, sealed: SealedTarget) -> None:
        """Install ONLY from the kernel-sealed FD admitted by original owner.

        The trusted owner must have validated digest/RECORD/source/campaign
        before the manager began its existing install transaction. This
        replaces only the TARGET pip-open; baseline recovery is unchanged.
        """
        if type(sealed) is not SealedTarget or not hasattr(os, "O_NOFOLLOW"):
            raise PackageInstallError("Qualified target identity is unavailable")
        try:
            if (
                not sealed.path.is_symlink()
                or os.readlink(sealed.path) != f"/proc/self/fd/{sealed.fd}"
                or not sealed.path.parent.is_dir()
                or stat.S_IMODE(sealed.path.parent.stat().st_mode) != 0o700
                or sealed.path.parent.stat().st_uid != os.geteuid()
                or not re.fullmatch(
                    r"aifordable_runner_mcp-[A-Za-z0-9_.]+-py3-none-any\.whl",
                    sealed.path.name,
                )
            ):
                raise PackageInstallError("Qualified target alias is unsafe")
            required = (
                fcntl.F_SEAL_WRITE | fcntl.F_SEAL_GROW
                | fcntl.F_SEAL_SHRINK | fcntl.F_SEAL_SEAL
            )
            if fcntl.fcntl(sealed.fd, fcntl.F_GET_SEALS) & required != required:
                raise PackageInstallError("Qualified target FD is not sealed")
            completed = self._runner(
                [
                    str(self.python_executable), "-m", "pip", "install",
                    "--no-input", "--disable-pip-version-check", "--no-index",
                    "--no-deps", "--force-reinstall", str(sealed.path),
                ],
                cwd=str(self.artifacts_root),
                env=self._environment(),
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                timeout=300,
                check=False,
                shell=False,
                pass_fds=(sealed.fd,),
            )
        except (OSError, subprocess.SubprocessError) as exc:
            raise PackageInstallError("Qualified target pip-open failed") from exc
        if completed.returncode != 0:
            raise PackageInstallError("Qualified target install failed")

    def verify_runtime(self) -> None:
        command = [
            str(self.python_executable),
            "-c",
            "import runner_mcp; import runner_mcp.self_update",
        ]
        try:
            completed = self._runner(
                command,
                cwd=str(self.artifacts_root),
                env=self._environment(),
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                timeout=60,
                check=False,
                shell=False,
            )
        except (OSError, subprocess.SubprocessError) as exc:
            raise PackageInstallError("Runner MCP installed runtime verification failed") from exc
        if completed.returncode != 0:
            raise PackageInstallError("Runner MCP installed runtime verification failed")

    def publish_release_manifest(
        self, *, release_root: Path, source_revision: str,
        wheel: Path, installed_package: Path, expected_wheel_sha256: str,
    ) -> str:
        """B1 per-release installer finalization after verifying the target venv.

        The old in-place installer does NOT call this automatically: B2 will
        connect it to a new release slot before activation. In particular,
        never overwrite a .245 manifest while installing a .246 wheel.
        Manual bootstrap releases use this same routine with their pinned
        offline CI wheel. No owner/A7/F35 port is required by this local gate.
        """
        if self.python_executable != release_root / "venv" / "bin" / "python":
            raise PackageInstallError("Release interpreter does not match target slot")
        from .local_release_manifest import (
            LocalReleaseManifestError,
            publish_release_manifest,
        )
        try:
            return publish_release_manifest(
                release_root=release_root, source_revision=source_revision,
                wheel=wheel, installed_package=installed_package,
                expected_wheel_sha256=expected_wheel_sha256,
            )
        except LocalReleaseManifestError as exc:
            raise PackageInstallError("Release manifest could not be published") from exc

    def pending_transaction(self) -> dict[str, Any] | None:
        return _read_transaction_path(self.transaction_path)

    def begin_transaction(
        self,
        *,
        job_id: str,
        target_commit: str,
        baseline_commit: str | None,
        baseline_wheel_sha256: str | None = None,
    ) -> None:
        if (
            baseline_wheel_sha256 is not None
            and (
                baseline_commit is None
                or type(baseline_wheel_sha256) is not str
                or _SHA256_RE.fullmatch(baseline_wheel_sha256) is None
            )
        ):
            raise PackageInstallError("Invalid self-update baseline wheel digest")
        if not _JOB_ID_RE.fullmatch(job_id):
            raise PackageInstallError("Invalid self-update install job identifier")
        if not _COMMIT_RE.fullmatch(target_commit):
            raise PackageInstallError("Invalid self-update target commit")
        if baseline_commit is not None and not _COMMIT_RE.fullmatch(baseline_commit):
            raise PackageInstallError("Invalid self-update baseline commit")
        with _exclusive_install_transaction_lock(self.transaction_path):
            if self.commit_finalization_pending():
                raise PackageInstallError("Original A7 commit finalization is pending")
            if self.pending_transaction() is not None:
                raise PackageInstallError("Self-update install recovery is already pending")

            temporary = self.transaction_path.with_suffix(".tmp")
            if temporary.is_symlink() or temporary.exists():
                raise PackageInstallError("Self-update install transaction staging is unsafe")
            payload = {
                "job_id": job_id,
                "target_commit": target_commit,
                "baseline_commit": baseline_commit,
                "rollback_capable": baseline_commit is not None,
            }
            # Preserve read/recovery of old pending transactions without pretending
            # they had a cryptographic baseline wheel seal.
            if baseline_wheel_sha256 is not None:
                payload["baseline_wheel_sha256"] = baseline_wheel_sha256
            try:
                with temporary.open("x", encoding="utf-8") as handle:
                    handle.write(
                        json.dumps(payload, sort_keys=True, separators=(",", ":"))
                    )
                    handle.flush()
                    os.fsync(handle.fileno())
                os.chmod(temporary, 0o600)
                # De eerdere pending-check is geen lock: een andere updater kan
                # intussen een hersteltransactie hebben gepubliceerd. Hardlink
                # binnen dezelfde map maakt de publicatie atomair zonder
                # bestaande herstelbewijzen ooit te vervangen.
                os.link(temporary, self.transaction_path, follow_symlinks=False)
                temporary.unlink()
                directory_fd = os.open(self.transaction_path.parent, os.O_RDONLY)
                try:
                    os.fsync(directory_fd)
                finally:
                    os.close(directory_fd)
            except OSError as exc:
                try:
                    temporary.unlink(missing_ok=True)
                except OSError:
                    pass
                raise PackageInstallError(
                    "Self-update install transaction could not be persisted"
                ) from exc

    def _clear_transaction_locked(self, job_id: str) -> None:
        transaction = _read_transaction_path(self.transaction_path)
        if transaction is None:
            return
        if transaction["job_id"] != job_id:
            raise PackageInstallError("Self-update install transaction owner mismatch")
        try:
            self.transaction_path.unlink()
            parent_fd = os.open(self.transaction_path.parent, os.O_RDONLY | os.O_DIRECTORY)
            try:
                os.fsync(parent_fd)
            finally:
                os.close(parent_fd)
        except OSError as exc:
            raise PackageInstallError(
                "Self-update install transaction could not be cleared"
            ) from exc

    def clear_transaction(self, *, job_id: str) -> None:
        """Original same-job owner lock, preserving every historical caller."""
        if type(job_id) is not str or _JOB_ID_RE.fullmatch(job_id) is None:
            raise PackageInstallError("Invalid self-update install job identifier")
        with _exclusive_install_transaction_lock(self.transaction_path):
            if self.commit_finalization_pending():
                raise PackageInstallError("Original A7 finalization has original custody")
            self._clear_transaction_locked(job_id)

    def commit_finalization_pending(self) -> bool:
        """Do not allow a new campaign while an old COMMIT is half-finalized."""
        marker = self.transaction_path.with_name("self-update-commit-intent.json")
        return marker.exists() or marker.is_symlink()

    @staticmethod
    def _read_owned_receipt(path: Path) -> dict[str, str] | None:
        if path.is_symlink():
            raise PackageInstallError("Original A7 receipt is unsafe")
        if not path.exists():
            return None
        info = path.lstat()
        if (
            not stat.S_ISREG(info.st_mode)
            or info.st_uid != os.geteuid()
            or info.st_nlink != 1
            or stat.S_IMODE(info.st_mode) != 0o600
            or info.st_size > 8192
        ):
            raise PackageInstallError("Original A7 receipt is unsafe")
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError, UnicodeError) as exc:
            raise PackageInstallError("Original A7 receipt is unreadable") from exc
        if type(raw) is not dict:
            raise PackageInstallError("Original A7 receipt is malformed")
        return raw

    @staticmethod
    def _persist_owner_receipt(path: Path, payload: dict[str, str]) -> None:
        """Publish complete durable evidence by atomic non-overwrite hardlink.

        A crash before publication can leave ONLY a private temp file, never
        a truncated authoritative intent. No automatic deletion of foreign
        authorizations or replacement of already accepted evidence.
        """
        if path.exists() or path.is_symlink():
            raise PackageInstallError("Original A7 receipt conflict")
        if not hasattr(os, "O_NOFOLLOW"):
            raise PackageInstallError("Original A7 receipt nofollow unavailable")
        import tempfile

        temporary: Path | None = None
        try:
            fd, filename = tempfile.mkstemp(
                prefix=".a7-owner-receipt-", dir=path.parent,
            )
            temporary = Path(filename)
            with os.fdopen(fd, "wb") as stream:
                stream.write(
                    json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
                )
                stream.flush()
                os.fsync(stream.fileno())
            if (
                temporary.lstat().st_uid != os.geteuid()
                or stat.S_IMODE(temporary.lstat().st_mode) != 0o600
                or temporary.lstat().st_nlink != 1
            ):
                raise PackageInstallError("Original A7 temp receipt is unsafe")
            os.link(temporary, path, follow_symlinks=False)
            directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
            try:
                os.fsync(directory)
            finally:
                os.close(directory)
        except OSError as exc:
            raise PackageInstallError("Original A7 receipt could not be persisted") from exc
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)

    def finalize_original_a7_commit(
        self,
        *,
        original_owner_receipt: OriginalCommittedActivation,
        jobs_root: Path,
    ) -> dict[str, str]:
        """Owner-only COMMITTED→CLEAR using the SAME original install lock.

        One fsynced intent precedes clearing; a second durable receipt in the
        existing job store follows it. A crash at either boundary can retry
        only with the *identical* authenticated original owner decision.
        No public MCP input path may create OriginalCommittedActivation.
        """
        _validate_committed_activation(original_owner_receipt)
        payload = asdict(original_owner_receipt)
        job_id = original_owner_receipt.job_id
        intent = self.transaction_path.with_name("self-update-commit-intent.json")
        done = jobs_root / f"{job_id}.commit.json"
        if (
            jobs_root.is_symlink()
            or not jobs_root.is_dir()
            or jobs_root.lstat().st_uid != os.geteuid()
            or stat.S_IMODE(jobs_root.lstat().st_mode) != 0o700
            or self.transaction_path.parent.lstat().st_uid != os.geteuid()
            or stat.S_IMODE(self.transaction_path.parent.lstat().st_mode) != 0o700
        ):
            raise PackageInstallError("Original A7 owner custody is unsafe")
        with _exclusive_install_transaction_lock(self.transaction_path):
            existing = self._read_owned_receipt(intent)
            completed = self._read_owned_receipt(done)
            if (existing is not None and existing != payload) or (
                completed is not None and completed != payload
            ):
                raise PackageInstallError("Original A7 committed campaign mismatch")
            transaction = self.pending_transaction()
            if transaction is not None:
                if (
                    transaction.get("job_id") != job_id
                    or transaction.get("target_commit") != original_owner_receipt.target_commit
                    or transaction.get("baseline_commit") != original_owner_receipt.baseline_commit
                    or transaction.get("baseline_wheel_sha256")
                    != original_owner_receipt.baseline_wheel_sha256
                    or not transaction.get("rollback_capable")
                ):
                    raise PackageInstallError("Original A7 install transaction mismatch")
                if completed is not None:
                    raise PackageInstallError("Original A7 already completed but tx pending")
                if existing is None:
                    self._persist_owner_receipt(intent, payload)
                self._clear_transaction_locked(job_id)
            elif existing is None and completed is None:
                # A missing transaction WITHOUT the durable original intent
                # is never an authorization to manufacture successful COMMIT.
                raise PackageInstallError("Original A7 transaction history absent")
            if completed is None:
                self._persist_owner_receipt(done, payload)
            if intent.exists():
                intent.unlink()
                directory = os.open(intent.parent, os.O_RDONLY | os.O_DIRECTORY)
                try:
                    os.fsync(directory)
                finally:
                    os.close(directory)
        return {
            "state": "committed_transaction_cleared",
            "job_id": job_id,
            "target_commit": original_owner_receipt.target_commit,
        }

    def cleanup_job(self, job_id: str) -> None:
        root = self._job_root(job_id)
        if root.is_symlink():
            raise PackageInstallError("Self-update install artifact storage is unsafe")
        if not root.exists():
            return
        if not root.is_dir():
            raise PackageInstallError("Self-update install artifact storage is unsafe")
        try:
            shutil.rmtree(root)
        except OSError as exc:
            raise PackageInstallError(
                "Self-update install artifacts could not be cleaned"
            ) from exc
