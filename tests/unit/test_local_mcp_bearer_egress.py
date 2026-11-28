"""#590: local MCP bearer must never follow a proxy or HTTP redirect.

All tests run against in-memory urllib handles; no real socket or remote host.
"""
from __future__ import annotations

import io
import urllib.error
import urllib.request
import urllib.response
from email.message import Message

import pytest

from runner_mcp.bridge_mcp_executor import (
    LocalMCPClient,
    LocalMCPConfig,
    _NoLocalMCPRedirects,
    _open_local_mcp_request,
    _private_loopback_opener,
)
from runner_mcp.bridge_processor import BridgeExecutionAdapterError


@pytest.mark.parametrize("http_only", [False, True])
def test_fixed_local_mcp_opener_ignores_hostile_proxy_environment(
    monkeypatch, http_only,
) -> None:
    monkeypatch.setenv("HTTP_PROXY", "http://intermediary.example.invalid:8080")
    monkeypatch.setenv("HTTPS_PROXY", "http://intermediary.example.invalid:8443")
    monkeypatch.setenv("ALL_PROXY", "http://intermediary.example.invalid:3128")
    monkeypatch.setenv("NO_PROXY", "")
    monkeypatch.setattr(
        urllib.request, "getproxies",
        lambda: pytest.fail("Local MCP must never read default environment proxies"),
    )
    opener = _private_loopback_opener(http_only=http_only)
    active = opener.handlers
    assert any(isinstance(h, _NoLocalMCPRedirects) for h in active)
    assert not any(
        isinstance(h, urllib.request.HTTPRedirectHandler)
        and not isinstance(h, _NoLocalMCPRedirects)
        for h in active
    )
    # urllib may omit an empty ProxyHandler from its active handlers.
    assert all(
        h.proxies == {}
        for h in active
        if isinstance(h, urllib.request.ProxyHandler)
    )


@pytest.mark.parametrize(
    "destination",
    [
        "http://127.0.0.1:8000/another-path",
        "http://localhost:8000/mcp",
        "http://[::1]:8000/mcp",
        "http://outside.example.invalid/leak",
        "https://outside.example.invalid/leak",
    ],
)
@pytest.mark.parametrize("code", [301, 302, 303, 307, 308])
def test_no_redirect_handler_never_forwards_authorized_mcp_request(
    destination, code,
) -> None:
    request = urllib.request.Request(
        "http://127.0.0.1:8000/mcp",
        data=b'{"jsonrpc":"2.0"}',
        headers={"Authorization": "Bearer synthetic-example"},
        method="POST",
    )
    assert _NoLocalMCPRedirects().redirect_request(
        request, None, code, "redirect", Message(), destination,
    ) is None
    assert request.full_url == "http://127.0.0.1:8000/mcp"
    assert request.get_header("Authorization") == "Bearer synthetic-example"


@pytest.mark.parametrize("code", [301, 302, 303, 307, 308])
def test_local_mcp_rejects_30x_before_follow_or_token_egress(
    monkeypatch, code,
) -> None:
    calls = []
    sentinel_token = "token-private-must-not-leak"

    class SimulatedPrivateOpener:
        def open(self, request, timeout):
            calls.append(request)
            assert timeout > 0
            assert request.full_url == "http://127.0.0.1:8000/mcp"
            assert request.get_header("Authorization") == f"Bearer {sentinel_token}"
            raise urllib.error.HTTPError(
                request.full_url,
                code,
                "redirect",
                {"Location": "https://outside.example.invalid/steal"},
                None,
            )

    monkeypatch.setattr(
        "runner_mcp.bridge_mcp_executor._private_loopback_opener",
        lambda *, http_only: SimulatedPrivateOpener(),
    )
    client = LocalMCPClient(
        LocalMCPConfig(
            endpoint="http://127.0.0.1:8000/mcp",
            bearer_token=sentinel_token,
        ),
        allowed_tools=frozenset({"list_projects"}),
    )
    with pytest.raises(
        BridgeExecutionAdapterError,
        match="Runner MCP is unavailable or rejected the request",
    ) as caught:
        client.initialize()
    assert len(calls) == 1
    assert sentinel_token not in str(caught.value)
    assert "outside.example.invalid" not in str(caught.value)


@pytest.mark.parametrize("scheme", ["http", "https"])
def test_fixed_mcp_transport_routes_only_through_private_opener(monkeypatch, scheme):
    calls = []
    modes = []

    def factory(*, http_only):
        modes.append(http_only)
        return TrackingOpener()

    class TrackingOpener:
        def open(self, request, timeout):
            calls.append((request, timeout))
            return "synthetic-local-response"

    monkeypatch.setattr(
        "runner_mcp.bridge_mcp_executor._private_loopback_opener",
        factory,
    )
    monkeypatch.setattr(
        urllib.request, "urlopen",
        lambda *_a, **_kw: pytest.fail("default urllib opener must not be used"),
    )
    request = urllib.request.Request(f"{scheme}://127.0.0.1:8000/mcp", data=b"{}")
    assert _open_local_mcp_request(request, timeout=5) == "synthetic-local-response"
    assert calls == [(request, 5)]
    assert modes == [scheme == "http"]


def test_http_only_opener_has_no_unused_tls_or_non_http_handlers(monkeypatch):
    """The optimized path never constructs an SSL context."""
    monkeypatch.setattr(
        urllib.request.HTTPSHandler, "__init__",
        lambda *_a, **_kw: pytest.fail("HTTP-only must not construct HTTPSHandler"),
    )
    opener = _private_loopback_opener(http_only=True)
    assert any(isinstance(h, urllib.request.HTTPHandler) for h in opener.handlers)
    assert not any(
        isinstance(h, (urllib.request.HTTPSHandler, urllib.request.FTPHandler,
                       urllib.request.FileHandler, urllib.request.DataHandler))
        for h in opener.handlers
    )


def test_full_opener_retains_https_handler():
    assert any(
        isinstance(h, urllib.request.HTTPSHandler)
        for h in _private_loopback_opener().handlers
    )


@pytest.mark.parametrize("code", [301, 302, 303, 307, 308, 400, 401, 403, 404, 500])
@pytest.mark.parametrize("http_only", [False, True])
def test_actual_opener_error_path_never_replays(monkeypatch, code, http_only):
    """Run real urllib handlers with a synthetic response, no network."""
    calls = []
    url = "http://127.0.0.1:8000/mcp"

    def simulated_http_open(_self, request):
        calls.append(request)
        assert len(calls) == 1
        assert request.full_url == url
        assert request.get_header("Authorization") == "Bearer synthetic-example"
        headers = Message()
        headers["Location"] = "http://outside.example.invalid/leak"
        response = urllib.response.addinfourl(io.BytesIO(b"{}"), headers, url, code)
        response.msg = "synthetic"
        return response

    monkeypatch.setattr(urllib.request.HTTPHandler, "http_open", simulated_http_open)
    monkeypatch.setattr(
        urllib.request.HTTPSHandler, "https_open",
        lambda *_a, **_kw: pytest.fail("Unexpected HTTPS fallback"),
    )
    request = urllib.request.Request(
        url, data=b"{}", headers={"Authorization": "Bearer synthetic-example"},
    )
    with pytest.raises(urllib.error.HTTPError) as caught:
        _private_loopback_opener(http_only=http_only).open(request, timeout=5)
    assert caught.value.code == code
    caught.value.close()
    assert calls == [request]
