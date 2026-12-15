"""#341: root-authorized, exact-commit healthcheck rollback drill.

The existing independent local updater detects an unhealthy generation and
restores the previous release using its ordinary B2 transaction. This pure
read-only decision never starts a job, writes a file or exposes an enable
switch through HTTP, CLI or environment variables. No drill file means
ordinary health for all releases, including experimental machines.
"""
from __future__ import annotations

import json
import os
import re
import stat
from datetime import UTC, datetime
from pathlib import Path

from .onboarding import load_env_file

DRILL_PATH = Path("/etc/runner-mcp/rollback-drill.json")
_TRUSTED_OWNER_UID = 0
_MAX_BYTES = 512
_COMMIT = re.compile(r"[a-f0-9]{40}\Z")


def _unique_pairs(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate rollback drill field")
        result[key] = value
    return result


def _owner_protected_directory(directory: Path) -> bool:
    try:
        info = directory.lstat()
        return (
            directory.is_absolute()
            and not directory.is_symlink()
            and stat.S_ISDIR(info.st_mode)
            and info.st_uid == _TRUSTED_OWNER_UID
            and info.st_mode & (stat.S_IWGRP | stat.S_IWOTH) == 0
            and info.st_mode & stat.S_ISVTX == 0
        )
    except OSError:
        return False


def _experiment_risk(config_dir: Path) -> bool:
    """Reuse the existing registered machine risk, never an HTTP/CLI flag."""
    try:
        env = config_dir / "runner-mcp.env"
        info = env.lstat()
        if (
            not stat.S_ISREG(info.st_mode)
            or info.st_uid != os.geteuid()
            or stat.S_IMODE(info.st_mode) != 0o600
            or info.st_nlink != 1
        ):
            return False
        return load_env_file(env).get("RUNNER_MCP_MACHINE_RISK") == "experiment"
    except (OSError, RuntimeError, ValueError, UnicodeError):
        return False


def rollback_drill_active(
    config_dir: Path, *, loaded_commit: str,
    path: Path = DRILL_PATH, now: datetime | None = None,
) -> bool:
    """Return True ONLY for an exact, currently-loaded, owner-pinned drill.

    The file must have exact mode 0640 and root:service-group custody.
    Read is O_NOFOLLOW, fd/name identity-stable, size bounded and duplicate
    JSON fields forbidden. A missing/malformed/mismatched/expired document
    has no effect; the updater retains sole authority over normal rollback.
    """
    if (
        not isinstance(config_dir, Path)
        or not isinstance(path, Path)
        or not path.is_absolute()
        or type(loaded_commit) is not str
        or _COMMIT.fullmatch(loaded_commit) is None
        or not _experiment_risk(config_dir)
        or not _owner_protected_directory(path.parent)
        or not hasattr(os, "O_NOFOLLOW")
    ):
        return False
    try:
        before = path.lstat()
        if (
            not stat.S_ISREG(before.st_mode)
            or before.st_uid != _TRUSTED_OWNER_UID
            or before.st_gid != os.getegid()
            or before.st_nlink != 1
            or stat.S_IMODE(before.st_mode) != 0o640
            or not 1 <= before.st_size <= _MAX_BYTES
        ):
            return False
        flags = os.O_RDONLY | os.O_NOFOLLOW
        if hasattr(os, "O_CLOEXEC"):
            flags |= os.O_CLOEXEC
        with os.fdopen(os.open(path, flags), "rb") as stream:
            opened = os.fstat(stream.fileno())
            marker = (before.st_dev, before.st_ino, before.st_size,
                      before.st_ctime_ns, before.st_mtime_ns)
            if (opened.st_dev, opened.st_ino, opened.st_size,
                opened.st_ctime_ns, opened.st_mtime_ns) != marker:
                return False
            raw = stream.read(_MAX_BYTES + 1)
            final_fd = os.fstat(stream.fileno())
        final_name = path.lstat()
        for item in (final_fd, final_name):
            if (item.st_dev, item.st_ino, item.st_size,
                item.st_ctime_ns, item.st_mtime_ns) != marker:
                return False
        if not _owner_protected_directory(path.parent):
            return False
        document = json.loads(raw, object_pairs_hook=_unique_pairs)
        if (
            type(document) is not dict
            or set(document) != {"project", "target_commit", "expires_at"}
            or any(type(v) is not str for v in document.values())
            or document["project"] != "runner-mcp"
            or document["target_commit"] != loaded_commit
        ):
            return False
        expiry = document["expires_at"]
        if not 10 <= len(expiry) <= 32 or not expiry.endswith("Z"):
            return False
        deadline = datetime.fromisoformat(expiry)
        if deadline.tzinfo is None or deadline.utcoffset() is None:
            return False
        current = now or datetime.now(UTC)
        if current.tzinfo is None or current >= deadline:
            return False
        return True
    except (OSError, ValueError, TypeError, UnicodeError, OverflowError):
        return False
