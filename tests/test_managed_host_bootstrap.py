from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

# scripts/ is not an installed Python package in wheel-based CI.
_spec = importlib.util.spec_from_file_location(
    "managed_host_bootstrap_test_module",
    Path(__file__).resolve().parents[1] / "scripts" / "managed_host_bootstrap.py",
)
assert _spec is not None and _spec.loader is not None
bootstrap = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = bootstrap
_spec.loader.exec_module(bootstrap)
_REAL_PREFLIGHT = bootstrap._preflight_real_venv_pip


@pytest.fixture(autouse=True)
def _synthetic_stage_never_probes_host_python(monkeypatch: pytest.MonkeyPatch) -> None:
    # Unit tests never depend on machine-specific Python distro packaging.
    monkeypatch.setattr(bootstrap, "_preflight_real_venv_pip", lambda: None)


def _git(source: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(source), *args], check=True,
        capture_output=True, text=True,
    )
    return result.stdout.strip()


@pytest.fixture
def source(tmp_path: Path) -> tuple[Path, str, str]:
    root = tmp_path / "trusted-source"
    root.mkdir()
    _git(root, "init", "-q")
    installer = root / "install.sh"
    installer.write_text("#!/usr/bin/env bash\nexit 0\n", encoding="utf-8")
    (root / "pyproject.toml").write_text("[project]\nname='aifordable-runner-mcp'\n", encoding="utf-8")
    _git(root, "add", ".")
    _git(root, "-c", "user.email=test@example.invalid", "-c", "user.name=Test", "commit", "-qm", "snapshot")
    _git(root, "remote", "add", "origin", "https://github.com/Blacksp1d3r/runner-mcp.git")
    return (
        root, _git(root, "rev-parse", "HEAD"),
        hashlib.sha256(installer.read_bytes()).hexdigest(),
    )


@pytest.fixture
def manifest(tmp_path: Path, source: tuple[Path, str, str]) -> Path:
    _, commit, installer_digest = source
    target = tmp_path / "private-manifest.json"
    target.write_text(
        json.dumps({
            "schema_version": "runner-mcp/local-host-bootstrap/v1",
            "asset_id": "AF-HOST-0000",
            "runner_subject": "runner:example-host",
            "machine_id_sha256": "a" * 64,
            "source_commit": commit,
            "installer_sha256": installer_digest,
        }),
        encoding="utf-8",
    )
    target.chmod(0o600)
    return target


def _plan(
    manifest: Path, source: tuple[Path, str, str], tmp_path: Path,
    *,
    digest: str = "a" * 64,
) -> bootstrap.LocalStagePlan:
    return bootstrap.plan_local_stage(
        manifest, source[0], home=tmp_path / "home", machine_digest=digest,
    )


def test_local_plan_does_not_create_any_file(
    manifest: Path, source: tuple[Path, str, str], tmp_path: Path,
) -> None:
    home = tmp_path / "home"
    result = _plan(manifest, source, tmp_path)
    assert len(result.digest) == 64
    assert result.source_commit == source[1]
    assert result.asset_id == "AF-HOST-0000"
    assert not home.exists()
    assert result.public_dict()["service_activation"] is False
    assert result.public_dict()["original_client_ack"] is False


@pytest.mark.parametrize("asset_id", ["AF-HOST-0000", "AF-VM-0004"])
def test_registered_host_or_vm_plan_is_non_serving(
    asset_id: str, manifest: Path, source: tuple[Path, str, str], tmp_path: Path,
) -> None:
    payload = json.loads(manifest.read_text())
    payload["asset_id"] = asset_id
    manifest.write_text(json.dumps(payload), encoding="utf-8")
    plan = _plan(manifest, source, tmp_path)
    assert plan.asset_id == asset_id
    assert plan.public_dict()["asset_id"] == asset_id
    assert plan.public_dict()["service_activation"] is False
    assert plan.public_dict()["relay_enrollment"] is False
    assert not (tmp_path / "home").exists()


@pytest.mark.parametrize(("field", "value", "reason"), [
    ("asset_id", "AF-HOST-xyz", "manifest_field_invalid"),
    ("asset_id", "AF-VM-xyz", "manifest_field_invalid"),
    ("asset_id", "AF-CTR-0004", "manifest_field_invalid"),
    ("asset_id", "AF-SVC-0004", "manifest_field_invalid"),
    ("asset_id", "AF-VM-00004", "manifest_field_invalid"),
    ("runner_subject", "runner:../../wrong", "manifest_field_invalid"),
    ("source_commit", "A" * 40, "manifest_field_invalid"),
    ("installer_sha256", "a" * 63, "manifest_field_invalid"),
    ("machine_id_sha256", "A" * 64, "manifest_field_invalid"),
])
def test_rejects_malformed_private_authority_manifest(
    manifest: Path, source: tuple[Path, str, str], tmp_path: Path,
    field: str, value: str, reason: str,
) -> None:
    raw = json.loads(manifest.read_text())
    raw[field] = value
    manifest.write_text(json.dumps(raw))
    with pytest.raises(bootstrap.LocalBootstrapError, match=reason):
        _plan(manifest, source, tmp_path)


@pytest.fixture
def offline_wheelhouse(tmp_path: Path) -> Path:
    wheelhouse = tmp_path / "private-wheels"
    wheelhouse.mkdir(mode=0o700)
    (wheelhouse / "example-1.0-py3-none-any.whl").write_bytes(b"synthetic-wheel-bytes")
    (wheelhouse / "example-1.0-py3-none-any.whl").chmod(0o600)
    return wheelhouse


def test_offline_wheelhouse_plan_binds_exact_bytes_and_remains_readonly(
    manifest: Path, source: tuple[Path, str, str], tmp_path: Path,
    offline_wheelhouse: Path,
) -> None:
    online_plan = _plan(manifest, source, tmp_path)
    offline_plan = bootstrap.plan_local_stage(
        manifest, source[0], home=tmp_path / "home", machine_digest="a" * 64,
        wheelhouse=offline_wheelhouse,
    )
    assert online_plan.digest != offline_plan.digest
    assert offline_plan.asset_id == "AF-HOST-0000"
    assert not (tmp_path / "home").exists()

    wheel = offline_wheelhouse / "example-1.0-py3-none-any.whl"
    wheel.write_bytes(b"different-wheel-bytes")
    changed_plan = bootstrap.plan_local_stage(
        manifest, source[0], home=tmp_path / "home", machine_digest="a" * 64,
        wheelhouse=offline_wheelhouse,
    )
    assert changed_plan.digest != offline_plan.digest
    with pytest.raises(bootstrap.LocalBootstrapError, match="plan_confirmation_mismatch"):
        bootstrap.stage_local_runner_mcp(
            manifest, source[0], home=tmp_path / "home",
            machine_digest="a" * 64, wheelhouse=offline_wheelhouse,
            accept_digest=offline_plan.digest,
        )
    assert not (tmp_path / "home").exists()


