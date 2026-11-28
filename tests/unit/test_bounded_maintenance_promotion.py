# KOP | Eigenaar: Blacksp1d3r | Project: Runner-MCP | Programma: F35 | Aangemaakt in versie: 0.1.207 | Datum: 2026-11-28 | Doel: held-to-ready phase regression
"""Isolated phase/profile and receipt-chain tests; no physical authority."""
import hashlib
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
    Promotion,
    PromotionLineage,
    Release,
    Request,
)

OLD = Generation("boot", 10, 100)
HELD = Generation("boot", 11, 110)
READY = Generation("boot", 12, 120)
RESTORED = Generation("boot", 13, 130)
ORIGINAL = Release("1" * 64, "2" * 64)
CANDIDATE = Release("3" * 64, "4" * 64)
PROMOTED = Release("5" * 64, CANDIDATE.artifact_digest)
PIN = "6" * 64
READY_PIN = "7" * 64
PREVIOUS = "8" * 64
BINDING = Binding(
    "operation", "owner", 7, "topology", "9" * 64, "target", "manager",
    ORIGINAL, CANDIDATE, OLD, True, "held", PIN, Promotion(PROMOTED, READY_PIN),
)
LINEAGE = PromotionLineage(HELD, PREVIOUS)


def obs(release, generation=None):
    """Prebound synthetic profile; no live status inference."""
    custody = CustodyProof(
        CustodyState.ORIGINAL if release == ORIGINAL else CustodyState.CANDIDATE,
        READY_PIN if release == PROMOTED else PIN,
    )
    return Observation(
        "target", "manager", OLD.boot, release.selector_digest, generation,
        release.artifact_digest if generation else None,
        "owned" if generation else "absent", generation is None, 0, True,
        "active" if generation else "inactive",
        ("held" if release == CANDIDATE else "ready") if generation else "not-running",
        custody=custody,
    )


class Host:
    def __init__(self, state, absent=()):
        self.state = state
        self.absent = set(absent)
        self.calls = []
        self.reads = 0

    def observe(self):
        self.reads += 1
        return self.state

    def generation_absent(self, generation):
        return generation in self.absent

    def stop(self):
        self.calls.append("stop")
        self.absent.add(self.state.generation)
        release = next(r for r in (ORIGINAL, CANDIDATE, PROMOTED)
                       if r.selector_digest == self.state.selector_digest)
        self.state = obs(release)

    def select_candidate(self):
        self.calls.append("select-held")
        self.state = replace(obs(CANDIDATE), need_daemon_reload=True)

    def select_ready_candidate(self):
        self.calls.append("select-ready")
        self.state = replace(obs(PROMOTED), need_daemon_reload=True)

    def select_original(self):
        self.calls.append("restore")
        self.state = replace(obs(ORIGINAL), need_daemon_reload=True)

    def reload_manager(self):
        self.calls.append("reload")
        self.state = replace(self.state, need_daemon_reload=False)

    def start(self):
        self.calls.append("start")
        release, generation = next((r, g) for r, g in (
            (ORIGINAL, RESTORED), (CANDIDATE, HELD), (PROMOTED, READY),
        ) if r.selector_digest == self.state.selector_digest)
        self.state = obs(release, generation)


class Authority:
    """Synthetic owner with explicit expected request and phase-order checks."""

    def __init__(self, phases, *, revoke_at=None, lost=False):
        self.phases = list(phases)
        self.request = None
        self.checks = 0
        self.revoke_at = revoke_at
        self.lost = lost
        self.used = []
        self.previous = PREVIOUS
        self.held_generation = HELD
        self.uncertain = False

    def execute_once(self, request, action):
        if self.uncertain or request.phase in self.used:
            return Outcome("HOLD", "fixture-reconciliation", True)
        if not self.phases or request.phase is not self.phases[0]:
            return Outcome("BLOCKED", "fixture-order")
        if request.lineage is not None and request.lineage != PromotionLineage(
            self.held_generation, self.previous,
        ):
            return Outcome("BLOCKED", "fixture-lineage")
        self.phases.pop(0)
        self.used.append(request.phase)
        self.request = request
        result = action(self)
        self.request = None
        if result.state == "OBSERVED":
            self.previous = hashlib.sha256(repr((request, result)).encode()).hexdigest()
            if request.phase is Phase.START_CANDIDATE:
                self.held_generation = result.after.generation
        else:
            self.uncertain = True
        if self.lost:
            self.uncertain = True
            raise OSError("synthetic lost result")
        return result

    def revalidate(self, request):
        self.checks += 1
        if request != self.request or self.checks == self.revoke_at:
            raise RuntimeError("synthetic lost reservation")


