"""#341: stop accepting NEW external MCP actions during local self-update.

Reuse the original OperatorSafetyGuard; do not activate the operator's
emergency stop, which would also deny the independently authorized test job.
This is one local project-admission checkpoint, not a second issuer/lock
manager. A crashed worker leaves the HOLD in place until proven recovery.
"""
from __future__ import annotations

import os
import re
import stat
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from .operational_safety import (
    OperatorSafetyGuard,
    OperatorSafetyStatus,
)

HOLD_NAME = "self-update-admission-hold"
_JOB = re.compile(r"[0-9a-f]{32}\Z")


class LocalUpdateAdmissionError(RuntimeError):
    """External task admission is held pending local recovery."""


def _held_record(path: Path) -> str | None:
    try:
        if path.is_symlink():
            return "unsafe"
        info = path.lstat()
        if (
            not stat.S_ISREG(info.st_mode)
            or info.st_uid != os.geteuid()
            or stat.S_IMODE(info.st_mode) != 0o600
            or info.st_nlink != 1
            or not 1 <= info.st_size <= 36
            or not hasattr(os, "O_NOFOLLOW")
        ):
            return "unsafe"
        with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW), "rb") as stream:
            raw = stream.read(40)
            reopened = os.fstat(stream.fileno())
        if (
            (info.st_ino, info.st_dev, info.st_ctime_ns, info.st_size)
            != (reopened.st_ino, reopened.st_dev, reopened.st_ctime_ns, reopened.st_size)
            or len(raw) != info.st_size
        ):
            return "unsafe"
        job = raw.decode("ascii").strip()
        return job if _JOB.fullmatch(job) is not None else "unsafe"
    except FileNotFoundError:
        return None
    except (OSError, UnicodeError, ValueError):
        return "unsafe"


class LocalUpdateAdmissionSafetyGuard(OperatorSafetyGuard):
    """Existing guard, with independent worker's local-only task HOLD."""

    def __init__(self, *args, config_dir: Path, **kwargs):
        super().__init__(*args, **kwargs)
        self._local_hold_path = config_dir / HOLD_NAME

    def status(self) -> OperatorSafetyStatus:
        old = super().status()
        if _held_record(self._local_hold_path) is None:
            return old
        return OperatorSafetyStatus(
            configured=old.configured,
            stop_active=True,
            mode="read_only_local_self_update" if old.configured else old.mode,
        )


@contextmanager
def local_update_admission_hold(
    config_dir: Path, operation_id: str,
) -> Iterator[None]:
    """The owner-approved independent timer holds external task admission.

    Does not block the SAME timer's existing internal test/source runner;
    only the serving MCP reads this additional stop state.
    """
    if (
        not isinstance(config_dir, Path) or not config_dir.is_absolute()
        or not config_dir.is_dir() or config_dir.is_symlink()
        or type(operation_id) is not str or _JOB.fullmatch(operation_id) is None
        or _held_record(config_dir / HOLD_NAME) is not None
    ):
        raise LocalUpdateAdmissionError("local update admission already held")
    path = config_dir / HOLD_NAME
    fd = -1
    try:
        fd = os.open(
            path,
            os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW,
            0o600,
        )
        with os.fdopen(fd, "wb") as stream:
            fd = -1
            stream.write((operation_id + "\n").encode())
            stream.flush()
            os.fsync(stream.fileno())
        observed = path.lstat()
        if (
            stat.S_IMODE(observed.st_mode) != 0o600
            or observed.st_uid != os.geteuid() or observed.st_nlink != 1
            or _held_record(path) != operation_id
        ):
            raise LocalUpdateAdmissionError("local admission HOLD write unverified")
        yield
    finally:
        if fd >= 0:
            os.close(fd)
        # Clear only our exact original inode and operation, never an
        # independently replaced path. Otherwise leave a fail-closed HOLD.
        try:
            now = path.lstat()
            if (
                _held_record(path) == operation_id
                and (now.st_dev, now.st_ino)
                == (observed.st_dev, observed.st_ino)
            ):
                path.unlink()
                directory = os.open(config_dir, os.O_RDONLY | os.O_DIRECTORY)
                try:
                    os.fsync(directory)
                finally:
                    os.close(directory)
        except (OSError, NameError):
            pass


def clear_recovered_admission_hold(config_dir: Path) -> bool:
    """Only after independently proven restoration of one terminal job."""
    path = config_dir / HOLD_NAME
    operation = _held_record(path)
    if operation is None:
        return True
    if operation == "unsafe":
        return False
    job_path = config_dir / "self-update-jobs" / (operation + ".json")
    try:
        import json
        if job_path.is_symlink() or not job_path.is_file():
            return False
        record = json.loads(job_path.read_text(encoding="utf-8"))
        if (
            type(record) is not dict or record.get("job_id") != operation
            or record.get("state") not in {"failed", "completed"}
        ):
            return False
        before = path.lstat()
        if _held_record(path) != operation:
            return False
        after = path.lstat()
        if (before.st_dev, before.st_ino) != (after.st_dev, after.st_ino):
            return False
        path.unlink()
        return True
    except (OSError, TypeError, ValueError):
        return False
