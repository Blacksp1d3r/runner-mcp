"""Focused #341 composition checks; NOT AF227 physical P/C3 acceptance.

The real AF227 V3 file actor is imported by the private owner factory; it is
not mirrored in this public repository. These tests verify the new boundary
that cannot be covered by AF227's separate native-file test suite.
"""
from __future__ import annotations

import hashlib
import os
from dataclasses import replace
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
    AF227LegacyOriginalGitSourceObservation,
    AF227LegacyOriginalObservation,
    AF227LoadedOwnerObservation,
    AF227NativeDiskObservation,
    AF227OriginalGitSourcePin,
    AF227OwnerFixedHost,
    AF227VerifiedCustodyAdapter,
    GuardedAF227PhaseAuthority,
    NativeManagerUnproved,
    bind_existing_af227_file_side,
    native_policy_digest,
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


@pytest.mark.parametrize(
    "transient_samples,expected_state",
    [(1, "OBSERVED"), (100, "HOLD")],
)
def test_start_held_ready_staging_bounded_observation_race(
    tmp_path, monkeypatch, transient_samples, expected_state,
):
    """Retry readbacks, never restart Held or replay the native Ready write."""
    binding = replace(owner_binding(), promotion=None)
    instance, files, authority = host(tmp_path, binding=binding)
    instance._held_sha = sha(b"held-native-receipt")
    held = Observation(
        target=binding.target, manager=binding.manager,
        boot=binding.original_generation.boot,
        selector_digest=binding.candidate.selector_digest,
        generation=Generation(binding.original_generation.boot, 24042, 3200),
        artifact_digest=binding.candidate.artifact_digest,
        listener="owned", cgroup_empty=False, pending_jobs=0,
        unit_loaded=True, state="active", readiness="held",
        custody=CustodyProof(CustodyState.CANDIDATE, binding.receipt_digest),
    )
    transient = replace(held, pending_jobs=1)
    count = {"reads": 0}

    def observe():
        count["reads"] += 1
        return transient if count["reads"] <= transient_samples else held

    monkeypatch.setattr(instance, "observe", observe)

    def disk():
        pending = (tmp_path / "ready.pending").exists()
        return AF227NativeDiskObservation(
            operation=binding.operation, profile="held",
            selector_digest=binding.candidate.selector_digest,
            custody=CustodyProof(CustodyState.CANDIDATE, binding.receipt_digest),
            held_receipt_sha256=sha(b"held-native-receipt"),
            ready_receipt_sha256=sha(b"real-ready-from-held") if pending else None,
        )

    monkeypatch.setattr(instance, "_disk", disk)
    result = instance.executor_authority().execute_once(
        request(binding, Phase.START_CANDIDATE),
        lambda _guard: Outcome("OBSERVED", "phase-postcondition-proved", True, held),
    )
    assert result.state == expected_state
    if expected_state == "OBSERVED":
        assert count["reads"] == 6  # one unstable pair, then stable, then post-stage
        assert files.writes == ["ready-prepare"]
        assert (tmp_path / "ready.pending").read_bytes() == b"disposable-ready-native-file"
    else:
        assert count["reads"] == 6  # three bounded read-only pairs, no effect
        assert files.writes == []
        assert not (tmp_path / "ready.pending").exists()
    assert authority.calls >= 4


@pytest.mark.parametrize(
    ("raises", "expected_log"),
    [
        (False, "af227-held-start-executor-hold"),
        (True, "af227-held-start-executor-exception"),
    ],
)
def test_start_held_pre_ready_executor_failure_has_safe_stage_only(
    tmp_path, caplog, raises, expected_log,
):
    """Native callback never stages Ready unless the executor observed Held."""
    instance, files, _authority = host(
        tmp_path, binding=replace(owner_binding(), promotion=None),
    )
    req = request(instance._binding, Phase.START_CANDIDATE)

    def action(_guard):
        if raises:
            raise OSError("PRIVATE_EXECUTOR_PATH=do-not-disclose")
        return Outcome("HOLD", "original-start-postcondition-unproved", True)

    if raises:
        with pytest.raises(OSError, match="PRIVATE_EXECUTOR_PATH"):
            instance.executor_authority().execute_once(req, action)
    else:
        result = instance.executor_authority().execute_once(req, action)
        assert result == Outcome("HOLD", "original-start-postcondition-unproved", True)
    assert [r.message for r in caplog.records if "AF227_NATIVE_HOLD_STAGE" in r.message] == [
        f"AF227_NATIVE_HOLD_STAGE={expected_log}",
    ]
    assert "PRIVATE_EXECUTOR_PATH" not in caplog.text
    assert files.writes == []


