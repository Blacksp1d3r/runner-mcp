"""The original four hook phases wrap optional coordination and one local effect."""
from __future__ import annotations

from contextlib import contextmanager
from datetime import UTC, datetime, timedelta

import pytest

from runner_mcp.local_update_approval import LocalReleaseApproval
from runner_mcp.local_update_hooks import (
    ExistingUpdateHooks,
    HookedLocalUpdateDenied,
    run_coordinated_local_update,
)
from runner_mcp.local_update_telemetry import (
    CoordinationReply,
    LocalServicePulse,
    LocalUpdatePulse,
    MachineRisk,
)

OP = "9" * 32
BASE = "a" * 40
TARGET = "b" * 40


def _pulse(phase, *, operation=None):
    return LocalUpdatePulse(
        machine="github-runner", operation_id=operation,
        phase=phase, loaded_version="0.1.249", loaded_commit=BASE,
        release_manifest_sha256="1" * 64, self_update_ready=True,
        risk=MachineRisk.MANAGED,
        from_version="0.1.249" if operation else None,
        from_commit=BASE if operation else None,
        to_version="0.1.250" if operation else None,
        to_commit=TARGET if operation else None,
        services=(LocalServicePulse(
            role="runner-mcp", unit="runner-mcp.service", state="active",
            pid=11, start_ticks=99, source_kind="release",
            source_identity=BASE, version="0.1.249", commit=BASE,
        ),),
    )


def _grant():
    return LocalReleaseApproval(
        project="runner-mcp", operation_id=OP,
        source_commit=BASE, source_version="0.1.249",
        source_wheel_sha256="c" * 64, source_record_sha256="d" * 64,
        target_commit=TARGET, target_version="0.1.250",
        target_wheel_sha256="e" * 64, target_record_sha256="f" * 64,
        risk_level="low", expires_at=datetime.now(UTC) + timedelta(days=1),
    )


def _hooks(events):
    return ExistingUpdateHooks(
        task_start=lambda *_: events.append("taak.start"),
        action_before=lambda *_: events.append("actie.voor"),
        action_after=lambda *_: events.append("actie.na"),
        task_end=lambda *_: events.append("taak.einde"),
    )


@contextmanager
def _hold(events):
    events.append("admission-closed")
    try:
        yield
    finally:
        events.append("admission-open")


def test_no_coordinator_auto_and_durable_intent_done_order(tmp_path):
    from runner_mcp.local_update_telemetry import LocalPulseOutbox
    root = tmp_path / "private"
    root.mkdir(mode=0o700)
    outbox = LocalPulseOutbox(root)
    events = []
    def execute(_):
        assert outbox.queued_count() == 1
        events.append("native-executor")
        return True
    assert run_coordinated_local_update(
        approval=_grant(), risk=MachineRisk.EXPERIMENT,
        hooks=_hooks(events), outbox=outbox,
        pulse=lambda phase, approval: _pulse(phase, operation=approval.operation_id),
        hold_new_jobs=lambda: _hold(events), execute_independent=execute,
    )
    assert events == [
        "taak.start", "admission-closed", "actie.voor",
        "native-executor", "actie.na", "admission-open", "taak.einde",
    ]
    assert [v["phase"] for v in outbox._read()] == ["intent", "done"]


def test_configured_coordinator_sees_flushed_intent_before_decision(tmp_path):
    from runner_mcp.local_update_telemetry import LocalPulseOutbox
    root = tmp_path / "private"
    root.mkdir(mode=0o700)
    outbox = LocalPulseOutbox(root)
    sent = []
    events = []

    def send(event):
        sent.append(event["phase"])
        return True

    def decide(op, _seconds):
        assert sent == ["intent"]
        assert outbox.queued_count() == 0
        events.append("coordinator-asked-after-intent")
        return CoordinationReply(
            operation_id=op, decision="ok",
            valid_until=datetime.now(UTC) + timedelta(hours=1),
        )

    assert run_coordinated_local_update(
        approval=_grant(), risk=MachineRisk.MANAGED,
        hooks=_hooks(events), outbox=outbox,
        pulse=lambda phase, approval: _pulse(phase, operation=approval.operation_id),
        hold_new_jobs=lambda: _hold(events),
        execute_independent=lambda *_: events.append("native-executor") or True,
        coordinators=[decide],
        flush_outbox=lambda: outbox.flush(send),
    )
    assert sent == ["intent", "done"]
    assert events == [
        "taak.start", "admission-closed", "coordinator-asked-after-intent",
        "actie.voor", "native-executor", "actie.na", "admission-open",
        "taak.einde",
    ]
    assert outbox._read() == []


