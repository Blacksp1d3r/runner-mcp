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
    PUBLISH_NORMAL_POLICY = "publish-normal-policy"
    CONFIRM_NORMAL_POLICY = "confirm-normal-policy"
    STOP_PUBLISHED_NORMAL = "stop-published-normal"
    RESTORE_ORIGINAL_AFTER_P = "restore-original-after-p"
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


@dataclass(frozen=True, slots=True)
class NormalPolicyProfile:
    """Review-only sealed operational profile, supplied by the existing owner.

    The digests identify independent native profile/custody evidence, not
    caller-provided authorization. This type has no effect or release method.
    """

    release: Release
    custody_receipt_digest: str
    maintenance_policy_digest: str
    normal_policy_digest: str
    normal_force_restart_empty: bool


@dataclass(frozen=True, slots=True)
class PolicySample:
    """One native policy observation, bound to the existing role observation."""

    observation: Observation
    effective_restart: str
    force_restart_empty: bool
    restart_count: int
    policy_digest: str


@dataclass(frozen=True, slots=True)
class NormalPolicyEvidence:
    """Samples and exact previous durable ready-phase identity; no authority."""

    binding: Binding
    prior_ready_receipt_digest: str
    before: PolicySample
    after: PolicySample
    readback: PolicySample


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
    def observe_policy(self) -> PolicySample:
        """Read the already-owned native effective policy and process observation."""
        ...

    def publish_normal_policy(self) -> None:
        """Publish only the prebound Normal disk profile, without reload or restart."""
        ...

    def recover_published_normal(self) -> None:
        """Restore exact retained Original from a published Normal disk state.

        The original AF227 owner must bind the *post-P* native CAS/receipt and
        original immutable recovery preimage. Never use pre-P cancel, generic
        Ready selector restoration or unconditional disk writes here.
        """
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


def _normal_policy_profile(binding: Binding, value: object) -> bool:
    # The operational profile is distinct, but must preserve the ready artifact.
    return (
        _binding(binding) and binding.promotion is not None
        and type(value) is NormalPolicyProfile and _release(value.release)
        and value.release.artifact_digest == binding.promotion.ready.artifact_digest
        and value.release.selector_digest not in (
            binding.original.selector_digest, binding.candidate.selector_digest,
            binding.promotion.ready.selector_digest,
        )
        and _digest(value.custody_receipt_digest)
        and value.custody_receipt_digest not in (
            binding.receipt_digest, binding.promotion.receipt_digest,
        )
        and _digest(value.maintenance_policy_digest) and _digest(value.normal_policy_digest)
        and value.maintenance_policy_digest != value.normal_policy_digest
        and type(value.normal_force_restart_empty) is bool
    )


def _policy_sample(value: object) -> bool:
    return (
        type(value) is PolicySample and _observation(value.observation)
        and type(value.effective_restart) is str
        and value.effective_restart in ("no", "on-failure")
        and type(value.force_restart_empty) is bool
        and type(value.restart_count) is int and 0 <= value.restart_count < 2**64
        and _digest(value.policy_digest)
    )


def normal_policy_evidence_matches(
    binding: Binding, profile: NormalPolicyProfile,
    ready_receipt_digest: str, ready_request: Request,
    ready_outcome: Outcome, evidence: object,
) -> bool:
    """Local consistency check ONLY, not durable phase acceptance or release.

    Existing Fabric authority must independently resolve the ready receipt,
    owner, plan, fence, and continuous exclusion. AF227 must attest exact
    native profile custody and stable generation/policy samples. A successful
    comparison cannot authorize a reload, start, stop, retry, or lease release.
    """
    if not (
        _normal_policy_profile(binding, profile)
        and _digest(ready_receipt_digest)
        and _valid_request(binding, ready_request)
        and ready_request.phase is Phase.START_READY_CANDIDATE
        and _outcome(ready_outcome)
        and ready_outcome.state == "OBSERVED" and ready_outcome.attempted is True
        and ready_outcome.reason == "phase-postcondition-proved"
        and _active(binding, ready_outcome.after, binding.promotion.ready)
        and ready_outcome.after.generation not in (
            binding.original_generation, ready_request.retired,
        )
        and type(evidence) is NormalPolicyEvidence and _binding(evidence.binding)
        and _digest(evidence.prior_ready_receipt_digest)
        and all(_policy_sample(v) for v in (evidence.before, evidence.after, evidence.readback))
    ):
        return False
    # Compare nested objects only after validating every primitive above.
    if evidence.binding != binding or evidence.prior_ready_receipt_digest != ready_receipt_digest:
        return False
    before, after, readback = evidence.before, evidence.after, evidence.readback
    current = after.observation
    return (
        before.observation == ready_outcome.after
        and before.effective_restart == "no" and before.force_restart_empty is True
        and before.policy_digest == profile.maintenance_policy_digest
        and after == readback
        and after.effective_restart == "on-failure"
        and after.force_restart_empty is profile.normal_force_restart_empty
        and after.policy_digest == profile.normal_policy_digest
        and after.restart_count == before.restart_count
        and _identity(binding, current)
        and current.selector_digest == profile.release.selector_digest
        and _custody(binding, current, CustodyState.CANDIDATE,
                     receipt_digest=profile.custody_receipt_digest)
        and current.artifact_digest == profile.release.artifact_digest
        and current.generation == before.observation.generation
        and current.cgroup_empty is False and current.state == "active"
        and current.readiness == "ready"
        and current.listener == ("owned" if binding.listener_required else "absent")
    )


