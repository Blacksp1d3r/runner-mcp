# KOP | Eigenaar: Blacksp1d3r | Project: Runner-MCP | Programma: F35 | Aangemaakt in versie: 0.1.201 | Datum: 2026-11-28 | Doel: bounded maintenance phase
"""Private F35 executor seam; no MCP tool, scheduler, store or privilege route.

The existing Fabric authority must supply a durable, synchronous, once-only
phase reservation and effective exclusion throughout the callback. A local
reference lease or caller-supplied boolean cannot satisfy this contract.
"""
from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum
from threading import Lock
from typing import Protocol

_TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,127}")
_DIGEST = re.compile(r"[0-9a-f]{64}")


class Phase(Enum):
    STOP_ORIGINAL = "stop-original"
    START_CANDIDATE = "start-candidate"
    STOP_CANDIDATE = "stop-candidate"
    RESTORE_ORIGINAL = "restore-original"


@dataclass(frozen=True, slots=True)
class Generation:
    boot: str
    pid: int
    start_ticks: int


@dataclass(frozen=True, slots=True)
class Release:
    selector_digest: str
    artifact_digest: str


class CustodyState(Enum):
    ORIGINAL = "original-clean"
    PREPARED = "original-prepared"
    CANDIDATE = "candidate-active"


@dataclass(frozen=True, slots=True)
class CustodyProof:
    """Read-only result of the existing role-specific retained receipt checks."""

    state: CustodyState
    receipt_digest: str


@dataclass(frozen=True, slots=True)
class Observation:
    target: str
    manager: str
    boot: str
    selector_digest: str
    generation: Generation | None
    artifact_digest: str | None
    listener: str
    cgroup_empty: bool
    pending_jobs: int
    unit_loaded: bool
    state: str
    readiness: str
    need_daemon_reload: bool = False
    custody: CustodyProof | None = None


@dataclass(frozen=True, slots=True)
class Binding:
    """Private immutable owner composition; never assembled from tool arguments."""

    operation: str
    owner: str
    fence: int
    topology_revision: str
    plan_digest: str
    target: str
    manager: str
    original: Release
    candidate: Release
    original_generation: Generation
    listener_required: bool
    candidate_readiness: str = "ready"
    receipt_digest: str | None = None


@dataclass(frozen=True, slots=True)
class Request:
    binding: Binding
    phase: Phase
    expected_before: Observation
    retired: Generation


@dataclass(frozen=True, slots=True)
class Outcome:
    """Attempted includes possible earlier effects requiring reconciliation."""

    state: str
    reason: str
    attempted: bool = False
    after: Observation | None = None


class FixedHost(Protocol):
    """Existing owner-local adapter, prebound to one role and retained selectors.

    Observations must be independently generation/cgroup/listener/manager bound.
    Custody must come from current native role receipt and file-state checks,
    never inferred from selector equality. No receipt or phase means no start.
    No paths, units, users, argv, process IDs or release selectors are accepted
    by action methods. Restore is the existing service preimage, not DB restore.
    """

    def observe(self) -> Observation: ...
    def generation_absent(self, generation: Generation) -> bool: ...
    def stop(self) -> None: ...
    def select_candidate(self) -> None: ...
    def select_original(self) -> None:
        """Recover the exact retained preimage, including pending-only custody."""
        ...
    def reload_manager(self) -> None: ...
    def start(self) -> None: ...


class PhaseGuard(Protocol):
    def revalidate(self, request: Request) -> None:
        """Raise unless the SAME durable reservation and effective hold remain current."""
        ...


class FabricPhaseAuthority(Protocol):
    def execute_once(
        self, request: Request, action: Callable[[PhaseGuard], Outcome]
    ) -> Outcome:
        """Atomically reserve this exact phase in existing durable owner custody.

        Resolve canonical target and exact plan, current owner/fence/revision,
        prior phase receipts, recovery preimage, effective exclusion and jobs.
        Invoke action synchronously at most once under that continuous gate;
        supply a reservation-bound JIT guard and persist result before returning. Never replay on crash, lost receipt or
        expiry; retain reconciliation HOLD on possible effects. Without a
        callback, only an explicit no-effect BLOCKED result is a denial; an
        uncertain or prior result must never be treated as fresh phase proof.
        No release of the wider F35 operation is implied by a phase result.
        """
        ...


def _token(value: object) -> bool:
    return isinstance(value, str) and _TOKEN.fullmatch(value) is not None


def _digest(value: object) -> bool:
    return isinstance(value, str) and _DIGEST.fullmatch(value) is not None


def _generation(value: object) -> bool:
    return (
        type(value) is Generation
        and _token(value.boot)
        and type(value.pid) is int and 1 < value.pid < 2**31
        and type(value.start_ticks) is int and 0 < value.start_ticks < 2**64
    )


