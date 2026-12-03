import json
import os
import subprocess
from pathlib import Path

import pytest

from runner_mcp.fabric_coding_availability import (
    FabricCodingAvailabilityQualificationError,
    FabricCodingAvailabilityQualificationRunner,
)
from runner_mcp.operational_safety import (
    OperatorSafetyGuard,
    OperatorStopActive,
    RetentionPolicy,
)

_CASES = {
    "provider-temporarily-unavailable": (
        "wait",
        "provider_temporarily_unavailable",
        "coding_worker_wait",
    ),
    "subscription-auth-required": (
        "operator-required",
        "subscription_auth_required",
        "coding_worker_operator_required",
    ),
    "unsafe-billing-configuration": (
        "blocked",
        "unsafe_billing_configuration",
        "coding_worker_blocked",
    ),
}
_Q7_ENV = {
    "RUNNER_FABRIC_CODING_Q7_PROJECT_ID": "project:q7",
    "RUNNER_FABRIC_CODING_Q7_SOURCE_PROVIDER": "github",
    "RUNNER_FABRIC_CODING_Q7_SOURCE_REPOSITORY": "Blacksp1d3r/AIfordable",
    "RUNNER_FABRIC_CODING_Q7_SOURCE_CHECKOUT": "/srv/q7/source",
    "RUNNER_FABRIC_CODING_Q7_WORKSPACE_ROOT": "/srv/q7/workspaces",
    "RUNNER_FABRIC_CODING_Q7_WORKER_URL": "http://127.0.0.1:9021/mcp",
    "RUNNER_FABRIC_CODING_Q7_WORKER_TOKEN": "k" * 48,
}


def _safety(tmp_path: Path) -> OperatorSafetyGuard:
    return OperatorSafetyGuard(
        stop_file=tmp_path / "operator.stop",
        retention=RetentionPolicy(),
        retention_confirmed=True,
    )


def _managed_home(tmp_path: Path) -> Path:
    home = tmp_path / "home"
    slots = home / ".local/state/runner-fabric/control-plane-update/slots"
    slot = slots / ("a" * 40)
    slot.mkdir(parents=True)
    target = slot / "runner-fabric"
    target.write_text("#!/bin/sh\n", encoding="utf-8")
    target.chmod(0o700)
    launcher = home / ".local/bin/runner-fabric"
    launcher.parent.mkdir(parents=True)
    launcher.symlink_to(target)
    return home


def _payload(case: str, revision: str) -> dict:
    state, reason, work_reason = _CASES[case]
    return {
        "schemaVersion": "runner.fabric/coding-agent-availability-qualification/v1",
        "case": case,
        "state": state,
        "reason_code": reason,
        "work_unit_reason_code": work_reason,
        "expected_revision": revision,
        "assignment_requests": 1,
        "workspace_clean": True,
    }


@pytest.mark.parametrize("case", tuple(_CASES))
def test_qualification_invokes_only_fixed_managed_command(
    tmp_path: Path,
    case: str,
) -> None:
    home = _managed_home(tmp_path)
    revision = "b" * 40
    calls = []

    def fake_run(command, **kwargs):
        assert command[0].startswith("/proc/self/fd/")
        fd = int(command[0].removeprefix("/proc/self/fd/"))
        assert kwargs["pass_fds"] == (fd,)
        assert os.readlink(command[0]) == str(
            home / ".local/state/runner-fabric/control-plane-update/slots"
            / ("a" * 40) / "runner-fabric"
        )
        calls.append((command, kwargs))
        return subprocess.CompletedProcess(
            command,
            0,
            stdout=json.dumps(_payload(case, revision)),
            stderr="",
        )

    runner = FabricCodingAvailabilityQualificationRunner(
        safety=_safety(tmp_path),
        environment=_Q7_ENV,
        home=home,
        runner=fake_run,
    )

    result = runner.run(case, revision)

    assert result["case"] == case
    assert result["assignment_requests"] == 1
    assert result["workspace_clean"] is True
    command, kwargs = calls[0]
    assert command[0].startswith("/proc/self/fd/")
    assert command[1:] == ["coding-agent-availability-qualify", case, revision]
    assert kwargs["shell"] is False
    assert kwargs["cwd"] == "/"
    assert kwargs["timeout"] == 300
    assert set(kwargs["env"]) == {
        "HOME",
        "PATH",
        "LANG",
        "LC_ALL",
        *_Q7_ENV,
    }
    assert "/srv/q7" not in repr(result)
    assert "k" * 48 not in repr(result)


