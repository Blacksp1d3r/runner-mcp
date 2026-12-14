"""Independent timer HOLD denies new server tasks but permits its own tests."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from runner_mcp.local_update_admission import (
    HOLD_NAME,
    LocalUpdateAdmissionSafetyGuard,
    clear_recovered_admission_hold,
    local_update_admission_hold,
)
from runner_mcp.operational_safety import (
    ActionClass,
    OperatorSafetyGuard,
    OperatorStopActive,
    RetentionPolicy,
)

OPERATION = "9" * 32


def test_cross_process_local_admission_hold_is_not_a_global_operator_stop(tmp_path):
    cfg = tmp_path / "private"
    cfg.mkdir(mode=0o700)
    original_stop = cfg / "operator.stop"
    original = OperatorSafetyGuard(
        stop_file=original_stop, retention=RetentionPolicy(),
        retention_confirmed=True,
    )
    server = LocalUpdateAdmissionSafetyGuard(
        stop_file=original_stop, retention=RetentionPolicy(),
        retention_confirmed=True, config_dir=cfg,
    )
    assert server.status().stop_active is False
    with local_update_admission_hold(cfg, OPERATION):
        assert (cfg / HOLD_NAME).read_text().strip() == OPERATION
        assert original.status().stop_active is False
        original.assert_project_action_allowed(ActionClass.TEST, environment="staging")
        assert server.status().stop_active is True
        server.assert_project_action_allowed(ActionClass.READ_ONLY, environment="staging")
        server.assert_project_action_allowed(ActionClass.CANCEL, environment="staging")
        with pytest.raises(OperatorStopActive):
            server.assert_project_action_allowed(ActionClass.TEST, environment="staging")
        with pytest.raises(OperatorStopActive):
            server.assert_project_action_allowed(ActionClass.SERVICE, environment="staging")
    assert server.status().stop_active is False
    assert not (cfg / HOLD_NAME).exists()


def test_externally_corrupted_hold_is_fail_closed(tmp_path):
    cfg = tmp_path / "private"
    cfg.mkdir(mode=0o700)
    server = LocalUpdateAdmissionSafetyGuard(
        stop_file=cfg / "operator.stop", retention=RetentionPolicy(),
        retention_confirmed=True, config_dir=cfg,
    )
    marker = cfg / HOLD_NAME
    marker.symlink_to(cfg / "not-present")
    assert server.status().stop_active is True
    with pytest.raises(RuntimeError):
        with local_update_admission_hold(cfg, OPERATION):
            pass


def test_crashed_hold_clears_only_with_terminal_job(tmp_path):
    cfg = tmp_path / "private"
    cfg.mkdir(mode=0o700)
    marker = cfg / HOLD_NAME
    marker.write_text(OPERATION + "\n")
    marker.chmod(0o600)
    assert not clear_recovered_admission_hold(cfg)
    jobs = cfg / "self-update-jobs"
    jobs.mkdir()
    receipt = jobs / (OPERATION + ".json")
    receipt.write_text(json.dumps({
        "job_id": OPERATION, "state": "installing",
    }))
    assert not clear_recovered_admission_hold(cfg)
    receipt.write_text(json.dumps({
        "job_id": OPERATION, "state": "failed",
    }))
    assert clear_recovered_admission_hold(cfg)
    assert not marker.exists()
