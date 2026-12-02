# KOP | Eigenaar: Blacksp1d3r | Project: runner-mcp | Programma: F30 #924 | Aangemaakt in versie: 0.1.233 | Datum: 2026-12-02 | Doel: bounded Fabric fleet status regressies.
"""F30 #924: no-arg fleet views over the existing authenticated Fabric bridge.

These synthetic peer payloads do not touch hosts, Agent Bus, credentials,
the review scheduler, updates or an independent source-identity verifier.
"""

from __future__ import annotations

import inspect
from copy import deepcopy
from types import SimpleNamespace

import pytest

from runner_mcp.bridge_processor import BridgeExecutionAdapterError
from runner_mcp.fabric_bridge import (
    FabricBridgeClient,
    FabricBridgeError,
    _FABRIC_REQUIRED_TOOLS,
    _FABRIC_TOOLS,
)

SCHEMA = "runner.fabric/bound-fleet-version-view/v1"


class FakePeer:
    def __init__(self, value):
        self.value = value
        self.calls = []

    def _call_tool(self, name, args):
        self.calls.append((name, args))
        if isinstance(self.value, Exception):
            raise self.value
        return self.value


def bridge_for(value):
    peer = FakePeer(value)
    bridge = FabricBridgeClient.__new__(FabricBridgeClient)
    bridge._local = SimpleNamespace(client=peer)
    return bridge, peer


def valid_payload():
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


def test_fleet_bridge_calls_one_optional_fabric_tool_without_host_arguments():
    bridge, peer = bridge_for(valid_payload())
    assert bridge.get_fleet_versions() == valid_payload()
    assert peer.calls == [("get_fleet_versions", {})]
    assert set(inspect.signature(FabricBridgeClient.get_fleet_versions).parameters) == {
        "self",
    }
    assert "get_fleet_versions" in _FABRIC_TOOLS
    assert "get_fleet_versions" not in _FABRIC_REQUIRED_TOOLS


def test_unknown_roster_drift_from_fabric_has_no_stale_service_entries():
    payload = {
        "schema_version": SCHEMA,
        "state": "unknown",
        "reason_code": "canonical_roster_changed",
        "services": [],
        "mutation_permitted": False,
    }
    bridge, _ = bridge_for(payload)
    assert bridge.get_fleet_versions() == payload


def test_old_fabric_peer_does_not_trigger_retry_or_install():
    bridge, peer = bridge_for(BridgeExecutionAdapterError("tool unavailable"))
    with pytest.raises(FabricBridgeError, match="fleet versions unavailable"):
        bridge.get_fleet_versions()
    assert peer.calls == [("get_fleet_versions", {})]


def malicious_extra_top(p):
    p["private_path"] = "/private/secret"


def malicious_extra_row(p):
    p["services"][0]["bearer_token"] = "secret"


@pytest.mark.parametrize("mutate", [
    malicious_extra_top,
    malicious_extra_row,
    lambda p: p.update(schema_version="other/schema"),
    lambda p: p.update(mutation_permitted=True),
    lambda p: p.update(state="observed"),
    lambda p: p.update(reason_code="run_remote_shell"),
    lambda p: p.update(reason_code=["unhashable"]),
    lambda p: p.update(services=[]),
    lambda p: p["services"][0].update(asset_id="../../private"),
    lambda p: p["services"][0].update(service_id="AF-SVC-0003"),
    lambda p: p["services"][1].update(service_id="AF-SVC-0001"),
    lambda p: p["services"][1].update(state="observed"),
    lambda p: p["services"][1].update(reported_runtime_version="0.1.233"),
    lambda p: p["services"][0].update(process_generation="bad generation"),
    lambda p: p["services"][0].update(reported_runtime_version="../secret"),
    lambda p: p["services"][0].update(reported_runtime_version=None),
    lambda p: p["services"][0].update(state=["unhashable"]),
    lambda p: p.update(services=["invalid"]),
    lambda p: p.update(services=p["services"] * 33),
    lambda p: p.update(services="arbitrary"),
])
def test_untrusted_fabric_peer_payload_is_rejected_without_leaks(mutate):
    payload = deepcopy(valid_payload())
    mutate(payload)
    bridge, peer = bridge_for(payload)
    with pytest.raises(FabricBridgeError):
        bridge.get_fleet_versions()
    assert peer.calls == [("get_fleet_versions", {})]
