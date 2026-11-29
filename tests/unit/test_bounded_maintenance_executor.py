# KOP | Eigenaar: Blacksp1d3r | Project: Runner-MCP | Programma: F35 | Aangemaakt in versie: 0.1.201 | Datum: 2026-11-28 | Doel: phase boundary regression
from dataclasses import replace

import pytest

from runner_mcp.bounded_maintenance_executor import (
    Binding,
    BoundedMaintenanceExecutor,
    CustodyProof,
    CustodyState,
    Generation,
    Observation,
    Outcome,
    Phase,
    Release,
    Request,
)

OLD = Generation("boot-one", 20, 100)
NEW = Generation("boot-one", 21, 200)
RESTORED = Generation("boot-one", 22, 300)
ORIGINAL = Release("1" * 64, "2" * 64)
CANDIDATE = Release("3" * 64, "4" * 64)
BINDING = Binding(
    "operation", "owner", 7, "registry-1", "5" * 64,
    "synthetic-target", "synthetic-manager", ORIGINAL, CANDIDATE, OLD, True,
    receipt_digest="6" * 64,
)


def custody(release):
    state = CustodyState.ORIGINAL if release == ORIGINAL else CustodyState.CANDIDATE
    return CustodyProof(state, BINDING.receipt_digest)


def active(release, generation):
    return Observation(
        BINDING.target, BINDING.manager, OLD.boot, release.selector_digest,
        generation, release.artifact_digest, "owned", False, 0, True, "active", "ready",
        custody=custody(release),
    )


def stopped(release):
    return Observation(
        BINDING.target, BINDING.manager, OLD.boot, release.selector_digest,
        None, None, "absent", True, 0, True, "inactive", "not-running",
        custody=custody(release),
    )


class Host:
    def __init__(self, state=None):
        self.state = state or active(ORIGINAL, OLD)
        self.calls = []
        self.absent = set()
        self.fail = False
        self.ineffective = False

    def observe(self):
        return self.state

    def generation_absent(self, generation):
        return generation in self.absent

    def stop(self):
        self.calls.append("stop")
        if self.ineffective:
            return
        self.absent.add(self.state.generation)
        self.state = replace(stopped(
            ORIGINAL if self.state.selector_digest == ORIGINAL.selector_digest else CANDIDATE
        ), custody=self.state.custody)
        if self.fail:
            raise OSError("synthetic transport loss")

    def select_candidate(self):
        self.calls.append("select-candidate")
        self.state = replace(stopped(CANDIDATE), need_daemon_reload=True)

    def select_original(self):
        self.calls.append("select-original")
        self.state = replace(stopped(ORIGINAL), need_daemon_reload=True)

    def reload_manager(self):
        self.calls.append("reload")
        self.state = replace(self.state, need_daemon_reload=False)

    def start(self):
        self.calls.append("start")
        if self.state.selector_digest == CANDIDATE.selector_digest:
            self.state = active(CANDIDATE, NEW)
        else:
            self.state = active(ORIGINAL, RESTORED)


class Authority:
    """Synthetic existing-owner gate, NOT a distributed or persistent lease."""

    def __init__(self):
        self.used = set()
        self.deny = False
        self.lost = False
        self.repeat = False
        self.guard_checks = 0
        self.revoke_at = None
        self.current = None

    def revalidate(self, request):
        self.guard_checks += 1
        if request != self.current or self.guard_checks == self.revoke_at:
            raise RuntimeError("synthetic reservation no longer current")

    def execute_once(self, request, action):
        if self.deny or request.phase in self.used:
            return Outcome("BLOCKED", "synthetic-denial")
        self.used.add(request.phase)
        self.current = request
        result = action(self)
        if self.repeat:
            action(self)
        self.current = None
        if self.lost:
            raise OSError("synthetic receipt loss")
        return result


def run(host, authority, phase, retired, expected=None, binding=BINDING):
    executor = BoundedMaintenanceExecutor(binding=BINDING, host=host, authority=authority)
    return executor.execute(Request(binding, phase, expected or host.state, retired))


