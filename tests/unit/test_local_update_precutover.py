"""#341: early lint failures must not be mislabeled as failed native rollback."""
from __future__ import annotations

import json
from contextlib import nullcontext
from pathlib import Path
from types import SimpleNamespace

import pytest

from runner_mcp import local_release_execution as effect
from runner_mcp import self_update as update
from runner_mcp.local_release_manifest import LocalReleaseProof
from runner_mcp.local_update_approval import LocalReleaseApproval

OLD = "a" * 40
NEW = "b" * 40
APPROVAL = LocalReleaseApproval(
    project="runner-mcp", operation_id="9" * 32,
    source_commit=OLD, source_version="0.1.252",
    source_wheel_sha256="c" * 64, source_record_sha256="d" * 64,
    target_commit=NEW, target_version="0.1.253",
    target_wheel_sha256="e" * 64, target_record_sha256="f" * 64,
    risk_level="low", expires_at=None,
)
PROOF = LocalReleaseProof(
    source_revision=OLD, artifact_digest="c" * 64,
    record_sha256="d" * 64, build_version="0.1.252",
    manifest_sha256="1" * 64, serving_epoch="2" * 32,
    selected_loaded_code_sha256="3" * 64,
)


def _fixture(tmp_path: Path):
    source = tmp_path / "checkout"
    source.mkdir()
    config = tmp_path / "config"
    config.mkdir(mode=0o700)
    artifacts = config / "self-update-install-artifacts"
    operation = artifacts / APPROVAL.operation_id
    operation.mkdir(parents=True, mode=0o700)
    unit = tmp_path / "user" / "runner-mcp.service.d" / "zzzzz-f30-0252.conf"
    unit.parent.mkdir(parents=True)
    starter = unit.parent.parent / "runner-mcp-local-update.service"
    for path in (
        config / "projects.yml",
        config / "self-update-state.json",
        config / "self-update-compatibility.json",
        unit, starter,
    ):
        path.write_text("original protected content", encoding="utf-8")
        path.chmod(0o600)
    service = effect.LocalServiceReadback(
        pid=712, start_ticks=834, version=PROOF.build_version,
        commit=OLD, manifest_sha256=PROOF.manifest_sha256,
        service_healthy=True, loaded_manifest_verified=True, durable_ack=True,
    )
    manager = SimpleNamespace(
        config_dir=config,
        _package_installer=SimpleNamespace(artifacts_root=artifacts),
        _last_local_validation=("lint", "7" * 32),
    )
    return source, config, unit, operation, service, manager


def _receipt(tmp_path: Path, monkeypatch):
    source, config, unit, operation, service, manager = _fixture(tmp_path)
    monkeypatch.setattr(
        update, "_compatibility_contract", lambda _root: {"schema": "same"},
    )
    monkeypatch.setattr(
        effect, "independent_from_server", lambda _pid: True,
    )
    current = {"commit": OLD}
    monkeypatch.setattr(
        __import__("runner_mcp.source_control", fromlist=["clean_head"]),
        "clean_head", lambda _root: dict(current),
    )
    manager.tests = SimpleNamespace(project_source_guard=lambda _p: nullcontext())
    manager.source = SimpleNamespace(
        sync_project_main_commit=lambda _project, commit: current.update(commit=commit),
    )
    manager._project_config = lambda: SimpleNamespace(root=source)
    manager._compatibility_record = lambda: {"schema": "same"}

    def lint_failure(profile):
        assert profile == "lint"
        raise update.SelfUpdateError("private content must NOT be logged")

    manager._wait_for_profile = lint_failure
    monkeypatch.setattr(
        effect, "prepare_target_release",
        lambda **_kwargs: pytest.fail("prepare called after failed lint"),
    )
    monkeypatch.setattr(
        effect, "prepare_local_recovery",
        lambda **_kwargs: pytest.fail("recovery preimage written before cutover"),
    )

    with pytest.raises(effect.LocalFailedBeforeCutover, match="FAILED_BEFORE_CUTOVER"):
        effect.run_independent_local_update(
            manager=manager, approval=APPROVAL, previous_proof=PROOF,
            previous_service=service, previous_slot=tmp_path / OLD,
            unit_dropin=unit,
            read_active=lambda: pytest.fail("new service must not run"),
            read_restored=lambda: service,
            systemd=lambda _args: pytest.fail("systemd must not run"),
            admission_guard_held=True,
        )
    return source, config, unit, operation, service, manager


