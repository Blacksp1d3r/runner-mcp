"""FASTER-13: isolated ASGI and actual loopback TCP tests of the existing MCP app.

Temporary registries, synthetic bearer and ephemeral loopback sockets only.
Measurements are disposable test-process observations, not production latency
or timing gates. No active runner, Fabric worker or provider is contacted.
"""

from __future__ import annotations

import http.client
import json
import math
import multiprocessing
import os
import socket
import statistics
import sys
import threading
import time
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import Request

import pytest
import uvicorn
from starlette.testclient import TestClient
from uvicorn.protocols.http.h11_impl import H11Protocol

from runner_mcp import bridge_mcp_executor
from runner_mcp.bridge_mcp_executor import LocalMCPClient, LocalMCPConfig
from runner_mcp.bridge_processor import BridgeExecutionAdapterError
from runner_mcp.config import ProjectConfig, ProjectRegistry
from runner_mcp.config import TestProfile as RunnerTestProfile
from runner_mcp.fastpath_benchmark import summarize
from runner_mcp.http_middleware import TraceContext, _trace_context, parse_traceparent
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


@contextmanager
def _native_tcp_server(
    tmp_path: Path, *, http_protocol: str | type = "auto", bind_mode: str = "prebound_tcp",
    inherited_listener: socket.socket | None = None,
    with_test_profile: bool = False,
) -> Iterator[tuple[str, Settings]]:
    """Use a correctly typed TCP socket or the normal Uvicorn bind path.

    The proto=0 variant is intentionally retained only as a diagnostic control.
    """
    assert bind_mode in {"prebound_tcp", "prebound_unspecified", "uvicorn_bind"}
    project = tmp_path / "tcp-project"
    project.mkdir()
    profiles = {}
    if with_test_profile:
        profiles["quick"] = RunnerTestProfile(
            argv=[
                sys.executable, "-c",
                "import time; time.sleep(0.10); print('faster13-local-job')",
            ],
            timeout_seconds=5,
            max_log_bytes=4096,
        )
    registry = ProjectRegistry(
        projects={
            "demo": ProjectConfig(
                display_name="Demo", repository="example/demo", root=project,
                test_profiles=profiles,
            )
        }
    )
    proto = 0 if bind_mode == "prebound_unspecified" else socket.IPPROTO_TCP
    assert inherited_listener is None or bind_mode == "prebound_tcp"
    with (
        inherited_listener if inherited_listener is not None
        else socket.socket(socket.AF_INET, socket.SOCK_STREAM, proto)
    ) as listener:
        if inherited_listener is None:
            listener.bind(("127.0.0.1", 0))
            listener.listen()
        assert listener.getsockname()[0] == "127.0.0.1"
        assert listener.proto == proto
        port = listener.getsockname()[1]
        endpoint = f"http://127.0.0.1:{port}/mcp"
        settings = replace(
            _settings(tmp_path), resource_url=endpoint, rate_limit_per_minute=120,
            test_jobs_root=tmp_path / "jobs" if with_test_profile else None,
            operator_stop_file=tmp_path / "operator.stop" if with_test_profile else None,
            max_test_jobs=1 if with_test_profile else 2,
        )
        app = create_app(settings=settings, registry=registry, secret_values={})
        server = uvicorn.Server(
            uvicorn.Config(
                app, log_level="critical", access_log=False, lifespan="on",
                timeout_graceful_shutdown=2, http=http_protocol,
                host="127.0.0.1", port=port, proxy_headers=False,
            )
        )
        run_kwargs = {"sockets": [listener]}
        if bind_mode == "uvicorn_bind":
            # Release the temporary reservation so Uvicorn binds its own socket.
            # If another process wins the port, startup must fail; never connect
            # before this exact server has reported and verified its own bind.
            listener.close()
            run_kwargs = {}
        thread = threading.Thread(target=server.run, kwargs=run_kwargs, daemon=True)
        thread.start()
        try:
            deadline = time.monotonic() + 10
            while not server.started and thread.is_alive() and time.monotonic() < deadline:
                time.sleep(0.01)
            assert server.started and thread.is_alive()
            assert len(server.servers) == 1
            assert len(server.servers[0].sockets) == 1
            assert server.servers[0].sockets[0].getsockname() == ("127.0.0.1", port)

            yield endpoint, settings
        finally:
            server.should_exit = True
            thread.join(timeout=10)
            assert not thread.is_alive(), "disposable MCP server failed to stop"


