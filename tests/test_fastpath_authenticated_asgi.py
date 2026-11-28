"""FASTER-13: meet het echte MCP-ASGI-pad zonder externe netwerkverbinding.

De bestaande Runner-MCP create_app verwerkt MCP-handshake en read-only tools via
Starlette TestClient. Een tijdelijke projectmap en testtoken voorkomen contact
met de actieve dienst, Fabric of providers. Tijden zijn alleen ASGI-in-process
indicaties: geen TCP/HTTP-loopback-RTT, productiebenchmark of prestatiedrempel.
"""

from __future__ import annotations

import json
import math
import socket
import statistics
import threading
import time
from dataclasses import replace
from pathlib import Path

import pytest
import uvicorn
from starlette.testclient import TestClient

from runner_mcp.bridge_mcp_executor import LocalMCPClient, LocalMCPConfig
from runner_mcp.bridge_processor import BridgeExecutionAdapterError
from runner_mcp.config import ProjectConfig, ProjectRegistry
from runner_mcp.server import Settings, create_app


def _settings(tmp_path: Path) -> Settings:
    """Maak een volledig geïsoleerde serverconfiguratie met vaste testidentiteit."""
    return Settings(
        bearer_token="x" * 32,
        auth_issuer="https://auth.example.invalid/",
        resource_url="https://mcp.example.invalid/mcp",
        projects_config=tmp_path / "missing.yml",
        audit_log=tmp_path / "audit.jsonl",
        rate_limit_per_minute=60,
    )


def _headers() -> dict[str, str]:
    """Houd token en content negotiation uitsluitend binnen het testproces."""
    return {
        "Authorization": "Bearer " + "x" * 32,
        "Accept": "application/json, text/event-stream",
        "Content-Type": "application/json",
    }


def _message(identifier: int, name: str) -> dict[str, object]:
    """Roep uitsluitend een bestaande read-only tool aan."""
    return {
        "jsonrpc": "2.0",
        "id": identifier,
        "method": "tools/call",
        "params": {"name": name, "arguments": {}},
    }


