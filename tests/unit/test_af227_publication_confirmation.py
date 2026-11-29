# KOP | Eigenaar: Blacksp1d3r | Project: Runner-MCP | Programma: F35 | Doel: AF227 P/N bewijsreview
"""Synthetic observations only: no service effects, clock or lease authority."""
from dataclasses import replace

import pytest
from test_normal_policy_evidence import (
    AFTER,
    BEFORE,
    BINDING,
    EVIDENCE,
    HELD,
    OLD,
    OUTCOME,
    PRIOR,
    PROFILE,
    READY,
    READY_REQUEST,
    digest,
)

from runner_mcp.bounded_maintenance_executor import (
    CustodyProof,
    CustodyState,
    Generation,
    NormalConfirmationEvidence,
    NormalPublicationEvidence,
    af227_normal_policy_evidence_matches,
    af227_publication_evidence_matches,
    normal_policy_evidence_matches,
)

P_RECEIPT = digest("f")
P_OBS = replace(
    BEFORE.observation,
    selector_digest=PROFILE.release.selector_digest,
    custody=CustodyProof(CustodyState.CANDIDATE, PROFILE.custody_receipt_digest),
    need_daemon_reload=True,
)
P_SAMPLE = replace(BEFORE, observation=P_OBS)
PUBLICATION = NormalPublicationEvidence(BINDING, PRIOR, BEFORE, P_SAMPLE, P_SAMPLE)
CONFIRMATION = NormalConfirmationEvidence(BINDING, P_RECEIPT, P_SAMPLE, AFTER, AFTER)


def p_matches(publication=PUBLICATION, *, profile=PROFILE, binding=BINDING,
              ready_receipt=PRIOR, request=READY_REQUEST, outcome=OUTCOME):
    return af227_publication_evidence_matches(
        binding, profile, ready_receipt, request, outcome, publication,
    )


def n_matches(publication=PUBLICATION, confirmation=CONFIRMATION, *, profile=PROFILE,
              binding=BINDING, ready_receipt=PRIOR, p_receipt=P_RECEIPT,
              request=READY_REQUEST, outcome=OUTCOME):
    return af227_normal_policy_evidence_matches(
        binding, profile, ready_receipt, request, outcome, p_receipt, publication, confirmation,
    )


def with_p(sample):
    return replace(PUBLICATION, published=sample, readback=sample)


def with_n(sample):
    return replace(CONFIRMATION, confirmed=sample, readback=sample)


def test_exact_publication_and_confirmation():
    assert p_matches()
    assert n_matches()


def test_publication_is_not_confirmation():
    assert p_matches()
    assert not n_matches(confirmation=None)
    assert not n_matches(confirmation=with_n(P_SAMPLE))
    assert not n_matches(publication=None)


def test_generic_policy_not_widened_or_narrowed_for_other_roles():
    profile = replace(PROFILE, normal_force_restart_empty=False)
    normal = replace(AFTER, force_restart_empty=False)
    generic = replace(EVIDENCE, after=normal, readback=normal)
    assert normal_policy_evidence_matches(BINDING, profile, PRIOR, READY_REQUEST, OUTCOME, generic)
    assert not p_matches(profile=profile)
    assert not n_matches(confirmation=with_n(normal), profile=profile)


@pytest.mark.parametrize("value", [False, None, 0, 1, "true"])
def test_fixed_af227_force_set_cannot_be_relaxed(value):
    assert not p_matches(profile=replace(PROFILE, normal_force_restart_empty=value))


@pytest.mark.parametrize("field,value", [
    ("target", "other"), ("manager", "other"), ("boot", "other"),
    ("selector_digest", BEFORE.observation.selector_digest),
    ("artifact_digest", digest("e")),
    ("generation", OLD), ("generation", HELD),
    ("generation", Generation(READY.boot, READY.pid, READY.start_ticks + 1)),
    ("generation", None), ("listener", "absent"),
    ("cgroup_empty", True), ("pending_jobs", 1), ("pending_jobs", False),
    ("unit_loaded", False), ("state", "inactive"), ("readiness", "held"),
    ("need_daemon_reload", False), ("need_daemon_reload", 1),
    ("custody", None), ("custody", BEFORE.observation.custody),
    ("custody", CustodyProof(CustodyState.PREPARED, PROFILE.custody_receipt_digest)),
])
def test_publication_disk_and_process_invariants(field, value):
    sample = replace(P_SAMPLE, observation=replace(P_OBS, **{field: value}))
    assert not p_matches(with_p(sample))
    assert not n_matches(with_p(sample), replace(CONFIRMATION, before=sample))


@pytest.mark.parametrize("field,value", [
    ("effective_restart", "on-failure"), ("effective_restart", "unknown"),
    ("force_restart_empty", False), ("force_restart_empty", 1),
    ("restart_count", 4), ("restart_count", True), ("restart_count", -1),
    ("policy_digest", PROFILE.normal_policy_digest),
])
def test_loaded_manager_still_maintenance_at_publication(field, value):
    assert not p_matches(with_p(replace(P_SAMPLE, **{field: value})))


@pytest.mark.parametrize("receipt", [None, "bad", PRIOR, BINDING.receipt_digest,
                                      BINDING.promotion.receipt_digest, PROFILE.custody_receipt_digest])
