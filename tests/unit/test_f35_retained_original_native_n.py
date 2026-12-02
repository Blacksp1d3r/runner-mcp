# KOP | Eigenaar: Blacksp1d3r | Project: Runner-MCP | Programma: F35
"""Historical fifth P-HOLD->N admission; synthetic owner only, no live systemd."""
from __future__ import annotations

from dataclasses import replace
from types import SimpleNamespace

import pytest
from test_af227_publication_confirmation import P_SAMPLE
from test_normal_policy_evidence import AFTER, PROFILE

from runner_mcp.bounded_maintenance_executor import (
    BoundedMaintenanceExecutor,
    Outcome,
    Phase,
)
from runner_mcp.f35_af227_native_fixedhost import (
    AF227RetainedNormalFixedHost,
    NativeManagerUnproved,
    RetainedNativeNRequest,
    RetainedNormalNativeBinding,
)


class FakeManager:
    def __init__(self):
        self.sample = P_SAMPLE
        self.calls = 0
        self.result = AFTER

    def reload_manager(self):
        self.calls += 1
        self.sample = self.result


class FakeOriginalF35:
    """Test-only stand-in; actual F35 source verifies original SQL/flock/CI."""

    def __init__(self, host):
        self._owner = SimpleNamespace(host=host)
        self.predecessor = SimpleNamespace(
            live_generation=(
                P_SAMPLE.observation.generation.boot,
                P_SAMPLE.observation.generation.pid,
                P_SAMPLE.observation.generation.start_ticks,
            ),
        )
        self.reserved = False
        self.calls = 0
        self.checks = 0
        self.deny = False
        self.repeat = False

    def retained_original_n_predecessor_readonly(self):
        return self.predecessor

    def execute_retained_original_n_once(self, *, predecessor, request, action):
        assert predecessor is self.predecessor
        assert request.phase is Phase.CONFIRM_NORMAL_POLICY
        self.calls += 1
        self.reserved = True
        gate = self

        class Guard:
            def revalidate(self, value):
                assert value is request
                gate.checks += 1
                if gate.deny or not gate.reserved:
                    raise RuntimeError("original F35 reservation missing")

        try:
            result = action(Guard())
            if self.repeat:
                repeated = action(Guard())
                assert repeated.state == "HOLD"
                assert repeated.reason == "retained-original-n-callback-replay"
            return result
        finally:
            self.reserved = False


def fake_host(monkeypatch):
    # Avoid real AF227 imports and systemd for this narrow executor test.
    host = object.__new__(AF227RetainedNormalFixedHost)
    host._binding = RetainedNormalNativeBinding(
        operation="original-fifth", owner="f35-owner", fence=7,
        topology_revision="topology", plan_digest="a" * 64,
        target="api", manager="api-unit",
        original=PROFILE.release, candidate=PROFILE.release,
        promotion=SimpleNamespace(), receipt_digest="b" * 64,
    )
    host._normal_profile = PROFILE
    host._normal_profile_sealed = True
    host._test_manager = FakeManager()
    host._manager = host._test_manager
    auth = FakeOriginalF35(host)
    host._f35 = auth
    host._retained_predecessor = auth.predecessor
    monkeypatch.setattr(
        AF227RetainedNormalFixedHost, "observe_policy",
        lambda self: self._test_manager.sample,
    )
    req = RetainedNativeNRequest(
        host._binding, Phase.CONFIRM_NORMAL_POLICY, P_SAMPLE.observation,
    )
    return host, req, auth


def execute(host, request):
    return BoundedMaintenanceExecutor.execute_retained_original_n_once(
        host=host, request=request,
    )


def test_retained_original_n_calls_same_guarded_reload_exactly_once(monkeypatch):
    host, req, original = fake_host(monkeypatch)
    assert execute(host, req) == Outcome(
        "OBSERVED", "phase-postcondition-proved", True, AFTER.observation,
    )
    assert host._test_manager.calls == 1
    assert original.calls == 1 and original.checks >= 3
    assert host._test_manager.sample == AFTER
    assert not original.reserved


def test_reloading_outside_original_f35_reservation_is_refused(monkeypatch):
    host, _, _ = fake_host(monkeypatch)
    with pytest.raises(NativeManagerUnproved):
        host.reload_manager()
    assert host._test_manager.calls == 0


