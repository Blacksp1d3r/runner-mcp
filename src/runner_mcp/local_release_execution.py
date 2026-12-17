"""#341 route B3 (.248): local release-slot install and reversible systemd cutover.

This is the bounded EFFECT half of the existing SelfUpdateManager local hook.
It is intentionally callable only from an independent process outside the
server unit's cgroup (e.g. the pre-existing local systemd timer starter).
Never install the target wheel in the running process's environment.
No F35/A7/OriginalOwnerServePort or new resident controller is involved.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
from collections.abc import Callable
from contextlib import nullcontext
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
    _fsync_dir,
    _fixed_paths,
    _read_regular,
    _write_once,
    prepare_local_recovery,
    rollback_local_release,
)
from .self_update_install import PackageInstallError, SelfUpdatePackageInstaller

_SHA = re.compile(r"[a-f0-9]{40}\Z")
_SERVICE = "runner-mcp.service"
_STARTER_UNIT = "runner-mcp-local-update.service"
_STARTER_MARKER = "# runner-mcp-local-starter-v1"
_MARKER = "# runner-mcp-local-release-v1"


class LocalCutoverError(RuntimeError):
    """Update denied or operation failed; the predecessor must be preserved."""


class LocalNativeJobAmbiguous(LocalCutoverError):
    """systemd operation may still be running; do NOT issue another restart."""


class LocalFailedBeforeCutover(LocalCutoverError):
    """A failed check left the existing source, units, metadata and PID unchanged."""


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
    except subprocess.TimeoutExpired as exc:
        # A systemd manager job can continue after the CLIENT timed out.
        # Restarting again would risk concurrent/overlapping generations.
        raise LocalNativeJobAmbiguous(
            "existing systemd job outcome ambiguous; preserve recovery for owner"
        ) from exc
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



def _replace_starter_unit(
    unit_dropin: Path, *, old_python: Path, new_python: Path,
) -> None:
    """Rebind the existing independent timer to the newly loaded release.

    The same B2 recovery snapshot protects this unit, drop-in and metadata.
    """
    starter = unit_dropin.parent.parent / _STARTER_UNIT
    if (
        starter.name != _STARTER_UNIT or starter.parent.name != "user"
        or starter.is_symlink() or old_python == new_python
        or not old_python.is_absolute() or not new_python.is_absolute()
    ):
        raise LocalCutoverError("local starter unit scope invalid")
    try:
        info = starter.lstat()
        if (
            not stat.S_ISREG(info.st_mode) or info.st_uid != os.geteuid()
            or info.st_nlink != 1 or info.st_mode & 0o022 or info.st_size > 8192
        ):
            raise LocalCutoverError("local starter unit owner/mode mismatch")
        raw, mode = _read_regular(starter)
        body = raw.decode("utf-8")
        expected = f"ExecStart={old_python} -m runner_mcp.cli --config-dir "
        if (
            not body.startswith(_STARTER_MARKER + "\n")
            or body.count("ExecStart=") != 1
            or body.count(expected) != 1
            or body.count(" local-update-once\n") != 1
            or str(new_python) in body
        ):
            raise LocalCutoverError("local starter unit release binding mismatch")
        changed = body.replace(
            expected, f"ExecStart={new_python} -m runner_mcp.cli --config-dir ", 1,
        ).encode()
        temporary = starter.with_name(f".{starter.name}.prepared")
        _write_once(temporary, changed, mode)
        os.replace(temporary, starter)
        _fsync_dir(starter.parent)
        if _read_regular(starter)[0] != changed:
            raise LocalCutoverError("new local starter bytes not verified")
    except (OSError, UnicodeError, LocalRecoveryError) as exc:
        raise LocalCutoverError("independent local starter rebind failed") from exc


def _installed_package(previous: Path) -> Path:
    paths = list((previous / "venv" / "lib").glob("python*/site-packages/runner_mcp"))
    if len(paths) != 1 or paths[0].is_symlink() or not paths[0].is_dir():
        raise LocalCutoverError("previous release package layout ambiguous")
    return paths[0]


def _reusable_failed_target(
    *, approval: LocalReleaseApproval, previous: Path,
    target: Path, artifacts_root: Path, config_dir: Path,
) -> PreparedLocalRelease | None:
    """Reuse only an EXACT already-prepared wheel following verified rollback.

    A failed native activation intentionally retains its target slot. A
    separate owner-approved operation may retry identical target bytes after
    the owner removes a drill, but it MUST NOT bless an unrelated occupied
    slot or reuse a partial install. The previous failure journal and B2
    snapshot must tie the retained bytes to this very predecessor.
    """
    if not _safe_owner_dir(target) or target.is_symlink():
        return None
    try:
        package = _installed_package(target)
        observed = _release_material(target, package, approval.target_version)
        if observed is None or (
            observed[0].get("commit") != approval.target_commit
            or observed[0].get("wheel_sha256") != approval.target_wheel_sha256
            or observed[0].get("record_sha256") != approval.target_record_sha256
        ):
            return None
        jobs = config_dir / "self-update-jobs"
        if not _safe_owner_dir(jobs):
            return None
        receipts = sorted(jobs.glob("*.json"))
        if len(receipts) > 256:
            return None
        for receipt in receipts:
            if not re.fullmatch(r"[a-f0-9]{32}\.json", receipt.name):
                continue
            try:
                job = json.loads(_read_regular(receipt)[0])
                if (
                    type(job) is not dict
                    or job.get("job_id") != receipt.stem
                    or job.get("commit") != approval.target_commit
                    or job.get("state") != "failed"
                    or not job.get("finished_at")
                    or receipt.stem == approval.operation_id
                ):
                    continue
                snapshot = (
                    artifacts_root / receipt.stem
                    / "local-recovery" / "snapshot.json"
                )
                document = __import__("json").loads(_read_regular(snapshot)[0])
                old_version = document["previous_version"]
                old = _release_material(
                    previous, _installed_package(previous), old_version,
                )
                if (
                    type(document) is dict
                    and document.get("operation_id") == receipt.stem
                    and document.get("previous_commit") == previous.name
                    and old is not None
                    and old[0].get("commit") == previous.name
                    and document.get("previous_wheel_sha256") ==
                    old[0].get("wheel_sha256")
                    and document.get("previous_record_sha256") ==
                    old[0].get("record_sha256")
                    and document.get("previous_manifest_sha256") == old[2]
                ):
                    return PreparedLocalRelease(
                        root=target, version=approval.target_version,
                        commit=approval.target_commit,
                        wheel_sha256=approval.target_wheel_sha256,
                        record_sha256=approval.target_record_sha256,
                        manifest_sha256=observed[2],
                    )
            except (OSError, KeyError, TypeError, ValueError, LocalRecoveryError):
                continue
    except (OSError, ValueError, TypeError, LocalCutoverError):
        return None
    return None


def prepare_target_release(
    *, approval: LocalReleaseApproval, previous: Path,
    source_wheel: Path, artifacts_root: Path, config_dir: Path,
) -> PreparedLocalRelease:
    """Copy the PREVIOUS, immutable venv into a NEW release slot and install.

    Only own Runner-MCP wheel is reinstalled, with --no-index/--no-deps.
    Existing third-party dependency bytes are copied, not newly installed.
    The original release slot and its prior Python executable never change.
    """
    ci_trace = os.environ.get("RUNNER_MCP_B5_CI_ONLY") == "1"
    if ci_trace:
        # Fixed, non-sensitive booleans only; no private paths or wheel bytes.
        print("B5_CI_PREPARE_PREFLIGHT=" + repr({
            "source_slot_owner": _safe_owner_dir(previous),
            "release_parent_owner": _safe_owner_dir(previous.parent),
            "installer_custody_owner": _safe_owner_dir(artifacts_root),
            "config_owner": _safe_owner_dir(config_dir),
            "source_commit_matches": previous.name == approval.source_commit,
            "wheel_in_custody": source_wheel.is_absolute()
            and source_wheel.is_relative_to(artifacts_root),
            "target_exists": (previous.parent / approval.target_commit).exists(),
        }), flush=True)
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
    if target.exists() or target.is_symlink():
        # A previous FAILED target may be retried only after complete
        # on-disk wheel/RECORD/manifest and B2 failure-snapshot readback.
        reused = _reusable_failed_target(
            approval=approval, previous=previous, target=target,
            artifacts_root=artifacts_root, config_dir=config_dir,
        )
        if reused is None:
            raise LocalCutoverError("target release slot already exists")
        return reused
    target.mkdir(mode=0o700)
    step = "copy-venv"
    try:
        if ci_trace:
            print("B5_CI_PREPARE_STEP=" + step, flush=True)
        shutil.copytree(
            previous / "venv", target / "venv",
            symlinks=True, copy_function=shutil.copy2,
        )
        new_exe = target / "venv" / "bin" / "python"
        new_package = target / old_package.relative_to(previous)
        installer = SelfUpdatePackageInstaller(
            config_dir=config_dir, python_executable=new_exe,
        )
        step = "install-wheel"
        if ci_trace:
            print("B5_CI_PREPARE_STEP=" + step, flush=True)
        installer.install_wheel(source_wheel)
        step = "verify-imports"
        if ci_trace:
            print("B5_CI_PREPARE_STEP=" + step, flush=True)
        installer.verify_runtime()
        step = "publish-manifest"
        if ci_trace:
            print("B5_CI_PREPARE_STEP=" + step, flush=True)
        digest = installer.publish_release_manifest(
            release_root=target, source_revision=approval.target_commit,
            wheel=source_wheel, installed_package=new_package,
            expected_wheel_sha256=approval.target_wheel_sha256,
        )
        step = "verify-manifest"
        if ci_trace:
            print("B5_CI_PREPARE_STEP=" + step, flush=True)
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
    except (PackageInstallError, OSError, LocalCutoverError) as exc:
        if ci_trace:
            print("B5_CI_PREPARE_FAILURE=" + step
                  + " exception=" + type(exc).__name__, flush=True)
            # Only fixed first-party manifest denial labels are allowed;
            # never expose subprocess stderr, absolute paths or wheel bytes.
            cause = exc.__cause__
            if type(cause).__name__ == "LocalReleaseManifestError":
                safe_reasons = {
                    "release directory does not match commit",
                    "installed release layout mismatch",
                    "installer wheel pin missing",
                    "installer wheel invalid",
                    "installer wheel SHA mismatch",
                    "installer wheel RECORD invalid",
                    "installer RECORD unavailable",
                    "installed RECORD mismatch",
                    "target installed version unavailable",
                    "release wheel custody already occupied",
                    "wheel filename invalid",
                    "manifest already present",
                    "release manifest readback failed",
                    "release manifest publish failed",
                }
                reason = str(cause)
                print("B5_CI_MANIFEST_DENIAL="
                      + (reason if reason in safe_reasons else "unclassified"),
                      flush=True)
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
    read_restored: Callable[[], LocalServiceReadback],
    commit_after_health: Callable[[], None],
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
    if (not callable(read_active) or not callable(read_restored)
            or not callable(systemd) or not callable(commit_after_health)):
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
        # The target-only reader cannot attest the restored OLD release.
        # An independent caller supplies the original, exactly pinned reader.
        snapshot = read_restored()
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
        # Even a partially completed atomic drop-in operation must enter
        # the same B2 recovery transaction, not leave a mixed unit state.
        attempted_cutover = True
        _replace_dropin(
            unit_dropin, old_python=old_python, new_python=new_python,
        )
        systemd(("daemon-reload",))
        systemd(("restart", _SERVICE))
        actual = read_active()
        if (
            not _matches(actual, prepared)
            or actual.pid == previous_service.pid
            or actual.start_ticks == previous_service.start_ticks
        ):
            raise LocalCutoverError("new local service generation not attested")
        # Only the independent actor may commit both baseline metadata files;
        # on any failure the preceding B2 snapshot restores the full pair.
        _replace_starter_unit(
            unit_dropin, old_python=old_python, new_python=new_python,
        )
        systemd(("daemon-reload",))
        commit_after_health()
        return True
    except LocalNativeJobAmbiguous:
        # Rollback custody is already present; a manager job may be active.
        # Never try a second native effect before exact manager reconciliation.
        raise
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




_PRE_CUTOVER_SCHEMA = "runner-mcp/local-failed-before-cutover/v1"
_PRE_CUTOVER_PHASES = frozenset({"preflight", "source-sync", "lint", "unit", "wheel", "prepare"})


def _pre_cutover_images(config_dir: Path, dropin: Path) -> dict[str, tuple[bytes, int]]:
    """Read the same five protected preimages already used by B2."""
    return {
        name: _read_regular(path)
        for name, path in _fixed_paths(config_dir, dropin).items()
    }


def _verified_unchanged_source_and_service(
    *, source_root: Path, previous_proof: LocalReleaseProof,
    previous_service: LocalServiceReadback,
    read_restored: Callable[[], LocalServiceReadback],
) -> bool:
    from .source_control import clean_head

    try:
        if clean_head(source_root)["commit"] != previous_proof.source_revision:
            return False
        active = read_restored()
        return (
            type(active) is LocalServiceReadback
            and active.pid == previous_service.pid
            and active.start_ticks == previous_service.start_ticks
            and active.version == previous_proof.build_version
            and active.commit == previous_proof.source_revision
            and active.manifest_sha256 == previous_proof.manifest_sha256
            and active.service_healthy is True
            and active.loaded_manifest_verified is True
            and active.durable_ack is True
        )
    except (OSError, RuntimeError, TypeError, ValueError):
        return False


def _write_failed_before_cutover(
    *, manager: object, approval: LocalReleaseApproval, stage: str,
    exc: Exception, source_root: Path, unit_dropin: Path,
    previous_proof: LocalReleaseProof, previous_service: LocalServiceReadback,
    read_restored: Callable[[], LocalServiceReadback],
    preimages: dict[str, tuple[bytes, int]],
) -> bool:
    """Store a bounded, private receipt only AFTER verifying no cutover happened."""
    if stage not in _PRE_CUTOVER_PHASES:
        return False
    root = manager._package_installer.artifacts_root / approval.operation_id
    if (
        not _safe_owner_dir(root)
        or (root / "local-recovery").exists()
        or (root / "local-recovery").is_symlink()
        or (root / "failed-before-cutover.json").exists()
        or (root / "failed-before-cutover.json").is_symlink()
    ):
        return False
    try:
        paths = _fixed_paths(manager.config_dir, unit_dropin)
        if set(preimages) != set(paths) or any(
            _read_regular(path) != preimages[key]
            for key, path in paths.items()
        ):
            return False
        if not _verified_unchanged_source_and_service(
            source_root=source_root, previous_proof=previous_proof,
            previous_service=previous_service, read_restored=read_restored,
        ):
            return False
        last = getattr(manager, "_last_local_validation", ())
        profile, check_id = last if (
            type(last) is tuple and len(last) == 2
            and last[0] in {"lint", "unit"}
            and type(last[1]) is str
            and re.fullmatch(r"[0-9a-f]{32}", last[1])
        ) else ("unknown", "unknown")
        record = {
            "schema": _PRE_CUTOVER_SCHEMA,
            "operation_id": approval.operation_id,
            "source_commit": previous_proof.source_revision,
            "source_version": previous_proof.build_version,
            "source_manifest_sha256": previous_proof.manifest_sha256,
            "original_pid": previous_service.pid,
            "original_start_ticks": previous_service.start_ticks,
            "failed_stage": stage,
            "exception_type": type(exc).__name__,
            "check": profile,
            "check_job_id": check_id,
            "preimages": {
                key: {"sha256": hashlib.sha256(raw).hexdigest(), "mode": mode}
                for key, (raw, mode) in preimages.items()
            },
        }
        raw = json.dumps(record, sort_keys=True, separators=(",", ":")).encode()
        _write_once(root / "failed-before-cutover.json", raw, 0o600)
        return True
    except (OSError, ValueError, TypeError, LocalRecoveryError, AttributeError):
        return False


def verified_failed_before_cutover(
    *, config_dir: Path, approval: LocalReleaseApproval,
    previous_proof: LocalReleaseProof, source_root: Path,
    unit_dropin: Path, read_original: Callable[[], LocalServiceReadback],
) -> bool:
    """Revalidate the durable pre-cutover receipt, exact files and SAME live PID."""
    root = config_dir / "self-update-install-artifacts" / approval.operation_id
    if not _safe_owner_dir(root):
        return False
    try:
        if (root / "local-recovery").exists() or (root / "local-recovery").is_symlink():
            return False
        path = root / "failed-before-cutover.json"
        raw, mode = _read_regular(path)
        if mode != 0o600:
            return False
        data = json.loads(raw)
        paths = _fixed_paths(config_dir, unit_dropin)
        if (
            type(data) is not dict
            or data.get("schema") != _PRE_CUTOVER_SCHEMA
            or data.get("operation_id") != approval.operation_id
            or data.get("source_commit") != previous_proof.source_revision
            or data.get("source_version") != previous_proof.build_version
            or data.get("source_manifest_sha256") != previous_proof.manifest_sha256
            or data.get("failed_stage") not in _PRE_CUTOVER_PHASES
            or type(data.get("preimages")) is not dict
            or set(data["preimages"]) != set(paths)
            or type(data.get("original_pid")) is not int
            or type(data.get("original_start_ticks")) is not int
        ):
            return False
        for key, source in paths.items():
            saved = data["preimages"][key]
            content, current_mode = _read_regular(source)
            if (
                type(saved) is not dict
                or set(saved) != {"sha256", "mode"}
                or saved["sha256"] != hashlib.sha256(content).hexdigest()
                or saved["mode"] != current_mode
            ):
                return False
        from .source_control import clean_head
        if clean_head(source_root)["commit"] != previous_proof.source_revision:
            return False
        actual = read_original()
        return (
            type(actual) is LocalServiceReadback
            and actual.pid == data["original_pid"]
            and actual.start_ticks == data["original_start_ticks"]
            and actual.version == previous_proof.build_version
            and actual.commit == previous_proof.source_revision
            and actual.manifest_sha256 == previous_proof.manifest_sha256
            and actual.service_healthy is True
            and actual.loaded_manifest_verified is True
            and actual.durable_ack is True
        )
    except (OSError, RuntimeError, ValueError, KeyError, TypeError, LocalRecoveryError):
        return False


def run_independent_local_update(
    *, manager: object, approval: LocalReleaseApproval,
    previous_proof: LocalReleaseProof, previous_service: LocalServiceReadback,
    previous_slot: Path, unit_dropin: Path,
    read_active: Callable[[], LocalServiceReadback],
    read_restored: Callable[[], LocalServiceReadback],
    systemd: Callable[[tuple[str, ...]], None] = _invoke_systemd,
    admission_guard_held: bool = False,
) -> bool:
    """Full offline-build -> verify -> cutover -> metadata/ACK lifecycle.

    This method is wired to the EXISTING SelfUpdateManager local executor.
    Caller must be a process independently started by an existing systemd
    timer, not the serving Runner-MCP process. The manager retains its
    established project test profiles and durable job/journal semantics.

    A release wheel pin is verified after build; if CI wheel bytes differ,
    DENY without touching a service. Nothing silently downloads or replaces
    third-party requirements. The prior release stays unchanged.
    """
    from .self_update import (
        SELF_PROJECT,
        SelfUpdateError,
        _compatibility_contract,
    )
    from .source_control import SourceControlError, clean_head

    if (
        not isinstance(approval, LocalReleaseApproval)
        or not approval_matches_active(approval, previous_proof)
        or not independent_from_server(previous_service.pid)
    ):
        raise LocalCutoverError("independent local update baseline denied")
    if not isinstance(unit_dropin, Path) or unit_dropin.is_symlink():
        raise LocalCutoverError("local service unit unavailable")
    source_root = None
    changed_source = False
    pre_cutover_images: dict[str, tuple[bytes, int]] | None = None
    # CI-only phase diagnostics: no private path or exception message.
    b5_disposable = os.environ.get("RUNNER_MCP_B5_CI_ONLY") == "1"
    stage = "preflight"
    def trace(phase: str) -> None:
        if b5_disposable:
            print("B5_CI_STAGE=" + phase, flush=True)
    try:
        trace(stage)
        # The existing SelfUpdateManager is deliberately used rather than
        # creating a second project registry, test scheduler, or updater.
        config = manager._project_config()
        source_root = config.root.resolve(strict=True)
        if clean_head(source_root)["commit"] != previous_proof.source_revision:
            raise LocalCutoverError("local updater source baseline drift")
        baseline_contract = manager._compatibility_record()
        if baseline_contract is None:
            raise LocalCutoverError("local updater has no dependency baseline")
        if manager.tests is None:
            raise LocalCutoverError("local updater test profiles unavailable")
        # Snapshot exact bytes/modes BEFORE source sync and validation; no writes.
        pre_cutover_images = _pre_cutover_images(manager.config_dir, unit_dropin)
        guard = (
            nullcontext() if admission_guard_held
            else manager.tests.project_source_guard(SELF_PROJECT)
        )
        with guard:
            stage = "source-sync"
            trace(stage)
            manager.source.sync_project_main_commit(
                SELF_PROJECT, approval.target_commit,
            )
            changed_source = True
            if clean_head(source_root)["commit"] != approval.target_commit:
                raise LocalCutoverError("approved source revision changed")
            target_contract = _compatibility_contract(source_root)
            if target_contract != baseline_contract:
                raise LocalCutoverError("dependency change cannot self-update")
            stage = "lint"
            trace(stage)
            manager._wait_for_profile("lint")
            stage = "unit"
            trace(stage)
            manager._wait_for_profile("unit")
            stage = "wheel"
            trace(stage)
            # Reuse the already staged CI/owner wheel when present. Its
            # original bytes are checked against the exact root-issued grant
            # below; rebuilding would not necessarily reproduce the CI SHA.
            # When no owner-staged target exists, retain the previous local
            # build behavior, still denying a different SHA/RECORD.
            stage_root = (
                manager._package_installer.artifacts_root
                / approval.operation_id / "target"
            )
            if stage_root.exists() or stage_root.is_symlink():
                wheel = manager._package_installer.staged_wheel(
                    job_id=approval.operation_id, label="target",
                )
            else:
                wheel = manager._package_installer.build_wheel(
                    source_root=source_root,
                    job_id=approval.operation_id,
                    label="target",
                )
            if clean_head(source_root)["commit"] != approval.target_commit:
                raise LocalCutoverError("local candidate source changed during build")
            # Verify the exact root-issued pin BEFORE creating a new slot.
            sha = hashlib.sha256(wheel.read_bytes()).hexdigest()
            rec = _wheel_record_digest(wheel)
            if not approval_matches_target(
                approval, target_commit=approval.target_commit,
                target_version=approval.target_version,
                wheel_sha256=sha, record_sha256=rec or "",
            ):
                raise LocalCutoverError("locally built wheel differs from approved bytes")
            stage = "prepare"
            trace(stage)
            new = prepare_target_release(
                approval=approval, previous=previous_slot,
                source_wheel=wheel,
                artifacts_root=manager._package_installer.artifacts_root,
                config_dir=manager.config_dir,
            )

            def commit_verified_target() -> None:
                # The existing paired metadata files are backed up by B2,
                # before changing either. An exception triggers native
                # rollback and restoration of both unchanged preimages.
                manager._record_installed_commit(approval.target_commit)
                manager._write_compatibility_record(target_contract)
                if (
                    manager._installed_commit() != approval.target_commit
                    or manager._compatibility_record() != target_contract
                ):
                    raise LocalCutoverError("target metadata readback failed")

            stage = "cutover"
            trace(stage)
            return activate_or_rollback(
                approval=approval, previous_proof=previous_proof,
                previous_slot=previous_slot, prepared=new,
                config_dir=manager.config_dir,
                artifacts_root=manager._package_installer.artifacts_root,
                unit_dropin=unit_dropin, previous_service=previous_service,
                read_active=read_active, read_restored=read_restored,
                commit_after_health=commit_verified_target, systemd=systemd,
            )
    except LocalNativeJobAmbiguous:
        # Do not race a possibly live user-systemd manager operation with
        # source rollback; retain unit/preimage evidence for reconciliation.
        raise
    except (
        LocalCutoverError, LocalRecoveryError, PackageInstallError,
        SelfUpdateError, SourceControlError, OSError, RuntimeError,
    ) as exc:
        check = getattr(manager, "_last_local_validation", ())
        check_name, check_id = check if (
            type(check) is tuple and len(check) == 2
            and check[0] in {"lint", "unit"}
            and type(check[1]) is str
            and re.fullmatch(r"[0-9a-f]{32}", check[1])
        ) else ("unknown", "unknown")
        print(
            "LOCAL_UPDATE_FAILURE_STAGE=" + stage
            + " exception_type=" + type(exc).__name__
            + " update_job_id=" + approval.operation_id
            + " check=" + check_name + " check_job_id=" + check_id,
            flush=True,
        )
        if b5_disposable:
            print("B5_CI_FAILURE_STAGE=" + stage
                  + " exception=" + type(exc).__name__, flush=True)
        # Reconcile the canonical checkout after a proven failure/rollback,
        # without touching the old Python wheel/venv or backing up history.
        if changed_source and source_root is not None:
            try:
                manager.source.sync_project_main_commit(
                    SELF_PROJECT, previous_proof.source_revision,
                )
                if clean_head(source_root)["commit"] != previous_proof.source_revision:
                    raise LocalCutoverError("old source revision not restored")
            except (SourceControlError, OSError, LocalCutoverError) as restore:
                raise LocalCutoverError(
                    "local update failed; source rollback UNVERIFIED"
                ) from restore
        if (
            pre_cutover_images is not None
            and source_root is not None
            and _write_failed_before_cutover(
                manager=manager, approval=approval, stage=stage, exc=exc,
                source_root=source_root, unit_dropin=unit_dropin,
                previous_proof=previous_proof,
                previous_service=previous_service, read_restored=read_restored,
                preimages=pre_cutover_images,
            )
        ):
            raise LocalFailedBeforeCutover("FAILED_BEFORE_CUTOVER") from exc
        raise LocalCutoverError("local update denied or rolled back") from exc
