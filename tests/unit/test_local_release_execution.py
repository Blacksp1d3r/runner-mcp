"""#341: B3 independent local per-release install / activation / rollback."""
from __future__ import annotations

import hashlib
import shutil
import subprocess
from dataclasses import replace
from pathlib import Path

import pytest

from runner_mcp import local_release_execution as effect
from runner_mcp.local_release_manifest import LocalReleaseProof
from runner_mcp.local_update_approval import LocalReleaseApproval

BASE = "a" * 40
TARGET = "b" * 40
SOURCE_SHA = "c" * 64
TARGET_SHA = "d" * 64
SOURCE_RECORD = "e" * 64
TARGET_RECORD = "f" * 64
PROOF = LocalReleaseProof(
    source_revision=BASE, artifact_digest=SOURCE_SHA,
    record_sha256=SOURCE_RECORD, build_version="0.1.249",
    manifest_sha256="1" * 64, serving_epoch="2" * 32,
    selected_loaded_code_sha256="3" * 64,
)
APPROVAL = LocalReleaseApproval(
    project="runner-mcp", operation_id="9" * 32,
    source_commit=BASE, source_version="0.1.249",
    source_wheel_sha256=SOURCE_SHA, source_record_sha256=SOURCE_RECORD,
    target_commit=TARGET, target_version="0.1.250",
    target_wheel_sha256=TARGET_SHA, target_record_sha256=TARGET_RECORD,
    risk_level="low", expires_at=None,
)


def _paths(tmp_path: Path):
    root = tmp_path / "releases"
    root.mkdir()
    original = root / BASE
    original.mkdir()
    (original / "venv" / "bin").mkdir(parents=True)
    (original / "venv" / "bin" / "python").write_text("python")
    target = root / TARGET
    (target / "venv" / "bin").mkdir(parents=True)
    (target / "venv" / "bin" / "python").write_text("python")
    unit = tmp_path / "user" / "runner-mcp.service.d" / "zzzzz-f30-0249.conf"
    unit.parent.mkdir(parents=True)
    unit.write_text(
        f"{effect._MARKER}\n"
        "[Service]\nExecStart=\n"
        f"ExecStart={original}/venv/bin/python -m runner_mcp.cli --config-dir /example serve --port 8000\n"
    )
    unit.chmod(0o600)
    starter = unit.parent.parent / effect._STARTER_UNIT
    starter.write_text(
        f"{effect._STARTER_MARKER}\n"
        "[Service]\nType=oneshot\n"
        f"ExecStart={original}/venv/bin/python -m runner_mcp.cli --config-dir /example local-update-once\n"
    )
    starter.chmod(0o600)
    config = tmp_path / "config"
    config.mkdir()
    artifacts = config / "self-update-install-artifacts"
    artifacts.mkdir()
    return original, target, unit, config, artifacts


def _observed(
    commit: str, version: str, manifest: str,
    *, pid: int, started: int, healthy: bool = True,
):
    return effect.LocalServiceReadback(
        pid=pid, start_ticks=started,
        version=version, commit=commit, manifest_sha256=manifest,
        service_healthy=healthy, loaded_manifest_verified=True,
        durable_ack=True,
    )


def test_local_cutover_requires_independent_existing_supervisor(tmp_path, monkeypatch):
    monkeypatch.setattr(effect, "independent_from_server", lambda _pid: False)
    prior, target, unit, config, artifacts = _paths(tmp_path)
    prepared = effect.PreparedLocalRelease(
        root=target, version="0.1.250", commit=TARGET,
        wheel_sha256=TARGET_SHA, record_sha256=TARGET_RECORD,
        manifest_sha256="4" * 64,
    )
    original = unit.read_bytes()
    with pytest.raises(effect.LocalCutoverError, match="independent"):
        effect.activate_or_rollback(
            approval=APPROVAL, previous_proof=PROOF,
            previous_slot=prior, prepared=prepared, config_dir=config,
            artifacts_root=artifacts, unit_dropin=unit,
            previous_service=_observed(BASE, "0.1.249", PROOF.manifest_sha256, pid=111, started=5),
            read_active=lambda: _observed(TARGET, "0.1.250", prepared.manifest_sha256, pid=222, started=6),
            read_restored=lambda: _observed(BASE, "0.1.249", PROOF.manifest_sha256, pid=333, started=7),
            commit_after_health=lambda: None,
        )
    assert unit.read_bytes() == original


