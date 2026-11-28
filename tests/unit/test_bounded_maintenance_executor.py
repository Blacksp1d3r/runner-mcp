# KOP | Eigenaar: Blacksp1d3r | Project: Runner-MCP | Programma: F35 | Aangemaakt in versie: 0.1.201 | Datum: 2026-11-28 | Doel: phase boundary regression
from dataclasses import replace

import pytest

from runner_mcp.bounded_maintenance_executor import (
    Binding,
    BoundedMaintenanceExecutor,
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
)


def active(release, generation):
    return Observation(
        BINDING.target, BINDING.manager, OLD.boot, release.selector_digest,
        generation, release.artifact_digest, "owned", False, 0, True, "active", "ready",
    )


def stopped(release):
    return Observation(
        BINDING.target, BINDING.manager, OLD.boot, release.selector_digest,
        None, None, "absent", True, 0, True, "inactive", "not-running",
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
        self.state = stopped(
            ORIGINAL if self.state.selector_digest == ORIGINAL.selector_digest else CANDIDATE
        )
        if self.fail:
            raise OSError("synthetic transport loss")

    def start_candidate(self):
        self.calls.append("start")
        self.state = active(CANDIDATE, NEW)

    def restore_original(self):
        self.calls.append("restore")
        self.state = active(ORIGINAL, RESTORED)


class Authority:
    """Synthetic existing-owner gate, NOT a distributed or persistent lease."""

    def __init__(self):
        self.used = set()
        self.deny = False
        self.lost = False
        self.repeat = False

    def execute_once(self, request, action):
        if self.deny or request.phase in self.used:
            return Outcome("BLOCKED", "synthetic-denial")
        self.used.add(request.phase)
        result = action()
        if self.repeat:
            action()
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
    assert host.calls == ["stop", "start", "stop", "restore"]
    host.state = active(ORIGINAL, OLD)
    assert run(host, authority, Phase.STOP_ORIGINAL, OLD).state == "BLOCKED"
    assert len(host.calls) == 4


@pytest.mark.parametrize("change", [
    {"fence": 8}, {"owner": "foreign"}, {"topology_revision": "stale"},
    {"plan_digest": "0" * 64}, {"target": "foreign"}, {"manager": "foreign"},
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
    {"readiness": "unknown"},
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

    host.start_candidate = wrong_start
    result = run(host, authority, Phase.START_CANDIDATE, OLD)
    assert result.state == "HOLD" and result.attempted
    assert host.calls == ["start"]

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

    host.start_candidate = held_start
    result = executor.execute(Request(binding, Phase.START_CANDIDATE, host.state, OLD))
    assert result.state == "OBSERVED"
    assert result.after.readiness == "held"
    assert host.calls == ["start"]


def test_held_plan_rejects_unexpected_normal_readiness():
    host, authority = Host(stopped(ORIGINAL)), Authority()
    host.absent.add(OLD)
    binding = replace(BINDING, candidate_readiness="held")
    executor = BoundedMaintenanceExecutor(binding=binding, host=host, authority=authority)
    result = executor.execute(Request(binding, Phase.START_CANDIDATE, host.state, OLD))
    assert result.state == "HOLD" and result.attempted