@pytest.mark.parametrize(
    ("failure", "reason", "expected_writes"),
    [
        ("guard-prewrite", "af227-ready-jit-guard-unproved", []),
        ("held-readback", "af227-held-poststart-observation-unproved", []),
        ("ready-file-effect", "af227-ready-file-effect-unproved", []),
        ("ready-receipt", "af227-ready-receipt-unproved", []),
        ("guard-postwrite", "af227-ready-jit-guard-unproved", ["ready-prepare"]),
        ("ready-postwrite", "af227-ready-postwrite-readback-unproved", ["ready-prepare"]),
    ],
)
def test_held_ready_holds_report_fixed_stage_without_secret_or_replay(
    tmp_path, monkeypatch, caplog, failure, reason, expected_writes,
):
    """F35 receives only a fixed stage; no exception text or second effect."""
    binding = replace(owner_binding(), promotion=None)
    deny_after = (
        1 if failure == "guard-prewrite"
        else 4 if failure == "guard-postwrite"
        else None
    )
    authority = EffectAuthority(deny_after=deny_after)
    instance, files, authority = host(
        tmp_path, binding=binding, authority=authority,
    )
    instance._held_sha = sha(b"held-native-receipt")
    held = Observation(
        target=binding.target, manager=binding.manager,
        boot=binding.original_generation.boot,
        selector_digest=binding.candidate.selector_digest,
        generation=Generation(binding.original_generation.boot, 24045, 3321),
        artifact_digest=binding.candidate.artifact_digest,
        listener="owned", cgroup_empty=False, pending_jobs=0,
        unit_loaded=True, state="active", readiness="held",
        custody=CustodyProof(CustodyState.CANDIDATE, binding.receipt_digest),
    )

    count = {"reads": 0}
    def observe():
        count["reads"] += 1
        if failure == "held-readback":
            raise RuntimeError("PRIVATE_HOST_PATH=do-not-disclose")
        if failure == "ready-postwrite" and count["reads"] > 2:
            raise OSError("PRIVATE_RELEASE_PATH=do-not-disclose")
        return held
    monkeypatch.setattr(instance, "observe", observe)

    def disk():
        return AF227NativeDiskObservation(
            operation=binding.operation, profile="held",
            selector_digest=binding.candidate.selector_digest,
            custody=CustodyProof(CustodyState.CANDIDATE, binding.receipt_digest),
            held_receipt_sha256=sha(b"held-native-receipt"),
            ready_receipt_sha256=(
                sha(b"real-ready-from-held")
                if (tmp_path / "ready.pending").exists() else None
            ),
        )
    monkeypatch.setattr(instance, "_disk", disk)

    if failure == "ready-file-effect":
        def fail_file(*_args):
            raise OSError("SECRET_ACTOR_SOURCE=do-not-disclose")
        monkeypatch.setattr(files, "prepare_ready_from_held", fail_file)
    elif failure == "ready-receipt":
        monkeypatch.setattr(
            files, "prepare_ready_from_held",
            lambda *_args: SimpleNamespace(
                disk="HELD_ACTIVE_READY_PENDING",
                receipt_sha256="NOT_A_RECEIPT_SECRET",
            ),
        )

    result = instance.executor_authority().execute_once(
        request(binding, Phase.START_CANDIDATE),
        lambda _guard: Outcome("OBSERVED", "phase-postcondition-proved", True, held),
    )
    assert result == Outcome("HOLD", reason, True)
    assert [r.message for r in caplog.records if "AF227_NATIVE_HOLD_STAGE" in r.message] == [
        f"AF227_NATIVE_HOLD_STAGE={reason}",
    ]
    assert "PRIVATE_" not in caplog.text
    assert "SECRET_" not in caplog.text
    assert files.writes == expected_writes
    assert "PRIVATE_" not in repr(result)
    assert "SECRET_" not in repr(result)
    assert not (tmp_path / "ready.active").exists()
    assert len(files.writes) <= 1
    if expected_writes:
        assert (tmp_path / "ready.pending").is_file()
    else:
        assert not (tmp_path / "ready.pending").exists()


