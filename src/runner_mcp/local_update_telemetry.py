"""#341 route B3b: resilient Fabric-facing self-update events and roster pulse.

The current AIfordable tunnel topology refresh remains independent. This
module only emits a bounded, authenticated-by-the-SENDER-ready data contract
and buffers it inside the existing private Runner-MCP config directory.
A future Fabric B4 receiver decides whether the observation is independently
verified; Runner-MCP cannot assert host identity merely from a local JSON file.

No issuer, authorization bypass, new scheduler, peer database or queue daemon.
"""
from __future__ import annotations

import fcntl
import json
import os
import re
import secrets
import stat
import time
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from enum import StrEnum
from pathlib import Path
from typing import Any

SCHEMA = "runner-mcp/fabric-runtime-pulse/v1"
OUTBOX_SCHEMA = "runner-mcp/fabric-event-outbox/v1"
OUTBOX_NAME = "self-update-fabric-events.json"
MAX_EVENTS = 128
MAX_OUTBOX_BYTES = 192 * 1024
MAX_PULSE_BYTES = 8192
_SHA40 = re.compile(r"[0-9a-f]{40}\Z")
_SHA64 = re.compile(r"[0-9a-f]{64}\Z")
_JOB = re.compile(r"[0-9a-f]{32}\Z")
_ROLE = re.compile(r"[a-z][a-z0-9._:-]{0,80}\Z")
_BUILD = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+\Z")
_SOURCE = frozenset({"release", "fabric-slot", "unknown"})
_STATE = frozenset({"active", "inactive", "failed", "activating", "unknown"})
_PHASE = frozenset({"heartbeat", "intent", "done", "failed"})


class LocalPulseError(RuntimeError):
    """Local pulse or durable buffer unavailable. No update is authorized."""


class MachineRisk(StrEnum):
    EXPERIMENT = "experiment"
    MANAGED = "managed"
    PROTECTED = "protected"


@dataclass(frozen=True, slots=True)
class LocalServicePulse:
    role: str
    unit: str
    state: str
    pid: int | None
    start_ticks: int | None
    source_kind: str
    source_identity: str
    version: str | None
    commit: str | None

    def valid(self) -> bool:
        return (
            type(self.role) is str and _ROLE.fullmatch(self.role) is not None
            and type(self.unit) is str and _ROLE.fullmatch(self.unit) is not None
            and self.state in _STATE
            and (self.pid is None or type(self.pid) is int and self.pid > 1)
            and (self.start_ticks is None or type(self.start_ticks) is int and self.start_ticks > 0)
            and (self.pid is None) == (self.start_ticks is None)
            and self.source_kind in _SOURCE
            and type(self.source_identity) is str
            and 1 <= len(self.source_identity) <= 256
            and "\x00" not in self.source_identity
            and (self.version is None or type(self.version) is str
                 and _BUILD.fullmatch(self.version) is not None)
            and (self.commit is None or type(self.commit) is str
                 and _SHA40.fullmatch(self.commit) is not None)
        )

    def public(self) -> dict[str, Any]:
        if not self.valid():
            raise LocalPulseError("service roster identity invalid")
        return {
            "role": self.role, "unit": self.unit, "state": self.state,
            "pid": self.pid, "start_ticks": self.start_ticks,
            "source": self.source_kind, "source_identity": self.source_identity,
            "version": self.version, "commit": self.commit,
        }


@dataclass(frozen=True, slots=True)
class LocalUpdatePulse:
    machine: str
    operation_id: str | None
    phase: str
    loaded_version: str
    loaded_commit: str
    release_manifest_sha256: str
    self_update_ready: bool
    risk: MachineRisk
    from_version: str | None
    from_commit: str | None
    to_version: str | None
    to_commit: str | None
    services: tuple[LocalServicePulse, ...]

    def payload(self, *, observed_at: str) -> dict[str, Any]:
        if (
            type(self.machine) is not str or _ROLE.fullmatch(self.machine) is None
            or self.phase not in _PHASE
            or type(self.loaded_version) is not str
            or _BUILD.fullmatch(self.loaded_version) is None
            or type(self.loaded_commit) is not str
            or _SHA40.fullmatch(self.loaded_commit) is None
            or type(self.release_manifest_sha256) is not str
            or _SHA64.fullmatch(self.release_manifest_sha256) is None
            or type(self.self_update_ready) is not bool
            or type(self.risk) is not MachineRisk
            or len(self.services) > 24 or not self.services
            or len({row.role for row in self.services}) != len(self.services)
            or (
                self.phase != "heartbeat"
                and (
                    type(self.operation_id) is not str
                    or _JOB.fullmatch(self.operation_id) is None
                    or type(self.from_commit) is not str
                    or _SHA40.fullmatch(self.from_commit) is None
                    or type(self.to_commit) is not str
                    or _SHA40.fullmatch(self.to_commit) is None
                    or type(self.from_version) is not str
                    or _BUILD.fullmatch(self.from_version) is None
                    or type(self.to_version) is not str
                    or _BUILD.fullmatch(self.to_version) is None
                )
            )
            or (self.phase == "heartbeat" and self.operation_id is not None)
        ):
            raise LocalPulseError("runtime pulse incomplete or unverified")
        encoded = {
            "schema": SCHEMA, "machine": self.machine,
            "phase": self.phase, "operation_id": self.operation_id,
            "observed_at": observed_at,
            "loaded_version": self.loaded_version,
            "loaded_commit": self.loaded_commit,
            "release_manifest_sha256": self.release_manifest_sha256,
            "self_update_ready": self.self_update_ready,
            "risk": self.risk.value,
            "from_version": self.from_version, "from_commit": self.from_commit,
            "to_version": self.to_version, "to_commit": self.to_commit,
            "services": [service.public() for service in self.services],
        }
        if len(json.dumps(encoded, separators=(",", ":")).encode()) > MAX_PULSE_BYTES:
            raise LocalPulseError("runtime pulse too large")
        return encoded


