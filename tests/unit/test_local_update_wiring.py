"""B3b wiring tests for original heartbeat and independent one-shot launcher."""
from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

import pytest

from runner_mcp import cli
from runner_mcp import local_fabric_observer as fabric
from runner_mcp import local_update_interrupted_recovery as interrupted
from runner_mcp import local_update_starter as starter
from runner_mcp import tunnel_topology_heartbeat as heartbeat
from runner_mcp.local_release_manifest import LocalReleaseProof
from runner_mcp.local_update_approval import LocalReleaseApproval
from runner_mcp.self_update import SelfUpdateJobState, SelfUpdateManager

BASE = "a" * 40
TARGET = "b" * 40
OPERATION = "9" * 32


def test_fabric_pulse_is_optional_and_does_not_replace_aifordable_attestation():
    events = []
    observed = heartbeat.run_topology_heartbeat_once(
        Path("/virtual"),
        refresh=lambda _dir: (
            events.append("AIfordable-topology-attested")
            or {"state": "qualified", "reason": "up", "qualified": True}
        ),
        fabric_pulse=lambda _dir: events.append("Fabric-runtime-pulse") or False,
    )
    assert observed.healthy is True
    assert observed.qualified is True
    assert events == ["AIfordable-topology-attested", "Fabric-runtime-pulse"]


def test_fabric_failure_does_not_break_existing_tunnel_attestation():
    outcome = heartbeat.run_topology_heartbeat_once(
        Path("/virtual"),
        refresh=lambda _: {"state": "qualified", "reason": "pass", "qualified": True},
        fabric_pulse=lambda _: (_ for _ in ()).throw(RuntimeError("offline Fabric")),
    )
    assert outcome.healthy is True
    assert outcome.qualified is True


def test_fabric_pulse_continues_if_tunnel_attestation_is_unavailable():
    calls = []
    def unavailable(_):
        raise heartbeat.TunnelTopologyRefreshError("AIfordable unavailable")
    outcome = heartbeat.run_topology_heartbeat_once(
        Path("/virtual"),
        refresh=unavailable,
        fabric_pulse=lambda _dir: calls.append("offline-buffered") or True,
    )
    assert outcome.healthy is False
    assert calls == ["offline-buffered"]


def test_b4_fabric_clients_require_verified_agent_mcp_identity(monkeypatch):
    captured = []

    class FakeClient:
        def __init__(self, config, **kwargs):
            captured.append(kwargs)

        def _call_tool(self, name, arguments):
            assert name == "local_update_coordination_decide"
            return {
                "operation_id": arguments["operation_id"], "decision": "ok",
                "valid_until": (datetime.now(UTC) + timedelta(hours=1)).isoformat(),
            }

    settings = SimpleNamespace(
        fabric_resource_url="http://127.0.0.1:9020/mcp",
        fabric_bearer_token="t" * 40,
    )
    monkeypatch.setattr(fabric, "LocalMCPClient", FakeClient)
    monkeypatch.setattr(
        fabric, "read_private_runtime",
        lambda _: (
            SimpleNamespace(env_file=Path("/virtual/runner-mcp.env")),
            settings, None,
        ),
    )
    assert fabric.configured_fabric_pulse_sender(Path("/virtual")) is not None
    assert captured[-1]["compatibility_preflight"] is True
    assert captured[-1]["expected_component_id"] == "runner-fabric-agent-mcp"

    monkeypatch.setattr(starter, "LocalMCPClient", FakeClient)
    grant = SimpleNamespace(
        source_commit=BASE, target_commit=TARGET,
        source_version="0.1.256", target_version="0.1.257",
    )
    coordinators = starter._configured_coordinators(
        settings, {"RUNNER_MCP_UPDATE_COORDINATORS": "fabric"},
        grant, starter.MachineRisk.MANAGED,
    )
    assert len(coordinators) == 1
    reply = coordinators[0](OPERATION, 5.0)
    assert reply.decision == "ok"
    assert captured[-1]["compatibility_preflight"] is True
    assert captured[-1]["expected_component_id"] == "runner-fabric-agent-mcp"


def test_fabric_pulse_requires_manifest_verified_current_process(monkeypatch):
    cfg = Path("/virtual")
    observed = []
    monkeypatch.setattr(
        fabric, "collect_current_fabric_pulse", lambda _: None,
    )
    monkeypatch.setattr(fabric, "LocalPulseOutbox", lambda _: observed.append("outbox"))
    assert fabric.emit_current_fabric_heartbeat(cfg) is False
    assert observed == []