def test_complete_stop_start_stop_restore_and_cross_instance_replay():
    host, authority = Host(), Authority()
    for phase, retired, expected in (
        (Phase.STOP_ORIGINAL, OLD, stopped(ORIGINAL)),
        (Phase.START_CANDIDATE, OLD, active(CANDIDATE, NEW)),
        (Phase.STOP_CANDIDATE, NEW, stopped(CANDIDATE)),
        (Phase.RESTORE_ORIGINAL, NEW, active(ORIGINAL, RESTORED)),
    ):
        result = run(host, authority, phase, retired)
        assert result.state == "OBSERVED"
        assert result.after == expected
    assert host.calls == [
        "stop", "select-candidate", "reload", "start", "stop",
        "select-original", "reload", "start",
    ]
    host.state = active(ORIGINAL, OLD)
    assert run(host, authority, Phase.STOP_ORIGINAL, OLD).state == "BLOCKED"
    assert len(host.calls) == 8


@pytest.mark.parametrize("change", [
    {"fence": 8}, {"owner": "foreign"}, {"topology_revision": "stale"},
    {"plan_digest": "0" * 64}, {"target": "foreign"}, {"manager": "foreign"},
    {"receipt_digest": "0" * 64},
])
def test_wrong_binding_never_invokes_host(change):
    host, authority = Host(), Authority()
    result = run(
        host, authority, Phase.STOP_ORIGINAL, OLD, binding=replace(BINDING, **change)
    )
    assert result.state == "BLOCKED"
    assert not host.calls and not authority.used


@pytest.mark.parametrize("change", [
    {"manager": "foreign"}, {"boot": "new-boot"}, {"pending_jobs": 1},
    {"listener": "unknown"}, {"artifact_digest": "0" * 64},
    {"cgroup_empty": True}, {"unit_loaded": False}, {"state": "activating"},
    {"readiness": "unknown"}, {"need_daemon_reload": True}, {"custody": None},
    {"custody": CustodyProof(CustodyState.ORIGINAL, "0" * 64)},
    {"custody": CustodyProof(CustodyState.CANDIDATE, "6" * 64)},
    {"generation": Generation("boot-one", 20, 101)},
])
def test_unsafe_preimage_never_mutates(change):
    host, authority = Host(replace(active(ORIGINAL, OLD), **change)), Authority()
    assert run(host, authority, Phase.STOP_ORIGINAL, OLD).state == "BLOCKED"
    assert not host.calls


def test_no_authority_or_denied_phase():
    host, authority = Host(), Authority()
    assert run(host, None, Phase.STOP_ORIGINAL, OLD).state == "BLOCKED"
    authority.deny = True
    assert run(host, authority, Phase.STOP_ORIGINAL, OLD).state == "BLOCKED"
    assert not host.calls


def test_drift_after_admission_is_blocked():
    host, authority = Host(), Authority()
    before = host.state
    host.state = replace(before, pending_jobs=1)
    assert run(host, authority, Phase.STOP_ORIGINAL, OLD, before).state == "BLOCKED"
    assert not host.calls


@pytest.mark.parametrize("failure", ["fail", "ineffective"])
def test_possible_stop_effect_holds_without_retry(failure):
    host, authority = Host(), Authority()
    setattr(host, failure, True)
    result = run(host, authority, Phase.STOP_ORIGINAL, OLD)
    assert result.state == "HOLD" and result.attempted
    assert host.calls == ["stop"]


@pytest.mark.parametrize("failure", ["lost", "repeat"])
def test_receipt_loss_or_double_callback_holds(failure):
    host, authority = Host(), Authority()
    setattr(authority, failure, True)
    result = run(host, authority, Phase.STOP_ORIGINAL, OLD)
    assert result.state == "HOLD" and result.attempted
    assert host.calls == ["stop"]


def test_stopped_status_without_retired_generation_proof_cannot_start():
    host, authority = Host(stopped(ORIGINAL)), Authority()
    assert run(host, authority, Phase.START_CANDIDATE, OLD).state == "BLOCKED"
    assert not host.calls


def test_restore_cannot_bypass_active_candidate_or_skip_separate_admission():
    host, authority = Host(active(CANDIDATE, NEW)), Authority()
    assert run(host, authority, Phase.RESTORE_ORIGINAL, NEW).state == "BLOCKED"
    host.state = stopped(CANDIDATE)
    host.absent.update((OLD, NEW))
    authority.deny = True
    assert run(host, authority, Phase.RESTORE_ORIGINAL, NEW).state == "BLOCKED"
    assert not host.calls


def test_wrong_candidate_after_start_holds():
    host, authority = Host(stopped(ORIGINAL)), Authority()
    host.absent.add(OLD)

    def wrong_start():
        host.calls.append("start")
        host.state = active(ORIGINAL, NEW)

    host.start = wrong_start
    result = run(host, authority, Phase.START_CANDIDATE, OLD)
    assert result.state == "HOLD" and result.attempted
    assert host.calls == ["select-candidate", "reload", "start"]

