"""#341: real kernel memfd, original existing transaction-lock crash tests.

No production service, network, third-party installation, credentials or SQL.
Test-supplied owner receipts are SYNTHETIC, never physical authorization.
"""
from __future__ import annotations

import base64
import csv
import hashlib
import io
import os
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from runner_mcp.self_update_candidate_admission import (
    OriginalTargetApproval,
    TargetAdmissionError,
    sealed_target_wheel,
)
from runner_mcp.self_update_install import (
    OriginalCommittedActivation,
    PackageInstallError,
    SelfUpdatePackageInstaller,
)

JOB = "a" * 32
TARGET = "b" * 40
BASELINE = "c" * 40
BASELINE_SHA = "d" * 64


def wheel_fixture(root: Path, *, bad_record: bool = False) -> tuple[Path, str]:
    name = "aifordable_runner_mcp-0.1.240-py3-none-any.whl"
    dist = "aifordable_runner_mcp-0.1.240.dist-info"
    files = {
        "runner_mcp/__init__.py": b"__version__='0.1.240'\n",
        f"{dist}/METADATA": (
            b"Metadata-Version: 2.1\nName: aifordable-runner-mcp\nVersion: 0.1.240\n"
        ),
        f"{dist}/WHEEL": (
            b"Wheel-Version: 1.0\nRoot-Is-Purelib: true\nTag: py3-none-any\n"
        ),
    }
    records: list[list[str]] = []
    for path, data in files.items():
        sha = base64.urlsafe_b64encode(hashlib.sha256(data).digest()).rstrip(b"=").decode()
        if bad_record and path.startswith("runner_mcp/"):
            sha = "A" * 43
        records.append([path, "sha256=" + sha, str(len(data))])
    record_path = f"{dist}/RECORD"
    records.append([record_path, "", ""])
    buffer = io.StringIO()
    csv.writer(buffer, lineterminator="\n").writerows(records)
    record = buffer.getvalue().encode()
    file = root / name
    with zipfile.ZipFile(file, "w") as archive:
        for path, data in files.items():
            archive.writestr(path, data)
        archive.writestr(record_path, record)
    file.chmod(0o600)
    return file, hashlib.sha256(record).hexdigest()


def approval(file: Path, record_sha: str) -> OriginalTargetApproval:
    return OriginalTargetApproval(
        job_id=JOB,
        target_commit=TARGET,
        wheel_sha256=hashlib.sha256(file.read_bytes()).hexdigest(),
        record_sha256=record_sha,
        owner_epoch="synthetic-owner-epoch",
    )


def original_commit() -> OriginalCommittedActivation:
    return OriginalCommittedActivation(
        job_id=JOB,
        target_commit=TARGET,
        baseline_commit=BASELINE,
        baseline_wheel_sha256=BASELINE_SHA,
        sql_terminal_digest="1" * 64,
        original_requester_ack_digest="2" * 64,
        remote_a6_digest="3" * 64,
        a7_committed_digest="4" * 64,
        serving_generation_digest="5" * 64,
        owner_epoch="synthetic-owner-epoch",
        f35_plan_digest="a" * 64,
        f35_request_id="f35:api:" + "a" * 32,
        f35_result_digest="b" * 64,
        f35_result_version=2,
        f35_ack_request_id="f35:api:" + "a" * 32,
        f35_ack_result_digest="b" * 64,
        f35_ack_result_version=2,
        f35_post_ack_request_id="f35:api:" + "a" * 32,
        f35_post_ack_result_digest="b" * 64,
        f35_post_ack_result_version=2,
        f35_post_ack_requester_acknowledged=True,
        f35_operation="f35_api_only_mpn_serving",
        f35_requested_by_subject="runner:control",
        f35_requested_by_auth_strength="machine",
        f35_terminal_state="completed",
        f35_result_code="ok",
        f35_post_ack_terminal_state="completed",
        f35_post_ack_result_code="ok",
        sql_terminal_state="TERMINAL",
        requester_ack_state="DURABLE",
        a7_state="COMMITTED",
    )


