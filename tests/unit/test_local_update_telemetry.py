"""Route B3b: durable offline Fabric pulses and bounded coordinator policy."""
from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta

import pytest

from runner_mcp.local_update_telemetry import (
    CoordinationReply,
    LocalPulseError,
    LocalPulseOutbox,
    LocalServicePulse,
    LocalUpdatePulse,
    MachineRisk,
    coordinate_update,
)

BASE = "a" * 40
TARGET = "b" * 40
OP = "9" * 32
NOW = datetime(2026, 12, 14, 18, tzinfo=UTC)


def _pulse(phase="heartbeat", *, operation=None, risk=MachineRisk.MANAGED):
    return LocalUpdatePulse(
        machine="github-runner", operation_id=operation,
        phase=phase, loaded_version="0.1.249", loaded_commit=BASE,
        release_manifest_sha256="c" * 64, self_update_ready=True, risk=risk,
        from_version="0.1.249" if operation else None,
        from_commit=BASE if operation else None,
        to_version="0.1.250" if operation else None,
        to_commit=TARGET if operation else None,
        services=(
            LocalServicePulse(
                role="runner-mcp", unit="runner-mcp.service", state="active",
                pid=123, start_ticks=444,
                source_kind="release", source_identity=BASE,
                version="0.1.249", commit=BASE,
            ),
            LocalServicePulse(
                role="qualification", unit="fabric-agent-qualification.service",
                state="active", pid=456, start_ticks=999,
                source_kind="fabric-slot", source_identity="slot-f809030a",
                version="0.1.245", commit=None,
            ),
        ),
    )


def test_fabric_pulse_carries_loaded_commit_and_every_service_role():
    doc = _pulse().payload(observed_at="2026-12-14T18:00:00Z")
    assert doc["schema"] == "runner-mcp/fabric-runtime-pulse/v1"
    assert doc["loaded_version"] == "0.1.249"
    assert doc["loaded_commit"] == BASE
    assert doc["release_manifest_sha256"] == "c" * 64
    assert doc["self_update_ready"] is True
    assert doc["risk"] == "managed"
    assert len(doc["services"]) == 2
    assert doc["services"][0]["pid"] == 123
    assert doc["services"][1]["source"] == "fabric-slot"
    assert doc["services"][1]["commit"] is None


def test_bad_unproven_service_or_manifest_is_rejected():
    pulse = _pulse()
    service = pulse.services[0]
    service = LocalServicePulse(
        role=service.role, unit=service.unit, state=service.state,
        pid=123, start_ticks=None, source_kind=service.source_kind,
        source_identity=service.source_identity, version=service.version,
        commit=service.commit,
    )
    from dataclasses import replace
    with pytest.raises(LocalPulseError):
        replace(pulse, services=(service,)).payload(observed_at="now")
    with pytest.raises(LocalPulseError):
        replace(pulse, release_manifest_sha256="bad").payload(observed_at="now")


def test_outbox_persists_offline_then_flushes_only_acknowledged_prefix(tmp_path):
    root = tmp_path / "private"
    root.mkdir(mode=0o700)
    outbox = LocalPulseOutbox(root)
    assert outbox.append(_pulse("intent", operation=OP)) == 1
    assert outbox.append(_pulse("done", operation=OP)) == 2
    assert outbox.queued_count() == 2
    assert json.loads((root / "self-update-fabric-events.json").read_text())["events"][0]["phase"] == "intent"
    assert outbox.flush(lambda event: event["phase"] == "intent") == 1
    assert outbox.queued_count() == 1
    assert outbox.flush(lambda _: False) == 0
    assert outbox.queued_count() == 1
    assert outbox.flush(lambda _: True) == 1
    assert outbox.queued_count() == 0


def test_heartbeat_coalesces_but_never_drops_terminal_history(tmp_path):
    root = tmp_path / "private"
    root.mkdir(mode=0o700)
    outbox = LocalPulseOutbox(root)
    outbox.append(_pulse("intent", operation=OP))
    for _ in range(20):
        outbox.append(_pulse())
    outbox.append(_pulse("failed", operation=OP))
    assert outbox.queued_count() == 3
    assert [v["phase"] for v in json.loads(outbox.path.read_text())["events"]] == [
        "intent", "heartbeat", "failed",
    ]


def test_corrupt_or_dangling_symlink_buffer_denies_all_writes(tmp_path):
    root = tmp_path / "private"
    root.mkdir(mode=0o700)
    outbox = LocalPulseOutbox(root)
    outbox.path.symlink_to(root / "absent")
    with pytest.raises(LocalPulseError, match="symlink"):
        outbox.append(_pulse())
    outbox.path.unlink()
    outbox.path.write_text("invalid JSON")
    outbox.path.chmod(0o600)
    with pytest.raises(LocalPulseError):
        outbox.append(_pulse())


def test_no_coordinator_is_self_governing_and_unreachable_is_risk_bound():
    assert coordinate_update(
        operation_id=OP, risk=MachineRisk.PROTECTED,
        coordinators=(), timeout_seconds=5,
        now=NOW,
    )
    unreachable = lambda _operation, _seconds: None
    assert coordinate_update(
        operation_id=OP, risk=MachineRisk.EXPERIMENT,
        coordinators=[unreachable], timeout_seconds=5,
        now=NOW,
    )
    assert not coordinate_update(
        operation_id=OP, risk=MachineRisk.MANAGED,
        coordinators=[unreachable], timeout_seconds=5,
        now=NOW,
    )
    assert not coordinate_update(
        operation_id=OP, risk=MachineRisk.PROTECTED,
        coordinators=[unreachable], timeout_seconds=5,
        now=NOW,
    )


def test_hold_deny_override_experiment_and_two_peers_need_both_ok():
    ok = lambda operation, _timeout: CoordinationReply(
        operation_id=operation, decision="ok", valid_until=NOW + timedelta(minutes=5),
    )
    hold = lambda operation, _timeout: CoordinationReply(
        operation_id=operation, decision="hold", valid_until=NOW + timedelta(minutes=5),
    )
    assert not coordinate_update(
        operation_id=OP, risk=MachineRisk.EXPERIMENT,
        coordinators=[ok, hold], timeout_seconds=5, now=NOW,
    )
    assert coordinate_update(
        operation_id=OP, risk=MachineRisk.MANAGED,
        coordinators=[ok, ok], timeout_seconds=5, now=NOW,
    )
    assert not coordinate_update(
        operation_id=OP, risk=MachineRisk.PROTECTED,
        coordinators=[ok, lambda *_: None], timeout_seconds=5, now=NOW,
    )