@dataclass(frozen=True, slots=True)
class NormalPublicationEvidence:
    """AF227 P review: normal disk selector, maintenance still loaded."""

    binding: Binding
    prior_ready_receipt_digest: str
    before: PolicySample
    published: PolicySample
    readback: PolicySample


@dataclass(frozen=True, slots=True)
class NormalConfirmationEvidence:
    """AF227 N review: prior P receipt and separate stable loaded observation."""

    binding: Binding
    prior_publication_receipt_digest: str
    before: PolicySample
    confirmed: PolicySample
    readback: PolicySample


@dataclass(frozen=True, slots=True)
class NormalPolicyPhasePlan:
    """Owner-private existing Ready/P receipts; Fabric must authenticate them.

    This is not a lease, publication grant or user-controllable phase input.
    For N, publication and its exact role-local receipt must be recovered
    from the existing durable owner record, not synthesized from live state.
    """

    profile: NormalPolicyProfile
    ready_request: Request
    ready_outcome: Outcome
    ready_receipt_digest: str
    publication: NormalPublicationEvidence | None = None
    publication_receipt_digest: str | None = None


def _af227_role_receipt_is_distinct(
    binding: Binding, profile: NormalPolicyProfile, receipt: object,
) -> bool:
    """Do not accept a role-phase receipt from a native pin/custody domain."""
    promotion = binding.promotion
    return (
        _digest(receipt) and promotion is not None
        and receipt not in (
            binding.plan_digest,
            binding.original.selector_digest, binding.original.artifact_digest,
            binding.candidate.selector_digest, binding.candidate.artifact_digest,
            binding.receipt_digest,
            promotion.ready.selector_digest, promotion.ready.artifact_digest,
            promotion.receipt_digest,
            profile.release.selector_digest, profile.release.artifact_digest,
            profile.custody_receipt_digest,
            profile.maintenance_policy_digest, profile.normal_policy_digest,
        )
    )


def af227_publication_evidence_matches(
    binding: Binding, profile: NormalPolicyProfile,
    ready_receipt_digest: str, ready_request: Request,
    ready_outcome: Outcome, evidence: object,
) -> bool:
    """Compare the specific AF227 M -> P observations, without an effect.

    The owner must independently authenticate the role, sealed profile,
    prior request/result and continuous exclusion. Here the selector and
    custody identify disk publication; the policy digest identifies the
    effective loaded manager properties. Neither substitutes for the other.
    """
    if not (
        _normal_policy_profile(binding, profile)
        and binding.listener_required is True
        and profile.normal_force_restart_empty is True
        and _af227_role_receipt_is_distinct(binding, profile, ready_receipt_digest)
        and _valid_request(binding, ready_request)
        and ready_request.phase is Phase.START_READY_CANDIDATE
        and _outcome(ready_outcome)
        and ready_outcome.state == "OBSERVED" and ready_outcome.attempted is True
        and ready_outcome.reason == "phase-postcondition-proved"
        and _active(binding, ready_outcome.after, binding.promotion.ready)
        and ready_outcome.after.generation not in (
            binding.original_generation, ready_request.retired,
        )
        and type(evidence) is NormalPublicationEvidence
        and _binding(evidence.binding)
        and _digest(evidence.prior_ready_receipt_digest)
        and all(_policy_sample(v) for v in (
            evidence.before, evidence.published, evidence.readback,
        ))
    ):
        return False
    before = evidence.before
    if not (
        evidence.binding == binding
        and evidence.prior_ready_receipt_digest == ready_receipt_digest
        and before.observation == ready_outcome.after
        and before.effective_restart == "no" and before.force_restart_empty is True
        and before.policy_digest == profile.maintenance_policy_digest
    ):
        return False
    # Only the disk selector/custody and pending reload may change at P.
    expected = replace(before, observation=replace(
        before.observation,
        selector_digest=profile.release.selector_digest,
        custody=CustodyProof(CustodyState.CANDIDATE, profile.custody_receipt_digest),
        need_daemon_reload=True,
    ))
    return evidence.published == expected and evidence.readback == expected


