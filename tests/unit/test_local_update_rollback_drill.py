"""Root-authorized B5 rollback drill: exact match and silent negative cases."""
from __future__ import annotations

import json
import os
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from runner_mcp import rollback_drill as drill

SOURCE = "a" * 40
OTHER = "b" * 40


@pytest.fixture
def fixture(tmp_path, monkeypatch):
    cfg = tmp_path / "private"
    cfg.mkdir(mode=0o700)
    env = cfg / "runner-mcp.env"
    env.write_text("RUNNER_MCP_MACHINE_RISK=experiment\n")
    env.chmod(0o600)
    owner = tmp_path / "etc-runner-mcp"
    owner.mkdir(mode=0o750)
    owner.chmod(0o750)
    monkeypatch.setattr(drill, "_TRUSTED_OWNER_UID", os.getuid())
    target = owner / "rollback-drill.json"
    now = datetime.now(UTC)
    payload = {
        "project": "runner-mcp",
        "target_commit": SOURCE,
        "expires_at": (now + timedelta(minutes=20)).isoformat().replace("+00:00", "Z"),
    }
    target.write_text(json.dumps(payload))
    target.chmod(0o640)
    return cfg, target, payload, now


def active(fixture, **kwargs):
    cfg, file, _payload, now = fixture
    return drill.rollback_drill_active(
        cfg, loaded_commit=SOURCE, path=file, now=now, **kwargs,
    )


def test_drill_only_for_exact_loaded_commit_and_experiment(fixture):
    cfg, file, _payload, now = fixture
    assert active(fixture)
    assert not drill.rollback_drill_active(
        cfg, loaded_commit=OTHER, path=file, now=now,
    )
    env = cfg / "runner-mcp.env"
    env.write_text("RUNNER_MCP_MACHINE_RISK=managed\n")
    assert not active(fixture)
    env.write_text("RUNNER_MCP_MACHINE_RISK=experiment\n")
    assert active(fixture)
    env.chmod(0o644)
    assert not active(fixture)


@pytest.mark.parametrize("mutate", [
    "missing", "symlink", "wrong-mode", "wrong-owner", "wrong-group",
    "hardlink", "expired", "different-target", "wrong-project",
    "uppercase-target", "extra-field", "duplicate-field", "untrusted-directory",
])
def test_drill_denied_without_exact_owner_custody_and_schema(fixture, monkeypatch, mutate):
    cfg, file, payload, now = fixture
    if mutate == "missing":
        file.unlink()
    elif mutate == "symlink":
        real = file.with_name("regular.json")
        file.rename(real)
        file.symlink_to(real)
    elif mutate == "wrong-mode":
        file.chmod(0o664)
    elif mutate == "wrong-owner":
        monkeypatch.setattr(drill, "_TRUSTED_OWNER_UID", os.getuid() + 1)
    elif mutate == "wrong-group":
        monkeypatch.setattr(drill.os, "getegid", lambda: os.getgid() + 1)
    elif mutate == "hardlink":
        os.link(file, file.with_name("other"))
    elif mutate == "expired":
        payload["expires_at"] = (now - timedelta(seconds=1)).isoformat().replace(
            "+00:00", "Z",
        )
        file.write_text(json.dumps(payload))
    elif mutate == "different-target":
        payload["target_commit"] = OTHER
        file.write_text(json.dumps(payload))
    elif mutate == "wrong-project":
        payload["project"] = "elsewhere"
        file.write_text(json.dumps(payload))
    elif mutate == "uppercase-target":
        payload["target_commit"] = SOURCE.upper()
        file.write_text(json.dumps(payload))
    elif mutate == "extra-field":
        payload["root_override"] = True
        file.write_text(json.dumps(payload))
    elif mutate == "duplicate-field":
        file.write_text('{"project":"runner-mcp","project":"runner-mcp",'
                        '"target_commit":"'+SOURCE+'","expires_at":"2030-01-01T00:00:00Z"}')
    elif mutate == "untrusted-directory":
        file.parent.chmod(0o770)
    assert not active(fixture)


def test_no_root_owned_grant_no_overt_health_effect(fixture):
    _cfg, file, _payload, _now = fixture
    assert active(fixture)
    file.unlink()
    assert not active(fixture)


def test_does_not_use_environment_switch(fixture, monkeypatch):
    monkeypatch.setenv("RUNNER_MCP_B5_CI_BROKEN", "true")
    monkeypatch.setenv("RUNNER_MCP_ROLLBACK_DRILL", "true")
    assert active(fixture)
    fixture[1].unlink()
    assert not active(fixture)
