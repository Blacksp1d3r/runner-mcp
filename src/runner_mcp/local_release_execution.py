"""#341 route B3 (.248): local release-slot install and reversible systemd cutover.

This is the bounded EFFECT half of the existing SelfUpdateManager local hook.
It is intentionally callable only from an independent process outside the
server unit's cgroup (e.g. the pre-existing local systemd timer starter).
Never install the target wheel in the running process's environment.
No F35/A7/OriginalOwnerServePort or new resident controller is involved.
"""
from __future__ import annotations

import hashlib
import os
import re
import shutil
import stat
import subprocess
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from .local_release_manifest import (
    LocalReleaseProof,
    _release_material,
    _wheel_record_digest,
)
from .local_update_approval import (
    LocalReleaseApproval,
    approval_matches_active,
    approval_matches_target,
)
from .local_update_recovery import (
    LocalRecoveryError,
    prepare_local_recovery,
    rollback_local_release,
)
from .self_update_install import PackageInstallError, SelfUpdatePackageInstaller

_SHA = re.compile(r"[a-f0-9]{40}\Z")
_SERVICE = "runner-mcp.service"
_MARKER = "# runner-mcp-local-release-v1"


class LocalCutoverError(RuntimeError):
    """Update denied or operation failed; the predecessor must be preserved."""


@dataclass(frozen=True, slots=True)
class PreparedLocalRelease:
    root: Path
    version: str
    commit: str
    wheel_sha256: str
    record_sha256: str
    manifest_sha256: str


@dataclass(frozen=True, slots=True)
class LocalServiceReadback:
    """Observed from real unit manager + authenticated /mcp after activation."""

    pid: int
    start_ticks: int
    version: str
    commit: str
    manifest_sha256: str
    service_healthy: bool
    loaded_manifest_verified: bool
    durable_ack: bool


def _safe_owner_dir(path: Path) -> bool:
    try:
        info = path.lstat()
        return (
            path.is_absolute() and not path.is_symlink()
            and stat.S_ISDIR(info.st_mode) and info.st_uid == os.geteuid()
            and info.st_mode & 0o022 == 0
        )
    except OSError:
        return False


def _cgroup(pid: int) -> str | None:
    try:
        data = Path(f"/proc/{pid}/cgroup").read_text(encoding="utf-8")
        if not data or len(data) > 4096:
            return None
        return data.strip()
    except OSError:
        return None


def independent_from_server(main_pid: int) -> bool:
    """Do not perform a native restart from the server being restarted."""
    if type(main_pid) is not int or main_pid < 2 or main_pid == os.getpid():
        return False
    current = _cgroup(os.getpid())
    server = _cgroup(main_pid)
    return current is not None and server is not None and current != server


def _invoke_systemd(
    args: tuple[str, ...],
    *, runner: Callable[..., subprocess.CompletedProcess[str]] = subprocess.run,
) -> None:
    """Reuse the existing user-systemd manager; fail on ambiguous result."""
    try:
        completed = runner(
            ["systemctl", "--user", *args],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            check=False,
            timeout=90,
        )
        if completed.returncode != 0:
            raise LocalCutoverError("existing systemd unit operation failed")
    except (OSError, subprocess.SubprocessError) as exc:
        raise LocalCutoverError("existing systemd unit manager unavailable") from exc


