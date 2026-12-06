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

from runner_mcp.self_update import SelfUpdateError, SelfUpdateJobState, SelfUpdateManager
from runner_mcp.self_update_activation import (
    OriginalOwnerActivationAdapter,
    OriginalOwnerHandoffDenied,
)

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


    def test_strict_original_service_handoff_binds_exact_job_and_commit(self) -> None:
        """Only the old injected owner receives the real same-job activation.

        A synthetic in-process fixture is NOT evidence that the actual
        original service manager, epoch, F35 fence or A7 has been approved.
        """
        job_id = "1" * 32
        target_commit = "2" * 40
        owner = mock.Mock()
        self.manager._server_activation_scheduler = owner
        self.manager._restart_delay_seconds = 1.0
        self.manager._jobs[job_id] = types.SimpleNamespace(
            commit=target_commit, state=SelfUpdateJobState.COMPLETED
        )
        transaction = {
            "job_id": job_id,
            "target_commit": target_commit,
            "rollback_capable": True,
        }

        class InlineThread:
            def __init__(self, *, target, **_kwargs):
                self.target = target

            def start(self):
                self.target()

        with (
            mock.patch("runner_mcp.self_update.threading.Thread",
                       side_effect=InlineThread),
            mock.patch("runner_mcp.self_update.time.sleep"),
            mock.patch("runner_mcp.self_update.restart_marker_commit",
                       return_value=target_commit),
            mock.patch.object(self.manager, "_pending_install_transaction",
                              return_value=transaction) as read,
        ):
            self.manager._schedule_server_restart(
                job_id=job_id, target_commit=target_commit
            )
        owner.assert_called_once_with(job_id, target_commit)
        read.assert_called_once_with()

    def test_strict_handoff_never_dispatches_wrong_marker_or_transaction(self) -> None:
        job_id = "1" * 32
        target = "2" * 40
        owner = mock.Mock()
        self.manager._server_activation_scheduler = owner
        self.manager._restart_delay_seconds = 1.0
        self.manager._jobs[job_id] = types.SimpleNamespace(
            commit=target, state=SelfUpdateJobState.COMPLETED
        )

        class InlineThread:
            def __init__(self, *, target, **_kwargs):
                self.target = target

            def start(self):
                self.target()

        cases = (
            ("other-marker", "3" * 40, {
                "job_id": job_id, "target_commit": target,
                "rollback_capable": True,
            }),
            ("other-job", target, {
                "job_id": "4" * 32, "target_commit": target,
                "rollback_capable": True,
            }),
            ("other-target", target, {
                "job_id": job_id, "target_commit": "5" * 40,
                "rollback_capable": True,
            }),
            ("no-rollback", target, {
                "job_id": job_id, "target_commit": target,
                "rollback_capable": False,
            }),
            ("missing-transaction", target, None),
        )
        for name, marker, transaction in cases:
            with self.subTest(name=name):
                with (
                    mock.patch("runner_mcp.self_update.threading.Thread",
                               side_effect=InlineThread),
                    mock.patch("runner_mcp.self_update.time.sleep"),
                    mock.patch("runner_mcp.self_update.restart_marker_commit",
                               return_value=marker),
                    mock.patch.object(self.manager, "_pending_install_transaction",
                                      return_value=transaction),
                ):
                    self.manager._schedule_server_restart(
                        job_id=job_id, target_commit=target
                    )
                owner.assert_not_called()

    def test_original_owner_miswired_callback_keeps_a7_recovery(self) -> None:
        job_id = "1" * 32
        target = "2" * 40
        owner = mock.Mock(side_effect=TypeError("synthetic miswired original owner"))
        self.manager._server_activation_scheduler = owner
        self.manager._restart_delay_seconds = 1.0
        self.manager._jobs[job_id] = types.SimpleNamespace(
            commit=target, state=SelfUpdateJobState.COMPLETED
        )

        class InlineThread:
            def __init__(self, *, target, **_kwargs):
                self.target = target

            def start(self):
                self.target()

        with (
            mock.patch("runner_mcp.self_update.threading.Thread",
                       side_effect=InlineThread),
            mock.patch("runner_mcp.self_update.time.sleep"),
            mock.patch("runner_mcp.self_update.restart_marker_commit",
                       return_value=target) as marker,
            mock.patch.object(self.manager, "_pending_install_transaction",
                              return_value={
                                  "job_id": job_id,
                                  "target_commit": target,
                                  "rollback_capable": True,
                              }) as transaction,
        ):
            self.manager._schedule_server_restart(
                job_id=job_id, target_commit=target
            )
        owner.assert_called_once_with(job_id, target)
        marker.assert_called_once_with(self.manager.config_dir, "server")
        transaction.assert_called_once_with()
        # Not a real service restart; no installed baseline or original A7
        # transaction is cleared by this source-only callback failure.

    def test_strict_handoff_denies_missing_or_noncompleted_job_before_thread(self) -> None:
        owner = mock.Mock()
        self.manager._server_activation_scheduler = owner
        job_id = "1" * 32
        target = "2" * 40
        self.manager._jobs[job_id] = types.SimpleNamespace(
            commit=target, state=SelfUpdateJobState.FAILED
        )
        for kw in (
            {},
            {"job_id": "bad", "target_commit": target},
            {"job_id": job_id, "target_commit": "bad"},
            {"job_id": job_id, "target_commit": target},
        ):
            with self.subTest(kw=kw):
                with (
                    mock.patch("runner_mcp.self_update.threading.Thread") as thread,
                    self.assertRaisesRegex(SelfUpdateError, "activation job"),
                ):
                    self.manager._schedule_server_restart(**kw)
                thread.assert_not_called()
        owner.assert_not_called()

    def test_strict_handoff_rechecks_job_at_effect_boundary(self) -> None:
        job_id = "1" * 32
        target = "2" * 40
        owner = mock.Mock()
        self.manager._server_activation_scheduler = owner
        self.manager._restart_delay_seconds = 1.0
        job = types.SimpleNamespace(
            commit=target, state=SelfUpdateJobState.COMPLETED
        )
        self.manager._jobs[job_id] = job

        class InlineThread:
            def __init__(self, *, target, **_kwargs):
                self.target = target

            def start(self):
                job.state = SelfUpdateJobState.FAILED
                self.target()

        with (
            mock.patch("runner_mcp.self_update.threading.Thread",
                       side_effect=InlineThread),
            mock.patch("runner_mcp.self_update.time.sleep"),
            mock.patch("runner_mcp.self_update.restart_marker_commit",
                       return_value=target),
            mock.patch.object(self.manager, "_pending_install_transaction",
                              return_value={
                                  "job_id": job_id,
                                  "target_commit": target,
                                  "rollback_capable": True,
                              }),
        ):
            self.manager._schedule_server_restart(
                job_id=job_id, target_commit=target
            )
        owner.assert_not_called()

    def test_legacy_non_strict_status_behavior_unchanged(self) -> None:
        # Preserve non-production historical constructor behavior only.
        state = self._status(
            installed_commit=None, provider_present=False, strict=False
        )
        self.assertIs(state["self_update_ready"], True)
        self.assertIs(state["candidate_owner_admission_required"], False)