@pytest.mark.parametrize("damage", [
    "wrong_phase", "wrong_before", "owner_disconnected",
    "profile_unsealed", "event15_drift", "policy_preimage_drift",
    "wrong_generation", "not_pending", "lost_listener",
    "wrong_artifact", "wrong_custody", "force_nonempty",
    "pending_job", "inactive",
])
def test_original_retained_n_fail_closed_before_event16(monkeypatch, damage):
    host, request, f35 = fake_host(monkeypatch)
    if damage == "wrong_phase":
        request = replace(request, phase=Phase.PUBLISH_NORMAL_POLICY)
    elif damage == "wrong_before":
        request = replace(request, expected_before=AFTER.observation)
    elif damage == "owner_disconnected":
        f35._owner.host = None
    elif damage == "profile_unsealed":
        host._normal_profile_sealed = False
    elif damage == "event15_drift":
        f35.predecessor = SimpleNamespace(live_generation=("other", 12, 120))
    elif damage == "policy_preimage_drift":
        host._test_manager.sample = replace(P_SAMPLE, effective_restart="on-failure")
    elif damage == "wrong_generation":
        host._test_manager.sample = replace(
            P_SAMPLE, observation=replace(
                P_SAMPLE.observation,
                generation=replace(P_SAMPLE.observation.generation, pid=9999),
            ),
        )
    elif damage == "not_pending":
        host._test_manager.sample = AFTER
    elif damage == "lost_listener":
        host._test_manager.sample = replace(
            P_SAMPLE, observation=replace(P_SAMPLE.observation, listener="absent"),
        )
    elif damage == "wrong_artifact":
        host._test_manager.sample = replace(
            P_SAMPLE, observation=replace(P_SAMPLE.observation, artifact_digest="0" * 64),
        )
    elif damage == "wrong_custody":
        host._test_manager.sample = replace(
            P_SAMPLE, observation=replace(
                P_SAMPLE.observation, custody=replace(
                    P_SAMPLE.observation.custody, receipt_digest="0" * 64,
                ),
            ),
        )
    elif damage == "force_nonempty":
        host._test_manager.sample = replace(P_SAMPLE, force_restart_empty=False)
    elif damage == "pending_job":
        host._test_manager.sample = replace(
            P_SAMPLE, observation=replace(P_SAMPLE.observation, pending_jobs=1),
        )
    elif damage == "inactive":
        host._test_manager.sample = replace(
            P_SAMPLE, observation=replace(P_SAMPLE.observation, state="inactive"),
        )
    result = execute(host, request)
    assert result.state == "BLOCKED" and not result.attempted
    assert host._test_manager.calls == 0 and f35.calls == 0


def test_wrong_actual_n_policy_creates_hold_not_false_observed(monkeypatch):
    host, req, f35 = fake_host(monkeypatch)
    host._test_manager.result = replace(AFTER, effective_restart="no")
    result = execute(host, req)
    assert result.state == "HOLD" and result.attempted is True
    assert host._test_manager.calls == 1 and f35.calls == 1


@pytest.mark.parametrize("damage", ["pid", "restart_counter", "force_nonempty"])
def test_original_n_post_effect_drift_cannot_claim_observed(monkeypatch, damage):
    host, req, f35 = fake_host(monkeypatch)
    if damage == "pid":
        host._test_manager.result = replace(
            AFTER, observation=replace(
                AFTER.observation,
                generation=replace(AFTER.observation.generation, pid=9999),
            ),
        )
    elif damage == "restart_counter":
        host._test_manager.result = replace(AFTER, restart_count=4)
    elif damage == "force_nonempty":
        host._test_manager.result = replace(AFTER, force_restart_empty=False)
    result = execute(host, req)
    assert result.state == "HOLD" and result.attempted is True
    assert host._test_manager.calls == 1 and f35.calls == 1


def test_original_owner_double_callback_stays_single_effect(monkeypatch):
    host, req, f35 = fake_host(monkeypatch)
    f35.repeat = True
    result = execute(host, req)
    assert result.state == "OBSERVED"
    assert host._test_manager.calls == 1


def test_f35_guard_denied_before_effect_does_not_reload(monkeypatch):
    host, req, f35 = fake_host(monkeypatch)
    f35.deny = True
    with pytest.raises(RuntimeError, match="reservation missing"):
        execute(host, req)
    assert host._test_manager.calls == 0 and f35.calls == 1


def test_retained_host_constructor_not_public_effect_entry():
    with pytest.raises(NativeManagerUnproved):
        AF227RetainedNormalFixedHost()