def execute(host, authority, phase, retired, *, binding=BINDING, lineage=LINEAGE, before=None):
    return BoundedMaintenanceExecutor(binding=binding, host=host, authority=authority).execute(
        Request(binding, phase, host.state if before is None else before, retired, lineage)
    )


def test_complete_held_ready_and_original_restore():
    phases = [Phase.STOP_ORIGINAL, Phase.START_CANDIDATE, Phase.STOP_HELD_FOR_PROMOTION,
              Phase.START_READY_CANDIDATE, Phase.STOP_READY_CANDIDATE, Phase.RESTORE_ORIGINAL]
    host, authority = Host(obs(ORIGINAL, OLD)), Authority(phases)
    expected = [(OLD, None, obs(ORIGINAL)), (OLD, None, obs(CANDIDATE, HELD)),
                (HELD, LINEAGE, obs(CANDIDATE)), (HELD, LINEAGE, obs(PROMOTED, READY)),
                (READY, LINEAGE, obs(PROMOTED)), (READY, LINEAGE, obs(ORIGINAL, RESTORED))]
    for phase, (retired, lineage, after) in zip(phases, expected, strict=True):
        if lineage is not None:
            lineage = PromotionLineage(HELD, authority.previous)
        result = execute(host, authority, phase, retired, lineage=lineage)
        assert result.state == "OBSERVED" and result.after == after
    assert host.absent == {OLD, HELD, READY}
    assert host.calls == ["stop", "select-held", "reload", "start", "stop",
                          "select-ready", "reload", "start", "stop", "restore", "reload", "start"]
    assert authority.used == phases
    assert execute(host, authority, Phase.START_READY_CANDIDATE, HELD).state == "BLOCKED"


@pytest.mark.parametrize("phase", [Phase.STOP_CANDIDATE, Phase.STOP_HELD_FOR_PROMOTION])
def test_rollback_held_without_promotion(phase):
    host = Host(obs(CANDIDATE, HELD), {OLD})
    authority = Authority([phase, Phase.RESTORE_ORIGINAL])
    assert execute(host, authority, phase, HELD).state == "OBSERVED"
    assert execute(host, authority, Phase.RESTORE_ORIGINAL, HELD,
                   lineage=PromotionLineage(HELD, authority.previous)).state == "OBSERVED"
    assert host.calls == ["stop", "restore", "reload", "start"]


@pytest.mark.parametrize("promotion", [None, Promotion(ORIGINAL, READY_PIN),
    Promotion(CANDIDATE, READY_PIN), Promotion(PROMOTED, PIN),
    Promotion(PROMOTED, "bad"), Promotion(Release("5" * 64, "0" * 64), READY_PIN)])
def test_invalid_or_missing_ready_profile(promotion):
    binding = replace(BINDING, promotion=promotion)
    host = Host(obs(CANDIDATE), {OLD, HELD})
    gate = Authority([Phase.START_READY_CANDIDATE])
    if promotion is None:
        assert execute(host, gate, Phase.START_READY_CANDIDATE, HELD, binding=binding).state == "BLOCKED"
    else:
        with pytest.raises(ValueError, match="invalid private maintenance binding"):
            execute(host, gate, Phase.START_READY_CANDIDATE, HELD, binding=binding)
    assert not host.calls and not host.reads and not gate.used


