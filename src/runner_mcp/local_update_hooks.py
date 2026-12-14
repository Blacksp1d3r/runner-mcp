"""#341: existing four-hook, coordinator-optional update lifecycle.

The hook names are the original platform-independent
taak.start / actie.voor / actie.na / taak.einde contract.
No new hook system, issuer, fleet GO, or remote updater is created.
"""
from __future__ import annotations

from collections.abc import Callable, Iterable
from contextlib import AbstractContextManager
from dataclasses import dataclass

from .local_update_approval import LocalReleaseApproval
from .local_update_telemetry import (
    CoordinationReply,
    LocalPulseOutbox,
    LocalUpdatePulse,
    MachineRisk,
    coordinate_update,
)


class HookedLocalUpdateDenied(RuntimeError):
    """Update postponed or denied; no local service modification is permitted."""


@dataclass(frozen=True, slots=True)
class ExistingUpdateHooks:
    task_start: Callable[[str, str], None]
    action_before: Callable[[str, str], None]
    action_after: Callable[[str, str, bool], None]
    task_end: Callable[[str, str, bool], None]

    def __post_init__(self) -> None:
        if not all(callable(port) for port in (
            self.task_start, self.action_before,
            self.action_after, self.task_end,
        )):
            raise ValueError("existing update hook port unavailable")


def run_coordinated_local_update(
    *, approval: LocalReleaseApproval, risk: MachineRisk,
    hooks: ExistingUpdateHooks, outbox: LocalPulseOutbox,
    pulse: Callable[[str, LocalReleaseApproval], LocalUpdatePulse],
    hold_new_jobs: Callable[[], AbstractContextManager[object]],
    execute_independent: Callable[[LocalReleaseApproval], bool],
    coordinators: Iterable[Callable[[str, float], CoordinationReply | None]] = (),
    decision_timeout_seconds: float = 30.0,
) -> bool:
    """Owner-pinned local update; peers only delay/deny (never execute).

    An intent event is durably written while existing task admission is
    blocked, BEFORE any install. A failed coordinator reply is not native
    authority. Existing hooks wrap the action and always get terminal status.
    No coordinator => local-only execution through identical safety guards.
    """
    if (
        type(approval) is not LocalReleaseApproval
        or type(risk) is not MachineRisk
        or type(hooks) is not ExistingUpdateHooks
        or type(outbox) is not LocalPulseOutbox
        or not callable(pulse) or not callable(hold_new_jobs)
        or not callable(execute_independent)
    ):
        raise HookedLocalUpdateDenied("local update lifecycle not configured")
    operation = approval.operation_id
    target = approval.target_commit
    complete = False
    hooks.task_start(operation, target)
    try:
        # Keep the SAME project admission guard across intent/approval/health,
        # not just during a source checkout update.
        with hold_new_jobs():
            outbox.append(pulse("intent", approval))
            if not coordinate_update(
                operation_id=operation, risk=risk,
                coordinators=coordinators,
                timeout_seconds=decision_timeout_seconds,
            ):
                raise HookedLocalUpdateDenied("configured coordinator held update")
            hooks.action_before(operation, target)
            try:
                complete = execute_independent(approval) is True
                if not complete:
                    raise HookedLocalUpdateDenied(
                        "independent local update did not verify loaded target"
                    )
                # A committed update must never be downgraded by an offline
                # telemetry outbox, transient pulse failure or audit callback.
                try:
                    outbox.append(pulse("done", approval))
                except Exception:
                    pass  # telemetry is not install/rollback authority
                return True
            finally:
                if complete:
                    try:
                        hooks.action_after(operation, target, True)
                    except Exception:
                        pass  # preserve durable verified installation
                else:
                    hooks.action_after(operation, target, False)
    except (RuntimeError, ValueError, OSError):
        # A committed target is not a failed installation merely because
        # Fabric reporting was interrupted. The retained intent can be
        # reconciled from the next full observed heartbeat.
        if not complete:
            outbox.append(pulse("failed", approval))
        raise
    finally:
        if complete:
            try:
                hooks.task_end(operation, target, True)
            except Exception:
                pass  # audit delivery cannot rewrite the native outcome
        else:
            hooks.task_end(operation, target, False)
