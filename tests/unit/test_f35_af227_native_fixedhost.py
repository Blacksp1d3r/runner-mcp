"""Focused #341 composition checks; NOT AF227 physical P/C3 acceptance.

The real AF227 V3 file actor is imported by the private owner factory; it is
not mirrored in this public repository. These tests verify the new boundary
that cannot be covered by AF227's separate native-file test suite.
"""
from __future__ import annotations

import hashlib
import os
import sys
import types
from dataclasses import dataclass, replace
from pathlib import Path
from types import SimpleNamespace

import pytest

from runner_mcp.bounded_maintenance_executor import (
    Binding,
    CustodyProof,
    CustodyState,
    Generation,
    NormalPolicyProfile,
    Observation,
    Outcome,
    Phase,
    Promotion,
    Release,
    Request,
)
from runner_mcp.f35_af227_native_fixedhost import (
    AF227NativeDiskObservation,
    AF227OwnerFixedHost,
    GuardedAF227PhaseAuthority,
    NativeManagerUnproved,
    bind_existing_af227_file_side,
)
from runner_mcp.f35_original_api_native_manager import OriginalOwnerUserSystemd, OwnerSystemdSample


def sha(x: bytes) -> str:
    return hashlib.sha256(x).hexdigest()


def owner_binding() -> Binding:
    gen = Generation("12345678-1234-1234-1234-123456789abc", 24001, 1100)
    return Binding(
        operation="original-owner-test-1", owner="first-party", fence=11,
        topology_revision="topology-v1", plan_digest=sha(b"plan"),
        target="native-api", manager="owner-unit",
        original=Release(sha(b"original"), sha(b"old-artifact")),
        candidate=Release(sha(b"held"), sha(b"e8-artifact")),
        original_generation=gen, listener_required=True,
        candidate_readiness="held", receipt_digest=sha(b"original-owner-receipt"),
        promotion=Promotion(
            Release(sha(b"ready"), sha(b"e8-artifact")),
            sha(b"ready-retained-owner-receipt"),
        ),
    )


class DiskReader:
    def __init__(self, sample):
        self.sample = sample

    def inspect_state(self, operation: str):
        assert operation == "original-owner-test-1"
        return self.sample


class LoadedReader:
    def inspect_loaded(self, generation):
        raise AssertionError("should never infer active loaded process identity")


class EffectAuthority:
    def __init__(self, *, deny_after=None):
        self.calls = 0
        self.deny_after = deny_after
        self.native_c3 = 0

    def execute_once(self, request, action):
        authority = self

        class Guard:
            def revalidate(self, value):
                assert value is request
                authority.calls += 1
                if authority.deny_after is not None and authority.calls >= authority.deny_after:
                    raise RuntimeError("original F35 JIT revalidation denied")
                # No action is performed by a successful guard check.

        return action(Guard())

    def current_c3_phase_receipt(self, request):
        assert request.phase is Phase.RESTORE_ORIGINAL_AFTER_P
        self.native_c3 += 1
        return sha(b"actual-original-f35-c3-reservation")


class StagedFiles:
    """Only for guard regression: real disposable filesystem operations, not AF CAS."""

    def __init__(self, root: Path):
        self.root = root
        self.writes = []

    def prepare_held(self, op: str):
        assert op == "original-owner-test-1"
        stage = self.root / "held.pending"
        with stage.open("xb") as f:
            f.write(b"real-disposable-file-stage")
            f.flush()
            os.fsync(f.fileno())
        self.writes.append("prepare")
        return SimpleNamespace(
            receipt_sha256=sha(b"held-native-receipt"), disk="HELD_PENDING",
        )

    def publish_held(self, op: str, receipt_sha256: str):
        assert op == "original-owner-test-1"
        assert receipt_sha256 == sha(b"held-native-receipt")
        (self.root / "held.pending").rename(self.root / "held.active")
        self.writes.append("publish")
        return SimpleNamespace(
            receipt_sha256=receipt_sha256, disk="HELD_DISK_NOT_MANAGER_PROVEN",
        )


    def prepare_ready_from_held(self, op: str, held_sha256: str):
        assert op == "original-owner-test-1"
        assert held_sha256 == sha(b"held-native-receipt")
        with (self.root / "ready.pending").open("xb") as f:
            f.write(b"disposable-ready-native-file")
            f.flush()
            os.fsync(f.fileno())
        self.writes.append("ready-prepare")
        return SimpleNamespace(
            receipt_sha256=sha(b"real-ready-from-held"),
            disk="HELD_ACTIVE_READY_PENDING",
        )

    def prepare_normal(self, op: str, ready_sha256: str, original_sha256: str):
        assert op == "original-owner-test-1"
        assert ready_sha256 == sha(b"ready-native-receipt")
        assert original_sha256 == owner_binding().receipt_digest
        with (self.root / "normal.pending").open("xb") as f:
            f.write(b"actual-disposable-normal-stage")
            f.flush()
            os.fsync(f.fileno())
        self.writes.append("normal-prepare")
        return SimpleNamespace(
            receipt_sha256=sha(b"normal-native-receipt"),
            disk="READY_ACTIVE_NORMAL_PENDING",
        )


