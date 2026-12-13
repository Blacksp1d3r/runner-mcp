"""#341: post-bootstrap reconciliation and exact owner-pinned FOLLOW-UP (no host effects).

All owner evidence in this file is synthetic. A successful unit test NEVER
authenticates the original service, issues F35, starts an update or proves A7.
"""
from __future__ import annotations

import hashlib
import pathlib
import tempfile
import threading
import types
import unittest
from contextlib import nullcontext
from unittest import mock

from runner_mcp.active_build_provenance import QualifiedActiveBuild
from runner_mcp.self_update import SelfUpdateError, SelfUpdateManager
from runner_mcp.self_update_candidate_admission import OriginalTargetApproval
from runner_mcp.self_update_install import PackageInstallError, SelfUpdatePackageInstaller
from runner_mcp.server import _register_original_owner_baseline_reconciler

BASE = "5a0bbf7a2784b60cd6acaee377d709c3bfb85169"
NEXT = "c799dc63afe2a5a662d1b5fbbf2b1547b3e960e6"
FOREIGN = "f" * 40
WHEEL = "a" * 64
JOB = "b" * 32


def qualified(*, commit: str = BASE, digest: str = WHEEL) -> QualifiedActiveBuild:
    return QualifiedActiveBuild(
        source_revision=commit,
        artifact_digest=digest,
        build_version="0.1.241",
        serving_epoch="c" * 32,
        selected_loaded_code_sha256="d" * 64,
    )


class PostBootstrapOwnerReconciliationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = pathlib.Path(self.temp.name)
        manager = object.__new__(SelfUpdateManager)
        manager.config_dir = self.root
        manager._lock = threading.RLock()
        manager._jobs = {}
        manager._active_revision_provider = lambda: BASE
        manager._original_serving_build_provider = lambda: qualified()
        manager._package_installer = types.SimpleNamespace(
            commit_finalization_pending=lambda: False
        )
        manager._pending_install_transaction = lambda: None
        manager.tests = types.SimpleNamespace(
            project_source_guard=lambda _name: nullcontext()
        )
        manager._project_config = lambda: types.SimpleNamespace(root=self.root)
        manager._installed_commit = mock.Mock(return_value=None)
        manager._compatibility_record = mock.Mock(return_value=None)
        manager._write_compatibility_record = mock.Mock()
        manager._record_installed_commit = mock.Mock()
        def original_a7_pair_adopt(
            commit: str, _digest: str, contract: dict[str, object],
        ) -> bool:
            manager._installed_commit.return_value = commit
            manager._compatibility_record.return_value = contract
            return True
        manager._original_baseline_metadata_adopter = mock.Mock(
            side_effect=original_a7_pair_adopt,
        )
        self.checkout = {"commit": FOREIGN}
        def sync(_name: str, commit: str) -> None:
            self.checkout["commit"] = commit
        manager.source = types.SimpleNamespace(
            sync_project_main_commit=mock.Mock(side_effect=sync),
            sync_project_main_tip=mock.Mock(),
        )
        self.manager = manager

    def _invoke(self) -> dict[str, str]:
        with (
            mock.patch("runner_mcp.self_update.version", return_value="0.1.241"),
            mock.patch(
                "runner_mcp.self_update.clean_head",
                side_effect=lambda _root: {"commit": self.checkout["commit"], "clean": True},
            ),
            mock.patch(
                "runner_mcp.self_update._source_package_version", return_value="0.1.241",
            ),
            mock.patch(
                "runner_mcp.self_update._compatibility_contract",
                return_value={"schema": 1, "requirements": []},
            ),
            mock.patch("runner_mcp.self_update.restart_pending_count", return_value=0),
        ):
            return self.manager.reconcile_original_serving_baseline()

    def test_owner_verified_current_release_reconciles_old_checkout_without_install(self) -> None:
        result = self._invoke()
        self.assertEqual(result["state"], "original_serving_baseline_reconciled")
        self.assertEqual(result["commit"], BASE)
        self.assertEqual(result["wheel_sha256"], WHEEL)
        self.manager.source.sync_project_main_commit.assert_called_once_with("runner-mcp", BASE)
        self.manager._original_baseline_metadata_adopter.assert_called_once_with(
            BASE, WHEEL, {"schema": 1, "requirements": []},
        )
        self.manager._record_installed_commit.assert_not_called()
        self.manager._write_compatibility_record.assert_not_called()

    def test_already_aligned_is_idempotent_without_reinstall(self) -> None:
        self.checkout["commit"] = BASE
        self.manager._installed_commit.return_value = BASE
        self.manager._compatibility_record.return_value = {
            "schema": 1, "requirements": [],
        }
        self.assertEqual(self._invoke()["commit"], BASE)
        self.manager.source.sync_project_main_commit.assert_not_called()
        self.manager._record_installed_commit.assert_not_called()
        self.manager._write_compatibility_record.assert_not_called()
        self.manager._original_baseline_metadata_adopter.assert_not_called()

    def test_missing_original_owner_denies_before_source_mutation(self) -> None:
        self.manager._original_serving_build_provider = None
        with self.assertRaises(SelfUpdateError):
            self._invoke()
        self.manager.source.sync_project_main_commit.assert_not_called()
        self.manager._record_installed_commit.assert_not_called()

    def test_old_marker_requires_original_a7_pair_custody_before_effect(self) -> None:
        self.manager._installed_commit.return_value = FOREIGN
        self.manager._original_baseline_metadata_adopter = None
        with self.assertRaisesRegex(SelfUpdateError, "A7 paired"):
            self._invoke()
        self.manager.source.sync_project_main_commit.assert_not_called()
        self.manager._record_installed_commit.assert_not_called()

    def test_original_owner_generation_revoked_after_checkout_fails_closed(self) -> None:
        self.manager._original_serving_build_provider = mock.Mock(
            side_effect=[qualified(), qualified(commit=FOREIGN)],
        )
        with self.assertRaisesRegex(SelfUpdateError, "changed|not independently proven"):
            self._invoke()
        self.manager._record_installed_commit.assert_not_called()
        self.manager._original_baseline_metadata_adopter.assert_not_called()

    def test_pending_install_transaction_preserves_preexisting_recovery(self) -> None:
        self.manager._pending_install_transaction = lambda: {"job_id": JOB}
        with self.assertRaisesRegex(SelfUpdateError, "pending work"):
            self._invoke()
        self.manager.source.sync_project_main_commit.assert_not_called()

    def test_a7_pair_denied_does_not_use_individual_metadata_writers(self) -> None:
        self.manager._original_baseline_metadata_adopter = mock.Mock(return_value=False)
        with self.assertRaisesRegex(SelfUpdateError, "custody denied"):
            self._invoke()
        self.manager._record_installed_commit.assert_not_called()
        self.manager._write_compatibility_record.assert_not_called()

    def test_a7_pair_success_without_independent_readback_denied(self) -> None:
        self.manager._original_baseline_metadata_adopter = mock.Mock(return_value=True)
        with self.assertRaisesRegex(SelfUpdateError, "readback mismatch"):
            self._invoke()
        self.manager._record_installed_commit.assert_not_called()
        self.manager._write_compatibility_record.assert_not_called()

    def test_mismatched_trusted_version_is_not_a_release(self) -> None:
        self.manager._original_serving_build_provider = lambda: QualifiedActiveBuild(
            source_revision=BASE, artifact_digest=WHEEL,
            build_version="0.1.232", serving_epoch="c" * 32,
            selected_loaded_code_sha256="d" * 64,
        )
        with self.assertRaisesRegex(SelfUpdateError, "not independently proven"):
            self._invoke()
        self.manager.source.sync_project_main_commit.assert_not_called()


