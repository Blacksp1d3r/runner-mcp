from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from runner_mcp import autostart as autostart_module
from runner_mcp import secure_io as secure_io_module
from runner_mcp.autostart import (
    AGENT_BUS_WORKER_UNIT,
    COMPLETION_WATCHER_UNIT,
    FABRIC_AGENT_QUALIFICATION_UNIT,
    FABRIC_LIVE_OVERVIEW_UNIT,
    GITHUB_WATCHER_UNIT,
    MANAGED_MARKER,
    SERVER_UNIT,
    TOPOLOGY_HEARTBEAT_UNIT,
    TUNNEL_UNIT,
    AutostartError,
    _write_managed_unit,
    install_user_services,
    plan_qualification_override_swap,
    remove_user_services,
    render_user_units,
    restart_managed_server_unit,
    user_service_status,
)
from runner_mcp.autostart_activation import AutostartActivationPermit
from runner_mcp.completion_delivery import (
    bootstrap_completion_notifier,
    configure_github_issue_notifier,
)
from runner_mcp.config_manager import configure_github_mailbox
from runner_mcp.github_watcher import GitHubWatcherCursorStore
from runner_mcp.onboarding import SetupAnswers, install_private_configuration



# #341: identical real systemd parser fixture in CI and isolated host pytest.
# No host unit paths, user manager, or PATH replacement of systemd-analyze.
_SYSTEMD_PARSER_TEST_TARGETS = frozenset({"sysinit.target", "network-online.target"})
_SYSTEMD_PARSER_DEPENDENCIES = (
    "After=", "Before=", "Wants=", "Requires=", "BindsTo=", "PartOf=",
)


def _verify_disposable_systemd_units(
    tmp_path: Path, units: dict[str, str], executable: Path,
) -> subprocess.CompletedProcess[str]:
    """Parse original rendered bytes under a private --root fixture, never activate.

    The synthetic executable is checked for file existence by systemd-analyze
    but is NEVER executed; real executable/manager verification is separate.
    """
    analyze = shutil.which("systemd-analyze")
    assert analyze is not None, "Linux qualification image must have systemd-analyze"
    assert units and set(units).issubset(autostart_module.KNOWN_UNITS)
    exe = executable.resolve(strict=True)
    assert exe.is_file() and os.access(exe, os.X_OK)
    assert exe.is_relative_to(tmp_path.resolve(strict=True))

    root = tmp_path / "systemd-parser-root"
    unit_directory = root / "etc/systemd/system"
    unit_directory.mkdir(parents=True)
    synthetic_exe = root / exe.relative_to("/")
    synthetic_exe.parent.mkdir(parents=True, exist_ok=True)
    synthetic_exe.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
    synthetic_exe.chmod(0o755)
    for target in sorted(_SYSTEMD_PARSER_TEST_TARGETS):
        (unit_directory / target).write_text(
            f"[Unit]\nDescription=Test-only {target}\n", encoding="utf-8",
        )

    allowed_dependencies = set(units) | _SYSTEMD_PARSER_TEST_TARGETS
    for name, contents in sorted(units.items()):
        if name not in autostart_module.KNOWN_UNITS or not name.endswith(".service"):
            raise ValueError("unknown unit in disposable systemd fixture")
        for line in contents.splitlines():
            if line.startswith(_SYSTEMD_PARSER_DEPENDENCIES):
                if any(
                    dep not in allowed_dependencies
                    for dep in line.partition("=")[2].split()
                ):
                    raise ValueError("unknown dependency in disposable systemd fixture")
        (unit_directory / name).write_text(contents, encoding="utf-8")

    return subprocess.run(
        [analyze, f"--root={root}", "verify",
         *(f"/etc/systemd/system/{name}" for name in sorted(units))],
        text=True, capture_output=True, timeout=30, check=False,
        env={"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"},
    )


class FakeSystemctl:
    def __init__(self) -> None:
        self.calls: list[list[str]] = []
        self.enabled: set[str] = set()
        self.active: set[str] = set()

    def __call__(self, argv, **kwargs):
        self.calls.append(list(argv))
        assert kwargs["stdin"] is subprocess.DEVNULL
        assert kwargs["stdout"] is subprocess.PIPE
        assert kwargs["stderr"] is subprocess.PIPE
        assert kwargs["text"] is True
        assert kwargs["timeout"] == 30
        assert kwargs["check"] is False
        command = argv[2:]
        returncode = 0
        if command[:1] == ["enable"] and "--now" in command:
            names = [item for item in command[2:] if item.endswith(".service")]
            self.enabled.update(names)
            self.active.update(names)
        elif command[:1] == ["disable"] and "--now" in command:
            names = [item for item in command[2:] if item.endswith(".service")]
            self.enabled.difference_update(names)
            self.active.difference_update(names)
        elif command[:1] == ["is-enabled"]:
            returncode = 0 if command[1] in self.enabled else 1
        elif command[:1] == ["is-active"]:
            returncode = 0 if command[1] in self.active else 3
        return subprocess.CompletedProcess(argv, returncode, "", "")


def _private_config(tmp_path: Path):
    project = tmp_path / "project"
    project.mkdir()
    config = tmp_path / "private"
    paths = install_private_configuration(
        config_dir=config,
        answers=SetupAnswers(
            resource_url="http://127.0.0.1:8000/mcp",
            auth_issuer="http://127.0.0.1:8000/",
            project_code="demo",
            project_name="Demo",
            repository="example/demo",
            project_root=project,
        ),
    )
    executable = tmp_path / "runner-mcp"
    executable.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
    executable.chmod(0o700)
    return paths, executable


def test_migration_plan_is_never_a_cutover_permit() -> None:
    from runner_mcp.autostart import AutostartStatus, plan_cron_to_systemd
    from runner_mcp.cron_autostart import CRON_COMPONENTS, CronComponentStatus

    cron = tuple(
        CronComponentStatus(
            component=name,
            installed=name == "server",
            enabled=name == "server",
            active=False,
        )
        for name in CRON_COMPONENTS
    )
    units = tuple(
        AutostartStatus(name, installed=False, enabled=False, active=False)
        for name in CRON_COMPONENTS
    )
    inputs = {
        "component": "server",
        "expected_hostname": "test-host",
        "expected_uid": 1001,
        "observed_hostname": "test-host",
        "observed_uid": 1001,
        "configured_components": ("server",),
        "cron_managed": True,
        "cron_rows": cron,
        "systemd_rows": units,
        "systemd_manager_reachable": True,
    }
    plan = plan_cron_to_systemd(**inputs)
    assert plan.state == "PLAN_ONLY"
    assert plan.reason_code == "original_host_and_rollback_not_attested"
    assert plan.cron_installed
    assert plan.systemd_units_absent
    assert plan.systemd_manager_reachable
    assert plan.cutover_authorized is False


@pytest.mark.parametrize(
    ("change", "reason"),
    [
        ({"observed_hostname": "other-host"}, "host_or_uid_mismatch"),
        ({"observed_uid": 1002}, "host_or_uid_mismatch"),
        ({"expected_uid": 0, "observed_uid": 0}, "host_or_uid_mismatch"),
        ({"cron_managed": False}, "exact_owned_cron_role_unavailable"),
        ({"configured_components": ()}, "exact_owned_cron_role_unavailable"),
        ({"cron_rows": ()}, "exact_owned_cron_role_unavailable"),
        ({"systemd_manager_reachable": False}, "systemd_user_manager_unreachable"),
    ],
)
def test_migration_plan_fails_closed_for_missing_owner_or_manager(
    change: dict[str, object],
    reason: str,
) -> None:
    from runner_mcp.autostart import AutostartStatus, plan_cron_to_systemd
    from runner_mcp.cron_autostart import CRON_COMPONENTS, CronComponentStatus

    inputs = {
        "component": "server",
        "expected_hostname": "lab-host",
        "expected_uid": 1001,
        "observed_hostname": "lab-host",
        "observed_uid": 1001,
        "configured_components": ("server",),
        "cron_managed": True,
        "cron_rows": (CronComponentStatus("server", True, True, False),),
        "systemd_rows": tuple(
            AutostartStatus(name, False, False, False)
            for name in CRON_COMPONENTS
        ),
        "systemd_manager_reachable": True,
    }
    plan = plan_cron_to_systemd(**(inputs | change))
    assert plan.state == "WAIT"
    assert plan.reason_code == reason
    assert plan.cutover_authorized is False


def test_migration_plan_refuses_existing_foreign_or_duplicate_units() -> None:
    from runner_mcp.autostart import AutostartStatus, plan_cron_to_systemd
    from runner_mcp.cron_autostart import CRON_COMPONENTS, CronComponentStatus

    units = tuple(
        AutostartStatus(name, name == "server", False, False)
        for name in CRON_COMPONENTS
    )
    plan = plan_cron_to_systemd(
        component="server",
        expected_hostname="lab-host",
        expected_uid=1001,
        observed_hostname="lab-host",
        observed_uid=1001,
        configured_components=("server",),
        cron_managed=True,
        cron_rows=(CronComponentStatus("server", True, True, False),),
        systemd_rows=units,
        systemd_manager_reachable=True,
    )
    assert plan.state == "WAIT"
    assert plan.reason_code == "systemd_unit_conflict_or_unknown"
    assert plan.cutover_authorized is False



