from __future__ import annotations

import json
import os
import re
import stat
import subprocess
import sys
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from .operational_safety import (
    ActionClass,
    OperatorSafetyGuard,
    OperatorStopActive,
    SafetyConfigurationError,
)

_SCHEMA = "runner.fabric/coding-agent-availability-qualification/v1"
_MAX_STDOUT_BYTES = 16_384
_MAX_STDERR_BYTES = 16_384
_REVISION_RE = re.compile(r"^[0-9a-f]{40}$")
_CASES = {
    "provider-temporarily-unavailable": (
        "wait",
        "provider_temporarily_unavailable",
        "coding_worker_wait",
    ),
    "subscription-auth-required": (
        "operator-required",
        "subscription_auth_required",
        "coding_worker_operator_required",
    ),
    "unsafe-billing-configuration": (
        "blocked",
        "unsafe_billing_configuration",
        "coding_worker_blocked",
    ),
}
_Q7_ENV_KEYS = (
    "RUNNER_FABRIC_CODING_Q7_PROJECT_ID",
    "RUNNER_FABRIC_CODING_Q7_SOURCE_PROVIDER",
    "RUNNER_FABRIC_CODING_Q7_SOURCE_REPOSITORY",
    "RUNNER_FABRIC_CODING_Q7_SOURCE_CHECKOUT",
    "RUNNER_FABRIC_CODING_Q7_WORKSPACE_ROOT",
    "RUNNER_FABRIC_CODING_Q7_WORKER_URL",
    "RUNNER_FABRIC_CODING_Q7_WORKER_TOKEN",
)


class FabricCodingAvailabilityQualificationError(RuntimeError):
    """Sanitized bounded coding availability qualification failure."""



_FAILURE_SCHEMA = "runner-mcp/coding-availability-qualification-unavailable/v1"
_PRE_RUN_FAILURES = {
    "fabric_coding_availability_qualification_case_invalid": (
        "blocked", "invalid_fixed_case",
    ),
    "fabric_coding_availability_qualification_revision_invalid": (
        "blocked", "invalid_fixed_revision",
    ),
    "fabric_coding_availability_qualification_launcher_unavailable": (
        "wait", "fabric_launcher_unqualified",
    ),
    "fabric_coding_availability_qualification_launcher_unmanaged": (
        "wait", "fabric_launcher_unqualified",
    ),
    "fabric_coding_availability_qualification_config_unavailable": (
        "wait", "q7_private_configuration_incomplete",
    ),
}
_POST_RUN_FAILURES = {
    "fabric_coding_availability_qualification_unavailable": "q7_execution_unverified",
    "fabric_coding_availability_qualification_failed": "q7_execution_unverified",
    "fabric_coding_availability_qualification_output_invalid": "q7_output_unverified",
}


def bounded_qualification_failure(
    failure: BaseException,
) -> dict[str, object]:
    """Public-safe failure with explicit uncertain side-effect semantics.

    Never copy exception text, private task output, endpoint or credentials.
    The Q7 runner may already have issued a call before a transport/process
    failure, so an uncertain result cannot be retried as a harmless preflight.
    """
    reason = "q7_execution_unverified"
    state = "unknown"
    effect = "unknown"
    if isinstance(failure, OperatorStopActive):
        state, reason, effect = "blocked", "operator_stop_active", "not_started"
    elif isinstance(failure, SafetyConfigurationError):
        state, reason, effect = "blocked", "operator_safety_unqualified", "not_started"
    # Only exact first-party constant strings are classified. Arbitrary
    # exception messages MUST NEVER become a public response.
    elif (
        isinstance(failure, FabricCodingAvailabilityQualificationError)
        and len(failure.args) == 1
        and type(failure.args[0]) is str
    ):
        key = failure.args[0]
        if key in _PRE_RUN_FAILURES:
            state, reason = _PRE_RUN_FAILURES[key]
            effect = "not_started"
        elif key in _POST_RUN_FAILURES:
            reason = _POST_RUN_FAILURES[key]
    return {
        "schemaVersion": _FAILURE_SCHEMA,
        "state": state,
        "reason_code": reason,
        "result_verified": False,
        "qualification_effect": effect,
        "dispatch_authorized": False,
        "retry_authorized": False,
    }


