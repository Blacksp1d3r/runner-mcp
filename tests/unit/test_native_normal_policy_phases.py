# KOP | Eigenaar: Blacksp1d3r | Project: Runner-MCP | Programma: F35 | Doel: native P/N-acties
"""Isolated first-party phase tests. No live services, SQL, systemd or issuer."""
from dataclasses import replace

import pytest
from test_af227_publication_confirmation import (
    P_RECEIPT,
    P_SAMPLE,
    PUBLICATION,
)
from test_normal_policy_evidence import (
    AFTER,
    BEFORE,
    BINDING,
    HELD,
    OLD,
    OUTCOME,
    PRIOR,
    PROFILE,
    READY,
    READY_REQUEST,
)

from runner_mcp.bounded_maintenance_executor import (
    BoundedMaintenanceExecutor,
    NormalPolicyPhasePlan,
    Outcome,
    Phase,
    Request,
)

P_REQUEST = Request(
    BINDING, Phase.PUBLISH_NORMAL_POLICY, BEFORE.observation,
    OLD, READY_REQUEST.lineage,
)
N_REQUEST = Request(
    BINDING, Phase.CONFIRM_NORMAL_POLICY, P_SAMPLE.observation,
    OLD, READY_REQUEST.lineage,
)
P_PLAN = NormalPolicyPhasePlan(PROFILE, READY_REQUEST, OUTCOME, PRIOR)
N_PLAN = NormalPolicyPhasePlan(
    PROFILE, READY_REQUEST, OUTCOME, PRIOR, PUBLICATION, P_RECEIPT,
)


class NativeHost:
    """Fake of the existing owner-native actor; NEVER a generic host selector."""

    def __init__(self, sample=BEFORE):
        self.sample = sample
        self.calls = []
        self.absent = {OLD, HELD}
        self.fail_after = None
        self.wrong_after = None

    def observe(self):
        return self.sample.observation

    def observe_policy(self):
        return self.sample

    def generation_absent(self, generation):
        return generation in self.absent

    def publish_normal_policy(self):
        self.calls.append("publish-normal")
        self.sample = self.wrong_after or P_SAMPLE
        if self.fail_after == "P":
            raise OSError("synthetic failure after P publication")

    def reload_manager(self):
        self.calls.append("reload-manager")
        self.sample = self.wrong_after or AFTER
        if self.fail_after == "N":
            raise OSError("synthetic failure after N reload")

    def start(self):
        raise AssertionError("P/N must never restart a process")

    def stop(self):
        raise AssertionError("P/N must never stop a process")


class OnceAuthority:
    """Test-only callback; NOT a production Fabric issuer or witness."""

    def __init__(self):
        self.calls = []
        self.current = None
        self.checks = 0
        self.revoke_at = None
        self.repeat = False

    def revalidate(self, request):
        self.checks += 1
        if self.current != request or self.checks == self.revoke_at:
            raise RuntimeError("synthetic gate refused")

    def execute_once(self, request, action):
        if request.phase in self.calls:
            return Outcome("BLOCKED", "already-used")
        self.calls.append(request.phase)
        self.current = request
        try:
            receipt = action(self)
            if self.repeat:
                action(self)
            return receipt
        finally:
            self.current = None


def run(host, authority, request, plan):
    return BoundedMaintenanceExecutor(
        binding=BINDING, host=host, authority=authority, normal_plan=plan,
    ).execute(request)


def test_p_then_n_same_ready_process_no_restart_or_stop():
    host, gate = NativeHost(), OnceAuthority()
    p = run(host, gate, P_REQUEST, P_PLAN)
    assert p == Outcome("OBSERVED", "phase-postcondition-proved", True, P_SAMPLE.observation)
    assert host.sample == P_SAMPLE
    assert host.calls == ["publish-normal"]
    n = run(host, gate, N_REQUEST, N_PLAN)
    assert n == Outcome("OBSERVED", "phase-postcondition-proved", True, AFTER.observation)
    assert host.sample == AFTER
    assert host.sample.observation.generation == READY
    assert host.sample.restart_count == BEFORE.restart_count
    assert host.calls == ["publish-normal", "reload-manager"]
    assert gate.calls == [Phase.PUBLISH_NORMAL_POLICY, Phase.CONFIRM_NORMAL_POLICY]


@pytest.mark.parametrize("phase_request,plan", [
    (P_REQUEST, None),
    (N_REQUEST, None),
    (N_REQUEST, P_PLAN),
    (N_REQUEST, replace(N_PLAN, publication=None)),
    (N_REQUEST, replace(N_PLAN, publication_receipt_digest=PRIOR)),
    (N_REQUEST, replace(N_PLAN, publication_receipt_digest=BINDING.receipt_digest)),
    (P_REQUEST, replace(P_PLAN, ready_receipt_digest=BINDING.receipt_digest)),
    (P_REQUEST, replace(P_PLAN, ready_outcome=Outcome("HOLD", "unknown", True))),
])
def test_missing_or_invalid_owner_evidence_cannot_invoke_native_actor(phase_request, plan):
    host = NativeHost(P_SAMPLE if phase_request.phase is Phase.CONFIRM_NORMAL_POLICY else BEFORE)
    gate = OnceAuthority()
    result = run(host, gate, phase_request, plan)
    assert result.state == "BLOCKED" and result.attempted is False
    assert host.calls == [] and gate.calls == []