def test_no_approved_candidate_is_harmless_timer_tick(monkeypatch):
    settings = SimpleNamespace(
        fabric_resource_url=None, fabric_bearer_token=None,
    )
    monkeypatch.setattr(starter, "local_systemd_starter_ready", lambda: True)
    monkeypatch.setattr(
        starter, "read_private_runtime",
        lambda _: (SimpleNamespace(config_dir=Path("/virtual")), settings, None),
    )
    monkeypatch.setattr(starter, "read_local_release_approval", lambda: None)
    assert starter.run_local_starter_once(Path("/virtual")) is None


def test_serving_mcp_can_only_schedule_existing_timer_never_claim_success(monkeypatch):
    grant = SimpleNamespace(target_commit=TARGET, operation_id=OPERATION)
    monkeypatch.setattr(starter, "read_local_release_approval", lambda: grant)
    monkeypatch.setattr(starter, "local_systemd_starter_ready", lambda: True)
    command = []
    monkeypatch.setattr(
        starter.subprocess, "run",
        lambda argv, **_: command.append(argv) or SimpleNamespace(returncode=0),
    )
    result = starter.trigger_existing_local_starter(TARGET)
    assert result == {
        "state": "scheduled", "job_id": OPERATION,
        "commit": TARGET, "execution_verified": "false",
    }
    assert command == [[
        "systemctl", "--user", "--no-block",
        "start", starter.STARTER_UNIT,
    ]]
    with pytest.raises(starter.LocalCutoverError):
        starter.trigger_existing_local_starter(BASE)


def test_wrong_or_missing_active_service_is_never_accepted(monkeypatch):
    monkeypatch.setattr(starter, "_systemd_properties", lambda _: None)
    settings = SimpleNamespace(
        resource_url="http://127.0.0.1:8000/mcp",
        bearer_token="s" * 40,
    )
    monkeypatch.setattr(
        starter, "read_private_runtime",
        lambda _: (SimpleNamespace(), settings, None),
    )
    monkeypatch.setattr(starter.time, "sleep", lambda _: None)
    with pytest.raises(starter.LocalCutoverError):
        starter.current_loaded_service(
            config_dir=Path("/virtual"),
            expected_commit=BASE, expected_version="0.1.249",
            expected_manifest="c" * 64, timeout_seconds=0.01,
        )


def test_starter_capability_requires_existing_timer_and_fixed_local_unit(monkeypatch):
    monkeypatch.setattr(starter, "local_systemd_starter_ready", lambda: False)
    proof = LocalReleaseProof(
        source_revision=BASE, artifact_digest="c" * 64,
        record_sha256="d" * 64, build_version="0.1.249",
        manifest_sha256="e" * 64, serving_epoch="f" * 32,
        selected_loaded_code_sha256="0" * 64,
    )
    assert not starter.local_install_and_rollback_ready(Path("/virtual"), proof)



def test_interrupted_old_job_recovers_from_existing_b2_snapshot(tmp_path, monkeypatch):
    cfg = tmp_path / "config"
    cfg.mkdir(mode=0o700)
    job = "9" * 32
    previous = "a" * 40
    path = cfg / "self-update-install-artifacts" / job / "local-recovery"
    path.mkdir(parents=True, mode=0o700)
    payload = {
        "operation_id": job, "previous_slot": str(tmp_path / previous),
        "previous_commit": previous, "previous_version": "0.1.249",
        "previous_wheel_sha256": "c" * 64,
        "previous_record_sha256": "d" * 64,
        "previous_manifest_sha256": "e" * 64,
        "paths": {"unit-dropin": str(tmp_path / "systemd" / "unit.conf")},
    }
    (path / "snapshot.json").write_text(json.dumps(payload))
    jobs = cfg / "self-update-jobs"
    jobs.mkdir(mode=0o700)
    (jobs / f"{job}.json").write_text(json.dumps({
        "job_id": job, "commit": "b" * 40, "state": "interrupted",
    }))
    effect = []
    monkeypatch.setattr(interrupted, "_manager_job_empty", lambda: True)
    monkeypatch.setattr(interrupted, "rollback_local_release",
                        lambda **_: effect.append("b2-recovery"))
    existing_job = SimpleNamespace(state=None, finished_at=None, current_step=None)
    manager = SimpleNamespace(
        _project_config=lambda: SimpleNamespace(root=tmp_path / "checkout"),
        source=SimpleNamespace(sync_project_main_commit=lambda *_: None),
        _jobs={job: existing_job},
        _persist_job=lambda _: effect.append("durable-failed"),
    )
    from runner_mcp import cli
    monkeypatch.setattr(cli, "_local_self_update_manager", lambda _: manager)
    monkeypatch.setattr(interrupted, "clean_head",
                        lambda _: {"commit": previous})
    assert interrupted.recover_interrupted_local_cutover(
        cfg, confirm_old=lambda _: True,
    ) == 1
    assert effect == ["b2-recovery", "durable-failed"]
    assert existing_job.error_category == "interrupted_local_cutover_restored"


