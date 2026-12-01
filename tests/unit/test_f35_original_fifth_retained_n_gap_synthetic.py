# KOP | Eigenaar: Blacksp1d3r | Project: runner-mcp | Programma: F35/#341 | Aangemaakt in versie: 0.1.230 | Datum: 2026-12-01 | Doel: bewijs alleen-lezen historische Native Normal-on-disk host-rebind blokkade.
"""Disposable negative proof: 0.1.230 cannot seal a *retained* Normal P host.

Uses existing source fixtures with simulated AF227 Native and systemd, NOT
actual original owner or a proposal to bypass real phase authorization.
"""
from __future__ import annotations

import pytest

from runner_mcp.f35_af227_native_fixedhost import (
    AF227OwnerFixedHost,
    NativeManagerUnproved,
)
from tests.unit.test_f35_af227_native_fixedhost import (
    _sealed_normal_d1_lab_contract,
)
from tests.unit.test_f35_af227_native_fixedhost import (
    native_family_modules as original_native_family_fixture,
)


@pytest.fixture
def native_family_modules(monkeypatch):
    return original_native_family_fixture.__wrapped__(monkeypatch)


def test_original_fifth_normal_disk_host_rebind_is_not_available_in_0230(
    monkeypatch, native_family_modules,
):
    alive, _loaded, _manager, _gen = _sealed_normal_d1_lab_contract(
        monkeypatch, native_family_modules,
    )
    assert alive._normal_profile_sealed is True
    assert alive.observe().need_daemon_reload is True
    # Simulate the real incident's former in-memory Fabric/host disappearance:
    # Native Normal is already disk-published; the same D1 loaded Ready process
    # is still alive, but the new host did not see the P-preparation phase.
    retained = AF227OwnerFixedHost(
        binding=alive._binding,
        manager=alive._manager,
        files=alive._files,
        custody=alive._custody,
        loaded=alive._loaded,
        normal_profile=alive._normal_profile,
        authority=alive._f35,
    )
    assert retained._normal_profile == alive._normal_profile
    assert retained._normal_profile_sealed is False
    with pytest.raises(NativeManagerUnproved, match="P-pending Normal profile unproved"):
        retained.observe()
    # Replaying P preparation is also refused; the disk is no longer Ready,
    # and retrying Native P or manually reloading systemd is not an option.
    with pytest.raises(NativeManagerUnproved):
        retained.bind_prepared_normal_profile(alive._normal_profile)
