import os
import stat
import subprocess
import threading
import time
from pathlib import Path

import pytest

from runner_mcp.config import ProjectConfig, ProjectRegistry
from runner_mcp.operational_safety import OperatorSafetyGuard, RetentionPolicy
from runner_mcp.self_update import (
    SelfUpdateError,
    SelfUpdateJobState,
    SelfUpdateManager,
    _compatibility_contract,
    _write_restart_marker,
    _write_restart_markers,
    consume_restart_marker,
    reconcile_stale_restart_markers,
    reexec_component,
    restart_marker_commit,
    restart_marker_path,
    restart_pending_count,
    run_restart_if_requested,
)


class TrackingRLock:
    def __init__(self) -> None:
        self._lock = threading.RLock()
        self.depth = 0

    def __enter__(self):
        self._lock.acquire()
        self.depth += 1
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.depth -= 1
        self._lock.release()


class FakeSource:
    def __init__(self) -> None:
        self.calls: list[tuple[str, str]] = []
        self.recovery_calls: list[tuple[str, str]] = []

    def sync_project_main_commit(self, project: str, commit: str):
        self.calls.append((project, commit))
        return {"project": project, "commit": commit, "changed": True}

    def sync_project_main_tip(self, project: str, commit: str):
        self.calls.append((project, commit))
        return {"project": project, "commit": commit, "changed": True}

    def restore_project_main_commit_for_recovery(self, project: str, commit: str):
        self.recovery_calls.append((project, commit))
        return {"project": project, "commit": commit, "changed": True}


class FakeTests:
    def __init__(self, *, fail_profile: str | None = None) -> None:
        self.fail_profile = fail_profile
        self.started: list[str] = []
        self.jobs: dict[str, str] = {}
        self.source_lock = TrackingRLock()

    def list_profiles(self, project: str):
        assert project == "runner-mcp"
        return [
            {"name": "lint", "timeout_seconds": 120},
            {"name": "unit", "timeout_seconds": 300},
        ]

    def project_source_guard(self, project: str):
        assert project == "runner-mcp"
        return self.source_lock

    def start_test(self, project: str, suite: str):
        assert project == "runner-mcp"
        assert self.source_lock.depth > 0
        self.started.append(suite)
        job_id = ("a" if suite == "lint" else "b") * 32
        self.jobs[job_id] = suite
        return {"job_id": job_id, "status": "queued"}

    def job_status(self, job_id: str):
        suite = self.jobs[job_id]
        return {
            "job_id": job_id,
            "status": "failed" if suite == self.fail_profile else "passed",
        }


def make_registry(root: Path, *, repository: str = "Blacksp1d3r/runner-mcp"):
    root.mkdir(parents=True, exist_ok=True)
    return ProjectRegistry(
        projects={
            "runner-mcp": ProjectConfig(
                display_name="Runner MCP",
                repository=repository,
                environment="staging",
                root=root,
            )
        }
    )


def make_manager(
    tmp_path: Path,
    *,
    repository: str = "Blacksp1d3r/runner-mcp",
    tests=None,
    source=None,
    installer_runner=subprocess.run,
    seed_compatibility: bool = True,
    restart_components=None,
    active_revision_provider=None,
    retain_activation_baseline=False,
    server_activation_scheduler=None,
):
    project = tmp_path / "project"
    registry = make_registry(project, repository=repository)
    guard = OperatorSafetyGuard(
        stop_file=tmp_path / "stop",
        retention=RetentionPolicy(),
        retention_confirmed=True,
    )
    exits: list[int] = []
    manager = SelfUpdateManager(
        config_dir=tmp_path / "config",
        registry=registry,
        safety=guard,
        tests=tests or FakeTests(),
        source=source or FakeSource(),
        installer_runner=installer_runner,
        resource_url="http://127.0.0.1:8000/mcp",
        server_reexec=lambda: exits.append(75),
        server_activation_scheduler=server_activation_scheduler,
        restart_delay_seconds=1,
        restart_components=restart_components,
        active_revision_provider=active_revision_provider,
        retain_activation_baseline=retain_activation_baseline,
    )
    pyproject = project / "pyproject.toml"
    pyproject.write_text(
        """[build-system]\nrequires = ["setuptools>=75"]\nbuild-backend = "setuptools.build_meta"\n\n[project]\nname = "runner-mcp"\nversion = "0.1.0"\nrequires-python = ">=3.12"\ndependencies = ["mcp>=2.0,<3"]\n\n[project.optional-dependencies]\ndev = ["pytest>=8,<9", "ruff>=0.13,<1"]\n""",
        encoding="utf-8",
    )
    if seed_compatibility:
        manager._write_compatibility_record(_compatibility_contract(project))
    return manager, project, exits


def wait_terminal(manager: SelfUpdateManager, job_id: str) -> dict:
    deadline = time.monotonic() + 3
    while time.monotonic() < deadline:
        result = manager.status(job_id)
        if result["state"] in {"completed", "failed", "interrupted"}:
            return result
        time.sleep(0.01)
    raise AssertionError("self-update job did not terminate")


def stage_fake_wheel(command: list[str]) -> None:
    wheel_dir = Path(command[command.index("--wheel-dir") + 1])
    wheel_dir.mkdir(parents=True, exist_ok=True)
    (wheel_dir / "runner_mcp-0.1.0-py3-none-any.whl").write_bytes(b"synthetic wheel")



def test_runtime_status_has_no_latest_job_before_first_update(
    tmp_path: Path,
) -> None:
    manager, _root, _exits = make_manager(tmp_path)

    assert manager.runtime_status()["latest_self_update_job"] is None


