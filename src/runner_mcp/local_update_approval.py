"""#341 route B2: locally owner-released exact Runner-MCP update admission.

No F35 epoch, A7, owner-port, new issuer or fleet authority is involved.
The fixed /etc/runner-mcp record is owned by root; a runner process may
READ it via an operator-provisioned group but can never publish/alter it.
Record absence or any incomplete evidence means DENY, never auto-approval.

This is an admission primitive, NOT a stand-alone update executor.
"""
from __future__ import annotations

import json
import os
import re
import stat
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path

from .local_release_manifest import LocalReleaseProof

LOCAL_APPROVAL_PATH = Path("/etc/runner-mcp/local-release-approval.json")
SCHEMA = "runner-mcp/local-release-approval/v1"
_TRUSTED_OWNER_UID = 0
_MAX_RECORD_BYTES = 4096
_SHA = re.compile(r"[0-9a-f]{64}\Z")
_COMMIT = re.compile(r"[0-9a-f]{40}\Z")
_OPERATION = re.compile(r"[0-9a-f]{32}\Z")
_VERSION = re.compile(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)\Z")
_RISK = frozenset({"low", "medium", "high"})


@dataclass(frozen=True, slots=True)
class LocalReleaseApproval:
    project: str
    operation_id: str
    source_commit: str
    source_version: str
    source_wheel_sha256: str
    source_record_sha256: str
    target_commit: str
    target_version: str
    target_wheel_sha256: str
    target_record_sha256: str
    risk_level: str
    expires_at: datetime