class RealDisposableSide:
    def __init__(self, files, operation, held):
        self.files = files
        self.operation = operation
        self.held = held

    def select_candidate(self):
        self.files.publish_held(self.operation, self.held)



def host(tmp_path, *, authority=None, files=None, sample=None, binding=None):
    if binding is None:
        binding = owner_binding()
    if sample is None:
        sample = AF227NativeDiskObservation(
            operation=binding.operation, profile="original",
            selector_digest=binding.original.selector_digest,
            custody=CustodyProof(CustodyState.ORIGINAL, binding.receipt_digest),
        )
    if authority is None:
        authority = EffectAuthority()
    if files is None:
        files = StagedFiles(tmp_path)
    manager = OriginalOwnerUserSystemd(
        unit="disposable-owner-test.service", owner_uid=os.geteuid(),
        listener_port=13579, backend=object(),
    )
    profile = NormalPolicyProfile(
        release=Release(sha(b"normal"), sha(b"e8-artifact")),
        custody_receipt_digest=sha(b"normal-retained"),
        maintenance_policy_digest=sha(b"restart-no"),
        normal_policy_digest=sha(b"restart-on-failure"),
        normal_force_restart_empty=True,
    )
    instance = AF227OwnerFixedHost(
        binding=binding, manager=manager, files=files,
        custody=DiskReader(sample), loaded=LoadedReader(),
        normal_profile=profile, authority=authority,
        side_factory=lambda **kwargs: RealDisposableSide(
            kwargs["files"], kwargs["operation"], kwargs["held_receipt_sha256"],
        ),
    )
    return instance, files, authority


def request(binding, phase):
    return Request(
        binding=binding, phase=phase,
        expected_before=Observation(
            target=binding.target, manager=binding.manager,
            boot=binding.original_generation.boot,
            selector_digest=binding.original.selector_digest,
            generation=None, artifact_digest=None, listener="absent",
            cgroup_empty=True, pending_jobs=0, unit_loaded=True,
            state="inactive", readiness="not-running",
            custody=CustodyProof(CustodyState.ORIGINAL, binding.receipt_digest),
        ),
        retired=binding.original_generation,
    )


def test_real_file_stage_refused_outside_original_f35_callback(tmp_path):
    instance, files, _ = host(tmp_path)
    with pytest.raises(NativeManagerUnproved, match="outside exact F35"):
        instance.select_candidate()
    assert files.writes == []
    assert list(tmp_path.iterdir()) == []


def test_actual_disposable_file_stage_checks_f35_again_before_cas(tmp_path):
    auth = EffectAuthority(deny_after=2)
    instance, files, _ = host(tmp_path, authority=auth)
    req = request(instance._binding, Phase.START_CANDIDATE)

    def effect(_guard):
        with pytest.raises(RuntimeError, match="F35 JIT"):
            instance.select_candidate()
        return SimpleNamespace(state="BLOCKED")

    wrapped = GuardedAF227PhaseAuthority(auth, instance)
    wrapped.execute_once(req, effect)
    assert auth.calls == 2
    assert files.writes == ["prepare"]
    assert (tmp_path / "held.pending").read_bytes() == b"real-disposable-file-stage"
    assert not (tmp_path / "held.active").exists()
    with pytest.raises(NativeManagerUnproved, match="outside exact F35"):
        instance.select_candidate()