def _verified(source, config, unit, service):
    return effect.verified_failed_before_cutover(
        config_dir=config, approval=APPROVAL, previous_proof=PROOF,
        source_root=source, unit_dropin=unit, read_original=lambda: service,
    )


def test_lint_failure_proves_original_unchanged_without_native_recovery(
    tmp_path, monkeypatch, capsys,
):
    source, config, unit, operation, service, _manager = _receipt(
        tmp_path, monkeypatch,
    )
    assert _verified(source, config, unit, service)
    assert not (operation / "local-recovery" / "snapshot.json").exists()
    record = json.loads((operation / "failed-before-cutover.json").read_text())
    assert record["failed_stage"] == "lint"
    assert record["check_job_id"] == "7" * 32
    assert "private content" not in capsys.readouterr().out


@pytest.mark.parametrize("tamper", [
    "missing-receipt", "state-content", "unit-mode", "starter-content",
    "wrong-pid", "wrong-ticks", "wrong-source", "native-snapshot",
    "receipt-op-id",
])
def test_pre_cutover_fails_closed_on_any_drift(tmp_path, monkeypatch, tamper):
    source, config, unit, operation, service, _manager = _receipt(
        tmp_path, monkeypatch,
    )
    if tamper == "missing-receipt":
        (operation / "failed-before-cutover.json").unlink()
    elif tamper == "state-content":
        (config / "self-update-state.json").write_text("different")
    elif tamper == "unit-mode":
        unit.chmod(0o644)
    elif tamper == "starter-content":
        (unit.parent.parent / "runner-mcp-local-update.service").write_text("different")
    elif tamper == "wrong-pid":
        service = effect.LocalServiceReadback(
            pid=713, start_ticks=service.start_ticks,
            version=service.version, commit=service.commit,
            manifest_sha256=service.manifest_sha256,
            service_healthy=True, loaded_manifest_verified=True, durable_ack=True,
        )
    elif tamper == "wrong-ticks":
        service = effect.LocalServiceReadback(
            pid=service.pid, start_ticks=835,
            version=service.version, commit=service.commit,
            manifest_sha256=service.manifest_sha256,
            service_healthy=True, loaded_manifest_verified=True, durable_ack=True,
        )
    elif tamper == "wrong-source":
        monkeypatch.setattr(
            __import__("runner_mcp.source_control", fromlist=["clean_head"]),
            "clean_head", lambda _root: {"commit": NEW},
        )
    elif tamper == "native-snapshot":
        (operation / "local-recovery").mkdir()
    elif tamper == "receipt-op-id":
        path = operation / "failed-before-cutover.json"
        payload = json.loads(path.read_text())
        payload["operation_id"] = "8" * 32
        path.write_text(json.dumps(payload))
        path.chmod(0o600)
    assert not _verified(source, config, unit, service)


def test_missing_artifact_custody_cannot_fabricate_pre_cutover_receipt(
    tmp_path, monkeypatch,
):
    source, config, unit, operation, service, manager = _fixture(tmp_path)
    operation.rmdir()
    monkeypatch.setattr(
        __import__("runner_mcp.source_control", fromlist=["clean_head"]),
        "clean_head", lambda _root: {"commit": OLD},
    )
    assert not effect._write_failed_before_cutover(
        manager=manager, approval=APPROVAL, stage="lint",
        exc=update.SelfUpdateError("never log private data"), source_root=source,
        unit_dropin=unit, previous_proof=PROOF, previous_service=service,
        read_restored=lambda: service,
        preimages=effect._pre_cutover_images(config, unit),
    )


def test_test_runner_retains_bounded_failed_validation_id():
    class FakeTests:
        def list_profiles(self, project):
            assert project == "runner-mcp"
            return [{"name": "lint", "timeout_seconds": 120}]

        def start_test(self, project, name):
            assert (project, name) == ("runner-mcp", "lint")
            return {"job_id": "8" * 32}

        def job_status(self, job_id):
            assert job_id == "8" * 32
            return {"status": "failed"}

    manager = SimpleNamespace(tests=FakeTests())
    with pytest.raises(update.SelfUpdateError, match="validation failed"):
        update.SelfUpdateManager._wait_for_profile(manager, "lint")
    assert manager._last_local_validation == ("lint", "8" * 32)