def af227_normal_policy_evidence_matches(
    binding: Binding, profile: NormalPolicyProfile,
    ready_receipt_digest: str, ready_request: Request, ready_outcome: Outcome,
    publication_receipt_digest: str, publication: object, confirmation: object,
) -> bool:
    """Require separate, consistent P and N evidence; never authorize release.

    The publication receipt digest must come from the existing authenticated
    role-local predecessor lookup, not from the last other participant.
    Equality here neither authenticates the receipt nor establishes that
    the observations occurred. The owner still supplies those guarantees.
    """
    if not (
        af227_publication_evidence_matches(
            binding, profile, ready_receipt_digest, ready_request, ready_outcome,
            publication,
        )
        and _af227_role_receipt_is_distinct(binding, profile, publication_receipt_digest)
        and publication_receipt_digest != ready_receipt_digest
        and type(confirmation) is NormalConfirmationEvidence
        and _binding(confirmation.binding)
        and _digest(confirmation.prior_publication_receipt_digest)
        and all(_policy_sample(v) for v in (
            confirmation.before, confirmation.confirmed, confirmation.readback,
        ))
    ):
        return False
    if not (
        confirmation.binding == binding
        and confirmation.prior_publication_receipt_digest == publication_receipt_digest
        and confirmation.before == publication.published
    ):
        return False
    # Reuse the generic Ready -> Normal check for the stable N observation;
    # it does not by itself prove P. AF227's fixed force-set is checked above.
    return normal_policy_evidence_matches(
        binding, profile, ready_receipt_digest, ready_request, ready_outcome,
        NormalPolicyEvidence(
            binding, ready_receipt_digest, publication.before,
            confirmation.confirmed, confirmation.readback,
        ),
    )



@dataclass(frozen=True, slots=True)
class RetainedPReconciliation:
    """F35 original event14 HOLD and appended event15 RECONCILED; NOT observed P.

    These are *references*, never authority. The F35 original owner must
    independently verify the exact persisted SHA chain, original SQL CLAIMED,
    root CI fence, historical Ready event12 and current AF227 D1 readbacks
    while holding the existing original kernel flock before reserving N.
    """

    operation: str
    ready_observed_event12_sha256: str
    hold_event14_sha256: str
    reconciled_event15_sha256: str
    original_sql_claim_sha256: str
    original_ci_hold_sha256: str
    native_ready_receipt_sha256: str
    native_normal_receipt_sha256: str


@dataclass(frozen=True, slots=True)
class RetainedNormalNPlan:
    """Read-only fifth-P recovery shape, disjoint from NormalPolicyPhasePlan.

    Never convert event14 HOLD or event15 RECONCILED into P OBSERVED.
    Merely possessing a value of this type cannot invoke the phase executor.
    """

    profile: NormalPolicyProfile
    ready_request: Request
    ready_outcome: Outcome
    ready_receipt_digest: str
    predecessor: RetainedPReconciliation
    published: PolicySample


def retained_normal_n_predecessor_matches(
    binding: Binding, request: Request, plan: object,
) -> bool:
    """Compare exact retained-P preimage WITHOUT granting N or sealing a host.

    F35 must supply and authenticate all event references from its original
    append-only journal, own claimed SQL and CI exclusions. AF227 must supply
    genuine current Native Normal+Ready receipts and loaded process identity.
    This pure validator cannot replace the original JIT effect authority.
    """
    if not (
        type(plan) is RetainedNormalNPlan
        and _normal_policy_profile(binding, plan.profile)
        and binding.listener_required is True
        and plan.profile.normal_force_restart_empty is True
        and type(request) is Request
        and _valid_request(binding, request)
        and request.phase is Phase.CONFIRM_NORMAL_POLICY
        and request.retired == binding.original_generation
        and type(plan.predecessor) is RetainedPReconciliation
        and type(plan.ready_request) is Request
        and _valid_request(binding, plan.ready_request)
        and plan.ready_request.phase is Phase.START_READY_CANDIDATE
        and request.lineage == plan.ready_request.lineage
        and type(plan.ready_outcome) is Outcome
        and plan.ready_outcome.state == "OBSERVED"
        and plan.ready_outcome.reason == "phase-postcondition-proved"
        and plan.ready_outcome.attempted is True
        and _active(binding, plan.ready_outcome.after, binding.promotion.ready)
        and _af227_role_receipt_is_distinct(
            binding, plan.profile, plan.ready_receipt_digest,
        )
        and _policy_sample(plan.published)
    ):
        return False
    p = plan.predecessor
    receipt_values = (
        p.ready_observed_event12_sha256,
        p.hold_event14_sha256,
        p.reconciled_event15_sha256,
        p.original_sql_claim_sha256,
        p.original_ci_hold_sha256,
        p.native_ready_receipt_sha256,
        p.native_normal_receipt_sha256,
    )
    if not (
        p.operation == binding.operation
        and all(_digest(value) for value in receipt_values)
        and len(set(receipt_values)) == len(receipt_values)
        and p.ready_observed_event12_sha256 == plan.ready_receipt_digest
        and p.native_ready_receipt_sha256 == binding.promotion.receipt_digest
        and p.native_normal_receipt_sha256 == plan.profile.custody_receipt_digest
        and plan.ready_outcome.after.generation == request.expected_before.generation
        and plan.ready_outcome.after.need_daemon_reload is False
        and plan.published.observation == request.expected_before
        and plan.published.effective_restart == "no"
        and plan.published.force_restart_empty is True
        and plan.published.policy_digest == plan.profile.maintenance_policy_digest
    ):
        return False
    expected = replace(
        plan.ready_outcome.after,
        selector_digest=plan.profile.release.selector_digest,
        custody=CustodyProof(CustodyState.CANDIDATE, plan.profile.custody_receipt_digest),
        need_daemon_reload=True,
    )
    return plan.published.observation == expected