def test_ready_binding_cannot_include_second_ready_profile():
    with pytest.raises(ValueError, match="invalid private maintenance binding"):
        BoundedMaintenanceExecutor(binding=replace(BINDING, candidate_readiness="ready"),
                                   host=Host(obs(ORIGINAL, OLD)))


@pytest.mark.parametrize("lineage", [None, PromotionLineage(OLD, PREVIOUS),
    PromotionLineage(Generation("foreign", 11, 110), PREVIOUS),
    PromotionLineage(HELD, "bad"), PromotionLineage(HELD, "0" * 64)])
def test_missing_invalid_or_foreign_prior_receipt(lineage):
    host, gate = Host(obs(CANDIDATE), {OLD, HELD}), Authority([Phase.START_READY_CANDIDATE])
    assert execute(host, gate, Phase.START_READY_CANDIDATE, HELD, lineage=lineage).state == "BLOCKED"
    assert not host.calls and not host.reads and not gate.used


@pytest.mark.parametrize("before", [obs(CANDIDATE, HELD), obs(ORIGINAL), obs(PROMOTED),
    replace(obs(CANDIDATE), pending_jobs=1), replace(obs(CANDIDATE), cgroup_empty=False),
    replace(obs(CANDIDATE), listener="owned"), replace(obs(CANDIDATE), custody=None),
    replace(obs(CANDIDATE), custody=CustodyProof(CustodyState.CANDIDATE, READY_PIN))])
def test_ready_start_requires_exact_stopped_held_profile(before):
    host, gate = Host(before, {OLD, HELD}), Authority([Phase.START_READY_CANDIDATE])
    assert execute(host, gate, Phase.START_READY_CANDIDATE, HELD).state == "BLOCKED"
    assert not host.calls and not host.reads


@pytest.mark.parametrize("absent", [set(), {OLD}, {HELD}])
def test_ready_start_requires_both_old_generations_absent(absent):
    host, gate = Host(obs(CANDIDATE), absent), Authority([Phase.START_READY_CANDIDATE])
    assert execute(host, gate, Phase.START_READY_CANDIDATE, HELD).state == "BLOCKED"
    assert not host.calls


@pytest.mark.parametrize("field,value", [("custody", CustodyProof(CustodyState.CANDIDATE, PIN)),
    ("need_daemon_reload", True), ("pending_jobs", 1), ("listener", "owned")])
def test_ready_profile_reload_readback_refuses_start(field, value):
    host = Host(obs(CANDIDATE), {OLD, HELD})
    reload = host.reload_manager

    def drift():
        reload()
        host.state = replace(host.state, **{field: value})

    host.reload_manager = drift
    gate = Authority([Phase.START_READY_CANDIDATE])
    assert execute(host, gate, Phase.START_READY_CANDIDATE, HELD).state == "HOLD"
    assert host.calls == ["select-ready", "reload"]


@pytest.mark.parametrize("field,value", [("generation", HELD), ("generation", OLD),
    ("artifact_digest", "0" * 64), ("readiness", "held"),
    ("custody", CustodyProof(CustodyState.CANDIDATE, PIN))])
def test_ready_start_wrong_postcondition_holds(field, value):
    host = Host(obs(CANDIDATE), {OLD, HELD})
    start = host.start

    def wrong_start():
        start()
        host.state = replace(host.state, **{field: value})

    host.start = wrong_start
    result = execute(host, Authority([Phase.START_READY_CANDIDATE]), Phase.START_READY_CANDIDATE, HELD)
    assert result.state == "HOLD" and result.attempted and result.after is None
    assert host.calls == ["select-ready", "reload", "start"]


@pytest.mark.parametrize("revoke_at,calls,state", [(1, [], "BLOCKED"), (2, [], "BLOCKED"),
    (3, ["select-ready"], "HOLD"), (4, ["select-ready", "reload"], "HOLD"),
    (5, ["select-ready", "reload", "start"], "HOLD")])
