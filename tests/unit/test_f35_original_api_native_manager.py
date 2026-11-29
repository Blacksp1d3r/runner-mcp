# KOP | Eigenaar: Blacksp1d3r | Project: Runner-MCP | Programma: F35 | Datum: 2026-11-29 | Doel: native owner-systemd proof
"""Focused real Linux procfs/socket proof for the original-owner systemd half.

The temporary port is a real kernel TCP listener owned by the executing test
process. A fake service-manager STATUS is used only because the CI runner must
never mutate the original registered service. This is not AF227 P/C3 acceptance.
"""
from __future__ import annotations

import os
import socket
import sys
from types import SimpleNamespace

import pytest

from runner_mcp.bounded_maintenance_executor import Generation
from runner_mcp.f35_original_api_native_manager import (
    NativeManagerUnproved,
    OriginalOwnerUserSystemd,
)


class FixedStatusBackend:
    def __init__(self, pid: int, group: str) -> None:
        self.properties = {
            "LoadState": "loaded",
            "ActiveState": "active",
            "MainPID": str(pid),
            "ControlGroup": group,
            "NeedDaemonReload": "no",
            "Restart": "no",
            "RestartForceExitStatus": "",
            "NRestarts": "0",
            "Job": "",
        }
        self.calls: list[tuple[str, ...]] = []

    def _run(self, arguments: list[str]) -> SimpleNamespace:
        self.calls.append(tuple(arguments))
        if arguments == ["daemon-reload"]:
            return SimpleNamespace(stdout="")
        assert arguments[0] == "show"
        return SimpleNamespace(
            stdout="".join(f"{k}={v}\n" for k, v in self.properties.items())
        )

    def action(self, unit: str, action: str) -> None:
        assert unit == "example-owner.service"
        assert action in ("start", "stop")
        self.calls.append((action, unit))


pytestmark = pytest.mark.skipif(sys.platform != "linux", reason="Linux procfs required")


def _actor(tmp_path, sock: socket.socket):
    pid = os.getpid()
    group = "/disposable-test.scope"
    private = tmp_path / "disposable-test.scope"
    private.mkdir()
    (private / "cgroup.procs").write_text(f"{pid}\n", encoding="ascii")
    backend = FixedStatusBackend(pid, group)
    manager = OriginalOwnerUserSystemd(
        unit="example-owner.service", owner_uid=os.geteuid(),
        listener_port=sock.getsockname()[1], backend=backend,
        cgroup_root=tmp_path,
    )
    return manager, backend, private


def test_observe_real_pid_boot_ticks_tcp_inode_and_retirement(tmp_path):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        sock.listen(2)
        manager, backend, group = _actor(tmp_path, sock)
        observed = manager.observe()
        assert observed.generation is not None
        assert observed.generation.pid == os.getpid()
        assert observed.generation.start_ticks > 0
        assert observed.listener == "owned"
        assert observed.unit_loaded and observed.state == "active"
        assert not observed.cgroup_empty
        assert observed.pending_jobs == 0
        assert manager.generation_absent(observed.generation) is False
        asserted = Generation(
            observed.generation.boot,
            observed.generation.pid,
            observed.generation.start_ticks + 1,
        )
        assert manager.generation_absent(asserted) is True
        with pytest.raises(NativeManagerUnproved, match="boot changed"):
            manager.generation_absent(Generation(
                "00000000-0000-0000-0000-000000000000",
                observed.generation.pid, observed.generation.start_ticks,
            ))
        backend.properties["ActiveState"] = "inactive"
        backend.properties["MainPID"] = "0"
        (group / "cgroup.procs").write_text("", encoding="ascii")
    stopped = manager.observe()
    assert stopped.generation is None
    assert stopped.listener == "absent"
    assert stopped.cgroup_empty
    assert stopped.state == "inactive"


def test_native_systemd_methods_use_only_fixed_unit_and_reload(tmp_path):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        sock.listen(1)
        manager, backend, _ = _actor(tmp_path, sock)
        manager.stop()
        manager.reload_manager()
        manager.start()
    assert ("stop", "example-owner.service") in backend.calls
    assert ("daemon-reload",) in backend.calls
    assert ("start", "example-owner.service") in backend.calls


def test_refuse_wrong_owner_missing_status_and_unowned_port(tmp_path, monkeypatch):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        sock.listen(1)
        manager, backend, _ = _actor(tmp_path, sock)
        monkeypatch.setattr(manager, "_uid", os.geteuid() + 1)
        with pytest.raises(NativeManagerUnproved, match="owner UID mismatch"):
            manager.observe()
        monkeypatch.setattr(manager, "_uid", os.geteuid())
        backend.properties["Job"] = "123/stop"
        with pytest.raises(NativeManagerUnproved, match="manager facts unavailable"):
            manager.observe()
        backend.properties["Job"] = ""
        monkeypatch.setattr(manager, "_owned_socket_inodes", lambda _pid: set())
        with pytest.raises(NativeManagerUnproved, match="process/port not coupled"):
            manager.observe()


def test_retired_readback_never_accepts_changed_namespace_or_group(tmp_path):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        sock.listen(1)
        manager, backend, _ = _actor(tmp_path, sock)
        first = manager.observe()
        assert first.generation is not None
        backend.properties["ControlGroup"] = "/different-test.scope"
        with pytest.raises(NativeManagerUnproved, match="cgroup identity drift"):
            manager.observe()
        backend.properties["ControlGroup"] = "/disposable-test.scope"
        manager._netns = "net:[9999999999]"
        with pytest.raises(NativeManagerUnproved, match="namespace no longer observed"):
            manager.observe()