def test_equal_but_malformed_actual_readback_is_blocked():
    host, authority = Host(), Authority()
    before = host.state
    # bool and int compare equal, so equality alone cannot prove identity.
    host.state = replace(before, cgroup_empty=0)
    assert host.state == before
    assert run(host, authority, Phase.STOP_ORIGINAL, OLD, before).state == "BLOCKED"
    assert not host.calls


def test_candidate_stop_refuses_possible_old_generation():
    host, authority = Host(active(CANDIDATE, NEW)), Authority()
    assert run(host, authority, Phase.STOP_CANDIDATE, NEW).state == "BLOCKED"
    assert not host.calls


def test_held_candidate_is_not_normal_readiness():
    host, authority = Host(stopped(ORIGINAL)), Authority()
    host.absent.add(OLD)
    binding = replace(BINDING, candidate_readiness="held")
    executor = BoundedMaintenanceExecutor(binding=binding, host=host, authority=authority)

    def held_start():
        host.calls.append("start")
        host.state = replace(active(CANDIDATE, NEW), readiness="held")

    host.start = held_start
    result = executor.execute(Request(binding, Phase.START_CANDIDATE, host.state, OLD))
    assert result.state == "OBSERVED"
    assert result.after.readiness == "held"
    assert host.calls == ["select-candidate", "reload", "start"]


def test_held_plan_rejects_unexpected_normal_readiness():
    host, authority = Host(stopped(ORIGINAL)), Authority()
    host.absent.add(OLD)
    binding = replace(BINDING, candidate_readiness="held")
    executor = BoundedMaintenanceExecutor(binding=binding, host=host, authority=authority)
    result = executor.execute(Request(binding, Phase.START_CANDIDATE, host.state, OLD))
    assert result.state == "HOLD" and result.attempted

@pytest.mark.parametrize("revoke_at,expected_calls,expected_state", [
    (1, [], "BLOCKED"),
    (2, [], "BLOCKED"),
    (3, ["select-candidate"], "HOLD"),
    (4, ["select-candidate", "reload"], "HOLD"),
    (5, ["select-candidate", "reload", "start"], "HOLD"),
])
def test_fence_revocation_at_each_start_boundary(revoke_at, expected_calls, expected_state):
    host, authority = Host(stopped(ORIGINAL)), Authority()
    host.absent.add(OLD)
    authority.revoke_at = revoke_at
    result = run(host, authority, Phase.START_CANDIDATE, OLD)
    assert result.state == expected_state
    assert result.attempted is bool(expected_calls)
    assert host.calls == expected_calls


def test_selector_reload_readback_drift_prevents_start():
    host, authority = Host(stopped(ORIGINAL)), Authority()
    host.absent.add(OLD)

    def wrong_reload():
        host.calls.append("reload")
        host.state = stopped(ORIGINAL)

    host.reload_manager = wrong_reload
    result = run(host, authority, Phase.START_CANDIDATE, OLD)
    assert result.state == "HOLD"
    assert host.calls == ["select-candidate", "reload"]


def test_restore_old_selector_without_unnecessary_rewrite():
    host, authority = Host(stopped(ORIGINAL)), Authority()
    host.absent.add(OLD)
    result = run(host, authority, Phase.RESTORE_ORIGINAL, OLD)
    assert result.state == "OBSERVED"
    assert host.calls == ["start"]


def prepared():
    return CustodyProof(CustodyState.PREPARED, BINDING.receipt_digest)


def test_restore_pending_even_when_original_selector_already_matches():
    host, authority = Host(replace(stopped(ORIGINAL), custody=prepared())), Authority()
    host.absent.add(OLD)
    result = run(host, authority, Phase.RESTORE_ORIGINAL, OLD)
    assert result.state == "OBSERVED"
    assert host.calls == ["select-original", "reload", "start"]
    assert result.after.custody == custody(ORIGINAL)


def test_stop_original_preserves_prepared_receipt_and_custody():
    host, authority = Host(replace(active(ORIGINAL, OLD), custody=prepared())), Authority()
    result = run(host, authority, Phase.STOP_ORIGINAL, OLD)
    assert result.state == "OBSERVED"
    assert result.after.custody == prepared()