def test_disposable_file_effect_both_steps_only_with_same_phase(tmp_path):
    instance, files, auth = host(tmp_path)
    req = request(instance._binding, Phase.START_CANDIDATE)

    def effect(_guard):
        instance.select_candidate()
        return SimpleNamespace(state="OBSERVED")

    instance.executor_authority().execute_once(req, effect)
    assert auth.calls == 2
    assert files.writes == ["prepare", "publish"]
    assert (tmp_path / "held.active").is_file()


def test_normal_selector_and_original_custody_mismatch_rejected(tmp_path):
    b = owner_binding()
    wrong_normal = AF227NativeDiskObservation(
        operation=b.operation, profile="normal",
        selector_digest=sha(b"forged-normal"),
        custody=CustodyProof(CustodyState.CANDIDATE, sha(b"normal-retained")),
    )
    instance, *_ = host(tmp_path, sample=wrong_normal)
    with pytest.raises(NativeManagerUnproved, match="differs from plan"):
        instance._disk()

    wrong_original = AF227NativeDiskObservation(
        operation=b.operation, profile="original",
        selector_digest=b.original.selector_digest,
        custody=CustodyProof(CustodyState.ORIGINAL, sha(b"not-original")),
    )
    instance, *_ = host(tmp_path, sample=wrong_original)
    with pytest.raises(NativeManagerUnproved, match="custody digest mismatch"):
        instance._disk()


def test_deferred_c3_receipt_outside_callback_is_unavailable(tmp_path):
    instance, _, authority = host(tmp_path)
    with pytest.raises(NativeManagerUnproved, match="outside exact F35"):
        instance._c3_receipt()
    assert authority.native_c3 == 0
    req = request(instance._binding, Phase.RESTORE_ORIGINAL_AFTER_P)

    def effect(_guard):
        return instance._c3_receipt()

    receipt = instance.executor_authority().execute_once(req, effect)
    assert receipt == sha(b"actual-original-f35-c3-reservation")
    assert authority.native_c3 == 1
    with pytest.raises(NativeManagerUnproved, match="outside exact F35"):
        instance._c3_receipt()


def test_owner_private_factory_never_fakes_missing_af_package(monkeypatch):
    import builtins
    original_import = builtins.__import__

    def refuse_af(name, *args, **kwargs):
        if name == "aifordable_api.af227_e8_native_files":
            raise ImportError("AF owner distribution absent")
        return original_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", refuse_af)
    with pytest.raises(NativeManagerUnproved, match="file side unavailable"):
        bind_existing_af227_file_side(
            files=object(), operation="original-owner-test-1",
            reader=None,
            original_receipt_sha256=sha(b"original"),
            held_receipt_sha256=sha(b"held"),
            ready_receipt_sha256=sha(b"ready"),
            normal_receipt_sha256=sha(b"normal"),
            current_c3_phase_receipt=lambda: sha(b"impossible"),
        )


def test_ready_callback_stages_real_file_only_after_verified_ready(tmp_path, monkeypatch):
    instance, files, authority = host(tmp_path)
    binding = instance._binding
    instance._ready_sha = sha(b"ready-native-receipt")
    expected = Observation(
        target=binding.target, manager=binding.manager,
        boot=binding.original_generation.boot,
        selector_digest=binding.promotion.ready.selector_digest,
        generation=Generation(binding.original_generation.boot, 24002, 2100),
        artifact_digest=binding.promotion.ready.artifact_digest,
        listener="owned", cgroup_empty=False, pending_jobs=0,
        unit_loaded=True, state="active", readiness="ready",
        custody=CustodyProof(CustodyState.CANDIDATE, binding.promotion.receipt_digest),
    )
    monkeypatch.setattr(instance, "observe", lambda: expected)
    req = request(binding, Phase.START_READY_CANDIDATE)

    def verified_ready(_guard):
        assert not (tmp_path / "normal.pending").exists()
        return Outcome("OBSERVED", "phase-postcondition-proved", True, expected)

    returned = instance.executor_authority().execute_once(req, verified_ready)
    assert returned.state == "OBSERVED"
    assert instance.prepared_normal_receipt_sha256() == sha(b"normal-native-receipt")
    assert (tmp_path / "normal.pending").read_bytes() == b"actual-disposable-normal-stage"
    assert files.writes == ["normal-prepare"]
    assert authority.calls >= 3
    with pytest.raises(NativeManagerUnproved, match="outside exact F35"):
        instance._stage_normal_after_ready(expected)