@pytest.mark.parametrize("problem", [
    "directory_public", "wheel_public", "wheel_symlink",
    "extra_file", "empty_directory", "relative_path",
])
def test_offline_wheelhouse_rejects_unsafe_or_ambiguous_custody(
    problem: str, manifest: Path, source: tuple[Path, str, str],
    tmp_path: Path, offline_wheelhouse: Path,
) -> None:
    wheel = offline_wheelhouse / "example-1.0-py3-none-any.whl"
    selected = offline_wheelhouse
    if problem == "directory_public":
        selected.chmod(0o755)
    elif problem == "wheel_public":
        wheel.chmod(0o644)
    elif problem == "wheel_symlink":
        wheel.unlink()
        wheel.symlink_to(manifest)
    elif problem == "extra_file":
        (selected / "notes.txt").write_text("not a wheel")
    elif problem == "empty_directory":
        wheel.unlink()
    elif problem == "relative_path":
        selected = Path("relative-wheels")

    with pytest.raises(bootstrap.LocalBootstrapError, match="offline_wheelhouse_"):
        bootstrap.plan_local_stage(
            manifest, source[0], home=tmp_path / "home",
            machine_digest="a" * 64, wheelhouse=selected,
        )
    assert not (tmp_path / "home").exists()


def test_offline_stage_uses_only_pinned_local_wheels_without_service_activation(
    manifest: Path, source: tuple[Path, str, str], tmp_path: Path,
    offline_wheelhouse: Path,
) -> None:
    home = tmp_path / "home"
    plan = bootstrap.plan_local_stage(
        manifest, source[0], home=home, machine_digest="a" * 64,
        wheelhouse=offline_wheelhouse,
    )
    observed: list[list[str]] = []

    def fake_runner(args, **kw):
        observed.append(args)
        env = kw["env"]
        assert env["PIP_NO_INDEX"] == "1"
        assert env["PIP_FIND_LINKS"] == str(offline_wheelhouse)
        assert env["PIP_CONFIG_FILE"] == "/dev/null"
        assert env["PIP_NO_CACHE_DIR"] == "1"
        assert "GITHUB_TOKEN" not in env
        assert "RUNNER_FABRIC_RELAY_CREDENTIAL" not in env
        assert kw["stdin"] is subprocess.DEVNULL
        if args[0] == "/usr/bin/bash":
            bin_root = plan.stage_root / "runtime" / "venv" / "bin"
            bin_root.mkdir(parents=True)
            (bin_root / "runner-mcp").write_text("synthetic")
            (bin_root / "runner-mcp").chmod(0o700)
            (bin_root / "python").write_text("synthetic")
            (plan.stage_root / "bin" / "runner-mcp").symlink_to(
                bin_root / "runner-mcp"
            )
        return subprocess.CompletedProcess(args, 0)

    receipt = bootstrap.stage_local_runner_mcp(
        manifest, source[0], accept_digest=plan.digest,
        home=home, machine_digest="a" * 64,
        wheelhouse=offline_wheelhouse, runner=fake_runner,
    )
    assert len(observed) == 3
    assert receipt["stage_complete"] is True
    assert receipt["service_activation"] is False
    assert receipt["relay_enrollment"] is False
    assert receipt["original_client_ack"] is False


def test_offline_wheel_mutation_during_install_does_not_issue_success(
    manifest: Path, source: tuple[Path, str, str], tmp_path: Path,
    offline_wheelhouse: Path,
) -> None:
    home = tmp_path / "home"
    plan = bootstrap.plan_local_stage(
        manifest, source[0], home=home, machine_digest="a" * 64,
        wheelhouse=offline_wheelhouse,
    )

    def fake_runner(args, **kw):
        if args[0] == "/usr/bin/bash":
            bin_root = plan.stage_root / "runtime" / "venv" / "bin"
            bin_root.mkdir(parents=True)
            (bin_root / "runner-mcp").write_text("synthetic")
            (bin_root / "runner-mcp").chmod(0o700)
            (bin_root / "python").write_text("synthetic")
            (plan.stage_root / "bin" / "runner-mcp").symlink_to(
                bin_root / "runner-mcp"
            )
            (offline_wheelhouse / "example-1.0-py3-none-any.whl").write_bytes(
                b"changed-after-plan"
            )
        return subprocess.CompletedProcess(args, 0)

    with pytest.raises(bootstrap.LocalBootstrapError, match="offline_wheelhouse_changed"):
        bootstrap.stage_local_runner_mcp(
            manifest, source[0], accept_digest=plan.digest,
            home=home, machine_digest="a" * 64,
            wheelhouse=offline_wheelhouse, runner=fake_runner,
        )
    assert not (plan.stage_root / "stage-result.json").exists()


def test_wrong_host_rejected_before_any_stage(
    manifest: Path, source: tuple[Path, str, str], tmp_path: Path,
) -> None:
    with pytest.raises(bootstrap.LocalBootstrapError, match="wrong_physical_host"):
        _plan(manifest, source, tmp_path, digest="b" * 64)
    assert not (tmp_path / "home").exists()


def test_source_tampering_and_dirty_checkout_fail_closed(
    manifest: Path, source: tuple[Path, str, str], tmp_path: Path,
) -> None:
    source[0].joinpath("install.sh").write_text("#!/bin/sh\nexit 1\n")
    with pytest.raises(bootstrap.LocalBootstrapError, match="installer_digest_mismatch"):
        _plan(manifest, source, tmp_path)
    _git(source[0], "checkout", "--", "install.sh")
    source[0].joinpath("injected").write_text("untracked")
    with pytest.raises(bootstrap.LocalBootstrapError, match="source_dirty"):
        _plan(manifest, source, tmp_path)


