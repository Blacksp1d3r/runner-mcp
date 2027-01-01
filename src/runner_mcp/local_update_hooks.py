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



def _best_effort_completed_report(action: Callable[[], object]) -> bool:
    """Never let an external audit/telemetry failure un-commit native health."""
    try:
        action()
        return True
    except Exception:  # noqa: BLE001 - strictly postcommit reporting only
        return False


def run_coordinated_local_update(
    *, approval: LocalReleaseApproval, risk: MachineRisk,
    hooks: ExistingUpdateHooks, outbox: LocalPulseOutbox,
    pulse: Callable[[str, LocalReleaseApproval], LocalUpdatePulse],
    hold_new_jobs: Callable[[], AbstractContextManager[object]],
    execute_independent: Callable[[LocalReleaseApproval], bool],
    coordinators: Iterable[Callable[[str, float], CoordinationReply | None]] = (),
    decision_timeout_seconds: float = 30.0,
    flush_outbox: Callable[[], object] | None = None,
) -> bool:
    """Owner-pinned local update; peers only delay/deny (never execute).

    An intent event is durably written while existing task admission is
    blocked, BEFORE any install. If coordinators are configured and the
    caller supplied the existing outbox flusher, that intent is delivered
    first so Fabric can register the exact operation before deciding. A failed
    flush or coordinator reply is not native authority. Existing hooks wrap the
    action and always get terminal status. No coordinator => local-only
    execution through identical safety guards.
    """
    if (
        type(approval) is not LocalReleaseApproval
        or type(risk) is not MachineRisk
        or type(hooks) is not ExistingUpdateHooks
        or type(outbox) is not LocalPulseOutbox
        or not callable(pulse) or not callable(hold_new_jobs)
        or not callable(execute_independent)
        or (flush_outbox is not None and not callable(flush_outbox))
    ):
        raise HookedLocalUpdateDenied("local update lifecycle not configured")
    operation = approval.operation_id
    target = approval.target_commit
    complete = False
    peers = tuple(coordinators)

    def flush_best_effort() -> None:
        if not peers or flush_outbox is None:
            return
        try:
            flush_outbox()
        except (OSError, RuntimeError, TypeError, ValueError, TimeoutError):
            # Offline Fabric must not bypass or fake a coordinator answer;
            # decide below remains fail-closed and committed health wins.
            pass

    hooks.task_start(operation, target)
    try:
        # Keep the SAME project admission guard across intent/approval/health,
        # not just during a source checkout update.
        with hold_new_jobs():
            outbox.append(pulse("intent", approval))
            flush_best_effort()
            if not coordinate_update(
                operation_id=operation, risk=risk,
                coordinators=peers,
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
                _best_effort_completed_report(
                    lambda: outbox.append(pulse("done", approval)),
                )
                _best_effort_completed_report(flush_best_effort)
                return True
            finally:
                if complete:
                    _best_effort_completed_report(
                        lambda: hooks.action_after(operation, target, True),
                    )
                else:
                    hooks.action_after(operation, target, False)
    except (RuntimeError, ValueError, OSError):
        # A committed target is not a failed installation merely because
        # Fabric reporting was interrupted. The retained intent can be
        # reconciled from the next full observed heartbeat.
        if not complete:
            outbox.append(pulse("failed", approval))
            _best_effort_completed_report(flush_best_effort)
        raise
    finally:
        if complete:
            _best_effort_completed_report(
                lambda: hooks.task_end(operation, target, True),
            )
        else:
            hooks.task_end(operation, target, False)