def _replace_dropin(
    dropin: Path, *, old_python: Path, new_python: Path,
) -> None:
    """Only update the *single* F30-owned original slot-pinned ExecStart.

    F30 v9 must install a drop-in with marker and literal python invocation.
    A wrapper that hides the actual release slot is intentionally refused.
    """
    if (
        not isinstance(dropin, Path) or not dropin.is_absolute()
        or not dropin.name.endswith(".conf") or dropin.is_symlink()
        or not old_python.is_absolute() or not new_python.is_absolute()
        or old_python == new_python
    ):
        raise LocalCutoverError("unqualified local drop-in")
    try:
        info = dropin.lstat()
        if (
            not stat.S_ISREG(info.st_mode) or info.st_uid != os.geteuid()
            or info.st_nlink != 1 or info.st_mode & 0o022
            or info.st_size > 8192
        ):
            raise LocalCutoverError("local drop-in owner/mode mismatch")
        current = dropin.read_text(encoding="utf-8")
        if (
            not current.startswith(_MARKER + "\n")
            or current.count("ExecStart=") != 2
            or "ExecStart=\n" not in current
            or current.count(str(old_python)) != 1
            or " -m runner_mcp.cli " not in current
            or str(new_python) in current
        ):
            raise LocalCutoverError("F30 local release drop-in format mismatch")
        changed = current.replace(str(old_python), str(new_python), 1)
        if changed == current:
            raise LocalCutoverError("local release cannot be switched")
        temporary = dropin.with_name(f".{dropin.name}.prepared")
        fd = os.open(
            temporary, os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW,
            stat.S_IMODE(info.st_mode),
        )
        with os.fdopen(fd, "wb") as stream:
            stream.write(changed.encode("utf-8"))
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, dropin)
        fd = os.open(dropin.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
    except (OSError, UnicodeError) as exc:
        raise LocalCutoverError("local drop-in switch failed") from exc


def _installed_package(previous: Path) -> Path:
    paths = list((previous / "venv" / "lib").glob("python*/site-packages/runner_mcp"))
    if len(paths) != 1 or paths[0].is_symlink() or not paths[0].is_dir():
        raise LocalCutoverError("previous release package layout ambiguous")
    return paths[0]


def prepare_target_release(
    *, approval: LocalReleaseApproval, previous: Path,
    source_wheel: Path, artifacts_root: Path, config_dir: Path,
) -> PreparedLocalRelease:
    """Copy the PREVIOUS, immutable venv into a NEW release slot and install.

    Only own Runner-MCP wheel is reinstalled, with --no-index/--no-deps.
    Existing third-party dependency bytes are copied, not newly installed.
    The original release slot and its prior Python executable never change.
    """
    if (
        type(approval) is not LocalReleaseApproval
        or not _SHA.fullmatch(approval.target_commit)
        or previous.name != approval.source_commit
        or not _safe_owner_dir(previous)
        or not _safe_owner_dir(previous.parent)
        or not _safe_owner_dir(artifacts_root)
        or not _safe_owner_dir(config_dir)
        or not isinstance(source_wheel, Path) or source_wheel.is_symlink()
    ):
        raise LocalCutoverError("local release preflight denied")
    target = previous.parent / approval.target_commit
    if target.exists() or target.is_symlink():
        raise LocalCutoverError("target release slot already exists")
    if not source_wheel.is_absolute() or not source_wheel.is_relative_to(artifacts_root):
        raise LocalCutoverError("approved wheel not in existing installer custody")
    try:
        wheel_sha = hashlib.sha256(source_wheel.read_bytes()).hexdigest()
    except OSError as exc:
        raise LocalCutoverError("approved candidate wheel unavailable") from exc
    record_sha = _wheel_record_digest(source_wheel)
    if not approval_matches_target(
        approval, target_commit=approval.target_commit,
        target_version=approval.target_version,
        wheel_sha256=wheel_sha, record_sha256=record_sha or "",
    ):
        raise LocalCutoverError("candidate wheel/RECORD not owner-approved")
    old_package = _installed_package(previous)
    target.mkdir(mode=0o700)
    try:
        shutil.copytree(
            previous / "venv", target / "venv",
            symlinks=True, copy_function=shutil.copy2,
        )
        new_exe = target / "venv" / "bin" / "python"
        new_package = target / old_package.relative_to(previous)
        installer = SelfUpdatePackageInstaller(
            config_dir=config_dir, python_executable=new_exe,
        )
        installer.install_wheel(source_wheel)
        installer.verify_runtime()
        digest = installer.publish_release_manifest(
            release_root=target, source_revision=approval.target_commit,
            wheel=source_wheel, installed_package=new_package,
            expected_wheel_sha256=approval.target_wheel_sha256,
        )
        observed = _release_material(target, new_package, approval.target_version)
        if (
            observed is None or observed[2] != digest
            or observed[0]["record_sha256"] != approval.target_record_sha256
            or observed[0]["wheel_sha256"] != approval.target_wheel_sha256
        ):
            raise LocalCutoverError("new release bytes did not verify")
        return PreparedLocalRelease(
            root=target, version=approval.target_version,
            commit=approval.target_commit,
            wheel_sha256=wheel_sha, record_sha256=record_sha,
            manifest_sha256=digest,
        )
    except (PackageInstallError, OSError, LocalCutoverError):
        # Keep a denied/partial target for operator diagnosis. Never unlink
        # a slot after its original identity becomes uncertain.
        raise LocalCutoverError("new local release could not be prepared") from None


def _matches(readback: LocalServiceReadback, candidate: PreparedLocalRelease) -> bool:
    return (
        type(readback) is LocalServiceReadback
        and readback.pid > 1 and readback.start_ticks > 0
        and readback.version == candidate.version
        and readback.commit == candidate.commit
        and readback.manifest_sha256 == candidate.manifest_sha256
        and readback.service_healthy is True
        and readback.loaded_manifest_verified is True
        and readback.durable_ack is True
    )


def activate_or_rollback(
    *, approval: LocalReleaseApproval, previous_proof: LocalReleaseProof,
    previous_slot: Path, prepared: PreparedLocalRelease,
    config_dir: Path, artifacts_root: Path, unit_dropin: Path,
    previous_service: LocalServiceReadback, read_active: Callable[[], LocalServiceReadback],
    systemd: Callable[[tuple[str, ...]], None] = _invoke_systemd,
) -> bool:
    """Independent process owns one exact reversible native update.

    The caller must be the EXISTING systemd timer/agent job outside the
    server unit cgroup. On every failure, restore all four preimages before
    restarting the original service. Receipt/ACK must follow actual new
    process + local-provenance readback, not native restart exit status.
    """
    if (
        not approval_matches_active(approval, previous_proof)
        or approval.target_commit != prepared.commit
        or approval.target_version != prepared.version
        or approval.target_wheel_sha256 != prepared.wheel_sha256
        or approval.target_record_sha256 != prepared.record_sha256
        or not isinstance(previous_service, LocalServiceReadback)
        or previous_service.commit != previous_proof.source_revision
        or previous_service.version != previous_proof.build_version
        or previous_service.manifest_sha256 != previous_proof.manifest_sha256
        or previous_service.service_healthy is not True
        or previous_service.loaded_manifest_verified is not True
        or not independent_from_server(previous_service.pid)
    ):
        raise LocalCutoverError("independent local update authority not established")
    if not callable(read_active) or not callable(systemd):
        raise LocalCutoverError("local activation/health callbacks missing")
    recovery = prepare_local_recovery(
        artifacts_root=artifacts_root, operation_id=approval.operation_id,
        previous_slot=previous_slot, previous_proof=previous_proof,
        approval=approval, config_dir=config_dir, unit_dropin=unit_dropin,
    )
    old_python = previous_slot / "venv" / "bin" / "python"
    new_python = prepared.root / "venv" / "bin" / "python"
    attempted_cutover = False

    def restart_original() -> None:
        systemd(("daemon-reload",))
        systemd(("restart", _SERVICE))

    def restored(proof: LocalReleaseProof) -> bool:
        snapshot = read_active()
        return (
            type(snapshot) is LocalServiceReadback
            and snapshot.pid != previous_service.pid
            and snapshot.start_ticks != previous_service.start_ticks
            and snapshot.version == proof.build_version
            and snapshot.commit == proof.source_revision
            and snapshot.manifest_sha256 == proof.manifest_sha256
            and snapshot.service_healthy is True
            and snapshot.loaded_manifest_verified is True
        )

    try:
        _replace_dropin(
            unit_dropin, old_python=old_python, new_python=new_python,
        )
        attempted_cutover = True
        systemd(("daemon-reload",))
        systemd(("restart", _SERVICE))
        actual = read_active()
        if (
            not _matches(actual, prepared)
            or actual.pid == previous_service.pid
            or actual.start_ticks == previous_service.start_ticks
        ):
            raise LocalCutoverError("new local service generation not attested")
        return True
    except (LocalCutoverError, OSError, RuntimeError, LocalRecoveryError):
        if attempted_cutover:
            try:
                rollback_local_release(
                    recovery_root=recovery, operation_id=approval.operation_id,
                    expected_previous_proof=previous_proof,
                    config_dir=config_dir, unit_dropin=unit_dropin,
                    activate_existing_server=restart_original,
                    verify_restored_server=restored,
                )
            except (LocalRecoveryError, OSError, RuntimeError) as exc:
                raise LocalCutoverError(
                    "local update failed; original release recovery UNVERIFIED"
                ) from exc
        raise LocalCutoverError("local update failed; previous release restored") from None
