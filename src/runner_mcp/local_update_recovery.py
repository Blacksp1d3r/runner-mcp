"""#341 route B2: durable local release/config/metadata recovery in existing custody.

B2 does not create another watchdog, scheduler, owner, or service manager.
The later B3 hook invokes this recovery from a separate process if activation
or health fails; callback interfaces reuse the original managed systemd unit.
Do not treat preparation/rollback callbacks as proof of a running release.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import stat
from collections.abc import Callable
from pathlib import Path

from .local_release_manifest import LocalReleaseProof, _release_material
from .local_update_approval import LocalReleaseApproval, approval_matches_active

_SCHEMA = "runner-mcp/local-recovery-snapshot/v1"
_OPERATION = re.compile(r"[a-f0-9]{32}\Z")
_MAX_FILE = 1 * 1024 * 1024
_FILES = ("projects.yml", "self-update-state.json", "self-update-compatibility.json", "unit-dropin", "starter-unit")


class LocalRecoveryError(RuntimeError):
    """The original release or complete local recovery preimages are unavailable."""


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _read_regular(path: Path) -> tuple[bytes, int]:
    if not isinstance(path, Path) or not path.is_absolute():
        raise LocalRecoveryError("local recovery path invalid")
    parent = path.parent
    if parent.is_symlink() or not parent.is_dir():
        raise LocalRecoveryError("local recovery parent unsafe")
    try:
        info = path.lstat()
        if (
            not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
            or info.st_mode & (stat.S_IWGRP | stat.S_IWOTH)
            or not 1 <= info.st_size <= _MAX_FILE
        ):
            raise LocalRecoveryError("local recovery source unsafe")
        if not hasattr(os, "O_NOFOLLOW"):
            raise LocalRecoveryError("local recovery O_NOFOLLOW unavailable")
        flags = os.O_RDONLY | os.O_NOFOLLOW
        if hasattr(os, "O_CLOEXEC"):
            flags |= os.O_CLOEXEC
        with os.fdopen(os.open(path, flags), "rb") as stream:
            opened = os.fstat(stream.fileno())
            if (opened.st_dev, opened.st_ino, opened.st_size, opened.st_ctime_ns) != (
                info.st_dev, info.st_ino, info.st_size, info.st_ctime_ns
            ):
                raise LocalRecoveryError("local recovery source changed")
            data = stream.read(_MAX_FILE + 1)
            final = os.fstat(stream.fileno())
        if (
            len(data) != info.st_size
            or (final.st_dev, final.st_ino, final.st_size, final.st_ctime_ns) != (
                info.st_dev, info.st_ino, info.st_size, info.st_ctime_ns
            )
        ):
            raise LocalRecoveryError("local recovery source changed")
        return data, stat.S_IMODE(info.st_mode)
    except OSError as exc:
        raise LocalRecoveryError("local recovery source unavailable") from exc


def _fsync_dir(path: Path) -> None:
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _write_once(path: Path, data: bytes, mode: int = 0o600) -> None:
    try:
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
        if hasattr(os, "O_CLOEXEC"):
            flags |= os.O_CLOEXEC
        fd = os.open(path, flags, mode)
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fchmod(stream.fileno(), mode)
            os.fsync(stream.fileno())
        _fsync_dir(path.parent)
    except OSError as exc:
        raise LocalRecoveryError("local recovery custody write failed") from exc


def _fixed_paths(config_dir: Path, unit_dropin: Path) -> dict[str, Path]:
    if (
        not isinstance(config_dir, Path) or not config_dir.is_absolute()
        or not isinstance(unit_dropin, Path) or not unit_dropin.is_absolute()
        or unit_dropin.name.startswith(".")
        or unit_dropin.suffix != ".conf"
        or unit_dropin.parent.name != "runner-mcp.service.d"
        or unit_dropin.parent.parent.name != "user"
    ):
        raise LocalRecoveryError("local recovery target scope invalid")
    return {
        "projects.yml": config_dir / "projects.yml",
        "self-update-state.json": config_dir / "self-update-state.json",
        "self-update-compatibility.json": config_dir / "self-update-compatibility.json",
        "unit-dropin": unit_dropin,
        "starter-unit": unit_dropin.parent.parent / "runner-mcp-local-update.service",
    }


def _verified_previous_slot(slot: Path, proof: LocalReleaseProof) -> bool:
    if type(proof) is not LocalReleaseProof:
        return False
    if slot.name != proof.source_revision or not slot.is_absolute():
        return False
    # Unlike a post-activation process attestation this only validates retained
    # predecessor bytes; loaded process proof must be obtained AFTER restart.
    packages = list((slot / "venv" / "lib").glob("python*/site-packages/runner_mcp"))
    if len(packages) != 1:
        return False
    result = _release_material(slot, packages[0], proof.build_version)
    return (
        result is not None
        and result[0]["commit"] == proof.source_revision
        and result[0]["wheel_sha256"] == proof.artifact_digest
        and result[0]["record_sha256"] == proof.record_sha256
        and result[2] == proof.manifest_sha256
    )


def prepare_local_recovery(
    *, artifacts_root: Path, operation_id: str, previous_slot: Path,
    previous_proof: LocalReleaseProof, approval: LocalReleaseApproval,
    config_dir: Path, unit_dropin: Path,
) -> Path:
    """Capture immutable prior release and all five exact local preimages.

    Storage is under EXISTING SelfUpdatePackageInstaller.artifacts_root.
    The caller must stage this BEFORE changing any executable, unit or state.
    No overwrite or automatic cleanup, even when later activation succeeds.
    """
    if (
        not isinstance(operation_id, str)
        or _OPERATION.fullmatch(operation_id) is None
        or not artifacts_root.is_absolute()
        or artifacts_root.is_symlink() or not artifacts_root.is_dir()
        or not _verified_previous_slot(previous_slot, previous_proof)
        or not approval_matches_active(approval, previous_proof)
        or approval.operation_id != operation_id
    ):
        raise LocalRecoveryError("previous local release is not qualified")
    paths = _fixed_paths(config_dir, unit_dropin)
    records: dict[str, dict[str, object]] = {}
    bytes_by_name: dict[str, bytes] = {}
    for key in _FILES:
        raw, mode = _read_regular(paths[key])
        records[key] = {"sha256": _sha(raw), "size": len(raw), "mode": mode}
        bytes_by_name[key] = raw
    root = artifacts_root / operation_id / "local-recovery"
    if root.exists() or root.is_symlink():
        raise LocalRecoveryError("local rollback operation already present")
    try:
        root.mkdir(parents=True, mode=0o700, exist_ok=False)
        os.chmod(root, 0o700)
    except OSError as exc:
        raise LocalRecoveryError("local recovery custody unavailable") from exc
    # Bind the rollback to one current, proven local generation and one exact
    # on-disk service configuration. No new release/metadata writer is created.
    record = {
        "schema": _SCHEMA,
        "operation_id": operation_id,
        "previous_slot": str(previous_slot),
        "previous_commit": previous_proof.source_revision,
        "previous_version": previous_proof.build_version,
        "previous_wheel_sha256": previous_proof.artifact_digest,
        "previous_record_sha256": previous_proof.record_sha256,
        "previous_manifest_sha256": previous_proof.manifest_sha256,
        "paths": {key: str(paths[key]) for key in _FILES},
        "preimages": records,
    }
    for key in _FILES:
        _write_once(root / key, bytes_by_name[key])
    _write_once(
        root / "snapshot.json",
        (json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n").encode(),
    )
    _fsync_dir(root)
    return root


def rollback_local_release(
    *, recovery_root: Path, operation_id: str,
    expected_previous_proof: LocalReleaseProof,
    config_dir: Path, unit_dropin: Path,
    activate_existing_server: Callable[[], object],
    verify_restored_server: Callable[[LocalReleaseProof], bool],
) -> bool:
    """Restore five preimages and restart the EXISTING service on failed health.

    This is synchronous and must run under a separate authorized local hook if
    the target Python generation no longer serves. Missing journal/old wheel,
    tampered receipts or failed health => fail closed and KEEP rollback custody.
    """
    if (
        not isinstance(operation_id, str) or _OPERATION.fullmatch(operation_id) is None
        or not isinstance(recovery_root, Path) or recovery_root.name != "local-recovery"
        or recovery_root.parent.name != operation_id
        or recovery_root.is_symlink()
        or not callable(activate_existing_server)
        or not callable(verify_restored_server)
    ):
        raise LocalRecoveryError("local rollback operation invalid")
    paths = _fixed_paths(config_dir, unit_dropin)
    try:
        raw, _ = _read_regular(recovery_root / "snapshot.json")
        data = json.loads(raw)
        if (
            not isinstance(data, dict)
            or set(data) != {
                "schema", "operation_id", "previous_slot", "previous_commit",
                "previous_version", "previous_wheel_sha256", "previous_record_sha256",
                "previous_manifest_sha256", "paths", "preimages",
            }
            or data["schema"] != _SCHEMA or data["operation_id"] != operation_id
            or data["paths"] != {key: str(paths[key]) for key in _FILES}
            or set(data["preimages"]) != set(_FILES)
            or type(expected_previous_proof) is not LocalReleaseProof
            or data["previous_commit"] != expected_previous_proof.source_revision
            or data["previous_version"] != expected_previous_proof.build_version
            or data["previous_wheel_sha256"] != expected_previous_proof.artifact_digest
            or data["previous_record_sha256"] != expected_previous_proof.record_sha256
            or data["previous_manifest_sha256"] != expected_previous_proof.manifest_sha256
            or not _verified_previous_slot(
                Path(data["previous_slot"]), expected_previous_proof,
            )
        ):
            raise LocalRecoveryError("local rollback custody does not match old release")
        # Validate ALL preimages before changing ANY of the target files.
        saved: dict[str, tuple[bytes, int]] = {}
        for key in _FILES:
            original, _ = _read_regular(recovery_root / key)
            fields = data["preimages"][key]
            if (
                type(fields) is not dict or set(fields) != {"sha256", "size", "mode"}
                or _sha(original) != fields["sha256"]
                or len(original) != fields["size"]
                or type(fields["mode"]) is not int
                or fields["mode"] & 0o022 or not 0o400 <= fields["mode"] <= 0o777
            ):
                raise LocalRecoveryError("local rollback preimage altered")
            saved[key] = (original, fields["mode"])
        # Refuse symlink targets; do not follow a newly substituted unit drop-in.
        for key in _FILES:
            target = paths[key]
            if target.is_symlink() or target.parent.is_symlink():
                raise LocalRecoveryError("local rollback destination unsafe")
        for key in _FILES:
            target = paths[key]
            payload, mode = saved[key]
            temp = target.parent / f".{target.name}.{operation_id}.restore"
            _write_once(temp, payload, mode)
            os.replace(temp, target)
            _fsync_dir(target.parent)
        # Exact byte readback; never accept only a successful restart invocation.
        if any(_read_regular(paths[k])[0] != saved[k][0] for k in _FILES):
            raise LocalRecoveryError("local recovery byte readback failed")
        activate_existing_server()
        if verify_restored_server(expected_previous_proof) is not True:
            raise LocalRecoveryError("restored local generation health not attested")
        return True
    except (OSError, ValueError, TypeError, KeyError) as exc:
        raise LocalRecoveryError("local rollback unavailable") from exc