def test_ready_phase_revalidates_every_mutation(revoke_at, calls, state):
    host = Host(obs(CANDIDATE), {OLD, HELD})
    gate = Authority([Phase.START_READY_CANDIDATE], revoke_at=revoke_at)
    result = execute(host, gate, Phase.START_READY_CANDIDATE, HELD)
    assert result.state == state and host.calls == calls


def test_held_generation_reappears_during_reload():
    host = Host(obs(CANDIDATE), {OLD, HELD})
    reload = host.reload_manager

    def reappear():
        reload()
        host.absent.remove(HELD)

    host.reload_manager = reappear
    result = execute(host, Authority([Phase.START_READY_CANDIDATE]), Phase.START_READY_CANDIDATE, HELD)
    assert result.state == "HOLD" and host.calls == ["select-ready", "reload"]


def test_lost_promotion_result_not_replayed():
    host = Host(obs(CANDIDATE), {OLD, HELD})
    gate = Authority([Phase.START_READY_CANDIDATE], lost=True)
    result = execute(host, gate, Phase.START_READY_CANDIDATE, HELD)
    assert result.state == "HOLD" and result.attempted and result.after is None
    assert host.calls == ["select-ready", "reload", "start"]
    assert execute(host, gate, Phase.START_READY_CANDIDATE, HELD,
                   before=obs(CANDIDATE)).state == "HOLD"
    assert host.calls == ["select-ready", "reload", "start"]


@pytest.mark.parametrize("phase,retired,before", [
    (Phase.STOP_READY_CANDIDATE, READY, obs(PROMOTED, READY)),
    (Phase.RESTORE_ORIGINAL, READY, obs(PROMOTED)),
])
def test_ready_rollback_requires_held_absent(phase, retired, before):
    host = Host(before, {OLD, READY})
    assert execute(host, Authority([phase]), phase, retired).state == "BLOCKED"
    assert not host.calls


def test_ready_restore_cannot_use_held_generation_as_ready_receipt():
    host = Host(obs(PROMOTED), {OLD, HELD})
    result = execute(host, Authority([Phase.RESTORE_ORIGINAL]), Phase.RESTORE_ORIGINAL, HELD)
    assert result.state == "BLOCKED" and not host.calls and not host.reads


def test_legacy_start_cannot_replay_held_to_ready():
    host = Host(obs(CANDIDATE), {OLD, HELD})
    result = execute(host, Authority([Phase.START_CANDIDATE]), Phase.START_CANDIDATE, HELD, lineage=None)
    assert result.state == "BLOCKED" and not host.calls and not host.reads


def test_previous_receipt_cannot_be_reused_after_held_stop():
    host = Host(obs(CANDIDATE, HELD), {OLD})
    gate = Authority([Phase.STOP_HELD_FOR_PROMOTION, Phase.START_READY_CANDIDATE])
    assert execute(host, gate, Phase.STOP_HELD_FOR_PROMOTION, HELD).state == "OBSERVED"
    assert gate.previous != PREVIOUS
    assert execute(host, gate, Phase.START_READY_CANDIDATE, HELD).state == "BLOCKED"
    assert host.calls == ["stop"]
    assert execute(host, gate, Phase.START_READY_CANDIDATE, HELD,
                   lineage=PromotionLineage(HELD, gate.previous)).state == "OBSERVED"


def test_hold_after_selection_cannot_admit_restore_or_replay():
    host = Host(obs(CANDIDATE), {OLD, HELD})
    gate = Authority([Phase.START_READY_CANDIDATE, Phase.RESTORE_ORIGINAL], revoke_at=3)
    result = execute(host, gate, Phase.START_READY_CANDIDATE, HELD)
    assert result.state == "HOLD"
    assert host.calls == ["select-ready"]
    assert execute(host, gate, Phase.START_READY_CANDIDATE, HELD,
                   before=obs(CANDIDATE)).state == "HOLD"
    assert host.calls == ["select-ready"]