class PinnedOwnerCandidateTests(unittest.TestCase):
    def setUp(self) -> None:
        self.manager = object.__new__(SelfUpdateManager)
        self.manager._require_authenticated_candidate_admission = True
        self.approved = OriginalTargetApproval(
            job_id=JOB, target_commit=NEXT,
            wheel_sha256="e" * 64, record_sha256="f" * 64,
            owner_epoch="original-epoch-1",
        )
        self.manager._original_target_approval_reader = lambda: self.approved
        self.manager.source = types.SimpleNamespace(
            sync_project_main_commit=mock.Mock(),
            sync_project_main_tip=mock.Mock(),
        )

    def test_genuine_owner_pinned_candidate_not_required_to_be_main_tip(self) -> None:
        approval = self.manager._current_original_target_approval(JOB, NEXT)
        self.manager._sync_original_approved_source(JOB, NEXT, approval=approval)
        self.manager.source.sync_project_main_commit.assert_called_once_with(
            "runner-mcp", NEXT,
        )
        self.manager.source.sync_project_main_tip.assert_not_called()

    def test_revoked_epoch_blocks_source_effect(self) -> None:
        prior = self.approved
        self.approved = OriginalTargetApproval(
            job_id=JOB, target_commit=NEXT,
            wheel_sha256="e" * 64, record_sha256="f" * 64,
            owner_epoch="other-epoch",
        )
        with self.assertRaisesRegex(SelfUpdateError, "mismatch"):
            self.manager._sync_original_approved_source(JOB, NEXT, approval=prior)
        self.manager.source.sync_project_main_commit.assert_not_called()

    def test_wrong_job_or_target_denied(self) -> None:
        for job, commit in (("a" * 32, NEXT), (JOB, BASE)):
            with self.subTest(job=job, commit=commit), self.assertRaises(SelfUpdateError):
                self.manager._current_original_target_approval(job, commit)

    def test_missing_owner_denied_before_source_effect(self) -> None:
        self.manager._original_target_approval_reader = None
        with self.assertRaises(SelfUpdateError):
            self.manager._sync_original_approved_source(
                JOB, NEXT, approval=self.approved,
            )
        self.manager.source.sync_project_main_commit.assert_not_called()

    def test_legacy_without_owner_retains_exact_main_tip(self) -> None:
        self.manager._require_authenticated_candidate_admission = False
        self.manager._sync_original_approved_source(JOB, NEXT, approval=None)
        self.manager.source.sync_project_main_tip.assert_called_once_with(
            "runner-mcp", NEXT,
        )
        self.manager.source.sync_project_main_commit.assert_not_called()


class ExactOriginalWheelStagingTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = pathlib.Path(self.temp.name)
        self.wheel = root / "aifordable_runner_mcp-0.1.241-py3-none-any.whl"
        self.wheel.write_bytes(b"synthetic-original-wheel-bytes-not-a-real-wheel")
        self.wheel.chmod(0o600)
        self.digest = hashlib.sha256(self.wheel.read_bytes()).hexdigest()
        self.installer = object.__new__(SelfUpdatePackageInstaller)
        self.installer.artifacts_root = root / "artifacts"
        self.installer.artifacts_root.mkdir(mode=0o700)

    def test_exact_owner_wheel_copied_without_rebuilding_or_installing(self) -> None:
        wheel = self.installer.stage_original_installed_baseline(
            wheel=self.wheel, owner_digest=self.digest, job_id=JOB,
        )
        self.assertEqual(wheel.read_bytes(), self.wheel.read_bytes())
        self.assertEqual(
            self.installer.staged_wheel_sha256(job_id=JOB, label="baseline"),
            self.digest,
        )

    def test_wrong_owner_digest_denied_without_staging(self) -> None:
        with self.assertRaisesRegex(PackageInstallError, "digest mismatch"):
            self.installer.stage_original_installed_baseline(
                wheel=self.wheel, owner_digest="0" * 64, job_id=JOB,
            )
        self.assertFalse((self.installer.artifacts_root / JOB).exists())

    def test_symlink_source_denied(self) -> None:
        link = self.wheel.with_name("linked-wheel.whl")
        link.symlink_to(self.wheel)
        with self.assertRaises(PackageInstallError):
            self.installer.stage_original_installed_baseline(
                wheel=link, owner_digest=self.digest, job_id=JOB,
            )

    def test_stage_cannot_replace_existing_recovery_wheel(self) -> None:
        self.installer.stage_original_installed_baseline(
            wheel=self.wheel, owner_digest=self.digest, job_id=JOB,
        )
        with self.assertRaises((PackageInstallError, FileExistsError)):
            self.installer.stage_original_installed_baseline(
                wheel=self.wheel, owner_digest=self.digest, job_id=JOB,
            )