@pytest.mark.parametrize(
    ("case", "revision"),
    [
        ("other", "b" * 40),
        ("provider-temporarily-unavailable", "B" * 40),
        ("provider-temporarily-unavailable", "short"),
    ],
)
def test_invalid_inputs_fail_before_process(
    tmp_path: Path,
    case: str,
    revision: str,
) -> None:
    called = False

    def fake_run(*args, **kwargs):
        nonlocal called
        called = True
        raise AssertionError("process must not run")

    runner = FabricCodingAvailabilityQualificationRunner(
        safety=_safety(tmp_path),
        environment=_Q7_ENV,
        home=_managed_home(tmp_path),
        runner=fake_run,
    )
    with pytest.raises(FabricCodingAvailabilityQualificationError):
        runner.run(case, revision)
    assert called is False


@pytest.mark.parametrize(
    "mutator",
    [
        lambda item: item.update({"privatePath": "/srv/private"}),
        lambda item: item.update({"assignment_requests": 2}),
        lambda item: item.update({"assignment_requests": True}),
        lambda item: item.update({"assignment_requests": 1.0}),
        lambda item: item.update({"assignment_requests": "1"}),
        lambda item: item.update({"assignment_requests": False}),
        lambda item: item.update({"workspace_clean": False}),
        lambda item: item.update({"state": "run"}),
        lambda item: item.update({"expected_revision": "c" * 40}),
    ],
)
def test_private_or_mismatched_output_fails_closed(
    tmp_path: Path,
    mutator,
) -> None:
    case = "provider-temporarily-unavailable"
    revision = "b" * 40
    value = _payload(case, revision)
    mutator(value)

    def fake_run(command, **kwargs):
        return subprocess.CompletedProcess(
            command,
            0,
            stdout=json.dumps(value),
            stderr="private token=secret",
        )

    runner = FabricCodingAvailabilityQualificationRunner(
        safety=_safety(tmp_path),
        environment=_Q7_ENV,
        home=_managed_home(tmp_path),
        runner=fake_run,
    )
    with pytest.raises(
        FabricCodingAvailabilityQualificationError,
        match="output_invalid",
    ):
        runner.run(case, revision)


def test_nonzero_result_is_sanitized(tmp_path: Path) -> None:
    case = "subscription-auth-required"
    revision = "b" * 40

    def fake_run(command, **kwargs):
        return subprocess.CompletedProcess(
            command,
            2,
            stdout="",
            stderr="/private/path token=secret",
        )

    runner = FabricCodingAvailabilityQualificationRunner(
        safety=_safety(tmp_path),
        environment=_Q7_ENV,
        home=_managed_home(tmp_path),
        runner=fake_run,
    )
    with pytest.raises(
        FabricCodingAvailabilityQualificationError,
        match="qualification_failed",
    ) as captured:
        runner.run(case, revision)
    assert "/private/path" not in str(captured.value)
    assert "secret" not in str(captured.value)


def test_missing_private_config_blocks_before_process(tmp_path: Path) -> None:
    values = dict(_Q7_ENV)
    values.pop("RUNNER_FABRIC_CODING_Q7_WORKER_TOKEN")
    called = False

    def fake_run(*args, **kwargs):
        nonlocal called
        called = True
        raise AssertionError("process must not run")

    runner = FabricCodingAvailabilityQualificationRunner(
        safety=_safety(tmp_path),
        environment=values,
        home=_managed_home(tmp_path),
        runner=fake_run,
    )
    with pytest.raises(
        FabricCodingAvailabilityQualificationError,
        match="config_unavailable",
    ):
        runner.run("unsafe-billing-configuration", "b" * 40)
    assert called is False