def test_inactive_cron_server_peer_unit_never_starts_second_server(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    from runner_mcp.autostart import render_inactive_cron_server_peer_unit

    paths, executable = _private_config(tmp_path)
    monkeypatch.setattr(
        autostart_module, "configured_autostart_components",
        lambda _path: ("server", "github-watcher", "completion-watcher"),
    )
    original = render_user_units(config_dir=paths.config_dir, executable=executable)
    assert f"Requires={SERVER_UNIT}" in original[GITHUB_WATCHER_UNIT]
    assert "WantedBy=default.target" in original[GITHUB_WATCHER_UNIT]
    name, candidate = render_inactive_cron_server_peer_unit(
        config_dir=paths.config_dir, executable=executable,
        component="github-watcher",
    )
    assert name == GITHUB_WATCHER_UNIT
    assert candidate.startswith(MANAGED_MARKER)
    assert "github-watcher" in candidate
    assert "Requires=runner-mcp.service" not in candidate
    assert "After=network-online.target runner-mcp.service" not in candidate
    assert "[Install]" not in candidate
    assert "WantedBy=default.target" not in candidate
    assert ' "autostart" "cron-run" "github-watcher"' in candidate
    assert ' "github-watcher" "run"' not in candidate
    assert ' "github-watcher" "run"' in original[GITHUB_WATCHER_UNIT]
    assert f"Requires={SERVER_UNIT}" in original[GITHUB_WATCHER_UNIT]
    # Alleen de aangevraagde nevenunit, nooit een tweede serverunit teruggeven.
    assert name != SERVER_UNIT


@pytest.mark.parametrize("component", ("server", "tunnel", "evil", "agent-bus-worker"))
def test_inactive_cron_server_peer_denies_control_or_unconfigured_role(
    tmp_path: Path, component: str,
) -> None:
    from runner_mcp.autostart import render_inactive_cron_server_peer_unit

    paths, executable = _private_config(tmp_path)
    with pytest.raises(AutostartError):
        render_inactive_cron_server_peer_unit(
            config_dir=paths.config_dir, executable=executable, component=component,
        )


def test_boot_candidate_is_only_the_locked_static_peer_plus_install_hook(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    from runner_mcp.autostart import (
        render_boot_candidate_cron_peer_unit,
        render_inactive_cron_server_peer_unit,
    )

    paths, executable = _private_config(tmp_path)
    monkeypatch.setattr(
        autostart_module, "configured_autostart_components",
        lambda _path: ("server", "github-watcher", "completion-watcher"),
    )
    static_name, static = render_inactive_cron_server_peer_unit(
        config_dir=paths.config_dir, executable=executable,
        component="github-watcher",
    )
    boot_name, boot = render_boot_candidate_cron_peer_unit(
        config_dir=paths.config_dir, executable=executable,
        component="github-watcher",
    )
    assert boot_name == static_name == GITHUB_WATCHER_UNIT
    assert boot == static + "\n[Install]\nWantedBy=default.target\n"
    assert "Requires=runner-mcp.service" not in boot
    assert boot.count("ExecStart=") == 1
    assert ' "autostart" "cron-run" "github-watcher"' in boot
    assert "[Install]" not in static
    assert list(tmp_path.rglob("*.service")) == []
    with pytest.raises(AutostartError):
        render_boot_candidate_cron_peer_unit(
            config_dir=paths.config_dir, executable=executable,
            component="server",
        )


@pytest.mark.skipif(sys.platform != "linux", reason="Linux systemd parser qualification")
def test_inactive_cron_server_peer_is_real_static_systemd_unit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    from runner_mcp.autostart import render_inactive_cron_server_peer_unit

    paths, executable = _private_config(tmp_path)
    monkeypatch.setattr(
        autostart_module, "configured_autostart_components",
        lambda _path: ("server", "github-watcher"),
    )
    name, contents = render_inactive_cron_server_peer_unit(
        config_dir=paths.config_dir, executable=executable,
        component="github-watcher",
    )
    path = tmp_path / name
    path.write_text(contents, encoding="utf-8")
    result = _verify_disposable_systemd_units(
        tmp_path, {name: path.read_text(encoding="utf-8")}, executable,
    )
    assert result.returncode == 0, result.stderr[-1200:]
    assert {p.name for p in tmp_path.iterdir() if p.suffix == ".service"} == {name}

def test_render_server_unit_contains_no_credentials(tmp_path: Path) -> None:
    paths, executable = _private_config(tmp_path)

    units = render_user_units(
        config_dir=paths.config_dir,
        executable=executable,
    )

    assert set(units) == {SERVER_UNIT}
    assert units[SERVER_UNIT].startswith(MANAGED_MARKER)
    assert "127.0.0.1" in units[SERVER_UNIT]
    assert "serve" in units[SERVER_UNIT]
    assert "Authorization" not in units[SERVER_UNIT]
    assert "token" not in units[SERVER_UNIT].lower()


@pytest.mark.skipif(sys.platform != "linux", reason="Linux systemd syntax qualification")
def test_disposable_rendered_units_pass_real_systemd_parser(tmp_path: Path) -> None:
    """Validate real unit syntax/dependencies without a user manager or install."""
    paths, executable = _private_config(tmp_path)
    tunnel_env = paths.config_dir / "tunnel.env"
    tunnel_env.write_text(
        "CONTROL_PLANE_TUNNEL_ID=synthetic-qualification-id\n"
        "CONTROL_PLANE_API_KEY=synthetic-qualification-key\n",
        encoding="utf-8",
    )
    tunnel_env.chmod(0o600)
    units = render_user_units(
        config_dir=paths.config_dir,
        executable=executable,
        port=8123,
    )
    assert set(units) == {SERVER_UNIT, TUNNEL_UNIT}
    sandbox = tmp_path / "candidates"
    sandbox.mkdir()
    for name, content in sorted(units.items()):
        target = sandbox / name
        target.write_text(content, encoding="utf-8")

    result = _verify_disposable_systemd_units(
        tmp_path, {name: (sandbox / name).read_text(encoding="utf-8") for name in units},
        executable,
    )
    assert result.returncode == 0, result.stderr[-1200:]
    assert "synthetic-qualification-key" not in result.stderr
    assert "synthetic-qualification-key" not in result.stdout
    # Verification did not activate or install a service; only test-owned
    # disposable candidate files exist and the original source is untouched.
    assert {file.name for file in sandbox.iterdir()} == {SERVER_UNIT, TUNNEL_UNIT}


@pytest.mark.skipif(sys.platform != "linux", reason="Linux systemd syntax qualification")
def test_all_configured_roles_pass_real_systemd_parser(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The complete known service graph must parse before any live cutover."""
    paths, executable = _private_config(tmp_path)
    monkeypatch.setattr(
        autostart_module,
        "configured_autostart_components",
        lambda _config_dir: (
            "server",
            "tunnel",
            "topology-heartbeat",
            "github-watcher",
            "completion-watcher",
            "agent-bus-worker",
            "fabric-agent-qualification",
            "fabric-live-overview",
        ),
    )
    units = render_user_units(config_dir=paths.config_dir, executable=executable)
    assert set(units) == set(autostart_module.KNOWN_UNITS)
    sandbox = tmp_path / "candidate-graph"
    sandbox.mkdir()
    for unit_name, content in sorted(units.items()):
        candidate = sandbox / unit_name
        candidate.write_text(content, encoding="utf-8")
        assert "Restart=on-failure" in content
        assert "RestartSec=3" in content
        if unit_name != SERVER_UNIT:
            assert f"Requires={SERVER_UNIT}" in content
    result = _verify_disposable_systemd_units(
        tmp_path, {name: (sandbox / name).read_text(encoding="utf-8") for name in units},
        executable,
    )
    assert result.returncode == 0, result.stderr[-1200:]
    assert {p.name for p in sandbox.iterdir()} == set(units)


@pytest.mark.skipif(sys.platform != "linux", reason="Linux systemd syntax qualification")
def test_disposable_systemd_parser_rejects_broken_execstart(tmp_path: Path) -> None:
    """A malformed candidate must fail before any real manager is involved."""
    paths, executable = _private_config(tmp_path)
    good = render_user_units(config_dir=paths.config_dir, executable=executable)[
        SERVER_UNIT
    ]
    broken = "\n".join(
        'ExecStart="unterminated' if line.startswith("ExecStart=") else line
        for line in good.splitlines()
    ) + "\n"
    candidate = tmp_path / SERVER_UNIT
    candidate.write_text(broken, encoding="utf-8")

    result = _verify_disposable_systemd_units(
        tmp_path, {SERVER_UNIT: candidate.read_text(encoding="utf-8")}, executable,
    )
    assert result.returncode != 0
    assert candidate.read_text(encoding="utf-8") == broken
    assert not (tmp_path / "units").exists()


def test_complete_tunnel_config_adds_fixed_dependent_tunnel_unit(
    tmp_path: Path,
) -> None:
    paths, executable = _private_config(tmp_path)
    tunnel_id = "tunnel_sensitive_placeholder"
    api_key = "api_sensitive_placeholder"
    tunnel_env = paths.config_dir / "tunnel.env"
    tunnel_env.write_text(
        f"CONTROL_PLANE_TUNNEL_ID={tunnel_id}\n"
        f"CONTROL_PLANE_API_KEY={api_key}\n",
        encoding="utf-8",
    )
    tunnel_env.chmod(0o600)

    units = render_user_units(
        config_dir=paths.config_dir,
        executable=executable,
        port=8123,
    )

    assert set(units) == {SERVER_UNIT, TUNNEL_UNIT}
    content = units[TUNNEL_UNIT]
    assert f"After=network-online.target {SERVER_UNIT}" in content
    assert f"Requires={SERVER_UNIT}" in content
    assert "tunnel-run" in content
    assert "--port" in content
    assert "8123" in content
    assert tunnel_id not in content
    assert api_key not in content



def test_topology_heartbeat_unit_requires_tunnel_and_agent_bus(
    tmp_path: Path,
) -> None:
    paths, executable = _private_config(tmp_path)
    tunnel_env = paths.config_dir / "tunnel.env"
    tunnel_env.write_text(
        "CONTROL_PLANE_TUNNEL_ID=tunnel_sensitive_placeholder\n"
        "CONTROL_PLANE_API_KEY=api_sensitive_placeholder\n",
        encoding="utf-8",
    )
    tunnel_env.chmod(0o600)
    with paths.env_file.open("a", encoding="utf-8") as handle:
        handle.write("RUNNER_FABRIC_RELAY_ORIGIN=https://relay.example.invalid\n")
        handle.write("RUNNER_FABRIC_RELAY_SUBJECT=runner:one\n")
        handle.write(f"RUNNER_FABRIC_RELAY_CREDENTIAL={'r' * 48}\n")
        handle.write(
            "RUNNER_FABRIC_AGENT_RESOURCE_URL=http://127.0.0.1:9020/mcp\n"
        )
        handle.write(f"RUNNER_FABRIC_AGENT_BEARER_TOKEN={'a' * 48}\n")

    units = render_user_units(
        config_dir=paths.config_dir,
        executable=executable,
    )

    assert TOPOLOGY_HEARTBEAT_UNIT in units
    content = units[TOPOLOGY_HEARTBEAT_UNIT]
    assert f"Requires={SERVER_UNIT}" in content
    assert "topology-heartbeat" in content
    assert " run" in content
    assert "relay.example.invalid" not in content
    assert "r" * 48 not in content


def test_agent_bus_worker_unit_is_added_only_when_configured(
    tmp_path: Path,
) -> None:
    paths, executable = _private_config(tmp_path)
    with paths.env_file.open("a", encoding="utf-8") as handle:
        handle.write("RUNNER_FABRIC_RELAY_ORIGIN=https://relay.example.invalid\n")
        handle.write("RUNNER_FABRIC_RELAY_SUBJECT=runner:one\n")
        handle.write(f"RUNNER_FABRIC_RELAY_CREDENTIAL={'r' * 48}\n")
        handle.write(
            "RUNNER_FABRIC_AGENT_RESOURCE_URL=http://127.0.0.1:9020/mcp\n"
        )
        handle.write(f"RUNNER_FABRIC_AGENT_BEARER_TOKEN={'a' * 48}\n")

    units = render_user_units(
        config_dir=paths.config_dir,
        executable=executable,
    )

    assert set(units) == {
        SERVER_UNIT,
        AGENT_BUS_WORKER_UNIT,
        FABRIC_AGENT_QUALIFICATION_UNIT,
    }
    assert "agent-bus-worker" in units[AGENT_BUS_WORKER_UNIT]
    assert "r" * 48 not in units[AGENT_BUS_WORKER_UNIT]

def test_mailbox_autostart_requires_explicit_bootstrap(tmp_path: Path) -> None:
    paths, executable = _private_config(tmp_path)
    configure_github_mailbox(
        paths.config_dir,
        repository="example/private-mailbox",
        request_ref="runner-control",
        result_ref="runner-results",
        token="a" * 40,
    )

    with pytest.raises(AutostartError, match="not bootstrapped"):
        render_user_units(
            config_dir=paths.config_dir,
            executable=executable,
        )


def test_optional_watchers_are_added_only_after_bootstrap(tmp_path: Path) -> None:
    paths, executable = _private_config(tmp_path)
    configure_github_mailbox(
        paths.config_dir,
        repository="example/private-mailbox",
        request_ref="runner-control",
        result_ref="runner-results",
        token="a" * 40,
    )
    GitHubWatcherCursorStore(
        paths.config_dir / "github-mailbox-cursor.json"
    ).initialize("b" * 40)
    configure_github_issue_notifier(
        paths.config_dir,
        repository="example/private-mailbox",
        issue_number=25,
        mention="operator-user",
        token="c" * 40,
    )

    with pytest.raises(AutostartError, match="completion notifier.*not bootstrapped"):
        render_user_units(
            config_dir=paths.config_dir,
            executable=executable,
        )

    bootstrap_completion_notifier(paths.config_dir)
    units = render_user_units(
        config_dir=paths.config_dir,
        executable=executable,
    )

    assert set(units) == {
        SERVER_UNIT,
        GITHUB_WATCHER_UNIT,
        COMPLETION_WATCHER_UNIT,
    }
    combined = "\n".join(units.values())
    assert "a" * 40 not in combined
    assert "c" * 40 not in combined
    assert "github-watcher" in units[GITHUB_WATCHER_UNIT]
    assert "completion-watcher" in units[COMPLETION_WATCHER_UNIT]


@pytest.mark.skipif(sys.platform != "linux", reason="Linux systemd syntax qualification")
def test_disposable_systemd_parser_refuses_unknown_dependency(tmp_path: Path) -> None:
    """A missing dependency must not be manufactured into a green unit."""
    paths, executable = _private_config(tmp_path)
    rendered = render_user_units(config_dir=paths.config_dir, executable=executable)
    original = rendered[SERVER_UNIT]
    changed = original.replace(
        "Wants=network-online.target", "Wants=unreviewed-parser-peer.service", 1,
    )
    assert changed != original
    with pytest.raises(ValueError, match="unknown dependency"):
        _verify_disposable_systemd_units(
            tmp_path, {SERVER_UNIT: changed}, executable,
        )


def test_direct_systemd_install_refuses_active_managed_cron_before_any_writes(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    paths, executable = _private_config(tmp_path)
    unit_dir = tmp_path / "uncreated_units"
    systemctl = FakeSystemctl()
    monkeypatch.setattr("runner_mcp.cron_autostart.cron_available", lambda: True)
    monkeypatch.setattr("runner_mcp.cron_autostart.has_managed_cron", lambda: True)

    with pytest.raises(AutostartError, match="parallel systemd activation"):
        install_user_services(
            paths.config_dir,
            executable=executable,
            unit_dir=unit_dir,
            runner=systemctl,
            activation_permit=AutostartActivationPermit.clear(),
        )

    assert not unit_dir.exists()
    assert systemctl.calls == []


def test_direct_systemd_install_refuses_unreadable_managed_cron(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from runner_mcp.cron_autostart import CronAutostartError

    paths, executable = _private_config(tmp_path)
    unit_dir = tmp_path / "uncreated_units"
    systemctl = FakeSystemctl()

    def unavailable() -> bool:
        raise CronAutostartError("private crontab details")

    monkeypatch.setattr("runner_mcp.cron_autostart.cron_available", lambda: True)
    monkeypatch.setattr(
        "runner_mcp.cron_autostart.has_managed_cron", unavailable
    )

    with pytest.raises(AutostartError, match="managed cron status is unavailable"):
        install_user_services(
            paths.config_dir,
            executable=executable,
            unit_dir=unit_dir,
            runner=systemctl,
            activation_permit=AutostartActivationPermit.clear(),
        )

    assert not unit_dir.exists()
    assert systemctl.calls == []


def test_install_uses_fixed_systemctl_arrays_and_managed_files(tmp_path: Path) -> None:
    paths, executable = _private_config(tmp_path)
    unit_dir = tmp_path / "units"
    systemctl = FakeSystemctl()

    installed = install_user_services(
        paths.config_dir,
        executable=executable,
        unit_dir=unit_dir,
        runner=systemctl,
        activation_permit=AutostartActivationPermit.clear(),
    )

    assert installed == [SERVER_UNIT]
    path = unit_dir / SERVER_UNIT
    assert path.is_file()
    assert oct(path.stat().st_mode & 0o777) == "0o600"
    assert path.read_text().startswith(MANAGED_MARKER)
    assert systemctl.calls == [
        ["systemctl", "--user", "show-environment"],
        ["systemctl", "--user", "daemon-reload"],
        ["systemctl", "--user", "enable", "--now", SERVER_UNIT],
    ]


def test_install_refuses_to_replace_foreign_unit(tmp_path: Path) -> None:
    paths, executable = _private_config(tmp_path)
    unit_dir = tmp_path / "units"
    unit_dir.mkdir()
    unit_path = unit_dir / SERVER_UNIT
    foreign_content = "[Service]\nExecStart=/bin/false\n"
    unit_path.write_text(foreign_content)
    systemctl = FakeSystemctl()

    with pytest.raises(AutostartError, match="not managed"):
        install_user_services(
            paths.config_dir,
            executable=executable,
            unit_dir=unit_dir,
            runner=systemctl,
            activation_permit=AutostartActivationPermit.clear(),
        )

    assert unit_path.read_text(encoding="utf-8") == foreign_content


@pytest.mark.parametrize(
    ("invalid_optional", "reason"),
    [
        ("foreign", "not managed"),
        ("dangling_symlink", "unit path is unsafe"),
    ],
)
def test_install_preflight_rejects_obsolete_foreign_unit_before_server_rewrite(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    invalid_optional: str,
    reason: str,
) -> None:
    paths, executable = _private_config(tmp_path)
    unit_dir = tmp_path / "units"
    unit_dir.mkdir()
    server = unit_dir / SERVER_UNIT
    previous = MANAGED_MARKER + "\noriginal trusted unit\n"
    server.write_text(previous, encoding="utf-8")
    server.chmod(0o600)
    obsolete = unit_dir / TUNNEL_UNIT
    if invalid_optional == "foreign":
        obsolete.write_text("[Service]\nExecStart=/bin/false\n", encoding="utf-8")
    else:
        obsolete.symlink_to(tmp_path / "not-existing")
    systemctl = FakeSystemctl()
    monkeypatch.setattr("runner_mcp.cron_autostart.cron_available", lambda: False)

    with pytest.raises(AutostartError, match=reason):
        install_user_services(
            paths.config_dir,
            executable=executable,
            unit_dir=unit_dir,
            runner=systemctl,
            activation_permit=AutostartActivationPermit.clear(),
        )

    assert server.read_text(encoding="utf-8") == previous
    if invalid_optional == "foreign":
        assert obsolete.exists()
    else:
        assert obsolete.is_symlink()
    assert systemctl.calls == [["systemctl", "--user", "show-environment"]]


def test_write_managed_unit_uses_private_atomic_replace(tmp_path: Path) -> None:
    target = tmp_path / SERVER_UNIT
    target.write_text(MANAGED_MARKER + "\nold\n", encoding="utf-8")
    target.chmod(0o644)

    _write_managed_unit(target, MANAGED_MARKER + "\nnew\n")

    assert target.read_text(encoding="utf-8") == MANAGED_MARKER + "\nnew\n"
    assert target.stat().st_mode & 0o777 == 0o600
    assert list(tmp_path.glob(f".{SERVER_UNIT}.*.tmp")) == []


@pytest.mark.parametrize("failure_point", ["fsync", "replace"])
def test_write_managed_unit_bounded_failure_preserves_previous_unit(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    failure_point: str,
) -> None:
    target = tmp_path / SERVER_UNIT
    previous = MANAGED_MARKER + "\nold\n"
    target.write_text(previous, encoding="utf-8")
    target.chmod(0o600)
    sensitive = str(tmp_path / "private-sensitive-value")

    def fail(*_args: object) -> None:
        raise OSError(sensitive)

    monkeypatch.setattr(secure_io_module.os, failure_point, fail)

    with pytest.raises(AutostartError) as captured:
        _write_managed_unit(target, MANAGED_MARKER + "\nnew\n")

    assert str(captured.value) == "autostart unit could not be written"
    assert sensitive not in str(captured.value)
    assert target.read_text(encoding="utf-8") == previous
    assert list(tmp_path.glob(f".{SERVER_UNIT}.*.tmp")) == []


def test_write_managed_unit_symlink_swap_cannot_touch_referent(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    target = tmp_path / SERVER_UNIT
    target.write_text(MANAGED_MARKER + "\nold\n", encoding="utf-8")
    referent = tmp_path / "foreign.service"
    referent.write_text("foreign\n", encoding="utf-8")
    referent.chmod(0o640)
    referent_mode = referent.stat().st_mode & 0o777
    real_replace = secure_io_module.atomic_replace_private

    def swap_to_symlink_then_replace(path: Path, content: bytes) -> None:
        path.unlink()
        path.symlink_to(referent)
        real_replace(path, content)

    monkeypatch.setattr(
        autostart_module,
        "atomic_replace_private",
        swap_to_symlink_then_replace,
    )

    with pytest.raises(AutostartError, match="could not be written"):
        _write_managed_unit(target, MANAGED_MARKER + "\nnew\n")

    assert target.is_symlink()
    assert referent.read_text(encoding="utf-8") == "foreign\n"
    assert referent.stat().st_mode & 0o777 == referent_mode


def test_status_is_safe_and_normalized(tmp_path: Path) -> None:
    unit_dir = tmp_path / "units"
    unit_dir.mkdir()
    (unit_dir / SERVER_UNIT).write_text(MANAGED_MARKER + "\n")
    (unit_dir / SERVER_UNIT).chmod(0o600)
    systemctl = FakeSystemctl()
    systemctl.enabled.add(SERVER_UNIT)
    systemctl.active.add(SERVER_UNIT)

    rows = user_service_status(unit_dir=unit_dir, runner=systemctl)

    assert [row.public_dict() for row in rows] == [
        {
            "component": "server",
            "installed": True,
            "enabled": True,
            "active": True,
        },
        {
            "component": "tunnel",
            "installed": False,
            "enabled": False,
            "active": False,
        },
        {
            "component": "topology-heartbeat",
            "installed": False,
            "enabled": False,
            "active": False,
        },
        {
            "component": "github-watcher",
            "installed": False,
            "enabled": False,
            "active": False,
        },
        {
            "component": "completion-watcher",
            "installed": False,
            "enabled": False,
            "active": False,
        },
        {
            "component": "agent-bus-worker",
            "installed": False,
            "enabled": False,
            "active": False,
        },
        {
            "component": "fabric-agent-qualification",
            "installed": False,
            "enabled": False,
            "active": False,
        },
        {
            "component": "fabric-live-overview",
            "installed": False,
            "enabled": False,
            "active": False,
        },
    ]


def test_install_refuses_symlinked_parent_without_unit_writes(tmp_path: Path) -> None:
    real = tmp_path / "real"
    (real / "systemd").mkdir(parents=True)
    linked = tmp_path / "linked"
    linked.symlink_to(real, target_is_directory=True)
    unit_dir = linked / "systemd" / "user"
    systemctl = FakeSystemctl()
    paths, executable = _private_config(tmp_path)
    with pytest.raises(AutostartError, match="must not be a symlink"):
        install_user_services(
            config_dir=paths.config_dir,
            executable=executable,
            unit_dir=unit_dir,
            runner=systemctl,
            activation_permit=AutostartActivationPermit.clear(),
        )
    assert not (real / "systemd" / "user").exists()
    assert systemctl.calls == [["systemctl", "--user", "show-environment"]]


def test_remove_refuses_symlinked_parent_without_systemctl_or_writes(tmp_path: Path) -> None:
    real = tmp_path / "real"
    unit_dir = real / "systemd" / "user"
    unit_dir.mkdir(parents=True)
    original = MANAGED_MARKER + "\n[Service]\nExecStart=/bin/true\n"
    target = unit_dir / SERVER_UNIT
    target.write_text(original, encoding="utf-8")
    linked = tmp_path / "linked"
    linked.symlink_to(real, target_is_directory=True)
    systemctl = FakeSystemctl()
    with pytest.raises(AutostartError, match="unit directory is unavailable"):
        remove_user_services(unit_dir=linked / "systemd" / "user", runner=systemctl)
    assert target.read_text(encoding="utf-8") == original
    assert systemctl.calls == []


def test_remove_absent_user_unit_tree_is_noop_without_writes(tmp_path: Path) -> None:
    missing = tmp_path / "absent" / "units"
    systemctl = FakeSystemctl()
    assert remove_user_services(unit_dir=missing, runner=systemctl) == []
    assert not missing.exists()
    assert not missing.parent.exists()
    assert systemctl.calls == []


def test_remove_only_deletes_runner_mcp_managed_units(tmp_path: Path) -> None:
    unit_dir = tmp_path / "units"
    unit_dir.mkdir()
    managed = unit_dir / SERVER_UNIT
    managed.write_text(MANAGED_MARKER + "\n")
    managed.chmod(0o600)
    systemctl = FakeSystemctl()

    removed = remove_user_services(unit_dir=unit_dir, runner=systemctl)

    assert removed == [SERVER_UNIT]
    assert not managed.exists()
    assert ["systemctl", "--user", "disable", "--now", SERVER_UNIT] in systemctl.calls
    assert systemctl.calls[-1] == ["systemctl", "--user", "daemon-reload"]


def test_remove_preserves_unit_when_systemctl_disable_fails(tmp_path: Path) -> None:
    unit_dir = tmp_path / "units"
    unit_dir.mkdir()
    target = unit_dir / SERVER_UNIT
    original = MANAGED_MARKER + "\n[Service]\nExecStart=/bin/true\n"
    target.write_text(original, encoding="utf-8")

    class RejectDisable(FakeSystemctl):
        def __call__(self, argv, **kwargs):
            result = super().__call__(argv, **kwargs)
            if argv[2:4] == ["disable", "--now"]:
                return subprocess.CompletedProcess(argv, 1, "", "synthetic failure")
            return result

    systemctl = RejectDisable()
    with pytest.raises(AutostartError, match="service operation failed"):
        remove_user_services(unit_dir=unit_dir, runner=systemctl)
    assert target.read_text(encoding="utf-8") == original
    assert systemctl.calls == [
        ["systemctl", "--user", "show-environment"],
        ["systemctl", "--user", "disable", "--now", SERVER_UNIT],
    ]


def test_remove_refuses_foreign_unit(tmp_path: Path) -> None:
    unit_dir = tmp_path / "units"
    unit_dir.mkdir()
    (unit_dir / SERVER_UNIT).write_text("[Unit]\nDescription=foreign\n")
    systemctl = FakeSystemctl()

    with pytest.raises(AutostartError, match="not managed"):
        remove_user_services(unit_dir=unit_dir, runner=systemctl)


def test_install_without_clear_permit_has_zero_systemd_or_file_mutation(tmp_path: Path) -> None:
    paths, executable = _private_config(tmp_path)
    unit_dir = tmp_path / "must-not-exist"
    systemctl = FakeSystemctl()

    with pytest.raises(AutostartError, match="activation is blocked"):
        install_user_services(
            paths.config_dir,
            executable=executable,
            unit_dir=unit_dir,
            runner=systemctl,
        )

    assert systemctl.calls == []
    assert not unit_dir.exists()


def test_fabric_live_overview_unit_is_optional_and_contains_no_credentials(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    paths, executable = _private_config(tmp_path)
    monkeypatch.setattr(
        autostart_module,
        "fabric_live_overview_configured",
        lambda _config_dir: True,
    )

    units = render_user_units(
        config_dir=paths.config_dir,
        executable=executable,
    )

    assert FABRIC_LIVE_OVERVIEW_UNIT in units
    content = units[FABRIC_LIVE_OVERVIEW_UNIT]
    assert "fabric-live-overview" in content
    assert " run" in content
    assert "credential" not in content.casefold()
    assert "token" not in content.casefold()


def test_fabric_agent_qualification_unit_is_optional_and_contains_no_credentials(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    paths, executable = _private_config(tmp_path)
    monkeypatch.setattr(
        autostart_module,
        "fabric_agent_qualification_configured",
        lambda _config_dir: True,
    )

    units = render_user_units(
        config_dir=paths.config_dir,
        executable=executable,
    )

    assert FABRIC_AGENT_QUALIFICATION_UNIT in units
    content = units[FABRIC_AGENT_QUALIFICATION_UNIT]
    assert "fabric-agent-qualification" in content
    assert " run" in content
    assert "credential" not in content.casefold()
    assert "token" not in content.casefold()


def test_managed_user_units_refuse_dangling_symlink(tmp_path: Path) -> None:
    """A broken peer unit must not look absent to the cron installer."""
    unit_dir = tmp_path / "units"
    unit_dir.mkdir()
    link = unit_dir / SERVER_UNIT
    referent = tmp_path / "missing-foreign-unit"
    link.symlink_to(referent)

    with pytest.raises(AutostartError, match="unit path is unsafe"):
        autostart_module.has_managed_user_units(unit_dir=unit_dir)

    assert link.is_symlink()
    assert not referent.exists()


@pytest.mark.parametrize("kind", ["foreign", "dangling_symlink"])
def test_remove_user_services_preflights_every_unit_before_mutation(
    tmp_path: Path,
    kind: str,
) -> None:
    unit_dir = tmp_path / "units"
    unit_dir.mkdir()
    server = unit_dir / SERVER_UNIT
    original = MANAGED_MARKER + "\n[Service]\nExecStart=/bin/true\n"
    server.write_text(original, encoding="utf-8")
    optional = unit_dir / TUNNEL_UNIT
    if kind == "foreign":
        optional.write_text("[Service]\nExecStart=/bin/false\n", encoding="utf-8")
    else:
        optional.symlink_to(tmp_path / "unresolved")
    systemctl = FakeSystemctl()

    with pytest.raises(AutostartError, match="not managed|unit path is unsafe"):
        remove_user_services(unit_dir=unit_dir, runner=systemctl)

    assert server.read_text(encoding="utf-8") == original
    assert optional.is_symlink() if kind == "dangling_symlink" else optional.is_file()
    assert systemctl.calls == [["systemctl", "--user", "show-environment"]]


def test_systemd_user_status_does_not_create_absent_unit_tree(
    tmp_path: Path,
) -> None:
    """Read-only inspection must never bootstrap files or call systemctl."""
    unit_dir = tmp_path / "uncreated" / "units"
    systemctl = FakeSystemctl()

    rows = user_service_status(unit_dir=unit_dir, runner=systemctl)

    assert len(rows) == len(autostart_module.KNOWN_UNITS)
    assert all(not row.installed and not row.enabled and not row.active for row in rows)
    assert not unit_dir.exists()
    assert not unit_dir.parent.exists()
    assert systemctl.calls == []


@pytest.mark.parametrize("target_type", ["file", "symlink", "dangling_symlink"])
def test_systemd_user_status_rejects_unsafe_unit_dir_without_writes(
    tmp_path: Path,
    target_type: str,
) -> None:
    """Foreign entries cannot be overwritten or silently reclassified."""
    unit_dir = tmp_path / "units"
    referent = tmp_path / "referent"
    if target_type == "file":
        unit_dir.write_text("foreign", encoding="utf-8")
    elif target_type == "symlink":
        referent.mkdir()
        unit_dir.symlink_to(referent, target_is_directory=True)
    else:
        unit_dir.symlink_to(referent, target_is_directory=True)
    systemctl = FakeSystemctl()

    with pytest.raises(AutostartError, match="unit directory is unavailable"):
        user_service_status(unit_dir=unit_dir, runner=systemctl)

    assert systemctl.calls == []
    if target_type == "file":
        assert unit_dir.read_text(encoding="utf-8") == "foreign"
    else:
        assert unit_dir.is_symlink()
        assert unit_dir.readlink() == referent
        assert not (referent / SERVER_UNIT).exists()


def test_systemd_user_status_rejects_dangling_unit_symlink_without_writes(
    tmp_path: Path,
) -> None:
    unit_dir = tmp_path / "units"
    unit_dir.mkdir()
    link = unit_dir / SERVER_UNIT
    referent = tmp_path / "foreign"
    link.symlink_to(referent)
    systemctl = FakeSystemctl()
    with pytest.raises(AutostartError, match="unit path is unsafe"):
        user_service_status(unit_dir=unit_dir, runner=systemctl)
    assert link.is_symlink()
    assert not referent.exists()
    # The read-only status may probe the user manager; it never modifies it.
    assert all("--now" not in command for command in systemctl.calls)


def test_systemd_user_status_does_not_misreport_down_when_session_bus_unreachable(
    tmp_path: Path,
) -> None:
    """`sudo -iu` may have unit files but no XDG_RUNTIME_DIR/user bus."""

    unit_dir = tmp_path / "units"
    unit_dir.mkdir()
    (unit_dir / SERVER_UNIT).write_text(MANAGED_MARKER + "\n")
    (unit_dir / SERVER_UNIT).chmod(0o600)

    class DisconnectedSystemd(FakeSystemctl):
        def __call__(self, argv, **kwargs):
            super().__call__(argv, **kwargs)
            if argv[2:] == ["show-environment"]:
                return subprocess.CompletedProcess(argv, 1, "", "private session error")
            raise AssertionError("Must fail closed before reading per-unit states")

    systemctl = DisconnectedSystemd()
    with pytest.raises(AutostartError, match="user manager is unreachable"):
        user_service_status(unit_dir=unit_dir, runner=systemctl)
    assert systemctl.calls == [["systemctl", "--user", "show-environment"]]


def test_systemd_user_status_can_report_genuinely_disabled_services(
    tmp_path: Path,
) -> None:
    """An accessible user manager may correctly report an inactive unit."""
    unit_dir = tmp_path / "units"
    unit_dir.mkdir()
    (unit_dir / SERVER_UNIT).write_text(MANAGED_MARKER + "\n")
    (unit_dir / SERVER_UNIT).chmod(0o600)

    systemctl = FakeSystemctl()
    rows = user_service_status(unit_dir=unit_dir, runner=systemctl)
    server = next(row for row in rows if row.component == "server")

    assert server.installed
    assert not server.enabled
    assert not server.active
    assert systemctl.calls[0] == ["systemctl", "--user", "show-environment"]

# Fixed source-only A7 handoff; no service, timer, update or restart is triggered.
_OLD_QUALIFICATION_LAUNCHER = (
    "/home/fixture/.local/share/runner-mcp-candidates/"
    "0.1.38-old/bin/runner-mcp"
)
_NEW_QUALIFICATION_LAUNCHER = (
    "/home/fixture/.local/share/runner-mcp-candidates/"
    "0.1.131-new/install/venv/bin/runner-mcp"
)


def _qualification_override() -> bytes:
    return (
        "# old private override remains untouched\n"
        "[Service]\n"
        "ExecStart=\n"
        "ExecStart=" + _OLD_QUALIFICATION_LAUNCHER
        + " --config-dir /home/fixture/.config/runner-mcp"
        + " fabric-agent-qualification run\n"
    ).encode()


def _plan_qualification_override(original: bytes, **kwargs):
    digest = hashlib.sha256(original).hexdigest() if type(original) is bytes else "0" * 64
    return plan_qualification_override_swap(
        original_override=original,
        expected_original_sha256=kwargs.get("expected_original_sha256", digest),
        original_launcher=kwargs.get(
            "original_launcher", _OLD_QUALIFICATION_LAUNCHER
        ),
        candidate_launcher=kwargs.get(
            "candidate_launcher", _NEW_QUALIFICATION_LAUNCHER
        ),
    )


def test_qualification_override_plan_exact_bytes_reversible_without_activation(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    original = _qualification_override()
    # Prove an in-memory-only plan: any attempted filesystem/service action is a defect.
    def forbidden(*args, **kwargs):
        raise AssertionError("planner must not perform any host operation")

    monkeypatch.setattr(autostart_module.subprocess, "run", forbidden)
    plan = _plan_qualification_override(original)
    assert plan.original_override == original
    assert plan.original_sha256 == hashlib.sha256(original).hexdigest()
    assert plan.candidate_sha256 == hashlib.sha256(plan.candidate_override).hexdigest()
    assert plan.change_scope == "one_fixed_execstart_executable"
    assert plan.candidate_override.count(b"ExecStart=") == 2
    assert plan.candidate_override == original.replace(
        _OLD_QUALIFICATION_LAUNCHER.encode(),
        _NEW_QUALIFICATION_LAUNCHER.encode(),
        1,
    )
    assert plan.candidate_override.replace(
        _NEW_QUALIFICATION_LAUNCHER.encode(),
        _OLD_QUALIFICATION_LAUNCHER.encode(),
        1,
    ) == original
    assert plan.activation_authorized is False
    assert plan.rollback_verified is False
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize(
    "mutation",
    [
        lambda s: s.replace(b"ExecStart=\n", b""),
        lambda s: s.replace(b"ExecStart=\n", b"ExecStart=\nExecStart=\n"),
        lambda s: s.replace(b"[Service]\n", b"[Service]\nEnvironment=X=y\n"),
        lambda s: s.replace(b"[Service]\n", b"[Install]\n"),
        lambda s: s.replace(b"fabric-agent-qualification run", b"server run"),
        lambda s: s.replace(b" --config-dir ", b" --config-dir /other --config-dir "),
        lambda s: s.replace(b" fabric-agent-qualification run", b"; restart run"),
        lambda s: s.replace(b"ExecStart=", b"ExecStartPre=", 1),
        lambda s: s + b"ExecStart=/bin/sh\n",
        lambda s: s[:-1],
        lambda s: s.replace(b"\n", b"\r\n"),
        lambda s: s + b"\x00",
        lambda s: s + b"\xff",
    ],
)
def test_qualification_override_plan_rejects_extra_or_unsafe_directives(
    mutation,
) -> None:
    original = mutation(_qualification_override())
    with pytest.raises(AutostartError, match="override plan is unqualified"):
        _plan_qualification_override(original)


@pytest.mark.parametrize(
    "bad_launcher",
    [
        "runner-mcp",
        "/home/fixture/../escape/bin/runner-mcp",
        "/home/fixture//bad/bin/runner-mcp",
        "/home/fixture/bad;reboot/bin/runner-mcp",
        "/home/fixture/$HOME/bin/runner-mcp",
        "/home/fixture/%n/bin/runner-mcp",
        "/home/fixture/x y/bin/runner-mcp",
        "/home/fixture/bin/runner-mcp\\nExecStart=/bin/sh",
        "/home/fixture/bin/runner-mcp-other",
    ],
)
def test_qualification_override_plan_rejects_unqualified_candidate_path(
    bad_launcher: str,
) -> None:
    with pytest.raises(AutostartError, match="override plan is unqualified"):
        _plan_qualification_override(
            _qualification_override(), candidate_launcher=bad_launcher
        )


def test_qualification_override_plan_denies_unpinned_or_same_release() -> None:
    original = _qualification_override()
    with pytest.raises(AutostartError, match="override plan is unqualified"):
        _plan_qualification_override(
            original, expected_original_sha256="0" * 64
        )
    with pytest.raises(AutostartError, match="override plan is unqualified"):
        _plan_qualification_override(
            original, candidate_launcher=_OLD_QUALIFICATION_LAUNCHER
        )
    with pytest.raises(AutostartError, match="override plan is unqualified"):
        _plan_qualification_override(
            original, original_launcher=_NEW_QUALIFICATION_LAUNCHER
        )


@pytest.mark.parametrize("invalid", [b"", b"A" * 8193, "text", None])
def test_qualification_override_plan_requires_bounded_bytes(invalid) -> None:
    with pytest.raises(AutostartError, match="override plan is unqualified"):
        _plan_qualification_override(invalid)


def test_restart_managed_server_unit_only_fixed_owner_file(
    tmp_path: Path,
) -> None:
    root = tmp_path / "units"
    root.mkdir()
    server_unit = root / SERVER_UNIT
    server_unit.write_text(MANAGED_MARKER + "\n[Service]\n", encoding="utf-8")
    server_unit.chmod(0o600)
    runner = FakeSystemctl()
    restart_managed_server_unit(unit_dir=root, runner=runner)
    assert runner.calls == [["systemctl", "--user", "restart", SERVER_UNIT]]


@pytest.mark.parametrize("foreign", ["marker", "group-writable", "symlink"])
def test_restart_managed_server_unit_rejects_untrusted_source(
    tmp_path: Path, foreign: str,
) -> None:
    root = tmp_path / "units"
    root.mkdir()
    server_unit = root / SERVER_UNIT
    if foreign == "symlink":
        other = tmp_path / "elsewhere"
        other.write_text(MANAGED_MARKER + "\n", encoding="utf-8")
        server_unit.symlink_to(other)
    else:
        server_unit.write_text(
            "[Service]\nExecStart=/bin/false\n"
            if foreign == "marker"
            else MANAGED_MARKER + "\n[Service]\n",
            encoding="utf-8",
        )
        server_unit.chmod(0o660 if foreign == "group-writable" else 0o600)
    runner = FakeSystemctl()
    with pytest.raises(AutostartError):
        restart_managed_server_unit(unit_dir=root, runner=runner)
    assert runner.calls == []


# Source-only compositie voor #866: één cronrol, één statische unit, oude cron als herstel.
@pytest.mark.parametrize(
    "component",
    ("topology-heartbeat", "github-watcher", "completion-watcher",
     "agent-bus-worker", "fabric-agent-qualification"),
)
def test_single_peer_systemd_preview_preserves_other_five_and_rollback(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, component: str,
) -> None:
    from runner_mcp.autostart import (
        AutostartMigrationPlan,
        SinglePeerSystemdMigrationPreview,
        plan_single_peer_systemd_migration,
    )
    from runner_mcp.cron_autostart import render_cron_block

    executable = tmp_path / "bin" / "runner-mcp"
    executable.parent.mkdir()
    executable.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
    executable.chmod(0o700)
    config_dir = tmp_path / "private"
    config_dir.mkdir()
    roles = ("server", "topology-heartbeat", "github-watcher",
             "completion-watcher", "agent-bus-worker",
             "fabric-agent-qualification")
    monkeypatch.setattr(
        autostart_module, "configured_autostart_components", lambda _p: roles,
    )
    preflight = AutostartMigrationPlan(
        component=component, state="PLAN_ONLY",
        reason_code="original_host_and_rollback_not_attested",
        cron_installed=True, systemd_manager_reachable=True,
        systemd_units_absent=True,
    )
    original = "17 * * * * /usr/bin/true # unrelated\n\n" + "\n".join(
        render_cron_block(
            executable=executable, config_dir=config_dir,
            components=roles, port=8000,
        )
    ) + "\n"

    def no_process(*_args, **_kwargs):
        pytest.fail("source-only proposal must not invoke systemctl/crontab")
    monkeypatch.setattr(subprocess, "run", no_process)

    plan = plan_single_peer_systemd_migration(
        preflight=preflight, original_crontab=original,
        executable=executable, config_dir=config_dir,
        components=roles, component=component,
    )
    assert type(plan) is SinglePeerSystemdMigrationPreview
    assert plan.component == component
    assert plan.original_crontab == original
    assert plan.candidate_crontab.startswith("17 * * * * /usr/bin/true # unrelated\n\n")
    assert "autostart cron-run " + component not in plan.candidate_crontab
    assert sum(
        plan.candidate_crontab.count("autostart cron-run " + role)
        for role in roles
    ) == len(roles) - 1
    assert plan.rollback_crontab_sha256 == hashlib.sha256(
        original.encode("utf-8")
    ).hexdigest()
    assert plan.inactive_unit_name == f"runner-mcp-{component}.service"
    assert plan.inactive_unit_contents.startswith(MANAGED_MARKER + "\n")
    assert "Requires=runner-mcp.service" not in plan.inactive_unit_contents
    assert "[Install]" not in plan.inactive_unit_contents
    assert (
        plan.boot_unit_contents
        == plan.inactive_unit_contents + "\n[Install]\nWantedBy=default.target\n"
    )
    assert (
        f' "autostart" "cron-run" "{component}"'
        in plan.inactive_unit_contents
    )
    assert f' "{component}" "run"' not in plan.inactive_unit_contents
    assert plan.cutover_authorized is False
    assert list(tmp_path.rglob("*.service")) == []



def _single_peer_phase_fixture(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
):
    """Zes onschuldige cronrollen plus vreemde regel; geen subprocess."""
    from runner_mcp.autostart import (
        AutostartMigrationPlan,
        plan_single_peer_systemd_migration,
    )
    from runner_mcp.cron_autostart import render_cron_block

    executable = tmp_path / "bin" / "runner-mcp"
    executable.parent.mkdir()
    executable.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
    executable.chmod(0o700)
    config_dir = tmp_path / "private"
    config_dir.mkdir()
    roles = ("server", "topology-heartbeat", "github-watcher",
             "completion-watcher", "agent-bus-worker",
             "fabric-agent-qualification")
    monkeypatch.setattr(
        autostart_module, "configured_autostart_components", lambda _p: roles,
    )

    def no_process(*_args, **_kwargs):
        pytest.fail("M3 checkpoint must not call any external process")
    monkeypatch.setattr(subprocess, "run", no_process)
    original = "17 * * * * /usr/bin/true # unrelated\n\n" + "\n".join(
        render_cron_block(
            executable=executable, config_dir=config_dir,
            components=roles, port=8000,
        )
    ) + "\n"
    preflight = AutostartMigrationPlan(
        component="github-watcher", state="PLAN_ONLY",
        reason_code="original_host_and_rollback_not_attested",
        cron_installed=True, systemd_manager_reachable=True,
        systemd_units_absent=True,
    )
    preview = plan_single_peer_systemd_migration(
        preflight=preflight, original_crontab=original,
        executable=executable, config_dir=config_dir,
        components=roles, component="github-watcher",
    )
    assert list(tmp_path.rglob("*.service")) == []
    return preview


@pytest.mark.parametrize(
    ("phase", "cron_state", "unit_state", "enabled", "active",
     "pid", "lock", "ack"),
    (
        ("before_exclusion", "original", None, False, False, 0, False, False),
        ("ready_to_stage", "candidate", None, False, False, 0, False, False),
        ("staged_inactive", "candidate", "boot", False, False, 0, False, False),
        ("new_worker_ack", "candidate", "boot", True, True, 82731, True, True),
        ("rollback_ready", "candidate", None, False, False, 0, False, False),
        ("rollback_confirmed", "original", None, False, False, 0, False, False),
    ),
)
def test_single_peer_checkpoint_is_pure_and_never_authorizes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
    phase: str, cron_state: str, unit_state: str | None,
    enabled: bool, active: bool, pid: int, lock: bool, ack: bool,
) -> None:
    from runner_mcp.autostart import assess_single_peer_migration_checkpoint

    preview = _single_peer_phase_fixture(tmp_path, monkeypatch)
    crontab = (
        preview.original_crontab if cron_state == "original"
        else preview.candidate_crontab
    )
    observed_unit = preview.boot_unit_contents if unit_state == "boot" else None
    result = assess_single_peer_migration_checkpoint(
        preview=preview, phase=phase, observed_crontab=crontab,
        observed_unit_contents=observed_unit,
        unit_enabled=enabled, unit_active=active, main_pid=pid,
        role_lock_active=lock, new_function_ack=ack,
    )
    assert result.consistent is True
    assert result.reason_code == "checkpoint_consistent_not_authorized"
    assert result.next_action_authorized is False
    assert list(tmp_path.rglob("*.service")) == []


@pytest.mark.parametrize(
    ("changed", "replacement", "reason"),
    (
        ("observed_crontab", "foreign cron changed", "full_crontab_drift"),
        ("observed_unit_contents", "tampered", "unit_source_drift"),
        ("unit_enabled", False, "supervisor_state_drift"),
        ("unit_active", False, "supervisor_state_drift"),
        ("main_pid", 0, "worker_or_lock_drift"),
        ("role_lock_active", False, "worker_or_lock_drift"),
        ("new_function_ack", False, "functional_ack_unqualified"),
        ("unit_enabled", "true", "observation_type_unqualified"),
        ("main_pid", True, "observation_type_unqualified"),
        ("phase", "unknown", "unknown_checkpoint_phase"),
    ),
)
def test_single_peer_checkpoint_fails_closed_on_drift(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
    changed: str, replacement: object, reason: str,
) -> None:
    from runner_mcp.autostart import assess_single_peer_migration_checkpoint

    preview = _single_peer_phase_fixture(tmp_path, monkeypatch)
    values: dict[str, object] = {
        "preview": preview,
        "phase": "new_worker_ack",
        "observed_crontab": preview.candidate_crontab,
        "observed_unit_contents": preview.boot_unit_contents,
        "unit_enabled": True,
        "unit_active": True,
        "main_pid": 82731,
        "role_lock_active": True,
        "new_function_ack": True,
    }
    if changed == "observed_crontab":
        replacement = preview.candidate_crontab.replace(
            "17 * * * * /usr/bin/true # unrelated",
            "17 * * * * /usr/bin/true # changed-by-other-owner",
        )
    values[changed] = replacement
    result = assess_single_peer_migration_checkpoint(**values)
    assert result.consistent is False
    assert result.reason_code == reason
    assert result.next_action_authorized is False


def test_single_peer_checkpoint_rejects_mutated_preview(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    from dataclasses import replace

    from runner_mcp.autostart import assess_single_peer_migration_checkpoint

    preview = _single_peer_phase_fixture(tmp_path, monkeypatch)
    foreign_cron_change = preview.candidate_crontab.replace(
        "17 * * * * /usr/bin/true # unrelated",
        "17 * * * * /usr/bin/true # altered",
    )
    # Een kwaad of per ongeluk gewijzigd voorstel kan anders de waarneming
    # zelf laten aansluiten op een foutieve 5-rollen-crontab.
    alternate_role = next(
        line + "\n" for line in preview.original_crontab.splitlines()
        if "autostart cron-run completion-watcher" in line
    )
    changed_role = preview.original_crontab.replace(alternate_role, "")
    assert changed_role != preview.candidate_crontab
    for candidate in (
        replace(preview, boot_unit_contents=preview.boot_unit_contents + "x"),
        replace(preview, rollback_crontab_sha256="0" * 64),
        replace(preview, cutover_authorized=True),
        replace(preview, candidate_crontab=foreign_cron_change),
        replace(preview, candidate_crontab=changed_role),
        replace(preview, candidate_crontab=preview.original_crontab + "x"),
    ):
        result = assess_single_peer_migration_checkpoint(
            preview=candidate, phase="before_exclusion",
            observed_crontab=preview.original_crontab,
            observed_unit_contents=None,
            unit_enabled=False, unit_active=False, main_pid=0,
            role_lock_active=False, new_function_ack=False,
        )
        assert result.reason_code == "preview_untrusted_or_drifted"
        assert result.consistent is False
        assert result.next_action_authorized is False


@pytest.mark.parametrize(
    "variant",
    ("wait", "wrong-role", "unknown-role", "server", "tunnel",
     "missing-cron", "foreign-duplicate", "wrong-exe", "unit-missing",
     "manager-unavailable", "changed-port", "unlocked-exec"),
)
def test_single_peer_systemd_preview_rejects_unsafe_scope(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, variant: str,
) -> None:
    from runner_mcp.autostart import (
        AutostartError,
        AutostartMigrationPlan,
        plan_single_peer_systemd_migration,
    )
    from runner_mcp.cron_autostart import render_cron_block

    executable = tmp_path / "bin" / "runner-mcp"
    executable.parent.mkdir()
    executable.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
    executable.chmod(0o700)
    config_dir = tmp_path / "private"
    config_dir.mkdir()
    roles = ("server", "github-watcher", "completion-watcher")
    selected = "github-watcher"
    managed = "\n".join(render_cron_block(
        executable=executable, config_dir=config_dir,
        components=roles, port=8000,
    )) + "\n"
    monkeypatch.setattr(
        autostart_module, "configured_autostart_components", lambda _p: roles,
    )
    kwargs = {
        "preflight": AutostartMigrationPlan(
            component=selected, state="PLAN_ONLY",
            reason_code="original_host_and_rollback_not_attested",
            cron_installed=True, systemd_manager_reachable=True,
            systemd_units_absent=True,
        ),
        "original_crontab": managed,
        "executable": executable,
        "config_dir": config_dir,
        "components": roles,
        "component": selected,
        "port": 8000,
    }
    if variant in ("wait", "manager-unavailable"):
        kwargs["preflight"] = AutostartMigrationPlan(
            component=selected, state="WAIT",
            reason_code="systemd_user_manager_unreachable",
            cron_installed=True, systemd_manager_reachable=False,
            systemd_units_absent=True,
        )
    elif variant == "wrong-role":
        kwargs["preflight"] = AutostartMigrationPlan(
            component="completion-watcher", state="PLAN_ONLY",
            reason_code="original_host_and_rollback_not_attested",
            cron_installed=True, systemd_manager_reachable=True,
            systemd_units_absent=True,
        )
    elif variant == "unknown-role":
        kwargs["component"] = "invented"
    elif variant == "server":
        kwargs["component"] = "server"
    elif variant == "tunnel":
        kwargs["component"] = "tunnel"
    elif variant == "missing-cron":
        kwargs["original_crontab"] = managed.replace(
            next(line + "\n" for line in managed.splitlines()
                 if "cron-run github-watcher" in line), "",
        )
    elif variant == "foreign-duplicate":
        kwargs["original_crontab"] += (
            "* * * * * runner-mcp autostart cron-run github-watcher\n"
        )
    elif variant == "wrong-exe":
        kwargs["executable"] = tmp_path / "missing-runner-mcp"
    elif variant == "unit-missing":
        monkeypatch.setattr(
            autostart_module, "configured_autostart_components",
            lambda _p: ("server", "completion-watcher"),
        )
    elif variant == "changed-port":
        kwargs["port"] = 8123
    elif variant == "unlocked-exec":
        original_renderer = autostart_module.render_inactive_cron_server_peer_unit

        def unlocked_peer(**options):
            name, contents = original_renderer(**options)
            return name, contents.replace(
                ' "autostart" "cron-run" "github-watcher"',
                ' "github-watcher" "run"',
            )

        monkeypatch.setattr(
            autostart_module, "render_inactive_cron_server_peer_unit",
            unlocked_peer,
        )
    with pytest.raises(AutostartError):
        plan_single_peer_systemd_migration(**kwargs)
    assert list(tmp_path.rglob("*.service")) == []

@pytest.mark.skipif(sys.platform != "linux", reason="Linux cross-exec flock proof")
@pytest.mark.parametrize(
    "component", ("github-watcher", "agent-bus-worker", "fabric-agent-qualification"),
)
def test_migration_peer_reuses_real_cron_lock_across_exec(
    tmp_path: Path, component: str,
) -> None:
    """Bewijs echte flock-erfenis door execv zonder een rol te dupliceren.

    Alleen een tijdelijke Linux subprocess met een onschuldige sleep; geen
    systemd-installatie, echte cron, owner-config of andere externe dienst.
    """
    import time

    from runner_mcp.cron_autostart import component_active, run_cron_component

    private = tmp_path / "private"
    private.mkdir(mode=0o700)
    executable = tmp_path / "runner-mcp"
    executable.write_text("#!/bin/sh\nexec sleep 8\n", encoding="utf-8")
    executable.chmod(0o700)
    child_code = (
        "import sys; from pathlib import Path; "
        "from runner_mcp.cron_autostart import run_cron_component; "
        "run_cron_component(config_dir=Path(sys.argv[1]), "
        "executable=Path(sys.argv[2]), component=sys.argv[3])"
    )
    child = subprocess.Popen(
        [sys.executable, "-c", child_code, str(private), str(executable), component],
        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        deadline = time.monotonic() + 3
        while not component_active(private, component) and time.monotonic() < deadline:
            assert child.poll() is None, "locked worker exited early"
            time.sleep(0.02)
        assert component_active(private, component), "execv dropped the shared flock"
        calls = []
        assert run_cron_component(
            config_dir=private, executable=executable, component=component,
            exec_fn=lambda *_args: calls.append(True),
        ) == 0
        assert calls == [], "second launcher executed despite existing worker lock"
        assert child.poll() is None
    finally:
        if child.poll() is None:
            child.terminate()
        child.wait(timeout=3)
    assert component_active(private, component) is False



@pytest.mark.parametrize(
    ("phase", "enabled", "active", "pid", "lock", "ack"),
    [
        ("staged_inactive", False, False, 0, False, False),
        ("new_worker_ack", True, True, 45678, True, True),
    ],
)
def test_m3_mixed_backend_status_never_enables_generic_reconcile(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
    phase: str, enabled: bool, active: bool, pid: int, lock: bool, ack: bool,
) -> None:
    """De echte bronpreview behoudt vijf cronrollen en één lockende systemd-peer."""
    from runner_mcp.autostart import (
        AutostartStatus,
        assess_single_peer_mixed_backend_status,
    )
    from runner_mcp.cron_autostart import CRON_COMPONENTS, CronComponentStatus

    preview = _single_peer_phase_fixture(tmp_path, monkeypatch)
    selected = preview.component
    managed = {
        "server", "topology-heartbeat", "github-watcher",
        "completion-watcher", "agent-bus-worker",
        "fabric-agent-qualification",
    }
    cron_rows = tuple(
        CronComponentStatus(
            role, role in managed and role != selected,
            role in managed and role != selected, False,
        ) for role in CRON_COMPONENTS
    )
    systemd_rows = tuple(
        AutostartStatus(role, role == selected,
                        enabled if role == selected else False,
                        active if role == selected else False)
        for role in CRON_COMPONENTS
    )
    outcome = assess_single_peer_mixed_backend_status(
        preview=preview, phase=phase,
        observed_crontab=preview.candidate_crontab,
        observed_unit_contents=preview.boot_unit_contents,
        unit_enabled=enabled, unit_active=active, main_pid=pid,
        role_lock_active=lock, new_function_ack=ack,
        cron_rows=cron_rows, systemd_rows=systemd_rows,
    )
    assert outcome.consistent is True
    assert outcome.selected_systemd_role == selected
    assert len(outcome.remaining_cron_roles) == 5
    assert set(outcome.remaining_cron_roles) == managed - {selected}
    assert outcome.generic_reconcile_authorized is False
    assert outcome.cutover_authorized is False
    assert list(tmp_path.rglob("*.service")) == []


@pytest.mark.parametrize(
    "drift",
    [
        "selected_cron_still_installed", "other_cron_missing",
        "extra_systemd_unit", "systemd_state_drift",
        "duplicate_role", "foreign_cron_modified", "ack_missing",
        "untrusted_list_type", "wrong_phase",
    ],
)
def test_m3_mixed_backend_status_fails_closed_on_conflicting_roles(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, drift: str,
) -> None:
    """Een tweede uitvoerder of onbekende toestand levert nooit een vrijgave."""
    from dataclasses import replace

    from runner_mcp.autostart import (
        AutostartStatus,
        assess_single_peer_mixed_backend_status,
    )
    from runner_mcp.cron_autostart import CRON_COMPONENTS, CronComponentStatus

    preview = _single_peer_phase_fixture(tmp_path, monkeypatch)
    selected = preview.component
    managed = {
        "server", "topology-heartbeat", "github-watcher",
        "completion-watcher", "agent-bus-worker",
        "fabric-agent-qualification",
    }
    cron_rows = tuple(
        CronComponentStatus(role, role in managed and role != selected,
                            role in managed and role != selected, False)
        for role in CRON_COMPONENTS
    )
    systemd_rows = tuple(
        AutostartStatus(role, role == selected,
                        role == selected, role == selected)
        for role in CRON_COMPONENTS
    )
    values = {
        "preview": preview, "phase": "new_worker_ack",
        "observed_crontab": preview.candidate_crontab,
        "observed_unit_contents": preview.boot_unit_contents,
        "unit_enabled": True, "unit_active": True, "main_pid": 789,
        "role_lock_active": True, "new_function_ack": True,
        "cron_rows": cron_rows, "systemd_rows": systemd_rows,
    }
    if drift == "selected_cron_still_installed":
        values["cron_rows"] = tuple(
            replace(row, installed=True, enabled=True) if row.component == selected else row
            for row in cron_rows
        )
    elif drift == "other_cron_missing":
        values["cron_rows"] = tuple(
            replace(row, installed=False, enabled=False)
            if row.component == "agent-bus-worker" else row for row in cron_rows
        )
    elif drift == "extra_systemd_unit":
        values["systemd_rows"] = tuple(
            replace(row, installed=True, enabled=True, active=True)
            if row.component == "agent-bus-worker" else row for row in systemd_rows
        )
    elif drift == "systemd_state_drift":
        values["systemd_rows"] = tuple(
            replace(row, active=False) if row.component == selected else row
            for row in systemd_rows
        )
    elif drift == "duplicate_role":
        values["cron_rows"] = cron_rows[:-1] + (cron_rows[0],)
    elif drift == "foreign_cron_modified":
        values["observed_crontab"] = preview.candidate_crontab.replace(
            "17 * * * * /usr/bin/true # unrelated",
            "17 * * * * /usr/bin/true # changed",
        )
    elif drift == "ack_missing":
        values["new_function_ack"] = False
    elif drift == "untrusted_list_type":
        values["cron_rows"] = list(cron_rows)
    elif drift == "wrong_phase":
        values["phase"] = "before_exclusion"

    outcome = assess_single_peer_mixed_backend_status(**values)
    assert outcome.consistent is False
    assert outcome.generic_reconcile_authorized is False
    assert outcome.cutover_authorized is False
    assert list(tmp_path.rglob("*.service")) == []



@pytest.mark.parametrize(
    ("phase", "unit_installed", "unit_enabled", "unit_active",
     "pid", "lock", "ack", "expected", "remaining"),
    [
        ("staged_inactive", True, False, False, 0, False, False,
         "REMOVE_EXACT_INACTIVE_PEER_THEN_RECHECK", 5),
        ("new_worker_ack", True, True, True, 2468, True, True,
         "KEEP_PEER_NO_GENERIC_RECONCILE", 5),
        ("peer_failed_idle", True, True, False, 0, False, False,
         "DISABLE_FAILED_PEER_THEN_RECHECK", 5),
        ("peer_disabled_idle", True, False, False, 0, False, False,
         "REMOVE_EXACT_DISABLED_PEER_THEN_RECHECK", 5),
        ("rollback_ready", False, False, False, 0, False, False,
         "RESTORE_EXACT_ORIGINAL_CRONTAB_THEN_RECHECK", 5),
        ("rollback_confirmed", False, False, False, 0, False, False,
         "NO_ACTION_ALREADY_RESTORED", 6),
    ],
)
def test_m3_reconcile_proposal_never_mutates_or_authorizes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
    phase: str, unit_installed: bool, unit_enabled: bool, unit_active: bool,
    pid: int, lock: bool, ack: bool, expected: str, remaining: int,
) -> None:
    """Beoordeel een volledige cyclus incl. inactieve failure en exact herstel."""
    from runner_mcp.autostart import (
        AutostartStatus,
        propose_single_peer_reconciliation,
    )
    from runner_mcp.cron_autostart import CRON_COMPONENTS, CronComponentStatus

    preview = _single_peer_phase_fixture(tmp_path, monkeypatch)
    managed = {
        "server", "topology-heartbeat", "github-watcher",
        "completion-watcher", "agent-bus-worker",
        "fabric-agent-qualification",
    }
    cron_claims = managed if phase == "rollback_confirmed" else managed - {preview.component}
    cron_rows = tuple(
        CronComponentStatus(role, role in cron_claims, role in cron_claims, False)
        for role in CRON_COMPONENTS
    )
    systemd_rows = tuple(
        AutostartStatus(
            role, unit_installed and role == preview.component,
            unit_enabled and role == preview.component,
            unit_active and role == preview.component,
        ) for role in CRON_COMPONENTS
    )
    outcome = propose_single_peer_reconciliation(
        preview=preview, phase=phase,
        observed_crontab=(
            preview.original_crontab if phase == "rollback_confirmed"
            else preview.candidate_crontab
        ),
        observed_unit_contents=preview.boot_unit_contents if unit_installed else None,
        unit_enabled=unit_enabled, unit_active=unit_active,
        main_pid=pid, role_lock_active=lock, new_function_ack=ack,
        cron_rows=cron_rows, systemd_rows=systemd_rows,
    )
    assert outcome.consistent is True, outcome.reason_code
    assert outcome.proposed_step == expected
    assert outcome.rollback_sha256 == preview.rollback_crontab_sha256
    assert outcome.action_authorized is False
    assert len([row for row in cron_rows if row.installed]) == remaining
    assert list(tmp_path.rglob("*.service")) == []


@pytest.mark.parametrize("drift", [
    "role_overlap", "unit_missing", "peer_still_running", "failed_peer_has_ack",
    "cron_modified", "second_unit", "wrong_snapshot_type",
    "early_cron_restore", "wrong_failure_phase",
])
def test_m3_reconcile_proposal_rejects_partial_or_duplicate_restore(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, drift: str,
) -> None:
    """Bij bron-/PID-/ACK-/backenddrift moet de hele herstelstap STOP zijn."""
    from dataclasses import replace

    from runner_mcp.autostart import (
        AutostartStatus,
        propose_single_peer_reconciliation,
    )
    from runner_mcp.cron_autostart import CRON_COMPONENTS, CronComponentStatus

    preview = _single_peer_phase_fixture(tmp_path, monkeypatch)
    managed = {
        "server", "topology-heartbeat", "github-watcher",
        "completion-watcher", "agent-bus-worker",
        "fabric-agent-qualification",
    }
    rows = tuple(
        CronComponentStatus(role, role in managed and role != preview.component,
                            role in managed and role != preview.component, False)
        for role in CRON_COMPONENTS
    )
    units = tuple(
        AutostartStatus(role, role == preview.component,
                        role == preview.component, False)
        for role in CRON_COMPONENTS
    )
    values = {
        "preview": preview, "phase": "peer_failed_idle",
        "observed_crontab": preview.candidate_crontab,
        "observed_unit_contents": preview.boot_unit_contents,
        "unit_enabled": True, "unit_active": False, "main_pid": 0,
        "role_lock_active": False, "new_function_ack": False,
        "cron_rows": rows, "systemd_rows": units,
    }
    if drift == "role_overlap":
        values["cron_rows"] = tuple(
            replace(row, installed=True, enabled=True)
            if row.component == preview.component else row for row in rows
        )
    elif drift == "unit_missing":
        values["observed_unit_contents"] = None
    elif drift == "peer_still_running":
        values["main_pid"] = 2001
    elif drift == "failed_peer_has_ack":
        values["new_function_ack"] = True
    elif drift == "cron_modified":
        values["observed_crontab"] += "17 * * * * /usr/bin/true # unexpected\n"
    elif drift == "second_unit":
        values["systemd_rows"] = tuple(
            replace(row, installed=True, enabled=True, active=True)
            if row.component == "agent-bus-worker" else row for row in units
        )
    elif drift == "wrong_snapshot_type":
        values["cron_rows"] = list(rows)
    elif drift == "early_cron_restore":
        values["observed_crontab"] = preview.original_crontab
    elif drift == "wrong_failure_phase":
        values["phase"] = "new_worker_ack"

    outcome = propose_single_peer_reconciliation(**values)
    assert outcome.consistent is False
    assert outcome.proposed_step == "STOP_UNQUALIFIED"
    assert outcome.action_authorized is False
    assert list(tmp_path.rglob("*.service")) == []


@pytest.mark.parametrize(
    ("changed", "replacement"),
    [
        ("unit_enabled", True),
        ("unit_active", True),
        ("main_pid", 1387),
        ("role_lock_active", True),
        ("new_function_ack", True),
        ("observed_unit_contents", None),
        ("observed_crontab", "other cron entries\n"),
        ("phase", "peer_failed_idle"),
    ],
)
def test_m3_disabled_peer_resume_denies_stale_or_ambiguous_observation(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
    changed: str, replacement: object,
) -> None:
    """Crash na disable is herstelbaar, maar niet bij PID/ACK-/cron-/unitdrift."""
    from runner_mcp.autostart import (
        AutostartStatus,
        propose_single_peer_reconciliation,
    )
    from runner_mcp.cron_autostart import CRON_COMPONENTS, CronComponentStatus

    plan = _single_peer_phase_fixture(tmp_path, monkeypatch)
    installed = {
        "server", "topology-heartbeat", "completion-watcher",
        "agent-bus-worker", "fabric-agent-qualification",
    }
    values: dict[str, object] = {
        "preview": plan,
        "phase": "peer_disabled_idle",
        "observed_crontab": plan.candidate_crontab,
        "observed_unit_contents": plan.boot_unit_contents,
        "unit_enabled": False,
        "unit_active": False,
        "main_pid": 0,
        "role_lock_active": False,
        "new_function_ack": False,
        "cron_rows": tuple(
            CronComponentStatus(role, role in installed, role in installed, False)
            for role in CRON_COMPONENTS
        ),
        "systemd_rows": tuple(
            AutostartStatus(role, role == plan.component, False, False)
            for role in CRON_COMPONENTS
        ),
    }
    values[changed] = replacement
    result = propose_single_peer_reconciliation(**values)
    assert result.consistent is False
    assert result.proposed_step == "STOP_UNQUALIFIED"
    assert result.action_authorized is False
    assert list(tmp_path.rglob("*.service")) == []



@pytest.mark.parametrize("extra_line", [
    "PATH=/tmp/foreign-executable-directory",
    "SHELL=/bin/bash",
    "*/5 * * * * /bin/true # hidden-extra-job",
    "# hidden-runner-mcp-note",
])
def test_m3_mixed_status_rejects_undocumented_managed_cron_lines(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, extra_line: str,
) -> None:
    """Ook een intern 'consistent' maar vervalst cronblok is nooit M3-PASS."""
    import hashlib
    from dataclasses import replace

    from runner_mcp.autostart import (
        AutostartStatus,
        assess_single_peer_migration_checkpoint,
        assess_single_peer_mixed_backend_status,
    )
    from runner_mcp.cron_autostart import CRON_COMPONENTS, CronComponentStatus

    plan = _single_peer_phase_fixture(tmp_path, monkeypatch)
    anchor = 'MAILTO=""\n'
    inserted = anchor + extra_line + "\n"
    original = plan.original_crontab.replace(anchor, inserted, 1)
    candidate = plan.candidate_crontab.replace(anchor, inserted, 1)
    assert original != plan.original_crontab
    assert candidate != plan.candidate_crontab
    poisoned = replace(
        plan,
        original_crontab=original,
        candidate_crontab=candidate,
        rollback_crontab_sha256=hashlib.sha256(
            original.encode("utf-8")
        ).hexdigest(),
    )
    # De lagere delta-check ziet slechts één verwijderde rol en kan dus
    # geen aanvullende croninstellingen claimen als normaal renderercontract.
    checkpoint = assess_single_peer_migration_checkpoint(
        preview=poisoned, phase="peer_disabled_idle",
        observed_crontab=candidate,
        observed_unit_contents=poisoned.boot_unit_contents,
        unit_enabled=False, unit_active=False, main_pid=0,
        role_lock_active=False, new_function_ack=False,
    )
    assert checkpoint.consistent

    remaining = {
        "server", "topology-heartbeat", "completion-watcher",
        "agent-bus-worker", "fabric-agent-qualification",
    }
    status = assess_single_peer_mixed_backend_status(
        preview=poisoned, phase="peer_disabled_idle",
        observed_crontab=candidate,
        observed_unit_contents=poisoned.boot_unit_contents,
        unit_enabled=False, unit_active=False, main_pid=0,
        role_lock_active=False, new_function_ack=False,
        cron_rows=tuple(
            CronComponentStatus(role, role in remaining, role in remaining, False)
            for role in CRON_COMPONENTS
        ),
        systemd_rows=tuple(
            AutostartStatus(role, role == poisoned.component, False, False)
            for role in CRON_COMPONENTS
        ),
    )
    assert status.consistent is False
    assert status.reason_code == "original_managed_block_unqualified"
    assert status.generic_reconcile_authorized is False
    assert status.cutover_authorized is False
    assert list(tmp_path.rglob("*.service")) == []


@pytest.mark.parametrize(
    ("role", "tamper"),
    [
        ("topology-heartbeat", "foreign_executable"),
        ("topology-heartbeat", "foreign_config_dir"),
        ("completion-watcher", "extra_argument"),
        ("server", "invalid_port"),
        ("server", "noncanonical_port"),
        ("server", "oversized_port"),
        ("server", "nonascii_port"),
    ],
)
def test_m3_mixed_peers_require_canonical_shared_cron_renderer(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
    role: str, tamper: str,
) -> None:
    """Weiger een vervalste *andere* rol, ook bij interne bron/hash-gelijkheid."""
    import hashlib
    import shlex
    from dataclasses import replace

    from runner_mcp.autostart import (
        AutostartStatus,
        assess_single_peer_migration_checkpoint,
        assess_single_peer_mixed_backend_status,
    )
    from runner_mcp.cron_autostart import CRON_COMPONENTS, CronComponentStatus

    preview = _single_peer_phase_fixture(tmp_path, monkeypatch)
    original_lines = preview.original_crontab.splitlines(keepends=True)
    candidate_lines = preview.candidate_crontab.splitlines(keepends=True)
    selected_line = next(
        line for line in original_lines
        if f"autostart cron-run {role}" in line
    )
    tokens = shlex.split(selected_line)
    if tamper == "foreign_executable":
        tokens[5] = "/bin/false"
    elif tamper == "foreign_config_dir":
        tokens[7] = "/tmp/foreign-config"
    elif tamper == "extra_argument":
        tokens.insert(-2, "--wrong-extra")
    elif tamper == "invalid_port":
        assert tokens[11] == "--port"
        tokens[12] = "65536"
    elif tamper == "noncanonical_port":
        assert tokens[11] == "--port"
        tokens[12] = "08000"
    elif tamper == "oversized_port":
        assert tokens[11] == "--port"
        tokens[12] = "9" * 5000
    elif tamper == "nonascii_port":
        assert tokens[11] == "--port"
        tokens[12] = "１２３４"
    else:
        raise AssertionError("unknown test case")
    altered = (
        "* * * * * "
        + " ".join(shlex.quote(item) for item in tokens[5:-2])
        + " >/dev/null 2>&1\n"
    )
    original_lines[original_lines.index(selected_line)] = altered
    candidate_lines[candidate_lines.index(selected_line)] = altered
    original = "".join(original_lines)
    candidate = "".join(candidate_lines)
    forged = replace(
        preview,
        original_crontab=original,
        candidate_crontab=candidate,
        rollback_crontab_sha256=hashlib.sha256(
            original.encode("utf-8")
        ).hexdigest(),
    )
    # Het lagere geselecteerde-rol/rollbackcontract ziet dit nog als een
    # interne consistente mutatie. De volledige cronbroncontrole MOET STOP.
    checkpoint = assess_single_peer_migration_checkpoint(
        preview=forged, phase="peer_disabled_idle",
        observed_crontab=candidate,
        observed_unit_contents=forged.boot_unit_contents,
        unit_enabled=False, unit_active=False, main_pid=0,
        role_lock_active=False, new_function_ack=False,
    )
    assert checkpoint.consistent, checkpoint.reason_code

    remaining = {
        "server", "topology-heartbeat", "completion-watcher",
        "agent-bus-worker", "fabric-agent-qualification",
    }
    status = assess_single_peer_mixed_backend_status(
        preview=forged, phase="peer_disabled_idle",
        observed_crontab=candidate,
        observed_unit_contents=forged.boot_unit_contents,
        unit_enabled=False, unit_active=False, main_pid=0,
        role_lock_active=False, new_function_ack=False,
        cron_rows=tuple(
            CronComponentStatus(item, item in remaining, item in remaining, False)
            for item in CRON_COMPONENTS
        ),
        systemd_rows=tuple(
            AutostartStatus(item, item == forged.component, False, False)
            for item in CRON_COMPONENTS
        ),
    )
    assert status.consistent is False
    assert status.reason_code == "original_cron_role_unqualified"
    assert status.generic_reconcile_authorized is False
    assert status.cutover_authorized is False
    assert list(tmp_path.rglob("*.service")) == []


def test_mixed_backend_direct_user_remove_denied_before_systemctl(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Rechtstreekse Python-aanroep mag CLI's mixed-beveiliging niet omzeilen."""
    from runner_mcp import cron_autostart

    unit_dir = tmp_path / "units"
    unit_dir.mkdir()
    unit = unit_dir / SERVER_UNIT
    unit.write_text(MANAGED_MARKER + "\n[Service]\n", encoding="utf-8")
    monkeypatch.setattr(cron_autostart, "cron_available", lambda: True)
    monkeypatch.setattr(cron_autostart, "has_managed_cron", lambda: True)
    systemctl = FakeSystemctl()
    with pytest.raises(AutostartError, match="refuse blanket systemd removal"):
        remove_user_services(unit_dir=unit_dir, runner=systemctl)
    assert systemctl.calls == []
    assert unit.is_file()
    assert unit.read_text(encoding="utf-8").startswith(MANAGED_MARKER)


def test_mixed_backend_direct_user_remove_denies_unknown_cron_state(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Niet leesbare cron-status mag de systemd-remover niet vrijgeven."""
    from runner_mcp import cron_autostart
    from runner_mcp.cron_autostart import CronAutostartError

    unit_dir = tmp_path / "units"
    unit_dir.mkdir()
    unit = unit_dir / SERVER_UNIT
    unit.write_text(MANAGED_MARKER + "\n[Service]\n", encoding="utf-8")
    monkeypatch.setattr(cron_autostart, "cron_available", lambda: True)
    monkeypatch.setattr(
        cron_autostart, "has_managed_cron",
        lambda: (_ for _ in ()).throw(CronAutostartError("unavailable")),
    )
    systemctl = FakeSystemctl()
    with pytest.raises(AutostartError, match="managed cron status is unavailable"):
        remove_user_services(unit_dir=unit_dir, runner=systemctl)
    assert systemctl.calls == []
    assert unit.exists()

@pytest.mark.parametrize(
    ("backend", "field", "invalid"),
    [
        ("cron", "component", []),
        ("systemd", "component", {}),
        ("cron", "installed", 0),
        ("cron", "enabled", "yes"),
        ("cron", "active", None),
        ("systemd", "installed", 1),
        ("systemd", "enabled", 0),
        ("systemd", "active", "no"),
    ],
)
def test_m3_mixed_status_rejects_malformed_inventory_fields_without_exception(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
    backend: str, field: str, invalid: object,
) -> None:
    """Een onbetrouwbare statusrij leidt tot WAIT, nooit TypeError of vrijgave."""
    from dataclasses import replace

    from runner_mcp.autostart import (
        AutostartStatus,
        assess_single_peer_mixed_backend_status,
    )
    from runner_mcp.cron_autostart import CRON_COMPONENTS, CronComponentStatus

    preview = _single_peer_phase_fixture(tmp_path, monkeypatch)
    remaining = {
        "server", "topology-heartbeat", "completion-watcher",
        "agent-bus-worker", "fabric-agent-qualification",
    }
    cron_rows = tuple(
        CronComponentStatus(role, role in remaining, role in remaining, False)
        for role in CRON_COMPONENTS
    )
    systemd_rows = tuple(
        AutostartStatus(role, role == preview.component, False, False)
        for role in CRON_COMPONENTS
    )
    if backend == "cron":
        cron_rows = tuple(
            replace(row, **{field: invalid}) if row.component == "server" else row
            for row in cron_rows
        )
    else:
        systemd_rows = tuple(
            replace(row, **{field: invalid})
            if row.component == preview.component else row
            for row in systemd_rows
        )

    result = assess_single_peer_mixed_backend_status(
        preview=preview,
        phase="peer_disabled_idle",
        observed_crontab=preview.candidate_crontab,
        observed_unit_contents=preview.boot_unit_contents,
        unit_enabled=False,
        unit_active=False,
        main_pid=0,
        role_lock_active=False,
        new_function_ack=False,
        cron_rows=cron_rows,
        systemd_rows=systemd_rows,
    )
    assert result.consistent is False
    assert result.reason_code == "backend_inventory_type_unqualified"
    assert result.generic_reconcile_authorized is False
    assert result.cutover_authorized is False
    assert list(tmp_path.rglob("*.service")) == []

def _m6_later_peer_preview(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *,
    third: bool, first_preview=None,
):
    """Herbruik de geteste éénrolsplanner zonder bestand- of processchrijfpad."""
    from runner_mcp.autostart import (
        AutostartMigrationPlan,
        plan_single_peer_systemd_migration,
    )

    first = (
        first_preview
        if first_preview is not None
        else _single_peer_phase_fixture(tmp_path, monkeypatch)
    )

    def next_preview(cron: str, roles: tuple[str, ...], component: str):
        return plan_single_peer_systemd_migration(
            preflight=AutostartMigrationPlan(
                component=component, state="PLAN_ONLY",
                reason_code="original_host_and_rollback_not_attested",
                cron_installed=True, systemd_manager_reachable=True,
                systemd_units_absent=True,
            ),
            original_crontab=cron,
            executable=tmp_path / "bin" / "runner-mcp",
            config_dir=tmp_path / "private",
            components=roles, component=component,
        )

    second = next_preview(
        first.candidate_crontab,
        ("server", "topology-heartbeat", "completion-watcher",
         "agent-bus-worker", "fabric-agent-qualification"),
        "completion-watcher",
    )
    if not third:
        return second, ("github-watcher",)
    return (
        next_preview(
            second.candidate_crontab,
            ("server", "topology-heartbeat", "agent-bus-worker",
             "fabric-agent-qualification"),
            "agent-bus-worker",
        ),
        ("github-watcher", "completion-watcher"),
    )


def _m6_later_peer_rows(
    selected: str, prior: tuple[str, ...],
):
    from runner_mcp.autostart import AutostartStatus
    from runner_mcp.cron_autostart import CRON_COMPONENTS, CronComponentStatus

    managed = {
        "server", "topology-heartbeat", "completion-watcher",
        "agent-bus-worker", "fabric-agent-qualification",
    }
    cron_roles = managed - {selected, *prior}
    units = {*prior, selected}
    cron = tuple(
        CronComponentStatus(role, role in cron_roles, role in cron_roles, False)
        for role in CRON_COMPONENTS
    )
    systemd = tuple(
        AutostartStatus(role, role in units, role in units, role in units)
        for role in CRON_COMPONENTS
    )
    return cron, systemd, cron_roles


@pytest.mark.parametrize("third", (False, True))
def test_m6_later_peer_status_preserves_prior_systemd_units(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, third: bool,
) -> None:
    """2/6 en 3/6 bronstatus: consistent, maar nooit activeringsrecht."""
    from runner_mcp.autostart import (
        assess_single_peer_mixed_backend_status,
        propose_single_peer_reconciliation,
    )

    preview, prior = _m6_later_peer_preview(
        tmp_path, monkeypatch, third=third,
    )
    cron, systemd, remaining = _m6_later_peer_rows(preview.component, prior)
    values = {
        "preview": preview, "phase": "new_worker_ack",
        "observed_crontab": preview.candidate_crontab,
        "observed_unit_contents": preview.boot_unit_contents,
        "unit_enabled": True, "unit_active": True, "main_pid": 471,
        "role_lock_active": True, "new_function_ack": True,
        "cron_rows": cron, "systemd_rows": systemd,
        "preexisting_systemd_roles": prior,
    }
    result = assess_single_peer_mixed_backend_status(**values)
    assert result.consistent is True, result.reason_code
    assert result.preexisting_systemd_roles == prior
    assert set(result.remaining_cron_roles) == remaining
    assert result.generic_reconcile_authorized is False
    assert result.cutover_authorized is False

    proposal = propose_single_peer_reconciliation(**values)
    assert proposal.consistent is True, proposal.reason_code
    assert proposal.proposed_step == "KEEP_PEER_NO_GENERIC_RECONCILE"
    assert proposal.action_authorized is False
    assert list(tmp_path.rglob("*.service")) == []


@pytest.mark.parametrize(
    ("drift", "expected_reason"),
    (
        ("not_declared", "mixed_supervisor_claims_conflict"),
        ("missing_prior_unit", "mixed_supervisor_claims_conflict"),
        ("inactive_prior_unit", "preexisting_systemd_peer_unavailable"),
        ("disabled_prior_unit", "preexisting_systemd_peer_unavailable"),
        ("duplicate_cron", "mixed_supervisor_claims_conflict"),
        ("list_instead_of_tuple", "preexisting_systemd_roles_unqualified"),
        ("duplicate_prior", "preexisting_systemd_roles_unqualified"),
        ("selected_prior", "preexisting_systemd_roles_unqualified"),
        ("server_prior", "preexisting_systemd_roles_unqualified"),
        ("unknown_prior", "preexisting_systemd_roles_unqualified"),
        ("prior_still_cron", "preexisting_systemd_cron_overlap"),
        ("unclaimed_extra_unit", "mixed_supervisor_claims_conflict"),
    ),
)
def test_m6_later_peer_status_fails_closed_on_drift(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
    drift: str, expected_reason: str,
) -> None:
    from dataclasses import replace

    from runner_mcp.autostart import assess_single_peer_mixed_backend_status

    preview, prior = _m6_later_peer_preview(
        tmp_path, monkeypatch, third=False,
    )
    cron, systemd, _ = _m6_later_peer_rows(preview.component, prior)
    if drift == "not_declared":
        prior = ()
    elif drift == "missing_prior_unit":
        systemd = tuple(
            replace(row, installed=False, enabled=False, active=False)
            if row.component == "github-watcher" else row for row in systemd
        )
    elif drift == "inactive_prior_unit":
        systemd = tuple(
            replace(row, active=False)
            if row.component == "github-watcher" else row for row in systemd
        )
    elif drift == "disabled_prior_unit":
        systemd = tuple(
            replace(row, enabled=False)
            if row.component == "github-watcher" else row for row in systemd
        )
    elif drift == "duplicate_cron":
        cron = tuple(
            replace(row, installed=True, enabled=True)
            if row.component == "github-watcher" else row for row in cron
        )
    elif drift == "list_instead_of_tuple":
        prior = ["github-watcher"]
    elif drift == "duplicate_prior":
        prior = ("github-watcher", "github-watcher")
    elif drift == "selected_prior":
        prior = ("completion-watcher",)
    elif drift == "server_prior":
        prior = ("server",)
    elif drift == "unknown_prior":
        prior = ("not-a-role",)
    elif drift == "prior_still_cron":
        prior = ("agent-bus-worker",)
    elif drift == "unclaimed_extra_unit":
        systemd = tuple(
            replace(row, installed=True, enabled=True, active=True)
            if row.component == "agent-bus-worker" else row
            for row in systemd
        )

    result = assess_single_peer_mixed_backend_status(
        preview=preview, phase="new_worker_ack",
        observed_crontab=preview.candidate_crontab,
        observed_unit_contents=preview.boot_unit_contents,
        unit_enabled=True, unit_active=True, main_pid=471,
        role_lock_active=True, new_function_ack=True,
        cron_rows=cron, systemd_rows=systemd,
        preexisting_systemd_roles=prior,
    )
    assert result.consistent is False
    assert result.reason_code == expected_reason
    assert result.generic_reconcile_authorized is False
    assert result.cutover_authorized is False
    assert list(tmp_path.rglob("*.service")) == []

def test_m6_three_serial_cron_to_systemd_receipts_never_restore_stale_owner(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Rollback van rol 3 herstelt fase 2, nooit de oorspronkelijke zes rollen."""
    from runner_mcp.cron_autostart import CRON_COMPONENTS

    first = _single_peer_phase_fixture(tmp_path, monkeypatch)
    second, previous_for_second = _m6_later_peer_preview(
        tmp_path, monkeypatch, third=False, first_preview=first,
    )
    third, previous_for_third = _m6_later_peer_preview(
        tmp_path, monkeypatch, third=True, first_preview=first,
    )

    assert previous_for_second == ("github-watcher",)
    assert previous_for_third == ("github-watcher", "completion-watcher")
    assert second.component == "completion-watcher"
    assert third.component == "agent-bus-worker"

    six_roles = first.original_crontab
    five_roles = first.candidate_crontab
    four_roles = second.candidate_crontab
    three_roles = third.candidate_crontab
    assert second.original_crontab == five_roles
    assert third.original_crontab == four_roles

    # Elke herstelreceipt is EXACT aan zijn directe vorige fase gebonden.
    for preview, expected in (
        (first, six_roles),
        (second, five_roles),
        (third, four_roles),
    ):
        assert preview.original_crontab == expected
        assert preview.rollback_crontab_sha256 == hashlib.sha256(
            expected.encode("utf-8")
        ).hexdigest()

    assert len({
        first.rollback_crontab_sha256,
        second.rollback_crontab_sha256,
        third.rollback_crontab_sha256,
    }) == 3
    assert third.rollback_crontab_sha256 != first.rollback_crontab_sha256

    def present(crontab: str) -> set[str]:
        return {
            role for role in CRON_COMPONENTS
            if f"autostart cron-run {role}" in crontab
        }

    assert present(six_roles) == {
        "server", "topology-heartbeat", "github-watcher",
        "completion-watcher", "agent-bus-worker",
        "fabric-agent-qualification",
    }
    assert present(five_roles) == present(six_roles) - {"github-watcher"}
    assert present(four_roles) == present(five_roles) - {"completion-watcher"}
    assert present(three_roles) == present(four_roles) - {"agent-bus-worker"}

    # Herstel van M6 gaat slechts terug naar 2 systemd / 4 cron.
    restored_four = third.original_crontab
    assert restored_four == four_roles
    assert "autostart cron-run github-watcher" not in restored_four
    assert "autostart cron-run completion-watcher" not in restored_four
    assert "autostart cron-run agent-bus-worker" in restored_four

    # Bij herstel van M5 gaat men terug naar 1 systemd / 5 cron,
    # dus ook dat herstel kan de oudere systemd-watcher niet dupliceren.
    restored_five = second.original_crontab
    assert "autostart cron-run github-watcher" not in restored_five
    assert "autostart cron-run completion-watcher" in restored_five

    # Dit is een pure bron- en herstelbewijs-test; nooit een echte manager.
    assert not list(tmp_path.rglob("*.service"))



def _m6_remaining_peer_chain(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
):
    """Reuse the original safe planner for phases 1–5; NEVER touch the host."""
    from runner_mcp.autostart import (
        AutostartMigrationPlan,
        plan_single_peer_systemd_migration,
    )

    first = _single_peer_phase_fixture(tmp_path, monkeypatch)
    second, _ = _m6_later_peer_preview(
        tmp_path, monkeypatch, third=False, first_preview=first,
    )
    third, _ = _m6_later_peer_preview(
        tmp_path, monkeypatch, third=True, first_preview=first,
    )

    def next_preview(previous, role: str, remaining: tuple[str, ...]):
        return plan_single_peer_systemd_migration(
            preflight=AutostartMigrationPlan(
                component=role,
                state="PLAN_ONLY",
                reason_code="original_host_and_rollback_not_attested",
                cron_installed=True,
                systemd_manager_reachable=True,
                systemd_units_absent=True,
            ),
            original_crontab=previous.candidate_crontab,
            executable=tmp_path / "bin" / "runner-mcp",
            config_dir=tmp_path / "private",
            components=remaining,
            component=role,
        )

    fourth = next_preview(
        third, "topology-heartbeat",
        ("server", "topology-heartbeat", "fabric-agent-qualification"),
    )
    fifth = next_preview(
        fourth, "fabric-agent-qualification",
        ("server", "fabric-agent-qualification"),
    )
    return first, second, third, fourth, fifth


def test_m6_fourth_fifth_peer_cutovers_preserve_each_immediate_rollback(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    """No phase may restore an earlier six-cron snapshot or duplicate a peer."""
    from runner_mcp.cron_autostart import CRON_COMPONENTS

    phases = _m6_remaining_peer_chain(tmp_path, monkeypatch)
    roles = (
        "github-watcher", "completion-watcher", "agent-bus-worker",
        "topology-heartbeat", "fabric-agent-qualification",
    )
    assert tuple(phase.component for phase in phases) == roles
    original = phases[0].original_crontab
    cron_owners = {
        role for role in CRON_COMPONENTS
        if f"autostart cron-run {role}" in original
    }
    assert cron_owners == {"server", *roles}
    previous = original
    checksums = set()

    for i, preview in enumerate(phases):
        assert preview.original_crontab == previous
        assert preview.rollback_crontab_sha256 == hashlib.sha256(
            previous.encode("utf-8")
        ).hexdigest()
        assert preview.rollback_crontab_sha256 not in checksums
        checksums.add(preview.rollback_crontab_sha256)
        assert preview.cutover_authorized is False
        assert preview.boot_unit_contents.count("ExecStart=") == 1
        assert '"autostart" "cron-run"' in preview.boot_unit_contents
        assert "Requires=" not in preview.boot_unit_contents

        old_roles = {
            role for role in CRON_COMPONENTS
            if f"autostart cron-run {role}" in previous
        }
        new_roles = {
            role for role in CRON_COMPONENTS
            if f"autostart cron-run {role}" in preview.candidate_crontab
        }
        assert new_roles == old_roles - {preview.component}
        assert new_roles == cron_owners - set(roles[:i + 1])
        assert all(
            f"autostart cron-run {already}" not in preview.original_crontab
            for already in roles[:i]
        )
        # A failure of this step restores exactly its own prestate, never a
        # previous role's cron line or a second manager for that role.
        assert preview.original_crontab == previous
        previous = preview.candidate_crontab

    assert cron_owners - set(roles) == {"server"}
    assert len(checksums) == 5
    assert list(tmp_path.rglob("*.service")) == []


@pytest.mark.parametrize("phase_index", (3, 4))
def test_m6_fourth_fifth_mixed_backend_status_is_consistent_not_authorized(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, phase_index: int,
) -> None:
    """The current unit planner can inspect the two later peer roles safely."""
    from runner_mcp.autostart import (
        AutostartStatus,
        assess_single_peer_mixed_backend_status,
        propose_single_peer_reconciliation,
    )
    from runner_mcp.cron_autostart import CRON_COMPONENTS, CronComponentStatus

    phases = _m6_remaining_peer_chain(tmp_path, monkeypatch)
    selected = phases[phase_index]
    predecessors = {p.component for p in phases[:phase_index]}
    prior = tuple(role for role in CRON_COMPONENTS if role in predecessors)
    cron_left = {
        role for role in CRON_COMPONENTS
        if f"autostart cron-run {role}" in selected.candidate_crontab
    }
    running = {*predecessors, selected.component}
    cron = tuple(
        CronComponentStatus(
            role, role in cron_left, role in cron_left, False,
        )
        for role in CRON_COMPONENTS
    )
    units = tuple(
        AutostartStatus(role, role in running, role in running, role in running)
        for role in CRON_COMPONENTS
    )
    kwargs = {
        "preview": selected,
        "phase": "new_worker_ack",
        "observed_crontab": selected.candidate_crontab,
        "observed_unit_contents": selected.boot_unit_contents,
        "unit_enabled": True,
        "unit_active": True,
        "main_pid": 471,
        "role_lock_active": True,
        "new_function_ack": True,
        "cron_rows": cron,
        "systemd_rows": units,
        "preexisting_systemd_roles": prior,
    }
    result = assess_single_peer_mixed_backend_status(**kwargs)
    assert result.consistent is True, result.reason_code
    assert result.preexisting_systemd_roles == prior
    assert set(result.remaining_cron_roles) == cron_left
    assert result.cutover_authorized is False
    assert result.generic_reconcile_authorized is False
    proposal = propose_single_peer_reconciliation(**kwargs)
    assert proposal.consistent is True, proposal.reason_code
    assert proposal.proposed_step == "KEEP_PEER_NO_GENERIC_RECONCILE"
    assert proposal.action_authorized is False

    # A disappearing prior manager must never be masked by the new role's ACK.
    from dataclasses import replace

    lost = next(iter(predecessors))
    broken_units = tuple(
        replace(row, installed=False, active=False, enabled=False)
        if row.component == lost else row for row in units
    )
    unavailable = assess_single_peer_mixed_backend_status(
        **{**kwargs, "systemd_rows": broken_units},
    )
    assert unavailable.consistent is False
    assert unavailable.cutover_authorized is False
    assert list(tmp_path.rglob("*.service")) == []


def test_m6_final_server_is_not_a_peer_or_single_cron_plan(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Last primary control-path role needs its OWN qualified path."""
    from runner_mcp.autostart import (
        AutostartError,
        AutostartMigrationPlan,
        plan_single_peer_systemd_migration,
    )
    from runner_mcp.cron_autostart import (
        CronAutostartError,
        plan_single_role_cron_exclusion,
    )

    phases = _m6_remaining_peer_chain(tmp_path, monkeypatch)
    only_server = phases[-1].candidate_crontab
    assert "autostart cron-run server" in only_server
    assert all(
        f"autostart cron-run {p.component}" not in only_server
        for p in phases
    )
    with pytest.raises(AutostartError, match="preflight"):
        plan_single_peer_systemd_migration(
            preflight=AutostartMigrationPlan(
                component="server",
                state="PLAN_ONLY",
                reason_code="original_host_and_rollback_not_attested",
                cron_installed=True,
                systemd_manager_reachable=True,
                systemd_units_absent=True,
            ),
            original_crontab=only_server,
            executable=tmp_path / "bin" / "runner-mcp",
            config_dir=tmp_path / "private",
            components=("server",),
            component="server",
        )
    with pytest.raises(CronAutostartError, match="distinct managed peers"):
        plan_single_role_cron_exclusion(
            original_crontab=only_server,
            executable=tmp_path / "bin" / "runner-mcp",
            config_dir=tmp_path / "private",
            components=("server",),
            component="server",
        )
    assert list(tmp_path.rglob("*.service")) == []