def test_native_authenticated_tcp_baseline(tmp_path: Path, capsys) -> None:
    """Measure the existing MCP client and real app over disposable loopback TCP.

    The timings describe this isolated process only, with no performance gate.
    They are not the physical runner, tunnel, Fabric, or work-unit latency.
    """
    samples_ns: list[int] = []
    warmup = 3
    repetitions = 30
    with _native_tcp_server(tmp_path) as (endpoint, settings):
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


class _CountedHTTPConnection(http.client.HTTPConnection):
    """Count actual TCP connect attempts within the test fixture."""

    connections = 0

    def connect(self) -> None:
        self.connections += 1
        super().connect()


class _LoopbackReuseTransport:
    """Test-only fixed-endpoint opener; not a production transport."""

    def __init__(self, endpoint: str) -> None:
        parsed = urlsplit(endpoint)
        assert parsed.scheme == "http" and parsed.hostname == "127.0.0.1"
        assert parsed.port is not None and parsed.path == "/mcp"
        assert not parsed.query and not parsed.fragment
        assert not parsed.username and not parsed.password
        self.endpoint = endpoint
        self.connection = _CountedHTTPConnection(parsed.hostname, parsed.port)

    def close(self) -> None:
        self.connection.close()

    def open(self, request: Request, *, timeout: float) -> http.client.HTTPResponse:
        assert request.full_url == self.endpoint and request.get_method() == "POST"
        assert isinstance(request.data, bytes)
        self.connection.timeout = timeout
        if self.connection.sock is not None:
            self.connection.sock.settimeout(timeout)
        self.connection.request(
            "POST", "/mcp", body=request.data, headers=dict(request.header_items())
        )
        response = self.connection.getresponse()
        if not 200 <= response.status < 300:
            error = HTTPError(
                request.full_url, response.status, response.reason, response.headers, None
            )
            response.close()
            self.connection.close()
            raise error
        return response


@pytest.mark.parametrize("bind_mode", ["prebound_tcp", "uvicorn_bind"])
def test_native_paired_http_reuse(tmp_path: Path, monkeypatch, capsys, bind_mode: str) -> None:
    """Compare only the HTTP opener on the same genuine read-only MCP app.

    Keep the real LocalMCPClient framing, authentication, session checks and
    response parser. This test does not add an executable production path.
    """
    samples: dict[str, list[int]] = {"fresh_tcp": [], "reused_tcp": []}
    cpu_samples: dict[str, list[int]] = {"fresh_tcp": [], "reused_tcp": []}
    repetitions = 20
    warmup = 3
    with _native_tcp_server(tmp_path, bind_mode=bind_mode) as (endpoint, settings):
        config = LocalMCPConfig(
            endpoint=endpoint, bearer_token="x" * 32, request_timeout_seconds=5
        )
        allowed = frozenset({"safety_status"})
        clients = {
            "fresh_tcp": LocalMCPClient(config, allowed_tools=allowed),
            "reused_tcp": LocalMCPClient(config, allowed_tools=allowed),
        }
        transport = _LoopbackReuseTransport(endpoint)

        def call(label: str, *, measured: bool = False) -> object:
            with monkeypatch.context() as patch:
                if label == "reused_tcp":
                    patch.setattr(bridge_mcp_executor, "_open_local_mcp_request", transport.open)
                cpu_start = time.process_time_ns()
                start = time.perf_counter_ns()
                result = clients[label]._call_tool("safety_status", {})
                elapsed = time.perf_counter_ns() - start
                cpu_ns = time.process_time_ns() - cpu_start
                if measured:
                    samples[label].append(elapsed)
                    cpu_samples[label].append(cpu_ns)
                return result

        try:
            for _ in range(warmup):
                expected = call("fresh_tcp")
                assert isinstance(expected, dict)
                assert expected["retention_confirmed"] is True
                assert call("reused_tcp") == expected
            for index in range(repetitions):
                order = ("fresh_tcp", "reused_tcp")
                if index % 2:
                    order = tuple(reversed(order))
                for label in order:
                    assert call(label, measured=True) == expected
            # A reused connection must be real, not only a retained MCP session.
            connection_count = transport.connection.connections
            assert connection_count == 1

            with monkeypatch.context() as patch:
                patch.setattr(bridge_mcp_executor, "_open_local_mcp_request", transport.open)
                clients["reused_tcp"]._session_id = "unknown-paired-native-session"
                with pytest.raises(BridgeExecutionAdapterError):
                    clients["reused_tcp"]._call_tool("safety_status", {})
                fresh = LocalMCPClient(config, allowed_tools=allowed)
                assert fresh._call_tool("safety_status", {}) == expected
        finally:
            transport.close()

    audit = [
        json.loads(line)
        for line in settings.audit_log.read_text(encoding="utf-8").splitlines()
    ]
    successful = [row for row in audit if row["tool"] == "safety_status"]
    assert len(successful) == 2 * (warmup + repetitions) + 1
    assert all(row["result"] == "ok" for row in successful)
    assert len({row["request_id"] for row in successful}) == len(successful)
    size = len(json.dumps(expected, separators=(",", ":")).encode("utf-8"))
    metrics = {
        "scope": "paired_native_mcp_disposable_loopback_not_production",
        "bind_mode": bind_mode,
        "pairs": repetitions,
        "warmup_per_transport": warmup,
        "reused_tcp_connections_before_stale": connection_count,
        "audit_count": len(successful),
        "decoded_result_json_bytes": size,
        "modes": {},
    }
    for label, durations in samples.items():
        assert len(durations) == repetitions and min(durations) > 0
        metrics["modes"][label] = {
            **summarize(durations, sum(durations), bytes_per_call=size),
            "same_process_cpu_ns_per_call": statistics.mean(cpu_samples[label]),
        }
    # Calls/s is based on summed call durations, not the interleaved wall run.
    with capsys.disabled():
        print("FASTER13_PAIRED_NATIVE_TCP=" + json.dumps(metrics, sort_keys=True))