def retained_normal_n_confirmation_matches(
    binding: Binding, request: Request, plan: object, confirmation: object,
) -> bool:
    """Compare post-N policy only; never authorize reload or SQL ACK."""
    if not (
        retained_normal_n_predecessor_matches(binding, request, plan)
        and type(confirmation) is NormalConfirmationEvidence
        and _binding(confirmation.binding)
        and _digest(confirmation.prior_publication_receipt_digest)
        and all(_policy_sample(sample) for sample in (
            confirmation.before, confirmation.confirmed, confirmation.readback,
        ))
        and confirmation.binding == binding
        and confirmation.prior_publication_receipt_digest
        == plan.predecessor.reconciled_event15_sha256
        and confirmation.before == plan.published
    ):
        return False
    ready_policy = replace(
        plan.published, observation=plan.ready_outcome.after,
    )
    return normal_policy_evidence_matches(
        binding, plan.profile, plan.ready_receipt_digest,
        plan.ready_request, plan.ready_outcome,
        NormalPolicyEvidence(
            binding, plan.ready_receipt_digest, ready_policy,
            confirmation.confirmed, confirmation.readback,
        ),
    )


def _normal_phase_plan_valid(
    binding: Binding, request: Request, plan: object,
) -> bool:
    """Structural admission only. The existing Fabric issuer owns authenticity."""
    if not (
        type(plan) is NormalPolicyPhasePlan
        and _normal_policy_profile(binding, plan.profile)
        and binding.listener_required is True
        and plan.profile.normal_force_restart_empty is True
        and _af227_role_receipt_is_distinct(binding, plan.profile, plan.ready_receipt_digest)
        and _valid_request(binding, plan.ready_request)
        and plan.ready_request.phase is Phase.START_READY_CANDIDATE
        and _outcome(plan.ready_outcome)
        and plan.ready_outcome.state == "OBSERVED"
        and plan.ready_outcome.attempted is True
        and plan.ready_outcome.reason == "phase-postcondition-proved"
        and _active(binding, plan.ready_outcome.after, binding.promotion.ready)
        and request.lineage == plan.ready_request.lineage
        and request.retired == binding.original_generation
    ):
        return False
    if request.phase is Phase.PUBLISH_NORMAL_POLICY:
        return (
            plan.publication is None
            and plan.publication_receipt_digest is None
            and request.expected_before == plan.ready_outcome.after
        )
    if request.phase is Phase.CONFIRM_NORMAL_POLICY:
        return (
            af227_publication_evidence_matches(
                binding, plan.profile, plan.ready_receipt_digest,
                plan.ready_request, plan.ready_outcome, plan.publication,
            )
            and _af227_role_receipt_is_distinct(
                binding, plan.profile, plan.publication_receipt_digest,
            )
            and plan.publication_receipt_digest != plan.ready_receipt_digest
            and request.expected_before == plan.publication.published.observation
        )
    return False