class SealedTargetRegression(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.stage = self.root / "target"
        self.stage.mkdir(mode=0o700)
        self.file, self.record_sha = wheel_fixture(self.stage)

    def tearDown(self) -> None:
        self.temp.cleanup()

    def _seal(self, proof: OriginalTargetApproval):
        return sealed_target_wheel(
            self.file, job_id=JOB, target_commit=TARGET,
            approval=proof, owner_private_root=self.root,
        )

    def test_exact_pip_child_receives_immutable_original_bytes(self) -> None:
        expected = approval(self.file, self.record_sha)
        with self._seal(expected) as sealed:
            self.assertEqual(sealed.wheel_sha256, expected.wheel_sha256)
            self.assertEqual(sealed.record_sha256, expected.record_sha256)
            # Replace the ORIGINAL build pathname after owner approval. Pip's
            # inherited /proc/self/fd must still read only the approved bytes.
            replacement = self.stage / "replacement.whl"
            replacement.write_bytes(b"attacker swapped original path")
            self.file.unlink()
            replacement.rename(self.file)
            child = subprocess.run(
                [sys.executable, "-B", "-c",
                 (
                     "import hashlib,sys;"
                     "print(hashlib.sha256(open(sys.argv[1],'rb').read()).hexdigest())"
                 ),
                 str(sealed.path)],
                pass_fds=(sealed.fd,), capture_output=True, text=True,
                timeout=15, check=False,
            )
            self.assertEqual(child.returncode, 0, child.stderr)
            self.assertEqual(child.stdout.strip(), expected.wheel_sha256)
        self.assertFalse(sealed.path.exists())

    def test_original_installer_passes_pinned_fd_to_child(self) -> None:
        expected = approval(self.file, self.record_sha)
        calls = []

        def inspector(command, **kwargs):
            calls.append((command, kwargs))
            fd = kwargs["pass_fds"][0]
            child = subprocess.run(
                [sys.executable, "-B", "-c",
                 (
                     "import hashlib,sys;"
                     "print(hashlib.sha256(open(sys.argv[1],'rb').read()).hexdigest())"
                 ),
                 command[-1]],
                pass_fds=(fd,), capture_output=True, text=True, timeout=15,
                check=False,
            )
            self.assertEqual(child.stdout.strip(), expected.wheel_sha256)
            return subprocess.CompletedProcess(command, child.returncode)

        installer = SelfUpdatePackageInstaller(
            config_dir=self.root, python_executable=Path(sys.executable),
            runner=inspector,
        )
        with self._seal(expected) as sealed:
            installer.install_sealed_target(sealed)
        self.assertEqual(len(calls), 1)
        self.assertIn("--no-index", calls[0][0])
        self.assertIn("--no-deps", calls[0][0])
        self.assertEqual(calls[0][1]["pass_fds"], (sealed.fd,))

    def test_real_pip_dry_run_from_sealed_fd_when_existing_pip_available(self) -> None:
        import importlib.util
        if importlib.util.find_spec("pip") is None:
            self.skipTest("Existing Python has no pip; never install third-party test tooling")
        expected = approval(self.file, self.record_sha)
        with self._seal(expected) as sealed:
            env = dict(os.environ)
            env["PIP_NO_INDEX"] = "1"
            env["PIP_NO_CACHE_DIR"] = "1"
            env["PIP_DISABLE_PIP_VERSION_CHECK"] = "1"
            result = subprocess.run(
                [
                    sys.executable, "-m", "pip", "install", "--dry-run",
                    "--force-reinstall", "--no-deps", "--no-index",
                    str(sealed.path),
                ],
                pass_fds=(sealed.fd,), capture_output=True, text=True,
                timeout=60, check=False, env=env,
            )
            self.assertEqual(result.returncode, 0, result.stderr[-700:])
            self.assertIn("aifordable_runner_mcp-", sealed.path.name)

    def test_wrong_trusted_digest_denied_before_effect(self) -> None:
        base = approval(self.file, self.record_sha)
        with (
            self.assertRaisesRegex(TargetAdmissionError, "not approved"),
            self._seal(OriginalTargetApproval(
                JOB, TARGET, "0" * 64, base.record_sha256, base.owner_epoch,
            )),
        ):
            self.fail("not authorized")
        self.assertEqual(self.file.stat().st_nlink, 1)

    def test_wrong_record_hash_denied_before_effect(self) -> None:
        base = approval(self.file, self.record_sha)
        with (
            self.assertRaisesRegex(TargetAdmissionError, "RECORD is not approved"),
            self._seal(OriginalTargetApproval(
                JOB, TARGET, base.wheel_sha256, "0" * 64, base.owner_epoch,
            )),
        ):
            self.fail("not authorized")

    def test_self_consistent_zip_required(self) -> None:
        self.file.unlink()
        self.file, self.record_sha = wheel_fixture(self.stage, bad_record=True)
        with (
            self.assertRaisesRegex(TargetAdmissionError, "RECORD digest mismatch"),
            self._seal(approval(self.file, self.record_sha)),
        ):
            self.fail("not authorized")

    def test_foreign_job_and_commit_denied(self) -> None:
        base = approval(self.file, self.record_sha)
        with (
            self.assertRaisesRegex(TargetAdmissionError, "owner approval"),
            self._seal(OriginalTargetApproval(
                "f" * 32, TARGET, base.wheel_sha256,
                base.record_sha256, base.owner_epoch,
            )),
        ):
            self.fail("not authorized")


class A7OwnerLockedFinalization(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.config = self.root / "config"
        self.config.mkdir(mode=0o700)
        self.jobs = self.config / "self-update-jobs"
        self.jobs.mkdir(mode=0o700)
        self.installer = SelfUpdatePackageInstaller(
            config_dir=self.config, python_executable=Path(sys.executable),
        )
        self.installer.begin_transaction(
            job_id=JOB, target_commit=TARGET,
            baseline_commit=BASELINE,
            baseline_wheel_sha256=BASELINE_SHA,
        )

    def tearDown(self) -> None:
        self.temp.cleanup()

    def test_durable_commit_clear_and_idempotent_readback(self) -> None:
        proof = original_commit()
        result = self.installer.finalize_original_a7_commit(
            original_owner_receipt=proof, jobs_root=self.jobs,
        )
        self.assertEqual(result["state"], "committed_transaction_cleared")
        self.assertIsNone(self.installer.pending_transaction())
        self.assertFalse(self.installer.commit_finalization_pending())
        self.assertTrue((self.jobs / (JOB + ".commit.json")).is_file())
        again = self.installer.finalize_original_a7_commit(
            original_owner_receipt=proof, jobs_root=self.jobs,
        )
        self.assertEqual(result, again)

    def test_original_sql_or_a7_digest_mismatch_must_never_clear(self) -> None:
        proof = original_commit()
        from dataclasses import replace
        for field in ("sql_terminal_digest", "original_requester_ack_digest",
                      "a7_committed_digest", "baseline_wheel_sha256"):
            broken = replace(proof, **{field: "f" * 64})
            if field == "baseline_wheel_sha256":
                with self.assertRaises(PackageInstallError):
                    self.installer.finalize_original_a7_commit(
                        original_owner_receipt=broken, jobs_root=self.jobs,
                    )
                self.assertIsNotNone(self.installer.pending_transaction())
        wrong = replace(proof, target_commit="f" * 40)
        with self.assertRaises(PackageInstallError):
            self.installer.finalize_original_a7_commit(
                original_owner_receipt=wrong, jobs_root=self.jobs,
            )
        self.assertIsNotNone(self.installer.pending_transaction())

    def test_f35_same_request_terminal_ack_and_readback_are_mandatory(self) -> None:
        """AF585 F35 C5: mismatched RID/plan/version/digest cannot clear .232."""
        from dataclasses import replace

        proof = original_commit()
        bad = {
            "f35_plan_digest": "0" * 64,
            "f35_request_id": "f35:api:" + "f" * 32,
            "f35_ack_request_id": "f35:api:" + "f" * 32,
            "f35_post_ack_request_id": "f35:api:" + "f" * 32,
            "f35_result_digest": "f" * 64,
            "f35_ack_result_digest": "f" * 64,
            "f35_post_ack_result_digest": "f" * 64,
            "f35_result_version": 1,
            "f35_ack_result_version": 1,
            "f35_post_ack_result_version": 1,
            "f35_post_ack_requester_acknowledged": False,
            "f35_operation": "runtime_doctor",
            "f35_requested_by_subject": "runner:other",
            "f35_requested_by_auth_strength": "human",
            "f35_terminal_state": "failed",
            "f35_result_code": "restored_original",
            "f35_post_ack_terminal_state": "failed",
            "f35_post_ack_result_code": "reconcile_required",
        }
        for field, malformed in bad.items():
            with self.subTest(field=field):
                changed = replace(proof, **{field: malformed})
                with self.assertRaisesRegex(
                    PackageInstallError, "Original A7 committed owner receipt invalid"
                ):
                    self.installer.finalize_original_a7_commit(
                        original_owner_receipt=changed, jobs_root=self.jobs,
                    )
                self.assertIsNotNone(self.installer.pending_transaction())
                self.assertFalse(self.installer.commit_finalization_pending())
        for field, malformed in (
            ("f35_plan_digest", "not-a-digest"),
            ("f35_request_id", "f35:api:invalid"),
            ("f35_result_version", 0),
            ("f35_result_version", True),
            ("f35_ack_result_version", "2"),
            ("f35_post_ack_requester_acknowledged", 1),
        ):
            with self.subTest(invalid_type=field):
                with self.assertRaisesRegex(
                    PackageInstallError, "Original A7 committed owner receipt invalid"
                ):
                    self.installer.finalize_original_a7_commit(
                        original_owner_receipt=replace(proof, **{field: malformed}),
                        jobs_root=self.jobs,
                    )
                self.assertIsNotNone(self.installer.pending_transaction())
        # Even two matching *forged* owner responses cannot finalize when
        # the original post-ACK GET has not confirmed requester receipt.
        changed = replace(
            proof,
            f35_result_digest="f" * 64,
            f35_ack_result_digest="f" * 64,
            f35_post_ack_result_digest="f" * 64,
            f35_post_ack_requester_acknowledged=False,
        )
        with self.assertRaises(PackageInstallError):
            self.installer.finalize_original_a7_commit(
                original_owner_receipt=changed, jobs_root=self.jobs,
            )
        self.assertIsNotNone(self.installer.pending_transaction())

    def test_crash_after_intent_before_clear_refuses_changed_owner_receipt(self) -> None:
        from dataclasses import replace
        proof = original_commit()
        with (
            patch.object(
                self.installer, "_clear_transaction_locked",
                side_effect=PackageInstallError("synthetic interrupt"),
            ),
            self.assertRaises(PackageInstallError),
        ):
            self.installer.finalize_original_a7_commit(
                original_owner_receipt=proof, jobs_root=self.jobs,
            )
        self.assertIsNotNone(self.installer.pending_transaction())
        self.assertTrue(self.installer.commit_finalization_pending())
        for field in ("sql_terminal_digest", "original_requester_ack_digest",
                      "a7_committed_digest"):
            altered = replace(proof, **{field: "e" * 64})
            with self.assertRaisesRegex(PackageInstallError, "campaign mismatch"):
                self.installer.finalize_original_a7_commit(
                    original_owner_receipt=altered, jobs_root=self.jobs,
                )
        self.assertIsNotNone(self.installer.pending_transaction())
        self.installer.finalize_original_a7_commit(
            original_owner_receipt=proof, jobs_root=self.jobs,
        )
        self.assertIsNone(self.installer.pending_transaction())

    def test_crash_after_clear_then_reconcile_same_original_decision(self) -> None:
        proof = original_commit()
        old = self.installer._persist_owner_receipt
        calls = 0

        def simulate_crash(path: Path, payload: dict[str, str]) -> None:
            nonlocal calls
            calls += 1
            if calls == 2:
                raise PackageInstallError("synthetic crash before final receipt")
            old(path, payload)

        with (
            patch.object(
                self.installer, "_persist_owner_receipt",
                side_effect=simulate_crash,
            ),
            self.assertRaisesRegex(PackageInstallError, "synthetic crash"),
        ):
            self.installer.finalize_original_a7_commit(
                original_owner_receipt=proof, jobs_root=self.jobs,
            )
        self.assertIsNone(self.installer.pending_transaction())
        self.assertTrue(self.installer.commit_finalization_pending())
        with self.assertRaises(PackageInstallError):
            self.installer.begin_transaction(
                job_id="e" * 32, target_commit=TARGET,
                baseline_commit=BASELINE,
            )
        self.installer.finalize_original_a7_commit(
            original_owner_receipt=proof, jobs_root=self.jobs,
        )
        self.assertFalse(self.installer.commit_finalization_pending())

    def test_missing_original_transaction_and_no_intent_never_commits(self) -> None:
        self.installer.clear_transaction(job_id=JOB)
        with self.assertRaisesRegex(PackageInstallError, "history absent"):
            self.installer.finalize_original_a7_commit(
                original_owner_receipt=original_commit(), jobs_root=self.jobs,
            )
        self.assertFalse((self.jobs / (JOB + ".commit.json")).exists())


if __name__ == "__main__":
    unittest.main()