def _unique_pairs(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate approval field")
        result[key] = value
    return result


def _decode(raw: bytes, now: datetime) -> LocalReleaseApproval | None:
    try:
        if not raw or len(raw) > _MAX_RECORD_BYTES:
            return None
        doc = json.loads(raw, object_pairs_hook=_unique_pairs)
        keys = {
            "schema", "project", "operation_id",
            "source_commit", "source_version", "source_wheel_sha256",
            "source_record_sha256", "target_commit", "target_version",
            "target_wheel_sha256", "target_record_sha256",
            "risk_level", "expires_at",
        }
        if type(doc) is not dict or set(doc) != keys:
            return None
        if (
            doc["schema"] != SCHEMA or doc["project"] != "runner-mcp"
            or any(type(doc[field]) is not str for field in keys)
            or _OPERATION.fullmatch(doc["operation_id"]) is None
            or any(_COMMIT.fullmatch(doc[k]) is None
                   for k in ("source_commit", "target_commit"))
            or any(_SHA.fullmatch(doc[k]) is None for k in (
                "source_wheel_sha256", "source_record_sha256",
                "target_wheel_sha256", "target_record_sha256",
            ))
            or doc["source_commit"] == doc["target_commit"]
            or doc["source_wheel_sha256"] == doc["target_wheel_sha256"]
            or doc["risk_level"] not in _RISK
            or _VERSION.fullmatch(doc["source_version"]) is None
            or _VERSION.fullmatch(doc["target_version"]) is None
        ):
            return None
        source = tuple(int(p) for p in doc["source_version"].split("."))
        target = tuple(int(p) for p in doc["target_version"].split("."))
        if source[:2] != target[:2] or target[2] != source[2] + 1:
            return None
        expires = doc["expires_at"]
        if not expires.endswith("Z") or len(expires) > 32:
            return None
        deadline = datetime.fromisoformat(expires)
        if (
            deadline.tzinfo is None or now.tzinfo is None
            or not now < deadline <= now + timedelta(days=30)
        ):
            return None
        return LocalReleaseApproval(
            project="runner-mcp",
            operation_id=doc["operation_id"],
            source_commit=doc["source_commit"],
            source_version=doc["source_version"],
            source_wheel_sha256=doc["source_wheel_sha256"],
            source_record_sha256=doc["source_record_sha256"],
            target_commit=doc["target_commit"],
            target_version=doc["target_version"],
            target_wheel_sha256=doc["target_wheel_sha256"],
            target_record_sha256=doc["target_record_sha256"],
            risk_level=doc["risk_level"],
            expires_at=deadline,
        )
    except (ValueError, KeyError, TypeError, UnicodeError, OverflowError):
        return None


def _safe_owner_directory(path: Path) -> bool:
    """Fixed root-managed parent; no symlink or service-writable grant store."""
    try:
        info = path.lstat()
        return (
            stat.S_ISDIR(info.st_mode)
            and info.st_uid == _TRUSTED_OWNER_UID
            and info.st_mode & (stat.S_IWGRP | stat.S_IWOTH) == 0
            and info.st_mode & stat.S_ISVTX == 0
            and not path.is_symlink()
            and os.access(path, os.X_OK)
        )
    except OSError:
        return False


def read_local_release_approval(
    path: Path = LOCAL_APPROVAL_PATH, *,
    now: datetime | None = None,
) -> LocalReleaseApproval | None:
    """Open fixed root-owned record with O_NOFOLLOW and stable-file checks.

    A root-only WRITER record may be 0600 or 0640 to let the nonprivileged
    managed runner read it via a root-controlled group. Never read a file in
    the runner-owned .config tree as an authorization.
    """
    if (
        not isinstance(path, Path) or not path.is_absolute()
        or not _safe_owner_directory(path.parent)
        or not hasattr(os, "O_NOFOLLOW")
    ):
        return None
    try:
        before = path.lstat()
        if (
            not stat.S_ISREG(before.st_mode)
            or before.st_uid != _TRUSTED_OWNER_UID
            or before.st_nlink != 1
            or before.st_mode & 0o137 != 0  # permit 0600 or 0640 only
            or before.st_size < 1 or before.st_size > _MAX_RECORD_BYTES
        ):
            return None
        flags = os.O_RDONLY | os.O_NOFOLLOW
        if hasattr(os, "O_CLOEXEC"):
            flags |= os.O_CLOEXEC
        with os.fdopen(os.open(path, flags), "rb") as stream:
            opened = os.fstat(stream.fileno())
            expected = (before.st_dev, before.st_ino, before.st_ctime_ns,
                        before.st_size, before.st_mtime_ns)
            if (opened.st_dev, opened.st_ino, opened.st_ctime_ns,
                opened.st_size, opened.st_mtime_ns) != expected:
                return None
            raw = stream.read(_MAX_RECORD_BYTES + 1)
            final_fd = os.fstat(stream.fileno())
        final_name = path.lstat()
        for candidate in (final_fd, final_name):
            if (candidate.st_dev, candidate.st_ino, candidate.st_ctime_ns,
                candidate.st_size, candidate.st_mtime_ns) != expected:
                return None
        if not _safe_owner_directory(path.parent):
            return None
        return _decode(raw, now or datetime.now(UTC))
    except (OSError, ValueError, TypeError):
        return None


def approval_matches_active(
    approval: LocalReleaseApproval | None, proof: LocalReleaseProof | None,
) -> bool:
    """No historical self-update state or user-supplied commit is authoritative."""
    return (
        type(approval) is LocalReleaseApproval
        and type(proof) is LocalReleaseProof
        and approval.project == "runner-mcp"
        and approval.source_commit == proof.source_revision
        and approval.source_version == proof.build_version
        and approval.source_wheel_sha256 == proof.artifact_digest
        and approval.source_record_sha256 == proof.record_sha256
    )


def approval_matches_target(
    approval: LocalReleaseApproval | None,
    *, target_commit: str, target_version: str,
    wheel_sha256: str, record_sha256: str,
) -> bool:
    """Revalidate the same root-issued byte pins immediately before any write."""
    return (
        type(approval) is LocalReleaseApproval
        and approval.target_commit == target_commit
        and approval.target_version == target_version
        and approval.target_wheel_sha256 == wheel_sha256
        and approval.target_record_sha256 == record_sha256
    )




def approval_channel_available(path: Path = LOCAL_APPROVAL_PATH) -> bool:
    """Root-owned directory ready; a candidate grant is optional until start.

    If a record is present, it MUST already be valid and root-managed; a
    malformed/symlinked/expired record is not an empty authorization channel.
    A missing directory or root-ownership violation denies readiness.
    """
    if not isinstance(path, Path) or not path.is_absolute():
        return False
    if not _safe_owner_directory(path.parent):
        return False
    try:
        path.lstat()
    except FileNotFoundError:
        return True
    except OSError:
        return False
    return read_local_release_approval(path) is not None


@dataclass(frozen=True, slots=True)
class LocalExecutionReadback:
    """B3 durable result from current local systemd + health/ACK hook.

    A successful callback alone is NOT sufficient. B3 must independently
    verify its actual restart generation and job journal before returning.
    B2 checks the exact job/commit and all terminal evidence bits.
    """

    operation_id: str
    target_commit: str
    activation_verified: bool
    health_verified: bool
    durable_ack_verified: bool

    def matches(self, approval: LocalReleaseApproval, job_id: str) -> bool:
        return (
            type(approval) is LocalReleaseApproval
            and job_id == approval.operation_id == self.operation_id
            and self.target_commit == approval.target_commit
            and self.activation_verified is True
            and self.health_verified is True
            and self.durable_ack_verified is True
        )

@dataclass(frozen=True, slots=True)
class LocalApprovedUpdateExecution:
    """B3-bound executor port for the EXISTING SelfUpdateManager job machine.

    Default ABSENT. Merely providing callbacks cannot qualify local release
    identity: B2 re-reads the pinned root grant and exact active B1 proof.
    Installation and rollback probes must be supplied by the B3 first-party
    lifecycle hook before the manager advertises readiness. Original Fabric
    candidate and A7 reader ports are unchanged.
    """

    active_release_reader: Callable[[], LocalReleaseProof | None]
    installer_preflight: Callable[[], bool]
    rollback_preflight: Callable[[], bool]
    execute_approved_update: Callable[[LocalReleaseApproval, str], LocalExecutionReadback]
    approval_path: Path = LOCAL_APPROVAL_PATH

    def __post_init__(self) -> None:
        if (
            not callable(self.active_release_reader)
            or not callable(self.installer_preflight)
            or not callable(self.rollback_preflight)
            or not callable(self.execute_approved_update)
            or not isinstance(self.approval_path, Path)
            or not self.approval_path.is_absolute()
        ):
            raise ValueError("local approved update binding invalid")

    def qualified_approval(
        self,
    ) -> tuple[LocalReleaseProof, LocalReleaseApproval] | None:
        try:
            proof = self.active_release_reader()
            grant = read_local_release_approval(self.approval_path)
            if not approval_matches_active(grant, proof):
                return None
            return proof, grant
        except (OSError, RuntimeError, TypeError, ValueError, LookupError, AttributeError):
            return None

    def capability_preflight(self) -> LocalReleaseProof | None:
        """Capability, not permission for any target commit.

        The exact target candidate may not exist when the updater becomes
        READY. An approval is separately mandatory for start() and re-read
        immediately before execution by the existing job manager.
        """
        try:
            proof = self.active_release_reader()
            if (
                type(proof) is not LocalReleaseProof
                or not approval_channel_available(self.approval_path)
                or self.installer_preflight() is not True
                or self.rollback_preflight() is not True
            ):
                return None
            return proof
        except (OSError, RuntimeError, TypeError, ValueError, LookupError, AttributeError):
            return None

    def preflight(self) -> tuple[LocalReleaseProof, LocalReleaseApproval] | None:
        """Candidate-specific approval, required on EACH start() / execution."""
        qualified = self.qualified_approval()
        if qualified is None:
            return None
        if self.capability_preflight() is None:
            return None
        return qualified