def test_confirmation_requires_distinct_publication_receipt(receipt):
    assert not n_matches(p_receipt=receipt, confirmation=replace(
        CONFIRMATION, prior_publication_receipt_digest=receipt,
    ))


@pytest.mark.parametrize("field,value", [
    ("binding", replace(BINDING, owner="other")),
    ("binding", replace(BINDING, fence=8)),
    ("binding", replace(BINDING, target="peer")),
    ("prior_ready_receipt_digest", digest("a")),
    ("before", None), ("published", None), ("readback", None),
    ("readback", replace(P_SAMPLE, restart_count=4)),
])
def test_publication_needs_exact_ready_lineage_and_readback(field, value):
    assert not p_matches(replace(PUBLICATION, **{field: value}))


@pytest.mark.parametrize("field,value", [
    ("binding", replace(BINDING, owner="other")),
    ("binding", replace(BINDING, fence=8)),
    ("binding", replace(BINDING, operation="other")),
    ("prior_publication_receipt_digest", PRIOR),
    ("prior_publication_receipt_digest", digest("e")),
    ("before", BEFORE), ("before", AFTER), ("before", None),
    ("confirmed", None), ("readback", None),
    ("readback", replace(AFTER, restart_count=4)),
])
def test_confirmation_needs_exact_publication_lineage_and_readback(field, value):
    assert not n_matches(confirmation=replace(CONFIRMATION, **{field: value}))


@pytest.mark.parametrize("sample", [
    replace(AFTER, force_restart_empty=False),
    replace(AFTER, restart_count=4),
    replace(AFTER, observation=replace(AFTER.observation, generation=HELD)),
    replace(AFTER, observation=replace(AFTER.observation, pending_jobs=1)),
    replace(AFTER, observation=replace(AFTER.observation, need_daemon_reload=True)),
    replace(AFTER, policy_digest=PROFILE.maintenance_policy_digest),
])
def test_normal_confirmation_preserves_process_and_effective_policy(sample):
    assert not n_matches(confirmation=with_n(sample))


class EqualityAlias(str):
    def __eq__(self, other):
        raise AssertionError("unvalidated equality")


@pytest.mark.parametrize("field", ["selector_digest", "manager", "target"])
def test_publication_validates_primitive_types_before_equality(field):
    sample = replace(P_SAMPLE, observation=replace(P_OBS, **{field: EqualityAlias("alias")}))
    assert not p_matches(with_p(sample))


def test_publication_receipt_alias_refused_before_equality():
    assert not n_matches(p_receipt=EqualityAlias(P_RECEIPT))
    assert not n_matches(confirmation=replace(
        CONFIRMATION, prior_publication_receipt_digest=EqualityAlias(P_RECEIPT),
    ))


AF227_NATIVE_PIN_ALIASES = [
    BINDING.plan_digest,
    BINDING.original.selector_digest,
    BINDING.original.artifact_digest,
    BINDING.candidate.selector_digest,
    BINDING.candidate.artifact_digest,
    BINDING.receipt_digest,
    BINDING.promotion.ready.selector_digest,
    BINDING.promotion.ready.artifact_digest,
    BINDING.promotion.receipt_digest,
    PROFILE.release.selector_digest,
    PROFILE.release.artifact_digest,
    PROFILE.custody_receipt_digest,
    PROFILE.maintenance_policy_digest,
    PROFILE.normal_policy_digest,
]


@pytest.mark.parametrize("receipt", AF227_NATIVE_PIN_ALIASES)
def test_ready_phase_receipt_is_not_native_profile_pin(receipt):
    publication = replace(PUBLICATION, prior_ready_receipt_digest=receipt)
    assert not p_matches(publication, ready_receipt=receipt)
    assert not n_matches(publication, ready_receipt=receipt)


@pytest.mark.parametrize("receipt", AF227_NATIVE_PIN_ALIASES)
def test_publication_phase_receipt_is_not_native_profile_pin(receipt):
    confirmation = replace(CONFIRMATION, prior_publication_receipt_digest=receipt)
    assert p_matches()
    assert not n_matches(confirmation=confirmation, p_receipt=receipt)


def test_af227_cannot_change_required_listener_to_absence():
    binding = replace(BINDING, listener_required=False)
    before = replace(BEFORE, observation=replace(BEFORE.observation, listener="absent"))
    published = replace(P_SAMPLE, observation=replace(P_OBS, listener="absent"))
    publication = NormalPublicationEvidence(binding, PRIOR, before, published, published)
    assert not p_matches(publication, binding=binding,
                         request=replace(READY_REQUEST, binding=binding),
                         outcome=replace(OUTCOME, after=before.observation))


@pytest.mark.parametrize("outcome", [None, replace(OUTCOME, state="HOLD"),
                                       replace(OUTCOME, attempted=False),
                                       replace(OUTCOME, reason="unknown"),
                                       replace(OUTCOME, after=None)])
def test_publication_requires_resolved_ready_outcome(outcome):
    assert not p_matches(outcome=outcome)


@pytest.mark.parametrize("request_value", [None, replace(READY_REQUEST, lineage=None),
                                           replace(READY_REQUEST, retired=OLD),
                                           replace(READY_REQUEST, binding=replace(BINDING, fence=8))])
def test_publication_requires_exact_ready_request(request_value):
    assert not p_matches(request=request_value)