def test_committed_update_survives_done_flush_failure(tmp_path):
    from runner_mcp.local_update_telemetry import LocalPulseOutbox
    root = tmp_path / "private"
    root.mkdir(mode=0o700)
    outbox = LocalPulseOutbox(root)
    flush_calls = []

    def flush():
        flush_calls.append(len(flush_calls))
        if len(flush_calls) == 1:
            assert outbox.flush(lambda _: True) == 1
            return 1
        raise RuntimeError("Fabric unavailable after commit")

    def decide(op, _seconds):
        return CoordinationReply(
            operation_id=op, decision="ok",
            valid_until=datetime.now(UTC) + timedelta(hours=1),
        )

    assert run_coordinated_local_update(
        approval=_grant(), risk=MachineRisk.MANAGED,
        hooks=_hooks([]), outbox=outbox,
        pulse=lambda phase, approval: _pulse(phase, operation=approval.operation_id),
        hold_new_jobs=lambda: _hold([]),
        execute_independent=lambda *_: True,
        coordinators=[decide],
        flush_outbox=flush,
    )
    assert flush_calls == [0, 1]
    assert [v["phase"] for v in outbox._read()] == ["done"]


def test_no_coordinator_never_flushes_online(tmp_path):
    from runner_mcp.local_update_telemetry import LocalPulseOutbox
    root = tmp_path / "private"
    root.mkdir(mode=0o700)
    outbox = LocalPulseOutbox(root)

    def forbidden_flush():
        raise AssertionError("local-only update must not require Fabric online")

    assert run_coordinated_local_update(
        approval=_grant(), risk=MachineRisk.PROTECTED,
        hooks=_hooks([]), outbox=outbox,
        pulse=lambda phase, approval: _pulse(phase, operation=approval.operation_id),
        hold_new_jobs=lambda: _hold([]),
        execute_independent=lambda *_: True,
        flush_outbox=forbidden_flush,
    )


def test_failed_intent_flush_cannot_skip_coordinator_denial(tmp_path):
    from runner_mcp.local_update_telemetry import LocalPulseOutbox
    root = tmp_path / "private"
    root.mkdir(mode=0o700)
    outbox = LocalPulseOutbox(root)
    calls = []
    with pytest.raises(HookedLocalUpdateDenied):
        run_coordinated_local_update(
            approval=_grant(), risk=MachineRisk.MANAGED,
            hooks=_hooks(calls), outbox=outbox,
            pulse=lambda phase, approval: _pulse(phase, operation=approval.operation_id),
            hold_new_jobs=lambda: _hold(calls),
            execute_independent=lambda *_: calls.append("FORBIDDEN"),
            coordinators=[lambda *_: None],
            flush_outbox=lambda: outbox.flush(lambda _: False),
        )
    assert "FORBIDDEN" not in calls
    assert [v["phase"] for v in outbox._read()] == ["intent", "failed"]


def test_protected_hold_never_enters_native_execution(tmp_path):
    from runner_mcp.local_update_telemetry import LocalPulseOutbox
    root = tmp_path / "private"
    root.mkdir(mode=0o700)
    outbox = LocalPulseOutbox(root)
    calls = []
    hold = lambda op, _seconds: CoordinationReply(
        operation_id=op, decision="hold",
        valid_until=datetime.now(UTC) + timedelta(hours=1),
    )
    with pytest.raises(HookedLocalUpdateDenied):
        run_coordinated_local_update(
            approval=_grant(), risk=MachineRisk.PROTECTED,
            hooks=_hooks(calls), outbox=outbox,
            pulse=lambda phase, approval: _pulse(phase, operation=approval.operation_id),
            hold_new_jobs=lambda: _hold(calls),
            execute_independent=lambda *_: calls.append("FORBIDDEN"),
            coordinators=[hold],
        )
    assert "FORBIDDEN" not in calls
    assert [v["phase"] for v in outbox._read()] == ["intent", "failed"]
    assert calls[-1] == "taak.einde"


@pytest.mark.parametrize("failure", ["done-pulse", "done-buffer", "action-after", "task-end"])
def test_committed_native_update_cannot_be_failed_by_telemetry(
    tmp_path, monkeypatch, failure,
):
    from runner_mcp.local_update_telemetry import LocalPulseOutbox
    root = tmp_path / "private"
    root.mkdir(mode=0o700)
    outbox = LocalPulseOutbox(root)
    original_append = outbox.append
    called = []

    def append(value):
        if failure == "done-buffer" and value.phase == "done":
            raise RuntimeError("offline reporting buffer")
        return original_append(value)

    monkeypatch.setattr(outbox, "append", append)

    def report(phase, _approval):
        if failure == "done-pulse" and phase == "done":
            raise RuntimeError("offline reporting source")
        return _pulse(phase, operation=OP)

    def post_hook(phase):
        if failure == phase:
            raise RuntimeError("audit sink offline")

    hooks = ExistingUpdateHooks(
        task_start=lambda *_: None,
        action_before=lambda *_: None,
        action_after=lambda *_: post_hook("action-after"),
        task_end=lambda *_: post_hook("task-end"),
    )
    assert run_coordinated_local_update(
        approval=_grant(), risk=MachineRisk.EXPERIMENT,
        hooks=hooks, outbox=outbox, pulse=report,
        hold_new_jobs=lambda: _hold([]),
        execute_independent=lambda *_: called.append("committed") or True,
    )
    assert called == ["committed"]
    assert outbox._read()[0]["phase"] == "intent"
    assert all(v["phase"] != "failed" for v in outbox._read())