@pytest.mark.parametrize("phase", [Phase.PUBLISH_NORMAL_POLICY, Phase.CONFIRM_NORMAL_POLICY])
def test_no_fabric_authority_still_refuses_every_native_effect(phase):
    host = NativeHost(P_SAMPLE if phase is Phase.CONFIRM_NORMAL_POLICY else BEFORE)
    request, plan = (P_REQUEST, P_PLAN) if phase is Phase.PUBLISH_NORMAL_POLICY else (N_REQUEST, N_PLAN)
    result = run(host, None, request, plan)
    assert result.state == "BLOCKED" and not result.attempted
    assert host.calls == []


@pytest.mark.parametrize("phase", [Phase.PUBLISH_NORMAL_POLICY, Phase.CONFIRM_NORMAL_POLICY])
def test_guard_denial_before_publication_or_reload_has_no_effect(phase):
    host = NativeHost(P_SAMPLE if phase is Phase.CONFIRM_NORMAL_POLICY else BEFORE)
    gate = OnceAuthority()
    gate.revoke_at = 1
    request, plan = (P_REQUEST, P_PLAN) if phase is Phase.PUBLISH_NORMAL_POLICY else (N_REQUEST, N_PLAN)
    result = run(host, gate, request, plan)
    assert result.state == "BLOCKED" and not result.attempted
    assert host.calls == []


@pytest.mark.parametrize("phase", [Phase.PUBLISH_NORMAL_POLICY, Phase.CONFIRM_NORMAL_POLICY])
def test_post_effect_fence_revocation_retains_hold(phase):
    host = NativeHost(P_SAMPLE if phase is Phase.CONFIRM_NORMAL_POLICY else BEFORE)
    gate = OnceAuthority()
    gate.revoke_at = 3
    request, plan = (P_REQUEST, P_PLAN) if phase is Phase.PUBLISH_NORMAL_POLICY else (N_REQUEST, N_PLAN)
    result = run(host, gate, request, plan)
    assert result.state == "HOLD" and result.attempted
    assert host.calls == (["publish-normal"] if phase is Phase.PUBLISH_NORMAL_POLICY else ["reload-manager"])


@pytest.mark.parametrize("phase", [Phase.PUBLISH_NORMAL_POLICY, Phase.CONFIRM_NORMAL_POLICY])
def test_failure_after_native_effect_never_retries_or_returns_success(phase):
    host = NativeHost(P_SAMPLE if phase is Phase.CONFIRM_NORMAL_POLICY else BEFORE)
    host.fail_after = "P" if phase is Phase.PUBLISH_NORMAL_POLICY else "N"
    request, plan = (P_REQUEST, P_PLAN) if phase is Phase.PUBLISH_NORMAL_POLICY else (N_REQUEST, N_PLAN)
    result = run(host, OnceAuthority(), request, plan)
    assert result.state == "HOLD" and result.attempted
    assert len(host.calls) == 1


@pytest.mark.parametrize("phase", [Phase.PUBLISH_NORMAL_POLICY, Phase.CONFIRM_NORMAL_POLICY])
def test_bad_native_readback_keeps_hold_after_effect(phase):
    host = NativeHost(P_SAMPLE if phase is Phase.CONFIRM_NORMAL_POLICY else BEFORE)
    host.wrong_after = (
        replace(P_SAMPLE, observation=replace(P_SAMPLE.observation, need_daemon_reload=False))
        if phase is Phase.PUBLISH_NORMAL_POLICY
        else replace(AFTER, restart_count=AFTER.restart_count + 1)
    )
    request, plan = (P_REQUEST, P_PLAN) if phase is Phase.PUBLISH_NORMAL_POLICY else (N_REQUEST, N_PLAN)
    result = run(host, OnceAuthority(), request, plan)
    assert result.state == "HOLD" and result.attempted
    assert len(host.calls) == 1


def test_c3_stop_after_p_does_not_start_or_recover_implicitly():
    """C3: a stopped Ready after Normal disk publication needs owner reconciliation."""
    host = NativeHost()
    assert run(host, OnceAuthority(), P_REQUEST, P_PLAN).state == "OBSERVED"
    host.sample = replace(
        P_SAMPLE,
        observation=replace(
            P_SAMPLE.observation, generation=None, artifact_digest=None,
            cgroup_empty=True, listener="absent", state="inactive",
            readiness="not-running",
        ),
    )
    gate = OnceAuthority()
    result = run(host, gate, N_REQUEST, N_PLAN)
    assert result.state == "HOLD" and not result.attempted
    assert result.reason == "post-publication-ready-generation-lost"
    assert host.calls == ["publish-normal"]
    assert gate.calls == [Phase.CONFIRM_NORMAL_POLICY]


def test_lost_held_generation_fence_blocks_both_p_and_n():
    host = NativeHost()
    host.absent.remove(HELD)
    result = run(host, OnceAuthority(), P_REQUEST, P_PLAN)
    assert result.state == "BLOCKED" and not result.attempted
    assert host.calls == []


def test_replayed_fabric_callback_never_performs_two_publications():
    host, gate = NativeHost(), OnceAuthority()
    gate.repeat = True
    result = run(host, gate, P_REQUEST, P_PLAN)
    assert result.state == "HOLD" and result.attempted
    assert host.calls == ["publish-normal"]
