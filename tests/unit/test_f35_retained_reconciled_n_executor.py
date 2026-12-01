# KOP | Eigenaar: Blacksp1d3r | Project: Runner-MCP | Programma: F35/#341 | Aangemaakt in versie: 0.1.230 | Datum: 2026-12-01 | Doel: bewijs historische P-HOLD reconciliation via bestaande begrensde N executor en zonder P replay.
"""Synthetic F35 event14 HOLD, distinct event15 reconciliation, exact N-only gate.

This test double is NOT the original F35 owner and cannot authorize live N.
The real F35 authority must verify its immutable SHA journal, original SQL
CLAIMED, root CI fence and AF227 Native under its existing kernel lock.
"""
from __future__ import annotations

from dataclasses import replace

import pytest
from test_af227_publication_confirmation import P_SAMPLE
from test_native_normal_policy_phases import NativeHost, OnceAuthority
from test_normal_policy_evidence import (
    AFTER,
    BINDING,
    HELD,
    OLD,
    PROFILE,
    READY,
    READY_REQUEST,
)

from runner_mcp.bounded_maintenance_executor import (
    BoundedMaintenanceExecutor,
    NormalPolicyPhasePlan,
    Outcome,
    Phase,
    ReconciledNormalPPredecessor,
    Request,
    RetainedReconciledNormalNPlan,
    _reconciled_n_plan_valid,
)


class SyntheticF35ReconciledAuthority(OnceAuthority):
    """Only a test callback, never a production issuer or impersonated F35."""

    def __init__(self):
        super().__init__()
        self.proved = []
        self.tamper = False

    def verify_retained_reconciled_n(self, request, plan):
        self.revalidate(request)
        self.proved.append((request, plan))
        if self.tamper or plan.predecessor.reconciliation_event_sha256 != "4" * 64:
            raise ValueError("simulated original F35 event15 chain mismatch")


def _case():
    old = ReconciledNormalPPredecessor(
        operation=BINDING.operation,
        observed_ready_event_sha256="1" * 64,
        p_hold_event_sha256="2" * 64,
        reconciliation_event_sha256="4" * 64,
        original_sql_claim_fingerprint="5" * 64,
        original_ci_hold_sha256="6" * 64,
        ready_receipt_sha256=BINDING.promotion.receipt_digest,
        normal_receipt_sha256=PROFILE.custody_receipt_digest,
        live_generation=READY,
    )
    request = Request(
        BINDING, Phase.CONFIRM_NORMAL_POLICY, P_SAMPLE.observation,
        OLD, READY_REQUEST.lineage,
    )
    plan = RetainedReconciledNormalNPlan(PROFILE, old, P_SAMPLE)
    return request, plan


def _run(plan=None, gate=None, host=None, request=None):
    original_request, original_plan = _case()
    r = request or original_request
    p = plan or original_plan
    h = host or NativeHost(P_SAMPLE)
    a = gate if gate is not None else SyntheticF35ReconciledAuthority()
    outcome = BoundedMaintenanceExecutor(
        binding=BINDING, host=h, authority=a, normal_plan=p,
    ).execute(r)
    return outcome, h, a


def test_original_reconciled_p_is_distinct_from_observed_p_and_single_real_n():
    request, plan = _case()
    assert type(plan) is RetainedReconciledNormalNPlan
    assert _reconciled_n_plan_valid(BINDING, request, plan)
    assert plan.predecessor.p_hold_event_sha256 != plan.predecessor.reconciliation_event_sha256
    assert plan.predecessor.observed_ready_event_sha256 != plan.predecessor.p_hold_event_sha256
    result, host, authority = _run(plan=plan)
    assert result == Outcome("OBSERVED", "phase-postcondition-proved", True, AFTER.observation)
    assert host.calls == ["reload-manager"]
    assert authority.calls == [Phase.CONFIRM_NORMAL_POLICY]
    assert authority.proved == [(request, plan)]
    assert host.sample.observation.generation == READY
    assert host.sample.restart_count == P_SAMPLE.restart_count