class _TimedHTTPResponse(http.client.HTTPResponse):
    """Observe the existing HTTP body read without changing response framing."""

    body_read_ns = 0

    def read(self, amt=None):
        started = time.perf_counter_ns()
        try:
            return super().read(amt)
        finally:
            self.body_read_ns += time.perf_counter_ns() - started


class _DiagnosticReuseTransport(_LoopbackReuseTransport):
    """Observe actual socket options and split headers/body timing."""

    def __init__(self, endpoint: str, *, quickack: bool) -> None:
        super().__init__(endpoint)
        self.connection.response_class = _TimedHTTPResponse
        self.quickack = quickack
        self.last_response: _TimedHTTPResponse | None = None
        self.headers_ns = 0
        self.client_nodelay: int | None = None
        self.quickack_applied = False

    def open(self, request: Request, *, timeout: float) -> http.client.HTTPResponse:
        started = time.perf_counter_ns()
        response = super().open(request, timeout=timeout)
        self.headers_ns = time.perf_counter_ns() - started
        assert isinstance(response, _TimedHTTPResponse)
        self.last_response = response
        sock = self.connection.sock
        assert sock is not None
        self.client_nodelay = sock.getsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY)
        if self.quickack:
            # Linux QUICKACK is a per-event hint, not a persistent setting.
            # Change only the disposable receiving socket after response headers.
            sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_QUICKACK, 1)
            self.quickack_applied = True
        return response


