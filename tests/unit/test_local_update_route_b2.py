"""Route B2 exact local approval and durable local rollback negative controls."""
from __future__ import annotations

import json
import os
import threading
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import pytest

from runner_mcp import local_update_approval as admission
from runner_mcp import local_update_recovery as recovery
from runner_mcp.local_release_manifest import LocalReleaseProof
from runner_mcp.self_update import SelfUpdateError, SelfUpdateJobState, SelfUpdateManager

BASE = "a" * 40
TARGET = "b" * 40
WHEEL_BASE = "c" * 64
WHEEL_TARGET = "d" * 64
RECORD_BASE = "e" * 64
RECORD_TARGET = "f" * 64
NOW = datetime(2026, 12, 14, 17, tzinfo=UTC)
PROOF = LocalReleaseProof(
    source_revision=BASE, artifact_digest=WHEEL_BASE,
    record_sha256=RECORD_BASE, build_version="0.1.248",
    manifest_sha256="1" * 64, serving_epoch="2" * 32,
    selected_loaded_code_sha256="3" * 64,
)


def _grant() -> dict[str, str]:
    return {
        "schema": admission.SCHEMA, "project": "runner-mcp",
        "operation_id": "9" * 32,
        "source_commit": BASE, "source_version": "0.1.248",
        "source_wheel_sha256": WHEEL_BASE,
        "source_record_sha256": RECORD_BASE,
        "target_commit": TARGET, "target_version": "0.1.249",
        "target_wheel_sha256": WHEEL_TARGET,
        "target_record_sha256": RECORD_TARGET,
        "risk_level": "low",
        "expires_at": (NOW + timedelta(hours=4)).isoformat().replace("+00:00", "Z"),
    }


def _owner_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, grant=None) -> Path:
    monkeypatch.setattr(admission, "_TRUSTED_OWNER_UID", os.getuid())
    root = tmp_path / "trusted"
    root.mkdir(mode=0o700)
    path = root / "local-release-approval.json"
    path.write_text(json.dumps(grant if grant is not None else _grant()))
    path.chmod(0o640)
    return path


def test_root_managed_grant_validates_exact_source_and_target(tmp_path, monkeypatch):
    file = _owner_file(tmp_path, monkeypatch)
    approved = admission.read_local_release_approval(file, now=NOW)
    assert approved is not None
    assert admission.approval_matches_active(approved, PROOF)
    assert admission.approval_matches_target(
        approved, target_commit=TARGET, target_version="0.1.249",
        wheel_sha256=WHEEL_TARGET, record_sha256=RECORD_TARGET,
    )
    assert not admission.approval_matches_target(
        approved, target_commit=TARGET, target_version="0.1.249",
        wheel_sha256="0" * 64, record_sha256=RECORD_TARGET,
    )
    assert not admission.approval_matches_active(
        approved,
        LocalReleaseProof(
            source_revision=BASE, artifact_digest="0" * 64,
            record_sha256=RECORD_BASE, build_version="0.1.248",
            manifest_sha256="1" * 64, serving_epoch="2" * 32,
            selected_loaded_code_sha256="3" * 64,
        ),
    )


@pytest.mark.parametrize("change", [
    "expired", "long-expiry", "wrong-version", "same-commit", "missing-hash",
    "wrong-project", "unsupported-risk", "unexpected-key", "duplicate-property",
])
def test_bad_root_grant_denied(tmp_path, monkeypatch, change):
    grant = _grant()
    if change == "expired":
        grant["expires_at"] = (NOW - timedelta(seconds=1)).isoformat().replace("+00:00", "Z")
    elif change == "long-expiry":
        grant["expires_at"] = (NOW + timedelta(days=31)).isoformat().replace("+00:00", "Z")
    elif change == "wrong-version":
        grant["target_version"] = "0.1.251"
    elif change == "same-commit":
        grant["target_commit"] = grant["source_commit"]
    elif change == "missing-hash":
        grant["target_record_sha256"] = ""
    elif change == "wrong-project":
        grant["project"] = "runner-fabric"
    elif change == "unsupported-risk":
        grant["risk_level"] = "unknown"
    elif change == "unexpected-key":
        grant["authority"] = "somebody"
    path = _owner_file(tmp_path, monkeypatch, grant)
    if change == "duplicate-property":
        path.write_text(path.read_text().strip()[:-1] + ',"project":"runner-mcp"}')
    assert admission.read_local_release_approval(path, now=NOW) is None