def test_operator_stop_blocks_before_process(tmp_path: Path) -> None:
    stop = tmp_path / "operator.stop"
    stop.write_text("stop", encoding="utf-8")
    guard = OperatorSafetyGuard(
        stop_file=stop,
        retention=RetentionPolicy(),
        retention_confirmed=True,
    )
    runner = FabricCodingAvailabilityQualificationRunner(
        safety=guard,
        environment=_Q7_ENV,
        home=_managed_home(tmp_path),
        runner=lambda *args, **kwargs: (_ for _ in ()).throw(
            AssertionError("process must not run")
        ),
    )
    with pytest.raises(OperatorStopActive):
        runner.run("unsafe-billing-configuration", "b" * 40)


def test_unmanaged_launcher_fails_closed(tmp_path: Path) -> None:
    home = tmp_path / "home"
    launcher = home / ".local/bin/runner-fabric"
    launcher.parent.mkdir(parents=True)
    launcher.write_text("#!/bin/sh\n", encoding="utf-8")
    launcher.chmod(0o700)

    runner = FabricCodingAvailabilityQualificationRunner(
        safety=_safety(tmp_path),
        environment=_Q7_ENV,
        home=home,
    )
    with pytest.raises(
        FabricCodingAvailabilityQualificationError,
        match="launcher_unmanaged",
    ):
        runner.run("unsafe-billing-configuration", "b" * 40)

def test_managed_launcher_symlink_cycle_fails_closed_without_dispatch(
    tmp_path: Path,
) -> None:
    home = tmp_path / "home"
    launcher = home / ".local/bin/runner-fabric"
    launcher.parent.mkdir(parents=True)
    launcher.symlink_to(launcher)
    calls = []

    runner = FabricCodingAvailabilityQualificationRunner(
        safety=_safety(tmp_path),
        environment=_Q7_ENV,
        home=home,
        runner=lambda *args, **kwargs: calls.append((args, kwargs)),
    )

    assert runner.preflight() == {
        "schemaVersion": "runner-mcp/coding-availability-preflight/v1",
        "state": "wait",
        "reason_code": "fabric_launcher_unqualified",
        "qualification_executed": False,
        "provider_session_checked": False,
        "dispatch_authorized": False,
    }
    with pytest.raises(
        FabricCodingAvailabilityQualificationError,
        match="fabric_coding_availability_qualification_launcher_unmanaged",
    ):
        runner.run("provider-temporarily-unavailable", "a" * 40)
    assert calls == []

def test_managed_slots_symlink_cycle_fails_closed_without_dispatch(
    tmp_path: Path,
) -> None:
    home = tmp_path / "home"
    slots = home / ".local/state/runner-fabric/control-plane-update/slots"
    slots.parent.mkdir(parents=True)
    slots.symlink_to(slots, target_is_directory=True)
    launcher = home / ".local/bin/runner-fabric"
    launcher.parent.mkdir(parents=True)
    launcher.symlink_to(slots / "release" / "runner-fabric")
    calls = []

    runner = FabricCodingAvailabilityQualificationRunner(
        safety=_safety(tmp_path),
        environment=_Q7_ENV,
        home=home,
        runner=lambda *args, **kwargs: calls.append((args, kwargs)),
    )

    assert runner.preflight()["reason_code"] == "fabric_launcher_unqualified"
    with pytest.raises(
        FabricCodingAvailabilityQualificationError,
        match="fabric_coding_availability_qualification_launcher_unmanaged",
    ):
        runner.run("subscription-auth-required", "b" * 40)
    assert calls == []

