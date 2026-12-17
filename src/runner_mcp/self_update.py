from __future__ import annotations

import json
import os
import re
import stat
import subprocess
import sys
import threading
import time
import tomllib
from collections.abc import Callable, Collection
from contextlib import ExitStack
from dataclasses import dataclass
from datetime import UTC, datetime
from enum import StrEnum
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit
from uuid import uuid4

from .active_build_provenance import QualifiedActiveBuild
from .config import ProjectConfig, ProjectRegistry
from .local_update_approval import (
    LocalApprovedUpdateExecution,
    LocalExecutionReadback,
    LocalReleaseApproval,
)
from .operational_safety import ActionClass, OperatorSafetyGuard
from .self_update_candidate_admission import (
    OriginalTargetApproval,
    TargetAdmissionError,
    sealed_target_wheel,
)
from .self_update_install import (
    OriginalCommittedActivation,
    PackageInstallError,
    SelfUpdatePackageInstaller,
)
from .source_control import SourceControlError, SourceSynchronizer, clean_head
from .test_runner import TERMINAL_STATUSES, TestJobStatus, TestRunner, TestRunnerError

SELF_PROJECT = "runner-mcp"
SELF_REPOSITORY = "Blacksp1d3r/runner-mcp"
SELF_TEST_PROFILES = ("lint", "unit")
SELF_UPDATE_JOB_ID_RE = re.compile(r"^[0-9a-f]{32}$")
_COMMIT_RE = re.compile(r"^[0-9a-f]{40}$")
_RESTART_COMPONENTS = {"server", "github-watcher", "completion-watcher"}
_LOOPBACK_HOSTS = {"127.0.0.1", "::1", "localhost"}
_COMPATIBILITY_SCHEMA = 1
_COMPATIBILITY_FILENAME = "self-update-compatibility.json"
_PYPROJECT_FILENAME = "pyproject.toml"


def _compatibility_contract(source_root: Path) -> dict[str, Any]:
    path = source_root / _PYPROJECT_FILENAME
    if path.is_symlink() or not path.is_file():
        raise SelfUpdateError("Self-update compatibility metadata is unavailable")
    try:
        with path.open("rb") as handle:
            raw = tomllib.load(handle)
        project = raw["project"]
        build = raw["build-system"]
        optional = project.get("optional-dependencies", {})
        dev = optional.get("dev", [])
        contract = {
            "schema": _COMPATIBILITY_SCHEMA,
            "requires_python": project["requires-python"],
            "build_backend": build["build-backend"],
            "build_requires": sorted(build["requires"]),
            "runtime_dependencies": sorted(project.get("dependencies", [])),
            "validation_dependencies": sorted(dev),
        }
    except (OSError, tomllib.TOMLDecodeError, KeyError, TypeError) as exc:
        raise SelfUpdateError("Self-update compatibility metadata is invalid") from exc
    if not all(
        isinstance(value, str)
        for value in (
            contract["requires_python"],
            contract["build_backend"],
            *contract["build_requires"],
            *contract["runtime_dependencies"],
            *contract["validation_dependencies"],
        )
    ):
        raise SelfUpdateError("Self-update compatibility metadata is invalid")
    return contract


def _compatibility_record_path(config_dir: Path) -> Path:
    return config_dir / _COMPATIBILITY_FILENAME


def _source_package_version(source_root: Path) -> str:
    path = source_root / _PYPROJECT_FILENAME
    if path.is_symlink() or not path.is_file():
        raise SelfUpdateError("Self-update package metadata is unavailable")
    try:
        with path.open("rb") as handle:
            raw = tomllib.load(handle)
        candidate = raw["project"]["version"]
    except (OSError, tomllib.TOMLDecodeError, KeyError, TypeError) as exc:
        raise SelfUpdateError("Self-update package metadata is invalid") from exc
    if not isinstance(candidate, str) or not 1 <= len(candidate) <= 64:
        raise SelfUpdateError("Self-update package metadata is invalid")
    return candidate


class SelfUpdateError(RuntimeError):
    """Safe self-update failure without private path or process output."""


class _SelfUpdateQualificationInterrupt(BaseException):
    """Local-only deterministic interruption for recovery qualification."""


class SelfUpdateJobState(StrEnum):
    QUEUED = "queued"
    SYNCING = "syncing"
    TESTING = "testing"
    INSTALLING = "installing"
    COMPLETED = "completed"
    FAILED = "failed"
    INTERRUPTED = "interrupted"


_TERMINAL_SELF_UPDATE_STATES = {
    SelfUpdateJobState.COMPLETED,
    SelfUpdateJobState.FAILED,
    SelfUpdateJobState.INTERRUPTED,
}


def _utc_now() -> datetime:
    return datetime.now(UTC)


def _iso(value: datetime | None) -> str | None:
    return value.isoformat() if value is not None else None


@dataclass
class SelfUpdateJob:
    job_id: str
    commit: str
    state: SelfUpdateJobState
    created_at: datetime
    started_at: datetime | None = None
    finished_at: datetime | None = None
    current_step: str | None = None
    error_category: str | None = None
    restart_required: bool = False

    def public_dict(self) -> dict[str, Any]:
        return {
            "job_id": self.job_id,
            "commit": self.commit,
            "state": self.state.value,
            "created_at": _iso(self.created_at),
            "started_at": _iso(self.started_at),
            "finished_at": _iso(self.finished_at),
            "current_step": self.current_step,
            "error_category": self.error_category,
            "restart_required": self.restart_required,
        }


def restart_marker_path(config_dir: Path, component: str) -> Path:
    if component not in _RESTART_COMPONENTS:
        raise SelfUpdateError("Unknown self-update restart component")
    return config_dir.expanduser().resolve() / f"self-update-restart-{component}.marker"


def restart_marker_commit(config_dir: Path, component: str) -> str | None:
    path = restart_marker_path(config_dir, component)
    if path.is_symlink():
        raise SelfUpdateError("Self-update restart marker is unsafe")
    if not path.exists():
        return None
    if not path.is_file():
        raise SelfUpdateError("Self-update restart marker is unsafe")
    try:
        raw = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise SelfUpdateError("Self-update restart marker could not be read") from exc
    commit = raw.strip()
    if not _COMMIT_RE.fullmatch(commit):
        raise SelfUpdateError("Self-update restart marker is invalid")
    return commit


def restart_pending_count(config_dir: Path) -> int:
    return sum(
        restart_marker_commit(config_dir, component) is not None
        for component in _RESTART_COMPONENTS
    )