class FabricCodingAvailabilityQualificationRunner:
    def __init__(
        self,
        *,
        safety: OperatorSafetyGuard,
        environment: Mapping[str, str],
        home: Path | None = None,
        runner=subprocess.run,
    ) -> None:
        self.safety = safety
        self.environment = environment
        self.home = (home or Path.home()).expanduser().resolve()
        self._runner = runner

    def preflight(self) -> dict[str, object]:
        """Safe local *attemptability* signal, never Claude readiness.

        Checks the same fixed launch environment as run() without starting
        a process, probing a provider, reading token content into output,
        making a worker request or changing an operator stop.
        """

        schema = "runner-mcp/coding-availability-preflight/v1"

        def report(state: str, reason: str) -> dict[str, object]:
            return {
                "schemaVersion": schema,
                "state": state,
                "reason_code": reason,
                "qualification_executed": False,
                "provider_session_checked": False,
                "dispatch_authorized": False,
            }

        try:
            self.safety.assert_action_allowed(ActionClass.TEST)
        except (OperatorStopActive, SafetyConfigurationError) as exc:
            if isinstance(exc, OperatorStopActive):
                return report("blocked", "operator_stop_active")
            return report("blocked", "operator_safety_unqualified")
        try:
            launcher, expected = self._validated_launcher()
            fd = self._open_pinned_launcher(launcher, expected)
            os.close(fd)
        except FabricCodingAvailabilityQualificationError:
            return report("wait", "fabric_launcher_unqualified")
        try:
            self._private_environment()
        except FabricCodingAvailabilityQualificationError:
            return report("wait", "q7_private_configuration_incomplete")
        return report("ready-for-qualification", "bounded_q7_preflight_passed")

    def run(self, case: str, expected_revision: str) -> dict[str, Any]:
        expected = _expected_case(case)
        _validate_revision(expected_revision)
        self.safety.assert_action_allowed(ActionClass.TEST)
        launcher, launcher_stat = self._validated_launcher()
        env = self._private_environment()

        # Keep the already-validated executable inode open across the fixed
        # subprocess launch. The mutable ~/.local/bin symlink is NEVER exec'd.
        # pass_fds preserves this one bounded read-only descriptor for a
        # script interpreter as well as native binaries on Linux.
        fd = self._open_pinned_launcher(launcher, launcher_stat)
        try:
            try:
                completed = self._runner(
                    [
                        f"/proc/self/fd/{fd}",
                        "coding-agent-availability-qualify",
                        case,
                        expected_revision,
                    ],
                    cwd="/",
                    env=env,
                    stdin=subprocess.DEVNULL,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    timeout=300,
                    check=False,
                    shell=False,
                    pass_fds=(fd,),
                )
            except (OSError, subprocess.SubprocessError) as exc:
                raise FabricCodingAvailabilityQualificationError(
                    "fabric_coding_availability_qualification_unavailable"
                ) from exc
        finally:
            os.close(fd)

        stdout = completed.stdout if isinstance(completed.stdout, str) else ""
        stderr = completed.stderr if isinstance(completed.stderr, str) else ""
        if (
            len(stdout.encode("utf-8", errors="replace")) > _MAX_STDOUT_BYTES
            or len(stderr.encode("utf-8", errors="replace")) > _MAX_STDERR_BYTES
        ):
            raise FabricCodingAvailabilityQualificationError(
                "fabric_coding_availability_qualification_output_invalid"
            )
        if completed.returncode != 0:
            raise FabricCodingAvailabilityQualificationError(
                "fabric_coding_availability_qualification_failed"
            )

        try:
            payload = json.loads(stdout)
        except json.JSONDecodeError as exc:
            raise FabricCodingAvailabilityQualificationError(
                "fabric_coding_availability_qualification_output_invalid"
            ) from exc

        return _validate_payload(
            payload,
            requested_case=case,
            requested_revision=expected_revision,
            expected=expected,
        )

    @staticmethod
    def _trusted_directory(path: Path) -> bool:
        try:
            metadata = path.lstat()
        except OSError:
            return False
        return (
            stat.S_ISDIR(metadata.st_mode)
            and metadata.st_uid in (0, os.geteuid())
            and not metadata.st_mode & 0o022
        )

    def _validated_launcher(self) -> tuple[Path, os.stat_result]:
        launcher = self.home / ".local" / "bin" / "runner-fabric"
        slots = (
            self.home / ".local" / "state" / "runner-fabric"
            / "control-plane-update" / "slots"
        )
        denied = "fabric_coding_availability_qualification_launcher_unmanaged"
        try:
            metadata = launcher.lstat()
        except OSError as exc:
            raise FabricCodingAvailabilityQualificationError(
                "fabric_coding_availability_qualification_launcher_unavailable"
            ) from exc
        if not stat.S_ISLNK(metadata.st_mode):
            raise FabricCodingAvailabilityQualificationError(denied)
        # No managed path component may be a symlink or writable by other
        # accounts. Never resolve slots first: that would silently accept an
        # owner-controlled redirect outside the fixed managed namespace.
        parents = (
            self.home, self.home / ".local", self.home / ".local" / "bin",
            self.home / ".local" / "state",
            self.home / ".local" / "state" / "runner-fabric",
            slots.parent, slots,
        )
        if any(not self._trusted_directory(path) for path in parents):
            raise FabricCodingAvailabilityQualificationError(denied)
        try:
            # First inspect the LEXICAL symlink destination without resolving
            # any component. Checking only launcher.resolve() hid redirects
            # from e.g. slots/<revision> to a different directory in slots.
            selected = launcher.readlink()
            declared = Path(os.path.normpath(str(
                selected if selected.is_absolute()
                else launcher.parent / selected
            )))
            resolved = launcher.resolve(strict=True)
        except (OSError, RuntimeError) as exc:
            raise FabricCodingAvailabilityQualificationError(denied) from exc
        if not declared.is_relative_to(slots) or resolved != declared:
            raise FabricCodingAvailabilityQualificationError(denied)
        # Every component of the ORIGINAL selected pathname must be a
        # real trusted directory; resolve() alone cannot attest this.
        relative = declared.relative_to(slots)
        candidate = slots
        for part in relative.parts[:-1]:
            candidate = candidate / part
            if not self._trusted_directory(candidate):
                raise FabricCodingAvailabilityQualificationError(denied)
        try:
            executable = declared.lstat()
        except OSError as exc:
            raise FabricCodingAvailabilityQualificationError(denied) from exc
        if (
            not stat.S_ISREG(executable.st_mode)
            or executable.st_uid not in (0, os.geteuid())
            or executable.st_nlink != 1
            or executable.st_mode & 0o022
            or not os.access(declared, os.X_OK)
        ):
            raise FabricCodingAvailabilityQualificationError(denied)
        return declared, executable

    @staticmethod
    def _open_pinned_launcher(launcher: Path, expected: os.stat_result) -> int:
        denied = "fabric_coding_availability_qualification_launcher_unmanaged"
        # /proc/self/fd is a Linux-only local inode binding. On a platform
        # without it, do not fall back to an unpinned path or generic shell.
        if sys.platform != "linux" or not Path("/proc/self/fd").is_dir():
            raise FabricCodingAvailabilityQualificationError(denied)
        try:
            fd = os.open(
                launcher, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC,
            )
            try:
                info = os.fstat(fd)
                if (
                    not stat.S_ISREG(info.st_mode)
                    or info.st_uid not in (0, os.geteuid())
                    or info.st_nlink != 1 or info.st_mode & 0o022
                    or not info.st_mode & 0o111
                    # A different valid file may be renamed over the target
                    # after source validation but before os.open(). Never
                    # execute a substituted inode or changed source bytes.
                    or (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns)
                    != (expected.st_dev, expected.st_ino, expected.st_size,
                        expected.st_mtime_ns)
                    or os.readlink(f"/proc/self/fd/{fd}") != str(launcher)
                ):
                    raise FabricCodingAvailabilityQualificationError(denied)
            except BaseException:
                os.close(fd)
                raise
            return fd
        except FabricCodingAvailabilityQualificationError:
            raise
        except OSError as exc:
            raise FabricCodingAvailabilityQualificationError(denied) from exc

    def _private_environment(self) -> dict[str, str]:
        values: dict[str, str] = {}
        for key in _Q7_ENV_KEYS:
            raw = self.environment.get(key)
            if (
                not isinstance(raw, str)
                or not raw.strip()
                or len(raw) > 4096
                or "\x00" in raw
            ):
                raise FabricCodingAvailabilityQualificationError(
                    "fabric_coding_availability_qualification_config_unavailable"
                )
            values[key] = raw

        return {
            "HOME": str(self.home),
            "PATH": "/usr/local/bin:/usr/bin:/bin",
            "LANG": "C.UTF-8",
            "LC_ALL": "C.UTF-8",
            **values,
        }