@pytest.mark.parametrize(
    ("failure", "stage"),
    [
        ("manager", "af227-held-manager-observation-unproved"),
        ("custody", "af227-held-custody-observation-unproved"),
        ("loaded", "af227-held-loaded-owner-observation-unproved"),
    ],
)
def test_original_held_observation_source_logged_only_with_bound_f35_phase(
    tmp_path, caplog, failure, stage,
):
    """The executor masks adapter errors; retain only a bounded stage code."""
    binding = replace(owner_binding(), promotion=None)
    instance, files, _authority = host(tmp_path, binding=binding)
    generation = Generation(binding.original_generation.boot, 24070, 3710)

    def rejected(*_args):
        raise OSError("PRIVATE_OBSERVATION_PATH=never-log-this")
    if failure == "manager":
        instance._manager.observe = rejected
    else:
        instance._manager.observe = lambda: _active_owner_sample(generation)
        if failure == "custody":
            instance._custody.inspect_state = rejected
        else:
            instance._custody.sample = AF227NativeDiskObservation(
                operation=binding.operation,
                profile="held",
                selector_digest=binding.candidate.selector_digest,
                custody=CustodyProof(CustodyState.CANDIDATE, binding.receipt_digest),
                held_receipt_sha256=sha(b"held-native-receipt"),
            )
            instance._loaded.inspect_loaded = rejected

    req = request(binding, Phase.START_CANDIDATE)
    with pytest.raises(OSError, match="PRIVATE_OBSERVATION_PATH"):
        instance.executor_authority().execute_once(
            req, lambda _guard: instance.observe(),
        )
    assert [r.message for r in caplog.records if "AF227_NATIVE_OBSERVATION_STAGE" in r.message] == [
        f"AF227_NATIVE_OBSERVATION_STAGE={stage}",
    ]
    assert "PRIVATE_OBSERVATION_PATH" not in caplog.text
    assert files.writes == []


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


class LegacyOldOwner:
    def __init__(self, result):
        self.result = result
        self.calls = 0

    def inspect_original(self, generation):
        self.calls += 1
        return self.result


def _legacy_observation(generation, binding):
    return AF227LegacyOriginalObservation(
        generation=generation,
        installed_wheel_sha256=binding.original.artifact_digest,
        readiness="ready",
        evidence_scope="legacy-original-process-wheel-record/v1",
    )


def test_legacy_original_owner_recognized_without_new_headers(tmp_path):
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


def test_restored_legacy_original_requires_new_exact_process_generation(tmp_path):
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
    "wrong-generation", "wrong-wheel", "wrong-readiness", "wrong-scope", "wrong-type",
])
def test_legacy_original_rejects_incomplete_owner_evidence(tmp_path, change):
    instance, *_ = host(tmp_path)
    binding = instance._binding
    gen = binding.original_generation
    instance._manager.observe = lambda: _active_owner_sample(gen)
    original = _legacy_observation(gen, binding)
    bad = {
        "wrong-generation": replace(original, generation=Generation(gen.boot, 24101, 100)),
        "wrong-wheel": replace(original, installed_wheel_sha256=sha(b"foreign-wheel")),
        "wrong-readiness": replace(original, readiness="held"),
        "wrong-scope": replace(original, evidence_scope="loaded-code"),
        "wrong-type": object(),
    }[change]
    instance._legacy_original = LegacyOldOwner(bad)
    with pytest.raises(NativeManagerUnproved, match="legacy Original"):
        instance.observe()


def test_legacy_original_manager_rotation_refuses_claim(tmp_path):
    instance, *_ = host(tmp_path)
    binding = instance._binding
    gen = binding.original_generation
    newer = Generation(gen.boot, gen.pid + 10, gen.start_ticks + 100)
    checks = iter((_active_owner_sample(gen), _active_owner_sample(newer)))
    instance._manager.observe = lambda: next(checks)
    instance._legacy_original = LegacyOldOwner(_legacy_observation(gen, binding))
    with pytest.raises(NativeManagerUnproved, match="legacy Original"):
        instance.observe()


def test_legacy_original_disk_custody_drift_refused(tmp_path):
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
        def inspect_original(self, generation):
            instance._custody.sample = shifted
            return super().inspect_original(generation)

    instance._legacy_original = MutatingLegacy(_legacy_observation(gen, binding))
    with pytest.raises(NativeManagerUnproved, match="custody digest"):
        instance.observe()


