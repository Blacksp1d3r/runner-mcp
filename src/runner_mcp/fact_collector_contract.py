"""VFS-V1 P1.1 minimal candidate: registered, same-process Linux fact only.

No new collector, remote host probe, F10 fact, source attestation or dispatch.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from enum import StrEnum

from .host_platform import HostPlatform, detect_host_platform, platform_contract
from .service_manager import (
    RegisteredSelfProcessObservation,
    ServiceManager,
    ServiceManagerError,
)

_GENERATION = re.compile(
    r"(?P<boot>[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}):"
    r"(?P<pid>[1-9][0-9]{0,9}):(?P<ticks>[1-9][0-9]{0,19})"
)
_MAX_U64 = (1 << 64) - 1
_FIELD = "runtime.process_generation"
_SCOPE = "this_running_process_only"
_SOURCE = "linux:registered-systemd-self"


class LocalFactState(StrEnum):
    OBSERVED = "observed"
    UNKNOWN = "unknown"
    UNSUPPORTED = "unsupported"


@dataclass(frozen=True, slots=True)
class LocalFactCapabilities:
    """Source support is never operational runtime or host proof."""

    platform: HostPlatform
    registered_self_process: str  # implemented_unverified | unsupported

    def public_dict(self) -> dict[str, object]:
        return {
            "platform": self.platform.value,
            "registeredSelfProcess": self.registered_self_process,
            "runtimeObserved": False,
            "loadedArtifactVerified": False,
            "dispatchAuthorized": False,
        }


def local_fact_capabilities() -> LocalFactCapabilities:
    """Reuse the existing platform/backend contract, without host selectors."""
    host = detect_host_platform()
    existing = platform_contract()
    implemented = (
        host is HostPlatform.LINUX
        and existing.platform is HostPlatform.LINUX
        and existing.service_adapter_implemented
    )
    return LocalFactCapabilities(
        platform=host,
        registered_self_process=(
            "implemented_unverified" if implemented else "unsupported"
        ),
    )


@dataclass(frozen=True, slots=True)
class LocalProcessFactCandidate:
    """Local only: lacks canonical asset, timestamps, TTL and trusted issuer."""

    platform: HostPlatform
    status: LocalFactState
    reason_code: str
    generation: str | None = None
    boot_id: str | None = None
    network_namespace_inode: int | None = None

    def public_dict(self) -> dict[str, object]:
        return {
            "schemaVersion": "runner-mcp/local-process-fact-candidate/v1",
            "platform": self.platform.value,
            "field": _FIELD,
            "status": self.status.value,
            "reasonCode": self.reason_code,
            "value": self.generation,
            "bootId": self.boot_id,
            "networkNamespaceInode": self.network_namespace_inode,
            "scope": _SCOPE,
            "source": _SOURCE if self.status is LocalFactState.OBSERVED else None,
            "partial": (
                self.status is LocalFactState.OBSERVED
                and self.network_namespace_inode is None
            ),
            "independentlyVerified": False,
            "assetBound": False,
            "dispatchAuthorized": False,
        }


def read_registered_self_process_candidate(
    manager: ServiceManager, *, project: str, alias: str
) -> LocalProcessFactCandidate:
    """Only existing registered service + THIS process, no selectable host/PID.

    Project/alias come from internal owner configuration and are checked by
    ServiceManager's allowlist. Do not expose this as a caller-selectable tool.
    """
    host = detect_host_platform()

    def result(
        status: LocalFactState,
        reason: str,
        *,
        observation: RegisteredSelfProcessObservation | None = None,
        boot: str | None = None,
    ) -> LocalProcessFactCandidate:
        return LocalProcessFactCandidate(
            platform=host,
            status=status,
            reason_code=reason,
            generation=observation.generation if observation is not None else None,
            boot_id=boot,
            network_namespace_inode=(
                observation.network_namespace_inode if observation is not None else None
            ),
        )

    if host is not HostPlatform.LINUX:
        return result(LocalFactState.UNSUPPORTED, "platform_adapter_unavailable")
    try:
        observation = manager.observe_registered_self_process(project, alias)
    except (ServiceManagerError, OSError, TypeError, ValueError):
        return result(LocalFactState.UNKNOWN, "registered_service_unavailable")
    if (
        not isinstance(observation, RegisteredSelfProcessObservation)
        or observation.project != project
        or observation.service != alias
        or observation.scope != _SCOPE
        or observation.source != _SOURCE
    ):
        return result(LocalFactState.UNKNOWN, "untrusted_local_observation")
    if observation.status == "unsupported":
        return result(LocalFactState.UNSUPPORTED, "backend_unavailable")
    if observation.status != "observed":
        return result(LocalFactState.UNKNOWN, "generation_unavailable")
    if not isinstance(observation.generation, str):
        return result(LocalFactState.UNKNOWN, "generation_unavailable")
    match = _GENERATION.fullmatch(observation.generation)
    if (
        match is None
        or int(match.group("pid")) >= (1 << 31)
        or int(match.group("ticks")) > _MAX_U64
        or (
            observation.network_namespace_inode is not None
            and (
                type(observation.network_namespace_inode) is not int
                or not 1 <= observation.network_namespace_inode <= _MAX_U64
            )
        )
    ):
        return result(LocalFactState.UNKNOWN, "generation_unavailable")
    return result(
        LocalFactState.OBSERVED,
        "registered_self_generation_observed",
        observation=observation,
        boot=match.group("boot"),
    )