def test_authenticated_mcp_asgi_latency_and_session_fail_closed(tmp_path: Path) -> None:
    """Meet een klein read-only monster en toets auth/sessiebinding.

    Elke respons moet dezelfde request-id teruggeven. We stellen bewust geen
    maximumduur: variërende CI-belasting mag een geldige build niet afkeuren.
    """
    project = tmp_path / "project"
    project.mkdir()
    app = create_app(
        settings=_settings(tmp_path),
        registry=ProjectRegistry(
            projects={
                "demo": ProjectConfig(
                    display_name="Demo", repository="example/demo", root=project
                )
            }
        ),
    )
    headers = _headers()
    measurements_ns: list[int] = []
    with TestClient(app, base_url="https://mcp.example.invalid") as client:
        unauthorized = client.post(
            "/mcp",
            headers={key: value for key, value in headers.items() if key != "Authorization"},
            json={"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
        )
        assert unauthorized.status_code == 401

        initialized = client.post(
            "/mcp",
            headers=headers,
            json={
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2025-11-25",
                    "capabilities": {},
                    "clientInfo": {"name": "faster13-isolated", "version": "1"},
                },
            },
        )
        assert initialized.status_code == 200
        session = initialized.headers["mcp-session-id"]
        headers["Mcp-Session-Id"] = session

        notified = client.post(
            "/mcp",
            headers=headers,
            json={"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}},
        )
        assert notified.status_code == 202

        for request_id in range(10, 16):
            started = time.perf_counter_ns()
            reply = client.post("/mcp", headers=headers, json=_message(request_id, "safety_status"))
            measurements_ns.append(time.perf_counter_ns() - started)
            assert reply.status_code == 200
            event = next(line for line in reply.text.splitlines() if line.startswith("data: "))
            payload = json.loads(event.removeprefix("data: "))
            assert payload["id"] == request_id
            assert payload["result"]["isError"] is False

        stale_headers = {**headers, "Mcp-Session-Id": "unknown-session-faster13"}
        stale = client.post(
            "/mcp", headers=stale_headers, json=_message(20, "safety_status")
        )
        assert 400 <= stale.status_code < 500

        # Een foute sessie mag de geldige bestaande sessie niet ongeldig maken.
        surviving = client.post(
            "/mcp", headers=headers, json=_message(21, "safety_status")
        )
        assert surviving.status_code == 200

    # Alleen lokale samples controleren; publiceer geen ongegronde RTT-claims.
    assert len(measurements_ns) == 6
    assert min(measurements_ns) > 0
    assert statistics.median(measurements_ns) > 0


def test_native_authenticated_tcp_baseline(tmp_path: Path, capsys) -> None:
    """Measure the existing MCP client and real app over disposable loopback TCP.

    The timings describe this isolated process only, with no performance gate.
    They are not the physical runner, tunnel, Fabric, or work-unit latency.
    """
    project = tmp_path / "tcp-project"
    project.mkdir()
    registry = ProjectRegistry(
        projects={
            "demo": ProjectConfig(
                display_name="Demo", repository="example/demo", root=project
            )
        }
    )
    samples_ns: list[int] = []
    warmup = 3
    repetitions = 30
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        endpoint = f"http://127.0.0.1:{listener.getsockname()[1]}/mcp"
        settings = replace(
            _settings(tmp_path), resource_url=endpoint, rate_limit_per_minute=120
        )
        app = create_app(settings=settings, registry=registry, secret_values={})
        server = uvicorn.Server(
            uvicorn.Config(
                app, log_level="critical", access_log=False, lifespan="on",
                timeout_graceful_shutdown=2,
            )
        )
        thread = threading.Thread(
            target=server.run, kwargs={"sockets": [listener]}, daemon=True
        )
        thread.start()
        try:
            deadline = time.monotonic() + 10
            while not server.started and thread.is_alive() and time.monotonic() < deadline:
                time.sleep(0.01)
            assert server.started and thread.is_alive()

            config = LocalMCPConfig(
                endpoint=endpoint, bearer_token="x" * 32, request_timeout_seconds=5
            )
            allowed = frozenset({"safety_status"})
            client = LocalMCPClient(config, allowed_tools=allowed)
            client.initialize()
            for _ in range(warmup):
                expected = client._call_tool("safety_status", {})
                assert isinstance(expected, dict)
                assert expected["retention_confirmed"] is True
            cpu_start = time.process_time_ns()
            wall_start = time.perf_counter_ns()
            for _ in range(repetitions):
                start = time.perf_counter_ns()
                result = client._call_tool("safety_status", {})
                samples_ns.append(time.perf_counter_ns() - start)
                assert result == expected
            wall_ns = time.perf_counter_ns() - wall_start
            cpu_ns = time.process_time_ns() - cpu_start

            # The actual client checks JSON-RPC response IDs. Negative calls
            # must not add an execution audit entry or replay the request.
            with pytest.raises(BridgeExecutionAdapterError, match="unsupported tool"):
                client._call_tool("not_allowlisted", {})
            wrong_token = LocalMCPClient(
                replace(config, bearer_token="y" * 32), allowed_tools=allowed
            )
            with pytest.raises(BridgeExecutionAdapterError):
                wrong_token._call_tool("safety_status", {})
            client._session_id = "unknown-session-native-fastpath"
            with pytest.raises(BridgeExecutionAdapterError):
                client._call_tool("safety_status", {})

            # Explicit fresh session, not an automatic retry of the failed call.
            fresh = LocalMCPClient(config, allowed_tools=allowed)
            assert fresh._call_tool("safety_status", {}) == expected
        finally:
            server.should_exit = True
            thread.join(timeout=10)
            assert not thread.is_alive(), "disposable MCP server failed to stop"

    audit = [
        json.loads(line)
        for line in settings.audit_log.read_text(encoding="utf-8").splitlines()
    ]
    successful = [row for row in audit if row["tool"] == "safety_status"]
    assert len(successful) == warmup + repetitions + 1
    assert all(row["result"] == "ok" for row in successful)
    assert len({row["request_id"] for row in successful}) == len(successful)
    assert len(samples_ns) == repetitions and min(samples_ns) > 0
    assert wall_ns > 0 and cpu_ns >= 0
    ordered = sorted(samples_ns)
    metrics = {
        "scope": "disposable_actual_mcp_loopback_not_production",
        "calls": repetitions,
        "warmup_calls": warmup,
        "p50_ms": statistics.median(samples_ns) / 1_000_000,
        "p95_ms": ordered[math.ceil(0.95 * repetitions) - 1] / 1_000_000,
        "p99_ms": ordered[math.ceil(0.99 * repetitions) - 1] / 1_000_000,
        "calls_per_second": repetitions * 1_000_000_000 / wall_ns,
        "same_process_cpu_ms_per_call": cpu_ns / repetitions / 1_000_000,
        "decoded_result_json_bytes": len(
            json.dumps(expected, separators=(",", ":")).encode("utf-8")
        ),
        "audit_count": len(successful),
    }
    # Print only bounded numeric results; no endpoint, token or request IDs.
    with capsys.disabled():
        print("FASTER13_NATIVE_TCP=" + json.dumps(metrics, sort_keys=True))