def test_cutover_commits_only_after_verified_new_process(tmp_path, monkeypatch):
    prior, target, unit, config, artifacts = _paths(tmp_path)
    prepared = effect.PreparedLocalRelease(
        root=target, version="0.1.250", commit=TARGET,
        wheel_sha256=TARGET_SHA, record_sha256=TARGET_RECORD,
        manifest_sha256="4" * 64,
    )
    events = []
    monkeypatch.setattr(effect, "independent_from_server", lambda _: True)
    monkeypatch.setattr(effect, "prepare_local_recovery", lambda **_: Path("/synthetic/held"))
    def active():
        events.append("mcp-readback")
        return _observed(TARGET, "0.1.250", prepared.manifest_sha256, pid=222, started=6)
    assert effect.activate_or_rollback(
        approval=APPROVAL, previous_proof=PROOF,
        previous_slot=prior, prepared=prepared, config_dir=config,
        artifacts_root=artifacts, unit_dropin=unit,
        previous_service=_observed(BASE, "0.1.249", PROOF.manifest_sha256, pid=111, started=5),
        read_active=active,
        read_restored=lambda: events.append("old-proof-ONLY") or _observed(
            BASE, "0.1.249", PROOF.manifest_sha256, pid=333, started=7,
        ),
        commit_after_health=lambda: events.append("commit-metadata"),
        systemd=lambda args: events.append(args),
    )
    assert events == [
        ("daemon-reload",), ("restart", "runner-mcp.service"),
        "mcp-readback", ("daemon-reload",), "commit-metadata",
    ]
    starter = unit.parent.parent / effect._STARTER_UNIT
    assert str(target / "venv" / "bin" / "python") in starter.read_text()
    assert str(prior / "venv" / "bin" / "python") not in starter.read_text()
    assert str(target / "venv" / "bin" / "python") in unit.read_text()
    assert str(prior / "venv" / "bin" / "python") not in unit.read_text()


def test_failed_new_generation_restores_old_unit_and_checks_old_health(tmp_path, monkeypatch):
    prior, target, unit, config, artifacts = _paths(tmp_path)
    previous = unit.read_bytes()
    prepared = effect.PreparedLocalRelease(
        root=target, version="0.1.250", commit=TARGET,
        wheel_sha256=TARGET_SHA, record_sha256=TARGET_RECORD,
        manifest_sha256="4" * 64,
    )
    events = []
    monkeypatch.setattr(effect, "independent_from_server", lambda _: True)
    # Exact B2 recovery remains its own tested module. This test proves B3
    # requires it and does not report a failed new generation as success.
    monkeypatch.setattr(effect, "prepare_local_recovery", lambda **_: Path("/synthetic/held"))
    def restore(**kwargs):
        events.append("rollback")
        unit.write_bytes(previous)
        kwargs["activate_existing_server"]()
        return kwargs["verify_restored_server"](PROOF)
    monkeypatch.setattr(effect, "rollback_local_release", restore)
    readings = [
        _observed(TARGET, "0.1.250", prepared.manifest_sha256, pid=222, started=6, healthy=False),
        _observed(BASE, "0.1.249", PROOF.manifest_sha256, pid=333, started=7),
    ]
    with pytest.raises(effect.LocalCutoverError, match="restored"):
        effect.activate_or_rollback(
            approval=APPROVAL, previous_proof=PROOF,
            previous_slot=prior, prepared=prepared, config_dir=config,
            artifacts_root=artifacts, unit_dropin=unit,
            previous_service=_observed(BASE, "0.1.249", PROOF.manifest_sha256, pid=111, started=5),
            read_active=lambda: readings.pop(0),
            read_restored=lambda: readings.pop(0),
            commit_after_health=lambda: events.append("commit-MUST-NOT-RUN"),
            systemd=lambda args: events.append(args),
        )
    assert unit.read_bytes() == previous
    assert "rollback" in events
    assert "commit-MUST-NOT-RUN" not in events
    assert readings == []


def test_unqualified_dropin_is_denied_without_substitution(tmp_path):
    prior, target, unit, _config, _artifacts = _paths(tmp_path)
    unit.write_text("[Service]\nExecStart=unsafe-wrapper\n")
    with pytest.raises(effect.LocalCutoverError, match="format mismatch"):
        effect._replace_dropin(
            unit, old_python=prior / "venv" / "bin" / "python",
            new_python=target / "venv" / "bin" / "python",
        )
    assert unit.read_text() == "[Service]\nExecStart=unsafe-wrapper\n"