def _release(value: object) -> bool:
    return (
        type(value) is Release
        and _digest(value.selector_digest)
        and _digest(value.artifact_digest)
    )


def _binding(value: object) -> bool:
    return (
        type(value) is Binding
        and all(_token(x) for x in (
            value.operation, value.owner, value.topology_revision,
            value.target, value.manager,
        ))
        and type(value.fence) is int and 0 < value.fence < 2**63
        and _digest(value.plan_digest)
        and _release(value.original) and _release(value.candidate)
        and value.original.selector_digest != value.candidate.selector_digest
        and _generation(value.original_generation)
        and type(value.listener_required) is bool
        and value.candidate_readiness in ("ready", "held")
        and _digest(value.receipt_digest)
    )


def _custody(binding: Binding, observed: Observation, *states: CustodyState) -> bool:
    proof = observed.custody
    return (
        type(proof) is CustodyProof
        and type(proof.state) is CustodyState
        and proof.state in states
        and _digest(proof.receipt_digest)
        and proof.receipt_digest == binding.receipt_digest
    )


def _release_custody(binding: Binding, observed: Observation, release: Release) -> bool:
    if release == binding.original:
        return _custody(binding, observed, CustodyState.ORIGINAL, CustodyState.PREPARED)
    return _custody(binding, observed, CustodyState.CANDIDATE)


def _identity(binding: Binding, observed: object) -> bool:
    return (
        type(observed) is Observation
        and observed.target == binding.target
        and observed.manager == binding.manager
        and observed.boot == binding.original_generation.boot
        and observed.unit_loaded is True
        and observed.need_daemon_reload is False
        and type(observed.pending_jobs) is int and observed.pending_jobs == 0
    )


def _active(binding: Binding, observed: object, release: Release) -> bool:
    return (
        _identity(binding, observed)
        and observed.selector_digest == release.selector_digest
        and _release_custody(binding, observed, release)
        and observed.artifact_digest == release.artifact_digest
        and _generation(observed.generation)
        and observed.generation.boot == observed.boot
        and observed.cgroup_empty is False
        and observed.state == "active"
        and observed.readiness == (
            binding.candidate_readiness if release == binding.candidate else "ready"
        )
        and observed.listener == ("owned" if binding.listener_required else "absent")
    )


def _stopped(binding: Binding, observed: object, release: Release) -> bool:
    return (
        _identity(binding, observed)
        and observed.selector_digest == release.selector_digest
        and _release_custody(binding, observed, release)
        and observed.generation is None and observed.artifact_digest is None
        and observed.cgroup_empty is True and observed.listener == "absent"
        and observed.state == "inactive" and observed.readiness == "not-running"
    )


def _valid_request(binding: Binding, request: object) -> bool:
    if (
        type(request) is not Request or not _binding(request.binding)
        or request.binding != binding or type(request.phase) is not Phase
        or not _generation(request.retired)
        or request.retired.boot != binding.original_generation.boot
    ):
        return False
    before, retired = request.expected_before, request.retired
    if request.phase is Phase.STOP_ORIGINAL:
        return (
            retired == binding.original_generation
            and _active(binding, before, binding.original)
            and before.generation == retired
        )
    if request.phase is Phase.STOP_CANDIDATE:
        return (
            retired != binding.original_generation
            and _active(binding, before, binding.candidate)
            and before.generation == retired
        )
    if request.phase is Phase.START_CANDIDATE:
        return (
            retired == binding.original_generation
            and _stopped(binding, before, binding.original)
        )
    # Recovery is a distinct admitted phase; the original/candidate stopped
    # selector and retired-generation lineage must match durable F35 custody.
    return (
        _stopped(binding, before, binding.original)
        or _stopped(binding, before, binding.candidate)
    )