def _post_p_recovery_plan_valid(
    binding: Binding, request: Request, plan: object,
) -> bool:
    """A distinct C3 recovery predecessor; actual authenticity stays in Fabric.

    Reuse the existing P evidence rather than inventing a second journal or
    treating the Normal disk selector as proof of successful publication.
    """
    if not (
        type(plan) is NormalPolicyPhasePlan
        and plan.publication is not None
        and type(plan.publication) is NormalPublicationEvidence
        and _digest(plan.publication_receipt_digest)
        and type(plan.ready_outcome) is Outcome
        and _observation(plan.ready_outcome.after)
        and _generation(plan.ready_outcome.after.generation)
        and request.retired == plan.ready_outcome.after.generation
    ):
        return False
    # Reuse the already reviewed Ready -> P admission and exact role-local
    # receipt checks, with no assumption that N ever succeeded.
    previous = replace(
        request, phase=Phase.CONFIRM_NORMAL_POLICY,
        expected_before=plan.publication.published.observation,
        retired=binding.original_generation,
    )
    if not _normal_phase_plan_valid(binding, previous, plan):
        return False
    published = plan.publication.published.observation
    if request.phase is Phase.STOP_PUBLISHED_NORMAL:
        return request.expected_before == published
    if request.phase is not Phase.RESTORE_ORIGINAL_AFTER_P:
        return False
    # A crash after P may have retired Ready without a successful stop phase.
    # The native owner still needs explicit Fabric recovery authorization.
    stopped = replace(
        published, generation=None, artifact_digest=None, listener="absent",
        cgroup_empty=True, state="inactive", readiness="not-running",
    )
    return request.expected_before in (
        stopped, replace(stopped, need_daemon_reload=False),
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
    if request.phase in (
        Phase.STOP_PUBLISHED_NORMAL, Phase.RESTORE_ORIGINAL_AFTER_P,
    ):
        return (
            promotion is not None
            and type(lineage) is PromotionLineage
            and _generation(lineage.held_generation)
            and lineage.held_generation.boot == binding.original_generation.boot
            and lineage.held_generation != binding.original_generation
            and _digest(lineage.prior_receipt_digest)
            and retired not in (binding.original_generation, lineage.held_generation)
            and _observation(before)
            and before.target == binding.target and before.manager == binding.manager
            and before.boot == binding.original_generation.boot
            and before.unit_loaded is True and before.pending_jobs == 0
            and (
                before.need_daemon_reload is True
                or (
                    request.phase is Phase.RESTORE_ORIGINAL_AFTER_P
                    and before.need_daemon_reload is False
                )
            )
            and (
                (
                    request.phase is Phase.STOP_PUBLISHED_NORMAL
                    and before.generation == retired
                    and before.artifact_digest == promotion.ready.artifact_digest
                    and before.cgroup_empty is False
                    and before.listener == ("owned" if binding.listener_required else "absent")
                    and before.state == "active" and before.readiness == "ready"
                )
                or (
                    request.phase is Phase.RESTORE_ORIGINAL_AFTER_P
                    and before.generation is None and before.artifact_digest is None
                    and before.cgroup_empty is True and before.listener == "absent"
                    and before.state == "inactive" and before.readiness == "not-running"
                )
            )
        )
    if request.phase in (Phase.PUBLISH_NORMAL_POLICY, Phase.CONFIRM_NORMAL_POLICY):
        # P/N are same-process policy changes, never stop/start transitions.
        # The actual Ready/Normal selector is checked by the owner-bound plan.
        return (
            promotion is not None
            and type(lineage) is PromotionLineage
            and _generation(lineage.held_generation)
            and lineage.held_generation != binding.original_generation
            and lineage.held_generation.boot == binding.original_generation.boot
            and _digest(lineage.prior_receipt_digest)
            and retired == binding.original_generation
            and _observation(before)
            and before.target == binding.target and before.manager == binding.manager
            and before.boot == binding.original_generation.boot
            and _generation(before.generation)
            and before.generation not in (retired, lineage.held_generation)
            and before.artifact_digest == promotion.ready.artifact_digest
            and before.cgroup_empty is False
            and before.listener == ("owned" if binding.listener_required else "absent")
            and before.pending_jobs == 0 and before.unit_loaded is True
            and before.state == "active" and before.readiness == "ready"
        )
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


def _normal_reload_and_samples(
    host: FixedHost, mutate: Callable[[Callable[[], None]], None],
) -> tuple[PolicySample, PolicySample]:
    """The ONE existing native N manager-reload operation, with two readbacks."""
    mutate(host.reload_manager)
    return host.observe_policy(), host.observe_policy()


class BoundedMaintenanceExecutor:
    """One owner-bound phase at a time; no automatic restart or recovery."""

    def __init__(
        self,
        *,
        binding: Binding,
        host: FixedHost,
        authority: FabricPhaseAuthority | None = None,
        normal_plan: NormalPolicyPhasePlan | None = None,
    ) -> None:
        if not _binding(binding):
            raise ValueError("invalid private maintenance binding")
        self._binding = binding
        self._host = host
        self._authority = authority
        self._normal_plan = normal_plan

    @staticmethod
    def execute_retained_original_n_once(
        *, host: FixedHost, request: object,
    ) -> Outcome:
        """Re-admit ONLY the original fifth P-HOLD to the EXISTING N effect.

        F35 rechecks original journal event12/14/15, SQL CLAIMED, CI HOLD,
        live Native Normal and owner flock; it fsyncs event16 BEFORE invoking
        this callback and owns event17 on success/uncertainty. There is no
        fabricated old Held PID, synthetic P-observed or second systemd API.
        """
        from .f35_af227_native_fixedhost import (
            AF227RetainedNormalFixedHost,
            RetainedNativeNRequest,
        )

        if (
            type(host) is not AF227RetainedNormalFixedHost
            or type(request) is not RetainedNativeNRequest
            or request.binding != host._binding
            or request.phase is not Phase.CONFIRM_NORMAL_POLICY
            or host._f35._owner.host is not host
        ):
            return Outcome("BLOCKED", "retained-original-native-binding-unavailable")
        profile = host._normal_profile
        if (
            type(profile) is not NormalPolicyProfile
            or host._normal_profile_sealed is not True
            or host._f35.retained_original_n_predecessor_readonly()
            != host._retained_predecessor
        ):
            return Outcome("BLOCKED", "retained-original-authenticated-p-unavailable")
        try:
            before, again = host.observe_policy(), host.observe_policy()
            observed = before.observation
            if (
                before != again or observed != request.expected_before
                or observed.state != "active" or observed.readiness != "ready"
                or observed.listener != "owned" or observed.cgroup_empty is not False
                or observed.unit_loaded is not True or observed.pending_jobs != 0
                or observed.need_daemon_reload is not True
                or observed.selector_digest != profile.release.selector_digest
                or observed.artifact_digest != profile.release.artifact_digest
                or observed.custody != CustodyProof(
                    CustodyState.CANDIDATE, profile.custody_receipt_digest,
                )
                or before.effective_restart != "no"
                or before.force_restart_empty is not True
                or before.policy_digest != profile.maintenance_policy_digest
                or observed.generation is None
                or (
                    observed.generation.boot, observed.generation.pid,
                    observed.generation.start_ticks,
                ) != host._retained_predecessor.live_generation
            ):
                return Outcome("BLOCKED", "retained-original-p-native-preimage-unproved")
        except Exception:  # noqa: BLE001 - fail closed on native readback error
            return Outcome("BLOCKED", "retained-original-p-readback-unavailable")

        invoked, attempted = False, False
        lock = Lock()

        def guarded(guard: PhaseGuard) -> Outcome:
            nonlocal invoked, attempted
            with lock:
                if invoked:
                    return Outcome("HOLD", "retained-original-n-callback-replay", attempted)
                invoked = True

            def check_guard() -> None:
                if guard.revalidate(request) is not None:
                    raise RuntimeError("original F35 retained N guard rejected")

            def mutate(operation: Callable[[], None]) -> None:
                nonlocal attempted
                check_guard()
                attempted = True
                operation()

            check_guard()
            if host.observe_policy() != before or host.observe_policy() != before:
                return Outcome("BLOCKED", "retained-original-n-jit-preimage-drift")
            confirmed, readback = _normal_reload_and_samples(host, mutate)
            after = confirmed.observation
            # The SAME loaded D1 process must remain. Only effective systemd
            # Restart changes after manager reload; it must never start/stop.
            if (
                confirmed != readback or confirmed.restart_count != before.restart_count
                or after != replace(observed, need_daemon_reload=False)
                or confirmed.effective_restart != "on-failure"
                or confirmed.force_restart_empty is not True
                or confirmed.policy_digest != profile.normal_policy_digest
            ):
                return Outcome("HOLD", "retained-original-n-postcondition-unproved", attempted)
            check_guard()
            return Outcome("OBSERVED", "phase-postcondition-proved", True, after)

        return host.executor_authority().execute_retained_original_n_once(
            request, guarded,
        )

    def _execute_normal_phase(
        self, request: Request, before: Observation,
        check_guard: Callable[[], None], mutate: Callable[[Callable[[], None]], None],
    ) -> Outcome:
        """Effectful P/N under the same admitted Fabric callback as other phases.

        The existing owner host supplies native CAS and systemd readback.
        Publication never reloads; confirmation only reloads, never restarts.
        Any possible post-effect ambiguity remains HOLD for reconciliation.
        """
        binding = self._binding
        plan = self._normal_plan
        assert plan is not None and request.lineage is not None
        if (
            self._host.generation_absent(request.retired) is not True
            or self._host.generation_absent(request.lineage.held_generation) is not True
        ):
            return Outcome("BLOCKED", "retired-generation-unproved")
        before_policy = self._host.observe_policy()
        if not _policy_sample(before_policy) or before_policy.observation != before:
            return Outcome("BLOCKED", "normal-policy-preimage-unproved")
        if request.phase is Phase.PUBLISH_NORMAL_POLICY:
            expected = replace(before_policy, observation=replace(
                before,
                selector_digest=plan.profile.release.selector_digest,
                custody=CustodyProof(
                    CustodyState.CANDIDATE, plan.profile.custody_receipt_digest,
                ),
                need_daemon_reload=True,
            ))
            # Check full M -> expected P before touching the native disk selector.
            if not af227_publication_evidence_matches(
                binding, plan.profile, plan.ready_receipt_digest,
                plan.ready_request, plan.ready_outcome,
                NormalPublicationEvidence(
                    binding, plan.ready_receipt_digest, before_policy,
                    expected, expected,
                ),
            ):
                return Outcome("BLOCKED", "normal-policy-ready-unproved")
            mutate(self._host.publish_normal_policy)
            published = self._host.observe_policy()
            readback = self._host.observe_policy()
            verified = af227_publication_evidence_matches(
                binding, plan.profile, plan.ready_receipt_digest,
                plan.ready_request, plan.ready_outcome,
                NormalPublicationEvidence(
                    binding, plan.ready_receipt_digest, before_policy,
                    published, readback,
                ),
            )
            after = published
        else:
            # Existing authenticated owner must supply real P receipt, not
            # infer it from the already-published Normal selector.
            if before_policy != plan.publication.published:
                return Outcome("BLOCKED", "normal-policy-publication-unproved")
            confirmed, readback = _normal_reload_and_samples(self._host, mutate)
            verified = af227_normal_policy_evidence_matches(
                binding, plan.profile, plan.ready_receipt_digest,
                plan.ready_request, plan.ready_outcome,
                plan.publication_receipt_digest, plan.publication,
                NormalConfirmationEvidence(
                    binding, plan.publication_receipt_digest,
                    before_policy, confirmed, readback,
                ),
            )
            after = confirmed
        if (
            not verified
            or self._host.generation_absent(request.retired) is not True
            or self._host.generation_absent(request.lineage.held_generation) is not True
        ):
            return Outcome("HOLD", "native-policy-postcondition-unproved", True)
        check_guard()
        return Outcome("OBSERVED", "phase-postcondition-proved", True, after.observation)

    def _execute_post_p_recovery(
        self, request: Request, before: Observation,
        check_guard: Callable[[], None], mutate: Callable[[Callable[[], None]], None],
    ) -> Outcome:
        """Typed post-P C3 action; no implicit retry or automatic recovery."""
        binding = self._binding
        plan = self._normal_plan
        assert plan is not None and plan.publication is not None
        assert request.lineage is not None
        ready = request.retired
        if (
            self._host.generation_absent(binding.original_generation) is not True
            or self._host.generation_absent(request.lineage.held_generation) is not True
            or (
                request.phase is Phase.RESTORE_ORIGINAL_AFTER_P
                and self._host.generation_absent(ready) is not True
            )
        ):
            return Outcome("BLOCKED", "recovery-generation-unproved")
        before_policy = self._host.observe_policy()
        if not _policy_sample(before_policy) or before_policy.observation != before:
            return Outcome("BLOCKED", "recovery-native-preimage-unproved")
        expected_p = plan.publication.published
        # Real systemd may load the already-published Normal drop-in as the
        # unit stops, without an explicit daemon-reload from this executor.
        # Both outcomes require exactly the same absent PID/cgroup/listener;
        # the reloaded variant must match the PREBOUND Normal policy digest.
        stopped_observation = replace(
            expected_p.observation, generation=None, artifact_digest=None,
            listener="absent", cgroup_empty=True,
            state="inactive", readiness="not-running",
        )
        expected_stopped = replace(expected_p, observation=stopped_observation)
        stopped_autoreloaded = replace(
            expected_stopped,
            observation=replace(stopped_observation, need_daemon_reload=False),
            effective_restart="on-failure",
            policy_digest=plan.profile.normal_policy_digest,
        )
        if request.phase is Phase.STOP_PUBLISHED_NORMAL:
            if before_policy != expected_p:
                return Outcome("BLOCKED", "recovery-published-policy-unproved")
            mutate(self._host.stop)
            observed = self._host.observe_policy()
            readback = self._host.observe_policy()
            if (
                observed not in (expected_stopped, stopped_autoreloaded)
                or readback != observed
                or self._host.generation_absent(ready) is not True
            ):
                return Outcome("HOLD", "post-p-stop-unproved", True)
            check_guard()
            return Outcome("OBSERVED", "phase-postcondition-proved", True, observed.observation)

        if before_policy not in (expected_stopped, stopped_autoreloaded):
            return Outcome("BLOCKED", "recovery-published-stop-unproved")
        # Only the prebound AF227 native post-P CAS may replace the selector.
        # The generic pre-P cancel/recover operation cannot handle this state.
        mutate(self._host.recover_published_normal)
        # C3 is first a FILE-only Original restoration. Prove the exact
        # original disk selector/receipt twice while the loaded manager still
        # reflects maintenance; a silent or partial native CAS must never
        # trigger the next, separately guarded daemon-reload.
        expected_original_disk = replace(
            before_policy, observation=replace(
                before,
                selector_digest=binding.original.selector_digest,
                custody=CustodyProof(CustodyState.ORIGINAL, binding.receipt_digest),
                # If stop auto-loaded Normal, deleting that drop-in MUST make
                # the cached systemd Normal policy stale before C3 reload.
                need_daemon_reload=True,
            ),
        )
        # The native Original CAS may itself cause systemd to auto-load the
        # restored unit, exactly as STOP can auto-load published Normal.
        # Accept only the pinned maintenance policy and its Restart=no
        # preimage; a mismatched/stale policy remains HOLD before restart.
        auto_original_disk = replace(
            expected_original_disk,
            observation=replace(
                expected_original_disk.observation, need_daemon_reload=False,
            ),
            effective_restart="no",
            policy_digest=plan.profile.maintenance_policy_digest,
        )
        disk = self._host.observe_policy()
        disk_readback = self._host.observe_policy()
        if (
            not _policy_sample(disk)
            or not _policy_sample(disk_readback)
            or disk not in (expected_original_disk, auto_original_disk)
            or disk_readback != disk
            or self._host.generation_absent(ready) is not True
        ):
            return Outcome("HOLD", "recovery-original-disk-unproved", True)
        mutate(self._host.reload_manager)
        stopped_original = self._host.observe()
        if (
            not _stopped(binding, stopped_original, binding.original)
            or not _start_custody(binding, stopped_original, binding.original)
            or self._host.generation_absent(ready) is not True
        ):
            return Outcome("HOLD", "recovery-original-prestart-unproved", True)
        mutate(self._host.start)
        after = self._host.observe()
        if (
            not _active(binding, after, binding.original)
            or after.generation in (
                binding.original_generation, request.lineage.held_generation, ready,
            )
            or self._host.generation_absent(ready) is not True
        ):
            return Outcome("HOLD", "recovery-original-restart-unproved", True)
        check_guard()
        return Outcome("OBSERVED", "phase-postcondition-proved", True, after)

    def execute(self, request: Request) -> Outcome:
        binding = self._binding
        if not _valid_request(binding, request):
            return Outcome("BLOCKED", "invalid-phase-binding")
        if (
            request.phase in (Phase.PUBLISH_NORMAL_POLICY, Phase.CONFIRM_NORMAL_POLICY)
            and not _normal_phase_plan_valid(binding, request, self._normal_plan)
        ):
            return Outcome("BLOCKED", "normal-policy-owner-unavailable")
        if (
            request.phase in (
                Phase.STOP_PUBLISHED_NORMAL, Phase.RESTORE_ORIGINAL_AFTER_P,
            )
            and not _post_p_recovery_plan_valid(binding, request, self._normal_plan)
        ):
            return Outcome("BLOCKED", "post-p-original-recovery-unavailable")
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
                        # C3: Normal is already published on disk but Ready
                        # vanished before N. Retain the same Fabric operation
                        # for owner reconciliation; do NOT restart Normal here.
                        if (
                            request.phase is Phase.CONFIRM_NORMAL_POLICY
                            and self._normal_plan is not None
                            and _observation(before)
                            and before.selector_digest
                            == self._normal_plan.profile.release.selector_digest
                            and before.generation is None
                            and before.cgroup_empty is True
                            and before.listener == "absent"
                            and before.state == "inactive"
                        ):
                            receipt = Outcome(
                                "HOLD", "post-publication-ready-generation-lost",
                            )
                        else:
                            receipt = Outcome("BLOCKED", "preimage-drift")
                        return receipt
                    phase = request.phase
                    if phase in (
                        Phase.STOP_PUBLISHED_NORMAL, Phase.RESTORE_ORIGINAL_AFTER_P,
                    ):
                        receipt = self._execute_post_p_recovery(
                            request, before, check_guard, mutate,
                        )
                        return receipt
                    if phase in (Phase.PUBLISH_NORMAL_POLICY, Phase.CONFIRM_NORMAL_POLICY):
                        receipt = self._execute_normal_phase(
                            request, before, check_guard, mutate,
                        )
                        return receipt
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
                            # A successful native CAS return alone does not
                            # prove that the new disk selector and retained
                            # owner receipt were actually published. Refuse a
                            # manager reload until two independent stable
                            # pre-reload observations prove the exact target.
                            disk = self._host.observe()
                            disk_readback = self._host.observe()
                            if (
                                not _observation(disk)
                                or disk_readback != disk
                                or disk.target != binding.target
                                or disk.manager != binding.manager
                                or disk.boot != binding.original_generation.boot
                                or disk.selector_digest != release.selector_digest
                                or not _start_custody(binding, disk, release)
                                or disk.generation is not None
                                or disk.artifact_digest is not None
                                or disk.listener != "absent"
                                or disk.cgroup_empty is not True
                                or disk.pending_jobs != 0
                                or disk.unit_loaded is not True
                                or disk.state != "inactive"
                                or disk.readiness != "not-running"
                                or self._host.generation_absent(request.retired) is not True
                            ):
                                receipt = Outcome(
                                    "HOLD", "pre-reload-native-selector-unproved", True,
                                )
                                return receipt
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