@pytest.mark.skipif(not hasattr(socket, "TCP_QUICKACK"), reason="Linux TCP_QUICKACK unavailable")
@pytest.mark.parametrize("bind_mode", ["prebound_unspecified", "prebound_tcp", "uvicorn_bind"])
def test_native_tcp_delayed_ack_diagnostic(
    tmp_path: Path, monkeypatch, capsys, bind_mode: str
) -> None:
    """Localize the observed plateau with actual socket and response-stage evidence.

    Use the same real H11 application for both modes. The only intervention is
    an explicit client QUICKACK hint after headers on the disposable socket.
    Timing has no pass/fail threshold: absence of benefit is a valid result.
    """
    server_nodelay: list[int] = []

    class ObservedH11Protocol(H11Protocol):
        def connection_made(self, transport) -> None:
            super().connection_made(transport)
            sock = transport.get_extra_info("socket")
            assert sock is not None
            server_nodelay.append(sock.getsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY))

    labels = ("default", "quickack_after_headers")
    repetitions = 20
    warmup = 2
    timings: dict[str, dict[str, list[int]]] = {
        label: {"total": [], "headers": [], "body": []} for label in labels
    }
    framing: dict[str, set[tuple[str, bool]]] = {label: set() for label in labels}
    with _native_tcp_server(
        tmp_path, http_protocol=ObservedH11Protocol, bind_mode=bind_mode
    ) as (endpoint, settings):
        config = LocalMCPConfig(
            endpoint=endpoint, bearer_token="x" * 32, request_timeout_seconds=5
        )
        allowed = frozenset({"safety_status"})
        clients = {label: LocalMCPClient(config, allowed_tools=allowed) for label in labels}
        transports = {
            label: _DiagnosticReuseTransport(endpoint, quickack=(label != "default"))
            for label in labels
        }

        def call(label: str, *, measured: bool = False) -> object:
            transport = transports[label]
            with monkeypatch.context() as patch:
                patch.setattr(bridge_mcp_executor, "_open_local_mcp_request", transport.open)
                started = time.perf_counter_ns()
                result = clients[label]._call_tool("safety_status", {})
                elapsed = time.perf_counter_ns() - started
            response = transport.last_response
            assert response is not None
            assert transport.client_nodelay in {0, 1}
            assert response.body_read_ns > 0
            if measured:
                timings[label]["total"].append(elapsed)
                timings[label]["headers"].append(transport.headers_ns)
                timings[label]["body"].append(response.body_read_ns)
                framing[label].add(
                    (response.headers.get_content_type(), bool(response.chunked))
                )
            return result

        try:
            for _ in range(warmup):
                expected = call("default")
                assert isinstance(expected, dict)
                assert expected["retention_confirmed"] is True
                assert call("quickack_after_headers") == expected
            for index in range(repetitions):
                order = labels if index % 2 == 0 else tuple(reversed(labels))
                for label in order:
                    assert call(label, measured=True) == expected
            assert all(t.connection.connections == 1 for t in transports.values())
            assert not transports["default"].quickack_applied
            assert transports["quickack_after_headers"].quickack_applied
            client_nodelay = {
                label: transport.client_nodelay for label, transport in transports.items()
            }
        finally:
            for transport in transports.values():
                transport.close()

    # Two accepted sockets, one per client; neither may silently reconnect.
    assert len(server_nodelay) == 2 and all(value in {0, 1} for value in server_nodelay)
    if bind_mode != "prebound_unspecified":
        assert server_nodelay == [1, 1], "proper TCP sockets must enable NODELAY"
    audit = [
        json.loads(line)
        for line in settings.audit_log.read_text(encoding="utf-8").splitlines()
    ]
    successful = [row for row in audit if row["tool"] == "safety_status"]
    assert len(successful) == 2 * (warmup + repetitions)
    assert all(row["result"] == "ok" for row in successful)
    assert len({row["request_id"] for row in successful}) == len(successful)
    assert framing["default"] == framing["quickack_after_headers"]
    metrics = {
        "scope": "native_disposable_h11_socket_diagnostic_not_production",
        "bind_mode": bind_mode,
        "pairs": repetitions,
        "audit_count": len(successful),
        "server_nodelay": server_nodelay,
        "client_nodelay": client_nodelay,
        "response_framing": sorted(framing["default"]),
        "modes": {},
    }
    for label, stages in timings.items():
        metrics["modes"][label] = {}
        for stage, durations in stages.items():
            assert len(durations) == repetitions and min(durations) > 0
            metrics["modes"][label][stage] = summarize(
                durations, sum(durations), bytes_per_call=0
            )
    with capsys.disabled():
        print("FASTER13_NATIVE_ACK_DIAGNOSTIC=" + json.dumps(metrics, sort_keys=True))