class BoundedMaintenanceExecutor:
    """One owner-bound phase at a time; no automatic restart or recovery."""

    def __init__(
        self,
        *,
        binding: Binding,
        host: FixedHost,
        authority: FabricPhaseAuthority | None = None,
    ) -> None:
        if not _binding(binding):
            raise ValueError("invalid private maintenance binding")
        self._binding = binding
        self._host = host
        self._authority = authority

    def execute(self, request: Request) -> Outcome:
        binding = self._binding
        if not _valid_request(binding, request):
            return Outcome("BLOCKED", "invalid-phase-binding")
        if self._authority is None:
            return Outcome("BLOCKED", "fabric-authority-unavailable")

        lock = Lock()
        invoked = False
        closed = False
        repeated = False
        attempted = False
        receipt: Outcome | None = None

        def action(guard: PhaseGuard) -> Outcome:
            nonlocal invoked, repeated, attempted, receipt
            # Also reject a faulty in-process gate invoking its callback twice.
            # Cross-process reservation remains exclusively Fabric's job.
            with lock:
                if invoked or closed:
                    repeated = True
                    return Outcome("HOLD", "callback-replay-refused", attempted)
                invoked = True

                def check_guard() -> None:
                    if guard.revalidate(request) is not None:
                        raise RuntimeError("invalid phase guard response")

                def mutate(operation: Callable[[], None]) -> None:
                    nonlocal attempted
                    check_guard()
                    attempted = True
                    operation()

                try:
                    check_guard()
                    before = self._host.observe()
                    if before != request.expected_before or not _valid_request(
                        binding, Request(binding, request.phase, before, request.retired)
                    ):
                        receipt = Outcome("BLOCKED", "preimage-drift")
                        return receipt
                    phase = request.phase
                    stop = phase in (Phase.STOP_ORIGINAL, Phase.STOP_CANDIDATE)
                    if (
                        (not stop and self._host.generation_absent(request.retired) is not True)
                        or (
                            phase is not Phase.STOP_ORIGINAL
                            and self._host.generation_absent(binding.original_generation) is not True
                        )
                    ):
                        receipt = Outcome("BLOCKED", "retired-generation-unproved")
                        return receipt
                    release = (
                        binding.original
                        if phase in (Phase.STOP_ORIGINAL, Phase.RESTORE_ORIGINAL)
                        else binding.candidate
                    )
                    if stop:
                        mutate(self._host.stop)
                    else:
                        # Selector publication/recovery is the existing owner CAS,
                        # not a new updater. Reload and start remain separate,
                        # guarded effects; no blind start after partial publication.
                        # Equal selector bytes are not proof that retained
                        # pending publication/recovery has been reconciled.
                        if (
                            before.selector_digest != release.selector_digest
                            or (
                                phase is Phase.RESTORE_ORIGINAL
                                and _custody(binding, before, CustodyState.PREPARED)
                            )
                        ):
                            select = (
                                self._host.select_candidate
                                if phase is Phase.START_CANDIDATE
                                else self._host.select_original
                            )
                            mutate(select)
                            mutate(self._host.reload_manager)
                        current = self._host.observe()
                        required_custody = (
                            CustodyState.CANDIDATE if phase is Phase.START_CANDIDATE
                            else CustodyState.ORIGINAL
                        )
                        if (
                            not _stopped(binding, current, release)
                            or not _custody(binding, current, required_custody)
                            or self._host.generation_absent(request.retired) is not True
                            or self._host.generation_absent(binding.original_generation) is not True
                        ):
                            receipt = Outcome(
                                "HOLD" if attempted else "BLOCKED",
                                "pre-start-proof-incomplete",
                                attempted,
                            )
                            return receipt
                        mutate(self._host.start)
                    after = self._host.observe()
                    if stop:
                        valid = (
                            _stopped(binding, after, release)
                            and after.custody == before.custody
                        )
                    else:
                        valid = (
                            _active(binding, after, release)
                            and _custody(binding, after, required_custody)
                            and after.generation != request.retired
                            and after.generation != binding.original_generation
                        )
                    if (
                        not valid
                        or self._host.generation_absent(request.retired) is not True
                        or self._host.generation_absent(binding.original_generation) is not True
                    ):
                        receipt = Outcome("HOLD", "post-action-proof-incomplete", True)
                    else:
                        check_guard()
                        receipt = Outcome("OBSERVED", "phase-postcondition-proved", True, after)
                # An adapter may fail after an effect, with any exception type.
                # Preserve HOLD rather than letting an unknown failure invite retry.
                except Exception:  # noqa: BLE001
                    receipt = Outcome(
                        "HOLD" if attempted else "BLOCKED",
                        "phase-observation-unavailable",
                        attempted,
                    )
                return receipt

        try:
            returned = self._authority.execute_once(request, action)
        # A failed authority return is not proof that its callback never ran.
        except Exception:  # noqa: BLE001
            returned = None
        with lock:
            closed = True
            if repeated or (
                invoked and (type(returned) is not Outcome or receipt is None or returned != receipt)
            ):
                # A local no-effect callback is not a durable authority receipt.
                # A contradictory, missing or repeated result requires reconciliation.
                return Outcome("HOLD", "durable-phase-receipt-unproved", True)
            if not invoked:
                # A prior reservation may already have produced effects. A
                # missing callback is not proof that the phase is safe to retry.
                if (
                    type(returned) is Outcome
                    and type(returned.state) is str
                    and returned.state == "BLOCKED"
                    and returned.attempted is False
                    and returned.after is None
                ):
                    return Outcome("BLOCKED", "fabric-phase-not-admitted")
                return Outcome("HOLD", "fabric-prior-phase-reconciliation-required", True)
            # A synchronous matching receipt is evidence only, not an ACK or
            # release of the wider operation. The caller must reconcile HOLD.
            assert receipt is not None
            return receipt
