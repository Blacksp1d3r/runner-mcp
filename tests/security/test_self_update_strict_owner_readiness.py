"""#341: strict owner callbacks must not falsely advertise update readiness.

All owner callables and readings below are synthetic and never execute; no
authenticated original machine manager, systemd restart, pip or F35 effect.
"""
from __future__ import annotations

import pathlib
import threading
import types
import unittest
from unittest import mock

from runner_mcp.self_update import SelfUpdateError, SelfUpdateManager

BASELINE = "a" * 40
OTHER = "b" * 40


class StrictOwnerReadinessTest(unittest.TestCase):
    def setUp(self) -> None:
        # Pure status fixture with every unrelated precondition favorable.
        # Neither SelfUpdateManager.__init__ nor any host/source is touched.
        manager = object.__new__(SelfUpdateManager)
        manager.config_dir = pathlib.Path("/unused")
        manager._lock = threading.RLock()
        manager._jobs = {}
        manager._retain_activation_baseline = True
        manager._require_authenticated_candidate_admission = True
        manager._server_activation_scheduler = lambda: None
        manager._original_target_approval_reader = lambda: None
        manager._original_a7_committed_reader = lambda: None
        manager._package_installer = types.SimpleNamespace(
            commit_finalization_pending=lambda: False,
        )
        self.manager = manager

    def _status(
        self,
        *,
        installed_commit: str | None = BASELINE,
        active_revision: str | None = BASELINE,
        provider_present: bool = True,
        strict: bool = True,
        source_aligned: bool = True,
    ) -> dict[str, object]:
        manager = self.manager
        manager._require_authenticated_candidate_admission = strict
        manager._active_revision_provider = (
            (lambda: active_revision) if provider_present else None
        )
        with (
            mock.patch("runner_mcp.self_update.version", return_value="0.1.241"),
            mock.patch("runner_mcp.self_update.restart_pending_count", return_value=0),
            mock.patch.object(SelfUpdateManager, "_installed_commit", return_value=installed_commit),
            mock.patch.object(SelfUpdateManager, "_pending_install_transaction", return_value=None),
            mock.patch.object(SelfUpdateManager, "_source_baseline_status", return_value=(
                installed_commit if source_aligned else OTHER,
                source_aligned,
            )),
            mock.patch.object(SelfUpdateManager, "_project_config", return_value=object()),
            mock.patch.object(SelfUpdateManager, "_restart_preflight", return_value=(
                True, True, "systemd-user",
            )),
            mock.patch.object(SelfUpdateManager, "_required_profiles_available", return_value=True),
        ):
            return manager.runtime_status()

    def test_strict_real_owner_generation_is_necessary_for_ready(self) -> None:
        for missing in (
            {"installed_commit": None},
            {"active_revision": None},
            {"active_revision": OTHER},
            {"provider_present": False},
            {"source_aligned": False},
        ):
            with self.subTest(missing=missing):
                state = self._status(**missing)
                self.assertIs(state["self_update_ready"], False)
                self.assertIs(state["candidate_owner_admission_required"], True)
                self.assertIs(
                    state["original_target_owner_reader_registered"], True
                )
                self.assertIs(
                    state["original_a7_committed_reader_registered"], True
                )

    def test_strict_pins_and_callbacks_are_necessary_not_authority(self) -> None:
        # Synthetic positive only checks status predicate composition;
        # it is NOT live owner authentication or an update permit.
        state = self._status()
        self.assertIs(state["self_update_ready"], True)
        self.assertIs(state["runtime_activation_aligned"], True)

    def test_strict_owner_incomplete_denied_even_with_active_build(self) -> None:
        self.manager._original_a7_committed_reader = None
        self.assertIs(self._status()["self_update_ready"], False)

    def test_strict_start_denies_missing_active_verifier_before_enqueue(self) -> None:
        # Even a direct start() call must fail, not merely report unready.
        # All unrelated local checks are patched; no process or job is created.
        manager = self.manager
        manager._active_revision_provider = None
        manager.safety = types.SimpleNamespace(
            assert_project_action_allowed=lambda *_args, **_kw: None
        )
        with (
            mock.patch.object(SelfUpdateManager, "_project_config", return_value=(
                types.SimpleNamespace(environment="test")
            )),
            mock.patch.object(SelfUpdateManager, "_required_profiles_available", return_value=True),
            mock.patch.object(SelfUpdateManager, "_restart_ready", return_value=True),
            mock.patch.object(SelfUpdateManager, "_pending_install_transaction", return_value=None),
            self.assertRaisesRegex(SelfUpdateError, "owner admission unavailable"),
        ):
            manager.start(BASELINE)
        self.assertEqual(manager._jobs, {})

    def test_legacy_non_strict_status_behavior_unchanged(self) -> None:
        # Preserve non-production historical constructor behavior only.
        state = self._status(
            installed_commit=None, provider_present=False, strict=False
        )
        self.assertIs(state["self_update_ready"], True)
        self.assertIs(state["candidate_owner_admission_required"], False)


if __name__ == "__main__":
    unittest.main()