@pytest.mark.parametrize("profile", ["held", "ready", "normal"])
def test_legacy_original_never_substitutes_for_candidate_loaded_code(tmp_path, profile):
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


# Historical Original may have been installed directly from pinned Git source.
# These source-only contract tests do not forge an original wheel or attest
# real in-memory code; AF227's owner process reader is separately responsible
# for comparing the complete Git blob manifest with installed RECORD bytes.
def _git_pin():
    return AF227OriginalGitSourcePin(
        git_commit="a" * 40,
        source_manifest_sha256=sha(b"exact-reviewed-138-git-blobs-manifest"),
        installed_record_sha256=sha(b"independently-pinned-installed-record"),
    )


def _git_original_observation(generation, pin):
    return AF227LegacyOriginalGitSourceObservation(
        generation=generation, git_commit=pin.git_commit,
        source_manifest_sha256=pin.source_manifest_sha256,
        installed_record_sha256=pin.installed_record_sha256,
        readiness="ready", evidence_scope="legacy-original-process-git-source-record/v1",
    )


def _git_host(tmp_path):
    pin = _git_pin()
    binding = owner_binding()
    binding = replace(
        binding, original=replace(
            binding.original, artifact_digest=pin.source_manifest_sha256,
        ),
    )
    base, _files, _authority = host(tmp_path, binding=binding)
    legacy = LegacyOldOwner(_git_original_observation(binding.original_generation, pin))
    instance = AF227OwnerFixedHost(
        binding=binding, manager=base._manager, files=base._files,
        custody=base._custody, loaded=base._loaded,
        normal_profile=base._normal_profile, authority=base._f35,
        side_factory=base._side_factory, legacy_original=legacy,
        original_git_source_pin=pin,
    )
    return instance, legacy, pin


def test_exact_pinned_git_original_before_stop_and_after_c3(tmp_path):
    instance, legacy, pin = _git_host(tmp_path)
    binding = instance._binding
    generation = [binding.original_generation]
    instance._manager.observe = lambda: _active_owner_sample(generation[0])
    from runner_mcp.bounded_maintenance_executor import _active
    first = instance.observe()
    assert _active(binding, first, binding.original)
    assert first.artifact_digest == pin.source_manifest_sha256
    assert first.readiness == "ready"
    assert first.custody.state is CustodyState.ORIGINAL

    generation[0] = Generation(generation[0].boot, 24655, 774443)
    legacy.result = _git_original_observation(generation[0], pin)
    second = instance.observe()
    assert _active(binding, second, binding.original)
    assert second.generation != first.generation
    assert second.artifact_digest == pin.source_manifest_sha256
    assert legacy.calls == 2


@pytest.mark.parametrize("changed", [
    "git-commit", "source-manifest", "installed-record", "readiness",
    "evidence-scope", "generation", "wheel-substitution", "unknown-type",
])
def test_historical_git_original_cannot_be_spoofed(tmp_path, changed):
    instance, legacy, pin = _git_host(tmp_path)
    binding = instance._binding
    gen = binding.original_generation
    instance._manager.observe = lambda: _active_owner_sample(gen)
    actual = legacy.result
    replacements = {
        "git-commit": lambda: replace(actual, git_commit="b" * 40),
        "source-manifest": lambda: replace(actual, source_manifest_sha256=sha(b"wrong")),
        "installed-record": lambda: replace(actual, installed_record_sha256=sha(b"wrong")),
        "readiness": lambda: replace(actual, readiness="held"),
        "evidence-scope": lambda: replace(actual, evidence_scope="legacy-original-process-wheel-record/v1"),
        "generation": lambda: replace(actual, generation=Generation(gen.boot, 1234, 99)),
        "wheel-substitution": lambda: _legacy_observation(gen, binding),
        "unknown-type": lambda: SimpleNamespace(
            generation=gen, git_commit=pin.git_commit,
            source_manifest_sha256=pin.source_manifest_sha256,
            installed_record_sha256=pin.installed_record_sha256,
            readiness="ready", evidence_scope=actual.evidence_scope,
        ),
    }
    legacy.result = replacements[changed]()
    with pytest.raises(NativeManagerUnproved, match="legacy Original"):
        instance.observe()