def test_reject_same_server_cgroup_and_missing_process(monkeypatch):
    monkeypatch.setattr(effect.os, "getpid", lambda: 10)
    monkeypatch.setattr(effect, "_cgroup", lambda pid: "same" if pid in (10, 11) else None)
    assert not effect.independent_from_server(11)
    assert not effect.independent_from_server(10)
    assert not effect.independent_from_server(99)
    monkeypatch.setattr(effect, "_cgroup", lambda pid: "timer" if pid == 10 else "server")
    assert effect.independent_from_server(11)


def test_pinned_target_wheel_required_before_creating_release(tmp_path):
    prior, target, _unit, config, artifacts = _paths(tmp_path)
    # The target already exists, so all revisions are refused without overwrite.
    wheel = artifacts / "aifordable_runner_mcp-0.1.250-py3-none-any.whl"
    wheel.write_bytes(b"synthetic unsigned wheel")
    with pytest.raises(effect.LocalCutoverError):
        effect.prepare_target_release(
            approval=APPROVAL, previous=prior,
            source_wheel=wheel, artifacts_root=artifacts,
            config_dir=config,
        )
    assert target.exists()



def test_native_timeout_never_implies_safe_restart(monkeypatch):
    def timeout(*_args, **_kwargs):
        raise subprocess.TimeoutExpired(cmd="systemctl", timeout=90)
    with pytest.raises(effect.LocalNativeJobAmbiguous, match="ambiguous"):
        effect._invoke_systemd(("restart", "runner-mcp.service"), runner=timeout)



def test_prepares_new_slot_without_modifying_original_venv(tmp_path, monkeypatch):
    prior, target, _unit, config, artifacts = _paths(tmp_path)
    shutil.rmtree(target)
    prior_pkg = prior / "venv" / "lib" / "python3.12" / "site-packages" / "runner_mcp"
    prior_pkg.mkdir(parents=True)
    (prior_pkg / "__init__.py").write_bytes(b"old-version-original")
    wheel = artifacts / "aifordable_runner_mcp-0.1.250-py3-none-any.whl"
    wheel.write_bytes(b"candidate bytes are pinned before installing")
    expected = hashlib.sha256(wheel.read_bytes()).hexdigest()
    pin = replace(APPROVAL, target_wheel_sha256=expected)
    events = []

    class ExistingInstaller:
        def __init__(self, *, config_dir, python_executable):
            assert config_dir == config
            assert python_executable == target / "venv" / "bin" / "python"
            events.append("new-venv-bound")

        def install_wheel(self, candidate):
            assert candidate == wheel
            events.append("install-only-target")

        def verify_runtime(self):
            events.append("verify-target")

        def publish_release_manifest(self, **kw):
            assert kw["source_revision"] == TARGET
            assert kw["expected_wheel_sha256"] == expected
            events.append("publish-new-only")
            return "4" * 64

    monkeypatch.setattr(effect, "SelfUpdatePackageInstaller", ExistingInstaller)
    monkeypatch.setattr(effect, "_wheel_record_digest", lambda _: TARGET_RECORD)
    monkeypatch.setattr(
        effect, "_release_material",
        lambda *_: (
            {
                "commit": TARGET, "wheel_sha256": expected,
                "record_sha256": TARGET_RECORD,
            },
            wheel, "4" * 64,
        ),
    )
    staged = effect.prepare_target_release(
        approval=pin, previous=prior, source_wheel=wheel,
        artifacts_root=artifacts, config_dir=config,
    )
    assert staged.root == target
    assert staged.wheel_sha256 == expected
    assert (prior_pkg / "__init__.py").read_bytes() == b"old-version-original"
    assert (target / prior_pkg.relative_to(prior) / "__init__.py").read_bytes() == b"old-version-original"
    assert events == [
        "new-venv-bound", "install-only-target", "verify-target",
        "publish-new-only",
    ]


def test_starter_rebind_rejects_unpinned_or_insecure_unit(tmp_path):
    prior, target, unit, _config, _artifacts = _paths(tmp_path)
    starter = unit.parent.parent / effect._STARTER_UNIT
    original = starter.read_bytes()
    starter.write_text("[Service]\nExecStart=/usr/bin/false\n")
    with pytest.raises(effect.LocalCutoverError, match="binding mismatch"):
        effect._replace_starter_unit(
            unit, old_python=prior / "venv/bin/python",
            new_python=target / "venv/bin/python",
        )
    starter.write_bytes(original)
    starter.chmod(0o666)
    with pytest.raises(effect.LocalCutoverError, match="owner/mode"):
        effect._replace_starter_unit(
            unit, old_python=prior / "venv/bin/python",
            new_python=target / "venv/bin/python",
        )
