"""Synthetic-only P1.1 single-service local candidate contract."""

from __future__ import annotations

from dataclasses import replace

import pytest

from runner_mcp.fact_collector_contract import (
    LocalFactState,
    local_fact_capabilities,
    read_registered_self_process_candidate,
)
from runner_mcp.host_platform import HostPlatform
from runner_mcp.service_manager import (
    RegisteredSelfProcessObservation,
    ServiceManagerError,
)

_BOOT = "01234567-89ab-cdef-0123-456789abcdef"
_GENERATION = f"{_BOOT}:123:456"


class StubManager:
    def __init__(
        self,
        observation: RegisteredSelfProcessObservation | object | None = None,
        *,
        failure: bool = False,
    ) -> None:
        self.observation = observation
        self.failure = failure
        self.calls: list[tuple[str, str]] = []

    def observe_registered_self_process(
        self, project: str, alias: str
    ) -> RegisteredSelfProcessObservation | object | None:
        self.calls.append((project, alias))
        if self.failure:
            raise ServiceManagerError("private, must not become public")
        return self.observation


def _platform(monkeypatch: pytest.MonkeyPatch, host: HostPlatform) -> None:
    monkeypatch.setattr(
        "runner_mcp.fact_collector_contract.detect_host_platform", lambda: host
    )
    from runner_mcp.host_platform import HostPlatformContract

    contract = HostPlatformContract(
        platform=host,
        service_backend_family="systemd-user" if host is HostPlatform.LINUX else "unsupported",
        permission_backend_family="posix" if host is HostPlatform.LINUX else "unsupported",
        isolation_backend_candidates=(),
        supported=host is not HostPlatform.UNSUPPORTED,
        service_adapter_implemented=host is HostPlatform.LINUX,
    )
    monkeypatch.setattr(
        "runner_mcp.fact_collector_contract.platform_contract", lambda: contract
    )


def _observation(**replacements: object) -> RegisteredSelfProcessObservation:
    return replace(
        RegisteredSelfProcessObservation(
            project="pilot",
            service="runner",
            status="observed",
            generation=_GENERATION,
            network_namespace_inode=4242,
        ),
        **replacements,
    )


@pytest.mark.parametrize(
    ("host", "expected"),
    [
        (HostPlatform.LINUX, "implemented_unverified"),
        (HostPlatform.WINDOWS, "unsupported"),
        (HostPlatform.UNSUPPORTED, "unsupported"),
    ],
)
def test_capability_is_not_runtime_or_loaded_build_proof(
    monkeypatch: pytest.MonkeyPatch, host: HostPlatform, expected: str
) -> None:
    _platform(monkeypatch, host)
    candidate = local_fact_capabilities().public_dict()
    assert candidate["platform"] == host.value
    assert candidate["registeredSelfProcess"] == expected
    assert candidate["runtimeObserved"] is False
    assert candidate["loadedArtifactVerified"] is False
    assert candidate["dispatchAuthorized"] is False


@pytest.mark.parametrize("host", [HostPlatform.WINDOWS, HostPlatform.UNSUPPORTED])
def test_other_os_never_calls_linux_service_manager(
    monkeypatch: pytest.MonkeyPatch, host: HostPlatform
) -> None:
    _platform(monkeypatch, host)
    manager = StubManager(failure=True)
    candidate = read_registered_self_process_candidate(
        manager, project="pilot", alias="runner"
    )
    assert candidate.status is LocalFactState.UNSUPPORTED
    assert manager.calls == []
    assert candidate.public_dict()["value"] is None


def test_one_exact_registered_self_generation_is_local_observed_only(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _platform(monkeypatch, HostPlatform.LINUX)
    manager = StubManager(_observation())
    candidate = read_registered_self_process_candidate(
        manager, project="pilot", alias="runner"
    ).public_dict()
    assert manager.calls == [("pilot", "runner")]
    assert candidate["status"] == "observed"
    assert candidate["value"] == _GENERATION
    assert candidate["bootId"] == _BOOT
    assert candidate["networkNamespaceInode"] == 4242
    assert candidate["partial"] is False
    assert candidate["assetBound"] is False
    assert candidate["independentlyVerified"] is False
    assert candidate["dispatchAuthorized"] is False
    assert "assetId" not in candidate
    assert "receivedAt" not in candidate


def test_missing_optional_namespace_is_explicitly_partial(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _platform(monkeypatch, HostPlatform.LINUX)
    candidate = read_registered_self_process_candidate(
        StubManager(_observation(network_namespace_inode=None)),
        project="pilot",
        alias="runner",
    ).public_dict()
    assert candidate["status"] == "observed"
    assert candidate["partial"] is True
    assert candidate["networkNamespaceInode"] is None


@pytest.mark.parametrize(
    "observation",
    [
        None,
        object(),
        _observation(project="foreign"),
        _observation(service="unregistered"),
        _observation(scope="other_process"),
        _observation(source="untrusted-worker"),
        _observation(generation=None),
        _observation(generation="hostname:123:456"),
        _observation(generation=f"{_BOOT}:0:123"),
        _observation(generation=f"{_BOOT}:123:0"),
        _observation(generation=f"{_BOOT}:2147483648:456"),
        _observation(generation=f"{_BOOT}:123:18446744073709551616"),
        _observation(generation=_GENERATION + "\n"),
        _observation(network_namespace_inode=-1),
        _observation(network_namespace_inode=True),
        _observation(network_namespace_inode=18446744073709551616),
        _observation(status="inflight"),
        _observation(status="unknown", generation=_GENERATION),
    ],
)
def test_missing_foreign_racing_or_malformed_observation_fails_closed(
    monkeypatch: pytest.MonkeyPatch, observation: object
) -> None:
    _platform(monkeypatch, HostPlatform.LINUX)
    candidate = read_registered_self_process_candidate(
        StubManager(observation), project="pilot", alias="runner"
    ).public_dict()
    assert candidate["status"] == "unknown"
    assert candidate["value"] is None
    assert candidate["bootId"] is None
    assert candidate["networkNamespaceInode"] is None
    assert candidate["source"] is None
    assert candidate["dispatchAuthorized"] is False


@pytest.mark.parametrize(
    ("observation", "status"),
    [
        (_observation(status="unsupported"), "unsupported"),
        (_observation(status="unknown"), "unknown"),
    ],
)
def test_existing_backend_unavailability_is_not_promoted(
    monkeypatch: pytest.MonkeyPatch,
    observation: RegisteredSelfProcessObservation,
    status: str,
) -> None:
    _platform(monkeypatch, HostPlatform.LINUX)
    candidate = read_registered_self_process_candidate(
        StubManager(observation), project="pilot", alias="runner"
    ).public_dict()
    assert candidate["status"] == status
    assert candidate["value"] is None
    assert candidate["independentlyVerified"] is False


def test_registered_service_error_is_sanitized_without_action(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _platform(monkeypatch, HostPlatform.LINUX)
    manager = StubManager(failure=True)
    candidate = read_registered_self_process_candidate(
        manager, project="pilot", alias="runner"
    ).public_dict()
    assert candidate["status"] == "unknown"
    assert candidate["reasonCode"] == "registered_service_unavailable"
    assert manager.calls == [("pilot", "runner")]
    assert "private" not in str(candidate)