def test_missing_original_f35_authority_callback_is_blocked_without_effect():
    host = NativeHost(P_SAMPLE)
    authority = OnceAuthority()  # No true original source reauthentication.
    outcome, _, _ = _run(host=host, gate=authority)
    assert outcome == Outcome("BLOCKED", "retained-reconciled-authority-unavailable")
    assert host.calls == []


def test_wrong_historical_reconciliation_sha_denied_with_no_daemon_effect():
    _request, plan = _case()
    forged = replace(plan, predecessor=replace(
        plan.predecessor, reconciliation_event_sha256="a" * 64,
    ))
    result, host, authority = _run(plan=forged)
    assert result.state == "BLOCKED" and result.attempted is False
    assert host.calls == []
    assert len(authority.proved) == 1


def test_revoked_original_owner_gate_cannot_reload_normal():
    gate = SyntheticF35ReconciledAuthority()
    gate.revoke_at = 2
    result, host, _ = _run(gate=gate)
    assert result.state == "BLOCKED" and result.attempted is False
    assert host.calls == []


@pytest.mark.parametrize("field,value", [
    ("operation", "not-original"),
    ("observed_ready_event_sha256", "not-sha"),
    ("p_hold_event_sha256", "0" * 64),
    ("reconciliation_event_sha256", "1" * 64),
    ("original_sql_claim_fingerprint", "BAD"),
    ("original_ci_hold_sha256", None),
    ("ready_receipt_sha256", "0" * 64),
    ("normal_receipt_sha256", "0" * 64),
    ("live_generation", OLD),
    ("live_generation", HELD),
])
def test_invalid_reconciled_predecessor_cannot_invoke_original_owner(field, value):
    _request, plan = _case()
    forged = replace(plan, predecessor=replace(plan.predecessor, **{field: value}))
    assert not _reconciled_n_plan_valid(BINDING, _request, forged)
    result, host, authority = _run(plan=forged)
    assert result == Outcome("BLOCKED", "normal-policy-owner-unavailable")
    assert host.calls == [] and authority.calls == []


@pytest.mark.parametrize("change", [
    {"selector_digest": "0" * 64},
    {"artifact_digest": "0" * 64},
    {"need_daemon_reload": False},
    {"pending_jobs": 1},
    {"readiness": "held"},
    {"cgroup_empty": True},
    {"generation": HELD},
    {"listener": "absent"},
])
def test_wrong_pending_normal_preimage_is_not_n_admission(change):
    request, plan = _case()
    forged = replace(plan, pending=replace(
        plan.pending, observation=replace(plan.pending.observation, **change),
    ))
    assert not _reconciled_n_plan_valid(BINDING, request, forged)
    result, host, authority = _run(plan=forged)
    assert result == Outcome("BLOCKED", "normal-policy-owner-unavailable")
    assert host.calls == [] and authority.calls == []


def test_n_is_not_p_and_existing_p_plan_does_not_match_retained_n():
    req, plan = _case()
    wrong = replace(req, phase=Phase.PUBLISH_NORMAL_POLICY)
    assert not _reconciled_n_plan_valid(BINDING, wrong, plan)
    result, host, auth = _run(plan=plan, request=wrong)
    assert result == Outcome("BLOCKED", "normal-policy-owner-unavailable")
    assert host.calls == [] and auth.calls == []
    assert type(plan) is not NormalPolicyPhasePlan


def test_native_n_throw_after_real_effect_keeps_hold_and_no_retry():
    host = NativeHost(P_SAMPLE)
    host.fail_after = "N"
    result, _, _ = _run(host=host)
    assert result.state == "HOLD" and result.attempted is True
    assert host.calls == ["reload-manager"]


def test_post_n_wrong_policy_refuses_success_after_one_effect():
    host = NativeHost(P_SAMPLE)
    host.wrong_after = replace(AFTER, restart_count=AFTER.restart_count + 1)
    result, _, _ = _run(host=host)
    assert result.state == "HOLD" and result.attempted is True
    assert host.calls == ["reload-manager"]
