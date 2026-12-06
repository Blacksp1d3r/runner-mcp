"""#253 existing-self-update handoff to one already managed local supervisor.

This module NEVER arms, clears, or commits an A7 checkpoint. Its call path is
opt-in only after external independent A7 recovery has been proven. A matching
HTTP request or healthy port is NOT an original-client end-to-end ACK.
"""
from __future__ import annotations

import os
import re
import signal
from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Any


class ManagedServerActivationError(RuntimeError):
    """One fixed owner-local activation boundary was not qualified."""


class ManagedServerBackend(StrEnum):
    CRON = "cron"
    SYSTEMD_USER = "systemd-user"


@dataclass(frozen=True, slots=True)
class ManagedServerActivationStatus:
    backend: ManagedServerBackend
    installed: bool
    enabled: bool
    active: bool

    @property
    def ready(self) -> bool:
        return self.installed and self.enabled and self.active


def managed_server_activation_status(
    config_dir: Path,
) -> ManagedServerActivationStatus:
    """Identify exactly the managed SERVER, not unrelated peer-role units.

    Partial cron->systemd migrations may already have other managed systemd
    roles. That must not be misclassified as two running server supervisors.
    """
    from .autostart import (
        AutostartError,
        has_managed_user_units,
        user_service_status,
    )
    from .cron_autostart import (
        CronAutostartError,
        cron_status,
        has_managed_cron,
    )

    try:
        cron_present = has_managed_cron()
        units_present = has_managed_user_units()
        cron_rows = (
            cron_status(config_dir=config_dir, components=("server",))
            if cron_present
            else ()
        )
        unit_rows = user_service_status() if units_present else ()
    except (CronAutostartError, AutostartError) as exc:
        raise ManagedServerActivationError(
            "managed server supervisor state unavailable"
        ) from exc
    cron_server = [
        row for row in cron_rows
        if row.component == "server" and row.installed
    ]
    unit_server = [
        row for row in unit_rows
        if row.component == "server" and row.installed
    ]
    if len(cron_server) + len(unit_server) != 1:
        raise ManagedServerActivationError(
            "missing or multiple managed supervisor generations"
        )
    if cron_server:
        backend = ManagedServerBackend.CRON
        row = cron_server[0]
    else:
        backend = ManagedServerBackend.SYSTEMD_USER
        row = unit_server[0]
    return ManagedServerActivationStatus(
        backend=backend, installed=row.installed,
        enabled=row.enabled, active=row.active,
    )


def activate_managed_server(
    config_dir: Path,
    *,
    terminate_self: Callable[[], object] | None = None,
) -> ManagedServerBackend:
    """Handoff ONLY after an external A7 admission and explicit opt-in.

    Does not consume the restart marker, disarm A7, or claim result/ACK.
    An independent A7 actor must retain rollback through the live deadline.
    """
    status = managed_server_activation_status(config_dir)
    if not status.ready:
        raise ManagedServerActivationError(
            "managed server is not active and ready"
        )
    if status.backend is ManagedServerBackend.SYSTEMD_USER:
        from .autostart import AutostartError, restart_managed_server_unit

        try:
            restart_managed_server_unit()
        except AutostartError as exc:
            raise ManagedServerActivationError(
                "managed systemd server restart failed"
            ) from exc
        return status.backend
    terminate = terminate_self or _terminate_current_process
    try:
        terminate()
    except OSError as exc:
        raise ManagedServerActivationError(
            "managed cron server handoff failed"
        ) from exc
    return status.backend


def _terminate_current_process() -> None:
    os.kill(os.getpid(), signal.SIGTERM)


_ORIGINAL_OWNER_JOB = re.compile(r"[0-9a-f]{32}\Z")
_ORIGINAL_OWNER_REVISION = re.compile(r"[0-9a-f]{40}\Z")
_ORIGINAL_OWNER_SHA = re.compile(r"[0-9a-f]{64}\Z")


class OriginalOwnerHandoffDenied(RuntimeError):
    """The existing authenticated owner has not admitted this specific effect."""


