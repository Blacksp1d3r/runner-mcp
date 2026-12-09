"""Original self-update metadata writes must never clobber foreign tmp files.

These are isolated local tmp_path tests. No owner credential, service manager,
current runtime or production metadata participates.
"""

from __future__ import annotations

import json
import os
from datetime import UTC, datetime
from pathlib import Path

import pytest

from runner_mcp.self_update import (
    SelfUpdateError,
    SelfUpdateJob,
    SelfUpdateJobState,
    SelfUpdateManager,
    _write_restart_marker,
    restart_marker_path,
)

OLD = "0" * 40
NEW = "1" * 40


def _manager(tmp_path: Path) -> SelfUpdateManager:
    manager = object.__new__(SelfUpdateManager)
    manager.config_dir = tmp_path
    return manager


def _old_state(tmp_path: Path) -> Path:
    state = tmp_path / "self-update-state.json"
    state.write_text(json.dumps({"commit": OLD}), encoding="utf-8")
    state.chmod(0o600)
    return state


def test_record_installed_commit_atomic_and_compatibility_unchanged(
    tmp_path: Path,
) -> None:
    manager = _manager(tmp_path)
    state = _old_state(tmp_path)
    compat = tmp_path / "self-update-compatibility.json"
    compat.write_bytes(b'{"schema":1,"legacy":"preserve"}')
    before = compat.read_bytes()

    manager._record_installed_commit(NEW)

    assert json.loads(state.read_text(encoding="utf-8"))["commit"] == NEW
    assert compat.read_bytes() == before
    assert not (tmp_path / "self-update-state.tmp").exists()
    assert state.stat().st_mode & 0o777 == 0o600


def test_record_refuses_stale_temp_symlink_without_clobbering_target(
    tmp_path: Path,
) -> None:
    manager = _manager(tmp_path)
    state = _old_state(tmp_path)
    before = state.read_bytes()
    sentinel = tmp_path / "independent-owner-file"
    sentinel.write_bytes(b"PRESERVE")
    temporary = tmp_path / "self-update-state.tmp"
    temporary.symlink_to(sentinel)

    with pytest.raises(SelfUpdateError, match="could not be persisted"):
        manager._record_installed_commit(NEW)

    assert state.read_bytes() == before
    assert sentinel.read_bytes() == b"PRESERVE"
    assert temporary.is_symlink()


def test_record_refuses_stale_regular_temp_without_deleting_it(
    tmp_path: Path,
) -> None:
    manager = _manager(tmp_path)
    state = _old_state(tmp_path)
    temporary = tmp_path / "self-update-state.tmp"
    temporary.write_bytes(b"PRESERVE")

    with pytest.raises(SelfUpdateError, match="could not be persisted"):
        manager._record_installed_commit(NEW)

    assert temporary.read_bytes() == b"PRESERVE"
    assert json.loads(state.read_text(encoding="utf-8"))["commit"] == OLD


def test_record_refuses_broken_existing_state_symlink(
    tmp_path: Path,
) -> None:
    manager = _manager(tmp_path)
    state = tmp_path / "self-update-state.json"
    state.symlink_to(tmp_path / "missing-state")

    with pytest.raises(SelfUpdateError, match="state is unsafe"):
        manager._record_installed_commit(NEW)

    assert state.is_symlink()
    assert not (tmp_path / "self-update-state.tmp").exists()


def test_record_cleans_only_own_temp_when_atomic_replace_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    manager = _manager(tmp_path)
    state = _old_state(tmp_path)
    before = state.read_bytes()

    def fail_replace(_src: Path, _dest: Path) -> None:
        raise OSError("isolated simulated replace failure")

    monkeypatch.setattr("runner_mcp.self_update.os.replace", fail_replace)
    with pytest.raises(SelfUpdateError, match="could not be persisted"):
        manager._record_installed_commit(NEW)

    assert state.read_bytes() == before
    assert not (tmp_path / "self-update-state.tmp").exists()


