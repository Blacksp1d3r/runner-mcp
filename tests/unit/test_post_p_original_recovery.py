# KOP | Eigenaar: Blacksp1d3r | Project: Runner-MCP | Programma: F35 | Doel: typed post-P C3 recovery
"""Synthetic C3 native-effects only; no real host, SQL, issuer or service."""
from dataclasses import replace

import pytest
from test_af227_publication_confirmation import P_SAMPLE
from test_native_normal_policy_phases import N_PLAN, OnceAuthority
from test_normal_policy_evidence import BINDING, HELD, OLD, PROFILE, READY, READY_REQUEST

from runner_mcp.bounded_maintenance_executor import (
    BoundedMaintenanceExecutor,
    CustodyProof,
    CustodyState,
    Generation,
    Outcome,
    Phase,
    Request,
)

RESTORED = Generation("boot", 33, 330)
STOPPED_AFTER_P = replace(
    P_SAMPLE.observation, generation=None, artifact_digest=None,
    listener="absent", cgroup_empty=True, state="inactive", readiness="not-running",
)
STOP_REQUEST = Request(
    BINDING, Phase.STOP_PUBLISHED_NORMAL, P_SAMPLE.observation,
    READY, READY_REQUEST.lineage,
)
RESTORE_REQUEST = Request(
    BINDING, Phase.RESTORE_ORIGINAL_AFTER_P, STOPPED_AFTER_P,
    READY, READY_REQUEST.lineage,
)


class NativePostPHost:
    """Only the original AF227 owner's prebound functions may implement these operations."""

    def __init__(self, sample=P_SAMPLE):
        self.sample = sample
        self.calls = []
        self.absent = {OLD, HELD}
        self.fail_after = None
        self.drift = None

    def observe(self):
        return self.sample.observation

    def observe_policy(self):
        return self.sample

    def generation_absent(self, generation):
        return generation in self.absent

    def stop(self):
        self.calls.append("stop")
        self.absent.add(READY)
        self.sample = replace(P_SAMPLE, observation=STOPPED_AFTER_P)
        if self.fail_after == "stop":
            raise OSError("effect possible")

    def recover_published_normal(self):
        self.calls.append("recover-post-p")
        if self.drift == "original-disk-not-restored":
            return
        restored = replace(
            STOPPED_AFTER_P,
            selector_digest=BINDING.original.selector_digest,
            custody=CustodyProof(CustodyState.ORIGINAL, BINDING.receipt_digest),
        )
        if self.drift == "wrong-original-custody":
            other_receipt = "0" * 64 if BINDING.receipt_digest != "0" * 64 else "1" * 64
            restored = replace(
                restored, custody=CustodyProof(CustodyState.ORIGINAL, other_receipt),
            )
        self.sample = replace(P_SAMPLE, observation=restored)
        if self.fail_after == "recover":
            raise OSError("effect possible")

    def reload_manager(self):
        self.calls.append("reload")
        self.sample = replace(
            self.sample, observation=replace(
                self.sample.observation, need_daemon_reload=False,
            ),
        )
        if self.drift == "wrong-selector":
            self.sample = replace(
                self.sample, observation=replace(
                    self.sample.observation,
                    selector_digest=PROFILE.release.selector_digest,
                ),
            )
        if self.fail_after == "reload":
            raise OSError("effect possible")

    def start(self):
        self.calls.append("start")
        self.sample = replace(
            self.sample, observation=replace(
                self.sample.observation, generation=RESTORED,
                artifact_digest=BINDING.original.artifact_digest,
                listener="owned", cgroup_empty=False,
                state="active", readiness="ready",
            ),
        )
        if self.fail_after == "start":
            raise OSError("effect possible")

    def select_original(self):
        raise AssertionError("generic pre-P original recovery must never be used")


def run(host, authority, phase_request, plan=N_PLAN):
    return BoundedMaintenanceExecutor(
        binding=BINDING, host=host, authority=authority, normal_plan=plan,
    ).execute(phase_request)


def test_post_p_admitted_stop_then_original_restore_uses_only_native_c3_cas():
    host, gate = NativePostPHost(), OnceAuthority()
    stopped = run(host, gate, STOP_REQUEST)
    assert stopped == Outcome("OBSERVED", "phase-postcondition-proved", True, STOPPED_AFTER_P)
    assert host.calls == ["stop"]
    restored = run(host, gate, RESTORE_REQUEST)
    assert restored.state == "OBSERVED" and restored.attempted
    assert restored.after.generation == RESTORED
    assert restored.after.selector_digest == BINDING.original.selector_digest
    assert restored.after.custody == CustodyProof(CustodyState.ORIGINAL, BINDING.receipt_digest)
    assert host.calls == ["stop", "recover-post-p", "reload", "start"]
    assert gate.calls == [Phase.STOP_PUBLISHED_NORMAL, Phase.RESTORE_ORIGINAL_AFTER_P]