def test_wrong_repository_and_revision_rejected(
    manifest: Path, source: tuple[Path, str, str], tmp_path: Path,
) -> None:
    _git(source[0], "remote", "set-url", "origin", "https://example.invalid/evil.git")
    with pytest.raises(bootstrap.LocalBootstrapError, match="source_origin_unapproved"):
        _plan(manifest, source, tmp_path)
    _git(source[0], "remote", "set-url", "origin", "https://github.com/Blacksp1d3r/runner-mcp.git")
    payload = json.loads(manifest.read_text())
    payload["source_commit"] = "f" * 40
    manifest.write_text(json.dumps(payload))
    with pytest.raises(bootstrap.LocalBootstrapError, match="source_revision_mismatch"):
        _plan(manifest, source, tmp_path)


def test_manifest_permissions_and_symlink_refused(
    manifest: Path, source: tuple[Path, str, str], tmp_path: Path,
) -> None:
    manifest.chmod(0o644)
    with pytest.raises(bootstrap.LocalBootstrapError, match="manifest_custody_invalid"):
        _plan(manifest, source, tmp_path)
    manifest.chmod(0o600)
    shortcut = tmp_path / "shortcut.json"
    shortcut.symlink_to(manifest)
    with pytest.raises(bootstrap.LocalBootstrapError, match="symlink_path_denied"):
        _plan(shortcut, source, tmp_path)


def test_stage_requires_exact_plan_confirmation_before_mutation(
    manifest: Path, source: tuple[Path, str, str], tmp_path: Path,
) -> None:
    home = tmp_path / "home"
    for value in ("", "f" * 64):
        with pytest.raises(bootstrap.LocalBootstrapError, match="confirmation"):
            bootstrap.stage_local_runner_mcp(
                manifest, source[0], accept_digest=value,
                home=home, machine_digest="a" * 64,
            )
    assert not home.exists()