def test_pending_manager_job_blocks_duplicate_native_rollback(tmp_path, monkeypatch):
    cfg = tmp_path / "config"
    cfg.mkdir(mode=0o700)
    job = "9" * 32
    path = cfg / "self-update-install-artifacts" / job / "local-recovery"
    path.mkdir(parents=True)
    (path / "snapshot.json").write_text(json.dumps({
        "operation_id": job, "previous_slot": str(tmp_path / ("a" * 40)),
        "previous_commit": "a" * 40,
    }))
    jobs = cfg / "self-update-jobs"
    jobs.mkdir()
    (jobs / f"{job}.json").write_text(json.dumps({
        "job_id": job, "commit": "b" * 40, "state": "installing",
    }))
    monkeypatch.setattr(interrupted, "_manager_job_empty", lambda: False)
    calls = []
    monkeypatch.setattr(interrupted, "rollback_local_release",
                        lambda **_: calls.append("FORBIDDEN"))
    with pytest.raises(starter.LocalCutoverError, match="ambiguous"):
        interrupted.recover_interrupted_local_cutover(
            cfg, confirm_old=lambda _: True,
        )
    assert calls == []


@pytest.mark.parametrize(
    ("active", "sub", "control", "main", "unit", "expected"),
    [
        ("activating", "start", "28170", "0", starter.STARTER_UNIT, True),
        # Actual GitHub-hosted Type=oneshot: MainPID is populated, ControlPID=0.
        ("activating", "start", "0", "28170", starter.STARTER_UNIT, True),
        ("active", "running", "0", "28170", starter.STARTER_UNIT, True),
        ("activating", "start", "0", "0", starter.STARTER_UNIT, False),
        ("activating", "start", "", "0", starter.STARTER_UNIT, False),
        ("activating", "start-pre", "28170", "0", starter.STARTER_UNIT, False),
        ("activating", "auto-restart", "28170", "0", starter.STARTER_UNIT, False),
        ("inactive", "dead", "0", "0", starter.STARTER_UNIT, False),
        ("active", "exited", "0", "0", starter.STARTER_UNIT, False),
        ("activating", "start", "28170", "0", "untrusted.service", False),
    ],
)
def test_type_oneshot_activating_start_is_running_only_with_control_pid(
    monkeypatch, active, sub, control, main, unit, expected,
):
    """The target service restart must not invalidate an executing timer job."""
    from runner_mcp import local_update_starter as local
    fields = {
        "Id": unit, "ActiveState": active, "SubState": sub,
        "ControlPID": control, "MainPID": main,
    }
    output = "".join(f"{key}={value}\n" for key, value in fields.items())
    calls = []

    def observe(argv, **kwargs):
        calls.append(tuple(argv))
        assert kwargs["check"] is False
        return SimpleNamespace(returncode=0, stdout=output)

    monkeypatch.setattr(local.subprocess, "run", observe)
    assert local.local_starter_oneshot_active() is expected
    assert len(calls) == 1
    assert calls[0][-1] == local.STARTER_UNIT