def test_c3_crashed_ready_may_only_restore_after_separately_admitted_phase():
    host = NativePostPHost(replace(P_SAMPLE, observation=STOPPED_AFTER_P))
    host.absent.add(READY)
    assert run(host, None, RESTORE_REQUEST).state == "BLOCKED"
    assert host.calls == []
    outcome = run(host, OnceAuthority(), RESTORE_REQUEST)
    assert outcome.state == "OBSERVED"
    assert host.calls == ["recover-post-p", "reload", "start"]


@pytest.mark.parametrize("bad_plan", [
    None,
    replace(N_PLAN, publication=None),
    replace(N_PLAN, publication_receipt_digest=None),
    replace(N_PLAN, publication_receipt_digest=BINDING.receipt_digest),
    replace(N_PLAN, publication_receipt_digest=N_PLAN.ready_receipt_digest),
    replace(N_PLAN, ready_outcome=Outcome("HOLD", "unknown", True)),
    replace(N_PLAN, ready_outcome=None),
])
def test_no_authenticated_p_predecessor_no_recovery_phase_admission(bad_plan):
    host, gate = NativePostPHost(), OnceAuthority()
    outcome = run(host, gate, STOP_REQUEST, bad_plan)
    assert outcome.state == "BLOCKED" and not outcome.attempted
    assert host.calls == [] and gate.calls == []


@pytest.mark.parametrize("phase_request,sample", [
    (replace(STOP_REQUEST, expected_before=STOPPED_AFTER_P),
     replace(P_SAMPLE, observation=STOPPED_AFTER_P)),
    (replace(STOP_REQUEST, expected_before=replace(
        P_SAMPLE.observation, need_daemon_reload=False,
    )), replace(P_SAMPLE, observation=replace(
        P_SAMPLE.observation, need_daemon_reload=False,
    ))),
    (replace(RESTORE_REQUEST, expected_before=P_SAMPLE.observation), P_SAMPLE),
])
def test_post_p_wrong_native_preimage_blocks_without_effect(phase_request, sample):
    host, gate = NativePostPHost(sample), OnceAuthority()
    out = run(host, gate, phase_request)
    assert out.state == "BLOCKED" and not out.attempted
    assert host.calls == []


@pytest.mark.parametrize("phase_request,stop_before", [
    (STOP_REQUEST, False), (RESTORE_REQUEST, True),
])
def test_no_fabric_authority_blocks_every_c3_host_mutation(phase_request, stop_before):
    sample = replace(P_SAMPLE, observation=STOPPED_AFTER_P) if stop_before else P_SAMPLE
    host = NativePostPHost(sample)
    host.absent.add(READY)
    assert run(host, None, phase_request).state == "BLOCKED"
    assert host.calls == []


def test_normal_policy_already_loaded_is_not_post_p_recovery():
    from test_normal_policy_evidence import AFTER
    host, gate = NativePostPHost(AFTER), OnceAuthority()
    changed = replace(STOP_REQUEST, expected_before=AFTER.observation)
    assert run(host, gate, changed).state == "BLOCKED"
    assert host.calls == []


def test_retired_ready_must_be_absent_before_original_restore():
    host, gate = NativePostPHost(replace(P_SAMPLE, observation=STOPPED_AFTER_P)), OnceAuthority()
    result = run(host, gate, RESTORE_REQUEST)
    assert result.state == "BLOCKED" and not result.attempted
    assert host.calls == []


@pytest.mark.parametrize("effect", ["stop", "recover", "reload", "start"])
def test_native_effect_failure_retains_hold_without_automatic_second_attempt(effect):
    stop_first = effect != "stop"
    host = NativePostPHost(
        replace(P_SAMPLE, observation=STOPPED_AFTER_P) if stop_first else P_SAMPLE,
    )
    if stop_first:
        host.absent.add(READY)
    host.fail_after = effect
    req = RESTORE_REQUEST if stop_first else STOP_REQUEST
    result = run(host, OnceAuthority(), req)
    assert result.state == "HOLD" and result.attempted
    assert host.calls.count(effect if effect != "recover" else "recover-post-p") <= 1


@pytest.mark.parametrize("drift", [
    "original-disk-not-restored",
    "wrong-original-custody",
])
def test_post_p_original_disk_unproved_never_reloads_manager(drift):
    """An incomplete native CAS must HOLD before manager reload, not after it."""
    host = NativePostPHost(replace(P_SAMPLE, observation=STOPPED_AFTER_P))
    host.absent.add(READY)
    host.drift = drift
    result = run(host, OnceAuthority(), RESTORE_REQUEST)
    assert result == Outcome("HOLD", "recovery-original-disk-unproved", True)
    assert host.calls == ["recover-post-p"]


