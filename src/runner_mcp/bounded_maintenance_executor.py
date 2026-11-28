# KOP | Eigenaar: Blacksp1d3r | Project: Runner-MCP | Programma: F35 | Aangemaakt in versie: 0.1.201 | Datum: 2026-11-28 | Doel: bounded maintenance phase
"""Private F35 executor seam; no MCP tool, scheduler, store or privilege route.

The existing Fabric authority must supply a durable, synchronous, once-only
phase reservation and effective exclusion throughout the callback. A local
reference lease or caller-supplied boolean cannot satisfy this contract.
"""
from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass, replace
from enum import Enum
from threading import Lock
from typing import Protocol

_TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,127}")
_DIGEST = re.compile(r"[0-9a-f]{64}")


class Phase(Enum):
    STOP_ORIGINAL = "stop-original"
    START_CANDIDATE = "start-candidate"
    STOP_CANDIDATE = "stop-candidate"
    STOP_HELD_FOR_PROMOTION = "stop-held-for-promotion"
    START_READY_CANDIDATE = "start-ready-candidate"
    STOP_READY_CANDIDATE = "stop-ready-candidate"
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
class Promotion:
    """Separately sealed ready profile and its native retained custody receipt."""

    ready: Release
    receipt_digest: str


@dataclass(frozen=True, slots=True)
class PromotionLineage:
    """Previous durable owner receipt and the exact held generation.

    Shape validation is not receipt authentication: the existing Fabric
    authority must independently resolve these against its phase history.
    """

    held_generation: Generation
    prior_receipt_digest: str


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
    promotion: Promotion | None = None


