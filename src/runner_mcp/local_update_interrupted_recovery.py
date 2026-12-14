"""#341: recover an interrupted B2 local cutover on the existing timer's next run.

The prior release, user unit, projects.yml and both metadata records were
preserved by B2 before effects. The running MCP process is never the recovery
actor. No second watchdog, journal, scheduler or issuer.
"""
from __future__ import annotations

import json
import re
import subprocess
from collections.abc import Callable
from pathlib import Path

from .local_release_execution import LocalCutoverError, _invoke_systemd
from .local_release_manifest import LocalReleaseProof
from .local_update_recovery import (
    LocalRecoveryError,
    _read_regular,
    rollback_local_release,
)
from .source_control import clean_head

_JOB = re.compile(r"[0-9a-f]{32}\Z")
_ACTIVE = frozenset({"queued", "syncing", "testing", "installing", "interrupted"})


def _manager_job_empty() -> bool:
    """A timed-out systemctl client is not proof the old native job has ended."""
    try:
        job = subprocess.run(
            ["systemctl", "--user", "show", "-p", "Job", "runner-mcp.service"],
            capture_output=True, text=True, timeout=6, check=False,
        )
        return job.returncode == 0 and job.stdout.strip() in {"Job=", "Job=0"}
    except (OSError, subprocess.SubprocessError):
        return False


def recover_interrupted_local_cutover(
    config_dir: Path,
    *, confirm_old: Callable[[LocalReleaseProof], bool],
) -> int:
    """Attempt only nonterminal old-operation snapshots; never replay update.

    After a crash the new MCP may have marked the old job INTERRUPTED.
    A COMPLETED or already FAILED job is terminal and never reexecuted.
    The existing exact job ID and B2 snapshot together select the recovery.
    """
    artifacts = config_dir / "self-update-install-artifacts"
    if not artifacts.exists():
        return 0
    if artifacts.is_symlink() or not artifacts.is_dir():
        raise LocalCutoverError("local recovery custody unsafe")
    held = sorted(artifacts.glob("*/local-recovery/snapshot.json"))
    if len(held) > 24:
        raise LocalCutoverError("local recovery snapshot backlog needs review")
    recovered = 0
    for snapshot in held:
        operation = snapshot.parent.parent.name
        if _JOB.fullmatch(operation) is None:
            raise LocalCutoverError("local recovery operation selector invalid")
        try:
            raw, _ = _read_regular(snapshot)
            record = json.loads(raw)
            if (
                type(record) is not dict
                or record.get("operation_id") != operation
                or type(record.get("previous_slot")) is not str
                or type(record.get("previous_commit")) is not str
            ):
                raise LocalCutoverError("local snapshot is not trusted")
            job_path = config_dir / "self-update-jobs" / (operation + ".json")
            job_raw, _ = _read_regular(job_path)
            job = json.loads(job_raw)
            if (
                type(job) is not dict or job.get("job_id") != operation
                or type(job.get("commit")) is not str
                or job.get("commit") == record["previous_commit"]
            ):
                raise LocalCutoverError("local recovery job journal mismatch")
            if job.get("state") in {"completed", "failed"}:
                continue
            if job.get("state") not in _ACTIVE:
                raise LocalCutoverError("local job state unknown")
            if not _manager_job_empty():
                raise LocalCutoverError("existing systemd unit has ambiguous native job")
            old = LocalReleaseProof(
                source_revision=record["previous_commit"],
                artifact_digest=record["previous_wheel_sha256"],
                record_sha256=record["previous_record_sha256"],
                build_version=record["previous_version"],
                manifest_sha256=record["previous_manifest_sha256"],
                serving_epoch="0" * 32,
                selected_loaded_code_sha256="0" * 64,
            )
            unit = Path(record["paths"]["unit-dropin"])

            def restart_original() -> None:
                _invoke_systemd(("daemon-reload",))
                _invoke_systemd(("restart", "runner-mcp.service"))

            rollback_local_release(
                recovery_root=snapshot.parent, operation_id=operation,
                expected_previous_proof=old, config_dir=config_dir,
                unit_dropin=unit,
                activate_existing_server=restart_original,
                verify_restored_server=lambda previous: confirm_old(previous) is True,
            )
            from .cli import _local_self_update_manager
            from .self_update import SelfUpdateJobState, _utc_now
            manager = _local_self_update_manager(config_dir)
            checkout = manager._project_config().root
            if clean_head(checkout)["commit"] != old.source_revision:
                manager.source.sync_project_main_commit("runner-mcp", old.source_revision)
            if clean_head(checkout)["commit"] != old.source_revision:
                raise LocalCutoverError("recovered source checkout is not aligned")
            previous_job = manager._jobs.get(operation)
            if previous_job is None:
                raise LocalCutoverError("recovered job is unavailable")
            previous_job.state = SelfUpdateJobState.FAILED
            previous_job.finished_at = _utc_now()
            previous_job.current_step = None
            previous_job.restart_required = False
            previous_job.error_category = "interrupted_local_cutover_restored"
            manager._persist_job(previous_job)
            recovered += 1
        except (OSError, KeyError, TypeError, ValueError, LocalRecoveryError) as exc:
            raise LocalCutoverError(
                "local interrupted update recovery requires owner intervention"
            ) from exc
    return recovered