def test_launcher_outside_managed_slots_refuses_execution(
    tmp_path: Path,
) -> None:
    home = tmp_path / "home"
    slots = home / ".local/state/runner-fabric/control-plane-update/slots"
    slots.mkdir(parents=True)
    outside = tmp_path / "outside-runner-fabric"
    outside.write_text("#!/bin/sh\n", encoding="utf-8")
    outside.chmod(0o700)
    launcher = home / ".local/bin/runner-fabric"
    launcher.parent.mkdir(parents=True)
    launcher.symlink_to(outside)
    calls = []

    runner = FabricCodingAvailabilityQualificationRunner(
        safety=_safety(tmp_path),
        environment=_Q7_ENV,
        home=home,
        runner=lambda *args, **kwargs: calls.append((args, kwargs)),
    )

    assert runner.preflight()["reason_code"] == "fabric_launcher_unqualified"
    with pytest.raises(
        FabricCodingAvailabilityQualificationError,
        match="fabric_coding_availability_qualification_launcher_unmanaged",
    ):
        runner.run("unsafe-billing-configuration", "c" * 40)
    assert calls == []


def _run_is_denied_without_dispatch(home: Path, tmp_path: Path) -> None:
    calls: list[object] = []
    selected = FabricCodingAvailabilityQualificationRunner(
        safety=_safety(tmp_path),
        environment=_Q7_ENV,
        home=home,
        runner=lambda *args, **kwargs: calls.append((args, kwargs)),
    )
    assert selected.preflight()["reason_code"] == "fabric_launcher_unqualified"
    with pytest.raises(
        FabricCodingAvailabilityQualificationError, match="launcher_unmanaged",
    ):
        selected.run("unsafe-billing-configuration", "b" * 40)
    assert calls == []


@pytest.mark.parametrize("kind", ["slots_alias", "revision_alias", "slots_world_writable"])
def test_q7_managed_slot_boundary_never_accepts_redirect(
    tmp_path: Path, kind: str,
) -> None:
    home = _managed_home(tmp_path)
    slots = home / ".local/state/runner-fabric/control-plane-update/slots"
    revision = "a" * 40
    launcher = home / ".local/bin/runner-fabric"
    if kind == "slots_alias":
        actual = slots.with_name("slots-real")
        slots.rename(actual)
        slots.symlink_to(actual, target_is_directory=True)
    elif kind == "revision_alias":
        current = slots / revision
        actual = slots / "source-real"
        current.rename(actual)
        current.symlink_to(actual, target_is_directory=True)
    else:
        slots.chmod(0o777)
    _run_is_denied_without_dispatch(home, tmp_path)
    assert launcher.is_symlink()


@pytest.mark.parametrize("kind", ["world_writable", "directory", "hardlink", "target_symlink"])
def test_q7_managed_target_metadata_denied_before_runner(
    tmp_path: Path, kind: str,
) -> None:
    home = _managed_home(tmp_path)
    target = (
        home / ".local/state/runner-fabric/control-plane-update/slots"
        / ("a" * 40) / "runner-fabric"
    )
    if kind == "world_writable":
        target.chmod(0o777)
    elif kind == "directory":
        target.unlink()
        target.mkdir()
    elif kind == "target_symlink":
        real_target = target.with_name("runner-fabric-real")
        target.rename(real_target)
        target.symlink_to(real_target)
    else:
        duplicate = target.with_name("runner-fabric-backup")
        duplicate.hardlink_to(target)
    _run_is_denied_without_dispatch(home, tmp_path)