@dataclass(frozen=True, slots=True)
class Request:
    binding: Binding
    phase: Phase
    expected_before: Observation
    retired: Generation
    lineage: PromotionLineage | None = None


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
    def select_ready_candidate(self) -> None:
        """Publish only the independently prebound ready profile, by native CAS."""
        ...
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
        For promotion independently verify the exact held generation and prior
        receipt in lineage: held start -> promotion stop -> ready start ->
        ready stop -> original recovery. Reject fork, replay and missing proof.
        The ready profile must preserve the original rollback custody. Do not
        release any cross-role exclusion merely because a ready process starts.
        Invoke action synchronously at most once under that continuous gate;
        supply a reservation-bound JIT guard and persist result before returning. Never replay on crash, lost receipt or
        expiry; retain reconciliation HOLD on possible effects. Without a
        callback, only an explicit no-effect BLOCKED result is a denial; an
        uncertain or prior result must never be treated as fresh phase proof.
        No release of the wider F35 operation is implied by a phase result.
        """
        ...


def _token(value: object) -> bool:
    return type(value) is str and _TOKEN.fullmatch(value) is not None


def _digest(value: object) -> bool:
    return type(value) is str and _DIGEST.fullmatch(value) is not None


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
        and type(value.candidate_readiness) is str
        and value.candidate_readiness in ("ready", "held")
        and _digest(value.receipt_digest)
        and (
            value.promotion is None
            or (
                type(value.promotion) is Promotion
                and value.candidate_readiness == "held"
                and _release(value.promotion.ready)
                and value.promotion.ready.artifact_digest == value.candidate.artifact_digest
                and value.promotion.ready.selector_digest not in (
                    value.original.selector_digest, value.candidate.selector_digest,
                )
                and _digest(value.promotion.receipt_digest)
                and value.promotion.receipt_digest != value.receipt_digest
            )
        )
    )


def _custody(
    binding: Binding, observed: Observation, *states: CustodyState,
    receipt_digest: str | None = None,
) -> bool:
    proof = observed.custody
    return (
        type(proof) is CustodyProof
        and type(proof.state) is CustodyState
        and proof.state in states
        and _digest(proof.receipt_digest)
        and proof.receipt_digest == (receipt_digest or binding.receipt_digest)
    )


def _release_custody(binding: Binding, observed: Observation, release: Release) -> bool:
    if release == binding.original:
        return _custody(binding, observed, CustodyState.ORIGINAL, CustodyState.PREPARED)
    if binding.promotion is not None and release == binding.promotion.ready:
        return _custody(
            binding, observed, CustodyState.CANDIDATE,
            receipt_digest=binding.promotion.receipt_digest,
        )
    return _custody(binding, observed, CustodyState.CANDIDATE)


def _start_custody(binding: Binding, observed: Observation, release: Release) -> bool:
    if release == binding.original:
        return _custody(binding, observed, CustodyState.ORIGINAL)
    return _release_custody(binding, observed, release)


def _observation(value: object) -> bool:
    # Dataclass equality is safe only after every nested value has been
    # checked. A str subclass or arbitrary object can override equality.
    return (
        type(value) is Observation
        and all(_token(x) for x in (value.target, value.manager, value.boot))
        and _digest(value.selector_digest)
        and (value.generation is None or _generation(value.generation))
        and (value.artifact_digest is None or _digest(value.artifact_digest))
        and type(value.listener) is str and value.listener in ("owned", "absent")
        and type(value.cgroup_empty) is bool
        and type(value.pending_jobs) is int and value.pending_jobs >= 0
        and type(value.unit_loaded) is bool
        and type(value.state) is str and value.state in ("active", "inactive")
        and type(value.readiness) is str and value.readiness in ("ready", "held", "not-running")
        and type(value.need_daemon_reload) is bool
        and type(value.custody) is CustodyProof
        and type(value.custody.state) is CustodyState
        and _digest(value.custody.receipt_digest)
    )


def _outcome(value: object) -> bool:
    return (
        type(value) is Outcome
        and type(value.state) is str and value.state in ("BLOCKED", "HOLD", "OBSERVED")
        and type(value.reason) is str
        and type(value.attempted) is bool
        and (value.after is None or _observation(value.after))
    )


def _identity(binding: Binding, observed: object) -> bool:
    return (
        _observation(observed)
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
        type(request) is not Request or not _binding(binding) or not _binding(request.binding)
        or request.binding != binding or type(request.phase) is not Phase
        or not _generation(request.retired)
        or request.retired.boot != binding.original_generation.boot
    ):
        return False
    before, retired = request.expected_before, request.retired
    promotion, lineage = binding.promotion, request.lineage
    promotion_phase = request.phase in (
        Phase.STOP_HELD_FOR_PROMOTION, Phase.START_READY_CANDIDATE,
        Phase.STOP_READY_CANDIDATE,
    )
    restore_ready = (
        request.phase is Phase.RESTORE_ORIGINAL and promotion is not None
        and _stopped(binding, before, promotion.ready)
    )
    restore_held = (
        request.phase is Phase.RESTORE_ORIGINAL and promotion is not None
        and _stopped(binding, before, binding.candidate)
    )
    stop_held_for_rollback = request.phase is Phase.STOP_CANDIDATE and promotion is not None
    if promotion_phase or restore_ready or restore_held or stop_held_for_rollback:
        if (
            promotion is None or type(lineage) is not PromotionLineage
            or not _generation(lineage.held_generation)
            or lineage.held_generation == binding.original_generation
            or lineage.held_generation.boot != binding.original_generation.boot
            or not _digest(lineage.prior_receipt_digest)
        ):
            return False
        held = lineage.held_generation
        if request.phase in (Phase.STOP_HELD_FOR_PROMOTION, Phase.STOP_CANDIDATE):
            return retired == held and _active(binding, before, binding.candidate) and (
                before.generation == held
            )
        if request.phase is Phase.START_READY_CANDIDATE:
            return retired == held and _stopped(binding, before, binding.candidate)
        if request.phase is Phase.STOP_READY_CANDIDATE:
            return (
                retired not in (held, binding.original_generation)
                and _active(binding, before, promotion.ready)
                and before.generation == retired
            )
        if restore_held:
            return retired == held
        # Ready rollback only after the authority proves the stopped ready
        # generation and its predecessor receipt. Ambiguous start stays HOLD.
        return retired not in (held, binding.original_generation)
    if lineage is not None:
        return False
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
    if request.phase is not Phase.RESTORE_ORIGINAL:
        return False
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
                    if not _valid_request(
                        binding, replace(request, expected_before=before)
                    ) or before != request.expected_before:
                        receipt = Outcome("BLOCKED", "preimage-drift")
                        return receipt
                    phase = request.phase
                    stop = phase in (
                        Phase.STOP_ORIGINAL, Phase.STOP_CANDIDATE,
                        Phase.STOP_HELD_FOR_PROMOTION, Phase.STOP_READY_CANDIDATE,
                    )
                    # Before promotion-stop the held generation must still be
                    # active. At every later boundary prove it retired as well.
                    held = (
                        request.lineage.held_generation
                        if request.lineage is not None else None
                    )

                    def held_absent() -> bool:
                        return held is None or self._host.generation_absent(held) is True

                    if (
                        (not stop and self._host.generation_absent(request.retired) is not True)
                        or (
                            phase is not Phase.STOP_ORIGINAL
                            and self._host.generation_absent(binding.original_generation) is not True
                        )
                        or (
                            phase not in (Phase.STOP_HELD_FOR_PROMOTION, Phase.STOP_CANDIDATE)
                            and not held_absent()
                        )
                    ):
                        receipt = Outcome("BLOCKED", "retired-generation-unproved")
                        return receipt
                    release = (
                        binding.original
                        if phase in (Phase.STOP_ORIGINAL, Phase.RESTORE_ORIGINAL)
                        else binding.candidate
                    )
                    if phase in (Phase.START_READY_CANDIDATE, Phase.STOP_READY_CANDIDATE):
                        assert binding.promotion is not None
                        release = binding.promotion.ready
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
                            if phase is Phase.START_CANDIDATE:
                                select = self._host.select_candidate
                            elif phase is Phase.START_READY_CANDIDATE:
                                select = self._host.select_ready_candidate
                            else:
                                select = self._host.select_original
                            mutate(select)
                            mutate(self._host.reload_manager)
                        current = self._host.observe()
                        if (
                            not _stopped(binding, current, release)
                            or not _start_custody(binding, current, release)
                            or self._host.generation_absent(request.retired) is not True
                            or self._host.generation_absent(binding.original_generation) is not True
                            or not held_absent()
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
                            and _start_custody(binding, after, release)
                            and after.generation != request.retired
                            and after.generation != binding.original_generation
                            and (held is None or after.generation != held)
                        )
                    if (
                        not valid
                        or self._host.generation_absent(request.retired) is not True
                        or self._host.generation_absent(binding.original_generation) is not True
                        or not held_absent()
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
                invoked and (not _outcome(returned) or receipt is None or returned != receipt)
            ):
                # A local no-effect callback is not a durable authority receipt.
                # A contradictory, missing or repeated result requires reconciliation.
                return Outcome("HOLD", "durable-phase-receipt-unproved", True)
            if not invoked:
                # A prior reservation may already have produced effects. A
                # missing callback is not proof that the phase is safe to retry.
                if (
                    _outcome(returned)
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