@pytest.mark.parametrize("asset_id", ["AF-HOST-0000", "AF-VM-0004"])
@pytest.mark.parametrize("onboarding_mode", ["legacy", "missing", "timeout", "override"])
def test_stage_reuses_existing_installer_and_remains_unactivated(
    asset_id: str, manifest: Path, source: tuple[Path, str, str], tmp_path: Path,
    onboarding_mode: str, monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("RUNNER_MCP_CONFIG_DIR", raising=False)
    with_onboarding_status = onboarding_mode != "legacy"
    if onboarding_mode == "override":
        monkeypatch.setenv("RUNNER_MCP_CONFIG_DIR", "/PRIVATE/explicit-config")
    payload = json.loads(manifest.read_text())
    payload["asset_id"] = asset_id
    manifest.write_text(json.dumps(payload), encoding="utf-8")
    home = tmp_path / "home"
    expected = _plan(manifest, source, tmp_path)
    observed_commands: list[list[str]] = []

    def fake_runner(args, **kw):
        observed_commands.append(args)
        assert kw["check"] is False
        assert kw["stdin"] is subprocess.DEVNULL
        if args[-2:] == ["agent-bus", "status"]:
            assert with_onboarding_status
            assert args == [
                str(expected.stage_root / "runtime" / "venv" / "bin" / "runner-mcp"),
                "--config-dir", str(home / ".config" / "runner-mcp"),
                "agent-bus", "status",
            ]
            assert kw["stdout"] is subprocess.PIPE
            assert kw["stderr"] is subprocess.DEVNULL
            assert kw["env"]["HOME"] == str(home)
            assert (expected.stage_root / "stage-result.json").is_file()
            assert onboarding_mode != "override"
            if onboarding_mode == "timeout":
                raise subprocess.TimeoutExpired("status", 15)
            return subprocess.CompletedProcess(
                args, 0, stdout=(
                    b"base_config_not_initialized\n"
                    b"Next: run runner-mcp setup locally with an approved real project.\n"
                ),
            )
        assert kw["stdout"] is subprocess.DEVNULL
        assert kw["stderr"] is subprocess.DEVNULL
        assert kw["env"]["PATH"] == "/usr/bin:/bin"
        assert "RUNNER_FABRIC_RELAY_CREDENTIAL" not in kw["env"]
        assert "RUNNER_MCP_AIFORDABLE_RELAY_CREDENTIAL" not in kw["env"]
        assert "GITHUB_TOKEN" not in kw["env"]
        if args[0] == "/usr/bin/bash":
            runtime = expected.stage_root / "runtime" / "venv" / "bin"
            runtime.mkdir(parents=True)
            (runtime / "runner-mcp").write_text("dummy")
            (runtime / "runner-mcp").chmod(0o700)
            (runtime / "python").write_text("dummy")
            (expected.stage_root / "bin" / "runner-mcp").symlink_to(
                runtime / "runner-mcp"
            )
        return subprocess.CompletedProcess(args, 0)

    result = bootstrap.stage_local_runner_mcp(
        manifest, source[0], accept_digest=expected.digest,
        home=home, machine_digest="a" * 64, runner=fake_runner,
        with_onboarding_status=with_onboarding_status,
    )

    assert len(observed_commands) == (4 if onboarding_mode in {"missing", "timeout"} else 3)
    if with_onboarding_status:
        assert result["schema_version"] == "runner-mcp/local-host-stage-closeout/v1"
        advisory = result["onboarding"]
        if onboarding_mode == "missing":
            assert advisory["base_config"] == "NOT_INITIALIZED"
            assert advisory["next_action"] == "OWNER_LOCAL_SETUP_WITH_APPROVED_REAL_PROJECT"
        else:
            assert advisory["base_config"] == "UNKNOWN"
            assert advisory["next_action"] == "REVIEW_EXISTING_CONFIGURATION"
        assert "/PRIVATE/explicit-config" not in json.dumps(advisory)
        assert advisory["operator_uid"] == bootstrap.os.geteuid()
        assert advisory["stage_source_commit"] == source[1]
        assert advisory["setup_performed"] is False
        assert advisory["activation_authorized"] is False
        assert advisory["original_client_ack"] is False
        assert not (home / ".config").exists()
        result = result["stage_result"]
    assert observed_commands[0] == ["/usr/bin/bash", str(expected.stage_root / "build-source" / "install.sh")]
    assert observed_commands[0][-1] != str(source[0] / "install.sh")
    assert not _git(source[0], "status", "--porcelain", "--untracked-files=all", "--ignored=matching")
    assert result["stage_complete"] is True
    assert result["service_activation"] is False
    assert result["relay_enrollment"] is False
    assert result["original_client_ack"] is False
    marker = expected.stage_root / "stage-result.json"
    assert json.loads(marker.read_text()) == result
    assert marker.read_bytes() == json.dumps(result, sort_keys=True).encode() + b"\n"
    assert marker.stat().st_mode & 0o777 == 0o600
    with pytest.raises(bootstrap.LocalBootstrapError, match="stage_already_present"):
        _plan(manifest, source, tmp_path)




def test_pinned_build_copy_contains_setuptools_output_without_dirtying_source(
    manifest: Path, source: tuple[Path, str, str], tmp_path: Path,
) -> None:
    plan = _plan(manifest, source, tmp_path)
    build_source = plan.stage_root / "build-source"

    def build_runner(args, **kw):
        if args[0] == "/usr/bin/bash":
            assert Path(args[1]) == build_source / "install.sh"
            assert Path(kw["cwd"]) == build_source
            (build_source / "build").mkdir()
            egg = build_source / "src" / "aifordable_runner_mcp.egg-info"
            egg.mkdir(parents=True)
            (egg / "PKG-INFO").write_text("generated during setuptools build")
            venv = plan.stage_root / "runtime" / "venv" / "bin"
            venv.mkdir(parents=True)
            (venv / "runner-mcp").write_text("mock CLI")
            (venv / "runner-mcp").chmod(0o700)
            (venv / "python").write_text("mock Python")
            (plan.stage_root / "bin" / "runner-mcp").symlink_to(
                venv / "runner-mcp"
            )
        return subprocess.CompletedProcess(args, 0)

    result = bootstrap.stage_local_runner_mcp(
        manifest, source[0], accept_digest=plan.digest,
        home=tmp_path / "home", machine_digest="a" * 64,
        runner=build_runner,
    )
    assert result["stage_complete"] is True
    assert (build_source / "build").is_dir()
    assert (build_source / "src/aifordable_runner_mcp.egg-info").is_dir()
    assert not (source[0] / "build").exists()
    assert not (source[0] / "src/aifordable_runner_mcp.egg-info").exists()
    assert not _git(
        source[0], "status", "--porcelain", "--untracked-files=all", "--ignored=matching",
    )


def test_pinned_build_source_rejects_tracked_symlink_before_installer(
    manifest: Path, source: tuple[Path, str, str], tmp_path: Path,
) -> None:
    link = source[0] / "link-to-installer"
    link.symlink_to("install.sh")
    _git(source[0], "add", "link-to-installer")
    _git(
        source[0], "-c", "user.email=test@example.invalid",
        "-c", "user.name=Test", "commit", "-qm", "symlink fixture",
    )
    payload = json.loads(manifest.read_text())
    payload["source_commit"] = _git(source[0], "rev-parse", "HEAD")
    manifest.write_text(json.dumps(payload), encoding="utf-8")
    plan = _plan(manifest, (source[0], payload["source_commit"], source[2]), tmp_path)

    def never_run_installer(*_args, **_kwargs):
        raise AssertionError("installer must not execute from a symlink source")

    with pytest.raises(bootstrap.LocalBootstrapError, match="stage_source_archive_unsafe"):
        bootstrap.stage_local_runner_mcp(
            manifest, source[0], accept_digest=plan.digest,
            home=tmp_path / "home", machine_digest="a" * 64,
            runner=never_run_installer,
        )
    assert plan.stage_root.is_dir()
    assert not (plan.stage_root / "stage-result.json").exists()

def test_failed_installer_keeps_stage_without_faking_success(
    manifest: Path, source: tuple[Path, str, str], tmp_path: Path,
) -> None:
    expected = _plan(manifest, source, tmp_path)

    def failed_runner(args, **kw):
        return subprocess.CompletedProcess(args, 1)

    with pytest.raises(bootstrap.LocalBootstrapError, match="existing_installer_failed"):
        bootstrap.stage_local_runner_mcp(
            manifest, source[0], accept_digest=expected.digest,
            home=tmp_path / "home", machine_digest="a" * 64,
            runner=failed_runner,
        )
    assert expected.stage_root.is_dir()
    assert not (expected.stage_root / "stage-result.json").exists()
    with pytest.raises(bootstrap.LocalBootstrapError, match="stage_already_present"):
        _plan(manifest, source, tmp_path)


def test_root_operator_is_denied_before_host_or_git(
    manifest: Path, source: tuple[Path, str, str], tmp_path: Path,
    monkeypatch,
) -> None:
    monkeypatch.setattr(bootstrap.os, "geteuid", lambda: 0)
    with pytest.raises(bootstrap.LocalBootstrapError, match="root_operator_denied"):
        _plan(manifest, source, tmp_path)


def test_manifest_changed_during_install_never_marks_stage_ready(
    manifest: Path, source: tuple[Path, str, str], tmp_path: Path,
) -> None:
    plan = _plan(manifest, source, tmp_path)

    def changing_runner(args, **kw):
        if args[0] == "/usr/bin/bash":
            root = plan.stage_root / "runtime" / "venv" / "bin"
            root.mkdir(parents=True)
            (root / "runner-mcp").write_text("dummy")
            (root / "runner-mcp").chmod(0o700)
            (root / "python").write_text("dummy")
            (plan.stage_root / "bin" / "runner-mcp").symlink_to(root / "runner-mcp")
            data = json.loads(manifest.read_text())
            data["runner_subject"] = "runner:unexpected"
            manifest.write_text(json.dumps(data))
        return subprocess.CompletedProcess(args, 0)

    with pytest.raises(bootstrap.LocalBootstrapError, match="manifest_changed_during_stage"):
        bootstrap.stage_local_runner_mcp(
            manifest, source[0], accept_digest=plan.digest,
            home=tmp_path / "home", machine_digest="a" * 64, runner=changing_runner,
        )
    assert not (plan.stage_root / "stage-result.json").exists()


def _failed_stage_root(
    manifest: Path, source: tuple[Path, str, str], tmp_path: Path,
) -> Path:
    root = _plan(manifest, source, tmp_path).stage_root
    root.mkdir(parents=True, mode=0o700)
    root.chmod(0o700)
    return root


def test_failed_stage_diagnosis_is_readonly_and_never_executes_venv(
    manifest: Path, source: tuple[Path, str, str], tmp_path: Path,
    monkeypatch,
) -> None:
    root = _failed_stage_root(manifest, source, tmp_path)
    bin_dir = root / "runtime" / "venv" / "bin"
    bin_dir.mkdir(parents=True)
    (bin_dir / "python").symlink_to("/usr/bin/python3")
    before = sorted(str(path.relative_to(root)) for path in root.rglob("*"))

    def deny_subprocess(*args, **kwargs):
        raise AssertionError("diagnosis must never run untrusted staged code")

    monkeypatch.setattr(bootstrap.subprocess, "run", deny_subprocess)
    result = bootstrap.diagnose_failed_stage(
        manifest, home=tmp_path / "home", machine_digest="a" * 64,
    )
    assert result == {
        "schema_version": "runner-mcp/local-stage-diagnosis/v1",
        "state": "failed_or_incomplete",
        "source_commit": source[1],
        "venv_python_kind": "symlink",
        "venv_pip_file_kind": "absent",
        "runner_cli_kind": "absent",
        "launcher_kind": "absent",
        "stage_marker_kind": "absent",
        "installer_error_cause": "undetermined",
        "diagnostic_method": "filesystem_metadata_only",
        "mutation_authorized": False,
        "service_activation_verified": False,
        "relay_enrollment_verified": False,
        "original_client_ack_verified": False,
    }
    assert sorted(str(path.relative_to(root)) for path in root.rglob("*")) == before
    assert "machine_id_sha256" not in result
    assert "installer_sha256" not in result
    assert "stage_root" not in result


def test_marker_or_pip_file_alone_does_not_authorize_stage(
    manifest: Path, source: tuple[Path, str, str], tmp_path: Path,
) -> None:
    root = _failed_stage_root(manifest, source, tmp_path)
    pip_dir = (
        root / "runtime" / "venv" / "lib"
        / f"python{sys.version_info.major}.{sys.version_info.minor}"
        / "site-packages" / "pip"
    )
    pip_dir.mkdir(parents=True)
    (pip_dir / "__init__.py").write_text("contents are not executed")
    (root / "stage-result.json").write_text('{"stage_complete":true}')
    actual = bootstrap.diagnose_failed_stage(
        manifest, home=tmp_path / "home", machine_digest="a" * 64,
    )
    assert actual["venv_pip_file_kind"] == "regular"
    assert actual["state"] == "marker_present_unverified"
    assert actual["service_activation_verified"] is False
    assert actual["original_client_ack_verified"] is False
    with pytest.raises(bootstrap.LocalBootstrapError, match="stage_already_present"):
        _plan(manifest, source, tmp_path)


def test_diagnosis_wrong_host_root_and_absent_stage_denied(
    manifest: Path, source: tuple[Path, str, str], tmp_path: Path,
    monkeypatch,
) -> None:
    home = tmp_path / "home"
    with pytest.raises(bootstrap.LocalBootstrapError, match="wrong_physical_host"):
        bootstrap.diagnose_failed_stage(
            manifest, home=home, machine_digest="b" * 64,
        )
    with pytest.raises(bootstrap.LocalBootstrapError, match="failed_stage_not_found"):
        bootstrap.diagnose_failed_stage(
            manifest, home=home, machine_digest="a" * 64,
        )
    monkeypatch.setattr(bootstrap.os, "geteuid", lambda: 0)
    with pytest.raises(bootstrap.LocalBootstrapError, match="root_operator_denied"):
        bootstrap.diagnose_failed_stage(
            manifest, home=home, machine_digest="a" * 64,
        )


def test_diagnosis_refuses_symlinked_or_unsafe_partial_stage(
    manifest: Path, source: tuple[Path, str, str], tmp_path: Path,
) -> None:
    root = _plan(manifest, source, tmp_path).stage_root
    victim = tmp_path / "victim"
    victim.mkdir()
    root.parent.mkdir(parents=True)
    root.symlink_to(victim, target_is_directory=True)
    with pytest.raises(bootstrap.LocalBootstrapError, match="symlink_path_denied"):
        bootstrap.diagnose_failed_stage(
            manifest, home=tmp_path / "home", machine_digest="a" * 64,
        )
    root.unlink()
    root.mkdir(mode=0o700)
    (root / "runtime").symlink_to(victim, target_is_directory=True)
    with pytest.raises(bootstrap.LocalBootstrapError, match="stage_layout_unsafe"):
        bootstrap.diagnose_failed_stage(
            manifest, home=tmp_path / "home", machine_digest="a" * 64,
        )
    assert not list(victim.iterdir())


def test_diagnosis_denies_insecure_stage_custody(
    manifest: Path, source: tuple[Path, str, str], tmp_path: Path,
) -> None:
    root = _failed_stage_root(manifest, source, tmp_path)
    root.chmod(0o755)
    with pytest.raises(bootstrap.LocalBootstrapError, match="stage_custody_invalid"):
        bootstrap.diagnose_failed_stage(
            manifest, home=tmp_path / "home", machine_digest="a" * 64,
        )



def test_real_venv_preflight_accepts_only_installed_pip(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    invoked: list[list[str]] = []

    def fake_run(args, **_kwargs):
        invoked.append(args)
        if args[:3] == ["/usr/bin/python3", "-m", "venv"]:
            return subprocess.CompletedProcess(args, 0)
        return subprocess.CompletedProcess(args, 0, stdout=b"pip 24.0 from sandbox (python 3.12)")

    monkeypatch.setattr(bootstrap.subprocess, "run", fake_run)
    _REAL_PREFLIGHT()
    assert len(invoked) == 2
    assert invoked[0][:3] == ["/usr/bin/python3", "-m", "venv"]
    assert invoked[1][-4:] == ["-m", "pip", "--version"] or (
        invoked[1][-4:] == ["-B", "-m", "pip", "--version"]
    )


@pytest.mark.parametrize(("venv_rc", "pip_rc", "pip_text", "expected"), [
    (1, 0, b"pip 24.0 from path", "venv_creation_unavailable"),
    (0, 1, b"", "venv_pip_unavailable"),
    (0, 0, b"", "venv_pip_unverified"),
    (0, 0, b"pip 23.1.0 from path", "venv_pip_too_old"),
])
def test_real_venv_preflight_fails_closed_before_any_stage(
    monkeypatch: pytest.MonkeyPatch,
    venv_rc: int, pip_rc: int, pip_text: bytes, expected: str,
) -> None:
    calls = 0

    def fake_run(args, **_kwargs):
        nonlocal calls
        calls += 1
        if args[:3] == ["/usr/bin/python3", "-m", "venv"]:
            return subprocess.CompletedProcess(args, venv_rc)
        return subprocess.CompletedProcess(args, pip_rc, stdout=pip_text)

    monkeypatch.setattr(bootstrap.subprocess, "run", fake_run)
    with pytest.raises(bootstrap.LocalBootstrapError, match=expected):
        _REAL_PREFLIGHT()
    assert calls == (1 if venv_rc else 2)


def test_vanished_venv_prerequisite_does_not_create_stage(
    manifest: Path, source: tuple[Path, str, str], tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    home = tmp_path / "home"
    expected = _plan(manifest, source, tmp_path)

    def missing_venv() -> None:
        raise bootstrap.LocalBootstrapError("venv_creation_unavailable")

    monkeypatch.setattr(bootstrap, "_preflight_real_venv_pip", missing_venv)
    with pytest.raises(bootstrap.LocalBootstrapError, match="venv_creation_unavailable"):
        bootstrap.stage_local_runner_mcp(
            manifest, source[0], accept_digest=expected.digest,
            home=home, machine_digest="a" * 64,
        )
    assert not expected.stage_root.exists()


@pytest.mark.parametrize(
    ("code", "output", "base", "relay"),
    [
        (0, b"not configured\n", "INITIALIZED", "NOT_CONFIGURED"),
        (0, b"configured\n", "INITIALIZED", "CONFIGURED"),
        (2, b"base_config_not_initialized\n", "UNKNOWN", "UNKNOWN"),
        (0, b"base_config_not_initialized\n", "UNKNOWN", "UNKNOWN"),
        (0, b"private synthetic credential", "UNKNOWN", "UNKNOWN"),
        (0, None, "UNKNOWN", "UNKNOWN"),
    ],
)
def test_stage_onboarding_advisory_accepts_only_known_readonly_output(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, code, output, base, relay,
) -> None:
    monkeypatch.delenv("RUNNER_MCP_CONFIG_DIR", raising=False)
    seen = []

    def observe(args, **kwargs):
        seen.append(args)
        assert kwargs["stdin"] is subprocess.DEVNULL
        assert kwargs["stdout"] is subprocess.PIPE
        assert kwargs["stderr"] is subprocess.DEVNULL
        assert kwargs["timeout"] == 15
        return subprocess.CompletedProcess(args, code, stdout=output)

    result = bootstrap._stage_onboarding_advisory(
        tmp_path / "stage" / "runner-mcp", home=tmp_path,
        environment={"PATH": "/usr/bin:/bin"}, source_commit="a" * 40,
        runner=observe,
    )
    assert len(seen) == 1 and seen[0][-2:] == ["agent-bus", "status"]
    assert result["base_config"] == base
    assert result["relay_configuration"] == relay
    assert result["next_action"] == "REVIEW_EXISTING_CONFIGURATION"
    assert result["activation_authorized"] is False
    assert result["setup_performed"] is False
    assert "private synthetic credential" not in json.dumps(result)
    assert list(tmp_path.iterdir()) == []


def test_stage_onboarding_does_not_inspect_explicit_config_override(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("RUNNER_MCP_CONFIG_DIR", "/PRIVATE/explicit-config")

    def never_probe(*_args, **_kwargs):
        raise AssertionError("explicit configuration must not be inspected")

    result = bootstrap._stage_onboarding_advisory(
        tmp_path / "stage" / "runner-mcp", home=tmp_path,
        environment={"PATH": "/usr/bin:/bin"}, source_commit="a" * 40,
        runner=never_probe,
    )
    assert result["base_config"] == "UNKNOWN"
    assert result["base_config_scope"] == "explicit_override_not_inspected"
    assert result["next_action"] == "REVIEW_EXISTING_CONFIGURATION"
    assert "/PRIVATE/explicit-config" not in json.dumps(result)
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize("error", [OSError("private detail"), subprocess.TimeoutExpired("probe", 15)])
def test_stage_onboarding_probe_error_is_advisory_only(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, error,
) -> None:
    monkeypatch.delenv("RUNNER_MCP_CONFIG_DIR", raising=False)

    def unavailable(*_args, **_kwargs):
        raise error

    result = bootstrap._stage_onboarding_advisory(
        tmp_path / "stage" / "runner-mcp", home=tmp_path,
        environment={}, source_commit="a" * 40, runner=unavailable,
    )
    assert result["base_config"] == "UNKNOWN"
    assert result["next_action"] == "REVIEW_EXISTING_CONFIGURATION"
    assert result["activation_authorized"] is False
    assert "private detail" not in json.dumps(result)

@pytest.mark.parametrize("case", ["absent", "empty_private", "unsafe_mode", "partial", "symlink"])
def test_stage_onboarding_matches_actual_cli_output(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys, case: str,
) -> None:
    """Exercise the real strict reader, not just duplicated canned text."""
    from runner_mcp.cli import main

    monkeypatch.delenv("RUNNER_MCP_CONFIG_DIR", raising=False)
    home = tmp_path / "owner-home"
    config = home / ".config" / "runner-mcp"
    if case == "symlink":
        config.parent.mkdir(parents=True)
        config.symlink_to(tmp_path / "missing")
    elif case != "absent":
        config.mkdir(parents=True, mode=0o700)
        if case == "unsafe_mode":
            config.chmod(0o755)
        elif case == "partial":
            env = config / "runner-mcp.env"
            env.write_text("EMPTY=1\n", encoding="utf-8")
            env.chmod(0o600)
    before = sorted((p, p.lstat().st_mode, p.lstat().st_size) for p in tmp_path.rglob("*"))
    missing = case in {"absent", "empty_private"}
    rc = main(["--config-dir", str(config), "agent-bus", "status"])
    actual = capsys.readouterr()
    assert rc == (0 if missing else 2)
    if missing:
        assert actual.err == ""
    else:
        assert actual.out == ""

    def observed_cli(args, **_kwargs):
        assert args[1:] == ["--config-dir", str(config), "agent-bus", "status"]
        return subprocess.CompletedProcess(args, rc, stdout=actual.out.encode())

    result = bootstrap._stage_onboarding_advisory(
        tmp_path / "stage" / "runner-mcp", home=home,
        environment={}, source_commit="a" * 40, runner=observed_cli,
    )
    assert result["base_config"] == ("NOT_INITIALIZED" if missing else "UNKNOWN")
    assert result["next_action"] == (
        "OWNER_LOCAL_SETUP_WITH_APPROVED_REAL_PROJECT" if missing
        else "REVIEW_EXISTING_CONFIGURATION"
    )
    assert sorted(
        (p, p.lstat().st_mode, p.lstat().st_size) for p in tmp_path.rglob("*")
    ) == before


@pytest.mark.parametrize("flag", [[], ["--with-onboarding-status"]])
def test_stage_cli_opt_in_preserves_default_receipt(monkeypatch, capsys, flag):
    seen = []

    def staged(_manifest, _source, **kwargs):
        seen.append(kwargs["with_onboarding_status"])
        return {"example_receipt": True}

    monkeypatch.setattr(bootstrap, "stage_local_runner_mcp", staged)
    assert bootstrap.main([
        "stage", "--manifest", "/PRIVATE/manifest.json",
        "--source", "/PRIVATE/source", "--accept-plan", "a" * 64,
        *flag,
    ]) == 0
    assert seen == [bool(flag)]
    output = capsys.readouterr()
    assert json.loads(output.out) == {"example_receipt": True}
    assert output.err == ""


@pytest.fixture
def pinned_pip_wheel(offline_wheelhouse: Path) -> tuple[Path, str]:
    wheel = offline_wheelhouse / "pip-25.3-py3-none-any.whl"
    wheel.write_bytes(b"synthetic-pinned-pip-wheel")
    wheel.chmod(0o600)
    return wheel, hashlib.sha256(wheel.read_bytes()).hexdigest()


def test_pipless_plan_requires_independent_pin_and_existing_wheelhouse(
    manifest: Path, source: tuple[Path, str, str], tmp_path: Path,
    pinned_pip_wheel: tuple[Path, str],
) -> None:
    wheel, sha = pinned_pip_wheel
    kwargs = {"home": tmp_path / "home", "machine_digest": "a" * 64}
    with pytest.raises(bootstrap.LocalBootstrapError, match="pip_bootstrap_pin_invalid"):
        bootstrap.plan_local_stage(manifest, source[0], pip_bootstrap_sha256=sha, **kwargs)
    with pytest.raises(bootstrap.LocalBootstrapError, match="pip_bootstrap_digest_mismatch"):
        bootstrap.plan_local_stage(
            manifest, source[0], wheelhouse=wheel.parent,
            pip_bootstrap_sha256="b" * 64, **kwargs,
        )
    plan = bootstrap.plan_local_stage(
        manifest, source[0], wheelhouse=wheel.parent,
        pip_bootstrap_sha256=sha, **kwargs,
    )
    ordinary = bootstrap.plan_local_stage(
        manifest, source[0], wheelhouse=wheel.parent, **kwargs,
    )
    assert plan.digest != ordinary.digest
    assert not (tmp_path / "home").exists()


@pytest.mark.parametrize("scenario", [
    "duplicate", "stale", "symlink", "old_pip", "uppercase_sha",
])
def test_pipless_plan_denies_invalid_wheel_without_stage_effects(
    scenario: str, manifest: Path, source: tuple[Path, str, str],
    tmp_path: Path, pinned_pip_wheel: tuple[Path, str],
) -> None:
    wheel, sha = pinned_pip_wheel
    if scenario == "duplicate":
        second = wheel.parent / "pip-24.0-py3-none-any.whl"
        second.write_bytes(b"second-wheel")
        second.chmod(0o600)
    elif scenario == "stale":
        wheel.write_bytes(b"changed")
    elif scenario == "symlink":
        wheel.unlink()
        wheel.symlink_to(manifest)
    elif scenario == "old_pip":
        wheel.rename(wheel.parent / "pip-23.1-py3-none-any.whl")
    elif scenario == "uppercase_sha":
        sha = sha.upper()
    with pytest.raises(bootstrap.LocalBootstrapError):
        bootstrap.plan_local_stage(
            manifest, source[0], home=tmp_path / "home", machine_digest="a" * 64,
            wheelhouse=wheel.parent, pip_bootstrap_sha256=sha,
        )
    assert not (tmp_path / "home").exists()


def test_pipless_stage_passes_only_pinned_local_wheel_to_existing_installer(
    manifest: Path, source: tuple[Path, str, str], tmp_path: Path,
    pinned_pip_wheel: tuple[Path, str], monkeypatch: pytest.MonkeyPatch,
) -> None:
    wheel, sha = pinned_pip_wheel
    home = tmp_path / "home"
    plan = bootstrap.plan_local_stage(
        manifest, source[0], home=home, machine_digest="a" * 64,
        wheelhouse=wheel.parent, pip_bootstrap_sha256=sha,
    )
    preflights = []
    monkeypatch.setattr(bootstrap, "_preflight_real_venv_pip", lambda path: preflights.append(path))
    invocations = []

    def synthetic_runner(args, **kw):
        invocations.append(args)
        env = kw["env"]
        assert env["RUNNER_MCP_PIP_BOOTSTRAP_WHEEL"] == str(wheel)
        assert env["RUNNER_MCP_PIP_BOOTSTRAP_SHA256"] == sha
        assert env["PIP_NO_INDEX"] == "1"
        assert env["PIP_CONFIG_FILE"] == "/dev/null"
        assert env["PIP_FIND_LINKS"] == str(wheel.parent)
        assert "PYTHONPATH" not in env
        assert kw["stdin"] is subprocess.DEVNULL
        if args[0] == "/usr/bin/bash":
            bin_root = plan.stage_root / "runtime" / "venv" / "bin"
            bin_root.mkdir(parents=True)
            (bin_root / "runner-mcp").write_text("synthetic")
            (bin_root / "runner-mcp").chmod(0o700)
            (bin_root / "python").write_text("synthetic")
            (plan.stage_root / "bin" / "runner-mcp").symlink_to(
                bin_root / "runner-mcp"
            )
        return subprocess.CompletedProcess(args, 0)

    receipt = bootstrap.stage_local_runner_mcp(
        manifest, source[0], accept_digest=plan.digest, home=home,
        machine_digest="a" * 64, wheelhouse=wheel.parent,
        pip_bootstrap_sha256=sha, runner=synthetic_runner,
    )
    assert preflights == [wheel]
    assert len(invocations) == 3
    assert receipt["stage_complete"] is True
    assert receipt["service_activation"] is False
    assert receipt["relay_enrollment"] is False
    assert receipt["original_client_ack"] is False


def test_pipless_stage_refuses_changed_wheel_before_success_marker(
    manifest: Path, source: tuple[Path, str, str], tmp_path: Path,
    pinned_pip_wheel: tuple[Path, str], monkeypatch: pytest.MonkeyPatch,
) -> None:
    wheel, sha = pinned_pip_wheel
    home = tmp_path / "home"
    plan = bootstrap.plan_local_stage(
        manifest, source[0], home=home, machine_digest="a" * 64,
        wheelhouse=wheel.parent, pip_bootstrap_sha256=sha,
    )
    monkeypatch.setattr(bootstrap, "_preflight_real_venv_pip", lambda path: None)

    def mutated_runner(args, **kw):
        if args[0] == "/usr/bin/bash":
            bin_root = plan.stage_root / "runtime" / "venv" / "bin"
            bin_root.mkdir(parents=True)
            (bin_root / "runner-mcp").write_text("synthetic")
            (bin_root / "runner-mcp").chmod(0o700)
            (bin_root / "python").write_text("synthetic")
            (plan.stage_root / "bin" / "runner-mcp").symlink_to(
                bin_root / "runner-mcp"
            )
            wheel.write_bytes(b"changed-during-install")
        return subprocess.CompletedProcess(args, 0)

    with pytest.raises(bootstrap.LocalBootstrapError, match="offline_wheelhouse_changed"):
        bootstrap.stage_local_runner_mcp(
            manifest, source[0], accept_digest=plan.digest,
            home=home, machine_digest="a" * 64, wheelhouse=wheel.parent,
            pip_bootstrap_sha256=sha, runner=mutated_runner,
        )
    assert not (plan.stage_root / "stage-result.json").exists()


def test_pipless_preflight_really_uses_without_pip_and_temp_wheel(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path,
) -> None:
    wheel = tmp_path / "pip-25.3-py3-none-any.whl"
    wheel.write_bytes(b"fake fixture wheel; subprocess is stubbed")
    observed = []

    def fake_run(args, **kwargs):
        observed.append((args, kwargs["env"]))
        if args[:3] == ["/usr/bin/python3", "-m", "venv"]:
            assert args[3:5] == ["--copies", "--without-pip"]
            return subprocess.CompletedProcess(args, 0)
        if args[-1] == str(wheel):
            assert kwargs["env"]["PYTHONPATH"] == str(wheel)
            assert kwargs["env"]["PIP_NO_INDEX"] == "1"
            return subprocess.CompletedProcess(args, 0)
        assert "PYTHONPATH" not in kwargs["env"]
        return subprocess.CompletedProcess(
            args, 0, stdout=b"pip 25.3 from isolated-test (python 3.12)",
        )

    monkeypatch.setattr(bootstrap.subprocess, "run", fake_run)
    _REAL_PREFLIGHT(wheel)
    assert len(observed) == 3


def test_pipless_preflight_failed_bootstrap_stops_without_stage(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path,
) -> None:
    wheel = tmp_path / "pip-25.3-py3-none-any.whl"
    failures = []

    def fake_run(args, **_kwargs):
        failures.append(args)
        return subprocess.CompletedProcess(
            args, 0 if args[:3] == ["/usr/bin/python3", "-m", "venv"] else 1,
        )

    monkeypatch.setattr(bootstrap.subprocess, "run", fake_run)
    with pytest.raises(bootstrap.LocalBootstrapError, match="pip_wheel_bootstrap_unavailable"):
        _REAL_PREFLIGHT(wheel)
    assert len(failures) == 2



@pytest.mark.parametrize("correct_pin", [True, False])
def test_existing_install_sh_pipless_branch_on_real_isolated_linux(
    tmp_path: Path, correct_pin: bool,
) -> None:
    """No third-party install: a dummy pip wheel must fail before packaging."""
    wheelhouse = tmp_path / "private-wheels"
    wheelhouse.mkdir(mode=0o700)
    wheel = wheelhouse / "pip-25.3-py3-none-any.whl"
    wheel.write_bytes(b"synthetic-not-an-actual-wheel")
    wheel.chmod(0o600)
    correct_sha = hashlib.sha256(wheel.read_bytes()).hexdigest()
    pin = correct_sha if correct_pin else "f" * 64
    root = tmp_path / "stage-runtime"
    launcher_dir = tmp_path / "stage-bin"
    env = {
        "PATH": "/usr/bin:/bin",
        "HOME": str(tmp_path),
        "RUNNER_MCP_PYTHON": sys.executable,
        "RUNNER_MCP_INSTALL_ROOT": str(root),
        "RUNNER_MCP_BIN_DIR": str(launcher_dir),
        "RUNNER_MCP_PIP_BOOTSTRAP_WHEEL": str(wheel),
        "RUNNER_MCP_PIP_BOOTSTRAP_SHA256": pin,
        "PIP_NO_INDEX": "1",
        "PIP_FIND_LINKS": str(wheelhouse),
        "PIP_CONFIG_FILE": "/dev/null",
        "PIP_DISABLE_PIP_VERSION_CHECK": "1",
        "PIP_NO_INPUT": "1",
        "PIP_NO_CACHE_DIR": "1",
    }
    installed = subprocess.run(
        ["/usr/bin/bash", str(Path(__file__).resolve().parents[1] / "install.sh")],
        cwd=tmp_path, env=env, stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        timeout=90, check=False,
    )
    assert installed.returncode != 0
    assert not (launcher_dir / "runner-mcp").exists()
    if correct_pin:
        # Valid custody lets an ensurepip-free venv be created. The deliberately
        # invalid fake wheel must then STOP without pip or package install.
        assert b"Bootstrapping pinned pip entirely offline" in installed.stdout
        assert (root / "venv" / "pyvenv.cfg").is_file()
        assert b"offline pip wheel bootstrap" in installed.stderr
    else:
        assert b"local pip wheel custody or SHA-256 proof failed" in installed.stderr
        assert not (root / "venv").exists()