def test_native_stateless_http_opener_qualification(tmp_path: Path, monkeypatch, capsys) -> None:
    """Compare the unchanged full opener to the actual optimized HTTP route.

    Same app, normal Uvicorn bind, fresh TCP per request, no shared opener.
    The actual native client, bearer checks, response validation and durable
    audit remain unchanged. Timing is descriptive, not a CI threshold.
    """
    accepted: list[int] = []

    class ObservedH11Protocol(H11Protocol):
        def connection_made(self, transport) -> None:
            super().connection_made(transport)
            sock = transport.get_extra_info("socket")
            assert sock is not None
            accepted.append(sock.getsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY))

    labels = ("full_opener", "http_only")
    samples: dict[str, list[int]] = {label: [] for label in labels}
    cpu_samples: dict[str, list[int]] = {label: [] for label in labels}
    repetitions = 20
    warmup = 3
    with _native_tcp_server(
        tmp_path, http_protocol=ObservedH11Protocol, bind_mode="uvicorn_bind"
    ) as (endpoint, settings):
        config = LocalMCPConfig(
            endpoint=endpoint, bearer_token="x" * 32, request_timeout_seconds=5
        )
        allowed = frozenset({"safety_status"})
        clients = {label: LocalMCPClient(config, allowed_tools=allowed) for label in labels}

        def full_opener(request: Request, *, timeout: float):
            return bridge_mcp_executor._private_loopback_opener().open(request, timeout=timeout)

        def call(label: str, *, measured: bool = False) -> object:
            with monkeypatch.context() as patch:
                if label == "full_opener":
                    patch.setattr(bridge_mcp_executor, "_open_local_mcp_request", full_opener)
                cpu_start = time.process_time_ns()
                start = time.perf_counter_ns()
                result = clients[label]._call_tool("safety_status", {})
                elapsed = time.perf_counter_ns() - start
                cpu_ns = time.process_time_ns() - cpu_start
            if measured:
                samples[label].append(elapsed)
                cpu_samples[label].append(cpu_ns)
            return result

        for _ in range(warmup):
            expected = call("full_opener")
            assert isinstance(expected, dict)
            assert expected["retention_confirmed"] is True
            assert call("http_only") == expected
        for index in range(repetitions):
            order = labels if index % 2 == 0 else tuple(reversed(labels))
            for label in order:
                assert call(label, measured=True) == expected

    audit = [
        json.loads(line)
        for line in settings.audit_log.read_text(encoding="utf-8").splitlines()
    ]
    successful = [row for row in audit if row["tool"] == "safety_status"]
    assert len(successful) == 2 * (warmup + repetitions)
    assert all(row["result"] == "ok" for row in successful)
    assert len({row["request_id"] for row in successful}) == len(successful)
    # Two handshake requests per client, plus one new connection per read.
    assert len(accepted) == len(successful) + 4
    assert all(value == 1 for value in accepted)
    size = len(json.dumps(expected, separators=(",", ":")).encode("utf-8"))
    metrics = {
        "scope": "native_stateless_http_opener_disposable_not_production",
        "pairs": repetitions,
        "audit_count": len(successful),
        "accepted_tcp_connections": len(accepted),
        "modes": {},
    }
    for label, durations in samples.items():
        assert len(durations) == repetitions and min(durations) > 0
        metrics["modes"][label] = {
            **summarize(durations, sum(durations), bytes_per_call=size),
            "same_process_cpu_ns_per_call": statistics.mean(cpu_samples[label]),
        }
    with capsys.disabled():
        print("FASTER13_NATIVE_HTTP_OPENER=" + json.dumps(metrics, sort_keys=True))


def _serve_native_restart_generation(
    tmp_path: Path, listener: socket.socket, ready, stop, with_test_profile: bool
) -> None:
    """Spawn target: a fresh real MCP app and session manager, not a mock server."""
    try:
        with _native_tcp_server(
            tmp_path, inherited_listener=listener, with_test_profile=with_test_profile
        ) as (endpoint, _):
            ready.send((os.getpid(), endpoint))
            assert stop.wait(60 if with_test_profile else 40), "parent did not stop disposable generation"
    finally:
        ready.close()


@contextmanager
def _spawn_native_restart_generation(
    tmp_path: Path, listener: socket.socket, *, with_test_profile: bool = False
) -> Iterator[tuple[int, str]]:
    """The parent retains only the test-owned listening socket across generations."""
    tmp_path.mkdir()
    ctx = multiprocessing.get_context("spawn")
    receive, send = ctx.Pipe(duplex=False)
    stop = ctx.Event()
    process = ctx.Process(
        target=_serve_native_restart_generation,
        args=(tmp_path, listener, send, stop, with_test_profile),
    )
    process.start()
    send.close()
    forced_stop = False
    try:
        assert receive.poll(20), "disposable generation failed to become ready"
        pid, endpoint = receive.recv()
        assert process.is_alive() and pid == process.pid and pid != os.getpid()
        assert endpoint == f"http://127.0.0.1:{listener.getsockname()[1]}/mcp"
        yield pid, endpoint
    finally:
        receive.close()
        stop.set()
        process.join(15)
        if process.is_alive():
            forced_stop = True
            process.terminate()
            process.join(5)
        if process.is_alive():
            process.kill()
            process.join(5)
        assert not process.is_alive(), "disposable generation failed to stop"
        exitcode = process.exitcode
        process.close()
        assert not forced_stop and exitcode == 0


