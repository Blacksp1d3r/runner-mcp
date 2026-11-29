# KOP | Eigenaar: Blacksp1d3r | Project: Runner-MCP | Programma: F35 | Datum: 2026-11-28 | Doel: normal-policy evidence consistency
"""Synthetic, effect-free normal-policy evidence checks; no runtime authority."""
from dataclasses import replace

import pytest

from runner_mcp.bounded_maintenance_executor import (
    Binding,
    CustodyProof,
    CustodyState,
    Generation,
    NormalPolicyEvidence,
    NormalPolicyProfile,
    Observation,
    Outcome,
    Phase,
    PolicySample,
    Promotion,
    PromotionLineage,
    Release,
    Request,
    normal_policy_evidence_matches,
)


def digest(c):
    return c * 64


OLD = Generation("boot", 10, 100)
HELD = Generation("boot", 11, 110)
READY = Generation("boot", 12, 120)
ORIGINAL = Release(digest("1"), digest("2"))
HELD_RELEASE = Release(digest("3"), digest("4"))
READY_RELEASE = Release(digest("5"), HELD_RELEASE.artifact_digest)
NORMAL_RELEASE = Release(digest("6"), HELD_RELEASE.artifact_digest)
BINDING = Binding(
    "operation", "owner", 7, "topology", digest("9"), "target", "manager",
    ORIGINAL, HELD_RELEASE, OLD, True, "held", digest("7"),
    Promotion(READY_RELEASE, digest("8")),
)
PROFILE = NormalPolicyProfile(NORMAL_RELEASE, digest("a"), digest("b"), digest("c"), True)
PRIOR = digest("d")


def active(release, custody):
    return Observation(
        BINDING.target, BINDING.manager, READY.boot, release.selector_digest,
        READY, release.artifact_digest, "owned", False, 0, True, "active", "ready",
        custody=CustodyProof(CustodyState.CANDIDATE, custody),
    )


BEFORE_OBS = active(READY_RELEASE, BINDING.promotion.receipt_digest)
AFTER_OBS = active(NORMAL_RELEASE, PROFILE.custody_receipt_digest)
BEFORE = PolicySample(BEFORE_OBS, "no", True, 3, PROFILE.maintenance_policy_digest)
AFTER = PolicySample(AFTER_OBS, "on-failure", True, 3, PROFILE.normal_policy_digest)
STOPPED_HELD = Observation(
    BINDING.target, BINDING.manager, READY.boot, HELD_RELEASE.selector_digest,
    None, None, "absent", True, 0, True, "inactive", "not-running",
    custody=CustodyProof(CustodyState.CANDIDATE, BINDING.receipt_digest),
)
READY_REQUEST = Request(
    BINDING, Phase.START_READY_CANDIDATE, STOPPED_HELD, HELD,
    PromotionLineage(HELD, digest("e")),
)
OUTCOME = Outcome("OBSERVED", "phase-postcondition-proved", True, BEFORE_OBS)
EVIDENCE = NormalPolicyEvidence(BINDING, PRIOR, BEFORE, AFTER, AFTER)


def matches(
    evidence=EVIDENCE, *, binding=BINDING, profile=PROFILE,
    prior=PRIOR, request=READY_REQUEST, outcome=OUTCOME,
):
    return normal_policy_evidence_matches(binding, profile, prior, request, outcome, evidence)


def changed_after(**kw):
    sample = replace(AFTER, **kw)
    return replace(EVIDENCE, after=sample, readback=sample)


def changed_after_observation(**kw):
    return changed_after(observation=replace(AFTER_OBS, **kw))


def test_exact_same_generation_and_matching_readback():
    assert matches() is True


def test_sealed_normal_profile_can_preserve_nonempty_force_policy():
    profile = replace(PROFILE, normal_force_restart_empty=False)
    evidence = changed_after(force_restart_empty=False)
    assert matches(evidence, profile=profile) is True


@pytest.mark.parametrize("field,value", [
    ("target", "other"), ("manager", "other"), ("boot", "other"),
    ("selector_digest", READY_RELEASE.selector_digest),
    ("artifact_digest", ORIGINAL.artifact_digest),
    ("generation", Generation("boot", 13, 130)),
    ("generation", Generation("boot", 12, 121)),
    ("generation", OLD), ("generation", None),
    ("listener", "absent"), ("cgroup_empty", True), ("pending_jobs", 1),
    ("unit_loaded", False), ("state", "inactive"), ("readiness", "held"),
    ("need_daemon_reload", True), ("custody", None),
    ("custody", CustodyProof(CustodyState.CANDIDATE, digest("8"))),
    ("custody", CustodyProof(CustodyState.PREPARED, digest("a"))),
    ("pending_jobs", False),
])
def test_changed_native_role_observation_is_not_accepted(field, value):
    assert matches(changed_after_observation(**{field: value})) is False