def _utc_stamp(now: datetime | None = None) -> str:
    stamp = now if now is not None else datetime.now(UTC)
    if stamp.tzinfo is None:
        raise LocalPulseError("pulse clock missing UTC information")
    return stamp.astimezone(UTC).isoformat().replace("+00:00", "Z")


def _safe_config(config_dir: Path) -> bool:
    try:
        info = config_dir.lstat()
        return (
            isinstance(config_dir, Path) and config_dir.is_absolute()
            and not config_dir.is_symlink() and stat.S_ISDIR(info.st_mode)
            and info.st_uid == os.geteuid()
            and stat.S_IMODE(info.st_mode) == 0o700
        )
    except (OSError, TypeError):
        return False


def _strict_pairs(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate event field")
        result[key] = value
    return result


class LocalPulseOutbox:
    """Bounded atomic replay using the EXISTING config-dir inode as flock.

    No new global lock file, scheduler, journal engine or auth credential.
    Every event is written before any outbound delivery. After a successful
    Fabric acknowledgement, only the delivered prefix is retired.
    """

    def __init__(self, config_dir: Path):
        if not _safe_config(config_dir):
            raise LocalPulseError("private local event storage unavailable")
        self.config_dir = config_dir
        self.path = config_dir / OUTBOX_NAME

    def _read(self) -> list[dict[str, Any]]:
        try:
            if self.path.is_symlink():
                raise LocalPulseError("local pulse buffer symlink forbidden")
            if not self.path.exists():
                return []
            info = self.path.lstat()
            if (
                not stat.S_ISREG(info.st_mode)
                or info.st_uid != os.geteuid()
                or info.st_nlink != 1
                or stat.S_IMODE(info.st_mode) != 0o600
                or not 1 <= info.st_size <= MAX_OUTBOX_BYTES
                or not hasattr(os, "O_NOFOLLOW")
            ):
                raise LocalPulseError("local pulse buffer ownership invalid")
            with os.fdopen(os.open(self.path, os.O_RDONLY | os.O_NOFOLLOW), "rb") as stream:
                raw = stream.read(MAX_OUTBOX_BYTES + 1)
                fd_info = os.fstat(stream.fileno())
            if (
                len(raw) != info.st_size
                or (fd_info.st_dev, fd_info.st_ino, fd_info.st_ctime_ns)
                != (info.st_dev, info.st_ino, info.st_ctime_ns)
            ):
                raise LocalPulseError("local pulse buffer changed")
            document = json.loads(raw, object_pairs_hook=_strict_pairs)
            if (
                type(document) is not dict
                or set(document) != {"schema", "events"}
                or document["schema"] != OUTBOX_SCHEMA
                or not isinstance(document["events"], list)
                or len(document["events"]) > MAX_EVENTS
                or any(type(v) is not dict or v.get("schema") != SCHEMA
                       for v in document["events"])
            ):
                raise LocalPulseError("local pulse buffer corrupted")
            return document["events"]
        except (OSError, ValueError, UnicodeError) as exc:
            raise LocalPulseError("local pulse buffer cannot be read") from exc

    def _write(self, events: list[dict[str, Any]]) -> None:
        data = (json.dumps(
            {"schema": OUTBOX_SCHEMA, "events": events},
            sort_keys=True, separators=(",", ":"),
        ) + "\n").encode()
        if len(data) > MAX_OUTBOX_BYTES or len(events) > MAX_EVENTS:
            raise LocalPulseError("local pulse buffer is full")
        temp = self.config_dir / f".{OUTBOX_NAME}.{secrets.token_hex(8)}.tmp"
        try:
            with os.fdopen(
                os.open(temp, os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW, 0o600),
                "wb",
            ) as stream:
                stream.write(data)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temp, self.path)
            fd = os.open(self.config_dir, os.O_RDONLY | os.O_DIRECTORY)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)
        except OSError as exc:
            raise LocalPulseError("local pulse buffer write failed") from exc

    def _locked(self, action: Callable[[], Any]) -> Any:
        fd = os.open(self.config_dir, os.O_RDONLY | os.O_DIRECTORY)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            if not _safe_config(self.config_dir):
                raise LocalPulseError("local pulse storage identity changed")
            return action()
        finally:
            fcntl.flock(fd, fcntl.LOCK_UN)
            os.close(fd)

    def append(self, pulse: LocalUpdatePulse) -> int:
        payload = pulse.payload(observed_at=_utc_stamp())
        def append_one() -> int:
            events = self._read()
            # Heartbeats can coalesce. Never delete an outstanding intent,
            # done or failed event merely to make room.
            if pulse.phase == "heartbeat":
                events = [row for row in events if row.get("phase") != "heartbeat"]
            if len(events) >= MAX_EVENTS:
                if pulse.phase == "heartbeat":
                    return len(events)  # preserve durable transition events
                events = [row for row in events if row.get("phase") != "heartbeat"]
            if len(events) >= MAX_EVENTS:
                raise LocalPulseError("pending update events require delivery")
            events.append(payload)
            self._write(events)
            return len(events)
        return self._locked(append_one)

    def flush(self, send: Callable[[Mapping[str, Any]], bool]) -> int:
        """Only explicit TRUE from existing Fabric sender removes an event."""
        if not callable(send):
            raise LocalPulseError("Fabric sender unavailable")
        # Never hold the local directory lock during an offline network call:
        # the update executor must still be able to append failed/intent.
        snapshot = self._locked(self._read)
        delivered = 0
        for event in snapshot:
            try:
                if send(event) is not True:
                    break
            except (OSError, RuntimeError, TypeError, ValueError, TimeoutError):
                break
            delivered += 1
        if not delivered:
            return 0
        def retire_prefix() -> int:
            current = self._read()
            if current[:delivered] != snapshot[:delivered]:
                return 0  # changed buffer: never discard unacknowledged events
            self._write(current[delivered:])
            return delivered
        return self._locked(retire_prefix)

    def queued_count(self) -> int:
        return self._locked(lambda: len(self._read()))