def test_reboot_job_readback_does_not_interrupt_live_native_oneshot(
    tmp_path, monkeypatch,
):
    """New server generation reads, but never changes, the timer-owned receipt."""
    operation = "9" * 32
    jobs_root = tmp_path / "self-update-jobs"
    jobs_root.mkdir(mode=0o700)
    job = jobs_root / (operation + ".json")
    job.write_text(json.dumps({
        "job_id": operation, "commit": TARGET, "state": "installing",
        "created_at": datetime.now(UTC).isoformat(),
        "started_at": datetime.now(UTC).isoformat(),
        "finished_at": None, "current_step": "locally-approved-install",
    }))
    job.chmod(0o600)
    manager = object.__new__(SelfUpdateManager)
    manager.jobs_root = jobs_root
    manager._local_approved_execution = object()
    manager._jobs = {}
    manager._pending_install_transaction = lambda: None
    persistence = []
    manager._persist_job = lambda entry: persistence.append(entry)
    monkeypatch.setattr(starter, "local_starter_oneshot_active", lambda: True)

    manager._load_existing_jobs()
    assert manager._jobs[operation].state is SelfUpdateJobState.INSTALLING
    assert manager._jobs[operation].current_step == "locally-approved-install"
    assert persistence == []
    assert json.loads(job.read_text())["state"] == "installing"

    # A *completed* oneshot does not count: normal interrupted recovery
    # remains possible after a crash where no independent process survives.
    manager._jobs = {}
    monkeypatch.setattr(starter, "local_starter_oneshot_active", lambda: False)
    manager._load_existing_jobs()
    assert manager._jobs[operation].state is SelfUpdateJobState.INTERRUPTED
    assert len(persistence) == 1


@pytest.mark.parametrize("stored_state,grant_target,expected", [
    ("completed", TARGET, True),
    ("installing", TARGET, False),
    ("failed", TARGET, False),
    ("completed", BASE, False),
])
def test_consumed_grant_requires_exact_completed_receipt(
    tmp_path, stored_state, grant_target, expected,
):
    config = tmp_path / "config"
    jobs = config / "self-update-jobs"
    jobs.mkdir(parents=True, mode=0o700)
    job = jobs / f"{OPERATION}.json"
    job.write_text(json.dumps({
        "job_id": OPERATION, "commit": TARGET, "state": stored_state,
        "finished_at": datetime.now(UTC).isoformat(),
    }))
    job.chmod(0o600)
    grant = LocalReleaseApproval(
        project="runner-mcp", operation_id=OPERATION,
        source_commit=BASE, source_version="0.1.249",
        source_wheel_sha256="b" * 64, source_record_sha256="c" * 64,
        target_commit=grant_target, target_version="0.1.250",
        target_wheel_sha256="d" * 64, target_record_sha256="e" * 64,
        risk_level="low", expires_at=datetime.now(UTC) + timedelta(days=1),
    )
    proof = LocalReleaseProof(
        source_revision=TARGET, artifact_digest="d" * 64,
        record_sha256="e" * 64, build_version="0.1.250",
        manifest_sha256="f" * 64, serving_epoch="1" * 32,
        selected_loaded_code_sha256="2" * 64,
    )
    assert starter.completed_local_approval_is_already_loaded(
        config, grant, proof,
    ) is expected
    job.chmod(0o666)
    assert not starter.completed_local_approval_is_already_loaded(
        config, grant, proof,
    )


def test_timer_second_tick_does_not_replay_consumed_root_grant(tmp_path, monkeypatch):
    cfg = tmp_path / "config"
    jobs = cfg / "self-update-jobs"
    jobs.mkdir(parents=True, mode=0o700)
    receipt = jobs / (OPERATION + ".json")
    receipt.write_text(json.dumps({
        "job_id": OPERATION, "commit": TARGET, "state": "completed",
        "finished_at": datetime.now(UTC).isoformat(),
    }))
    receipt.chmod(0o600)
    grant = LocalReleaseApproval(
        project="runner-mcp", operation_id=OPERATION,
        source_commit=BASE, source_version="0.1.249",
        source_wheel_sha256="b" * 64, source_record_sha256="c" * 64,
        target_commit=TARGET, target_version="0.1.250",
        target_wheel_sha256="d" * 64, target_record_sha256="e" * 64,
        risk_level="low", expires_at=datetime.now(UTC) + timedelta(days=1),
    )
    proof = LocalReleaseProof(
        source_revision=TARGET, artifact_digest="d" * 64,
        record_sha256="e" * 64, build_version="0.1.250",
        manifest_sha256="f" * 64, serving_epoch="1" * 32,
        selected_loaded_code_sha256="2" * 64,
    )
    monkeypatch.setattr(starter, "local_systemd_starter_ready", lambda: True)
    monkeypatch.setattr(starter, "read_private_runtime",
                        lambda _: (SimpleNamespace(), SimpleNamespace(), None))
    monkeypatch.setattr(starter, "recover_interrupted_local_cutover",
                        lambda *_, **__: 0)
    monkeypatch.setattr(starter, "read_local_release_approval", lambda: grant)
    monkeypatch.setattr(starter, "_starter_proof", lambda: proof)
    monkeypatch.setattr(starter, "local_install_and_rollback_ready", lambda *_: True)
    monkeypatch.setattr(starter, "current_loaded_service",
                        lambda **_: pytest.fail("stale grant must not run native update"))
    assert starter.run_local_starter_once(cfg) is None