@pytest.mark.parametrize("field,value", [
    ("effective_restart", "no"), ("effective_restart", None),
    ("force_restart_empty", False), ("force_restart_empty", 1),
    ("restart_count", 4), ("restart_count", -1), ("restart_count", True),
    ("restart_count", 2**64), ("policy_digest", digest("b")),
    ("policy_digest", "unknown"),
])
def test_changed_effective_normal_policy_is_not_accepted(field, value):
    assert matches(changed_after(**{field: value})) is False


@pytest.mark.parametrize("field,value", [
    ("effective_restart", "on-failure"), ("force_restart_empty", False),
    ("policy_digest", digest("c")), ("restart_count", 2),
    ("observation", replace(BEFORE_OBS, generation=Generation("boot", 14, 140))),
])
def test_maintenance_preimage_is_not_interchangeable(field, value):
    assert matches(replace(EVIDENCE, before=replace(BEFORE, **{field: value}))) is False


@pytest.mark.parametrize("field,value", [
    ("binding", replace(BINDING, owner="other")),
    ("binding", replace(BINDING, fence=8)),
    ("binding", replace(BINDING, operation="other")),
    ("binding", replace(BINDING, plan_digest=digest("e"))),
    ("prior_ready_receipt_digest", digest("e")),
    ("before", None), ("after", None), ("readback", None),
    ("readback", replace(AFTER, restart_count=4)),
    ("readback", replace(AFTER, observation=replace(AFTER_OBS, pending_jobs=1))),
])
def test_missing_or_contradictory_receipt_is_not_accepted(field, value):
    assert matches(replace(EVIDENCE, **{field: value})) is False


@pytest.mark.parametrize("field,value", [
    ("release", READY_RELEASE), ("release", HELD_RELEASE),
    ("release", ORIGINAL),
    ("release", replace(NORMAL_RELEASE, artifact_digest=digest("e"))),
    ("custody_receipt_digest", BINDING.receipt_digest),
    ("custody_receipt_digest", BINDING.promotion.receipt_digest),
    ("maintenance_policy_digest", PROFILE.normal_policy_digest),
    ("normal_force_restart_empty", 1),
])
def test_normal_profile_cannot_reuse_other_custody_or_artifact(field, value):
    assert matches(profile=replace(PROFILE, **{field: value})) is False


@pytest.mark.parametrize("outcome", [
    Outcome("HOLD", "unknown", True), Outcome("BLOCKED", "denied"),
    replace(OUTCOME, attempted=False), replace(OUTCOME, after=None),
    replace(OUTCOME, after=replace(BEFORE_OBS, generation=OLD)),
    replace(OUTCOME, after=replace(BEFORE_OBS, readiness="held")),
])
def test_prior_ready_receipt_must_be_independently_resolved(outcome):
    assert matches(outcome=outcome) is False


def test_no_promotion_no_normal_policy():
    assert matches(binding=replace(BINDING, promotion=None)) is False


def test_no_prior_receipt_no_match():
    assert matches(prior=None) is False


@pytest.mark.parametrize("prior_request", [
    None,
    replace(READY_REQUEST, phase=Phase.START_CANDIDATE),
    replace(READY_REQUEST, phase=Phase.STOP_READY_CANDIDATE),
    replace(READY_REQUEST, binding=replace(BINDING, fence=8)),
    replace(READY_REQUEST, lineage=None),
    replace(READY_REQUEST, retired=OLD),
])
def test_prior_receipt_must_name_exact_ready_transition(prior_request):
    assert matches(request=prior_request) is False


def test_ready_outcome_cannot_reuse_retired_held_generation():
    before = replace(BEFORE_OBS, generation=HELD)
    after = replace(AFTER_OBS, generation=HELD)
    sample = replace(AFTER, observation=after)
    evidence = replace(EVIDENCE, before=replace(BEFORE, observation=before), after=sample, readback=sample)
    assert matches(evidence, outcome=replace(OUTCOME, after=before)) is False


def test_ambiguous_prior_reason_cannot_count_as_ready():
    assert matches(outcome=replace(OUTCOME, reason="unknown")) is False


def test_non_listener_role_keeps_its_existing_expected_absence():
    binding = replace(BINDING, listener_required=False)
    before = replace(BEFORE_OBS, listener="absent")
    after = replace(AFTER_OBS, listener="absent")
    sample = replace(AFTER, observation=after)
    evidence = replace(EVIDENCE, binding=binding, before=replace(BEFORE, observation=before), after=sample, readback=sample)
    assert matches(evidence, binding=binding, request=replace(READY_REQUEST, binding=binding), outcome=replace(OUTCOME, after=before)) is True