def test_blocked_ready_cannot_stage_normal(tmp_path):
    instance, files, _ = host(tmp_path)
    req = request(instance._binding, Phase.START_READY_CANDIDATE)
    outcome = instance.executor_authority().execute_once(
        req, lambda _guard: Outcome("BLOCKED", "no-ready-native", False),
    )
    assert outcome.state == "BLOCKED"
    assert files.writes == []
    assert list(tmp_path.iterdir()) == []

def test_prepared_normal_profile_requires_actual_native_role_receipt(tmp_path, monkeypatch):
    import sys
    import types

    instance, _files, _authority = host(tmp_path)
    binding = instance._binding
    instance._normal_profile = None
    real_normal = sha(b"real-native-pending-normal")
    instance._normal_sha = real_normal
    native = types.ModuleType("aifordable_api.af227_e8_native_files")
    native.NORMAL_HASH = sha(b"normal")
    namespace = types.ModuleType("aifordable_api")
    namespace.__path__ = []
    monkeypatch.setitem(sys.modules, "aifordable_api", namespace)
    monkeypatch.setitem(sys.modules, "aifordable_api.af227_e8_native_files", native)

    native_ready = AF227NativeDiskObservation(
        operation=binding.operation, profile="ready",
        selector_digest=binding.promotion.ready.selector_digest,
        custody=CustodyProof(
            CustodyState.CANDIDATE, binding.promotion.receipt_digest,
        ),
        held_receipt_sha256=sha(b"real-held"),
        ready_receipt_sha256=binding.promotion.receipt_digest,
        normal_receipt_sha256=real_normal,
    )
    monkeypatch.setattr(instance, "_disk", lambda: native_ready)
    valid = NormalPolicyProfile(
        release=Release(native.NORMAL_HASH, binding.promotion.ready.artifact_digest),
        custody_receipt_digest=real_normal,
        maintenance_policy_digest=sha(b"manager-ready"),
        normal_policy_digest=sha(b"manager-normal"),
        normal_force_restart_empty=True,
    )
    bad = NormalPolicyProfile(
        release=valid.release,
        custody_receipt_digest=sha(b"invented-native-receipt"),
        maintenance_policy_digest=valid.maintenance_policy_digest,
        normal_policy_digest=valid.normal_policy_digest,
        normal_force_restart_empty=True,
    )
    with pytest.raises(NativeManagerUnproved, match="receipt mismatch"):
        instance.bind_prepared_normal_profile(bad)
    assert instance._normal_profile is None
    instance.bind_prepared_normal_profile(valid)
    assert instance._normal_profile == valid
    with pytest.raises(NativeManagerUnproved, match="receipt mismatch"):
        instance.bind_prepared_normal_profile(valid)