@pytest.mark.parametrize("receipt_state,grant_target,healthy", [
    ("failed", TARGET, True),
    ("installing", TARGET, True),
    ("failed", BASE, True),
    ("completed", TARGET, True),
    ("failed", TARGET, False),
])
def test_broken_candidate_terminal_grant_is_not_replayed(
    tmp_path, monkeypatch, receipt_state, grant_target, healthy,
):
    cfg = tmp_path / "config"
    jobs = cfg / "self-update-jobs"
    jobs.mkdir(parents=True, mode=0o700)
    receipt = jobs / (OPERATION + ".json")
    receipt.write_text(json.dumps({
        "job_id": OPERATION, "commit": TARGET, "state": receipt_state,
        "finished_at": datetime.now(UTC).isoformat(),
    }))
    receipt.chmod(0o600)
    grant = LocalReleaseApproval(
        project="runner-mcp", operation_id=OPERATION,
        source_commit=BASE, source_version="0.1.249",
        source_wheel_sha256="b" * 64, source_record_sha256="c" * 64,
        target_commit=grant_target, target_version="0.1.250",
        target_wheel_sha256="d" * 64, target_record_sha256="e" * 64,
        risk_level="low", expires_at=datetime.now(UTC) + timedelta(days=1),
    )
    proof = LocalReleaseProof(
        source_revision=BASE, artifact_digest="b" * 64,
        record_sha256="c" * 64, build_version="0.1.249",
        manifest_sha256="f" * 64, serving_epoch="1" * 32,
        selected_loaded_code_sha256="2" * 64,
    )
    monkeypatch.setattr(starter, "local_systemd_starter_ready", lambda: True)
    monkeypatch.setattr(starter, "read_private_runtime",
                        lambda _: (SimpleNamespace(), SimpleNamespace(), None))
    monkeypatch.setattr(starter, "recover_interrupted_local_cutover",
                        lambda *_, **__: 0)
    monkeypatch.setattr(starter, "read_local_release_approval", lambda: grant)
    monkeypatch.setattr(starter, "_starter_proof", lambda: proof)
    monkeypatch.setattr(starter, "local_install_and_rollback_ready", lambda *_: True)
    observed = []
    def loaded(**kwargs):
        observed.append(kwargs)
        if not healthy:
            raise starter.LocalCutoverError("old server not healthy")
        return SimpleNamespace(service_healthy=True)
    monkeypatch.setattr(starter, "current_loaded_service", loaded)
    if receipt_state == "failed" and grant_target == TARGET:
        if healthy:
            assert starter.run_local_starter_once(cfg) is False
            assert observed[0]["expected_commit"] == BASE
            assert observed[0]["expected_manifest"] == "f" * 64
        else:
            with pytest.raises(starter.LocalCutoverError):
                starter.run_local_starter_once(cfg)
    elif receipt_state == "completed" and grant_target == TARGET:
        with pytest.raises(starter.LocalCutoverError):
            starter.run_local_starter_once(cfg)
        assert observed == []
    else:
        # Nonterminal/incorrectly bound journal does not bypass the ordinary
        # update admission or falsely attest rollback. No local execution is
        # tested from this fixture.
        assert starter._terminal_local_grant_receipt(cfg, grant) is None


@pytest.mark.parametrize("return_value,expected_output", [
    (True, "LOCAL_UPDATE_STARTER=COMPLETED_DURABLE_ACK"),
    (False, "LOCAL_UPDATE_STARTER=FAILED_UPDATE_PREVIOUS_RELEASE_RESTORED"),
    (None, "LOCAL_UPDATE_STARTER=NO_APPROVED_CANDIDATE"),
])
def test_local_timer_exit_zero_only_for_terminal_safe_outcomes(
    tmp_path, monkeypatch, capsys, return_value, expected_output,
):
    monkeypatch.setattr(cli, "_config_dir", lambda _: tmp_path)
    monkeypatch.setattr(cli, "run_local_starter_once", lambda _: return_value)
    assert cli.cmd_local_update_once(SimpleNamespace(config_dir=tmp_path)) == 0
    assert expected_output in capsys.readouterr().out