def test_compatibility_record_refuses_stale_temp_symlink(
    tmp_path: Path,
) -> None:
    manager = _manager(tmp_path)
    target = tmp_path / "independent-owner-file"
    target.write_bytes(b"PRESERVE")
    temporary = tmp_path / "self-update-compatibility.tmp"
    temporary.symlink_to(target)

    with pytest.raises(SelfUpdateError, match="could not be persisted"):
        manager._write_compatibility_record({"schema": 1})

    assert target.read_bytes() == b"PRESERVE"
    assert temporary.is_symlink()
    assert not (tmp_path / "self-update-compatibility.json").exists()


def test_compatibility_record_refuses_stale_regular_temp(
    tmp_path: Path,
) -> None:
    manager = _manager(tmp_path)
    temporary = tmp_path / "self-update-compatibility.tmp"
    temporary.write_bytes(b"PRESERVE")

    with pytest.raises(SelfUpdateError, match="could not be persisted"):
        manager._write_compatibility_record({"schema": 1})

    assert temporary.read_bytes() == b"PRESERVE"
    assert not (tmp_path / "self-update-compatibility.json").exists()


def test_compatibility_record_keeps_normal_atomic_path(
    tmp_path: Path,
) -> None:
    manager = _manager(tmp_path)
    contract = {"schema": 1, "requires_python": ">=3.12"}
    manager._write_compatibility_record(contract)

    path = tmp_path / "self-update-compatibility.json"
    assert json.loads(path.read_text(encoding="utf-8")) == contract
    assert path.stat().st_mode & 0o777 == 0o600
    assert not (tmp_path / "self-update-compatibility.tmp").exists()


def _owner_job(tmp_path: Path) -> tuple[SelfUpdateManager, SelfUpdateJob]:
    manager = _manager(tmp_path)
    manager.jobs_root = tmp_path
    job = SelfUpdateJob(
        job_id="a" * 32,
        commit=NEW,
        state=SelfUpdateJobState.QUEUED,
        created_at=datetime.now(UTC),
    )
    return manager, job


def test_persist_job_never_clobbers_stale_symlink_temp(tmp_path: Path) -> None:
    manager, job = _owner_job(tmp_path)
    target = tmp_path / "independent-owner-sentinel"
    target.write_bytes(b"FOREIGN_UNCHANGED")
    temporary = manager._job_path(job.job_id).with_suffix(".tmp")
    temporary.symlink_to(target)
    with pytest.raises(SelfUpdateError, match="job metadata"):
        manager._persist_job(job)
    assert target.read_bytes() == b"FOREIGN_UNCHANGED"
    assert temporary.is_symlink()
    assert not manager._job_path(job.job_id).exists()


def test_persist_job_preserves_foreign_existing_temp(tmp_path: Path) -> None:
    manager, job = _owner_job(tmp_path)
    temporary = manager._job_path(job.job_id).with_suffix(".tmp")
    temporary.write_bytes(b"FOREIGN_TEMP_UNCHANGED")
    with pytest.raises(SelfUpdateError, match="job metadata"):
        manager._persist_job(job)
    assert temporary.read_bytes() == b"FOREIGN_TEMP_UNCHANGED"
    assert not manager._job_path(job.job_id).exists()


def test_persist_job_normal_atomic_update_is_private(tmp_path: Path) -> None:
    manager, job = _owner_job(tmp_path)
    manager._persist_job(job)
    path = manager._job_path(job.job_id)
    assert json.loads(path.read_bytes())["job_id"] == job.job_id
    assert path.stat().st_mode & 0o777 == 0o600
    assert not path.with_suffix(".tmp").exists()
    job.state = SelfUpdateJobState.COMPLETED
    manager._persist_job(job)
    assert json.loads(path.read_bytes())["state"] == "completed"
    assert not path.with_suffix(".tmp").exists()