class OriginalPreactivationMetadataPairTests(unittest.TestCase):
    """The protected original two-file transition is AFTER a loaded target."""

    def setUp(self) -> None:
        manager = object.__new__(SelfUpdateManager)
        manager._require_authenticated_candidate_admission = True
        manager._retain_activation_baseline = True
        manager._original_baseline_metadata_adopter = mock.Mock(return_value=True)
        self.old_contract = {"schema": 1, "dependency": "old"}
        self.new_contract = {"schema": 1, "dependency": "new"}
        self.transaction = {
            "job_id": JOB,
            "target_commit": NEXT,
            "baseline_commit": BASE,
            "rollback_capable": True,
        }
        manager._pending_install_transaction = mock.Mock(
            side_effect=lambda: dict(self.transaction),
        )
        manager._installed_commit = mock.Mock(return_value=BASE)
        manager._compatibility_record = mock.Mock(return_value=self.old_contract)
        manager._record_installed_commit = mock.Mock()
        manager._write_compatibility_record = mock.Mock()
        self.manager = manager

    def _invoke(self) -> None:
        self.manager._persist_or_defer_target_metadata(
            job_id=JOB,
            target_commit=NEXT,
            baseline_commit=BASE,
            baseline_contract=self.old_contract,
            target_contract=self.new_contract,
        )

    def test_owner_preserves_both_old_records_until_actual_activation(self) -> None:
        self._invoke()
        self.manager._record_installed_commit.assert_not_called()
        self.manager._write_compatibility_record.assert_not_called()
        self.manager._original_baseline_metadata_adopter.assert_not_called()

    def test_wrong_transaction_ownership_or_baseline_refuses_all_writes(self) -> None:
        for field, altered in (
            ("job_id", "a" * 32),
            ("target_commit", FOREIGN),
            ("baseline_commit", FOREIGN),
            ("rollback_capable", False),
        ):
            with self.subTest(field=field):
                self.transaction[field] = altered
                with self.assertRaisesRegex(SelfUpdateError, "custody"):
                    self._invoke()
                self.transaction[field] = {
                    "job_id": JOB,
                    "target_commit": NEXT,
                    "baseline_commit": BASE,
                    "rollback_capable": True,
                }[field]
        self.manager._record_installed_commit.assert_not_called()
        self.manager._write_compatibility_record.assert_not_called()

    def test_missing_a7_owner_or_original_metadata_denies_activation_pair(self) -> None:
        self.manager._original_baseline_metadata_adopter = None
        with self.assertRaisesRegex(SelfUpdateError, "custody"):
            self._invoke()
        self.manager._original_baseline_metadata_adopter = mock.Mock(return_value=True)
        self.manager._installed_commit.return_value = None
        with self.assertRaisesRegex(SelfUpdateError, "custody"):
            self._invoke()
        self.manager._installed_commit.return_value = BASE
        self.manager._compatibility_record.return_value = None
        with self.assertRaisesRegex(SelfUpdateError, "custody"):
            self._invoke()
        self.manager._record_installed_commit.assert_not_called()
        self.manager._write_compatibility_record.assert_not_called()

    def test_legacy_non_owner_recording_behavior_not_silently_removed(self) -> None:
        self.manager._require_authenticated_candidate_admission = False
        self._invoke()
        self.manager._record_installed_commit.assert_called_once_with(NEXT)
        self.manager._write_compatibility_record.assert_called_once_with(
            self.new_contract,
        )


class CurrentBaselinePreinstallGuardTests(unittest.TestCase):
    def setUp(self) -> None:
        manager = object.__new__(SelfUpdateManager)
        manager._require_authenticated_candidate_admission = True
        manager._active_revision_provider = lambda: BASE
        manager._original_serving_build_provider = lambda: qualified()
        manager._package_installer = types.SimpleNamespace(
            staged_wheel_sha256=lambda **_kw: WHEEL,
        )
        self.manager = manager

    def _check(self, *, commit: str = BASE, digest: str = WHEEL) -> None:
        with mock.patch("runner_mcp.self_update.version", return_value="0.1.241"):
            self.manager._revalidate_original_staged_baseline(
                job_id=JOB, baseline_commit=commit,
                baseline_wheel_sha256=digest,
            )

    def test_exact_current_serving_and_staged_wheel_pass(self) -> None:
        self._check()

    def test_original_current_serving_generation_changed_denied(self) -> None:
        self.manager._original_serving_build_provider = lambda: qualified(commit=FOREIGN)
        with self.assertRaises(SelfUpdateError):
            self._check()

    def test_baseline_stage_digest_changed_denied(self) -> None:
        self.manager._package_installer.staged_wheel_sha256 = lambda **_kw: "0" * 64
        with self.assertRaisesRegex(SelfUpdateError, "changed"):
            self._check()

    def test_wrong_original_baseline_commit_denied(self) -> None:
        with self.assertRaisesRegex(SelfUpdateError, "changed"):
            self._check(commit=FOREIGN)

    def test_absent_baseline_recovery_never_passes_strict_owner(self) -> None:
        with self.assertRaisesRegex(SelfUpdateError, "unqualified"):
            self.manager._revalidate_original_staged_baseline(
                job_id=JOB, baseline_commit=None,
                baseline_wheel_sha256=None,
            )


class OriginalPrivateRegistrarTests(unittest.TestCase):
    def test_registers_without_invoking_private_baseline_or_issuer(self) -> None:
        calls: list[object] = []
        def registrar(callback: object) -> bool:
            calls.append(callback)
            return True
        manager = types.SimpleNamespace(
            reconcile_original_serving_baseline=mock.Mock(),
        )
        _register_original_owner_baseline_reconciler(
            registrar=registrar, manager=manager,
            build_provider=lambda: qualified(),
        )
        self.assertEqual(len(calls), 1)
        manager.reconcile_original_serving_baseline.assert_not_called()

    def test_missing_independent_build_provider_denied(self) -> None:
        with self.assertRaisesRegex(TypeError, "incomplete"):
            _register_original_owner_baseline_reconciler(
                registrar=lambda _cb: True,
                manager=types.SimpleNamespace(reconcile_original_serving_baseline=dict),
                build_provider=None,
            )


if __name__ == "__main__":
    unittest.main()