def test_local_timer_unverified_rollback_must_not_exit_zero(tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "_config_dir", lambda _: tmp_path)
    def unsafe(_):
        raise starter.LocalCutoverError("native rollback unverified")
    monkeypatch.setattr(cli, "run_local_starter_once", unsafe)
    with pytest.raises(starter.LocalCutoverError, match="unverified"):
        cli.cmd_local_update_once(SimpleNamespace(config_dir=tmp_path))


def test_rollback_requires_exact_b2_preimages_and_loaded_old(
    tmp_path, monkeypatch,
):
    from runner_mcp.local_update_recovery import _fixed_paths
    unit_dir = tmp_path / "systemd" / "user"
    dropdir = unit_dir / "runner-mcp.service.d"
    dropdir.mkdir(parents=True)
    dropin = dropdir / "zzzzz-f30-0249.conf"
    cfg = tmp_path / "private"
    cfg.mkdir()
    original_paths = _fixed_paths(cfg, dropin)
    snapshot = cfg / "self-update-install-artifacts" / OPERATION / "local-recovery"
    snapshot.mkdir(parents=True)
    originals = {}
    manifest = {}
    for key, path in original_paths.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        body = (key + "-old\n").encode()
        path.write_bytes(body)
        path.chmod(0o600)
        (snapshot / key).write_bytes(body)
        (snapshot / key).chmod(0o600)
        originals[key] = str(path)
        import hashlib
        manifest[key] = {
            "sha256": hashlib.sha256(body).hexdigest(),
            "size": len(body), "mode": 0o600,
        }
    record = {
        "schema": "runner-mcp/local-recovery-snapshot/v1",
        "operation_id": OPERATION, "previous_commit": BASE,
        "previous_version": "0.1.249", "previous_wheel_sha256": "b" * 64,
        "previous_record_sha256": "c" * 64,
        "previous_manifest_sha256": "f" * 64,
        "paths": originals, "preimages": manifest,
    }
    (snapshot / "snapshot.json").write_text(json.dumps(record))
    (snapshot / "snapshot.json").chmod(0o600)
    receipts = cfg / "self-update-jobs"
    receipts.mkdir()
    (receipts / (OPERATION + ".json")).write_text(json.dumps({
        "job_id": OPERATION, "commit": TARGET, "state": "failed",
        "finished_at": datetime.now(UTC).isoformat(),
    }))
    (receipts / (OPERATION + ".json")).chmod(0o600)
    grant = LocalReleaseApproval(
        project="runner-mcp", operation_id=OPERATION,
        source_commit=BASE, source_version="0.1.249",
        source_wheel_sha256="b" * 64, source_record_sha256="c" * 64,
        target_commit=TARGET, target_version="0.1.250",
        target_wheel_sha256="d" * 64, target_record_sha256="e" * 64,
        risk_level="low", expires_at=datetime.now(UTC) + timedelta(days=1),
    )
    proof = LocalReleaseProof(
        source_revision=BASE, artifact_digest="b" * 64,
        record_sha256="c" * 64, build_version="0.1.249",
        manifest_sha256="f" * 64, serving_epoch="1" * 32,
        selected_loaded_code_sha256="2" * 64,
    )
    project = tmp_path / "checkout"
    project.mkdir()
    monkeypatch.setattr("runner_mcp.source_control.clean_head",
                        lambda _: {"commit": BASE})
    observed = []
    monkeypatch.setattr(starter, "current_loaded_service",
                        lambda **kwargs: observed.append(kwargs) or SimpleNamespace(
                            service_healthy=True))
    def verified():
        return starter.verified_failed_local_rollback(
            cfg, grant, proof, unit_dropin=dropin, source_root=project,
        )
    assert verified() is True
    assert observed[0]["expected_commit"] == BASE
    original_paths["starter-unit"].write_text("wrong release")
    assert verified() is False
    original_paths["starter-unit"].write_bytes(b"starter-unit-old\n")
    original_paths["starter-unit"].chmod(0o600)
    monkeypatch.setattr("runner_mcp.source_control.clean_head",
                        lambda _: {"commit": TARGET})
    assert verified() is False