def test_unreconciled_pending_after_restore_refuses_start():
    host, authority = Host(replace(stopped(ORIGINAL), custody=prepared())), Authority()
    host.absent.add(OLD)

    def ineffective_restore():
        host.calls.append("select-original")

    host.select_original = ineffective_restore
    result = run(host, authority, Phase.RESTORE_ORIGINAL, OLD)
    assert result.state == "HOLD"
    assert host.calls == ["select-original"]


@pytest.mark.parametrize("phase", [Phase.START_CANDIDATE, Phase.RESTORE_ORIGINAL])
@pytest.mark.parametrize("drift", ["no-op", "wrong-custody", "active-process"])
def test_selector_native_disk_proof_refuses_reload_after_incomplete_cas(phase, drift):
    before = (
        replace(stopped(ORIGINAL), custody=prepared())
        if phase is Phase.RESTORE_ORIGINAL else stopped(ORIGINAL)
    )
    host, authority = Host(before), Authority()
    host.absent.add(OLD)
    action_name = "select-candidate" if phase is Phase.START_CANDIDATE else "select-original"
    release = CANDIDATE if phase is Phase.START_CANDIDATE else ORIGINAL

    def incomplete_select():
        host.calls.append(action_name)
        if drift == "no-op":
            return
        chosen = replace(stopped(release), need_daemon_reload=True)
        if drift == "wrong-custody":
            chosen = replace(
                chosen,
                custody=CustodyProof(CustodyState.CANDIDATE, "0" * 64),
            )
        else:
            chosen = replace(
                chosen, generation=NEW, artifact_digest=release.artifact_digest,
                listener="owned", cgroup_empty=False, state="active", readiness="ready",
            )
        host.state = chosen

    if phase is Phase.START_CANDIDATE:
        host.select_candidate = incomplete_select
    else:
        host.select_original = incomplete_select
    result = run(host, authority, phase, OLD)
    assert result.state == "HOLD" and result.attempted is True
    assert result.reason == "pre-reload-native-selector-unproved"
    assert host.calls == [action_name]


def test_reconciled_original_pending_custody_does_not_require_reload_needed_flag():
    host, authority = Host(replace(stopped(ORIGINAL), custody=prepared())), Authority()
    host.absent.add(OLD)

    def same_bytes_reconciled():
        host.calls.append("select-original")
        # Native custody repaired, but actual unit bytes did not change.
        host.state = stopped(ORIGINAL)

    host.select_original = same_bytes_reconciled
    result = run(host, authority, Phase.RESTORE_ORIGINAL, OLD)
    assert result.state == "OBSERVED"
    assert host.calls == ["select-original", "reload", "start"]


def test_selector_native_disk_proof_requires_two_stable_readbacks():
    host, authority = Host(stopped(ORIGINAL)), Authority()
    host.absent.add(OLD)
    original_observe = host.observe
    seen = 0

    def drifting_second_disk_readback():
        nonlocal seen
        seen += 1
        observed = original_observe()
        # First read is the pre-action check, next is disk, third is readback.
        if seen == 3:
            return replace(observed, custody=prepared())
        return observed

    host.observe = drifting_second_disk_readback
    result = run(host, authority, Phase.START_CANDIDATE, OLD)
    assert result.state == "HOLD" and result.attempted is True
    assert result.reason == "pre-reload-native-selector-unproved"
    assert host.calls == ["select-candidate"]


@pytest.mark.parametrize("phase", [Phase.START_CANDIDATE, Phase.RESTORE_ORIGINAL])
def test_receipt_drift_during_reload_blocks_start(phase):
    host, authority = Host(replace(stopped(ORIGINAL), custody=prepared())), Authority()
    host.absent.add(OLD)

    def drifted_reload():
        host.calls.append("reload")
        host.state = replace(
            host.state, need_daemon_reload=False,
            custody=CustodyProof(host.state.custody.state, "0" * 64),
        )

    host.reload_manager = drifted_reload
    result = run(host, authority, phase, OLD)
    assert result.state == "HOLD"
    assert host.calls[-1] == "reload" and "start" not in host.calls


def test_original_start_with_reappearing_pending_custody_holds():
    host, authority = Host(stopped(ORIGINAL)), Authority()
    host.absent.add(OLD)

    def start_with_pending():
        host.calls.append("start")
        host.state = replace(active(ORIGINAL, RESTORED), custody=prepared())

    host.start = start_with_pending
    result = run(host, authority, Phase.RESTORE_ORIGINAL, OLD)
    assert result.state == "HOLD"
    assert host.calls == ["start"]