def test_native_same_client_process_restart_requires_verified_reconnect(
    tmp_path: Path, monkeypatch, capsys
) -> None:
    """Two real application processes; one client; no automatic stale-call replay.

    Preserve the same test-owned TCP endpoint without a port race. The parent
    owns the listener, never an MCP server. Only the separately spawned
    generation accepts and handles requests. This models process replacement,
    not a physical reboot or an installed-service rollout.
    """
    original_open = bridge_mcp_executor._open_local_mcp_request
    observed: list[dict[str, object]] = []

    def observe(request: Request, *, timeout: float):
        assert isinstance(request.data, bytes)
        payload = json.loads(request.data)
        row = {
            "method": payload["method"],
            "name": payload.get("params", {}).get("name"),
            "session": request.get_header("Mcp-session-id"),
            "id": payload.get("id"),
        }
        observed.append(row)
        try:
            response = original_open(request, timeout=timeout)
        except HTTPError as error:
            row["status"] = error.code
            row["instance"] = error.headers.get("X-Runner-MCP-Instance-ID")
            raise
        row["status"] = response.status
        row["instance"] = response.headers.get("X-Runner-MCP-Instance-ID")
        row["request_id"] = response.headers.get("X-Request-ID")
        return response

    monkeypatch.setattr(bridge_mcp_executor, "_open_local_mcp_request", observe)
    old_dir, new_dir = tmp_path / "old", tmp_path / "new"
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM, socket.IPPROTO_TCP) as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        with _spawn_native_restart_generation(old_dir, listener) as (old_pid, endpoint):
            config = LocalMCPConfig(
                endpoint=endpoint, bearer_token="x" * 32, request_timeout_seconds=5
            )
            client = LocalMCPClient(config, allowed_tools=frozenset({"safety_status"}))
            expected = client._call_tool("safety_status", {})
            assert isinstance(expected, dict)
            assert expected["retention_confirmed"] is True
            old_session = client._session_id
            assert old_session is not None
            assert len(observed) == 3
            old_instance = observed[-1]["instance"]
            assert isinstance(old_instance, str) and old_instance
            assert all(row["instance"] == old_instance for row in observed)

        with _spawn_native_restart_generation(new_dir, listener) as (new_pid, new_endpoint):
            assert new_pid != old_pid and new_endpoint == endpoint
            # Genuine stale server-side session, no artificial client state edit.
            with pytest.raises(
                BridgeExecutionAdapterError,
                match="MCP_SESSION_STALE_EFFECT_UNKNOWN_RECONNECT_REQUIRED",
            ):
                client._call_tool("safety_status", {})
            assert len(observed) == 4, "failed request must not be automatically replayed"
            stale = observed[-1]
            assert stale["method"] == "tools/call" and stale["name"] == "safety_status"
            assert stale["session"] == old_session and stale["status"] == 404
            new_instance = stale["instance"]
            assert isinstance(new_instance, str) and new_instance != old_instance
            assert client._session_id is None
            assert client._requires_verified_reconnect is True
            assert not client._initialized and client.peer_build_identity is None
            assert client.peer_tool_names == ()

            # Explicit next call uses the SAME client, with real tools/list and
            # build_identity schema comparison before the intended tool call.
            assert client._call_tool("safety_status", {}) == expected
            assert client._initialized and not client._requires_verified_reconnect
            assert client._session_id not in {None, old_session}
            identity = client.peer_build_identity
            assert identity is not None and identity["component_id"] == "runner-mcp"
            assert isinstance(identity["interface_schema_digest"], str)
            assert {"build_identity", "safety_status"}.issubset(client.peer_tool_names)
            assert all(row["instance"] == new_instance for row in observed[3:])

    assert [(row["method"], row["name"]) for row in observed] == [
        ("initialize", None),
        ("notifications/initialized", None),
        ("tools/call", "safety_status"),
        ("tools/call", "safety_status"),
        ("initialize", None),
        ("notifications/initialized", None),
        ("tools/list", None),
        ("tools/call", "build_identity"),
        ("tools/call", "safety_status"),
    ]
    assert observed[4]["session"] is None
    assert all(row["session"] == client._session_id for row in observed[5:])
    request_ids = [row["id"] for row in observed if row["id"] is not None]
    assert len(set(request_ids)) == len(request_ids)
    for directory, successful_request in ((old_dir, observed[2]), (new_dir, observed[-1])):
        audit = [
            json.loads(line)
            for line in (directory / "audit.jsonl").read_text(encoding="utf-8").splitlines()
        ]
        calls = [row for row in audit if row["tool"] == "safety_status"]
        assert len(calls) == 1 and calls[0]["result"] == "ok"
        assert calls[0]["request_id"] == successful_request["request_id"]

    with capsys.disabled():
        print("FASTER13_NATIVE_RESTART=PASS generations=2 stale_requests=1 "
              "verified_reconnects=1 successful_audits=2 automatic_replays=0")