def test_git_provenance_unpinned_is_never_accepted(tmp_path):
    pin = _git_pin()
    binding = replace(
        owner_binding(),
        original=Release(sha(b"original"), pin.source_manifest_sha256),
    )
    instance, *_ = host(tmp_path, binding=binding)
    gen = binding.original_generation
    instance._legacy_original = LegacyOldOwner(_git_original_observation(gen, pin))
    instance._manager.observe = lambda: _active_owner_sample(gen)
    with pytest.raises(NativeManagerUnproved, match="Git/RECORD"):
        instance.observe()


def test_git_original_source_pin_rejected_when_not_bound(tmp_path):
    instance, legacy, pin = _git_host(tmp_path)
    values = (
        replace(pin, git_commit="A" * 40),
        replace(pin, git_commit="a" * 39),
        replace(pin, source_manifest_sha256=sha(b"different source")),
        replace(pin, installed_record_sha256="not-a-sha"),
    )
    for bad in values:
        with pytest.raises(ValueError, match="original fixed host owner binding"):
            AF227OwnerFixedHost(
                binding=instance._binding, manager=instance._manager,
                files=instance._files, custody=instance._custody,
                loaded=instance._loaded, normal_profile=instance._normal_profile,
                authority=instance._f35, side_factory=instance._side_factory,
                legacy_original=legacy, original_git_source_pin=bad,
            )


@pytest.mark.parametrize("profile", ["held", "ready", "normal"])
def test_git_original_evidence_never_falls_back_for_candidate(tmp_path, profile):
    instance, legacy, _pin = _git_host(tmp_path)
    binding = instance._binding
    gen = Generation(binding.original_generation.boot, 24400, 99123)
    instance._manager.observe = lambda: _active_owner_sample(gen)
    phase = {
        "held": (binding.candidate.selector_digest, binding.receipt_digest),
        "ready": (binding.promotion.ready.selector_digest, binding.promotion.receipt_digest),
        "normal": (
            instance._normal_profile.release.selector_digest,
            instance._normal_profile.custody_receipt_digest,
        ),
    }
    selector, receipt = phase[profile]
    instance._custody.sample = AF227NativeDiskObservation(
        operation=binding.operation, profile=profile, selector_digest=selector,
        custody=CustodyProof(CustodyState.CANDIDATE, receipt),
    )
    with pytest.raises(AssertionError, match="loaded process"):
        instance.observe()
    assert legacy.calls == 0