class OriginalOwnerActivationAdapter:
    """Connect EXISTING private owner callbacks to the A/B serve port.

    This is NOT a source of authority. Only the original authenticated
    owner-private launcher provides the fixed principal and trusted readers.
    It calls the original separate four-role/Agent Bus owner handoff, never
    restarts the serving MCP process synchronously. No new service, timer,
    credential, checkpoint, updater, or public entry point is created.

    A .241's legacy scheduler calls without arguments. The subsequent .242
    uses the exact durable self-update job/target pair. Both require the
    CURRENT original pending install transaction, completed job, restart
    marker and independently revalidated owner epoch. The separate original
    owner must additionally revalidate the global current F30/F35/SQL/CI/cron
    and A7 authority immediately before EACH native systemd/file effect.
    Historic F35 terminal ACK alone is not a continuing lease.
    """

    def __init__(
        self,
        *,
        expected_owner_uid: int,
        expected_owner_hostname: str,
        read_original_pending_transaction: Callable[[], dict[str, Any] | None],
        read_original_completed_job: Callable[[str], dict[str, Any] | None],
        read_original_server_marker: Callable[[], str | None],
        revalidate_original_effect_epoch: Callable[[str, str], bool],
        submit_original_durable_four_role_handoff: Callable[[str, str], object],
    ) -> None:
        ports = (
            read_original_pending_transaction,
            read_original_completed_job,
            read_original_server_marker,
            revalidate_original_effect_epoch,
            submit_original_durable_four_role_handoff,
        )
        if any(not callable(port) for port in ports):
            raise OriginalOwnerHandoffDenied("Original private owner callbacks unavailable")
        # These pins originate ONLY in the independently authenticated private
        # launcher, never public source constants, CLI, env or caller metadata.
        if (
            type(expected_owner_uid) is not int
            or expected_owner_uid < 1
            or type(expected_owner_hostname) is not str
            or re.fullmatch(r"[a-z0-9][a-z0-9-]{0,62}", expected_owner_hostname) is None
        ):
            raise OriginalOwnerHandoffDenied("Original owner principal pins invalid")
        self._expected_uid = expected_owner_uid
        self._expected_hostname = expected_owner_hostname
        self._transaction = read_original_pending_transaction
        self._job = read_original_completed_job
        self._marker = read_original_server_marker
        self._epoch = revalidate_original_effect_epoch
        self._handoff = submit_original_durable_four_role_handoff

    def _current_custody(self) -> tuple[str, str, str]:
        # Only read original manager state, never accept an MCP caller's
        # claimed approval or invent a transaction for assisted bootstrap.
        transaction = self._transaction()
        if type(transaction) is not dict:
            raise OriginalOwnerHandoffDenied("Original pending transaction unavailable")
        job_id = transaction.get("job_id")
        target = transaction.get("target_commit")
        baseline = transaction.get("baseline_commit")
        if (
            type(job_id) is not str
            or _ORIGINAL_OWNER_JOB.fullmatch(job_id) is None
            or type(target) is not str
            or _ORIGINAL_OWNER_REVISION.fullmatch(target) is None
            or type(baseline) is not str
            or _ORIGINAL_OWNER_REVISION.fullmatch(baseline) is None
            or baseline == target
            or transaction.get("rollback_capable") is not True
        ):
            raise OriginalOwnerHandoffDenied("Original reversible transaction unqualified")
        wheel = transaction.get("baseline_wheel_sha256")
        if wheel is not None and (
            type(wheel) is not str or _ORIGINAL_OWNER_SHA.fullmatch(wheel) is None
        ):
            raise OriginalOwnerHandoffDenied("Original recovery wheel not pinned")
        job = self._job(job_id)
        if (
            type(job) is not dict
            or job.get("job_id") != job_id
            or job.get("commit") != target
            or job.get("state") != "completed"
            or self._marker() != target
        ):
            raise OriginalOwnerHandoffDenied("Original job/marker/transaction mismatch")
        return job_id, target, baseline

    def __call__(self, *args: object) -> object:
        # Even a correct Python type/fixture is NOT proof of owner identity.
        if (
            os.geteuid() != self._expected_uid
            or os.uname().nodename.split(".", 1)[0] != self._expected_hostname
        ):
            raise OriginalOwnerHandoffDenied("Original owner host/UID required")
        if len(args) not in (0, 2):
            raise OriginalOwnerHandoffDenied("Invalid owner scheduler arity")
        if len(args) == 2 and (
            type(args[0]) is not str
            or _ORIGINAL_OWNER_JOB.fullmatch(args[0]) is None
            or type(args[1]) is not str
            or _ORIGINAL_OWNER_REVISION.fullmatch(args[1]) is None
        ):
            raise OriginalOwnerHandoffDenied("Invalid owner job/target selector")
        try:
            job_id, commit, baseline = self._current_custody()
            if len(args) == 2 and args != (job_id, commit):
                raise OriginalOwnerHandoffDenied("Owner requested different job/target")
            if self._current_custody() != (job_id, commit, baseline):
                raise OriginalOwnerHandoffDenied("Original owner custody changed")
            if self._epoch(job_id, commit) is not True:
                raise OriginalOwnerHandoffDenied("Original native owner epoch unavailable")
            # Must be DURABLE handoff to the preexisting independent owner
            # actuator, NOT a restart of the calling server process.
            # That actor checks the SAME current epoch before each effect.
            return self._handoff(job_id, commit)
        except OriginalOwnerHandoffDenied:
            raise
        except (OSError, ValueError, TypeError, RuntimeError) as exc:
            raise OriginalOwnerHandoffDenied(
                "Original owner handoff unavailable"
            ) from exc