def test_grant_rejects_non_root_owner_mode_symlink_and_insecure_parent(tmp_path, monkeypatch):
    path = _owner_file(tmp_path, monkeypatch)
    path.chmod(0o666)
    assert admission.read_local_release_approval(path, now=NOW) is None
    path.chmod(0o640)
    path.parent.chmod(0o770)
    assert admission.read_local_release_approval(path, now=NOW) is None
    path.parent.chmod(0o600)
    assert admission.read_local_release_approval(path, now=NOW) is None
    path.parent.chmod(0o700)
    actual = path.parent / "actual.json"
    path.rename(actual)
    path.symlink_to(actual)
    assert admission.read_local_release_approval(path, now=NOW) is None
    path.unlink()
    path.write_text(json.dumps(_grant()))
    path.chmod(0o640)
    monkeypatch.setattr(admission, "_TRUSTED_OWNER_UID", os.getuid() + 100000)
    assert admission.read_local_release_approval(path, now=NOW) is None


def _recovery_fixture(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    root = tmp_path / "existing-custody"
    root.mkdir(mode=0o700)
    slot = tmp_path / BASE
    installed = slot / "venv" / "lib" / "python3.12" / "site-packages" / "runner_mcp"
    installed.mkdir(parents=True)
    monkeypatch.setattr(
        recovery, "_release_material",
        lambda release_root, package, ver: (
            {
                "commit": BASE, "wheel_sha256": WHEEL_BASE,
                "record_sha256": RECORD_BASE,
            }, slot / "wheels" / "prior.whl", PROOF.manifest_sha256,
        ) if release_root == slot and package == installed and ver == "0.1.248" else None,
    )
    config_dir = tmp_path / "config"
    config_dir.mkdir(mode=0o700)
    unit = tmp_path / "user" / "runner-mcp.service.d" / "zzzzz-f30-0248.conf"
    unit.parent.mkdir(parents=True)
    original: dict[str, bytes] = {}
    for key in ("projects.yml", "self-update-state.json", "self-update-compatibility.json"):
        original[key] = (key + ": original\n").encode()
        # Match the protected 0600 production preimages even when the
        # disposable user-systemd manager has a different process umask.
        fixture = config_dir / key
        fixture.write_bytes(original[key])
        fixture.chmod(0o600)
    original["unit-dropin"] = b"[Service]\nExecStart=previous\n"
    unit.write_bytes(original["unit-dropin"])
    unit.chmod(0o600)
    starter = unit.parent.parent / "runner-mcp-local-update.service"
    original["starter-unit"] = b"# runner-mcp-local-starter-v1\n[Service]\nExecStart=previous\n"
    starter.write_bytes(original["starter-unit"])
    starter.chmod(0o600)
    return root, slot, config_dir, unit, original


def test_recovery_restores_exact_preimages_and_existing_service(tmp_path, monkeypatch):
    root, slot, config, unit, original = _recovery_fixture(tmp_path, monkeypatch)
    location = recovery.prepare_local_recovery(
        artifacts_root=root, operation_id="9" * 32,
        previous_slot=slot, previous_proof=PROOF,
        approval=admission._decode(json.dumps(_grant()).encode(), NOW),
        config_dir=config, unit_dropin=unit,
    )
    assert (location / "snapshot.json").is_file()
    with pytest.raises(recovery.LocalRecoveryError, match="already present"):
        recovery.prepare_local_recovery(
            artifacts_root=root, operation_id="9" * 32,
            previous_slot=slot, previous_proof=PROOF,
            approval=admission._decode(json.dumps(_grant()).encode(), NOW),
            config_dir=config, unit_dropin=unit,
        )
    for key in ("projects.yml", "self-update-state.json", "self-update-compatibility.json"):
        (config / key).write_bytes(b"new")
    unit.write_bytes(b"[Service]\nExecStart=target\n")
    starter = unit.parent.parent / "runner-mcp-local-update.service"
    starter.write_bytes(b"# runner-mcp-local-starter-v1\n[Service]\nExecStart=target\n")
    calls = []
    assert recovery.rollback_local_release(
        recovery_root=location, operation_id="9" * 32,
        expected_previous_proof=PROOF, config_dir=config, unit_dropin=unit,
        activate_existing_server=lambda: calls.append("existing-systemd-restart"),
        verify_restored_server=lambda p: p == PROOF and calls.append("health") is None,
    )
    assert calls == ["existing-systemd-restart", "health"]
    for key in ("projects.yml", "self-update-state.json", "self-update-compatibility.json"):
        assert (config / key).read_bytes() == original[key]
    assert unit.read_bytes() == original["unit-dropin"]
    assert starter.read_bytes() == original["starter-unit"]
    assert (location / "snapshot.json").exists()


def test_corrupt_custody_stops_before_any_target_write(tmp_path, monkeypatch):
    root, slot, config, unit, _ = _recovery_fixture(tmp_path, monkeypatch)
    location = recovery.prepare_local_recovery(
        artifacts_root=root, operation_id="9" * 32,
        previous_slot=slot, previous_proof=PROOF,
        approval=admission._decode(json.dumps(_grant()).encode(), NOW),
        config_dir=config, unit_dropin=unit,
    )
    (location / "unit-dropin").write_bytes(b"changed")
    unit.write_bytes(b"running target")
    calls = []
    with pytest.raises(recovery.LocalRecoveryError, match="preimage altered"):
        recovery.rollback_local_release(
            recovery_root=location, operation_id="9" * 32,
            expected_previous_proof=PROOF, config_dir=config, unit_dropin=unit,
            activate_existing_server=lambda: calls.append("restart"),
            verify_restored_server=lambda _: True,
        )
    assert unit.read_bytes() == b"running target"
    assert calls == []


def test_failed_health_keeps_rollback_custody(tmp_path, monkeypatch):
    root, slot, config, unit, _ = _recovery_fixture(tmp_path, monkeypatch)
    location = recovery.prepare_local_recovery(
        artifacts_root=root, operation_id="9" * 32,
        previous_slot=slot, previous_proof=PROOF,
        approval=admission._decode(json.dumps(_grant()).encode(), NOW),
        config_dir=config, unit_dropin=unit,
    )
    with pytest.raises(recovery.LocalRecoveryError, match="health"):
        recovery.rollback_local_release(
            recovery_root=location, operation_id="9" * 32,
            expected_previous_proof=PROOF, config_dir=config, unit_dropin=unit,
            activate_existing_server=lambda: None,
            verify_restored_server=lambda _: False,
        )
    assert (location / "snapshot.json").exists()


def test_previous_release_drift_prevents_snapshot(tmp_path, monkeypatch):
    root, slot, config, unit, _ = _recovery_fixture(tmp_path, monkeypatch)
    monkeypatch.setattr(recovery, "_release_material", lambda *_: None)
    with pytest.raises(recovery.LocalRecoveryError, match="not qualified"):
        recovery.prepare_local_recovery(
            artifacts_root=root, operation_id="9" * 32,
            previous_slot=slot, previous_proof=PROOF,
            approval=admission._decode(json.dumps(_grant()).encode(), NOW),
            config_dir=config, unit_dropin=unit,
        )


def _manager_fixture(monkeypatch: pytest.MonkeyPatch):
    grant = admission._decode(json.dumps(_grant()).encode(), NOW)
    assert grant is not None
    monkeypatch.setattr(admission, "read_local_release_approval", lambda *_args: grant)
    monkeypatch.setattr(admission, "approval_channel_available", lambda *_args: True)
    calls = []
    binding = admission.LocalApprovedUpdateExecution(
        active_release_reader=lambda: PROOF,
        installer_preflight=lambda: True,
        rollback_preflight=lambda: True,
        execute_approved_update=lambda g, job_id: (
            calls.append((g, job_id)) or admission.LocalExecutionReadback(
                operation_id=job_id, target_commit=g.target_commit,
                activation_verified=True, health_verified=True,
                durable_ack_verified=True,
            )
        ),
    )
    manager = object.__new__(SelfUpdateManager)
    manager.config_dir = Path("/unused")
    manager._lock = threading.RLock()
    manager._jobs = {}
    manager._active_revision_provider = lambda: BASE
    manager._retain_activation_baseline = True
    manager._restart_components = frozenset({"server"})
    manager._require_authenticated_candidate_admission = True
    manager._server_activation_scheduler = None
    manager._original_target_approval_reader = None
    manager._original_a7_committed_reader = None
    manager._local_approved_execution = binding
    manager._package_installer = SimpleNamespace(
        commit_finalization_pending=lambda: False,
    )
    manager.safety = SimpleNamespace(
        status=lambda: SimpleNamespace(stop_active=False),
        assert_project_action_allowed=lambda *_args, **_kw: None,
    )
    return manager, grant, calls


def test_generic_b2_status_can_be_ready_without_original_owner(monkeypatch):
    manager, _grant_record, _calls = _manager_fixture(monkeypatch)
    with (
        mock.patch("runner_mcp.self_update.version", return_value="0.1.247"),
        mock.patch("runner_mcp.self_update.restart_pending_count", return_value=0),
        mock.patch.object(SelfUpdateManager, "_installed_commit", return_value=BASE),
        mock.patch.object(SelfUpdateManager, "_pending_install_transaction", return_value=None),
        mock.patch.object(SelfUpdateManager, "_project_config", return_value=object()),
        mock.patch.object(SelfUpdateManager, "_source_baseline_status",
                          return_value=(BASE, True)),
        mock.patch.object(SelfUpdateManager, "_restart_preflight",
                          return_value=(True, True, "systemd-user")),
        mock.patch.object(SelfUpdateManager, "_required_profiles_available", return_value=True),
    ):
        status = manager.runtime_status()
    assert status["self_update_ready"] is True
    assert status["local_update_approval_verified"] is True
    assert status["local_update_installer_and_rollback_ready"] is True
    assert status["candidate_owner_admission_required"] is False
    assert status["original_target_owner_reader_registered"] is False
    assert status["original_a7_committed_reader_registered"] is False


def test_generic_local_start_uses_exact_owner_operation_id(monkeypatch):
    manager, grant, _calls = _manager_fixture(monkeypatch)
    config = SimpleNamespace(environment="test")
    with (
        mock.patch.object(SelfUpdateManager, "_project_config", return_value=config),
        mock.patch.object(SelfUpdateManager, "_installed_commit", return_value=BASE),
        mock.patch.object(SelfUpdateManager, "_source_baseline_status",
                          return_value=(BASE, True)),
        mock.patch.object(SelfUpdateManager, "_pending_install_transaction", return_value=None),
        mock.patch.object(SelfUpdateManager, "_required_profiles_available", return_value=True),
        mock.patch.object(SelfUpdateManager, "_restart_ready", return_value=True),
        mock.patch.object(SelfUpdateManager, "_persist_job"),
        mock.patch("runner_mcp.self_update.restart_pending_count", return_value=0),
        mock.patch("runner_mcp.self_update.reconcile_stale_restart_markers"),
        mock.patch("runner_mcp.self_update.threading.Thread") as thread,
    ):
        with pytest.raises(SelfUpdateError, match="root-released exact"):
            manager.start("3" * 40)
        assert manager._jobs == {}
        submitted = manager.start(TARGET)
        # Complete the synthetic first job; only then test durable replay.
        manager._jobs[grant.operation_id].state = SelfUpdateJobState.COMPLETED
        with pytest.raises(SelfUpdateError, match="operation already used"):
            manager.start(TARGET)
    assert submitted["job_id"] == grant.operation_id
    assert manager._jobs[grant.operation_id].commit == TARGET
    thread.assert_called_once()
    assert thread.call_args.kwargs["target"].__name__ == "_run_approved_local_job"


def test_generic_local_worker_requires_terminal_health_and_durable_ack(monkeypatch):
    manager, grant, calls = _manager_fixture(monkeypatch)
    manager._jobs[grant.operation_id] = SimpleNamespace()
    states: list[SelfUpdateJobState] = []
    with (
        mock.patch.object(SelfUpdateManager, "_set_job",
                          side_effect=lambda _job_id, **kwargs: states.append(kwargs["state"])),
        mock.patch.object(SelfUpdateManager, "_project_config",
                          return_value=SimpleNamespace(environment="test")),
        mock.patch.object(SelfUpdateManager, "_installed_commit", return_value=BASE),
        mock.patch.object(SelfUpdateManager, "_source_baseline_status",
                          return_value=(BASE, True)),
    ):
        manager._run_approved_local_job(grant.operation_id, grant)
    assert states == [SelfUpdateJobState.INSTALLING, SelfUpdateJobState.COMPLETED]
    assert calls == [(grant, grant.operation_id)]

    incomplete = admission.LocalApprovedUpdateExecution(
        active_release_reader=lambda: PROOF,
        installer_preflight=lambda: True,
        rollback_preflight=lambda: True,
        execute_approved_update=lambda g, job_id: admission.LocalExecutionReadback(
            operation_id=job_id, target_commit=g.target_commit,
            activation_verified=True, health_verified=True,
            durable_ack_verified=False,
        ),
    )
    manager._local_approved_execution = incomplete
    states.clear()
    with (
        mock.patch.object(SelfUpdateManager, "_set_job",
                          side_effect=lambda _job_id, **kwargs: states.append(kwargs["state"])),
        mock.patch.object(SelfUpdateManager, "_project_config",
                          return_value=SimpleNamespace(environment="test")),
        mock.patch.object(SelfUpdateManager, "_installed_commit", return_value=BASE),
        mock.patch.object(SelfUpdateManager, "_source_baseline_status",
                          return_value=(BASE, True)),
    ):
        manager._run_approved_local_job(grant.operation_id, grant)
    assert states == [SelfUpdateJobState.INSTALLING, SelfUpdateJobState.FAILED]


def test_capability_ready_before_future_target_exists(tmp_path, monkeypatch):
    """No .249 candidate is needed to advertise .248 update capability."""
    path = _owner_file(tmp_path, monkeypatch)
    path.unlink()
    assert admission.approval_channel_available(path) is True
    assert admission.read_local_release_approval(path, now=NOW) is None
    binding = admission.LocalApprovedUpdateExecution(
        active_release_reader=lambda: PROOF,
        installer_preflight=lambda: True,
        rollback_preflight=lambda: True,
        execute_approved_update=lambda *_: None,
        approval_path=path,
    )
    assert binding.capability_preflight() == PROOF
    assert binding.preflight() is None
    path.write_text("invalid candidate")
    path.chmod(0o640)
    assert admission.approval_channel_available(path) is False
    assert binding.capability_preflight() is None