def _expected_case(case: object) -> tuple[str, str, str]:
    if not isinstance(case, str):
        raise FabricCodingAvailabilityQualificationError(
            "fabric_coding_availability_qualification_case_invalid"
        )
    try:
        return _CASES[case]
    except KeyError as exc:
        raise FabricCodingAvailabilityQualificationError(
            "fabric_coding_availability_qualification_case_invalid"
        ) from exc


def _validate_revision(expected_revision: object) -> None:
    if (
        not isinstance(expected_revision, str)
        or _REVISION_RE.fullmatch(expected_revision) is None
    ):
        raise FabricCodingAvailabilityQualificationError(
            "fabric_coding_availability_qualification_revision_invalid"
        )


def _validate_payload(
    value: object,
    *,
    requested_case: str,
    requested_revision: str,
    expected: tuple[str, str, str],
) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise FabricCodingAvailabilityQualificationError(
            "fabric_coding_availability_qualification_output_invalid"
        )
    expected_fields = {
        "schemaVersion",
        "case",
        "state",
        "reason_code",
        "work_unit_reason_code",
        "expected_revision",
        "assignment_requests",
        "workspace_clean",
    }
    if set(value) != expected_fields:
        raise FabricCodingAvailabilityQualificationError(
            "fabric_coding_availability_qualification_output_invalid"
        )

    expected_state, expected_reason, expected_work_unit_reason = expected
    if (
        value["schemaVersion"] != _SCHEMA
        or value["case"] != requested_case
        or value["state"] != expected_state
        or value["reason_code"] != expected_reason
        or value["work_unit_reason_code"] != expected_work_unit_reason
        or value["expected_revision"] != requested_revision
        or type(value["assignment_requests"]) is not int
        or value["assignment_requests"] != 1
        or value["workspace_clean"] is not True
    ):
        raise FabricCodingAvailabilityQualificationError(
            "fabric_coding_availability_qualification_output_invalid"
        )
    return value