def test_q7_launcher_symlink_swap_does_not_change_actual_executable(
    tmp_path: Path,
) -> None:
    """The original shell script is exec'd from a pinned file descriptor.

    This is a disposable local script with synthetic, public output only.
    No provider, network request, model call or managed service is run.
    """
    home = _managed_home(tmp_path)
    launcher = home / ".local/bin/runner-fabric"
    target = (
        home / ".local/state/runner-fabric/control-plane-update/slots"
        / ("a" * 40) / "runner-fabric"
    )
    case, revision = "provider-temporarily-unavailable", "b" * 40
    expected = _payload(case, revision)
    target.write_text(
        "#!/bin/sh\nprintf '%s\\n' '" + json.dumps(expected) + "'\n",
        encoding="utf-8",
    )
    target.chmod(0o700)
    wrong = tmp_path / "outside"
    marker = tmp_path / "wrong-executed"
    wrong.write_text(
        "#!/bin/sh\n" + f"touch '{marker}'\nexit 9\n", encoding="utf-8",
    )
    wrong.chmod(0o700)
    launched: list[object] = []

    def swapped_launcher(command, **kwargs):
        assert command[0].startswith("/proc/self/fd/")
        assert len(kwargs["pass_fds"]) == 1
        fd = kwargs["pass_fds"][0]
        assert os.readlink(command[0]) == str(target)
        assert os.fstat(fd).st_ino == target.stat().st_ino
        launcher.unlink()
        launcher.symlink_to(wrong)
        launched.append(command)
        assert kwargs.pop("check") is False
        return subprocess.run(command, check=False, **kwargs)

    selected = FabricCodingAvailabilityQualificationRunner(
        safety=_safety(tmp_path),
        environment=_Q7_ENV,
        home=home,
        runner=swapped_launcher,
    )
    assert selected.run(case, revision) == expected
    assert len(launched) == 1
    assert not marker.exists()


def test_q7_forced_python_resolve_runtime_error_is_categorically_denied(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    home = _managed_home(tmp_path)
    launcher = home / ".local/bin/runner-fabric"
    ordinary_resolve = Path.resolve

    def broken_resolve(path, *args, **kwargs):
        if path == launcher:
            raise RuntimeError("synthetic symbolic link loop")
        return ordinary_resolve(path, *args, **kwargs)

    monkeypatch.setattr(Path, "resolve", broken_resolve)
    _run_is_denied_without_dispatch(home, tmp_path)



def test_q7_relative_managed_launcher_target_preserves_fixed_interface(
    tmp_path: Path,
) -> None:
    home = _managed_home(tmp_path)
    launcher = home / ".local/bin/runner-fabric"
    target = (
        home / ".local/state/runner-fabric/control-plane-update/slots"
        / ("a" * 40) / "runner-fabric"
    )
    launcher.unlink()
    launcher.symlink_to(os.path.relpath(target, launcher.parent))
    calls = []

    def fake_run(command, **kwargs):
        calls.append(command)
        fd = kwargs["pass_fds"][0]
        assert os.readlink(f"/proc/self/fd/{fd}") == str(target)
        return subprocess.CompletedProcess(
            command, 0,
            stdout=json.dumps(_payload("subscription-auth-required", "b" * 40)),
            stderr="",
        )

    selected = FabricCodingAvailabilityQualificationRunner(
        safety=_safety(tmp_path),
        environment=_Q7_ENV,
        home=home,
        runner=fake_run,
    )
    assert selected.preflight()["reason_code"] == "bounded_q7_preflight_passed"
    assert selected.run("subscription-auth-required", "b" * 40) == _payload(
        "subscription-auth-required", "b" * 40,
    )
    assert len(calls) == 1



def test_q7_target_inodeswap_between_validation_and_open_is_denied(
    tmp_path: Path,
) -> None:
    home = _managed_home(tmp_path)
    target = (
        home / ".local/state/runner-fabric/control-plane-update/slots"
        / ("a" * 40) / "runner-fabric"
    )
    old_target = target.with_name("runner-fabric-preserved")
    calls = []
    selected = FabricCodingAvailabilityQualificationRunner(
        safety=_safety(tmp_path),
        environment=_Q7_ENV,
        home=home,
        runner=lambda *args, **kwargs: calls.append((args, kwargs)),
    )
    real_open = selected._open_pinned_launcher
    swaps = 0

    def replacement(path, metadata):
        nonlocal swaps
        swaps += 1
        assert path == target
        assert metadata.st_ino == target.stat().st_ino
        target.rename(old_target)
        target.write_text("#!/bin/sh\nexit 7\n", encoding="utf-8")
        target.chmod(0o700)
        return real_open(path, metadata)

    selected._open_pinned_launcher = replacement
    with pytest.raises(
        FabricCodingAvailabilityQualificationError, match="launcher_unmanaged",
    ):
        selected.run("unsafe-billing-configuration", "b" * 40)
    assert swaps == 1
    assert old_target.exists()
    assert calls == []