@dataclass(frozen=True, slots=True)
class CoordinationReply:
    operation_id: str
    decision: str  # ok, hold, deny
    valid_until: datetime

    def valid(self, operation_id: str, now: datetime) -> bool:
        return (
            self.operation_id == operation_id
            and self.decision in {"ok", "hold", "deny"}
            and self.valid_until.tzinfo is not None
            and now < self.valid_until <= now + timedelta(hours=24)
        )


def coordinate_update(
    *, operation_id: str, risk: MachineRisk,
    coordinators: Iterable[Callable[[str, float], CoordinationReply | None]],
    timeout_seconds: float,
    now: datetime | None = None,
) -> bool:
    """Coordinator MAY delay/deny but cannot install, issue or rollback.

    No configured coordinator = local autonomous update. Experiment may
    continue after timeout; managed/protected deny on any missing answer.
    All configured peers must OK, regardless of earlier peer decisions.
    """
    if (
        type(operation_id) is not str or _JOB.fullmatch(operation_id) is None
        or type(risk) is not MachineRisk
        or type(timeout_seconds) not in (int, float)
        or not 1 <= timeout_seconds <= 300
    ):
        raise LocalPulseError("coordinator timeout or identity invalid")
    peers = list(coordinators)
    if len(peers) > 2 or any(not callable(peer) for peer in peers):
        raise LocalPulseError("invalid configured coordinator")
    if not peers:
        return True
    when = now or datetime.now(UTC)
    missing = False
    deadline = time.monotonic() + timeout_seconds
    for ask in peers:
        available = deadline - time.monotonic()
        if available <= 0:
            missing = True
            continue
        try:
            # Existing network adapter MUST enforce this timeout itself.
            answer = ask(operation_id, available)
        except (OSError, RuntimeError, TypeError, ValueError, TimeoutError):
            answer = None
        if time.monotonic() > deadline:
            answer = None
        if answer is None:
            missing = True
        elif (
            type(answer) is not CoordinationReply
            or not answer.valid(operation_id, when)
            or answer.decision != "ok"
        ):
            return False
    return not missing or risk is MachineRisk.EXPERIMENT