def test_persist_job_failed_replace_cleans_only_own_temp(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    manager, job = _owner_job(tmp_path)
    def fail_replace(_src, _dst):
        raise OSError("isolated injected failure")
    monkeypatch.setattr(os, "replace", fail_replace)
    with pytest.raises(SelfUpdateError, match="job metadata"):
        manager._persist_job(job)
    assert not manager._job_path(job.job_id).exists()
    assert not manager._job_path(job.job_id).with_suffix(".tmp").exists()


def test_persist_job_failure_does_not_unlink_foreign_temp_replacement(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    manager, job = _owner_job(tmp_path)
    temporary = manager._job_path(job.job_id).with_suffix(".tmp")

    def foreign_replace(_src, _dst):
        temporary.unlink()
        temporary.write_bytes(b"FOREIGN_REPLACEMENT")
        raise OSError("isolated injected replacement")

    monkeypatch.setattr(os, "replace", foreign_replace)
    with pytest.raises(SelfUpdateError, match="job metadata"):
        manager._persist_job(job)
    assert temporary.read_bytes() == b"FOREIGN_REPLACEMENT"
    assert not manager._job_path(job.job_id).exists()


def test_persist_job_failure_preserves_foreign_symlink_replacement(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    manager, job = _owner_job(tmp_path)
    temporary = manager._job_path(job.job_id).with_suffix(".tmp")
    sentinel = tmp_path / "owner-foreign-sentinel"
    sentinel.write_bytes(b"UNCHANGED")

    def foreign_replace(_src, _dst):
        temporary.unlink()
        temporary.symlink_to(sentinel)
        raise OSError("isolated injected symlink replacement")

    monkeypatch.setattr(os, "replace", foreign_replace)
    with pytest.raises(SelfUpdateError, match="job metadata"):
        manager._persist_job(job)
    assert temporary.is_symlink()
    assert sentinel.read_bytes() == b"UNCHANGED"
    assert not manager._job_path(job.job_id).exists()


def test_restart_marker_raced_foreign_symlink_is_preserved(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    path = restart_marker_path(tmp_path, "server")
    temporary = path.with_suffix(".tmp")
    sentinel = tmp_path / "independent-marker-sentinel"
    sentinel.write_bytes(b"FOREIGN_UNCHANGED")
    actual_exists = Path.exists

    def insert_after_absence_check(candidate):
        present = actual_exists(candidate)
        if candidate == temporary and not present:
            temporary.symlink_to(sentinel)
        return present

    monkeypatch.setattr(Path, "exists", insert_after_absence_check)
    with pytest.raises(SelfUpdateError, match="restart marker"):
        _write_restart_marker(tmp_path, "server", NEW)
    assert sentinel.read_bytes() == b"FOREIGN_UNCHANGED"
    assert temporary.is_symlink()
    assert not path.is_file()


def test_restart_marker_normal_once_is_private_and_durable(tmp_path: Path) -> None:
    _write_restart_marker(tmp_path, "server", NEW)
    path = restart_marker_path(tmp_path, "server")
    assert path.read_text(encoding="utf-8") == NEW + "\n"
    assert path.stat().st_mode & 0o777 == 0o600
    assert not path.with_suffix(".tmp").exists()
    with pytest.raises(SelfUpdateError, match="already pending"):
        _write_restart_marker(tmp_path, "server", NEW)


def test_restart_marker_replace_failure_preserves_foreign_inode(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    path = restart_marker_path(tmp_path, "server")
    temporary = path.with_suffix(".tmp")

    def foreign_replace(_src, _dst):
        temporary.unlink()
        temporary.write_bytes(b"UNRELATED_TEMP")
        raise OSError("isolated injected replacement failure")

    monkeypatch.setattr(os, "replace", foreign_replace)
    with pytest.raises(SelfUpdateError, match="restart marker"):
        _write_restart_marker(tmp_path, "server", NEW)
    assert temporary.read_bytes() == b"UNRELATED_TEMP"
    assert not path.exists()


def test_restart_marker_replace_failure_preserves_foreign_symlink(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    path = restart_marker_path(tmp_path, "server")
    temporary = path.with_suffix(".tmp")
    sentinel = tmp_path / "foreign-marker-owner"
    sentinel.write_bytes(b"PRESERVE")

    def foreign_replace(_src, _dst):
        temporary.unlink()
        temporary.symlink_to(sentinel)
        raise OSError("isolated injected symlink replacement")

    monkeypatch.setattr(os, "replace", foreign_replace)
    with pytest.raises(SelfUpdateError, match="restart marker"):
        _write_restart_marker(tmp_path, "server", NEW)
    assert temporary.is_symlink()
    assert sentinel.read_bytes() == b"PRESERVE"
    assert not path.exists()
