# KOP | Eigenaar: Blacksp1d3r | Project: Runner-MCP | Programma: F35/#341 | Aangemaakt in versie: 0.1.230 | Datum: 2026-12-01 | Doel: bewijs reeds gepubliceerde Normal P herbinding uitsluitend met originele F35 bron en huidig AF227 D1.
"""Synthetic AF227 Native Normal-on-disk host rebinding, without any phase effect.

This owner-fake cannot perform actual D1 or bind an original F35 lock. The
production authority must read its own event14/event15 and live process.
"""
from __future__ import annotations

from dataclasses import replace

import pytest
from test_f35_af227_native_fixedhost import (
    _sealed_normal_d1_lab_contract,
)
from test_f35_af227_native_fixedhost import (
    native_family_modules as native_family_fixture,
)

from runner_mcp.bounded_maintenance_executor import (
    ReconciledNormalPPredecessor,
    RetainedReconciledNormalNPlan,
)
from runner_mcp.f35_af227_native_fixedhost import (
    AF227OwnerFixedHost,
    NativeManagerUnproved,
)


@pytest.fixture
def native_family_modules(monkeypatch):
    return native_family_fixture.__wrapped__(monkeypatch)


def _case(monkeypatch, native_family_modules):
    original, loaded, current, generation = _sealed_normal_d1_lab_contract(
        monkeypatch, native_family_modules,
    )
    profile = original._normal_profile
    observed = original._disk()

    class SyntheticOwnerAuthority:
        """Repro fixture, NOT the authenticated original F35 session."""

        def __init__(self):
            self.calls = 0
            self.drift = False
            self.proof = ReconciledNormalPPredecessor(
                operation=original._binding.operation,
                observed_ready_event_sha256="1" * 64,
                p_hold_event_sha256="2" * 64,
                reconciliation_event_sha256="4" * 64,
                original_sql_claim_fingerprint="5" * 64,
                original_ci_hold_sha256="6" * 64,
                ready_receipt_sha256=observed.ready_receipt_sha256,
                normal_receipt_sha256=observed.normal_receipt_sha256,
                live_generation=generation,
            )

        def attest_retained_reconciled_p_host(self, binding, selected, manager, disk):
            self.calls += 1
            assert binding == original._binding
            assert selected == profile
            assert manager.generation == generation
            assert disk.profile == "normal"
            return replace(
                self.proof,
                reconciliation_event_sha256="a" * 64 if self.drift else "4" * 64,
            )

    f35 = SyntheticOwnerAuthority()
    recreated = AF227OwnerFixedHost(
        binding=original._binding, manager=original._manager,
        files=original._files, custody=original._custody,
        loaded=original._loaded, normal_profile=None,
        authority=f35,
    )
    return recreated, f35, profile, loaded, current, generation


def test_original_fifth_p_rebind_uses_distinct_reconciliation_and_double_live_read(
    monkeypatch, native_family_modules,
):
    host, owner, profile, loaded, _, generation = _case(
        monkeypatch, native_family_modules,
    )
    assert host._normal_profile_sealed is False
    assert host._retained_reconciled_n is None
    plan = host.bind_retained_reconciled_normal_profile(profile)
    assert type(plan) is RetainedReconciledNormalNPlan
    assert plan.predecessor.reconciliation_event_sha256 == "4" * 64
    assert plan.predecessor.p_hold_event_sha256 == "2" * 64
    assert plan.predecessor.observed_ready_event_sha256 == "1" * 64
    assert plan.pending.observation.generation == generation
    assert plan.pending.observation.need_daemon_reload is True
    assert host._normal_profile_sealed is False  # no false P-observed seal
    assert host._retained_reconciled_n == plan.predecessor
    assert host.observe_policy() == plan.pending
    assert loaded.calls and all(opt is True for _gen, opt in loaded.calls)
    assert owner.calls >= 5


def test_no_reconciliation_authority_means_no_seal(monkeypatch, native_family_modules):
    host, _, profile, _loaded, _, _ = _case(monkeypatch, native_family_modules)
    host._f35 = object()
    with pytest.raises(NativeManagerUnproved, match="owner absent"):
        host.bind_retained_reconciled_normal_profile(profile)
    assert host._normal_profile is None
    assert host._retained_reconciled_n is None


@pytest.mark.parametrize("drift", ["loaded_gen", "normal_receipt", "ready_receipt", "wrong_p_source"])
def test_wrong_source_or_receipt_refused_before_rebind(monkeypatch, native_family_modules, drift):
    host, owner, profile, _, _, generation = _case(monkeypatch, native_family_modules)
    if drift == "loaded_gen":
        owner.proof = replace(owner.proof, live_generation=replace(generation, pid=9999))
    if drift == "normal_receipt":
        owner.proof = replace(owner.proof, normal_receipt_sha256="c" * 64)
    if drift == "ready_receipt":
        owner.proof = replace(owner.proof, ready_receipt_sha256="d" * 64)
    if drift == "wrong_p_source":
        host._f35 = object()
    with pytest.raises(NativeManagerUnproved):
        host.bind_retained_reconciled_normal_profile(profile)
    assert host._normal_profile is None
    assert host._retained_reconciled_n is None


def test_original_reconciled_owner_drift_after_bind_revokes_readback(
    monkeypatch, native_family_modules,
):
    host, owner, profile, _, _, _ = _case(monkeypatch, native_family_modules)
    host.bind_retained_reconciled_normal_profile(profile)
    owner.drift = True
    with pytest.raises(NativeManagerUnproved, match="P-pending Normal profile unproved"):
        host.observe()
    assert host._normal_profile_sealed is False


def test_exact_old_ready_only_preparation_remains_denied_after_rebind(
    monkeypatch, native_family_modules,
):
    host, _, profile, _, _, _ = _case(monkeypatch, native_family_modules)
    host.bind_retained_reconciled_normal_profile(profile)
    with pytest.raises(NativeManagerUnproved):
        host.bind_prepared_normal_profile(profile)