# D1 is a distinct AF owner-native family; these tests do not vendor AF227's
# private engine into public CI. A separate isolated cross-repo test runs the
# actual D1 FD/inode CAS actor, exact receipts and Original rollback.
@pytest.fixture
def native_family_modules(monkeypatch):
    import sys
    import types
    from dataclasses import dataclass

    e8_bytes = (b"e8-held", b"e8-ready", b"e8-normal")
    d1_bytes = (b"d1-held", b"d1-ready", b"d1-normal")
    e8_hashes = tuple(sha(raw) for raw in e8_bytes)
    d1_hashes = tuple(sha(raw) for raw in d1_bytes)

    class E8NativeFiles:
        def __init__(self):
            self.profiles = dict(zip(("held", "ready", "normal"), e8_bytes, strict=True))

    class D1NativeFiles(E8NativeFiles):
        source_revision = "d" * 40
        tree_sha256 = sha(b"d1-source-tree")
        wheel_sha256 = sha(b"d1-wheel")
        installed_record_sha256 = sha(b"d1-installed-record")

        def __init__(self):
            self.profiles = dict(zip(("held", "ready", "normal"), d1_bytes, strict=True))

    @dataclass(frozen=True)
    class NativeCustody:
        phase: str
        receipt_digest: str
        original_receipt_digest: str
        selector_digest: str
        held_receipt_sha256: str | None = None
        ready_receipt_sha256: str | None = None
        normal_receipt_sha256: str | None = None

    class E8NativeCustodyReader:
        def __init__(self, actor):
            self._actor = actor
            self.phase = "original"

        def observe(self, operation, original):
            assert operation == "original-owner-test-1"
            receipts = {
                "held": sha(b"native-held-receipt"),
                "ready": sha(b"native-ready-receipt"),
                "normal": sha(b"native-normal-receipt"),
            }
            return NativeCustody(
                self.phase,
                original if self.phase == "original" else receipts[self.phase],
                original, sha(b"native-original-selector"),
                receipts["held"] if self.phase != "original" else None,
                receipts["ready"] if self.phase in ("ready", "normal") else None,
                receipts["normal"] if self.phase == "normal" else None,
            )

    class D1NativeCustodyReader(E8NativeCustodyReader):
        pass

    class E8NativeFixedHostFileSide:
        def __init__(self, actor, reader, *_args, **_kwargs):
            assert type(actor) is E8NativeFiles and type(reader) is E8NativeCustodyReader

    class D1NativeFixedHostFileSide:
        def __init__(self, actor, reader, *_args, **_kwargs):
            assert type(actor) is D1NativeFiles and type(reader) is D1NativeCustodyReader

    pkg = types.ModuleType("aifordable_api")
    pkg.__path__ = []
    e8_files = types.ModuleType("aifordable_api.af227_e8_native_files")
    e8_files.E8NativeFiles = E8NativeFiles
    e8_files.HELD_HASH, e8_files.READY_HASH, e8_files.NORMAL_HASH = e8_hashes
    e8_custody = types.ModuleType("aifordable_api.af227_e8_native_custody")
    e8_custody.E8NativeCustodyReader = E8NativeCustodyReader
    e8_custody.E8NativeFixedHostFileSide = E8NativeFixedHostFileSide
    e8_custody.NativeCustody = NativeCustody
    d1 = types.ModuleType("aifordable_api.af227_d1_native")
    d1.D1NativeFiles, d1.D1NativeCustodyReader = D1NativeFiles, D1NativeCustodyReader
    d1.D1NativeFixedHostFileSide = D1NativeFixedHostFileSide
    d1.D1_SOURCE = D1NativeFiles.source_revision
    d1.D1_TREE = D1NativeFiles.tree_sha256
    d1.D1_WHEEL = D1NativeFiles.wheel_sha256
    d1.D1_INSTALLED_RECORD = D1NativeFiles.installed_record_sha256
    d1.D1_HELD_SHA256, d1.D1_READY_SHA256, d1.D1_NORMAL_SHA256 = d1_hashes
    for module in (pkg, e8_files, e8_custody, d1):
        monkeypatch.setitem(sys.modules, module.__name__, module)
    monkeypatch.setattr(pkg, "af227_e8_native_files", e8_files, raising=False)
    monkeypatch.setattr(pkg, "af227_e8_native_custody", e8_custody, raising=False)
    monkeypatch.setattr(pkg, "af227_d1_native", d1, raising=False)
    return E8NativeFiles, E8NativeCustodyReader, D1NativeFiles, D1NativeCustodyReader, d1



def _sealed_normal_d1_lab_contract(monkeypatch, native_family_modules):
    """Source-only contract double for AF #1075, not a loaded-code attestation."""
    import sys
    from types import ModuleType

    _e8_files, _e8_reader, D1Files, D1Reader, d1 = native_family_modules
    original = sha(b"native-original-receipt")
    ready = sha(b"native-ready-receipt")
    normal = sha(b"native-normal-receipt")
    base = owner_binding()
    artifact = base.candidate.artifact_digest
    binding = replace(
        base, receipt_digest=original,
        candidate=Release(d1.D1_HELD_SHA256, artifact),
        promotion=Promotion(Release(d1.D1_READY_SHA256, artifact), ready),
    )
    generation = Generation(binding.original_generation.boot, 24512, 14428)
    sample = OwnerSystemdSample(
        boot=generation.boot, generation=generation, unit_loaded=True,
        state="active", cgroup_empty=False, listener="owned", pending_jobs=0,
        need_daemon_reload=True, effective_restart="no", force_restart_empty=True,
        restart_count=0,
    )
    current = {"sample": sample, "read_count": 0, "drift": False}
    manager = OriginalOwnerUserSystemd(
        unit="disposable-owner-test.service", owner_uid=os.geteuid(),
        listener_port=13579, backend=object(),
    )

    def manager_observe():
        current["read_count"] += 1
        if current["drift"] and current["read_count"] >= 2:
            return replace(current["sample"], pending_jobs=1)
        return current["sample"]

    monkeypatch.setattr(manager, "observe", manager_observe)
    files = D1Files()
    reader = D1Reader(files)
    reader.phase = "ready"
    custody = AF227VerifiedCustodyAdapter(
        reader, original_receipt_sha256=original,
    )

    module = ModuleType("aifordable_api.af227_loaded_owner")

    class AF227ActualLoadedOwnerReader:
        def __init__(self):
            self.calls = []
            self.readiness = "ready"
            self.artifact = artifact

        def inspect_loaded(self, selected, *, published_normal_pending_reload=False):
            self.calls.append((selected, published_normal_pending_reload))
            return AF227LoadedOwnerObservation(
                selected, self.artifact, self.readiness,
            )

    module.AF227ActualLoadedOwnerReader = AF227ActualLoadedOwnerReader
    monkeypatch.setitem(sys.modules, module.__name__, module)
    loaded = AF227ActualLoadedOwnerReader()
    instance = AF227OwnerFixedHost(
        binding=binding, manager=manager, files=files, custody=custody,
        loaded=loaded, normal_profile=None, authority=EffectAuthority(),
    )

    # The existing private M->P owner binds only a genuinely pending Normal
    # native receipt, before P publishes the Normal inode. No new phase grant.
    pending = AF227NativeDiskObservation(
        operation=binding.operation, profile="ready",
        selector_digest=binding.promotion.ready.selector_digest,
        custody=CustodyProof(CustodyState.CANDIDATE, ready),
        held_receipt_sha256=sha(b"native-held-receipt"),
        ready_receipt_sha256=ready,
        normal_receipt_sha256=normal,
    )
    instance._ready_sha = ready
    instance._normal_sha = normal
    monkeypatch.setattr(instance, "_disk", lambda: pending)
    profile = NormalPolicyProfile(
        release=Release(d1.D1_NORMAL_SHA256, artifact),
        custody_receipt_digest=normal,
        maintenance_policy_digest=native_policy_digest(sample),
        normal_policy_digest=sha(b"post-N-on-failure"),
        normal_force_restart_empty=True,
    )
    instance.bind_prepared_normal_profile(profile)
    assert instance._normal_profile_sealed is True
    monkeypatch.setattr(
        instance, "_disk", AF227OwnerFixedHost._disk.__get__(instance),
    )
    reader.phase = "normal"
    return instance, loaded, current, generation