def _write_restart_marker(config_dir: Path, component: str, commit: str) -> None:
    if not _COMMIT_RE.fullmatch(commit):
        raise SelfUpdateError("Invalid self-update commit")
    path = restart_marker_path(config_dir, component)
    if path.is_symlink():
        raise SelfUpdateError("Self-update restart marker is unsafe")
    if path.exists():
        if not path.is_file():
            raise SelfUpdateError("Self-update restart marker is unsafe")
        raise SelfUpdateError("Self-update restart is already pending")
    temporary = path.with_suffix(".tmp")
    if temporary.is_symlink():
        raise SelfUpdateError("Self-update restart marker is unsafe")
    if temporary.exists():
        if not temporary.is_file():
            raise SelfUpdateError("Self-update restart marker is unsafe")
        raise SelfUpdateError("Self-update restart staging file already exists")
    held_fd = -1
    try:
        flags = (
            os.O_WRONLY | os.O_CREAT | os.O_EXCL
            | getattr(os, "O_NOFOLLOW", 0)
            | getattr(os, "O_CLOEXEC", 0)
        )
        held_fd = os.open(temporary, flags, 0o600)
        os.fchmod(held_fd, 0o600)
        with os.fdopen(os.dup(held_fd), "w", encoding="utf-8") as handle:
            handle.write(commit + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        staged = os.fstat(held_fd)
        named = temporary.lstat()
        if (
            not stat.S_ISREG(staged.st_mode)
            or staged.st_uid != os.geteuid()
            or staged.st_nlink != 1
            or stat.S_IMODE(staged.st_mode) != 0o600
            or (staged.st_dev, staged.st_ino, staged.st_size)
            != (named.st_dev, named.st_ino, named.st_size)
            or path.exists()
            or path.is_symlink()
        ):
            raise OSError("self-update restart staging inode changed")
        os.replace(temporary, path)
        os.chmod(path, 0o600)
        directory_fd = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(directory_fd)
        finally:
            os.close(directory_fd)
    except OSError as exc:
        if held_fd >= 0:
            try:
                staged = os.fstat(held_fd)
                named = temporary.lstat()
                if (
                    stat.S_ISREG(staged.st_mode)
                    and stat.S_ISREG(named.st_mode)
                    and staged.st_nlink == 1
                    and named.st_nlink == 1
                    and staged.st_uid == os.geteuid()
                    and stat.S_IMODE(staged.st_mode) == 0o600
                    and (staged.st_dev, staged.st_ino, staged.st_uid)
                    == (named.st_dev, named.st_ino, named.st_uid)
                ):
                    temporary.unlink()
            except OSError:
                pass
        raise SelfUpdateError("Self-update restart marker could not be written") from exc
    finally:
        if held_fd >= 0:
            os.close(held_fd)


def _remove_restart_marker(config_dir: Path, component: str) -> None:
    path = restart_marker_path(config_dir, component)
    if path.is_symlink():
        raise SelfUpdateError("Self-update restart marker is unsafe")
    if not path.exists():
        return
    if not path.is_file():
        raise SelfUpdateError("Self-update restart marker is unsafe")
    try:
        path.unlink()
    except OSError as exc:
        raise SelfUpdateError("Self-update restart marker could not be consumed") from exc


def consume_restart_marker(config_dir: Path, component: str) -> bool:
    commit = restart_marker_commit(config_dir, component)
    if commit is None:
        return False
    _remove_restart_marker(config_dir, component)
    return True


def run_restart_if_requested(
    config_dir: Path,
    component: str,
    restart_fn: Callable[[], object],
) -> bool:
    commit = restart_marker_commit(config_dir, component)
    if commit is None:
        return False
    _remove_restart_marker(config_dir, component)
    try:
        restart_fn()
    except Exception as exc:
        try:
            _write_restart_marker(config_dir, component, commit)
        except SelfUpdateError as restore_exc:
            raise SelfUpdateError(
                "Runner MCP restart failed and restart state could not be restored"
            ) from restore_exc
        raise SelfUpdateError("Runner MCP component could not restart") from exc
    return True


def _normalize_restart_components(
    components: Collection[str] | None,
) -> tuple[str, ...]:
    if components is None:
        selected = set(_RESTART_COMPONENTS)
    else:
        if isinstance(components, (str, bytes)):
            raise SelfUpdateError("Self-update restart components are invalid")
        selected = set(components)
    if "server" not in selected:
        raise SelfUpdateError("Runner MCP server restart component is required")
    unknown = selected - _RESTART_COMPONENTS
    if unknown:
        raise SelfUpdateError("Unknown self-update restart component")
    return tuple(sorted(selected))


def reconcile_stale_restart_markers(
    config_dir: Path,
    components: Collection[str],
    expected_commit: str,
) -> tuple[str, ...]:
    if not _COMMIT_RE.fullmatch(expected_commit):
        raise SelfUpdateError("Invalid installed self-update commit")
    selected = set(_normalize_restart_components(components))
    removable: list[str] = []
    for component in sorted(_RESTART_COMPONENTS - selected):
        marker_commit = restart_marker_commit(config_dir, component)
        if marker_commit is None:
            continue
        if marker_commit != expected_commit:
            raise SelfUpdateError(
                "Stale restart marker does not match the installed runtime"
            )
        removable.append(component)

    removed: list[str] = []
    try:
        for component in removable:
            _remove_restart_marker(config_dir, component)
            removed.append(component)
    except SelfUpdateError as exc:
        restore_failed = False
        for component in reversed(removed):
            try:
                _write_restart_marker(config_dir, component, expected_commit)
            except SelfUpdateError:
                restore_failed = True
        if restore_failed:
            raise SelfUpdateError(
                "Stale restart marker reconciliation failed and state could not be restored"
            ) from exc
        raise SelfUpdateError(
            "Stale restart marker reconciliation failed"
        ) from exc
    return tuple(removed)


def _write_restart_markers(
    config_dir: Path,
    commit: str,
    components: Collection[str] | None = None,
) -> None:
    written: list[str] = []
    selected = _normalize_restart_components(components)
    try:
        for component in selected:
            _write_restart_marker(config_dir, component, commit)
            written.append(component)
    except SelfUpdateError:
        for component in reversed(written):
            try:
                _remove_restart_marker(config_dir, component)
            except SelfUpdateError:
                pass
        raise

def _runner_console_executable() -> Path:
    candidate = Path(sys.prefix) / "bin" / "runner-mcp"
    try:
        resolved = candidate.resolve(strict=True)
    except OSError as exc:
        raise SelfUpdateError("Runner MCP console executable is unavailable") from exc
    if not resolved.is_file() or not os.access(resolved, os.X_OK):
        raise SelfUpdateError("Runner MCP console executable is unavailable")
    return candidate


def reexec_component(
    config_dir: Path,
    component: str,
    *,
    server_host: str | None = None,
    server_port: int | None = None,
    exec_fn: Callable[[str, list[str]], object] = os.execv,
) -> None:
    executable = _runner_console_executable()
    config = str(config_dir.expanduser().resolve())
    argv = [str(executable), "--config-dir", config]
    if component == "server":
        if server_host not in _LOOPBACK_HOSTS:
            raise SelfUpdateError("Runner MCP server restart host is invalid")
        if server_port is None or not 1 <= server_port <= 65_535:
            raise SelfUpdateError("Runner MCP server restart port is invalid")
        argv.extend(
            [
                "serve",
                "--host",
                server_host,
                "--port",
                str(server_port),
            ]
        )
    elif component == "github-watcher":
        argv.extend(["github-watcher", "run"])
    elif component == "completion-watcher":
        argv.extend(["completion-watcher", "run"])
    else:
        raise SelfUpdateError("Unknown Runner MCP restart component")
    try:
        exec_fn(str(executable), argv)
    except OSError as exc:
        raise SelfUpdateError("Runner MCP component could not restart") from exc



class SelfUpdateManager:
    def __init__(
        self,
        *,
        config_dir: Path,
        registry: ProjectRegistry,
        safety: OperatorSafetyGuard,
        tests: TestRunner | None,
        source: SourceSynchronizer,
        installer_runner: Callable[..., subprocess.CompletedProcess[str]] = subprocess.run,
        resource_url: str,
        server_bind_host: str | None = None,
        server_bind_port: int | None = None,
        server_reexec: Callable[[], object] | None = None,
        server_activation_scheduler: Callable[..., object] | None = None,
        restart_delay_seconds: float = 5.0,
        restart_components: Collection[str] | None = None,
        active_revision_provider: Callable[[], str | None] | None = None,
        retain_activation_baseline: bool = False,
        retain_installed_provenance: bool = False,
        require_authenticated_candidate_admission: bool = False,
        original_target_approval_reader: Callable[[], OriginalTargetApproval] | None = None,
        original_a7_committed_reader: Callable[[], OriginalCommittedActivation] | None = None,
        original_serving_build_provider: Callable[[], QualifiedActiveBuild | None] | None = None,
        original_serving_wheel_path: Path | None = None,
        local_approved_execution: LocalApprovedUpdateExecution | None = None,
        original_baseline_metadata_adopter: (
            Callable[[str, str, dict[str, Any]], bool] | None
        ) = None,
    ) -> None:
        root = config_dir.expanduser()
        if root.exists() and root.is_symlink():
            raise SelfUpdateError("Self-update configuration directory is unsafe")
        try:
            root.mkdir(parents=True, exist_ok=True)
            os.chmod(root, 0o700)
            self.config_dir = root.resolve(strict=True)
        except OSError as exc:
            raise SelfUpdateError("Self-update configuration directory is unavailable") from exc

        jobs_root = self.config_dir / "self-update-jobs"
        if jobs_root.exists() and jobs_root.is_symlink():
            raise SelfUpdateError("Self-update job storage is unsafe")
        try:
            jobs_root.mkdir(parents=True, exist_ok=True)
            os.chmod(jobs_root, 0o700)
            self.jobs_root = jobs_root.resolve(strict=True)
        except OSError as exc:
            raise SelfUpdateError("Self-update job storage is unavailable") from exc

        if restart_delay_seconds < 1 or restart_delay_seconds > 30:
            raise SelfUpdateError("Self-update restart delay is outside the supported range")

        self.registry = registry
        self.safety = safety
        self.tests = tests
        self.source = source
        try:
            self._package_installer = SelfUpdatePackageInstaller(
                config_dir=self.config_dir,
                python_executable=Path(sys.executable),
                runner=installer_runner,
            )
        except PackageInstallError as exc:
            raise SelfUpdateError("Self-update package installer is unavailable") from exc
        self._restart_delay_seconds = restart_delay_seconds
        self._server_host: str | None = None
        self._server_port: int | None = None
        if server_bind_host is not None or server_bind_port is not None:
            if (
                server_bind_host not in _LOOPBACK_HOSTS
                or not isinstance(server_bind_port, int)
                or isinstance(server_bind_port, bool)
                or not 1 <= server_bind_port <= 65_535
            ):
                raise SelfUpdateError("Runner MCP server bind is invalid")
            self._server_host = server_bind_host
            self._server_port = server_bind_port
        else:
            try:
                parsed_resource = urlsplit(resource_url)
                port = parsed_resource.port
            except ValueError:
                parsed_resource = None
                port = None
            if (
                parsed_resource is not None
                and parsed_resource.scheme in {"http", "https"}
                and parsed_resource.hostname in _LOOPBACK_HOSTS
                and parsed_resource.path.rstrip("/") == "/mcp"
                and parsed_resource.username is None
                and parsed_resource.password is None
                and not parsed_resource.query
                and not parsed_resource.fragment
            ):
                if port is None:
                    port = 443 if parsed_resource.scheme == "https" else 80
                if 1 <= port <= 65_535:
                    self._server_host = parsed_resource.hostname
                    self._server_port = port
        self._server_reexec = server_reexec
        if server_activation_scheduler is not None and not callable(
            server_activation_scheduler
        ):
            raise SelfUpdateError("Managed activation callback is invalid")
        self._server_activation_scheduler = server_activation_scheduler
        self._restart_components = _normalize_restart_components(restart_components)
        if active_revision_provider is not None and not callable(active_revision_provider):
            raise SelfUpdateError("Active runtime revision provider is invalid")
        self._active_revision_provider = active_revision_provider
        if type(retain_activation_baseline) is not bool:
            raise SelfUpdateError("Provisional baseline retention flag is invalid")
        # Default OFF for all existing callers. Enable only with a separately
        # installed, qualified owner of the existing wheel/receipt path.
        if type(retain_installed_provenance) is not bool:
            raise SelfUpdateError("Installed wheel provenance retention flag is invalid")
        self._retain_installed_provenance = retain_installed_provenance
        if self._server_activation_scheduler is not None and not retain_activation_baseline:
            raise SelfUpdateError(
                "Managed activation requires retained independent recovery baseline"
            )
        # An independent A7 actuator must own confirmation/clearance.
        # Never discard the only local rollback wheel in a provisional window.
        self._retain_activation_baseline = retain_activation_baseline
        if type(require_authenticated_candidate_admission) is not bool:
            raise SelfUpdateError("Candidate owner admission policy invalid")
        if (
            original_target_approval_reader is not None
            and not callable(original_target_approval_reader)
        ):
            raise SelfUpdateError("Original target owner reader invalid")
        if (
            original_a7_committed_reader is not None
            and not callable(original_a7_committed_reader)
        ):
            raise SelfUpdateError("Original A7 committed owner reader invalid")
        self._require_authenticated_candidate_admission = require_authenticated_candidate_admission
        self._original_target_approval_reader = original_target_approval_reader
        self._original_a7_committed_reader = original_a7_committed_reader
        if original_serving_build_provider is not None and not callable(
            original_serving_build_provider
        ):
            raise SelfUpdateError("Original serving build provider invalid")
        self._original_serving_build_provider = original_serving_build_provider
        if original_serving_wheel_path is not None and (
            not isinstance(original_serving_wheel_path, Path)
            or not original_serving_wheel_path.is_absolute()
        ):
            raise SelfUpdateError("Original serving wheel path invalid")
        self._original_serving_wheel_path = original_serving_wheel_path
        if (
            local_approved_execution is not None
            and type(local_approved_execution) is not LocalApprovedUpdateExecution
        ):
            raise SelfUpdateError("Generic local update execution binding invalid")
        self._local_approved_execution = local_approved_execution
        if original_baseline_metadata_adopter is not None and not callable(
            original_baseline_metadata_adopter
        ):
            raise SelfUpdateError("Original A7 metadata owner port invalid")
        self._original_baseline_metadata_adopter = original_baseline_metadata_adopter
        self._lock = threading.RLock()
        self._jobs: dict[str, SelfUpdateJob] = {}
        self._load_existing_jobs()

    def _job_path(self, job_id: str) -> Path:
        return self.jobs_root / f"{job_id}.json"

    def _state_path(self) -> Path:
        return self.config_dir / "self-update-state.json"

    def _compatibility_record(self) -> dict[str, Any] | None:
        path = _compatibility_record_path(self.config_dir)
        if path.is_symlink():
            raise SelfUpdateError("Self-update compatibility record is unsafe")
        if not path.exists():
            return None
        if not path.is_file():
            raise SelfUpdateError("Self-update compatibility record is unsafe")
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise SelfUpdateError("Self-update compatibility record is invalid") from exc
        if not isinstance(raw, dict) or raw.get("schema") != _COMPATIBILITY_SCHEMA:
            raise SelfUpdateError("Self-update compatibility record is invalid")
        return raw

    def _write_compatibility_record(self, contract: dict[str, Any]) -> None:
        path = _compatibility_record_path(self.config_dir)
        if path.is_symlink():
            raise SelfUpdateError("Self-update compatibility record is unsafe")
        temporary = path.with_suffix(".tmp")
        created_temporary = False
        try:
            with temporary.open("x", encoding="utf-8") as handle:
                created_temporary = True
                handle.write(json.dumps(contract, sort_keys=True, separators=(",", ":")))
                handle.flush()
                os.fsync(handle.fileno())
            os.chmod(temporary, 0o600)
            os.replace(temporary, path)
            os.chmod(path, 0o600)
        except OSError as exc:
            if created_temporary:
                try:
                    temporary.unlink(missing_ok=True)
                except OSError:
                    pass
            raise SelfUpdateError("Self-update compatibility record could not be persisted") from exc

    def _installed_commit(self) -> str | None:
        path = self._state_path()
        if path.is_symlink():
            raise SelfUpdateError("Self-update state is unsafe")
        if not path.exists():
            return None
        if not path.is_file():
            raise SelfUpdateError("Self-update state is unsafe")
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise SelfUpdateError("Self-update state is unavailable") from exc
        candidate = raw.get("commit") if isinstance(raw, dict) else None
        if not isinstance(candidate, str) or not _COMMIT_RE.fullmatch(candidate):
            raise SelfUpdateError("Self-update state is invalid")
        return candidate

    def _pending_install_transaction(self) -> dict[str, Any] | None:
        try:
            return self._package_installer.pending_transaction()
        except PackageInstallError as exc:
            raise SelfUpdateError("Self-update install recovery state is unsafe") from exc

    def _persist_job(self, job: SelfUpdateJob) -> None:
        path = self._job_path(job.job_id)
        if path.exists() and path.is_symlink():
            raise SelfUpdateError("Self-update job metadata is unsafe")
        temporary = path.with_suffix(".tmp")
        held_fd = -1
        try:
            # O_EXCL refuses preexisting regular files and stale symlinks.
            # Retain this actual inode even during failure cleanup, so inode
            # recycling cannot make an unrelated path look like our own temp.
            flags = (
                os.O_WRONLY | os.O_CREAT | os.O_EXCL
                | getattr(os, "O_NOFOLLOW", 0)
                | getattr(os, "O_CLOEXEC", 0)
            )
            held_fd = os.open(temporary, flags, 0o600)
            os.fchmod(held_fd, 0o600)
            with os.fdopen(os.dup(held_fd), "w", encoding="utf-8") as handle:
                handle.write(
                    json.dumps(job.public_dict(), sort_keys=True, separators=(",", ":"))
                )
                handle.flush()
                os.fsync(handle.fileno())
            staged = os.fstat(held_fd)
            named = temporary.lstat()
            if (
                not stat.S_ISREG(staged.st_mode)
                or staged.st_uid != os.geteuid()
                or staged.st_nlink != 1
                or stat.S_IMODE(staged.st_mode) != 0o600
                or (staged.st_dev, staged.st_ino, staged.st_size)
                != (named.st_dev, named.st_ino, named.st_size)
            ):
                raise OSError("self-update job staging inode changed")
            os.replace(temporary, path)
            os.chmod(path, 0o600)
            directory_fd = os.open(path.parent, os.O_RDONLY)
            try:
                os.fsync(directory_fd)
            finally:
                os.close(directory_fd)
        except OSError as exc:
            if held_fd >= 0:
                try:
                    staged = os.fstat(held_fd)
                    named = temporary.lstat()
                    if (
                        stat.S_ISREG(staged.st_mode)
                        and stat.S_ISREG(named.st_mode)
                        and staged.st_nlink == 1
                        and named.st_nlink == 1
                        and staged.st_uid == os.geteuid()
                        and stat.S_IMODE(staged.st_mode) == 0o600
                        and (staged.st_dev, staged.st_ino, staged.st_uid)
                        == (named.st_dev, named.st_ino, named.st_uid)
                    ):
                        temporary.unlink()
                except OSError:
                    pass
            raise SelfUpdateError("Self-update job metadata could not be persisted") from exc
        finally:
            if held_fd >= 0:
                os.close(held_fd)

    def _load_existing_jobs(self) -> None:
        transaction = self._pending_install_transaction()
        for path in self.jobs_root.glob("*.json"):
            if path.is_symlink() or not path.is_file():
                continue
            job_id = path.stem
            if not SELF_UPDATE_JOB_ID_RE.fullmatch(job_id):
                continue
            try:
                raw = json.loads(path.read_text(encoding="utf-8"))
                if not isinstance(raw, dict):
                    continue
                job = SelfUpdateJob(
                    job_id=job_id,
                    commit=str(raw["commit"]),
                    state=SelfUpdateJobState(str(raw["state"])),
                    created_at=datetime.fromisoformat(str(raw["created_at"])).astimezone(UTC),
                    started_at=(
                        datetime.fromisoformat(str(raw["started_at"])).astimezone(UTC)
                        if raw.get("started_at")
                        else None
                    ),
                    finished_at=(
                        datetime.fromisoformat(str(raw["finished_at"])).astimezone(UTC)
                        if raw.get("finished_at")
                        else None
                    ),
                    current_step=(
                        str(raw["current_step"]) if raw.get("current_step") else None
                    ),
                    error_category=(
                        str(raw["error_category"]) if raw.get("error_category") else None
                    ),
                    restart_required=bool(raw.get("restart_required", False)),
                )
            except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError):
                continue
            if not _COMMIT_RE.fullmatch(job.commit):
                continue
            if job.state not in _TERMINAL_SELF_UPDATE_STATES:
                # The existing independent user-systemd timer may still be
                # finishing our own restart/ACK. Do not overwrite that job
                # with an artificial INTERRUPTED from the new generation.
                live_local = False
                if getattr(self, "_local_approved_execution", None) is not None:
                    from .local_update_starter import local_starter_oneshot_active
                    live_local = local_starter_oneshot_active()
                if os.environ.get("RUNNER_MCP_B5_CI_DIAGNOSTIC") == "1":
                    print("B5_CI_SERVER_RELOAD=" + repr({
                        "old_job_state": job.state.value,
                        "local_binding": self._local_approved_execution is not None,
                        "independent_starter_observed": live_local,
                    }), flush=True)
                if live_local:
                    self._jobs[job_id] = job
                    continue
                job.state = SelfUpdateJobState.INTERRUPTED
                job.finished_at = _utc_now()
                job.current_step = None
                job.error_category = (
                    "install_recovery_required"
                    if transaction is not None and transaction["job_id"] == job_id
                    else "runner_restart"
                )
                job.restart_required = False
                self._persist_job(job)
            self._jobs[job_id] = job

    def _project_config(self):
        config = self.registry.projects.get(SELF_PROJECT)
        if config is None:
            raise SelfUpdateError("Runner MCP self-update project is not configured")
        if config.repository.lower() != SELF_REPOSITORY.lower():
            raise SelfUpdateError("Runner MCP self-update repository is not canonical")
        if config.environment == "production":
            raise SelfUpdateError("Runner MCP self-update is disabled for production projects")
        return config

    def _original_serving_baseline(self) -> QualifiedActiveBuild:
        """Only the independently qualified *current* loaded wheel is a baseline.

        The trusted source comes through the already existing private
        ActiveBuildOwnerInputs port. A package version, Git checkout, historical
        self-update state or bootstrap F10 ACK is not sufficient.
        """
        provider = self._original_serving_build_provider
        if provider is None or self._active_revision_provider is None:
            raise SelfUpdateError("Original serving baseline owner unavailable")
        try:
            observed = provider()
            installed_version = version("aifordable-runner-mcp")
        except (OSError, RuntimeError, TypeError, ValueError, LookupError) as exc:
            raise SelfUpdateError("Original serving baseline owner unavailable") from exc
        if (
            type(observed) is not QualifiedActiveBuild
            or type(observed.source_revision) is not str
            or _COMMIT_RE.fullmatch(observed.source_revision) is None
            or type(observed.artifact_digest) is not str
            or re.fullmatch(r"[a-f0-9]{64}", observed.artifact_digest) is None
            or observed.build_version != installed_version
            or self._active_runtime_revision() != observed.source_revision
        ):
            raise SelfUpdateError("Original serving wheel/source not independently proven")
        return observed

    def reconcile_original_serving_baseline(self) -> dict[str, str]:
        """Private ORIGINAL-owner callback after the manually attended bootstrap.

        Synchronize only the canonical *staging checkout*, not the live venv or
        any service, to an independently VERIFIED loaded release. This method
        cannot issue a FIRST-A/F35 epoch, select a target, authorize a restart
        or replace the per-service recovery generations held by F30/A7.
        No public MCP or ordinary console entry point exposes this operation.
        """
        if self.tests is None:
            raise SelfUpdateError("Original source reconciliation requires source custody")
        config = self._project_config()
        with self._lock, self.tests.project_source_guard(SELF_PROJECT):
            if (
                self._pending_install_transaction() is not None
                or restart_pending_count(self.config_dir)
                or self._package_installer.commit_finalization_pending()
                or any(
                    job.state not in _TERMINAL_SELF_UPDATE_STATES
                    for job in self._jobs.values()
                )
            ):
                raise SelfUpdateError("Original baseline reconciliation has pending work")
            original = self._original_serving_baseline()
            saved_commit = self._installed_commit()
            if (
                saved_commit != original.source_revision
                and self._original_baseline_metadata_adopter is None
            ):
                # A differing or absent state file cannot be stamped by this
                # observer: PR #1151 already defines the original A7-guarded,
                # crash-recoverable paired metadata transition.
                raise SelfUpdateError("Original A7 paired metadata owner unavailable")
            root = config.root.resolve(strict=True)
            before = clean_head(root)
            if before["commit"] != original.source_revision:
                # The already-running .241 is a separately installed venv. The
                # test checkout can still be old; ONLY the authenticated
                # installed release, never historical OLD, selects its baseline.
                # This existing synchronizer validates canonical origin/main
                # ancestry and the current clean worktree before checkout.
                self.source.sync_project_main_commit(SELF_PROJECT, original.source_revision)
            if clean_head(root)["commit"] != original.source_revision:
                raise SelfUpdateError("Original baseline source checkout not reconciled")
            if (
                _source_package_version(root) != original.build_version
                or self._original_serving_baseline() != original
            ):
                raise SelfUpdateError("Original serving baseline changed during reconciliation")
            contract = _compatibility_contract(root)
            saved_contract = self._compatibility_record()
            if saved_commit != original.source_revision or saved_contract != contract:
                adopter = self._original_baseline_metadata_adopter
                if adopter is None:
                    raise SelfUpdateError("Original A7 paired metadata owner unavailable")
                # The ORIGINAL owner must call the ALREADY-EXISTING A7-protected
                # adopt_original_metadata_pair (#1151), with its own immutable
                # prior-state/preimage pins, durable intent and crash recovery.
                # This module NEVER writes either metadata file itself.
                if self._original_serving_baseline() != original:
                    raise SelfUpdateError("Original serving baseline changed")
                try:
                    accepted = adopter(
                        original.source_revision, original.artifact_digest, contract,
                    )
                except (OSError, RuntimeError, TypeError, ValueError) as exc:
                    raise SelfUpdateError("Original A7 paired metadata custody failed") from exc
                if accepted is not True:
                    raise SelfUpdateError("Original A7 paired metadata custody denied")
                if (
                    self._installed_commit() != original.source_revision
                    or self._compatibility_record() != contract
                ):
                    raise SelfUpdateError("Original A7 paired metadata readback mismatch")
            if self._original_serving_baseline() != original:
                raise SelfUpdateError("Original serving baseline changed")
            return {
                "state": "original_serving_baseline_reconciled",
                "commit": original.source_revision,
                "wheel_sha256": original.artifact_digest,
            }

    def _current_original_target_approval(
        self, job_id: str, target_commit: str,
        *, prior: OriginalTargetApproval | None = None,
    ) -> OriginalTargetApproval | None:
        """Re-read the SAME authenticated owner approval before every source sync."""
        if not self._require_authenticated_candidate_admission:
            return None
        reader = self._original_target_approval_reader
        if reader is None:
            raise SelfUpdateError("Original target candidate owner unavailable")
        try:
            approved = reader()
        except (OSError, RuntimeError, TypeError, ValueError) as exc:
            raise SelfUpdateError("Original target candidate owner unavailable") from exc
        if (
            type(approved) is not OriginalTargetApproval
            or approved.job_id != job_id
            or approved.target_commit != target_commit
            or type(approved.wheel_sha256) is not str
            or re.fullmatch(r"[a-f0-9]{64}", approved.wheel_sha256) is None
            or type(approved.record_sha256) is not str
            or re.fullmatch(r"[a-f0-9]{64}", approved.record_sha256) is None
            or type(approved.owner_epoch) is not str
            or not 1 <= len(approved.owner_epoch) <= 128
            or any(
                not (ch.isascii() and (ch.isalnum() or ch in "-_."))
                for ch in approved.owner_epoch
            )
            or (prior is not None and approved != prior)
        ):
            raise SelfUpdateError("Original target candidate approval mismatch")
        return approved

    def _sync_original_approved_source(
        self, job_id: str, target_commit: str,
        *, approval: OriginalTargetApproval | None,
    ) -> None:
        if self._require_authenticated_candidate_admission:
            if approval is None:
                raise SelfUpdateError("Original pinned candidate approval unavailable")
            self._current_original_target_approval(
                job_id, target_commit, prior=approval,
            )
            # ONLY under the genuine owner-approved job/target/wheel/epoch.
            # The existing synchronizer still checks origin/main ancestry.
            # This allows a previously qualified pinned source even after
            # unrelated documentation-only main commits.
            self.source.sync_project_main_commit(SELF_PROJECT, target_commit)
        else:
            # Preserve the historical main-tip rule for all non-owner paths.
            self.source.sync_project_main_tip(SELF_PROJECT, target_commit)

    def _revalidate_original_staged_baseline(
        self, *, job_id: str, baseline_commit: str | None,
        baseline_wheel_sha256: str | None,
    ) -> None:
        """Check CURRENT owner generation and held recovery bytes before pip.

        The original F35/A7 owner still supplies the independent continuous
        native authorization; this is only an additional fail-closed local
        source/wheel pin, not a second issuer or an owner lease.
        """
        if not self._require_authenticated_candidate_admission:
            return
        if (
            type(job_id) is not str
            or SELF_UPDATE_JOB_ID_RE.fullmatch(job_id) is None
            or type(baseline_commit) is not str
            or _COMMIT_RE.fullmatch(baseline_commit) is None
            or type(baseline_wheel_sha256) is not str
            or re.fullmatch(r"[a-f0-9]{64}", baseline_wheel_sha256) is None
        ):
            raise SelfUpdateError("Original pre-install recovery baseline unqualified")
        current = self._original_serving_baseline()
        if (
            current.source_revision != baseline_commit
            or current.artifact_digest != baseline_wheel_sha256
            or self._package_installer.staged_wheel_sha256(
                job_id=job_id, label="baseline",
            ) != baseline_wheel_sha256
        ):
            raise SelfUpdateError("Original pre-install serving baseline changed")

    def bootstrap_baseline(self, expected_commit: str) -> dict[str, Any]:
        if not _COMMIT_RE.fullmatch(expected_commit):
            raise SelfUpdateError(
                "Self-update baseline requires a full lowercase commit ID"
            )
        if not self.safety.status().stop_active:
            raise SelfUpdateError(
                "Self-update baseline bootstrap requires the operator emergency stop"
            )

        config = self._project_config()
        if self._pending_install_transaction() is not None:
            raise SelfUpdateError(
                "Self-update installation recovery is still pending"
            )
        if restart_pending_count(self.config_dir):
            raise SelfUpdateError(
                "Self-update activation is still pending"
            )

        with self._lock:
            if any(
                job.state not in _TERMINAL_SELF_UPDATE_STATES
                for job in self._jobs.values()
            ):
                raise SelfUpdateError("A Runner MCP self-update is already active")

            root = config.root.resolve(strict=True)
            source_state = clean_head(root)
            if source_state["commit"] != expected_commit:
                raise SelfUpdateError(
                    "Self-update source does not match the requested baseline"
                )

            try:
                installed_version = version("aifordable-runner-mcp")
            except PackageNotFoundError as exc:
                raise SelfUpdateError(
                    "Installed Runner MCP package metadata is unavailable"
                ) from exc
            if installed_version != _source_package_version(root):
                raise SelfUpdateError(
                    "Installed Runner MCP version does not match the baseline source"
                )

            contract = _compatibility_contract(root)
            installed_commit = self._installed_commit()
            existing_contract = self._compatibility_record()

            if installed_commit is not None and installed_commit != expected_commit:
                raise SelfUpdateError(
                    "A different self-update baseline is already recorded"
                )
            if existing_contract is not None and existing_contract != contract:
                raise SelfUpdateError(
                    "A different self-update compatibility baseline is already recorded"
                )
            if installed_commit is not None and existing_contract is not None:
                raise SelfUpdateError("Self-update baseline is already bootstrapped")

            if existing_contract is None:
                self._write_compatibility_record(contract)
            if installed_commit is None:
                self._record_installed_commit(expected_commit)

            return {
                "bootstrapped": True,
                "commit": expected_commit,
            }

    def _required_profiles_available(self) -> bool:
        if self.tests is None:
            return False
        try:
            names = {row["name"] for row in self.tests.list_profiles(SELF_PROJECT)}
        except (TestRunnerError, KeyError, TypeError):
            return False
        return all(name in names for name in SELF_TEST_PROFILES)

    def _restart_preflight(self) -> tuple[bool, bool | None, str | None]:
        """Controleer vóór installatie of de gekozen herstart echt beheerd is.

        Zonder beheerde scheduler blijft de bestaande lokale reexec-route
        onveranderd. Met een A7-opt-in volstaat de callback echter niet:
        de reeds aanwezige cron/systemd-server moet werkelijk beheerd,
        ingeschakeld en actief zijn. Dit is alleen een read-only controle,
        nooit het bewijs van A7-herstel of een originele client-ACK.
        """
        if self._server_activation_scheduler is None:
            return (
                self._server_reexec is not None or self._server_port is not None,
                None,
                None,
            )
        from .self_update_activation import (
            ManagedServerActivationError,
            managed_server_activation_status,
        )

        try:
            observed = managed_server_activation_status(self.config_dir)
        except (ManagedServerActivationError, OSError, ValueError):
            # Een onbereikbare/ambigue manager mag geen update starten.
            return False, False, None
        ready = observed.ready is True
        return ready, ready, observed.backend.value

    def _restart_ready(self) -> bool:
        return self._restart_preflight()[0]

    def _latest_job_public(self) -> dict[str, Any] | None:
        with self._lock:
            if not self._jobs:
                return None
            latest = max(
                self._jobs.values(),
                key=lambda job: (job.created_at, job.job_id),
            )
            return latest.public_dict()

    def _active_runtime_revision(self) -> str | None:
        if self._active_revision_provider is None:
            return None
        try:
            revision = self._active_revision_provider()
        except (OSError, RuntimeError, TypeError, ValueError, LookupError, AttributeError):
            # Unavailable provider metadata is an unknown revision, not a tool error.
            return None
        if revision is None:
            return None
        if not isinstance(revision, str) or _COMMIT_RE.fullmatch(revision) is None:
            return None
        return revision

    def _source_baseline_status(
        self,
        config: ProjectConfig,
        installed_commit: str | None,
    ) -> tuple[str | None, bool | None]:
        if installed_commit is None:
            return None, None
        try:
            root = config.root.resolve(strict=True)
            source_state = clean_head(root)
            if not isinstance(source_state, dict) or source_state.get("clean") is not True:
                return None, False
            source_commit = source_state.get("commit")
            if (
                not isinstance(source_commit, str)
                or _COMMIT_RE.fullmatch(source_commit) is None
            ):
                return None, False
        except (OSError, SourceControlError, TypeError, ValueError):
            return None, False
        return source_commit, source_commit == installed_commit

    def _qualified_local_capability(self) -> object | None:
        binding = getattr(self, "_local_approved_execution", None)
        if binding is None:
            return None
        proof = binding.capability_preflight()
        if proof is None:
            return None
        installed = self._installed_commit()
        if (
            installed is None or installed != proof.source_revision
            or self._active_runtime_revision() != installed
        ):
            return None
        try:
            config = self._project_config()
            _, aligned = self._source_baseline_status(config, installed)
            if aligned is not True:
                return None
        except SelfUpdateError:
            return None
        return proof

    def _qualified_local_approval(
        self,
    ) -> tuple[object, LocalReleaseApproval] | None:
        """B2 never infers approval from a bool or historical self-update state.

        The original F35/A7 admission still controls nonlocal calls. The B3
        first-party lifecycle must bind real install and rollback preflights
        before the alternative local gate can become READY.
        """
        binding = getattr(self, "_local_approved_execution", None)
        if binding is None:
            return None
        observed = binding.preflight()
        if observed is None:
            return None
        proof, approval = observed
        installed = self._installed_commit()
        if (
            installed is None or installed != proof.source_revision
            or self._active_runtime_revision() != installed
        ):
            return None
        try:
            config = self._project_config()
            _, aligned = self._source_baseline_status(config, installed)
            if aligned is not True:
                return None
        except SelfUpdateError:
            return None
        return proof, approval

    def runtime_status(self) -> dict[str, Any]:
        for job_id in tuple(self._jobs):
            self._refresh_terminal_local_job(job_id)
        try:
            package_version = version("aifordable-runner-mcp")
        except PackageNotFoundError:
            package_version = "development"

        last_commit = self._installed_commit()
        transaction = self._pending_install_transaction()
        recovery_pending = transaction is not None
        provisional_pending = (
            self._retain_activation_baseline
            and transaction is not None
            and any(
                item.job_id == transaction["job_id"]
                and item.commit == transaction["target_commit"]
                and item.state == SelfUpdateJobState.COMPLETED
                for item in self._jobs.values()
            )
        )
        # A retained transaction/job is not evidence that its rollback wheel
        # still exists. This is presence-only, not byte integrity, installer
        # custody, live serving provenance or autonomous A7 recovery proof.
        provisional_baseline_wheel_present: bool | None = None
        # This is strictly an owner-local SHA-256 match to the preserved
        # transaction, NOT independently trusted wheel provenance or A7.
        provisional_baseline_wheel_sha256_matches: bool | None = None
        if provisional_pending:
            try:
                self._package_installer.staged_wheel(
                    job_id=transaction["job_id"],
                    label="baseline",
                )
                provisional_baseline_wheel_present = True
            except (PackageInstallError, OSError):
                provisional_baseline_wheel_present = False
            pinned_digest = transaction.get("baseline_wheel_sha256")
            if pinned_digest is not None:
                observed_digest = self._package_installer.staged_wheel_sha256(
                    job_id=transaction["job_id"], label="baseline"
                )
                provisional_baseline_wheel_sha256_matches = (
                    observed_digest is not None and observed_digest == pinned_digest
                )
        active_revision = self._active_runtime_revision()
        runtime_activation_aligned: bool | None = None
        if last_commit is not None and self._active_revision_provider is not None:
            runtime_activation_aligned = active_revision == last_commit

        source_commit: str | None = None
        source_baseline_aligned: bool | None = None
        try:
            config = self._project_config()
            project_ready = True
            source_commit, source_baseline_aligned = self._source_baseline_status(
                config,
                last_commit,
            )
        except SelfUpdateError:
            project_ready = False
        pending_restarts = restart_pending_count(self.config_dir)
        (
            restart_ready,
            managed_server_supervisor_ready,
            managed_server_supervisor_backend,
        ) = self._restart_preflight()
        source_ready = (
            last_commit is None
            or source_baseline_aligned is True
        )
        activation_ready = (
            last_commit is None
            or self._active_revision_provider is None
            or runtime_activation_aligned is True
        )
        local_capability = self._qualified_local_capability()
        local_approval = self._qualified_local_approval()
        local_binding = getattr(self, "_local_approved_execution", None) is not None
        local_ready = (
            local_binding
            and local_capability is not None
            and last_commit is not None
            and runtime_activation_aligned is True
            and not self.safety.status().stop_active
            and not any(job.state not in _TERMINAL_SELF_UPDATE_STATES for job in self._jobs.values())
        )

        return {
            "version": package_version,
            "self_update_ready": (
                project_ready
                and source_ready
                and activation_ready
                and self._required_profiles_available()
                and restart_ready
                and pending_restarts == 0
                and not recovery_pending
                and (
                    local_ready if local_binding
                    else not self._require_authenticated_candidate_admission
                    or (
                        # A set of callable owner ports is NOT a qualified
                        # installed/serving generation. start() rejects a
                        # missing baseline or unverified active revision;
                        # advertised readiness must fail closed as well.
                        last_commit is not None
                        and self._active_revision_provider is not None
                        and runtime_activation_aligned is True
                        and self._retain_activation_baseline
                        and self._server_activation_scheduler is not None
                        and self._original_target_approval_reader is not None
                        and self._original_a7_committed_reader is not None
                        and not self._package_installer.commit_finalization_pending()
                    )
                )
            ),
            "candidate_owner_admission_required": (
                self._require_authenticated_candidate_admission and not local_binding
            ),
            "local_update_binding_registered": local_binding,
            "local_update_approval_verified": local_approval is not None,
            "local_update_capability_verified": local_capability is not None,
            "local_update_installer_and_rollback_ready": local_ready,
            "original_target_owner_reader_registered": (
                self._original_target_approval_reader is not None
            ),
            "original_a7_committed_reader_registered": (
                self._original_a7_committed_reader is not None
            ),
            "last_installed_commit": last_commit,
            "source_commit": source_commit,
            "source_baseline_aligned": source_baseline_aligned,
            "active_runtime_revision": active_revision,
            "runtime_activation_aligned": runtime_activation_aligned,
            "active_update": any(
                job.state not in _TERMINAL_SELF_UPDATE_STATES
                for job in self._jobs.values()
            ),
            "restart_pending": pending_restarts > 0,
            "pending_restart_count": pending_restarts,
            # Supervisor-preflight is geen zelfstandige A7-toelating.
            "managed_server_supervisor_ready": managed_server_supervisor_ready,
            "managed_server_supervisor_backend": managed_server_supervisor_backend,
            "install_recovery_pending": recovery_pending,
            "provisional_activation_pending": provisional_pending,
            "provisional_baseline_wheel_present": provisional_baseline_wheel_present,
            "provisional_baseline_wheel_sha256_matches": (
                provisional_baseline_wheel_sha256_matches
            ),
            "latest_self_update_job": self._latest_job_public(),
        }

    def start(self, commit: str) -> dict[str, Any]:
        if not _COMMIT_RE.fullmatch(commit):
            raise SelfUpdateError("Self-update requires a full lowercase commit ID")
        config = self._project_config()
        if not self._required_profiles_available():
            raise SelfUpdateError("Runner MCP self-update validation profiles are unavailable")
        if not self._restart_ready():
            raise SelfUpdateError(
                "Runner MCP self-update requires a safe loopback restart runtime"
            )
        self.safety.assert_project_action_allowed(
            ActionClass.TEST,
            environment=config.environment,
        )
        if self._pending_install_transaction() is not None:
            raise SelfUpdateError(
                "Runner MCP self-update installation recovery is still pending"
            )
        approved_local = self._qualified_local_approval()
        if getattr(self, "_local_approved_execution", None) is not None:
            if approved_local is None or approved_local[1].target_commit != commit:
                raise SelfUpdateError("Local root-released exact update unavailable")
        elif self._require_authenticated_candidate_admission:
            if self._package_installer.commit_finalization_pending():
                raise SelfUpdateError("Original A7 committed finalization is pending")
            if (
                not self._retain_activation_baseline
                or self._server_activation_scheduler is None
                or self._original_target_approval_reader is None
                or self._original_a7_committed_reader is None
                # The owner's independently verified active revision must
                # exist before this method can enqueue or alter anything.
                or self._active_revision_provider is None
            ):
                raise SelfUpdateError("Original target/A7 owner admission unavailable")
        installed_commit = self._installed_commit()
        if self._retain_activation_baseline and installed_commit is None:
            raise SelfUpdateError(
                "Provisional self-update requires an existing recorded rollback baseline"
            )
        if installed_commit is not None:
            if self._active_revision_provider is not None:
                active_revision = self._active_runtime_revision()
                if active_revision != installed_commit:
                    raise SelfUpdateError(
                        "Runner MCP self-update activation is not proven"
                    )
            source_commit, source_baseline_aligned = self._source_baseline_status(
                config,
                installed_commit,
            )
            if source_baseline_aligned is not True:
                detail = (
                    "source baseline is unavailable"
                    if source_commit is None
                    else "source baseline drift detected"
                )
                raise SelfUpdateError(f"Runner MCP self-update {detail}")
            reconcile_stale_restart_markers(
                self.config_dir,
                self._restart_components,
                installed_commit,
            )
        if restart_pending_count(self.config_dir):
            raise SelfUpdateError(
                "Runner MCP self-update activation is still pending"
            )

        with self._lock:
            if any(
                job.state not in _TERMINAL_SELF_UPDATE_STATES
                for job in self._jobs.values()
            ):
                raise SelfUpdateError("A Runner MCP self-update is already active")
            # A root-approved operation ID is single-use even after a
            # completed/failed job. Persisted job files are reloaded at boot.
            if (
                approved_local is not None
                and approved_local[1].operation_id in self._jobs
            ):
                raise SelfUpdateError("Local root-released operation already used")
            job = SelfUpdateJob(
                job_id=(approved_local[1].operation_id if approved_local is not None else uuid4().hex),
                commit=commit,
                state=SelfUpdateJobState.QUEUED,
                created_at=_utc_now(),
            )
            self._jobs[job.job_id] = job
            self._persist_job(job)

        worker = threading.Thread(
            target=(
                self._run_approved_local_job
                if approved_local is not None else self._run_job
            ),
            args=(
                (job.job_id, approved_local[1])
                if approved_local is not None else (job.job_id,)
            ),
            name=f"runner-mcp-self-update-{job.job_id[:8]}",
            daemon=True,
        )
        worker.start()
        return job.public_dict()

    def _run_approved_local_job(
        self, job_id: str, initial_approval: LocalReleaseApproval,
    ) -> None:
        """Reuse the existing durable job state; B3 performs local I/O/health.

        No original owner/A7 port and NO in-place pip modification of the
        currently serving immutable release. Fail closed on ambiguous B3
        execution; preserve the B2 per-job local rollback snapshot for retry.
        """
        try:
            binding = getattr(self, "_local_approved_execution", None)
            if binding is None:
                raise SelfUpdateError("Local update execution unavailable")
            current = self._qualified_local_approval()
            if current is None or current[1] != initial_approval:
                raise SelfUpdateError("Local release approval changed before execution")
            config = self._project_config()
            self.safety.assert_project_action_allowed(
                ActionClass.TEST, environment=config.environment,
            )
            self._set_job(
                job_id, state=SelfUpdateJobState.INSTALLING,
                started_at=_utc_now(), current_step="locally-approved-install",
            )
            result = binding.execute_approved_update(initial_approval, job_id)
            if (
                type(result) is not LocalExecutionReadback
                or not result.matches(initial_approval, job_id)
            ):
                raise SelfUpdateError("Local activated generation/health/ACK not proven")
            self._set_job(
                job_id, state=SelfUpdateJobState.COMPLETED,
                finished_at=_utc_now(), current_step=None, restart_required=False,
            )
        except (SelfUpdateError, RuntimeError, TypeError, ValueError, OSError) as exc:
            last = getattr(self, "_last_local_validation", ("unknown", "unknown"))
            profile, check_id = last if (
                type(last) is tuple and len(last) == 2
                and last[0] in {"lint", "unit"}
                and type(last[1]) is str
                and re.fullmatch(r"[a-f0-9]{32}", last[1])
            ) else ("unknown", "unknown")
            print(
                "LOCAL_UPDATE_JOB_FAILURE=FAILED"
                + " stage=locally-approved-install"
                + " exception_type=" + type(exc).__name__
                + " update_job_id=" + job_id
                + " check=" + profile + " check_job_id=" + check_id,
                flush=True,
            )
            self._set_job(
                job_id, state=SelfUpdateJobState.FAILED,
                finished_at=_utc_now(), current_step=None,
                error_category="local_activation_or_recovery_required",
                restart_required=True,
            )

    def _refresh_terminal_local_job(self, job_id: str) -> None:
        """Observe a terminal ACK persisted by the independent timer actor.

        The restarted server's in-memory status may predate the external
        starter's durable receipt. This is read-only and cannot manufacture
        a terminal result from a transient manager exit code.
        """
        if getattr(self, "_local_approved_execution", None) is None:
            return
        with self._lock:
            job = self._jobs.get(job_id)
            if job is None or job.state in _TERMINAL_SELF_UPDATE_STATES:
                return
            path = self._job_path(job_id)
            try:
                if path.is_symlink() or not path.is_file() or path.stat().st_size > 8192:
                    return
                raw = json.loads(path.read_text(encoding="utf-8"))
                if (
                    type(raw) is not dict
                    or raw.get("job_id") != job_id
                    or raw.get("commit") != job.commit
                    or raw.get("state") not in {"completed", "failed", "interrupted"}
                    or not raw.get("finished_at")
                ):
                    return
                finished = datetime.fromisoformat(raw["finished_at"]).astimezone(UTC)
                if job.created_at > finished:
                    return
                job.state = SelfUpdateJobState(raw["state"])
                job.finished_at = finished
                job.started_at = (
                    datetime.fromisoformat(raw["started_at"]).astimezone(UTC)
                    if raw.get("started_at") else job.started_at
                )
                job.error_category = (
                    str(raw["error_category"]) if raw.get("error_category") else None
                )
                job.restart_required = raw.get("restart_required") is True
                job.current_step = None
            except (OSError, ValueError, TypeError, KeyError):
                return

    def status(self, job_id: str) -> dict[str, Any]:
        if not SELF_UPDATE_JOB_ID_RE.fullmatch(job_id):
            raise SelfUpdateError("Invalid self-update job identifier")
        self._refresh_terminal_local_job(job_id)
        with self._lock:
            job = self._jobs.get(job_id)
            if job is None:
                raise SelfUpdateError("Unknown self-update job")
            return job.public_dict()

    def _set_job(
        self,
        job_id: str,
        *,
        state: SelfUpdateJobState | None = None,
        started_at: datetime | None = None,
        finished_at: datetime | None = None,
        current_step: str | None = None,
        error_category: str | None = None,
        restart_required: bool | None = None,
    ) -> SelfUpdateJob:
        with self._lock:
            job = self._jobs[job_id]
            if state is not None:
                job.state = state
            if started_at is not None:
                job.started_at = started_at
            if finished_at is not None:
                job.finished_at = finished_at
            job.current_step = current_step
            job.error_category = error_category
            if restart_required is not None:
                job.restart_required = restart_required
            self._persist_job(job)
            return job

    def _wait_for_profile(self, profile: str) -> None:
        if self.tests is None:
            raise SelfUpdateError("Runner MCP test runner is unavailable")
        profiles = {
            row["name"]: row
            for row in self.tests.list_profiles(SELF_PROJECT)
        }
        metadata = profiles.get(profile)
        if metadata is None:
            raise SelfUpdateError("Required self-update test profile is unavailable")
        timeout = int(metadata["timeout_seconds"])
        started = self.tests.start_test(SELF_PROJECT, profile)
        job_id = str(started["job_id"])
        # Bounded identifiers only: never copy test stdout or private argv.
        self._last_local_validation = (
            profile if profile in {"lint", "unit"} else "unknown",
            job_id if re.fullmatch(r"[0-9a-f]{32}", job_id) else "unknown",
        )
        deadline = time.monotonic() + min(3_900, timeout + 300)
        while time.monotonic() < deadline:
            status = self.tests.job_status(job_id)
            state = TestJobStatus(str(status["status"]))
            if state in TERMINAL_STATUSES:
                if state != TestJobStatus.PASSED:
                    raise SelfUpdateError("Self-update validation failed")
                return
            time.sleep(0.2)
        raise SelfUpdateError("Self-update validation timed out")

    def _cleanup_install_artifacts(self, job_id: str) -> None:
        try:
            self._package_installer.cleanup_job(job_id)
        except PackageInstallError:
            pass

    def _persist_or_defer_target_metadata(
        self,
        *,
        job_id: str,
        target_commit: str,
        baseline_commit: str | None,
        baseline_contract: dict[str, Any],
        target_contract: dict[str, Any],
    ) -> None:
        """Behoud de beschermde OLD-pair tot de nieuwe generatie werkelijk draait.

        Bij originele owner-gestuurde updates maakt alleen de bestaande
        post-activation A7-paaradoptie de commit/compatibility-overgang.
        Twee losse pre-restart renames zijn niet crash-atomair. De bestaande
        niet-owner-route behoudt zijn historische afzonderlijke writers.
        """
        if not self._require_authenticated_candidate_admission:
            self._record_installed_commit(target_commit)
            self._write_compatibility_record(target_contract)
            return
        transaction = self._pending_install_transaction()
        if (
            not self._retain_activation_baseline
            or self._original_baseline_metadata_adopter is None
            or transaction is None
            or transaction.get("job_id") != job_id
            or transaction.get("target_commit") != target_commit
            or transaction.get("baseline_commit") != baseline_commit
            or transaction.get("rollback_capable") is not True
            or self._installed_commit() != baseline_commit
            or self._compatibility_record() != baseline_contract
        ):
            raise SelfUpdateError(
                "Original A7 metadata pair recovery custody unavailable"
            )
        # Beide originele records blijven byte-identiek tijdens de native
        # servicewissel. Pas na onafhankelijke loaded-target-verificatie mag
        # de bestaande A7 eigenaar zijn beschermd paar adopteren/herstellen.
        # De bestaande A7 COMMITTED-finalisatie vereist vervolgens reeds
        # de doelcommit in metadata, echte actieve code en SAME-job receipt.

    def _record_installed_commit(self, commit: str) -> None:
        path = self._state_path()
        if path.is_symlink():
            raise SelfUpdateError("Self-update state is unsafe")
        temporary = path.with_suffix(".tmp")
        payload = {
            "commit": commit,
            "installed_at": _iso(_utc_now()),
        }
        created_temporary = False
        try:
            with temporary.open("x", encoding="utf-8") as handle:
                created_temporary = True
                handle.write(
                    json.dumps(payload, sort_keys=True, separators=(",", ":"))
                )
                handle.flush()
                os.fsync(handle.fileno())
            os.chmod(temporary, 0o600)
            os.replace(temporary, path)
            os.chmod(path, 0o600)
            directory_fd = os.open(path.parent, os.O_RDONLY)
            try:
                os.fsync(directory_fd)
            finally:
                os.close(directory_fd)
        except OSError as exc:
            if created_temporary:
                try:
                    temporary.unlink(missing_ok=True)
                except OSError:
                    pass
            raise SelfUpdateError("Self-update state could not be persisted") from exc

    def qualify_install_recovery(self, commit: str) -> dict[str, Any]:
        if not _COMMIT_RE.fullmatch(commit):
            raise SelfUpdateError(
                "Self-update recovery qualification requires a full lowercase commit ID"
            )
        config = self._project_config()
        if not self._required_profiles_available():
            raise SelfUpdateError(
                "Runner MCP self-update validation profiles are unavailable"
            )
        self.safety.assert_project_action_allowed(
            ActionClass.TEST,
            environment=config.environment,
        )
        if self._pending_install_transaction() is not None:
            raise SelfUpdateError(
                "Runner MCP self-update installation recovery is still pending"
            )
        installed_commit = self._installed_commit()
        if installed_commit is None:
            raise SelfUpdateError(
                "Self-update recovery qualification requires a recorded baseline"
            )
        if installed_commit == commit:
            raise SelfUpdateError(
                "Self-update recovery qualification requires a forward commit"
            )
        reconcile_stale_restart_markers(
            self.config_dir,
            self._restart_components,
            installed_commit,
        )
        if restart_pending_count(self.config_dir):
            raise SelfUpdateError(
                "Runner MCP self-update activation is still pending"
            )

        with self._lock:
            if any(
                job.state not in _TERMINAL_SELF_UPDATE_STATES
                for job in self._jobs.values()
            ):
                raise SelfUpdateError("A Runner MCP self-update is already active")
            job = SelfUpdateJob(
                job_id=uuid4().hex,
                commit=commit,
                state=SelfUpdateJobState.QUEUED,
                created_at=_utc_now(),
            )
            self._jobs[job.job_id] = job
            self._persist_job(job)

        try:
            self._run_job(
                job.job_id,
                qualification_interrupt_after_install=True,
            )
        except _SelfUpdateQualificationInterrupt:
            transaction = self._pending_install_transaction()
            if (
                transaction is None
                or transaction["job_id"] != job.job_id
                or transaction["target_commit"] != commit
                or transaction["baseline_commit"] != installed_commit
            ):
                raise SelfUpdateError(
                    "Self-update recovery qualification did not preserve recovery state"
                ) from None
            return {
                "interrupted": True,
                "job_id": job.job_id,
                "commit": commit,
                "recovery_required": True,
            }

        status = self.status(job.job_id)
        raise SelfUpdateError(
            "Self-update recovery qualification did not reach the install interruption "
            f"({status['state']})"
        )

    def recover_installation(self) -> dict[str, Any]:
        transaction = self._pending_install_transaction()
        if transaction is None:
            raise SelfUpdateError("No Runner MCP self-update installation recovery is pending")
        baseline_commit = transaction["baseline_commit"]
        if baseline_commit is None:
            raise SelfUpdateError(
                "Runner MCP self-update recovery has no automatic baseline"
            )
        if restart_pending_count(self.config_dir):
            raise SelfUpdateError(
                "Runner MCP activation recovery must be resolved before install recovery"
            )

        status = self.safety.status()
        if (
            not self.safety.retention_confirmed
            or not status.configured
            or not status.stop_active
        ):
            raise SelfUpdateError(
                "Runner MCP install recovery requires the operator emergency stop to be active"
            )

        config = self._project_config()
        job_id = str(transaction["job_id"])
        target_commit = str(transaction["target_commit"])
        try:
            baseline_wheel = self._package_installer.staged_wheel(
                job_id=job_id,
                label="baseline",
            )
            pinned_digest = transaction.get("baseline_wheel_sha256")
            if pinned_digest is not None and (
                self._package_installer.staged_wheel_sha256(
                    job_id=job_id, label="baseline"
                ) != pinned_digest
            ):
                raise SelfUpdateError("Self-update baseline wheel digest mismatch")
            self._package_installer.install_wheel(baseline_wheel)
            self._package_installer.verify_runtime()
            self.source.restore_project_main_commit_for_recovery(
                SELF_PROJECT,
                baseline_commit,
            )
            root = config.root.resolve(strict=True)
            restored = clean_head(root)
            if restored["commit"] != baseline_commit:
                raise SelfUpdateError(
                    "Runner MCP self-update recovery source verification failed"
                )
            if self._require_authenticated_candidate_admission:
                # A7 moet een eventuele onderbroken POST-activation paaradoptie
                # eerst byte-exact terugzetten. De gewone recovery mag geen
                # vervangend tijdstempel of gefingeerd OLD-compat record maken.
                if (
                    self._installed_commit() != baseline_commit
                    or self._compatibility_record() != _compatibility_contract(root)
                ):
                    raise SelfUpdateError(
                        "Original A7 paired metadata recovery remains required"
                    )
            else:
                self._record_installed_commit(baseline_commit)

            with self._lock:
                job = self._jobs.get(job_id)
                if job is not None and job.commit == target_commit:
                    job.error_category = "install_rolled_back"
                    job.restart_required = False
                    job.current_step = None
                    if job.state not in _TERMINAL_SELF_UPDATE_STATES:
                        job.state = SelfUpdateJobState.INTERRUPTED
                        job.finished_at = _utc_now()
                    self._persist_job(job)

            self._package_installer.clear_transaction(job_id=job_id)
        except (
            PackageInstallError,
            SelfUpdateError,
            SourceControlError,
            RuntimeError,
            OSError,
        ) as exc:
            raise SelfUpdateError(
                "Runner MCP self-update installation recovery remains required"
            ) from exc

        self._cleanup_install_artifacts(job_id)
        return {
            "recovered": True,
            "job_id": job_id,
            "commit": baseline_commit,
        }

    def finalize_original_committed_activation(self) -> dict[str, str]:
        """Owner-only original A7 COMMITTED→locked transaction finalization.

        No public MCP tool accepts user-supplied receipt data. A separately
        authenticated original SQL/A6/A7 owner callback is mandatory.
        """
        if not self._retain_activation_baseline:
            raise SelfUpdateError("Original A7 retained baseline unavailable")
        if restart_pending_count(self.config_dir) != 0:
            raise SelfUpdateError("Original A7 postactivation restart is still pending")
        reader = self._original_a7_committed_reader
        if reader is None:
            raise SelfUpdateError("Original A7 committed reader unavailable")
        try:
            proof = reader()
            if type(proof) is not OriginalCommittedActivation:
                raise SelfUpdateError("Original A7 trusted owner result invalid")
            if self._installed_commit() != proof.target_commit:
                raise SelfUpdateError("Original A7 installed source revision mismatch")
            job = self._jobs.get(proof.job_id)
            if (
                job is None
                or job.commit != proof.target_commit
                or job.state is not SelfUpdateJobState.COMPLETED
            ):
                raise SelfUpdateError("Original A7 same-job completion unproven")
            if (
                self._active_revision_provider is None
                or self._active_runtime_revision() != proof.target_commit
            ):
                raise SelfUpdateError("Original A7 serving generation not proven")
            return self._package_installer.finalize_original_a7_commit(
                original_owner_receipt=proof, jobs_root=self.jobs_root,
            )
        except (PackageInstallError, OSError, ValueError, TypeError) as exc:
            raise SelfUpdateError("Original A7 commit finalization refused") from exc

    def _schedule_server_restart(
        self, *, job_id: str | None = None, target_commit: str | None = None,
    ) -> None:
        if self._server_activation_scheduler is not None:
            # The preexisting non-strict local recovery constructor remains
            # zero-argument. The ORIGINAL strict owner always receives an
            # exact job/commit: never ask systemd to activate a stale marker,
            # a different install transaction or an inferred latest release.
            original_owner = self._require_authenticated_candidate_admission
            if original_owner:
                if (
                    type(job_id) is not str
                    or SELF_UPDATE_JOB_ID_RE.fullmatch(job_id) is None
                    or type(target_commit) is not str
                    or _COMMIT_RE.fullmatch(target_commit) is None
                ):
                    raise SelfUpdateError("Original owner activation job is unbound")
                with self._lock:
                    job = self._jobs.get(job_id)
                    if (
                        job is None
                        or job.commit != target_commit
                        or job.state is not SelfUpdateJobState.COMPLETED
                    ):
                        raise SelfUpdateError("Original owner activation job is unqualified")
            # A7 alone clears/disarms. Marker and retained recovery transaction
            # survive any failed or denied callback, including no reconnect.
            def managed_handoff() -> None:
                time.sleep(self._restart_delay_seconds)
                try:
                    marker = restart_marker_commit(self.config_dir, "server")
                    if original_owner:
                        if marker != target_commit:
                            return
                        transaction = self._pending_install_transaction()
                        if (
                            transaction is None
                            or transaction.get("job_id") != job_id
                            or transaction.get("target_commit") != target_commit
                            or transaction.get("rollback_capable") is not True
                        ):
                            return
                        with self._lock:
                            job = self._jobs.get(job_id)
                            if (
                                job is None
                                or job.commit != target_commit
                                or job.state is not SelfUpdateJobState.COMPLETED
                            ):
                                return
                        # This is the EXISTING injected original systemd owner,
                        # not a new local service manager, updater or GO.
                        # The owner must independently JIT-check F30/F35/A7,
                        # perform all FOUR package-sharing original roles and
                        # retain exact preimages through the original A7 ACK.
                        self._server_activation_scheduler(job_id, target_commit)
                    elif marker is not None:
                        self._server_activation_scheduler()
                except (OSError, RuntimeError, SelfUpdateError, TypeError, ValueError):
                    # An incorrectly wired original owner must not leak a
                    # background traceback or clear A7's recovery custody.
                    return

            threading.Thread(
                target=managed_handoff,
                name="runner-mcp-managed-activation",
                daemon=True,
            ).start()
            return

        def restart_component() -> object:
            if self._server_reexec is not None:
                return self._server_reexec()
            if self._server_host is None or self._server_port is None:
                raise SelfUpdateError("Runner MCP server restart is unavailable")
            return reexec_component(
                self.config_dir,
                "server",
                server_host=self._server_host,
                server_port=self._server_port,
            )

        def restart() -> None:
            time.sleep(self._restart_delay_seconds)
            for retry_delay in (0.0, 2.0, 5.0):
                if retry_delay:
                    time.sleep(retry_delay)
                try:
                    requested = run_restart_if_requested(
                        self.config_dir,
                        "server",
                        restart_component,
                    )
                except SelfUpdateError:
                    continue
                if not requested:
                    return
                return

        threading.Thread(
            target=restart,
            name="runner-mcp-self-restart",
            daemon=True,
        ).start()

    def _run_job(
        self,
        job_id: str,
        *,
        qualification_interrupt_after_install: bool = False,
    ) -> None:
        job = self._jobs[job_id]
        installed = False
        failure_category = "self_update_failed"
        preserve_artifacts = False
        source_root: Path | None = None
        source_restore_commit: str | None = None
        target_source_sync_attempted = False
        install_transaction_started = False
        target_seal = ExitStack()
        sealed_target = None
        try:
            original_approval = self._current_original_target_approval(
                job_id, job.commit,
            )
            if self.tests is None:
                raise SelfUpdateError("Runner MCP test runner is unavailable")

            with self.tests.project_source_guard(SELF_PROJECT):
                config = self._project_config()
                root = config.root.resolve(strict=True)
                source_root = root
                source_state = clean_head(root)
                current_commit = source_state["commit"]
                if not isinstance(current_commit, str):
                    raise SelfUpdateError("Self-update source state is invalid")
                baseline_commit = self._installed_commit()
                source_restore_commit = baseline_commit or current_commit
                if baseline_commit is not None and current_commit != baseline_commit:
                    raise SelfUpdateError(
                        "Self-update source does not match the installed baseline"
                    )

                self._set_job(
                    job_id,
                    state=SelfUpdateJobState.SYNCING,
                    started_at=_utc_now(),
                    current_step="noop" if baseline_commit == job.commit else "sync",
                )
                if baseline_commit == job.commit:
                    self._sync_original_approved_source(
                        job_id, job.commit, approval=original_approval,
                    )
                    verified = clean_head(root)
                    if verified["commit"] != job.commit:
                        raise SelfUpdateError("Self-update no-op verification failed")
                    self._set_job(
                        job_id,
                        state=SelfUpdateJobState.COMPLETED,
                        finished_at=_utc_now(),
                        current_step=None,
                        restart_required=False,
                    )
                    return

                baseline_wheel: Path | None = None
                baseline_wheel_sha256: str | None = None
                if baseline_commit is not None:
                    self._set_job(
                        job_id,
                        state=SelfUpdateJobState.SYNCING,
                        current_step="stage-baseline",
                    )
                    try:
                        if self._require_authenticated_candidate_admission:
                            current = self._original_serving_baseline()
                            if (
                                current.source_revision != baseline_commit
                                or self._original_serving_wheel_path is None
                            ):
                                raise PackageInstallError(
                                    "Original current rollback generation unavailable"
                                )
                            baseline_wheel = (
                                self._package_installer.stage_original_installed_baseline(
                                    wheel=self._original_serving_wheel_path,
                                    owner_digest=current.artifact_digest,
                                    job_id=job_id,
                                )
                            )
                        else:
                            baseline_wheel = self._package_installer.build_wheel(
                                source_root=root,
                                job_id=job_id,
                                label="baseline",
                            )
                    except PackageInstallError as exc:
                        raise SelfUpdateError(
                            "Self-update recovery wheel could not be staged"
                        ) from exc
                    if clean_head(root)["commit"] != baseline_commit:
                        raise SelfUpdateError(
                            "Self-update source changed while staging recovery"
                        )
                self._set_job(
                    job_id,
                    state=SelfUpdateJobState.SYNCING,
                    current_step="sync",
                )
                target_source_sync_attempted = source_restore_commit != job.commit
                self._sync_original_approved_source(
                    job_id, job.commit, approval=original_approval,
                )
                source_state = clean_head(root)
                if source_state["commit"] != job.commit:
                    raise SelfUpdateError("Self-update source changed before validation")
                baseline_contract = self._compatibility_record()
                if baseline_contract is None:
                    failure_category = "bootstrap_required"
                    raise SelfUpdateError("Self-update compatibility baseline is unavailable")
                target_contract = _compatibility_contract(root)
                if target_contract != baseline_contract:
                    failure_category = "dependency_contract_changed"
                    raise SelfUpdateError("Self-update compatibility contract changed")

                self._set_job(
                    job_id,
                    state=SelfUpdateJobState.TESTING,
                    current_step="lint",
                )
                self._wait_for_profile("lint")
                self._set_job(
                    job_id,
                    state=SelfUpdateJobState.TESTING,
                    current_step="unit",
                )
                self._wait_for_profile("unit")

                self._set_job(
                    job_id,
                    state=SelfUpdateJobState.INSTALLING,
                    current_step="stage-target",
                )
                try:
                    target_wheel = self._package_installer.build_wheel(
                        source_root=root,
                        job_id=job_id,
                        label="target",
                    )
                except PackageInstallError as exc:
                    raise SelfUpdateError(
                        "Self-update target wheel could not be staged"
                    ) from exc
                if clean_head(root)["commit"] != job.commit:
                    raise SelfUpdateError(
                        "Self-update source changed while staging target"
                    )

                self.safety.assert_project_action_allowed(
                    ActionClass.TEST,
                    environment=config.environment,
                )
                # Seal the baseline at the transaction boundary, after lint,
                # tests and source-contract checks. Pre-install failures must
                # retain their existing independent source recovery behavior.
                if baseline_commit is not None:
                    baseline_wheel_sha256 = self._package_installer.staged_wheel_sha256(
                        job_id=job_id, label="baseline"
                    )
                    if baseline_wheel_sha256 is None:
                        raise SelfUpdateError(
                            "Self-update recovery wheel could not be sealed"
                        )
                # A successful sync at job start is not a release admission:
                # origin/main may advance during lint, tests or wheel building.
                # Reuse the SAME exact-main-tip synchronizer immediately before
                # the first install transaction. Missing/changed remote evidence
                # fails closed, without staging a new updater or installing.
                try:
                    self._sync_original_approved_source(
                        job_id, job.commit, approval=original_approval,
                    )
                    if clean_head(root)["commit"] != job.commit:
                        raise SelfUpdateError(
                            "Self-update source changed during final release admission"
                        )
                except (SelfUpdateError, SourceControlError, OSError) as exc:
                    failure_category = "release_admission_changed"
                    raise SelfUpdateError(
                        "Self-update exact current main tip is no longer admitted"
                    ) from exc
                if self._require_authenticated_candidate_admission:
                    try:
                        if self._original_target_approval_reader is None:
                            raise TargetAdmissionError("Original target owner absent")
                        approval = self._current_original_target_approval(
                            job_id, job.commit, prior=original_approval,
                        )
                        sealed_target = target_seal.enter_context(
                            sealed_target_wheel(
                                target_wheel, job_id=job_id, target_commit=job.commit,
                                approval=approval,
                                owner_private_root=self._package_installer.artifacts_root,
                            )
                        )
                    except (TargetAdmissionError, OSError, TypeError) as exc:
                        failure_category = "target_preinstall_admission_unavailable"
                        raise SelfUpdateError(
                            "Original target wheel preinstall admission failed"
                        ) from exc
                # This is only source freshness. Original F35 global fencing,
                # A6 off-host journal and A7 offline rollback/ACK are separate
                # required owner gates and are NOT granted by this check.
                # The manager can change while source sync, lint, tests and
                # wheel staging run. Recheck the existing managed supervisor
                # immediately before the FIRST install transaction/write.
                # This does not grant A7 commit/recovery or live build identity.
                if not self._restart_ready():
                    failure_category = "restart_supervisor_unavailable"
                    raise SelfUpdateError(
                        "Runner MCP restart supervisor unavailable before installation"
                    )
                if self._require_authenticated_candidate_admission:
                    failure_category = "original_baseline_changed"
                    self._revalidate_original_staged_baseline(
                        job_id=job_id,
                        baseline_commit=baseline_commit,
                        baseline_wheel_sha256=baseline_wheel_sha256,
                    )
                if self._require_authenticated_candidate_admission and (
                    not self._retain_activation_baseline
                    or self._original_baseline_metadata_adopter is None
                ):
                    failure_category = "original_metadata_recovery_unavailable"
                    raise SelfUpdateError(
                        "Original A7 paired metadata recovery is not registered"
                    )
                try:
                    self._package_installer.begin_transaction(
                        job_id=job_id,
                        target_commit=job.commit,
                        baseline_commit=baseline_commit,
                        baseline_wheel_sha256=baseline_wheel_sha256,
                    )
                    install_transaction_started = True
                except PackageInstallError as exc:
                    try:
                        transaction = self._package_installer.pending_transaction()
                    except PackageInstallError:
                        transaction = {"unreadable": True}
                    if transaction is not None:
                        install_transaction_started = True
                        preserve_artifacts = True
                        failure_category = "install_recovery_required"
                    raise SelfUpdateError(
                        "Self-update install transaction could not start"
                    ) from exc
                preserve_artifacts = True
                self._set_job(
                    job_id,
                    state=SelfUpdateJobState.INSTALLING,
                    current_step="install",
                )
                try:
                    if self._require_authenticated_candidate_admission:
                        if sealed_target is None:
                            raise PackageInstallError("Sealed target owner admission absent")
                        self._package_installer.install_sealed_target(sealed_target)
                    else:
                        # Only historical unit-test/local recovery constructors
                        # use this branch. Normal server entry enables strict mode.
                        self._package_installer.install_wheel(target_wheel)
                    target_seal.close()
                    if qualification_interrupt_after_install:
                        raise _SelfUpdateQualificationInterrupt()
                    self._package_installer.verify_runtime()
                    # Keep an exact immutable target wheel + PR#969 receipt in
                    # EXISTING private artifact-custody before temporary job
                    # artifacts are cleaned or the transaction is finalized.
                    # This is NOT live serving/owner attestation (issue #669).
                    if self._retain_installed_provenance:
                        self._package_installer.retain_installed_wheel_provenance(
                            job_id=job_id,
                            target_commit=job.commit,
                            baseline_commit=baseline_commit,
                            baseline_wheel_sha256=baseline_wheel_sha256,
                            installed_package=Path(__file__).parent,
                        )
                    installed = True
                except PackageInstallError as install_exc:
                    if baseline_commit is None or baseline_wheel is None:
                        failure_category = "install_recovery_required"
                        raise SelfUpdateError(
                            "Runner MCP self-install failed without a recovery baseline"
                        ) from install_exc

                    self._set_job(
                        job_id,
                        state=SelfUpdateJobState.INSTALLING,
                        current_step="rollback",
                    )
                    rollback_succeeded = True
                    try:
                        if self._package_installer.staged_wheel_sha256(
                            job_id=job_id, label="baseline"
                        ) != baseline_wheel_sha256:
                            raise PackageInstallError(
                                "Self-update baseline wheel digest mismatch"
                            )
                        self._package_installer.install_wheel(baseline_wheel)
                        self._package_installer.verify_runtime()
                    except PackageInstallError:
                        rollback_succeeded = False
                    try:
                        self.source.sync_project_main_commit(
                            SELF_PROJECT,
                            baseline_commit,
                        )
                        restored = clean_head(root)
                        if restored["commit"] != baseline_commit:
                            rollback_succeeded = False
                    except (SourceControlError, RuntimeError, OSError):
                        rollback_succeeded = False

                    if not rollback_succeeded:
                        failure_category = "install_recovery_required"
                        raise SelfUpdateError(
                            "Runner MCP self-install recovery is required"
                        ) from install_exc

                    try:
                        self._package_installer.clear_transaction(job_id=job_id)
                    except PackageInstallError as exc:
                        failure_category = "install_recovery_required"
                        raise SelfUpdateError(
                            "Runner MCP self-install recovery could not be finalized"
                        ) from exc
                    preserve_artifacts = False
                    failure_category = "install_rolled_back"
                    raise SelfUpdateError(
                        "Runner MCP self-install failed and was rolled back"
                    ) from install_exc

                self._persist_or_defer_target_metadata(
                    job_id=job_id,
                    target_commit=job.commit,
                    baseline_commit=baseline_commit,
                    baseline_contract=baseline_contract,
                    target_contract=target_contract,
                )
                _write_restart_markers(
                    self.config_dir,
                    job.commit,
                    self._restart_components,
                )
                if self._retain_activation_baseline:
                    if baseline_commit is None or baseline_wheel is None:
                        raise SelfUpdateError(
                            "Provisional rollback baseline is unavailable"
                        )
                    # The fixed transaction and both wheels stay in the
                    # existing private custody through activation/reconnect.
                    # No automatic commit or new remote clearance authority.
                    preserve_artifacts = True
                else:
                    try:
                        self._package_installer.clear_transaction(job_id=job_id)
                    except PackageInstallError as exc:
                        raise SelfUpdateError(
                            "Self-update install transaction could not be finalized"
                        ) from exc
                    preserve_artifacts = False
                self._set_job(
                    job_id,
                    state=SelfUpdateJobState.COMPLETED,
                    finished_at=_utc_now(),
                    current_step=None,
                    restart_required=True,
                )
            self._schedule_server_restart(job_id=job_id, target_commit=job.commit)
        except (
            PackageInstallError,
            SelfUpdateError,
            SourceControlError,
            TestRunnerError,
            RuntimeError,
            ValueError,
            KeyError,
            TypeError,
            OSError,
        ):
            if (
                target_source_sync_attempted
                and not install_transaction_started
                and source_restore_commit is not None
                and source_root is not None
            ):
                try:
                    restored = clean_head(source_root)
                    if restored["commit"] != source_restore_commit:
                        self.source.sync_project_main_commit(
                            SELF_PROJECT,
                            source_restore_commit,
                        )
                        restored = clean_head(source_root)
                    if restored["commit"] != source_restore_commit:
                        raise SelfUpdateError(
                            "Self-update source rollback verification failed"
                        )
                except (
                    SelfUpdateError,
                    SourceControlError,
                    RuntimeError,
                    OSError,
                ):
                    failure_category = "source_recovery_required"
            if installed and failure_category == "self_update_failed":
                failure_category = "activation_failed"
            self._set_job(
                job_id,
                state=SelfUpdateJobState.FAILED,
                finished_at=_utc_now(),
                current_step=None,
                error_category=failure_category,
                restart_required=installed,
            )
        finally:
            target_seal.close()
            if not preserve_artifacts:
                self._cleanup_install_artifacts(job_id)