class _MeasuredResponse:
    """Pass through the genuine HTTP response and count transfer-decoded body bytes."""

    def __init__(self, response, observation: dict[str, object]) -> None:
        self.response = response
        self.headers = response.headers
        self.observation = observation

    def __enter__(self):
        self.response.__enter__()
        return self

    def __exit__(self, *args):
        return self.response.__exit__(*args)

    def read(self, size=-1):
        body = self.response.read(size)
        self.observation["response_body_bytes"] = len(body)
        return body


def test_native_local_job_wall_time(tmp_path: Path, monkeypatch, capsys) -> None:
    """Measure an actual predefined disposable test job, not a Fabric work unit.

    Alternate full and optimized HTTP openers using the same app, fixed profile,
    queue, audit, 500ms polling and verified output. Exclude handshake and final
    log retrieval from submit-to-terminal latency. No timing threshold.
    """
    original_open = bridge_mcp_executor._open_local_mcp_request
    labels = ("full_opener", "http_only")
    pairs = 6
    poll_interval = 0.5
    measurements: dict[str, list[dict[str, object]]] = {label: [] for label in labels}
    observed: list[dict[str, object]] = []
    jobs: set[str] = set()
    generation = tmp_path / "local-job"

    def full_open(request: Request, *, timeout: float):
        return bridge_mcp_executor._private_loopback_opener().open(request, timeout=timeout)

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM, socket.IPPROTO_TCP) as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        with _spawn_native_restart_generation(
            generation, listener, with_test_profile=True
        ) as (_, endpoint):
            config = LocalMCPConfig(
                endpoint=endpoint, bearer_token="x" * 32, request_timeout_seconds=5
            )
            allowed = frozenset({"run_tests", "job_status", "get_test_log", "queue_status"})
            clients = {label: LocalMCPClient(config, allowed_tools=allowed) for label in labels}
            for label, client in clients.items():
                with monkeypatch.context() as patch:
                    if label == "full_opener":
                        patch.setattr(bridge_mcp_executor, "_open_local_mcp_request", full_open)
                    client.initialize()

            def run_job(label: str, sequence: int) -> None:
                client = clients[label]
                trace = TraceContext(f"{sequence + 1:032x}", "1" * 16, "01")
                rows: list[dict[str, object]] = []

                def observe(request: Request, *, timeout: float):
                    assert isinstance(request.data, bytes)
                    assert request.get_header("Traceparent") == trace.traceparent
                    payload = json.loads(request.data)
                    assert payload["method"] == "tools/call"
                    opener = full_open if label == "full_opener" else original_open
                    response = opener(request, timeout=timeout)
                    assert response.status == 200
                    returned = parse_traceparent(response.headers.get("traceparent"))
                    assert returned is not None
                    assert returned.trace_id == trace.trace_id
                    assert returned.parent_id != trace.parent_id
                    assert returned.trace_flags == trace.trace_flags
                    row = {
                        "tool": payload["params"]["name"],
                        "request_body_bytes": len(request.data),
                        "request_id": response.headers.get("X-Request-ID"),
                    }
                    rows.append(row)
                    return _MeasuredResponse(response, row)

                token = _trace_context.set(trace)
                try:
                    with monkeypatch.context() as patch:
                        patch.setattr(bridge_mcp_executor, "_open_local_mcp_request", observe)
                        started_ns = time.perf_counter_ns()
                        initial = client._call_tool(
                            "run_tests", {"project": "demo", "suite": "quick"}
                        )
                        submitted_ns = time.perf_counter_ns()
                        assert initial["status"] in {"queued", "claimed", "running"}
                        job_id = initial["job_id"]
                        assert job_id not in jobs
                        jobs.add(job_id)
                        deadline = time.monotonic() + 10
                        poll_calls = 0
                        while True:
                            result = client._call_tool("job_status", {"job_id": job_id})
                            poll_calls += 1
                            if result["status"] not in {"queued", "claimed", "running"}:
                                break
                            assert time.monotonic() < deadline, "local test job did not complete"
                            time.sleep(poll_interval)
                        terminal_ns = time.perf_counter_ns()
                        seen_at = datetime.now(UTC)
                        assert result["job_id"] == job_id
                        assert result["project"] == "demo" and result["suite"] == "quick"
                        assert result["status"] == "passed" and result["exit_code"] == 0
                        assert result["log_truncated"] is False
                        created = datetime.fromisoformat(result["created_at"])
                        running = datetime.fromisoformat(result["started_at"])
                        finished = datetime.fromisoformat(result["finished_at"])
                        assert created <= running <= finished <= seen_at
                        log = client._call_tool(
                            "get_test_log", {"job_id": job_id, "offset": 0, "length": 10}
                        )
                        assert log["content"] == "faster13-local-job\n" and log["eof"] is True
                    assert len(rows) == poll_calls + 2
                    assert all(isinstance(row.get("request_id"), str) for row in rows)
                    assert all(int(row["response_body_bytes"]) > 0 for row in rows)
                    measurements[label].append({
                        "total_ms": (terminal_ns - started_ns) / 1_000_000,
                        "submit_ms": (submitted_ns - started_ns) / 1_000_000,
                        "queue_ms": (running - created).total_seconds() * 1000,
                        "execution_ms": (finished - running).total_seconds() * 1000,
                        "terminal_to_observed_ms": (seen_at - finished).total_seconds() * 1000,
                        "poll_calls": poll_calls,
                        # Only run_tests/job_status bodies, not the excluded log read.
                        "request_body_bytes": sum(int(row["request_body_bytes"]) for row in rows[:-1]),
                        "response_body_bytes": sum(int(row["response_body_bytes"]) for row in rows[:-1]),
                    })
                    observed.extend(rows)
                finally:
                    _trace_context.reset(token)

            for index in range(pairs):
                order = labels if index % 2 == 0 else tuple(reversed(labels))
                for step, label in enumerate(order):
                    run_job(label, index * 2 + step)
            queue = clients["http_only"]._call_tool("queue_status", {})
            assert queue["queued_jobs"] == 0

    assert len(jobs) == pairs * 2
    audit = [
        json.loads(line)
        for line in (generation / "audit.jsonl").read_text(encoding="utf-8").splitlines()
    ]
    relevant = [
        row for row in audit if row["tool"] in {"run_tests", "job_status", "get_test_log"}
    ]
    assert len(relevant) == len(observed)
    assert {row["request_id"] for row in relevant} == {row["request_id"] for row in observed}
    assert len({row["request_id"] for row in relevant}) == len(relevant)
    assert sum(row["tool"] == "run_tests" for row in relevant) == pairs * 2
    assert all(
        row["result"] == ("started" if row["tool"] == "run_tests" else "ok")
        for row in relevant
    )
    # Durable final status readback independent of the client's tool response.
    for job_id in jobs:
        persisted = json.loads((generation / "jobs" / f"{job_id}.json").read_text())
        assert persisted["job_id"] == job_id and persisted["status"] == "passed"
        assert persisted["exit_code"] == 0

    metrics = {
        "scope": "disposable_local_test_job_not_fabric_or_model_work_unit",
        "pairs": pairs,
        "poll_interval_ms": 500,
        "successful_jobs": len(jobs),
        "audit_count": len(relevant),
        "trace_correlation_count": len(observed),
        "body_byte_scope": "HTTP bodies transfer-decoded, excluding headers/chunk framing",
        "modes": {},
    }
    for label, samples in measurements.items():
        assert len(samples) == pairs
        metrics["modes"][label] = {
            key + "_median": statistics.median([row[key] for row in samples])
            for key in samples[0]
        }
        metrics["modes"][label]["total_ms_samples"] = [row["total_ms"] for row in samples]
    with capsys.disabled():
        print("FASTER13_NATIVE_LOCAL_JOB=" + json.dumps(metrics, sort_keys=True))