def test_bootstrap_baseline_requires_emergency_stop_and_exact_source(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    manager, _project, _exits = make_manager(
        tmp_path,
        seed_compatibility=False,
    )
    monkeypatch.setattr("runner_mcp.self_update.version", lambda _name: "0.1.0")
    monkeypatch.setattr(
        "runner_mcp.self_update.clean_head",
        lambda _root: {"commit": "a" * 40, "clean": True},
    )

    with pytest.raises(SelfUpdateError, match="emergency stop"):
        manager.bootstrap_baseline("a" * 40)

    assert manager.safety.stop_file is not None
    manager.safety.stop_file.write_text("stop\n", encoding="utf-8")

    with pytest.raises(SelfUpdateError, match="requested baseline"):
        manager.bootstrap_baseline("b" * 40)

    assert manager._installed_commit() is None
    assert manager._compatibility_record() is None


def test_bootstrap_baseline_records_verified_existing_runtime(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    manager, project, _exits = make_manager(
        tmp_path,
        seed_compatibility=False,
    )
    assert manager.safety.stop_file is not None
    manager.safety.stop_file.write_text("stop\n", encoding="utf-8")
    monkeypatch.setattr("runner_mcp.self_update.version", lambda _name: "0.1.0")
    monkeypatch.setattr(
        "runner_mcp.self_update.clean_head",
        lambda _root: {"commit": "a" * 40, "clean": True},
    )

    result = manager.bootstrap_baseline("a" * 40)

    assert result == {"bootstrapped": True, "commit": "a" * 40}
    assert manager._installed_commit() == "a" * 40
    assert manager._compatibility_record() == _compatibility_contract(project)
    assert stat.S_IMODE(
        (manager.config_dir / "self-update-state.json").stat().st_mode
    ) == 0o600
    assert stat.S_IMODE(
        (manager.config_dir / "self-update-compatibility.json").stat().st_mode
    ) == 0o600

    with pytest.raises(SelfUpdateError, match="already bootstrapped"):
        manager.bootstrap_baseline("a" * 40)


def test_bootstrap_baseline_rejects_installed_version_mismatch(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    manager, _project, _exits = make_manager(
        tmp_path,
        seed_compatibility=False,
    )
    assert manager.safety.stop_file is not None
    manager.safety.stop_file.write_text("stop\n", encoding="utf-8")
    monkeypatch.setattr("runner_mcp.self_update.version", lambda _name: "9.9.9")
    monkeypatch.setattr(
        "runner_mcp.self_update.clean_head",
        lambda _root: {"commit": "a" * 40, "clean": True},
    )

    with pytest.raises(SelfUpdateError, match="version does not match"):
        manager.bootstrap_baseline("a" * 40)

    assert manager._installed_commit() is None
    assert manager._compatibility_record() is None


def test_bootstrap_baseline_resumes_matching_partial_record(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    manager, project, _exits = make_manager(
        tmp_path,
        seed_compatibility=False,
    )
    assert manager.safety.stop_file is not None
    manager.safety.stop_file.write_text("stop\n", encoding="utf-8")
    monkeypatch.setattr("runner_mcp.self_update.version", lambda _name: "0.1.0")
    monkeypatch.setattr(
        "runner_mcp.self_update.clean_head",
        lambda _root: {"commit": "a" * 40, "clean": True},
    )
    manager._write_compatibility_record(_compatibility_contract(project))

    result = manager.bootstrap_baseline("a" * 40)

    assert result["bootstrapped"] is True
    assert manager._installed_commit() == "a" * 40
    assert manager._compatibility_record() == _compatibility_contract(project)

def test_self_update_rejects_noncanonical_repository(tmp_path: Path) -> None:
    manager, _root, _exits = make_manager(
        tmp_path,
        repository="example/runner-mcp",
    )
    with pytest.raises(SelfUpdateError, match="canonical"):
        manager.start("a" * 40)


def test_self_update_rejects_non_commit_and_concurrent_job(tmp_path: Path) -> None:
    manager, _root, _exits = make_manager(tmp_path)
    with pytest.raises(SelfUpdateError, match="full lowercase commit"):
        manager.start("main")
    with pytest.raises(SelfUpdateError, match="full lowercase commit"):
        manager.start("A" * 40)

    with manager._lock:
        from runner_mcp.self_update import SelfUpdateJob, _utc_now
        job = SelfUpdateJob(
            job_id="c" * 32,
            commit="a" * 40,
            state=SelfUpdateJobState.TESTING,
            created_at=_utc_now(),
        )
        manager._jobs[job.job_id] = job
    with pytest.raises(SelfUpdateError, match="already active"):
        manager.start("a" * 40)


def test_self_update_failure_stops_before_install(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    installs: list[list[str]] = []

    def installer(command, **kwargs):
        installs.append(command)
        return subprocess.CompletedProcess(command, 0, "", "")

    tests = FakeTests(fail_profile="lint")
    manager, _root, _exits = make_manager(
        tmp_path,
        tests=tests,
        installer_runner=installer,
    )
    monkeypatch.setattr(
        "runner_mcp.self_update.clean_head",
        lambda root: {"commit": "a" * 40, "clean": True},
    )

    started = manager.start("a" * 40)
    result = wait_terminal(manager, started["job_id"])

    assert result["state"] == "failed"
    assert result["error_category"] == "self_update_failed"
    assert tests.started == ["lint"]
    assert installs == []
    assert not restart_marker_path(manager.config_dir, "github-watcher").exists()


def test_preinstall_validation_failure_restores_installed_baseline(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    baseline = "1" * 40
    target = "2" * 40
    current = {"commit": baseline}

    class StatefulSource(FakeSource):
        def sync_project_main_tip(self, project: str, commit: str):
            result = super().sync_project_main_tip(project, commit)
            current["commit"] = commit
            return result

        def sync_project_main_commit(self, project: str, commit: str):
            result = super().sync_project_main_commit(project, commit)
            current["commit"] = commit
            return result

    source = StatefulSource()
    tests = FakeTests(fail_profile="lint")
    manager, root, _exits = make_manager(
        tmp_path,
        tests=tests,
        source=source,
    )
    manager._record_installed_commit(baseline)
    monkeypatch.setattr(
        manager._package_installer,
        "build_wheel",
        lambda **kwargs: root / "baseline.whl",
    )
    monkeypatch.setattr(
        "runner_mcp.self_update.clean_head",
        lambda project_root: {"commit": current["commit"], "clean": True},
    )

    result = wait_terminal(manager, manager.start(target)["job_id"])

    assert result["state"] == "failed"
    assert result["error_category"] == "self_update_failed"
    assert tests.started == ["lint"]
    assert source.calls == [
        ("runner-mcp", target),
        ("runner-mcp", baseline),
    ]
    assert current["commit"] == baseline
    assert manager._package_installer.pending_transaction() is None
    assert manager.runtime_status()["install_recovery_pending"] is False


def test_partial_target_sync_failure_restores_installed_baseline(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    baseline = "5" * 40
    target = "6" * 40
    current = {"commit": baseline}

    class PartialSyncSource(FakeSource):
        def sync_project_main_tip(self, project: str, commit: str):
            self.calls.append((project, commit))
            current["commit"] = commit
            raise RuntimeError("synthetic failure after checkout")

        def sync_project_main_commit(self, project: str, commit: str):
            self.calls.append((project, commit))
            current["commit"] = commit
            return {"project": project, "commit": commit, "changed": True}

    source = PartialSyncSource()
    manager, root, _exits = make_manager(
        tmp_path,
        source=source,
    )
    manager._record_installed_commit(baseline)
    monkeypatch.setattr(
        manager._package_installer,
        "build_wheel",
        lambda **kwargs: root / "baseline.whl",
    )
    monkeypatch.setattr(
        "runner_mcp.self_update.clean_head",
        lambda project_root: {"commit": current["commit"], "clean": True},
    )

    result = wait_terminal(manager, manager.start(target)["job_id"])

    assert result["state"] == "failed"
    assert result["error_category"] == "self_update_failed"
    assert source.calls == [
        ("runner-mcp", target),
        ("runner-mcp", baseline),
    ]
    assert current["commit"] == baseline
    assert manager._package_installer.pending_transaction() is None


def test_preinstall_source_rollback_failure_requires_bounded_recovery(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    baseline = "3" * 40
    target = "4" * 40
    current = {"commit": baseline}

    class RollbackFailingSource(FakeSource):
        def sync_project_main_tip(self, project: str, commit: str):
            self.calls.append((project, commit))
            current["commit"] = commit
            return {"project": project, "commit": commit, "changed": True}

        def sync_project_main_commit(self, project: str, commit: str):
            self.calls.append((project, commit))
            if commit == baseline:
                raise RuntimeError("synthetic private rollback failure")
            current["commit"] = commit
            return {"project": project, "commit": commit, "changed": True}

    source = RollbackFailingSource()
    tests = FakeTests(fail_profile="lint")
    manager, root, _exits = make_manager(
        tmp_path,
        tests=tests,
        source=source,
    )
    manager._record_installed_commit(baseline)
    monkeypatch.setattr(
        manager._package_installer,
        "build_wheel",
        lambda **kwargs: root / "baseline.whl",
    )
    monkeypatch.setattr(
        "runner_mcp.self_update.clean_head",
        lambda project_root: {"commit": current["commit"], "clean": True},
    )

    result = wait_terminal(manager, manager.start(target)["job_id"])

    assert result["state"] == "failed"
    assert result["error_category"] == "source_recovery_required"
    assert source.calls == [
        ("runner-mcp", target),
        ("runner-mcp", baseline),
    ]
    assert current["commit"] == target
    assert manager._package_installer.pending_transaction() is None
    assert manager.runtime_status()["install_recovery_pending"] is False


def test_successful_self_update_uses_fixed_installer_and_restart_markers(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    installs: list[tuple[list[str], dict]] = []

    source = FakeSource()
    tests = FakeTests()

    def installer(command, **kwargs):
        assert tests.source_lock.depth > 0
        installs.append((list(command), dict(kwargs)))
        if len(command) > 3 and command[3] == "wheel":
            stage_fake_wheel(list(command))
        return subprocess.CompletedProcess(command, 0, "", "")
    manager, root, _exits = make_manager(
        tmp_path,
        tests=tests,
        source=source,
        installer_runner=installer,
    )
    commit = "d" * 40
    monkeypatch.setattr(
        "runner_mcp.self_update.clean_head",
        lambda project_root: {"commit": commit, "clean": True},
    )
    record_installed = manager._record_installed_commit

    def guarded_record_installed(value: str) -> None:
        assert tests.source_lock.depth > 0
        record_installed(value)

    def guarded_restart_markers(
        config_dir: Path,
        value: str,
        components=None,
    ) -> None:
        assert tests.source_lock.depth > 0
        _write_restart_markers(config_dir, value, components)

    monkeypatch.setattr(manager, "_record_installed_commit", guarded_record_installed)
    monkeypatch.setattr(
        "runner_mcp.self_update._write_restart_markers",
        guarded_restart_markers,
    )

    started = manager.start(commit)
    result = wait_terminal(manager, started["job_id"])

    assert result["state"] == "completed"
    assert result["restart_required"] is True
    assert source.calls == [("runner-mcp", commit), ("runner-mcp", commit)]
    assert tests.started == ["lint", "unit"]
    assert len(installs) == 5

    assert installs[0][0][1:] == ["-m", "pip", "--version"]
    assert installs[1][0][1:] == ["-c", "import setuptools.build_meta"]
    for _command, preflight_kwargs in installs[:2]:
        assert preflight_kwargs["shell"] is False
        assert preflight_kwargs["timeout"] == 30
        assert preflight_kwargs["env"]["PIP_NO_INDEX"] == "1"

    wheel_command, wheel_kwargs = installs[2]
    assert wheel_command[1:4] == ["-m", "pip", "wheel"]
    assert "--no-deps" in wheel_command
    assert "--no-build-isolation" in wheel_command
    assert str(root.resolve()) == wheel_command[-1]
    assert wheel_kwargs["shell"] is False
    assert wheel_kwargs["stdin"] is subprocess.DEVNULL
    assert wheel_kwargs["timeout"] == 300
    assert wheel_kwargs["env"]["PIP_NO_INDEX"] == "1"

    install_command, install_kwargs = installs[3]
    assert install_command[1:4] == ["-m", "pip", "install"]
    assert "--no-index" in install_command
    assert "--no-deps" in install_command
    assert "--force-reinstall" in install_command
    assert install_command[-1].endswith(".whl")
    assert Path(install_command[0]).is_absolute()
    assert install_kwargs["shell"] is False
    assert install_kwargs["stdin"] is subprocess.DEVNULL
    assert install_kwargs["timeout"] == 300
    assert install_kwargs["check"] is False
    assert install_kwargs["env"]["PIP_NO_INPUT"] == "1"
    assert install_kwargs["env"]["PIP_NO_INDEX"] == "1"
    assert "PIP_INDEX_URL" not in install_kwargs["env"]

    verify_command, verify_kwargs = installs[4]
    assert verify_command[1] == "-c"
    assert "runner_mcp.self_update" in verify_command[2]
    assert verify_kwargs["shell"] is False
    assert verify_kwargs["timeout"] == 60

    status = manager.runtime_status()
    assert status["last_installed_commit"] == commit
    assert status["self_update_ready"] is False
    assert status["restart_pending"] is True
    assert status["pending_restart_count"] == 3
    assert status["latest_self_update_job"] == result

    for component in ("server", "github-watcher", "completion-watcher"):
        marker = restart_marker_path(manager.config_dir, component)
        assert marker.exists()
        assert oct(marker.stat().st_mode & 0o777) == "0o600"
        assert restart_marker_commit(manager.config_dir, component) == commit
        assert consume_restart_marker(manager.config_dir, component) is True
        assert not marker.exists()

    status = manager.runtime_status()
    assert status["restart_pending"] is False
    assert status["pending_restart_count"] == 0
    assert status["self_update_ready"] is True
    assert status["latest_self_update_job"] == result

    restarted, _project, _exits = make_manager(tmp_path)
    assert restarted.runtime_status()["latest_self_update_job"] == result




def test_stale_optional_restart_marker_reconciliation_is_bounded(
    tmp_path: Path,
) -> None:
    config_dir = tmp_path / "config"
    config_dir.mkdir()
    commit = "b" * 40
    _write_restart_marker(config_dir, "server", commit)
    _write_restart_marker(config_dir, "completion-watcher", commit)

    removed = reconcile_stale_restart_markers(
        config_dir,
        {"server"},
        commit,
    )

    assert removed == ("completion-watcher",)
    assert restart_marker_commit(config_dir, "server") == commit
    assert restart_marker_commit(config_dir, "completion-watcher") is None


def test_stale_restart_reconciliation_rejects_different_commit(
    tmp_path: Path,
) -> None:
    config_dir = tmp_path / "config-mismatch"
    config_dir.mkdir()
    marker_commit = "b" * 40
    installed_commit = "a" * 40
    _write_restart_marker(config_dir, "completion-watcher", marker_commit)

    with pytest.raises(SelfUpdateError, match="does not match the installed runtime"):
        reconcile_stale_restart_markers(
            config_dir,
            {"server"},
            installed_commit,
        )

    assert restart_marker_commit(
        config_dir,
        "completion-watcher",
    ) == marker_commit


def test_stale_restart_reconciliation_never_consumes_selected_component(
    tmp_path: Path,
) -> None:
    config_dir = tmp_path / "config"
    config_dir.mkdir()
    commit = "c" * 40
    _write_restart_marker(config_dir, "github-watcher", commit)

    removed = reconcile_stale_restart_markers(
        config_dir,
        {"server", "github-watcher"},
        commit,
    )

    assert removed == ()
    assert restart_marker_commit(config_dir, "github-watcher") == commit


def test_install_recovery_blocks_stale_restart_reconciliation(
    tmp_path: Path,
) -> None:
    manager, _root, _exits = make_manager(
        tmp_path,
        restart_components={"server"},
    )
    installed_commit = "d" * 40
    target_commit = "e" * 40
    manager._record_installed_commit(installed_commit)
    _write_restart_marker(
        manager.config_dir,
        "completion-watcher",
        installed_commit,
    )
    manager._package_installer.begin_transaction(
        job_id="f" * 32,
        target_commit=target_commit,
        baseline_commit=installed_commit,
    )

    with pytest.raises(SelfUpdateError, match="installation recovery is still pending"):
        manager.start(target_commit)

    assert restart_marker_commit(
        manager.config_dir,
        "completion-watcher",
    ) == installed_commit


@pytest.mark.parametrize(
    ("restart_components", "expected_markers"),
    [
        ({"server"}, {"server"}),
        ({"server", "github-watcher"}, {"server", "github-watcher"}),
        (
            {"server", "completion-watcher"},
            {"server", "completion-watcher"},
        ),
    ],
)
def test_successful_self_update_marks_only_configured_restart_consumers(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    restart_components: set[str],
    expected_markers: set[str],
) -> None:
    def installer(command, **kwargs):
        command = list(command)
        if len(command) > 3 and command[3] == "wheel":
            stage_fake_wheel(command)
        return subprocess.CompletedProcess(command, 0, "", "")

    manager, _root, _exits = make_manager(
        tmp_path,
        installer_runner=installer,
        restart_components=restart_components,
    )
    commit = "e" * 40
    monkeypatch.setattr(
        "runner_mcp.self_update.clean_head",
        lambda _root: {"commit": commit, "clean": True},
    )

    result = wait_terminal(manager, manager.start(commit)["job_id"])

    assert result["state"] == "completed"
    assert manager.runtime_status()["pending_restart_count"] == len(expected_markers)
    for component in ("server", "github-watcher", "completion-watcher"):
        marker = restart_marker_path(manager.config_dir, component)
        if component in expected_markers:
            assert restart_marker_commit(manager.config_dir, component) == commit
        else:
            assert not marker.exists()


def test_restart_marker_selection_requires_server(tmp_path: Path) -> None:
    with pytest.raises(SelfUpdateError, match="server restart component is required"):
        make_manager(
            tmp_path,
            restart_components={"github-watcher"},
        )


def test_runtime_status_uses_canonical_distribution_identity(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    manager, _project, _exits = make_manager(tmp_path)
    names: list[str] = []

    def fake_version(name: str) -> str:
        names.append(name)
        return "0.1.2"

    monkeypatch.setattr("runner_mcp.self_update.version", fake_version)

    status = manager.runtime_status()

    assert status["version"] == "0.1.2"
    assert names == ["aifordable-runner-mcp"]

def test_same_installed_commit_is_noop(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    installs: list[list[str]] = []
    source = FakeSource()

    def installer(command, **kwargs):
        installs.append(list(command))
        return subprocess.CompletedProcess(command, 0, "", "")

    manager, _root, exits = make_manager(
        tmp_path,
        source=source,
        installer_runner=installer,
    )
    commit = "1" * 40
    manager._record_installed_commit(commit)
    monkeypatch.setattr(
        "runner_mcp.self_update.clean_head",
        lambda root: {"commit": commit, "clean": True},
    )

    started = manager.start(commit)
    result = wait_terminal(manager, started["job_id"])

    assert result["state"] == "completed"
    assert result["restart_required"] is False
    assert source.calls == [("runner-mcp", commit)]
    assert installs == []
    assert exits == []
    assert manager.runtime_status()["install_recovery_pending"] is False


def test_failed_target_install_rolls_back_known_baseline(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    baseline = "2" * 40
    target = "3" * 40
    current = {"commit": baseline}

    class StatefulSource(FakeSource):
        def sync_project_main_tip(self, project: str, commit: str):
            result = super().sync_project_main_tip(project, commit)
            current["commit"] = commit
            return result

        def sync_project_main_commit(self, project: str, commit: str):
            result = super().sync_project_main_commit(project, commit)
            current["commit"] = commit
            return result

    source = StatefulSource()
    installs: list[list[str]] = []

    def installer(command, **kwargs):
        command = list(command)
        installs.append(command)
        if len(command) > 3 and command[3] == "wheel":
            stage_fake_wheel(command)
            return subprocess.CompletedProcess(command, 0, "", "")
        if len(command) > 3 and command[3] == "install" and "/target/" in command[-1]:
            return subprocess.CompletedProcess(command, 1, "", "synthetic failure")
        return subprocess.CompletedProcess(command, 0, "", "")

    manager, _root, _exits = make_manager(
        tmp_path,
        source=source,
        installer_runner=installer,
    )
    manager._record_installed_commit(baseline)
    monkeypatch.setattr(
        "runner_mcp.self_update.clean_head",
        lambda root: {"commit": current["commit"], "clean": True},
    )

    started = manager.start(target)
    result = wait_terminal(manager, started["job_id"])

    assert result["state"] == "failed"
    assert result["error_category"] == "install_rolled_back"
    assert result["restart_required"] is False
    assert source.calls == [
        ("runner-mcp", target),
        ("runner-mcp", target),
        ("runner-mcp", baseline),
    ]
    assert current["commit"] == baseline
    def operation(command: list[str]) -> str:
        if command[1:] == ["-m", "pip", "--version"]:
            return "preflight-pip"
        if command[1:] == ["-c", "import setuptools.build_meta"]:
            return "preflight-build-backend"
        if len(command) > 3 and command[3] in {"wheel", "install"}:
            return command[3]
        if command[1] == "-c":
            return "verify"
        raise AssertionError(f"unexpected installer command shape: {command!r}")

    assert [operation(command) for command in installs] == [
        "preflight-pip",
        "preflight-build-backend",
        "wheel",
        "preflight-pip",
        "preflight-build-backend",
        "wheel",
        "install",
        "install",
        "verify",
    ]
    status = manager.runtime_status()
    assert status["last_installed_commit"] == baseline
    assert status["install_recovery_pending"] is False
    assert status["self_update_ready"] is True


def test_failed_first_install_requires_explicit_recovery(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    target = "4" * 40
    current = {"commit": "5" * 40}

    class StatefulSource(FakeSource):
        def sync_project_main_tip(self, project: str, commit: str):
            result = super().sync_project_main_tip(project, commit)
            current["commit"] = commit
            return result

        def sync_project_main_commit(self, project: str, commit: str):
            result = super().sync_project_main_commit(project, commit)
            current["commit"] = commit
            return result

    source = StatefulSource()

    def installer(command, **kwargs):
        command = list(command)
        if command[1:] in (
            ["-m", "pip", "--version"],
            ["-c", "import setuptools.build_meta"],
        ):
            return subprocess.CompletedProcess(command, 0, "", "")
        if len(command) > 3 and command[3] == "wheel":
            stage_fake_wheel(command)
            return subprocess.CompletedProcess(command, 0, "", "")
        return subprocess.CompletedProcess(command, 1, "", "synthetic failure")

    manager, _root, _exits = make_manager(
        tmp_path,
        source=source,
        installer_runner=installer,
    )
    monkeypatch.setattr(
        "runner_mcp.self_update.clean_head",
        lambda root: {"commit": current["commit"], "clean": True},
    )

    started = manager.start(target)
    result = wait_terminal(manager, started["job_id"])

    assert result["state"] == "failed"
    assert result["error_category"] == "install_recovery_required"
    assert result["restart_required"] is False
    status = manager.runtime_status()
    assert status["install_recovery_pending"] is True
    assert status["self_update_ready"] is False
    with pytest.raises(SelfUpdateError, match="recovery is still pending"):
        manager.start("6" * 40)


def test_restart_failure_restores_pending_marker(tmp_path: Path) -> None:
    config = tmp_path / "config-restart"
    config.mkdir()
    commit = "e" * 40
    _write_restart_marker(config, "github-watcher", commit)

    def fail_restart() -> None:
        raise OSError("synthetic exec failure")

    with pytest.raises(SelfUpdateError, match="could not restart"):
        run_restart_if_requested(config, "github-watcher", fail_restart)

    assert restart_marker_commit(config, "github-watcher") == commit
    assert restart_pending_count(config) == 1


def test_restart_marker_batch_rolls_back_partial_write(tmp_path: Path) -> None:
    config = tmp_path / "config-batch"
    config.mkdir()
    unsafe = restart_marker_path(config, "github-watcher")
    unsafe.symlink_to(tmp_path / "missing-target")

    with pytest.raises(SelfUpdateError, match="unsafe"):
        _write_restart_markers(config, "f" * 40)

    assert not restart_marker_path(config, "completion-watcher").exists()
    assert not restart_marker_path(config, "server").exists()


def test_invalid_installed_state_fails_closed(tmp_path: Path) -> None:
    manager, _root, _exits = make_manager(tmp_path)
    state = manager._state_path()
    state.write_text('{"commit":"not-a-commit"}', encoding="utf-8")

    with pytest.raises(SelfUpdateError, match="state is invalid"):
        manager.runtime_status()


def test_installed_state_fsyncs_file_and_parent_directory(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    manager, _root, _exits = make_manager(tmp_path)
    observed: list[str] = []
    real_fsync = os.fsync

    def tracking_fsync(fd: int) -> None:
        mode = os.fstat(fd).st_mode
        if stat.S_ISREG(mode):
            observed.append("file")
        elif stat.S_ISDIR(mode):
            observed.append("directory")
        else:
            observed.append("other")
        real_fsync(fd)

    monkeypatch.setattr("runner_mcp.self_update.os.fsync", tracking_fsync)

    manager._record_installed_commit("a" * 40)

    assert observed == ["file", "directory"]


def test_pending_activation_blocks_next_self_update(tmp_path: Path) -> None:
    manager, _root, _exits = make_manager(tmp_path)
    _write_restart_marker(manager.config_dir, "server", "a" * 40)

    with pytest.raises(SelfUpdateError, match="activation is still pending"):
        manager.start("b" * 40)


def test_post_install_activation_failure_is_distinguished(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    installs: list[list[str]] = []

    def installer(command, **kwargs):
        installs.append(list(command))
        if len(command) > 3 and command[3] == "wheel":
            stage_fake_wheel(list(command))
        return subprocess.CompletedProcess(command, 0, "", "")

    manager, _root, _exits = make_manager(
        tmp_path,
        installer_runner=installer,
    )
    commit = "c" * 40
    monkeypatch.setattr(
        "runner_mcp.self_update.clean_head",
        lambda root: {"commit": commit, "clean": True},
    )
    monkeypatch.setattr(
        "runner_mcp.self_update._write_restart_markers",
        lambda *_args, **_kwargs: (_ for _ in ()).throw(
            SelfUpdateError("synthetic activation failure")
        ),
    )

    started = manager.start(commit)
    result = wait_terminal(manager, started["job_id"])

    assert installs
    assert result["state"] == "failed"
    assert result["error_category"] == "activation_failed"
    assert result["restart_required"] is True


def test_restart_marker_rejects_symlink(tmp_path: Path) -> None:
    config = tmp_path / "config"
    config.mkdir()
    target = tmp_path / "target"
    target.write_text("a" * 40 + "\n", encoding="utf-8")
    marker = restart_marker_path(config, "github-watcher")
    marker.symlink_to(target)

    with pytest.raises(SelfUpdateError, match="unsafe"):
        consume_restart_marker(config, "github-watcher")


def test_external_resource_uses_explicit_loopback_server_bind(tmp_path: Path) -> None:
    project = tmp_path / "project-loopback"
    registry = make_registry(project)
    guard = OperatorSafetyGuard(
        stop_file=tmp_path / "stop-loopback",
        retention=RetentionPolicy(),
        retention_confirmed=True,
    )
    manager = SelfUpdateManager(
        config_dir=tmp_path / "config-loopback",
        registry=registry,
        safety=guard,
        tests=FakeTests(),
        source=FakeSource(),
        resource_url="https://example.invalid/mcp",
        server_bind_host="127.0.0.1",
        server_bind_port=8000,
    )

    assert manager.runtime_status()["self_update_ready"] is True


def test_external_resource_without_explicit_bind_is_not_restart_ready(
    tmp_path: Path,
) -> None:
    project = tmp_path / "project-external"
    registry = make_registry(project)
    guard = OperatorSafetyGuard(
        stop_file=tmp_path / "stop-external",
        retention=RetentionPolicy(),
        retention_confirmed=True,
    )
    manager = SelfUpdateManager(
        config_dir=tmp_path / "config-external",
        registry=registry,
        safety=guard,
        tests=FakeTests(),
        source=FakeSource(),
        resource_url="https://example.invalid/mcp",
    )

    assert manager.runtime_status()["self_update_ready"] is False
    with pytest.raises(SelfUpdateError, match="loopback restart runtime"):
        manager.start("a" * 40)


def test_explicit_server_bind_rejects_non_loopback_host(tmp_path: Path) -> None:
    project = tmp_path / "project-invalid-bind"
    registry = make_registry(project)
    guard = OperatorSafetyGuard(
        stop_file=tmp_path / "stop-invalid-bind",
        retention=RetentionPolicy(),
        retention_confirmed=True,
    )

    with pytest.raises(SelfUpdateError, match="server bind is invalid"):
        SelfUpdateManager(
            config_dir=tmp_path / "config-invalid-bind",
            registry=registry,
            safety=guard,
            tests=FakeTests(),
            source=FakeSource(),
            resource_url="https://example.invalid/mcp",
            server_bind_host="0.0.0.0",
            server_bind_port=8000,
        )


def test_server_reexec_preserves_explicit_loopback_bind(tmp_path: Path) -> None:
    executable = tmp_path / "bin" / "runner-mcp"
    executable.parent.mkdir()
    executable.write_text("#!/bin/sh\n", encoding="utf-8")
    executable.chmod(0o700)
    config = tmp_path / "config"
    config.mkdir()
    calls: list[tuple[str, list[str]]] = []

    original_prefix = __import__("sys").prefix
    try:
        __import__("sys").prefix = str(tmp_path)
        reexec_component(
            config,
            "server",
            server_host="localhost",
            server_port=8123,
            exec_fn=lambda path, argv: calls.append((path, argv)),
        )
    finally:
        __import__("sys").prefix = original_prefix

    assert calls == [
        (
            str(executable),
            [
                str(executable),
                "--config-dir",
                str(config.resolve()),
                "serve",
                "--host",
                "localhost",
                "--port",
                "8123",
            ],
        )
    ]



def test_local_install_recovery_requires_operator_stop(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    baseline = "7" * 40
    target = "8" * 40

    def installer(command, **kwargs):
        command = list(command)
        if len(command) > 3 and command[3] == "wheel":
            stage_fake_wheel(command)
        return subprocess.CompletedProcess(command, 0, "", "")

    manager, project, _exits = make_manager(
        tmp_path,
        installer_runner=installer,
    )
    manager._record_installed_commit(baseline)
    manager._package_installer.build_wheel(
        source_root=project,
        job_id="9" * 32,
        label="baseline",
    )
    manager._package_installer.begin_transaction(
        job_id="9" * 32,
        target_commit=target,
        baseline_commit=baseline,
    )
    monkeypatch.setattr(
        "runner_mcp.self_update.clean_head",
        lambda root: {"commit": baseline, "clean": True},
    )

    with pytest.raises(SelfUpdateError, match="emergency stop"):
        manager.recover_installation()

    assert manager.runtime_status()["install_recovery_pending"] is True


def test_local_install_recovery_restores_verified_baseline(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    baseline = "a" * 40
    target = "b" * 40
    current = {"commit": target}

    class RecoverySource(FakeSource):
        def restore_project_main_commit_for_recovery(self, project: str, commit: str):
            result = super().restore_project_main_commit_for_recovery(project, commit)
            current["commit"] = commit
            return result

    source = RecoverySource()
    calls: list[list[str]] = []

    def installer(command, **kwargs):
        command = list(command)
        calls.append(command)
        if len(command) > 3 and command[3] == "wheel":
            stage_fake_wheel(command)
        return subprocess.CompletedProcess(command, 0, "", "")

    manager, project, _exits = make_manager(
        tmp_path,
        source=source,
        installer_runner=installer,
    )
    manager._record_installed_commit(target)
    job_id = "c" * 32
    manager._package_installer.build_wheel(
        source_root=project,
        job_id=job_id,
        label="baseline",
    )
    manager._package_installer.begin_transaction(
        job_id=job_id,
        target_commit=target,
        baseline_commit=baseline,
    )
    assert manager.safety.stop_file is not None
    manager.safety.stop_file.touch()
    monkeypatch.setattr(
        "runner_mcp.self_update.clean_head",
        lambda root: {"commit": current["commit"], "clean": True},
    )

    result = manager.recover_installation()

    assert result == {
        "recovered": True,
        "job_id": job_id,
        "commit": baseline,
    }
    assert source.recovery_calls == [("runner-mcp", baseline)]
    assert current["commit"] == baseline
    assert manager.runtime_status()["last_installed_commit"] == baseline
    assert manager.runtime_status()["install_recovery_pending"] is False
    assert not (manager._package_installer.artifacts_root / job_id).exists()
    assert any(len(command) > 3 and command[3] == "install" for command in calls)
    assert any(len(command) > 1 and command[1] == "-c" for command in calls)


def test_local_install_recovery_refuses_transaction_without_baseline(
    tmp_path: Path,
) -> None:
    manager, _project, _exits = make_manager(tmp_path)
    manager._package_installer.begin_transaction(
        job_id="d" * 32,
        target_commit="e" * 40,
        baseline_commit=None,
    )
    assert manager.safety.stop_file is not None
    manager.safety.stop_file.touch()

    with pytest.raises(SelfUpdateError, match="no automatic baseline"):
        manager.recover_installation()

    assert manager.runtime_status()["install_recovery_pending"] is True


def test_local_install_recovery_refuses_pending_activation(
    tmp_path: Path,
) -> None:
    manager, project, _exits = make_manager(tmp_path)
    baseline = "1" * 40
    target = "2" * 40

    def fake_runner(command, **kwargs):
        command = list(command)
        if len(command) > 3 and command[3] == "wheel":
            stage_fake_wheel(command)
        return subprocess.CompletedProcess(command, 0, "", "")

    manager._package_installer._runner = fake_runner
    manager._package_installer.build_wheel(
        source_root=project,
        job_id="3" * 32,
        label="baseline",
    )
    manager._package_installer.begin_transaction(
        job_id="3" * 32,
        target_commit=target,
        baseline_commit=baseline,
    )
    assert manager.safety.stop_file is not None
    manager.safety.stop_file.touch()
    _write_restart_marker(manager.config_dir, "server", target)

    with pytest.raises(SelfUpdateError, match="activation recovery"):
        manager.recover_installation()

    assert manager.runtime_status()["install_recovery_pending"] is True


def test_self_update_fails_closed_when_dependency_contract_changes(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    source = FakeSource()
    manager, root, _exits = make_manager(tmp_path, source=source)
    baseline = "1" * 40
    target = "2" * 40
    manager._record_installed_commit(baseline)
    baseline_pyproject = (root / "pyproject.toml").read_text(encoding="utf-8")
    current = {"commit": baseline}

    monkeypatch.setattr(
        manager._package_installer,
        "build_wheel",
        lambda **kwargs: root / "baseline.whl",
    )

    def sync(_project: str, commit: str):
        source.calls.append((_project, commit))
        current["commit"] = commit
        if commit == target:
            (root / "pyproject.toml").write_text(
                """[build-system]\nrequires = ["setuptools>=75"]\nbuild-backend = "setuptools.build_meta"\n\n[project]\nname = "runner-mcp"\nversion = "0.1.0"\nrequires-python = ">=3.12"\ndependencies = ["mcp>=2.0,<3", "new-runtime>=1"]\n\n[project.optional-dependencies]\ndev = ["pytest>=8,<9", "ruff>=0.13,<1"]\n""",
                encoding="utf-8",
            )
        elif commit == baseline:
            (root / "pyproject.toml").write_text(
                baseline_pyproject,
                encoding="utf-8",
            )
        return {"project": _project, "commit": commit, "changed": True}

    source.sync_project_main_tip = sync
    source.sync_project_main_commit = sync
    monkeypatch.setattr(
        "runner_mcp.self_update.clean_head",
        lambda project_root: {"commit": current["commit"], "clean": True},
    )

    result = wait_terminal(manager, manager.start(target)["job_id"])

    assert result["state"] == "failed"
    assert result["error_category"] == "dependency_contract_changed"
    assert source.calls == [
        ("runner-mcp", target),
        ("runner-mcp", baseline),
    ]
    assert current["commit"] == baseline
    assert manager._package_installer.pending_transaction() is None


def test_compatibility_contract_is_canonical_and_host_neutral(tmp_path: Path) -> None:
    root = tmp_path / "source"
    root.mkdir()
    (root / "pyproject.toml").write_text(
        """[build-system]\nrequires = ["z-build", "a-build"]\nbuild-backend = "example.backend"\n\n[project]\nname = "runner-mcp"\nversion = "0.1.0"\nrequires-python = ">=3.12"\ndependencies = ["z-runtime", "a-runtime"]\n\n[project.optional-dependencies]\ndev = ["z-test", "a-test"]\n""",
        encoding="utf-8",
    )

    contract = _compatibility_contract(root)

    assert contract == {
        "schema": 1,
        "requires_python": ">=3.12",
        "build_backend": "example.backend",
        "build_requires": ["a-build", "z-build"],
        "runtime_dependencies": ["a-runtime", "z-runtime"],
        "validation_dependencies": ["a-test", "z-test"],
    }
    assert str(root) not in str(contract)


def test_local_recovery_qualification_interrupts_after_install_and_recovers(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    baseline = "6" * 40
    target = "7" * 40
    current = {"commit": baseline}

    class QualificationSource(FakeSource):
        def sync_project_main_tip(self, project: str, commit: str):
            result = super().sync_project_main_tip(project, commit)
            current["commit"] = commit
            return result

        def restore_project_main_commit_for_recovery(self, project: str, commit: str):
            result = super().restore_project_main_commit_for_recovery(project, commit)
            current["commit"] = commit
            return result

    source = QualificationSource()
    calls: list[list[str]] = []

    def installer(command, **kwargs):
        command = list(command)
        calls.append(command)
        if len(command) > 3 and command[3] == "wheel":
            stage_fake_wheel(command)
        return subprocess.CompletedProcess(command, 0, "", "")

    manager, _project, _exits = make_manager(
        tmp_path,
        source=source,
        installer_runner=installer,
    )
    manager._record_installed_commit(baseline)
    monkeypatch.setattr(
        "runner_mcp.self_update.clean_head",
        lambda root: {"commit": current["commit"], "clean": True},
    )

    result = manager.qualify_install_recovery(target)

    assert result["interrupted"] is True
    assert result["commit"] == target
    assert result["recovery_required"] is True
    transaction = manager._package_installer.pending_transaction()
    assert transaction is not None
    assert transaction["job_id"] == result["job_id"]
    assert transaction["target_commit"] == target
    assert transaction["baseline_commit"] == baseline
    assert current["commit"] == target
    assert manager.runtime_status()["install_recovery_pending"] is True
    assert manager.status(result["job_id"])["state"] == "installing"

    install_calls = [
        command
        for command in calls
        if len(command) > 3 and command[3] == "install"
    ]
    verify_calls = [
        command
        for command in calls
        if len(command) > 1
        and command[1:] == ["-c", "import runner_mcp; import runner_mcp.self_update"]
    ]
    assert len(install_calls) == 1
    assert verify_calls == []

    with pytest.raises(SelfUpdateError, match="recovery is still pending"):
        manager.start("8" * 40)

    assert manager.safety.stop_file is not None
    manager.safety.stop_file.touch()
    recovered = manager.recover_installation()

    assert recovered["job_id"] == result["job_id"]
    assert recovered["commit"] == baseline
    assert current["commit"] == baseline
    assert manager.runtime_status()["install_recovery_pending"] is False
    assert manager.runtime_status()["last_installed_commit"] == baseline
    assert manager.status(result["job_id"])["state"] == "interrupted"


def test_runtime_status_exposes_source_baseline_alignment(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    manager, _project, _exits = make_manager(tmp_path)
    installed = "a" * 40
    manager._record_installed_commit(installed)
    monkeypatch.setattr(
        "runner_mcp.self_update.clean_head",
        lambda _root: {"commit": installed, "clean": True},
    )

    status = manager.runtime_status()

    assert status["last_installed_commit"] == installed
    assert status["source_commit"] == installed
    assert status["source_baseline_aligned"] is True
    assert status["self_update_ready"] is True


def test_source_baseline_drift_blocks_before_job_queue(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    manager, _project, _exits = make_manager(tmp_path)
    installed = "a" * 40
    source = "b" * 40
    manager._record_installed_commit(installed)
    monkeypatch.setattr(
        "runner_mcp.self_update.clean_head",
        lambda _root: {"commit": source, "clean": True},
    )

    status = manager.runtime_status()

    assert status["last_installed_commit"] == installed
    assert status["source_commit"] == source
    assert status["source_baseline_aligned"] is False
    assert status["self_update_ready"] is False

    with pytest.raises(SelfUpdateError, match="source baseline drift detected"):
        manager.start("c" * 40)

    assert manager.runtime_status()["latest_self_update_job"] is None


def test_source_baseline_unavailable_blocks_before_job_queue(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    manager, _project, _exits = make_manager(tmp_path)
    installed = "a" * 40
    manager._record_installed_commit(installed)

    def unavailable(_root: Path):
        from runner_mcp.source_control import SourceControlError

        raise SourceControlError("private source detail")

    monkeypatch.setattr("runner_mcp.self_update.clean_head", unavailable)

    status = manager.runtime_status()

    assert status["source_commit"] is None
    assert status["source_baseline_aligned"] is False
    assert status["self_update_ready"] is False

    with pytest.raises(SelfUpdateError, match="source baseline is unavailable") as captured:
        manager.start("c" * 40)

    assert "private source detail" not in str(captured.value)
    assert manager.runtime_status()["latest_self_update_job"] is None


def test_runtime_status_proves_active_runtime_alignment(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    installed = "a" * 40
    manager, _project, _exits = make_manager(
        tmp_path,
        active_revision_provider=lambda: installed,
    )
    manager._record_installed_commit(installed)
    monkeypatch.setattr(
        "runner_mcp.self_update.clean_head",
        lambda _root: {"commit": installed, "clean": True},
    )

    status = manager.runtime_status()

    assert status["active_runtime_revision"] == installed
    assert status["runtime_activation_aligned"] is True
    assert status["self_update_ready"] is True


def test_old_active_runtime_blocks_next_self_update_before_queue(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    installed = "b" * 40
    active = "a" * 40
    manager, _project, _exits = make_manager(
        tmp_path,
        active_revision_provider=lambda: active,
    )
    manager._record_installed_commit(installed)
    monkeypatch.setattr(
        "runner_mcp.self_update.clean_head",
        lambda _root: {"commit": installed, "clean": True},
    )

    status = manager.runtime_status()

    assert status["active_runtime_revision"] == active
    assert status["runtime_activation_aligned"] is False
    assert status["self_update_ready"] is False

    with pytest.raises(SelfUpdateError, match="activation is not proven"):
        manager.start("c" * 40)

    assert manager.runtime_status()["latest_self_update_job"] is None


def test_unavailable_active_runtime_identity_fails_closed_when_proof_is_required(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    installed = "a" * 40

    def unavailable() -> str:
        raise RuntimeError("private runtime detail")

    manager, _project, _exits = make_manager(
        tmp_path,
        active_revision_provider=unavailable,
    )
    manager._record_installed_commit(installed)
    monkeypatch.setattr(
        "runner_mcp.self_update.clean_head",
        lambda _root: {"commit": installed, "clean": True},
    )

    status = manager.runtime_status()

    assert status["active_runtime_revision"] is None
    assert status["runtime_activation_aligned"] is False
    assert status["self_update_ready"] is False

    with pytest.raises(SelfUpdateError, match="activation is not proven") as captured:
        manager.start("c" * 40)

    assert "private runtime detail" not in str(captured.value)
    assert manager.runtime_status()["latest_self_update_job"] is None


@pytest.mark.parametrize(
    ("candidate", "expected"),
    [
        (None, None),
        ("not-a-commit", None),
        ("A" * 40, None),
        (0, None),
        ("b" * 40, "b" * 40),
    ],
)
def test_active_runtime_revision_provider_fails_closed_for_unproven_values(
    tmp_path: Path, candidate: object, expected: str | None
) -> None:
    manager, _project, _exits = make_manager(
        tmp_path, active_revision_provider=lambda: candidate
    )
    assert manager._active_runtime_revision() == expected


@pytest.mark.parametrize(
    "failure",
    [OSError, RuntimeError, TypeError, ValueError, KeyError, IndexError, AttributeError],
)
def test_active_runtime_revision_provider_failure_is_bounded(
    tmp_path: Path, failure: type[Exception]
) -> None:
    def broken_provider() -> str:
        raise failure("private runtime information must not escape")

    manager, _project, _exits = make_manager(
        tmp_path, active_revision_provider=broken_provider
    )
    assert manager._active_runtime_revision() is None


def test_runtime_status_stale_historical_commit_must_not_be_update_ready(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    manager, _project, _exits = make_manager(
        tmp_path, active_revision_provider=lambda: None
    )
    manager._record_installed_commit("a" * 40)
    monkeypatch.setattr(
        "runner_mcp.self_update.clean_head",
        lambda _root: {"commit": "b" * 40, "clean": True},
    )
    status = manager.runtime_status()
    assert status["last_installed_commit"] == "a" * 40
    assert status["source_commit"] == "b" * 40
    assert status["source_baseline_aligned"] is False
    assert status["active_runtime_revision"] is None
    assert status["runtime_activation_aligned"] is False
    assert status["self_update_ready"] is False


@pytest.mark.parametrize("failure", [KeyError, IndexError, AttributeError])
def test_revision_provider_metadata_error_does_not_enable_a_stale_update(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    failure: type[Exception],
) -> None:
    historical_commit = "a" * 40

    def missing_metadata() -> str:
        raise failure("private attestation metadata must not escape")

    manager, _project, _exits = make_manager(
        tmp_path, active_revision_provider=missing_metadata
    )
    manager._record_installed_commit(historical_commit)
    monkeypatch.setattr(
        "runner_mcp.self_update.clean_head",
        lambda _root: {"commit": historical_commit, "clean": True},
    )

    status = manager.runtime_status()
    assert status["last_installed_commit"] == historical_commit
    assert status["source_baseline_aligned"] is True
    assert status["active_runtime_revision"] is None
    assert status["runtime_activation_aligned"] is False
    assert status["self_update_ready"] is False

    with pytest.raises(SelfUpdateError, match="activation is not proven") as captured:
        manager.start("b" * 40)
    assert "private attestation metadata" not in str(captured.value)
    assert manager.runtime_status()["latest_self_update_job"] is None


@pytest.mark.parametrize(
    "source_state",
    [
        None,
        {},
        {"commit": "a" * 40},
        {"commit": "a" * 40, "clean": False},
        {"commit": "a" * 40, "clean": 1},
        {"commit": None, "clean": True},
        {"commit": "A" * 40, "clean": True},
        {"commit": "not-a-revision", "clean": True},
        {"commit": 1234, "clean": True},
        ["a" * 40],
    ],
)
def test_malformed_source_baseline_evidence_is_never_update_ready(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    source_state: object,
) -> None:
    historical_commit = "a" * 40
    manager, _project, _exits = make_manager(
        tmp_path, active_revision_provider=lambda: historical_commit
    )
    manager._record_installed_commit(historical_commit)
    monkeypatch.setattr(
        "runner_mcp.self_update.clean_head",
        lambda _root: source_state,
    )

    status = manager.runtime_status()
    assert status["last_installed_commit"] == historical_commit
    assert status["source_commit"] is None
    assert status["source_baseline_aligned"] is False
    assert status["active_runtime_revision"] == historical_commit
    assert status["runtime_activation_aligned"] is True
    assert status["self_update_ready"] is False

    with pytest.raises(SelfUpdateError, match="source baseline is unavailable"):
        manager.start("b" * 40)
    assert manager.runtime_status()["latest_self_update_job"] is None


def test_source_baseline_provider_exception_is_denied_without_leaking_details(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    manager, _project, _exits = make_manager(
        tmp_path, active_revision_provider=lambda: "a" * 40
    )
    manager._record_installed_commit("a" * 40)

    def bad_source(_root: Path) -> object:
        raise ValueError("private checkout details must remain private")

    monkeypatch.setattr("runner_mcp.self_update.clean_head", bad_source)
    status = manager.runtime_status()
    assert status["source_commit"] is None
    assert status["source_baseline_aligned"] is False
    assert status["self_update_ready"] is False
    with pytest.raises(SelfUpdateError, match="source baseline is unavailable") as caught:
        manager.start("b" * 40)
    assert "private checkout details" not in str(caught.value)
    assert manager.runtime_status()["latest_self_update_job"] is None


def test_provisional_activation_keeps_baseline_transaction_through_restart(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The old wheel must survive an install and a new-process restart."""
    baseline, target = "a" * 40, "b" * 40
    live = {"commit": baseline}

    class PinnedSource(FakeSource):
        def sync_project_main_tip(self, project: str, commit: str):
            live["commit"] = commit
            return super().sync_project_main_tip(project, commit)

        def restore_project_main_commit_for_recovery(self, project: str, commit: str):
            live["commit"] = commit
            return super().restore_project_main_commit_for_recovery(project, commit)

    def installer(command, **kwargs):
        command = list(command)
        if len(command) > 3 and command[3] == "wheel":
            stage_fake_wheel(command)
        return subprocess.CompletedProcess(command, 0, "", "")

    source = PinnedSource()
    manager, _root, _exits = make_manager(
        tmp_path, source=source, installer_runner=installer,
        retain_activation_baseline=True,
    )
    manager._record_installed_commit(baseline)
    monkeypatch.setattr(
        "runner_mcp.self_update.clean_head",
        lambda _root: {"commit": live["commit"], "clean": True},
    )

    finished = wait_terminal(manager, manager.start(target)["job_id"])
    assert finished["state"] == "completed"
    assert finished["restart_required"] is True
    transaction = manager._package_installer.pending_transaction()
    assert transaction is not None
    assert transaction["job_id"] == finished["job_id"]
    assert transaction["target_commit"] == target
    assert transaction["baseline_commit"] == baseline
    previous = manager._package_installer.staged_wheel(
        job_id=finished["job_id"], label="baseline",
    )
    assert previous.exists()
    assert manager.runtime_status()["provisional_activation_pending"] is True
    assert manager.runtime_status()["provisional_baseline_wheel_present"] is True
    assert manager.runtime_status()["install_recovery_pending"] is True

    for component in ("server", "github-watcher", "completion-watcher"):
        assert consume_restart_marker(manager.config_dir, component) is True

    # Restarting the manager must not erase the retained wheel.
    restarted, _root, _exits = make_manager(
        tmp_path, source=source, installer_runner=installer,
        retain_activation_baseline=True,
    )
    assert restarted.runtime_status()["provisional_activation_pending"] is True
    assert restarted.runtime_status()["provisional_baseline_wheel_present"] is True
    saved_wheel = restarted._package_installer.staged_wheel(
        job_id=finished["job_id"], label="baseline",
    )
    assert saved_wheel.exists()
    # A transaction and completed job alone cannot certify a retained wheel.
    original_bytes = saved_wheel.read_bytes()
    saved_wheel.unlink()
    missing = restarted.runtime_status()
    assert missing["provisional_activation_pending"] is True
    assert missing["install_recovery_pending"] is True
    assert missing["provisional_baseline_wheel_present"] is False
    assert missing["self_update_ready"] is False
    saved_wheel.write_bytes(original_bytes)
    saved_wheel.chmod(0o600)
    assert restarted.runtime_status()["provisional_baseline_wheel_present"] is True
    with pytest.raises(SelfUpdateError, match="recovery is still pending"):
        restarted.start("c" * 40)

    # The existing explicitly authorized emergency-stop recovery still works.
    restarted.safety.stop_file.touch()
    receipt = restarted.recover_installation()
    assert receipt["recovered"] is True
    assert live["commit"] == baseline
    assert restarted._package_installer.pending_transaction() is None
    assert restarted.runtime_status()["provisional_activation_pending"] is False
    assert restarted.runtime_status()["provisional_baseline_wheel_present"] is None


def test_provisional_mode_refuses_first_install_without_baseline(tmp_path: Path) -> None:
    manager, _project, _exits = make_manager(
        tmp_path, retain_activation_baseline=True,
    )
    with pytest.raises(SelfUpdateError, match="requires an existing recorded rollback baseline"):
        manager.start("f" * 40)
    assert manager._package_installer.pending_transaction() is None


@pytest.mark.parametrize("bad", [None, "true", 1, [], {}])
def test_provisional_flag_must_be_an_explicit_boolean(
    tmp_path: Path, bad: object,
) -> None:
    with pytest.raises(SelfUpdateError, match="retention flag is invalid"):
        make_manager(tmp_path, retain_activation_baseline=bad)


def test_legacy_update_keeps_current_behavior_by_default(tmp_path: Path) -> None:
    manager, _project, _exits = make_manager(tmp_path)
    assert manager._retain_activation_baseline is False
    assert manager.runtime_status()["provisional_activation_pending"] is False
    assert manager.runtime_status()["provisional_baseline_wheel_present"] is None


def test_managed_handoff_retains_restart_marker_for_independent_a7_ack(
    tmp_path: Path,
) -> None:
    """Process handoff is not a same-client result or durable ACK."""
    calls: list[bool] = []
    manager, _project, exits = make_manager(
        tmp_path,
        retain_activation_baseline=True,
        server_activation_scheduler=lambda: calls.append(True),
    )
    commit = "a" * 40
    _write_restart_marker(manager.config_dir, "server", commit)
    manager._schedule_server_restart()
    deadline = time.monotonic() + 2.5
    while not calls and time.monotonic() < deadline:
        time.sleep(0.02)
    assert calls == [True]
    assert exits == []
    assert restart_marker_commit(manager.config_dir, "server") == commit
    assert restart_pending_count(manager.config_dir) >= 1


def test_managed_handoff_requires_retained_baseline(
    tmp_path: Path,
) -> None:
    with pytest.raises(SelfUpdateError, match="retained independent recovery"):
        make_manager(
            tmp_path,
            retain_activation_baseline=False,
            server_activation_scheduler=lambda: None,
        )



def test_managed_update_denies_missing_supervisor_before_any_job(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Een ingestelde callback is geen bewijs van een werkende supervisor."""
    from runner_mcp.self_update_activation import ManagedServerActivationError

    manager, _project, _exits = make_manager(
        tmp_path,
        retain_activation_baseline=True,
        server_activation_scheduler=lambda: None,
    )

    def unavailable(_config_dir: Path):
        raise ManagedServerActivationError("no original managed server")

    monkeypatch.setattr(
        "runner_mcp.self_update_activation.managed_server_activation_status",
        unavailable,
    )
    observed = manager.runtime_status()
    assert observed["managed_server_supervisor_ready"] is False
    assert observed["managed_server_supervisor_backend"] is None
    assert observed["self_update_ready"] is False
    with pytest.raises(SelfUpdateError, match="safe loopback restart runtime"):
        manager.start("a" * 40)
    assert manager._jobs == {}
    assert manager._package_installer.pending_transaction() is None
    assert restart_pending_count(manager.config_dir) == 0


@pytest.mark.parametrize(
    "backend,enabled,active",
    [
        ("cron", True, True),
        ("systemd-user", True, True),
        ("cron", False, True),
        ("systemd-user", True, False),
    ],
)
def test_managed_update_preflight_uses_real_supervisor_ready_state(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
    backend: str, enabled: bool, active: bool,
) -> None:
    """Een andere rol of alleen een ingeplande callback opent de gate niet."""
    from runner_mcp.self_update_activation import (
        ManagedServerActivationStatus,
        ManagedServerBackend,
    )

    manager, _project, _exits = make_manager(
        tmp_path,
        retain_activation_baseline=True,
        server_activation_scheduler=lambda: None,
    )
    monkeypatch.setattr(
        "runner_mcp.self_update_activation.managed_server_activation_status",
        lambda _config_dir: ManagedServerActivationStatus(
            backend=ManagedServerBackend(backend),
            installed=True,
            enabled=enabled,
            active=active,
        ),
    )
    observed = manager.runtime_status()
    expected = enabled and active
    assert observed["managed_server_supervisor_ready"] is expected
    assert observed["managed_server_supervisor_backend"] == backend
    assert manager._restart_ready() is expected
    if not expected:
        with pytest.raises(SelfUpdateError, match="safe loopback restart runtime"):
            manager.start("a" * 40)
        assert manager._jobs == {}


def test_legacy_restart_readiness_does_not_claim_managed_supervisor(
    tmp_path: Path,
) -> None:
    """De bestaande expliciete lokale reexec wordt niet uitgeschakeld."""
    manager, _project, _exits = make_manager(tmp_path)
    observed = manager.runtime_status()
    assert manager._restart_ready() is True
    assert observed["managed_server_supervisor_ready"] is None
    assert observed["managed_server_supervisor_backend"] is None


@pytest.mark.parametrize(
    "failure",
    ["main_advanced", "remote_unavailable"],
)
def test_main_tip_change_after_validation_refuses_install_and_restores_source(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, failure: str,
) -> None:
    """An old code-equal wheel must never enter a transaction after main moves."""
    from runner_mcp.source_control import SourceControlError

    baseline, target = "1" * 40, "2" * 40
    current = {"commit": baseline}
    attempted: list[str] = []

    class StaleAtInstallSource(FakeSource):
        def sync_project_main_tip(self, project: str, commit: str):
            result = super().sync_project_main_tip(project, commit)
            if self.calls.count((project, target)) > 1:
                if failure == "remote_unavailable":
                    raise SourceControlError("remote main cannot be attested")
                raise SourceControlError("Requested commit is not the current required remote ref")
            current["commit"] = commit
            return result

        def sync_project_main_commit(self, project: str, commit: str):
            current["commit"] = commit
            return super().sync_project_main_commit(project, commit)

    source = StaleAtInstallSource()
    tests = FakeTests()
    manager, _root, _exits = make_manager(tmp_path, source=source, tests=tests)
    manager._record_installed_commit(baseline)
    monkeypatch.setattr(
        "runner_mcp.self_update.clean_head",
        lambda _root: {"commit": current["commit"], "clean": True},
    )
    monkeypatch.setattr(
        manager._package_installer, "build_wheel",
        lambda **kwargs: tmp_path / f"{kwargs['label']}.whl",
    )
    monkeypatch.setattr(
        manager._package_installer, "staged_wheel_sha256",
        lambda **kwargs: "a" * 64,
    )
    monkeypatch.setattr(
        manager._package_installer, "begin_transaction",
        lambda **kwargs: attempted.append("begin_transaction"),
    )
    monkeypatch.setattr(
        manager._package_installer, "install_wheel",
        lambda *args, **kwargs: attempted.append("install_wheel"),
    )

    finished = wait_terminal(manager, manager.start(target)["job_id"])
    assert finished["state"] == "failed"
    assert finished["error_category"] == "release_admission_changed"
    assert tests.started == ["lint", "unit"]
    assert attempted == []
    assert source.calls == [
        ("runner-mcp", target),
        ("runner-mcp", target),
        ("runner-mcp", baseline),
    ]
    assert current["commit"] == baseline
    assert manager.runtime_status()["last_installed_commit"] == baseline
    assert manager._package_installer.pending_transaction() is None
    assert restart_pending_count(manager.config_dir) == 0


@pytest.mark.parametrize("backend", ["cron", "systemd-user"])
def test_managed_supervisor_loss_after_tests_blocks_before_install(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, backend: str,
) -> None:
    """Supervisor loss during long tests must not start an install transaction."""
    from runner_mcp.self_update_activation import (
        ManagedServerActivationStatus,
        ManagedServerBackend,
    )

    baseline, target = "1" * 40, "2" * 40
    current = {"commit": baseline}
    supervisor = {"active": True}

    class StatefulSource(FakeSource):
        def sync_project_main_tip(self, project: str, commit: str):
            current["commit"] = commit
            return super().sync_project_main_tip(project, commit)

        def sync_project_main_commit(self, project: str, commit: str):
            current["commit"] = commit
            return super().sync_project_main_commit(project, commit)

    source = StatefulSource()
    tests = FakeTests()
    manager, _project, _exits = make_manager(
        tmp_path,
        source=source,
        tests=tests,
        retain_activation_baseline=True,
        server_activation_scheduler=lambda: None,
    )
    manager._record_installed_commit(baseline)
    monkeypatch.setattr(
        "runner_mcp.self_update.clean_head",
        lambda _root: {"commit": current["commit"], "clean": True},
    )

    observations: list[bool] = []

    def observe(_config_dir: Path) -> ManagedServerActivationStatus:
        observations.append(supervisor["active"])
        return ManagedServerActivationStatus(
            backend=ManagedServerBackend(backend),
            installed=True,
            enabled=True,
            active=supervisor["active"],
        )

    monkeypatch.setattr(
        "runner_mcp.self_update_activation.managed_server_activation_status",
        observe,
    )
    original_wait = manager._wait_for_profile

    def wait_and_lose_supervisor(profile: str) -> None:
        original_wait(profile)
        if profile == "unit":
            supervisor["active"] = False

    monkeypatch.setattr(manager, "_wait_for_profile", wait_and_lose_supervisor)
    monkeypatch.setattr(
        manager._package_installer, "build_wheel",
        lambda **kwargs: tmp_path / f"{kwargs['label']}.whl",
    )
    monkeypatch.setattr(
        manager._package_installer, "staged_wheel_sha256",
        lambda **kwargs: "a" * 64,
    )
    attempted: list[str] = []
    monkeypatch.setattr(
        manager._package_installer, "begin_transaction",
        lambda **kwargs: attempted.append("transaction"),
    )
    monkeypatch.setattr(
        manager._package_installer, "install_wheel",
        lambda *args, **kwargs: attempted.append("install"),
    )

    finished = wait_terminal(manager, manager.start(target)["job_id"])
    assert finished["state"] == "failed"
    assert finished["error_category"] == "restart_supervisor_unavailable"
    assert observations == [True, False]
    assert tests.started == ["lint", "unit"]
    assert attempted == []
    assert current["commit"] == baseline
    assert source.calls == [
        ("runner-mcp", target),
        ("runner-mcp", target),
        ("runner-mcp", baseline),
    ]
    assert manager._package_installer.pending_transaction() is None
    assert restart_pending_count(manager.config_dir) == 0