def test_native_normal_p_pending_reload_requires_exact_d1_sealed_profile(
    monkeypatch, native_family_modules,
):
    instance, loaded, current, generation = _sealed_normal_d1_lab_contract(
        monkeypatch, native_family_modules,
    )
    observed = instance.observe()
    assert observed.generation == generation
    assert observed.selector_digest == instance._normal_profile.release.selector_digest
    assert observed.custody.receipt_digest == instance._normal_profile.custody_receipt_digest
    assert observed.need_daemon_reload is True
    assert observed.readiness == "ready"
    assert loaded.calls == [(generation, True)]
    assert current["read_count"] >= 2
    # After an independently performed N, normal loaded-code checking is
    # again the unmodified strict AF227 default, never a permanent bypass.
    current["sample"] = replace(
        current["sample"], need_daemon_reload=False, effective_restart="on-failure",
    )
    strict = instance.observe()
    assert strict.need_daemon_reload is False
    assert loaded.calls[-1] == (generation, False)


@pytest.mark.parametrize(
    "change",
    [
        "unsealed-profile",
        "no-promotion",
        "wrong-loaded-reader",
        "pending-restart-policy",
        "pending-force-set",
        "pending-jobs",
        "pending-cgroup",
        "normal-receipt",
        "loaded-readiness",
        "loaded-artifact",
        "manager-drift",
    ],
)
def test_native_normal_p_pending_reload_rejects_missing_proof(
    monkeypatch, native_family_modules, change,
):
    instance, loaded, current, _generation = _sealed_normal_d1_lab_contract(
        monkeypatch, native_family_modules,
    )
    if change == "unsealed-profile":
        instance._normal_profile_sealed = False
    elif change == "no-promotion":
        instance._binding = replace(instance._binding, promotion=None)
    elif change == "wrong-loaded-reader":
        class UnverifiedReader:
            def inspect_loaded(self, *_args, **_kwargs):
                raise AssertionError("unapproved reader invoked")
        instance._loaded = UnverifiedReader()
    elif change == "pending-restart-policy":
        current["sample"] = replace(current["sample"], effective_restart="on-failure")
    elif change == "pending-force-set":
        current["sample"] = replace(current["sample"], force_restart_empty=False)
    elif change == "pending-jobs":
        current["sample"] = replace(current["sample"], pending_jobs=1)
    elif change == "pending-cgroup":
        current["sample"] = replace(current["sample"], cgroup_empty=True)
    elif change == "normal-receipt":
        instance._normal_profile = replace(
            instance._normal_profile,
            custody_receipt_digest=sha(b"alien-pending-normal-receipt"),
        )
    elif change == "loaded-readiness":
        loaded.readiness = "held"
    elif change == "loaded-artifact":
        loaded.artifact = sha(b"wrong-candidate-wheel")
    elif change == "manager-drift":
        current["drift"] = True

    with pytest.raises(NativeManagerUnproved):
        instance.observe()
    # Read-only failure: no file actor, phase, daemon-reload, SQL, or CI effect.
    if change not in ("loaded-readiness", "loaded-artifact", "manager-drift"):
        assert loaded.calls == []