class OriginalOwnerActivationAdapterTest(unittest.TestCase):
    """Real source callback compatibility, synthetic readers, zero native I/O."""

    def setUp(self) -> None:
        self.original_uid = 4242  # synthetic, not a real service principal
        self.original_host = "fixture-owner-host"
        self.job_id = "1" * 32
        self.target = "b" * 40
        self.baseline = "a" * 40
        self.transaction = {
            "job_id": self.job_id,
            "target_commit": self.target,
            "baseline_commit": self.baseline,
            "rollback_capable": True,
            "baseline_wheel_sha256": "c" * 64,
        }
        self.job = {
            "job_id": self.job_id,
            "commit": self.target,
            "state": "completed",
        }
        self.marker = self.target
        self.calls: list[tuple[str, str]] = []
        self.epoch_allowed = True
        self.read_count = 0

    def owner(self, *, change_on_second_read: bool = False):
        def transaction():
            self.read_count += 1
            result = dict(self.transaction)
            if change_on_second_read and self.read_count >= 2:
                result["baseline_commit"] = "d" * 40
            return result

        return OriginalOwnerActivationAdapter(
            expected_owner_uid=self.original_uid,
            expected_owner_hostname=self.original_host,
            read_original_pending_transaction=transaction,
            read_original_completed_job=lambda _job_id: dict(self.job),
            read_original_server_marker=lambda: self.marker,
            revalidate_original_effect_epoch=lambda *_args: self.epoch_allowed,
            submit_original_durable_four_role_handoff=lambda job_id, target: (
                self.calls.append((job_id, target))
                or {"state": "synthetic-handoff-only"}
            ),
        )

    def scope(self):
        return (
            mock.patch(
                "runner_mcp.self_update_activation.os.geteuid",
                return_value=self.original_uid,
            ),
            mock.patch(
                "runner_mcp.self_update_activation.os.uname",
                return_value=types.SimpleNamespace(nodename=self.original_host),
            ),
        )

    def test_existing_first_and_second_signatures_forward_exact_pair(self):
        adapter = self.owner()
        with self.scope()[0], self.scope()[1]:
            self.assertEqual(adapter()["state"], "synthetic-handoff-only")
            self.assertEqual(
                adapter(self.job_id, self.target)["state"], "synthetic-handoff-only"
            )
        self.assertEqual(self.calls, [(self.job_id, self.target)] * 2)

    def test_wrong_host_or_uid_denied_before_reader(self):
        adapter = self.owner()
        with (
            mock.patch(
                "runner_mcp.self_update_activation.os.geteuid", return_value=4243
            ),
            self.assertRaises(OriginalOwnerHandoffDenied),
        ):
            adapter()
        with (
            mock.patch(
                "runner_mcp.self_update_activation.os.geteuid", return_value=self.original_uid
            ),
            mock.patch(
                "runner_mcp.self_update_activation.os.uname",
                return_value=types.SimpleNamespace(nodename="foreign-host"),
            ),
            self.assertRaises(OriginalOwnerHandoffDenied),
        ):
            adapter()
        self.assertEqual(self.read_count, 0)
        self.assertEqual(self.calls, [])

    def test_original_principal_pins_are_explicit_and_fail_closed(self):
        for uid, host in (
            (None, self.original_host),
            (True, self.original_host),
            (0, self.original_host),
            (self.original_uid, None),
            (self.original_uid, ""),
            (self.original_uid, "bad hostname"),
            (self.original_uid, "bad.example"),
        ):
            with (
                self.subTest(uid=uid, host=host),
                self.assertRaises(OriginalOwnerHandoffDenied),
            ):
                OriginalOwnerActivationAdapter(
                        expected_owner_uid=uid,
                        expected_owner_hostname=host,
                        read_original_pending_transaction=lambda: None,
                        read_original_completed_job=lambda _id: None,
                        read_original_server_marker=lambda: None,
                        revalidate_original_effect_epoch=lambda *_a: True,
                        submit_original_durable_four_role_handoff=lambda *_a: None,
                )
        self.assertEqual(self.read_count, 0)
        self.assertEqual(self.calls, [])

    def test_invalid_five_port_constructor_denies(self):
        with self.assertRaises(OriginalOwnerHandoffDenied):
            OriginalOwnerActivationAdapter(
                expected_owner_uid=self.original_uid,
                expected_owner_hostname=self.original_host,
                read_original_pending_transaction=lambda: None,
                read_original_completed_job=lambda _id: None,
                read_original_server_marker=lambda: None,
                revalidate_original_effect_epoch=lambda *_a: True,
                submit_original_durable_four_role_handoff=None,
            )

    def test_mismatches_and_missing_live_epoch_denied(self):
        def exercise(modifier, label):
            self.setUp()
            modifier()
            adapter = self.owner()
            with (
                self.scope()[0],
                self.scope()[1],
                self.subTest(case=label),
                self.assertRaises(OriginalOwnerHandoffDenied),
            ):
                adapter()
            self.assertEqual(self.calls, [])

        exercise(
            lambda: self.transaction.update(rollback_capable=False),
            "rollback unavailable",
        )
        exercise(
            lambda: self.transaction.update(baseline_commit=None),
            "baseline unavailable",
        )
        exercise(
            lambda: self.transaction.update(baseline_wheel_sha256="bad"),
            "recovery wheel digest",
        )
        exercise(lambda: self.job.update(state="failed"), "unfinished job")
        exercise(lambda: setattr(self, "marker", "d" * 40), "wrong marker")
        exercise(lambda: setattr(self, "epoch_allowed", False), "epoch denied")

    def test_wrong_pinned_argument_or_arity_denied(self):
        adapter = self.owner()
        with self.scope()[0], self.scope()[1]:
            for args in (
                ("f" * 32, self.target),
                (self.job_id, "f" * 40),
                (self.job_id,),
                ("bad", self.target),
            ):
                with self.subTest(args=args), self.assertRaises(
                    OriginalOwnerHandoffDenied
                ):
                    adapter(*args)
        self.assertEqual(self.calls, [])

    def test_second_custody_read_drift_blocks_handoff(self):
        adapter = self.owner(change_on_second_read=True)
        with (
            self.scope()[0],
            self.scope()[1],
            self.assertRaises(OriginalOwnerHandoffDenied),
        ):
            adapter(self.job_id, self.target)
        self.assertEqual(self.read_count, 2)
        self.assertEqual(self.calls, [])

if __name__ == "__main__":
    unittest.main()