def test_stop_custody_drift_holds():
    host, authority = Host(replace(active(ORIGINAL, OLD), custody=prepared())), Authority()
    stop = host.stop

    def drifted_stop():
        stop()
        host.state = replace(host.state, custody=custody(ORIGINAL))

    host.stop = drifted_stop
    assert run(host, authority, Phase.STOP_ORIGINAL, OLD).state == "HOLD"
    assert host.calls == ["stop"]


def test_missing_retained_receipt_binding_rejected():
    with pytest.raises(ValueError, match="invalid private maintenance binding"):
        BoundedMaintenanceExecutor(binding=replace(BINDING, receipt_digest=None), host=Host())

class _PretendBlocked:
    def __eq__(self, other):
        return other == "BLOCKED"


@pytest.mark.parametrize("phase,before,retired", [
    (Phase.STOP_ORIGINAL, active(ORIGINAL, OLD), OLD),
    (Phase.START_CANDIDATE, stopped(ORIGINAL), OLD),
    (Phase.STOP_CANDIDATE, active(CANDIDATE, NEW), NEW),
    (Phase.RESTORE_ORIGINAL, stopped(CANDIDATE), NEW),
])
@pytest.mark.parametrize("returned,expected", [
    (Outcome("BLOCKED", "foreign-owner"), "BLOCKED"),
    (Outcome("HOLD", "reconcile-required", True), "HOLD"),
    (Outcome("HOLD", "reconcile-required", False), "HOLD"),
    (Outcome("OBSERVED", "prior-receipt", True, stopped(ORIGINAL)), "HOLD"),
    (Outcome("BLOCKED", "ambiguous", True), "HOLD"),
    (Outcome("BLOCKED", "malformed", 0), "HOLD"),
    (Outcome("BLOCKED", "stale-result", False, stopped(ORIGINAL)), "HOLD"),
    (Outcome(_PretendBlocked(), "malformed"), "HOLD"),
    (None, "HOLD"),
    ({"state": "BLOCKED"}, "HOLD"),
    (OSError("synthetic unavailable authority"), "HOLD"),
])
def test_no_callback_does_not_erase_prior_phase_uncertainty(
    phase, before, retired, returned, expected,
):
    """An unavailable or uncertain previous reservation cannot be retried."""
    reads = []
    callbacks = []

    class NoHost:
        def __getattr__(self, name):
            reads.append(name)
            raise AssertionError("unexpected host access")

    class PriorPhase:
        def execute_once(self, request, action):
            callbacks.append(action)
            if isinstance(returned, Exception):
                raise returned
            return returned

    result = run(NoHost(), PriorPhase(), phase, retired, before)
    assert result.state == expected
    assert result.attempted is (expected == "HOLD")
    assert result.after is None
    assert not reads
    # A faulty delayed invocation must not act after the executor returned.
    assert callbacks[0](None).state == "HOLD"
    assert not reads


@pytest.mark.parametrize("phase,before,retired", [
    (Phase.STOP_ORIGINAL, active(ORIGINAL, OLD), OLD),
    (Phase.START_CANDIDATE, stopped(ORIGINAL), OLD),
    (Phase.STOP_CANDIDATE, active(CANDIDATE, NEW), NEW),
    (Phase.RESTORE_ORIGINAL, stopped(CANDIDATE), NEW),
])
@pytest.mark.parametrize("returned,expected", [
    ("exact", "BLOCKED"),
    (Outcome("HOLD", "prior-phase-unknown", True), "HOLD"),
    (Outcome("OBSERVED", "prior-effect", True), "HOLD"),
    (OSError("lost durable receipt"), "HOLD"),
])
def test_conflicting_durable_receipt_after_blocked_callback(
    phase, before, retired, returned, expected,
):
    """Local no-effect is not proof of the durable phase's past effects."""
    reads = []

    class NoHost:
        def __getattr__(self, name):
            reads.append(name)
            raise AssertionError("unexpected host access")

    class ConflictingReceipt:
        def revalidate(self, request):
            raise RuntimeError("synthetic lost phase reservation")

        def execute_once(self, request, action):
            local = action(self)
            assert local.state == "BLOCKED" and local.attempted is False
            if returned == "exact":
                return local
            if isinstance(returned, Exception):
                raise returned
            return returned

    result = run(NoHost(), ConflictingReceipt(), phase, retired, before)
    assert not reads
    assert result.state == expected
    assert result.attempted is (expected == "HOLD")
    assert result.after is None
