"""Private #341 original-owner two-file metadata transition candidate.

SOURCE ONLY. This is not a service, new journal, new updater, credential,
operator command or activation permit. The original, independently authenticated
A7 recovery owner must persist the same-epoch transaction and custody of both
preimages *before* an effect, revalidate each effect, and recover incomplete
pairs on restart BEFORE enabling self-update. No public CLI wires this module.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import secrets
import socket
import stat
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Protocol

_COMMIT = re.compile(r"[0-9a-f]{40}\Z")
_SHA256 = re.compile(r"[0-9a-f]{64}\Z")
_JOB = re.compile(r"[0-9a-f]{32}\Z")
_HOST = re.compile(r"[a-z0-9][a-z0-9-]{0,62}\Z")
_MAX_PREIMAGE = 64 * 1024
_STATE = "self-update-state.json"
_COMPAT = "self-update-compatibility.json"


class MetadataAdoptionDenied(RuntimeError):
    """The external native A7 transaction must not be cleared."""


@dataclass(frozen=True, slots=True)
class MetadataAdoptionLease:
    """Externally approved immutable same-campaign selector, not authority."""

    job_id: str
    target_commit: str
    owner_epoch: str
    prior_state_sha256: str
    prior_compatibility_sha256: str
    next_compatibility_sha256: str
    uid: int
    owner_hostname: str


class ExistingA7Owner(Protocol):
    """Methods PROVIDED BY the real, separately authenticated A7 owner.

    begin: durable existing A7 ARM + immutable preimage custody is already held;
    it must record this exact adoption operation for crash recovery.
    guard: actual original F30/JIT/A7 owner check before EACH write.
    paired: existing transaction retained; it must NOT clear or disarm A7.
    recover: restore BOTH externally pinned old preimages, including after crash.
    """

    def begin(self, lease: MetadataAdoptionLease) -> bool: ...
    def guard(self, lease: MetadataAdoptionLease) -> bool: ...
    def paired(self, lease: MetadataAdoptionLease) -> bool: ...
    def recover(self, lease: MetadataAdoptionLease) -> bool: ...
    def recovery_pending(self, lease: MetadataAdoptionLease) -> bool: ...


def _digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _file_bytes(directory_fd: int, name: str, uid: int) -> bytes:
    flags = os.O_RDONLY | os.O_CLOEXEC | os.O_NOFOLLOW
    try:
        fd = os.open(name, flags, dir_fd=directory_fd)
        try:
            before = os.fstat(fd)
            if (
                not stat.S_ISREG(before.st_mode)
                or before.st_uid != uid
                or before.st_nlink != 1
                or stat.S_IMODE(before.st_mode) != 0o600
                or before.st_size > _MAX_PREIMAGE
            ):
                raise MetadataAdoptionDenied("unsafe metadata preimage")
            raw = b""
            while len(raw) <= _MAX_PREIMAGE:
                part = os.read(fd, min(8192, _MAX_PREIMAGE + 1 - len(raw)))
                if not part:
                    break
                raw += part
            after = os.fstat(fd)
            if (
                len(raw) > _MAX_PREIMAGE
                or (before.st_dev, before.st_ino, before.st_mtime_ns, before.st_size)
                != (after.st_dev, after.st_ino, after.st_mtime_ns, after.st_size)
            ):
                raise MetadataAdoptionDenied("metadata preimage changed")
            # Detect pathname substitution after opening the safe inode.
            by_name = os.stat(name, dir_fd=directory_fd, follow_symlinks=False)
            if (by_name.st_dev, by_name.st_ino) != (after.st_dev, after.st_ino):
                raise MetadataAdoptionDenied("metadata pathname changed")
            return raw
        finally:
            os.close(fd)
    except (OSError, ValueError) as exc:
        raise MetadataAdoptionDenied("original metadata unavailable") from exc


def _new_temp(directory_fd: int, name: str, raw: bytes) -> tuple[str, int]:
    """Retain the original opened temp inode until EVERY cleanup finishes.

    Reusing only an inode number after close is unsafe: the filesystem may
    immediately recycle that number for a foreign replacement. The returned
    descriptor stays open through both metadata renames and A7 reconciliation.
    """
    for _ in range(3):
        temp_name = f".{name}.owner-{secrets.token_hex(12)}.tmp"
        try:
            fd = os.open(
                temp_name,
                os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                0o600,
                dir_fd=directory_fd,
            )
        except FileExistsError:
            continue
        except OSError as exc:
            raise MetadataAdoptionDenied("exclusive staging unavailable") from exc
        try:
            os.fchmod(fd, 0o600)
            # Close only a DUPLICATE after writing. The original opened inode
            # stays pinned even if another actor unlinks/replaces its pathname.
            with os.fdopen(os.dup(fd), "wb") as handle:
                handle.write(raw)
                handle.flush()
                os.fsync(handle.fileno())
            if os.fstat(fd).st_nlink != 1:
                raise MetadataAdoptionDenied("original temp inode is no longer unique")
            os.fsync(directory_fd)
            return temp_name, fd
        except (OSError, ValueError) as exc:
            try:
                _safe_temp_cleanup(directory_fd, temp_name, fd)
            finally:
                os.close(fd)
            raise MetadataAdoptionDenied("metadata stage failed") from exc
        except BaseException:
            os.close(fd)
            raise
    raise MetadataAdoptionDenied("exclusive metadata temp unavailable")


def _safe_temp_cleanup(directory_fd: int, name: str, owner_fd: int) -> None:
    """Never unlink a foreign replacement using recycled closed-inode values."""
    original = os.fstat(owner_fd)
    if (
        not stat.S_ISREG(original.st_mode)
        or original.st_nlink != 1
        or stat.S_IMODE(original.st_mode) != 0o600
    ):
        return
    try:
        current = os.stat(name, dir_fd=directory_fd, follow_symlinks=False)
        if (
            stat.S_ISREG(current.st_mode)
            and (current.st_dev, current.st_ino, current.st_uid)
            == (original.st_dev, original.st_ino, original.st_uid)
            and current.st_nlink == 1
            and stat.S_IMODE(current.st_mode) == 0o600
        ):
            os.unlink(name, dir_fd=directory_fd)
    except FileNotFoundError:
        pass



def _require_staged_inode(
    directory_fd: int, name: str, held_fd: int, owner_uid: int,
) -> None:
    """Refuse foreign pathname replacement before the owner-only rename.

    The staged FD stays open through cleanup, but rename uses a pathname.
    In the protected 0700 owner directory, validate that the pathname still
    identifies the exact originally fsynced inode before each native effect.
    This does not substitute for external A7 fencing and crash recovery.
    """
    try:
        held = os.fstat(held_fd)
        current = os.stat(name, dir_fd=directory_fd, follow_symlinks=False)
    except OSError as exc:
        raise MetadataAdoptionDenied("staged metadata inode unavailable") from exc
    if (
        not stat.S_ISREG(held.st_mode)
        or not stat.S_ISREG(current.st_mode)
        or (held.st_dev, held.st_ino, held.st_uid)
        != (current.st_dev, current.st_ino, current.st_uid)
        or held.st_uid != owner_uid
        or held.st_nlink != 1
        or current.st_nlink != 1
        or stat.S_IMODE(held.st_mode) != 0o600
        or stat.S_IMODE(current.st_mode) != 0o600
        or held.st_size != current.st_size
    ):
        raise MetadataAdoptionDenied("staged metadata pathname replaced")


def _guard(owner: ExistingA7Owner, lease: MetadataAdoptionLease) -> None:
    if owner.guard(lease) is not True:
        raise MetadataAdoptionDenied("native owner epoch or A7 recovery guard unavailable")



def recover_interrupted_original_metadata_pair(
    *,
    original_owner_config_dir: Path,
    lease: MetadataAdoptionLease,
    native_a7_owner: ExistingA7Owner,
) -> None:
    """Native A7 recovery on startup BEFORE any following update is admitted.

    An independently authenticated ORIGINAL A7 owner must already retain an
    unfinished durable exact-job transaction and both original preimage pins.
    Current F30 GO can be expired: offline native recovery uses its OWN existing
    rollback permission, never a new F30 approval. No new journal, service,
    public entry, auto-retry or clearance of any owner transaction is created.
    """
    if (
        type(lease) is not MetadataAdoptionLease
        or type(lease.uid) is not int
        or lease.uid != os.geteuid()
        or type(lease.owner_hostname) is not str
        or _HOST.fullmatch(lease.owner_hostname) is None
        or socket.gethostname().split('.', 1)[0] != lease.owner_hostname
        or type(lease.job_id) is not str
        or _JOB.fullmatch(lease.job_id) is None
        or type(lease.target_commit) is not str
        or _COMMIT.fullmatch(lease.target_commit) is None
        or type(lease.owner_epoch) is not str
        or not 1 <= len(lease.owner_epoch) <= 128
        or not all(
            type(pin) is str and _SHA256.fullmatch(pin)
            for pin in (
                lease.prior_state_sha256,
                lease.prior_compatibility_sha256,
                lease.next_compatibility_sha256,
            )
        )
        or not isinstance(original_owner_config_dir, Path)
        or not original_owner_config_dir.is_absolute()
        or original_owner_config_dir.is_symlink()
    ):
        raise MetadataAdoptionDenied("interrupted original owner recovery invalid")

    try:
        # Owner-local, durable interrupted-intent lookup, not an MCP request
        # or a caller-provided boolean. False must leave all files untouched.
        pending = native_a7_owner.recovery_pending(lease)
    except (AttributeError, OSError, TypeError, RuntimeError) as exc:
        raise MetadataAdoptionDenied(
            "original native A7 recovery intent unavailable"
        ) from exc
    if pending is not True:
        raise MetadataAdoptionDenied(
            "original native A7 has no exact interrupted transaction"
        )

    try:
        directory_fd = os.open(
            original_owner_config_dir,
            os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC,
        )
    except OSError as exc:
        raise MetadataAdoptionDenied(
            "original interrupted metadata directory unavailable"
        ) from exc
    try:
        directory_info = os.fstat(directory_fd)
        if (
            not stat.S_ISDIR(directory_info.st_mode)
            or directory_info.st_uid != lease.uid
            or stat.S_IMODE(directory_info.st_mode) != 0o700
        ):
            raise MetadataAdoptionDenied(
                "original interrupted metadata directory unqualified"
            )
        try:
            restored = native_a7_owner.recover(lease)
        except (AttributeError, OSError, TypeError, RuntimeError) as exc:
            raise MetadataAdoptionDenied(
                "native A7 reentry recovery unavailable; rollback retained"
            ) from exc
        if restored is not True:
            raise MetadataAdoptionDenied(
                "native A7 reentry recovery denied; rollback retained"
            )
        if (
            _digest(_file_bytes(directory_fd, _STATE, lease.uid))
            != lease.prior_state_sha256
            or _digest(_file_bytes(directory_fd, _COMPAT, lease.uid))
            != lease.prior_compatibility_sha256
        ):
            raise MetadataAdoptionDenied(
                "native A7 reentry recovery preimages mismatch"
            )
        try:
            os.fsync(directory_fd)
        except OSError as exc:
            raise MetadataAdoptionDenied(
                "native A7 reentry metadata durability unavailable"
            ) from exc
        # This verifies ONLY metadata. A7 must independently prove restored
        # service generation, preserve global JIT rules, and deny future jobs
        # until existing owner authority explicitly re-admits them.
    finally:
        os.close(directory_fd)


def adopt_original_metadata_pair(
    *,
    original_owner_config_dir: Path,
    lease: MetadataAdoptionLease,
    contract: dict[str, Any],
    native_a7_owner: ExistingA7Owner,
    independent_active_revision: str,
) -> None:
    """Guarded two-file adoption, using existing durable native A7 recovery.

    Never call until 0.1.241 really serves, the original independent process
    attestor verifies its wheel/epoch and native F30 has authorized *this* job.
    A power failure between renames is recovered by the existing A7 owner BEFORE
    any future update can be accepted; two POSIX renames are NOT atomic as a pair.
    """
    if (
        type(lease) is not MetadataAdoptionLease
        or type(lease.uid) is not int
        or lease.uid != os.geteuid()
        or type(lease.owner_hostname) is not str
        or _HOST.fullmatch(lease.owner_hostname) is None
        or socket.gethostname().split('.', 1)[0] != lease.owner_hostname
        or type(lease.job_id) is not str
        or _JOB.fullmatch(lease.job_id) is None
        or type(lease.target_commit) is not str
        or _COMMIT.fullmatch(lease.target_commit) is None
        or independent_active_revision != lease.target_commit
        or type(lease.owner_epoch) is not str
        or not 1 <= len(lease.owner_epoch) <= 128
        or not all(
            type(pin) is str and _SHA256.fullmatch(pin)
            for pin in (
                lease.prior_state_sha256,
                lease.prior_compatibility_sha256,
                lease.next_compatibility_sha256,
            )
        )
        or not isinstance(original_owner_config_dir, Path)
        or not original_owner_config_dir.is_absolute()
        or original_owner_config_dir.is_symlink()
        or type(contract) is not dict
        or contract.get("schema") != 1
    ):
        raise MetadataAdoptionDenied("owner or target metadata admission invalid")
    try:
        serialized_contract = json.dumps(
            contract, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
        ).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise MetadataAdoptionDenied("target compatibility schema invalid") from exc
    if _digest(serialized_contract) != lease.next_compatibility_sha256:
        raise MetadataAdoptionDenied("target compatibility contract unpinned")
    next_state = json.dumps(
        {"commit": lease.target_commit, "installed_at": datetime.now(UTC).isoformat()},
        sort_keys=True, separators=(",", ":"),
    ).encode("utf-8")

    directory = Path(original_owner_config_dir)
    if directory.is_symlink():
        raise MetadataAdoptionDenied("original configuration directory is a link")
    try:
        directory_fd = os.open(
            directory,
            os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC,
        )
    except OSError as exc:
        raise MetadataAdoptionDenied("original configuration directory unavailable") from exc
    try:
        info = os.fstat(directory_fd)
        if (
            not stat.S_ISDIR(info.st_mode)
            or info.st_uid != lease.uid
            or stat.S_IMODE(info.st_mode) != 0o700
        ):
            raise MetadataAdoptionDenied("original configuration custody invalid")
        # Read both original exact preimages BEFORE native recovery custody is invoked.
        original_state = _file_bytes(directory_fd, _STATE, lease.uid)
        original_compat = _file_bytes(directory_fd, _COMPAT, lease.uid)
        if (_digest(original_state), _digest(original_compat)) != (
            lease.prior_state_sha256, lease.prior_compatibility_sha256,
        ):
            raise MetadataAdoptionDenied("original metadata preimage not pinned")
        try:
            old_state = json.loads(original_state)
            old_compat = json.loads(original_compat)
        except (ValueError, UnicodeDecodeError) as exc:
            raise MetadataAdoptionDenied("original metadata format invalid") from exc
        if (
            not isinstance(old_state, dict)
            or not isinstance(old_state.get("commit"), str)
            or _COMMIT.fullmatch(old_state["commit"]) is None
            or not isinstance(old_compat, dict)
            or old_compat.get("schema") != 1
        ):
            raise MetadataAdoptionDenied("original metadata schema invalid")
        _guard(native_a7_owner, lease)
        # This MUST be an external A7 native durable SAME-JOB intent/custody,
        # not a new local adoption journal, memory-only boolean or a fake fixture.
        if native_a7_owner.begin(lease) is not True:
            raise MetadataAdoptionDenied("native A7 adoption custody unavailable")
        staged: list[tuple[str, int]] = []
        changed = False
        try:
            staged.append(_new_temp(directory_fd, _COMPAT, serialized_contract))
            staged.append(_new_temp(directory_fd, _STATE, next_state))
            _guard(native_a7_owner, lease)
            if (
                _digest(_file_bytes(directory_fd, _COMPAT, lease.uid))
                != lease.prior_compatibility_sha256
            ):
                raise MetadataAdoptionDenied("compatibility preimage raced")
            _require_staged_inode(directory_fd, staged[0][0], staged[0][1], lease.uid)
            os.replace(staged[0][0], _COMPAT, src_dir_fd=directory_fd, dst_dir_fd=directory_fd)
            changed = True
            os.fsync(directory_fd)
            _guard(native_a7_owner, lease)
            if _digest(_file_bytes(directory_fd, _STATE, lease.uid)) != lease.prior_state_sha256:
                raise MetadataAdoptionDenied("installed state preimage raced")
            _require_staged_inode(directory_fd, staged[1][0], staged[1][1], lease.uid)
            os.replace(staged[1][0], _STATE, src_dir_fd=directory_fd, dst_dir_fd=directory_fd)
            os.fsync(directory_fd)
            _guard(native_a7_owner, lease)
            if (
                _digest(_file_bytes(directory_fd, _COMPAT, lease.uid))
                != lease.next_compatibility_sha256
                or json.loads(_file_bytes(directory_fd, _STATE, lease.uid)).get("commit")
                != lease.target_commit
            ):
                raise MetadataAdoptionDenied("metadata post-adoption readback failed")
            if native_a7_owner.paired(lease) is not True:
                raise MetadataAdoptionDenied("native A7 paired status unavailable")
            # Paired != A7 COMMITTED; the original owner retains rollback through
            # genuine same-campaign SQL result + ACK and active B validation.
        except Exception as exc:
            if changed:
                try:
                    recovered = native_a7_owner.recover(lease)
                except (OSError, RuntimeError, TypeError, ValueError) as recovery_exc:
                    # A7 remains armed after an unverified external recovery.
                    raise MetadataAdoptionDenied(
                        "native recovery unavailable; original A7 rollback retained"
                    ) from recovery_exc
                if (
                    recovered is not True
                    or _digest(_file_bytes(directory_fd, _COMPAT, lease.uid))
                    != lease.prior_compatibility_sha256
                    or _digest(_file_bytes(directory_fd, _STATE, lease.uid))
                    != lease.prior_state_sha256
                ):
                    raise MetadataAdoptionDenied(
                        "native recovery not verified; original A7 rollback retained"
                    )
            if isinstance(exc, MetadataAdoptionDenied):
                raise
            raise MetadataAdoptionDenied(
                "original metadata adoption incomplete; native recovery retained"
            ) from exc
        finally:
            try:
                for name, held_fd in staged:
                    _safe_temp_cleanup(directory_fd, name, held_fd)
            finally:
                # Close EVERY original handle even when one cleanup refuses.
                for _name, held_fd in staged:
                    os.close(held_fd)
    finally:
        os.close(directory_fd)