def test_native_normal_pending_does_not_opt_in_without_actual_d1_custody(
    tmp_path, monkeypatch,
):
    instance, _files, _auth = host(tmp_path)
    binding = instance._binding
    instance._manager.observe = lambda: OwnerSystemdSample(
        boot=binding.original_generation.boot,
        generation=Generation(binding.original_generation.boot, 24301, 99888),
        unit_loaded=True, state="active", cgroup_empty=False, listener="owned",
        pending_jobs=0, need_daemon_reload=True, effective_restart="no",
        force_restart_empty=True, restart_count=0,
    )
    # A fake Normal profile/selector cannot unlock the AF227 opt-in;
    # the existing original/held/ready/normal strict reader remains.
    instance._custody.sample = AF227NativeDiskObservation(
        operation=binding.operation, profile="normal",
        selector_digest=instance._normal_profile.release.selector_digest,
        custody=CustodyProof(
            CustodyState.CANDIDATE, instance._normal_profile.custody_receipt_digest,
        ),
        ready_receipt_sha256=binding.promotion.receipt_digest,
        normal_receipt_sha256=instance._normal_profile.custody_receipt_digest,
    )
    with pytest.raises(NativeManagerUnproved):
        instance.observe()


def test_d1_exact_native_family_roles_and_e8_roles_remain_distinct(native_family_modules):
    E8Files, E8Reader, D1Files, D1Reader, d1 = native_family_modules
    original = sha(b"native-original-receipt")
    d1_actor = D1Files()
    reader = D1Reader(d1_actor)
    adapter = AF227VerifiedCustodyAdapter(reader, original_receipt_sha256=original)
    assert adapter.inspect_state("original-owner-test-1").profile == "original"
    for role, expected in (
        ("held", d1.D1_HELD_SHA256),
        ("ready", d1.D1_READY_SHA256),
        ("normal", d1.D1_NORMAL_SHA256),
    ):
        reader.phase = role
        observed = adapter.inspect_state("original-owner-test-1")
        assert observed.profile == role and observed.selector_digest == expected
        assert observed.custody.state is CustodyState.CANDIDATE
    e8_actor = E8Files()
    old_reader = E8Reader(e8_actor)
    old_reader.phase = "held"
    old = AF227VerifiedCustodyAdapter(old_reader, original_receipt_sha256=original)
    assert old.inspect_state("original-owner-test-1").selector_digest != d1.D1_HELD_SHA256
    d1_actor.profiles["ready"] = b"unreviewed-ready-profile"
    with pytest.raises(NativeManagerUnproved, match="profile bytes unproved"):
        adapter.inspect_state("original-owner-test-1")


def test_d1_file_side_only_exact_actor_and_reader(native_family_modules):
    E8Files, E8Reader, D1Files, D1Reader, _d1 = native_family_modules
    original, held = sha(b"original receipt"), sha(b"held receipt")
    params = {
        "operation": "original-owner-test-1", "original_receipt_sha256": original,
        "held_receipt_sha256": held, "ready_receipt_sha256": None,
        "normal_receipt_sha256": None, "current_c3_phase_receipt": lambda: sha(b"C3"),
    }
    d1_actor = D1Files()
    d1_reader = D1Reader(d1_actor)
    bind_existing_af227_file_side(files=d1_actor, reader=d1_reader, **params)
    e8_actor = E8Files()
    e8_reader = E8Reader(e8_actor)
    bind_existing_af227_file_side(files=e8_actor, reader=e8_reader, **params)
    with pytest.raises(NativeManagerUnproved, match="family mismatch"):
        bind_existing_af227_file_side(files=e8_actor, reader=d1_reader, **params)
    with pytest.raises(NativeManagerUnproved, match="reader differs from file actor"):
        bind_existing_af227_file_side(files=D1Files(), reader=d1_reader, **params)