def test_native_ready_receipt_is_prepared_after_held_before_promotion(tmp_path, monkeypatch):
    import sys
    import types

    binding = replace(owner_binding(), promotion=None)
    instance, files, authority = host(tmp_path, binding=binding)
    instance._held_sha = sha(b"held-native-receipt")
    held = Observation(
        target=binding.target, manager=binding.manager,
        boot=binding.original_generation.boot,
        selector_digest=binding.candidate.selector_digest,
        generation=Generation(binding.original_generation.boot, 24004, 3100),
        artifact_digest=binding.candidate.artifact_digest,
        listener="owned", cgroup_empty=False, pending_jobs=0,
        unit_loaded=True, state="active", readiness="held",
        custody=CustodyProof(CustodyState.CANDIDATE, binding.receipt_digest),
    )
    monkeypatch.setattr(instance, "observe", lambda: held)

    def disk():
        assert (tmp_path / "ready.pending").is_file() or not files.writes
        return AF227NativeDiskObservation(
            operation=binding.operation, profile="held",
            selector_digest=binding.candidate.selector_digest,
            custody=CustodyProof(CustodyState.CANDIDATE, binding.receipt_digest),
            held_receipt_sha256=sha(b"held-native-receipt"),
            ready_receipt_sha256=(
                sha(b"real-ready-from-held")
                if (tmp_path / "ready.pending").exists()
                else None
            ),
        )

    monkeypatch.setattr(instance, "_disk", disk)
    req = request(binding, Phase.START_CANDIDATE)
    result = instance.executor_authority().execute_once(
        req, lambda _guard: Outcome("OBSERVED", "phase-postcondition-proved", True, held),
    )
    assert result.state == "OBSERVED"
    assert (tmp_path / "ready.pending").read_bytes() == b"disposable-ready-native-file"
    assert files.writes == ["ready-prepare"]
    assert authority.calls >= 3

    native = types.ModuleType("aifordable_api.af227_e8_native_files")
    native.READY_HASH = sha(b"ready")
    namespace = types.ModuleType("aifordable_api")
    namespace.__path__ = []
    monkeypatch.setitem(sys.modules, "aifordable_api", namespace)
    monkeypatch.setitem(sys.modules, "aifordable_api.af227_e8_native_files", native)
    valid = Promotion(
        Release(native.READY_HASH, binding.candidate.artifact_digest),
        sha(b"real-ready-from-held"),
    )
    forged = Promotion(valid.ready, sha(b"unrelated-future-ready"))
    with pytest.raises(NativeManagerUnproved, match="Ready promotion receipt mismatch"):
        instance.bind_prepared_promotion(forged, previous=result)
    admitted = instance.bind_prepared_promotion(valid, previous=result)
    assert admitted.promotion == valid
    assert instance._binding.promotion == valid
    with pytest.raises(NativeManagerUnproved, match="Ready promotion receipt mismatch"):
        instance.bind_prepared_promotion(valid, previous=result)


def test_read_actual_f35_observed_journal_sha_only_for_exact_live_phase(
    tmp_path, monkeypatch,
):
    instance, _files, authority = host(tmp_path)
    current = request(instance._binding, Phase.START_READY_CANDIDATE)
    observation = current.expected_before
    journal_sha = sha(b"actual-written-f35-observed-event")
    requests = []

    monkeypatch.setattr(instance, "observe", lambda: observation)

    def genuine_journal(req):
        requests.append(req)
        assert req is current
        return journal_sha

    monkeypatch.setattr(
        authority, "observed_phase_receipt", genuine_journal, raising=False,
    )
    outcome = Outcome(
        "OBSERVED", "phase-postcondition-proved", True, observation,
    )
    assert instance.observed_phase_receipt(current, outcome) == journal_sha
    assert requests == [current]

    for invalid in (
        Outcome("BLOCKED", "preimage-drift", False),
        Outcome("HOLD", "native-uncertain", True, observation),
        Outcome("OBSERVED", "phase-postcondition-proved", False, observation),
        Outcome("OBSERVED", "phase-postcondition-proved", True, None),
    ):
        with pytest.raises(
            NativeManagerUnproved, match="authenticated observed F35",
        ):
            instance.observed_phase_receipt(current, invalid)
    assert requests == [current]

    monkeypatch.setattr(
        instance, "observe", lambda: replace(observation, listener="owned"),
    )
    with pytest.raises(NativeManagerUnproved, match="differs from native"):
        instance.observed_phase_receipt(current, outcome)
    assert requests == [current]

    monkeypatch.setattr(instance, "observe", lambda: observation)
    monkeypatch.setattr(
        authority, "observed_phase_receipt",
        lambda _req: instance._binding.receipt_digest,
    )
    with pytest.raises(NativeManagerUnproved, match="phase receipt unproved"):
        instance.observed_phase_receipt(current, outcome)


