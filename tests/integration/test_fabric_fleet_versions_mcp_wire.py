# KOP | Eigenaar: Blacksp1d3r | Project: runner-mcp | Programma: F30 #924 | Aangemaakt in versie: 0.1.233 | Datum: 2026-12-02 | Doel: bounded Fabric fleet status regressies.
"""F30 #924: real authenticated MCP wire for the optional Fabric fleet view.

Only synthetic localhost bridge providers are installed in-process. No
physical host, Agent Bus, SQL or automatic updater is contacted.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from starlette.testclient import TestClient

from runner_mcp.config import ProjectConfig, ProjectRegistry
from runner_mcp.fabric_bridge import FabricBridgeError
from runner_mcp.server import Settings, create_app

SCHEMA = "runner.fabric/bound-fleet-version-view/v1"


def build_app(tmp_path: Path):
    root = tmp_path / "synthetic-project"
    root.mkdir()
    settings = Settings(
        bearer_token="x" * 32,
        auth_issuer="https://auth.example.invalid/",
        resource_url="https://mcp.example.invalid/mcp",
        projects_config=tmp_path / "projects.yml",
        audit_log=tmp_path / "audit.jsonl",
        operator_stop_file=tmp_path / "operator.stop",
        retention_confirmed=True,
        fabric_resource_url="http://127.0.0.1:9010/mcp",
        fabric_bearer_token="f" * 32,
    )
    registry = ProjectRegistry(projects={
        "demo": ProjectConfig(
            display_name="Demo", repository="example/demo", root=root,
        ),
    })
    return create_app(settings=settings, registry=registry)


def call_tool(client: TestClient):
    headers = {
        "Authorization": "Bearer " + "x" * 32,
        "Accept": "application/json, text/event-stream",
        "Content-Type": "application/json",
    }
    initialized = client.post("/mcp", headers=headers, json={
        "jsonrpc": "2.0", "id": 1, "method": "initialize",
        "params": {
            "protocolVersion": "2025-11-25",
            "capabilities": {},
            "clientInfo": {"name": "fleet-versions-test", "version": "1"},
        },
    })
    assert initialized.status_code == 200
    headers["Mcp-Session-Id"] = initialized.headers["mcp-session-id"]
    assert client.post("/mcp", headers=headers, json={
        "jsonrpc": "2.0",
        "method": "notifications/initialized",
        "params": {},
    }).status_code == 202
    response = client.post("/mcp", headers=headers, json={
        "jsonrpc": "2.0", "id": 17, "method": "tools/call",
        "params": {"name": "fabric_get_fleet_versions", "arguments": {}},
    })
    assert response.status_code == 200
    events = [
        json.loads(line.removeprefix("data: "))
        for line in response.text.splitlines()
        if line.startswith("data: ")
    ]
    assert len(events) == 1
    result = events[0]["result"]
    assert result["isError"] is False
    return json.loads(result["content"][0]["text"]), response.text


@pytest.mark.parametrize("unavailable", [False, True])
def test_original_mcp_fleet_versions_wire_is_readonly(
    tmp_path: Path, monkeypatch, unavailable: bool,
):
    class FixedOnly:
        def __init__(self, _config):
            self.calls = 0

        def get_fleet_versions(self):
            self.calls += 1
            if unavailable:
                raise FabricBridgeError("/private/path bearer secret")
            return {
                "schema_version": SCHEMA,
                "state": "partial",
                "reason_code": "cached_observations_only",
                "services": [
                    {
                        "asset_id": "AF-HOST-0001",
                        "service_id": "AF-SVC-0001",
                        "state": "observed",
                        "reported_runtime_version": "0.1.233",
                        "process_generation": "epoch:test",
                    },
                    {
                        "asset_id": "AF-VM-0001",
                        "service_id": "AF-SVC-0003",
                        "state": "unknown",
                        "reported_runtime_version": None,
                        "process_generation": None,
                    },
                ],
                "mutation_permitted": False,
            }

    monkeypatch.setattr("runner_mcp.server.FabricBridgeClient", FixedOnly)
    app = build_app(tmp_path)
    with TestClient(app, base_url="https://mcp.example.invalid") as client:
        payload, wire = call_tool(client)
    assert payload["schema_version"] == SCHEMA
    assert payload["mutation_permitted"] is False
    if unavailable:
        assert payload == {
            "schema_version": SCHEMA,
            "state": "unknown",
            "reason_code": "fabric_versions_unavailable",
            "services": [],
            "mutation_permitted": False,
        }
    else:
        assert payload["state"] == "partial"
        assert payload["services"][0]["reported_runtime_version"] == "0.1.233"
        assert payload["services"][1]["reported_runtime_version"] is None
    assert "/private/path" not in wire
    assert "bearer secret" not in wire
