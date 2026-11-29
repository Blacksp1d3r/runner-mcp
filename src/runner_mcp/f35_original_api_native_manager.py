# KOP | Eigenaar: Blacksp1d3r | Project: Runner-MCP | Programma: F35 | Datum: 2026-11-29 | Doel: original-owner native user-systemd evidence
"""Original-owner, read-only manager/kernel half of the existing F35 FixedHost.

This private adapter has no host discovery, public MCP tool or authority. The
AF227 owner-native file actor supplies file-CAS and custody separately. Neither
this process observation nor systemd status proves loaded artifact identity.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path

from .bounded_maintenance_executor import Generation
from .local_process_facts import _start_ticks
from .service_manager import ServiceManagerError, SystemdUserBackend

_UNIT = re.compile(r"[A-Za-z0-9_.@-]+\.service\Z")
_SOCKET = re.compile(r"socket:\[([1-9][0-9]*)\]\Z")
_NETNS = re.compile(r"net:\[([1-9][0-9]*)\]\Z")
_PROPS = (
    "LoadState", "ActiveState", "MainPID", "ControlGroup",
    "NeedDaemonReload", "Restart", "RestartForceExitStatus", "NRestarts", "Job",
)


class NativeManagerUnproved(RuntimeError):
    """A missing or unstable owner/manager/kernel fact is not an admission."""


@dataclass(frozen=True, slots=True)
class OwnerSystemdSample:
    boot: str
    generation: Generation | None
    unit_loaded: bool
    state: str
    cgroup_empty: bool
    listener: str
    pending_jobs: int
    need_daemon_reload: bool
    effective_restart: str
    force_restart_empty: bool
    restart_count: int


class OriginalOwnerUserSystemd:
    """Bound to one canonical private service, owner UID and listener port.

    Instantiation is permitted only in the owner-private operation factory;
    callers of BoundedMaintenanceExecutor cannot select these parameters.
    All effect methods are called only through its existing F35 JIT mutate().
    """

    def __init__(
        self, *, unit: str, owner_uid: int, listener_port: int,
        backend: SystemdUserBackend | None = None,
        proc_root: Path = Path("/proc"),
        cgroup_root: Path = Path("/sys/fs/cgroup"),
    ) -> None:
        if (
            type(unit) is not str or _UNIT.fullmatch(unit) is None
            or type(owner_uid) is not int or owner_uid < 0
            or type(listener_port) is not int or not 1 <= listener_port <= 65535
            or not isinstance(proc_root, Path) or not isinstance(cgroup_root, Path)
        ):
            raise ValueError("invalid privately bound owner-systemd service")
        self._unit = unit
        self._uid = owner_uid
        self._port = listener_port
        self._backend = backend or SystemdUserBackend()
        self._proc = proc_root
        self._cgroup = cgroup_root
        self._last_group: str | None = None
        self._netns: str | None = None

    def _owner(self) -> None:
        if os.geteuid() != self._uid:
            raise NativeManagerUnproved("original service owner UID mismatch")

    def _properties(self) -> dict[str, str]:
        result = self._backend._run(
            ["show", self._unit, *[f"--property={p}" for p in _PROPS], "--no-page"]
        )
        values: dict[str, str] = {}
        for line in result.stdout.splitlines():
            k, eq, v = line.partition("=")
            if eq and k in _PROPS and k not in values:
                values[k] = v
        if (
            set(values) != set(_PROPS) or values["LoadState"] != "loaded"
            or values["ActiveState"] not in ("active", "inactive")
            or values["NeedDaemonReload"] not in ("yes", "no")
            or values["Restart"] not in ("no", "on-failure")
            or values["Job"] not in ("", "0")
            or not values["NRestarts"].isascii()
            or not values["NRestarts"].isdecimal()
            or not values["MainPID"].isascii()
            or not values["MainPID"].isdecimal()
        ):
            raise NativeManagerUnproved("original systemd manager facts unavailable")
        return values

    def _boot(self) -> str:
        value = (self._proc / "sys/kernel/random/boot_id").read_text("ascii").strip()
        if re.fullmatch(r"[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}", value) is None:
            raise NativeManagerUnproved("original kernel boot identity unavailable")
        return value

    def _generation(self, pid: int, boot: str) -> Generation:
        if not 1 < pid < 2**31:
            raise NativeManagerUnproved("invalid original unit MainPID")
        path = self._proc / str(pid)
        if path.stat().st_uid != self._uid:
            raise NativeManagerUnproved("unit MainPID belongs to another owner")
        raw = (path / "stat").read_text("ascii")
        ticks = _start_ticks(raw, pid)
        if ticks != _start_ticks((path / "stat").read_text("ascii"), pid):
            raise NativeManagerUnproved("original process changed generation")
        return Generation(boot=boot, pid=pid, start_ticks=ticks)

    def _group_members(self, group: str) -> set[int]:
        if not group.startswith("/") or any(p in ("", ".", "..") for p in group[1:].split("/")):
            raise NativeManagerUnproved("invalid owner cgroup")
        root = self._cgroup.resolve(strict=True)
        candidate = root.joinpath(*group[1:].split("/"))
        # No symlink traversal through a caller-selected cgroup or service.
        current = root
        for part in group[1:].split("/"):
            current = current / part
            if current.is_symlink():
                raise NativeManagerUnproved("owner cgroup symlink changed")
        if not candidate.exists():
            return set()
        if (candidate / "cgroup.procs").is_symlink():
            raise NativeManagerUnproved("owner cgroup process file is a symlink")
        raw = (candidate / "cgroup.procs").read_text("ascii")
        if len(raw) > 131072:
            raise NativeManagerUnproved("owner cgroup membership unbounded")
        ids = raw.split()
        if any(not x.isdecimal() for x in ids):
            raise NativeManagerUnproved("owner cgroup membership invalid")
        return {int(x) for x in ids}

    def _listening_inodes(self) -> set[str]:
        result: set[str] = set()
        for name in ("tcp", "tcp6"):
            path = self._proc / "self/net" / name
            for line in path.read_text("ascii").splitlines()[1:]:
                fields = line.split()
                if len(fields) < 10 or fields[3] != "0A":
                    continue
                if int(fields[1].rsplit(":", 1)[-1], 16) == self._port:
                    result.add(fields[9])
        return result

    def _owned_socket_inodes(self, pid: int) -> set[str]:
        owned: set[str] = set()
        for fd in (self._proc / str(pid) / "fd").iterdir():
            try:
                link = os.readlink(fd)
            except FileNotFoundError:
                continue
            match = _SOCKET.fullmatch(link)
            if match:
                owned.add(match.group(1))
        return owned

    def observe(self) -> OwnerSystemdSample:
        """Actual twice-stable systemd+procfs+cgroup+port evidence, no file claim."""
        self._owner()
        try:
            before = self._properties()
            boot = self._boot()
            pid = int(before["MainPID"])
            group = before["ControlGroup"]
            if group:
                if self._last_group is not None and group != self._last_group:
                    raise NativeManagerUnproved("original unit cgroup identity drift")
                self._last_group = group
            if not group:
                group = self._last_group or ""
            if not group:
                raise NativeManagerUnproved("retired original cgroup identity unproved")
            if self._netns is not None and (
                os.readlink(self._proc / "self/ns/net") != self._netns
            ):
                raise NativeManagerUnproved("previous owner listener namespace no longer observed")
            members = self._group_members(group)
            inodes = self._listening_inodes()
            if before["ActiveState"] == "active":
                generation = self._generation(pid, boot)
                ns = os.readlink(self._proc / str(pid) / "ns/net")
                self_ns = os.readlink(self._proc / "self/ns/net")
                if _NETNS.fullmatch(ns) is None or ns != self_ns or (
                    self._netns is not None and self._netns != ns
                ):
                    raise NativeManagerUnproved("listener network namespace changed")
                self._netns = ns
                if pid not in members or not inodes or not inodes.issubset(
                    self._owned_socket_inodes(pid)
                ):
                    raise NativeManagerUnproved("owner process/port not coupled")
                listener = "owned"
                empty = False
                state = "active"
            else:
                if pid != 0 or members or inodes:
                    raise NativeManagerUnproved("inactive original service still has actors")
                generation = None
                listener = "absent"
                empty = True
                state = "inactive"
            after = self._properties()
            if after != before or boot != self._boot():
                raise NativeManagerUnproved("systemd/boot changed during observation")
            if generation is not None and self._generation(pid, boot) != generation:
                raise NativeManagerUnproved("unit process rotated during observation")
            return OwnerSystemdSample(
                boot=boot, generation=generation, unit_loaded=True, state=state,
                cgroup_empty=empty, listener=listener, pending_jobs=0,
                need_daemon_reload=before["NeedDaemonReload"] == "yes",
                effective_restart=before["Restart"],
                force_restart_empty=not before["RestartForceExitStatus"].strip(),
                restart_count=int(before["NRestarts"]),
            )
        except (OSError, ValueError, UnicodeError, ServiceManagerError) as exc:
            raise NativeManagerUnproved("native owner process evidence unavailable") from exc

    def generation_absent(self, retired: Generation) -> bool:
        """Kernel identity of exactly the previously bound process, not PID alone."""
        self._owner()
        if type(retired) is not Generation:
            raise NativeManagerUnproved("invalid retired process generation")
        try:
            if self._boot() != retired.boot:
                raise NativeManagerUnproved("boot changed; authority must rebind")
            raw = (self._proc / str(retired.pid) / "stat").read_text("ascii")
            return _start_ticks(raw, retired.pid) != retired.start_ticks
        except FileNotFoundError:
            return True
        except (OSError, ValueError, UnicodeError) as exc:
            raise NativeManagerUnproved("retired generation unavailable") from exc

    def stop(self) -> None:
        self._owner()
        self._backend.action(self._unit, "stop")

    def start(self) -> None:
        self._owner()
        self._backend.action(self._unit, "start")

    def reload_manager(self) -> None:
        self._owner()
        self._backend._run(["daemon-reload"])