def test_stale_and_wrong_role_cannot_read_f35_observed_receipt(
    tmp_path, monkeypatch,
):
    instance, _files, authority = host(tmp_path)
    current = request(instance._binding, Phase.START_CANDIDATE)
    monkeypatch.setattr(instance, "observe", lambda: current.expected_before)
    monkeypatch.setattr(
        authority, "observed_phase_receipt",
        lambda _req: sha(b"f35-last-observed"),
        raising=False,
    )
    outcome = Outcome(
        "OBSERVED", "phase-postcondition-proved", True, current.expected_before,
    )
    assert instance.observed_phase_receipt(current, outcome) == sha(
        b"f35-last-observed",
    )
    wrong_phase = replace(current, phase=Phase.STOP_ORIGINAL)
    with pytest.raises(NativeManagerUnproved, match="authenticated observed F35"):
        instance.observed_phase_receipt(wrong_phase, outcome)
    wrong_binding = replace(
        current, binding=replace(current.binding, fence=123),
    )
    with pytest.raises(NativeManagerUnproved, match="authenticated observed F35"):
        instance.observed_phase_receipt(wrong_binding, outcome)



# Legacy Original is a deliberately weaker, separately typed observation:
# OS process + immutable installed wheel RECORD, NOT imported-code readback.
# This fixture only tests FixedHost dispatch; the AF227 owner must provide
# the genuine old Original source and process witness on the actual host.
def _active_owner_sample(generation):
    return OwnerSystemdSample(
        boot=generation.boot, generation=generation, unit_loaded=True,
        state="active", cgroup_empty=False, listener="owned",
        pending_jobs=0, need_daemon_reload=False,
        effective_restart="no", force_restart_empty=True,
        restart_count=0,
    )


@pytest.fixture
def legacy_wire(monkeypatch):
    # The real AF227 record belongs to the separate first-party AIfordable
    # build. Only its exact external type contract is simulated in these
    # Runner-MCP routing tests; AF227 independently tests its real producer.
    @dataclass(frozen=True)
    class AF227LegacyOriginalObservation:
        generation: object
        artifact_digest: str
        readiness: str
        evidence_kind: str = "legacy-original-disk-and-process/v1"

    package = types.ModuleType("aifordable_api")
    package.__path__ = []
    source = types.ModuleType("aifordable_api.af227_loaded_owner")
    source.AF227LegacyOriginalObservation = AF227LegacyOriginalObservation
    monkeypatch.setitem(sys.modules, "aifordable_api", package)
    monkeypatch.setitem(sys.modules, "aifordable_api.af227_loaded_owner", source)
    return AF227LegacyOriginalObservation


class LegacyOldOwner:
    def __init__(self, result):
        self.result = result
        self.calls = 0

    def inspect_legacy_original(self, generation):
        self.calls += 1
        return self.result


def _legacy_observation(generation, binding):
    from aifordable_api.af227_loaded_owner import AF227LegacyOriginalObservation
    return AF227LegacyOriginalObservation(
        generation=generation,
        artifact_digest=binding.original.artifact_digest,
        readiness="ready",
        evidence_kind="legacy-original-disk-and-process/v1",
    )


def test_legacy_original_owner_recognized_without_new_headers(tmp_path, legacy_wire):
    instance, *_ = host(tmp_path)
    binding = instance._binding
    initial = binding.original_generation
    instance._manager.observe = lambda: _active_owner_sample(initial)
    legacy = LegacyOldOwner(_legacy_observation(initial, binding))
    instance._legacy_original = legacy
    # A fresh Original with no x-af227-* headers never calls LoadedReader;
    # any Held/Ready/Normal profile still must use strict LoadedReader.
    observed = instance.observe()
    assert observed.generation == initial
    assert observed.artifact_digest == binding.original.artifact_digest
    assert observed.readiness == "ready" and observed.listener == "owned"
    assert observed.custody == CustodyProof(
        CustodyState.ORIGINAL, binding.receipt_digest,
    )
    # The exact bounded executor STOP_ORIGINAL preimage must now admit this
    # pinned legacy Original, without treating the wheel as loaded code.
    from runner_mcp.bounded_maintenance_executor import _active
    assert _active(binding, observed, binding.original)
    assert legacy.calls == 1


def test_restored_legacy_original_requires_new_exact_process_generation(tmp_path, legacy_wire):
    instance, *_ = host(tmp_path)
    binding = instance._binding
    restored = Generation(binding.original_generation.boot, 24019, 91234)
    assert restored != binding.original_generation
    instance._manager.observe = lambda: _active_owner_sample(restored)
    legacy = LegacyOldOwner(_legacy_observation(restored, binding))
    instance._legacy_original = legacy
    after = instance.observe()
    assert after.generation == restored
    from runner_mcp.bounded_maintenance_executor import _active
    assert _active(binding, after, binding.original)
    assert legacy.calls == 1