def test_post_p_recovery_selector_drift_after_reload_never_starts():
    host = NativePostPHost(replace(P_SAMPLE, observation=STOPPED_AFTER_P))
    host.absent.add(READY)
    host.drift = "wrong-selector"
    result = run(host, OnceAuthority(), RESTORE_REQUEST)
    assert result.state == "HOLD" and result.attempted
    assert host.calls == ["recover-post-p", "reload"]


def test_lost_gate_before_or_after_stop_preserves_state():
    for revoked in (1, 2, 3):
        host, gate = NativePostPHost(), OnceAuthority()
        gate.revoke_at = revoked
        outcome = run(host, gate, STOP_REQUEST)
        assert outcome.state in ("BLOCKED", "HOLD")
        assert host.calls in ([], ["stop"])


def test_duplicate_callback_never_repeats_post_p_recovery():
    host = NativePostPHost(replace(P_SAMPLE, observation=STOPPED_AFTER_P))
    host.absent.add(READY)
    gate = OnceAuthority()
    gate.repeat = True
    out = run(host, gate, RESTORE_REQUEST)
    assert out.state == "HOLD" and out.attempted
    assert host.calls == ["recover-post-p", "reload", "start"]


class AutoReloadingPostPHost(NativePostPHost):
    """Bounded fake of systemd implicitly applying changed unit files on effects."""

    def __init__(self, *, drift=None):
        super().__init__()
        self.drift = drift

    def stop(self):
        super().stop()
        sample = replace(
            self.sample,
            observation=replace(self.sample.observation, need_daemon_reload=False),
            effective_restart="on-failure",
            policy_digest=PROFILE.normal_policy_digest,
        )
        if self.drift == "wrong-normal-policy":
            sample = replace(sample, policy_digest="f" * 64)
        self.sample = sample

    def recover_published_normal(self):
        super().recover_published_normal()
        obs = replace(self.sample.observation, need_daemon_reload=False)
        sample = replace(
            self.sample, observation=obs, effective_restart="no",
            policy_digest=PROFILE.maintenance_policy_digest,
        )
        if self.drift == "wrong-original-policy":
            sample = replace(sample, policy_digest="f" * 64)
        elif self.drift == "normal-restart-remains":
            sample = replace(sample, effective_restart="on-failure")
        elif self.drift == "pending-original-job":
            sample = replace(
                sample, observation=replace(sample.observation, pending_jobs=1),
            )
        elif self.drift == "restart-counter-changed":
            sample = replace(sample, restart_count=sample.restart_count + 1)
        self.sample = sample


def test_systemd_autoloads_both_normal_and_original_c3():
    """The tested Linux user-systemd path may auto-load both published policies."""
    host, gate = AutoReloadingPostPHost(), OnceAuthority()
    stop = run(host, gate, STOP_REQUEST)
    assert stop.state == "OBSERVED"
    assert host.sample.effective_restart == "on-failure"
    assert not host.sample.observation.need_daemon_reload
    actual_c3 = replace(RESTORE_REQUEST, expected_before=stop.after)
    restored = run(host, gate, actual_c3)
    assert restored == Outcome(
        "OBSERVED", "phase-postcondition-proved", True, host.observe(),
    )
    assert restored.after.generation == RESTORED
    assert restored.after.custody == CustodyProof(
        CustodyState.ORIGINAL, BINDING.receipt_digest,
    )
    assert host.calls == ["stop", "recover-post-p", "reload", "start"]


@pytest.mark.parametrize("drift", [
    "wrong-original-policy", "normal-restart-remains",
    "pending-original-job", "restart-counter-changed",
])
def test_systemd_autoloaded_original_drift_refuses_c3_start(drift):
    host, gate = AutoReloadingPostPHost(drift=drift), OnceAuthority()
    stop = run(host, gate, STOP_REQUEST)
    assert stop.state == "OBSERVED"
    actual_c3 = replace(RESTORE_REQUEST, expected_before=stop.after)
    result = run(host, gate, actual_c3)
    assert result == Outcome("HOLD", "recovery-original-disk-unproved", True)
    assert host.calls == ["stop", "recover-post-p"]


def test_wrong_autoloaded_normal_policy_refuses_stop_acceptance():
    host, gate = AutoReloadingPostPHost(drift="wrong-normal-policy"), OnceAuthority()
    result = run(host, gate, STOP_REQUEST)
    assert result == Outcome("HOLD", "post-p-stop-unproved", True)
    assert host.calls == ["stop"]