@pytest.mark.parametrize("change", [
    "wrong-generation", "wrong-wheel", "wrong-readiness", "wrong-kind", "wrong-type",
])
def test_legacy_original_rejects_incomplete_owner_evidence(tmp_path, change, legacy_wire):
    instance, *_ = host(tmp_path)
    binding = instance._binding
    gen = binding.original_generation
    instance._manager.observe = lambda: _active_owner_sample(gen)
    original = _legacy_observation(gen, binding)
    bad = {
        "wrong-generation": replace(original, generation=Generation(gen.boot, 24101, 100)),
        "wrong-wheel": replace(original, artifact_digest=sha(b"foreign-wheel")),
        "wrong-readiness": replace(original, readiness="held"),
        "wrong-kind": replace(original, evidence_kind="loaded-code"),
        "wrong-type": object(),
    }[change]
    instance._legacy_original = LegacyOldOwner(bad)
    with pytest.raises(NativeManagerUnproved, match="legacy Original"):
        instance.observe()


def test_legacy_original_manager_rotation_refuses_claim(tmp_path, legacy_wire):
    instance, *_ = host(tmp_path)
    binding = instance._binding
    gen = binding.original_generation
    newer = Generation(gen.boot, gen.pid + 10, gen.start_ticks + 100)
    checks = iter((_active_owner_sample(gen), _active_owner_sample(newer)))
    instance._manager.observe = lambda: next(checks)
    instance._legacy_original = LegacyOldOwner(_legacy_observation(gen, binding))
    with pytest.raises(NativeManagerUnproved, match="legacy Original"):
        instance.observe()


def test_legacy_original_disk_custody_drift_refused(tmp_path, legacy_wire):
    instance, *_ = host(tmp_path)
    binding = instance._binding
    gen = binding.original_generation
    instance._manager.observe = lambda: _active_owner_sample(gen)
    shifted = AF227NativeDiskObservation(
        operation=binding.operation, profile="original",
        selector_digest=binding.original.selector_digest,
        custody=CustodyProof(CustodyState.ORIGINAL, sha(b"foreign-original-custody")),
    )

    class MutatingLegacy(LegacyOldOwner):
        def inspect_legacy_original(self, generation):
            instance._custody.sample = shifted
            return super().inspect_legacy_original(generation)

    instance._legacy_original = MutatingLegacy(_legacy_observation(gen, binding))
    with pytest.raises(NativeManagerUnproved, match="custody digest"):
        instance.observe()


@pytest.mark.parametrize("profile", ["held", "ready", "normal"])
def test_legacy_original_never_substitutes_for_candidate_loaded_code(tmp_path, profile, legacy_wire):
    instance, *_ = host(tmp_path)
    binding = instance._binding
    gen = Generation(binding.original_generation.boot, 24301, 4444)
    instance._manager.observe = lambda: _active_owner_sample(gen)
    expected = {
        "held": (binding.candidate.selector_digest, binding.receipt_digest),
        "ready": (
            binding.promotion.ready.selector_digest, binding.promotion.receipt_digest,
        ),
        "normal": (
            instance._normal_profile.release.selector_digest,
            instance._normal_profile.custody_receipt_digest,
        ),
    }
    selector, receipt = expected[profile]
    instance._custody.sample = AF227NativeDiskObservation(
        operation=binding.operation, profile=profile,
        selector_digest=selector,
        custody=CustodyProof(CustodyState.CANDIDATE, receipt),
        held_receipt_sha256=sha(b"held-native-source"),
    )
    legacy = LegacyOldOwner(_legacy_observation(gen, binding))
    instance._legacy_original = legacy
    with pytest.raises(AssertionError, match="loaded process"):
        instance.observe()
    assert legacy.calls == 0


def test_legacy_reader_is_opt_in_and_never_guessed(tmp_path):
    instance, *_ = host(tmp_path)
    instance._manager.observe = lambda: _active_owner_sample(
        instance._binding.original_generation,
    )
    assert instance._legacy_original is None
    with pytest.raises(AssertionError, match="loaded process"):
        instance.observe()
