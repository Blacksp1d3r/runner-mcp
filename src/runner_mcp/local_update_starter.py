"""#341: existing systemd-timer local starter and authenticated service readback.

No new resident controller: the pre-existing user-systemd service manager
launches the one-shot starter OUTSIDE runner-mcp.service. That process calls
the existing SelfUpdateManager.start and stays alive through restart/recovery.
The timer's operating units are installed by the F30 attended v9 bootstrap.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import time
from collections.abc import Callable
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from .bridge_mcp_executor import LocalMCPClient, LocalMCPConfig
from .local_fabric_observer import (
    _local_runtime_status,
    _process_observation,
    _systemd_properties,
)
from .local_release_execution import (
    LocalCutoverError,
    LocalServiceReadback,
    run_independent_local_update,
)
from .local_release_manifest import LocalReleaseProof, observe_local_serving_release
from .local_update_admission import (
    clear_recovered_admission_hold,
    local_update_admission_hold,
)
from .local_update_approval import (
    LOCAL_APPROVAL_PATH,
    LocalApprovedUpdateExecution,
    LocalExecutionReadback,
    LocalReleaseApproval,
    read_local_release_approval,
)
from .local_update_hooks import ExistingUpdateHooks, run_coordinated_local_update
from .local_update_interrupted_recovery import recover_interrupted_local_cutover
from .local_update_recovery import (
    LocalRecoveryError,
    _fixed_paths,
    _read_regular,
)
from .local_update_telemetry import (
    CoordinationReply,
    LocalPulseOutbox,
    LocalUpdatePulse,
    MachineRisk,
)
from .onboarding import load_env_file, read_private_runtime

STARTER_UNIT = "runner-mcp-local-update.service"
STARTER_TIMER = "runner-mcp-local-update.timer"
_COMMIT = re.compile(r"[a-f0-9]{40}\Z")
_SHA = re.compile(r"[a-f0-9]{64}\Z")
_MAX_WAIT = 120.0


def _systemd_unit_ready(unit: str, *, active: bool) -> bool:
    try:
        job = subprocess.run(
            ["systemctl", "--user", "show",
             "-p", "LoadState", "-p", "UnitFileState", "-p", "ActiveState",
             unit],
            capture_output=True, text=True, timeout=8, check=False,
        )
        if job.returncode != 0 or len(job.stdout) > 1024:
            return False
        fields = {}
        for line in job.stdout.splitlines():
            key, equals, value = line.partition("=")
            if not equals or key in fields:
                return False
            fields[key] = value
        return (
            fields.get("LoadState") == "loaded"
            and fields.get("UnitFileState") in {"enabled", "static"}
            and (not active or fields.get("ActiveState") == "active")
        )
    except (OSError, subprocess.SubprocessError):
        return False


def local_systemd_starter_ready() -> bool:
    """Read-only preflight; neither creates nor starts a new service."""
    return (
        _systemd_unit_ready(STARTER_UNIT, active=False)
        and _systemd_unit_ready(STARTER_TIMER, active=True)
    )


def fixed_local_dropin(config_dir: Path, source: LocalReleaseProof) -> Path | None:
    """F30 v9 owns this exact fixed unit override; no search or reinvention."""
    try:
        path = Path.home() / ".config" / "systemd" / "user" / "runner-mcp.service.d"
        if path.is_symlink() or not path.is_dir():
            return None
        candidates = sorted(path.glob("zzzzz-f30-*.conf"))
        if len(candidates) != 1:
            return None
        selected = candidates[0]
        if selected.is_symlink() or selected.stat().st_uid != os.geteuid():
            return None
        data = selected.read_text(encoding="utf-8")
        expected = (
            f"/releases/{source.source_revision}/venv/bin/python"
        )
        if (
            not data.startswith("# runner-mcp-local-release-v1\n")
            or data.count(expected) != 1
            or data.count("ExecStart=") != 2
            or data.count(" -m runner_mcp.cli ") != 1
            or config_dir.as_posix() not in data
        ):
            return None
        return selected
    except (OSError, UnicodeError, ValueError):
        return None



def fixed_local_starter_unit(config_dir: Path, source: LocalReleaseProof) -> Path | None:
    """Fail closed if the independent timer points to an old release."""
    try:
        path = Path.home() / ".config" / "systemd" / "user" / STARTER_UNIT
        if path.is_symlink() or not path.is_file() or path.stat().st_uid != os.geteuid():
            return None
        data = path.read_text(encoding="utf-8")
        expected = (
            f"ExecStart={Path(sys.executable)} -m runner_mcp.cli "
            f"--config-dir {config_dir} local-update-once"
        )
        if (
            not data.startswith("# runner-mcp-local-starter-v1\n")
            or data.count("ExecStart=") != 1
            or data.count(expected) != 1
            or f"/releases/{source.source_revision}/venv/bin/python" not in expected
        ):
            return None
        return path
    except (OSError, UnicodeError, ValueError):
        return None


def local_install_and_rollback_ready(
    config_dir: Path, proof: LocalReleaseProof,
) -> bool:
    """B2 capability preflight; not candidate approval and not activation."""
    if type(proof) is not LocalReleaseProof:
        return False
    if not local_systemd_starter_ready():
        return False
    dropin = fixed_local_dropin(config_dir, proof)
    starter = fixed_local_starter_unit(config_dir, proof)
    if dropin is None or starter is None:
        return False
    root = Path(sys.executable).parents[2]
    if root.name != proof.source_revision or not (root / "release-manifest.json").is_file():
        return False
    paths = (
        config_dir / "projects.yml",
        config_dir / "self-update-state.json",
        config_dir / "self-update-compatibility.json",
        dropin,
        starter,
    )
    try:
        return all(
            path.is_file() and not path.is_symlink()
            and path.stat().st_uid == os.geteuid()
            and path.stat().st_mode & 0o022 == 0
            for path in paths
        )
    except OSError:
        return False


def current_loaded_service(
    *, config_dir: Path, expected_commit: str, expected_version: str,
    expected_manifest: str, timeout_seconds: float = _MAX_WAIT,
) -> LocalServiceReadback:
    """Observe true systemd manager PID+birth and authenticated MCP reply.

    A successful native restart call is NOT health, loaded module provenance
    or durable client ACK. Re-read until a bounded verified new generation.
    """
    if (
        _COMMIT.fullmatch(expected_commit) is None
        or re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", expected_version) is None
        or _SHA.fullmatch(expected_manifest) is None
        or not 1 <= timeout_seconds <= _MAX_WAIT
    ):
        raise LocalCutoverError("local service identity request invalid")
    _paths, settings, _registry = read_private_runtime(config_dir)
    deadline = time.monotonic() + timeout_seconds
    while True:
        observed = _systemd_properties("runner-mcp.service")
        if observed is not None and observed.get("ActiveState") == "active":
            try:
                pid = int(observed.get("MainPID", "0"))
            except ValueError:
                pid = 0
            birth, executable = (
                _process_observation(pid) if pid > 1 else (None, None)
            )
            if (
                birth is not None and executable is not None
                and f"/releases/{expected_commit}/venv/bin/python" in executable
            ):
                report = _local_runtime_status(
                    settings.resource_url, settings.bearer_token,
                )
                if (
                    type(report) is dict
                    and report.get("local_release_manifest_verified") is True
                    and report.get("version") == expected_version
                    and report.get("active_artifact_revision") == expected_commit
                    and report.get("active_release_manifest_sha256") == expected_manifest
                    and (
                        tuple(int(p) for p in expected_version.split(".")) < (0, 1, 250)
                        or report.get("rollback_drill_health_ok") is True
                    )
                ):
                    return LocalServiceReadback(
                        pid=pid, start_ticks=birth, version=expected_version,
                        commit=expected_commit,
                        manifest_sha256=expected_manifest,
                        service_healthy=True, loaded_manifest_verified=True,
                        # This means the newly loaded generation acknowledged
                        # a real authenticated RPC. The durable UPDATE job
                        # completion is separately persisted by the manager.
                        durable_ack=True,
                    )
        if time.monotonic() >= deadline:
            break
        time.sleep(1.0)
    raise LocalCutoverError("new/old systemd and MCP generation readback unavailable")


def _starter_proof() -> LocalReleaseProof | None:
    from importlib.metadata import version
    try:
        return observe_local_serving_release(
            loaded_version=version("aifordable-runner-mcp"),
            serving_epoch=_STARTER_EPOCH,
            installed_package=Path(__file__).parent,
        )
    except (OSError, RuntimeError, TypeError, ValueError):
        return None


_STARTER_EPOCH = uuid4().hex


def make_local_approved_binding(
    config_dir: Path,
    *, proof_reader: Callable[[], LocalReleaseProof | None],
    execute: Callable[[LocalReleaseApproval, str], LocalExecutionReadback],
) -> LocalApprovedUpdateExecution:
    """The B2 primitive binds to FIRST-PARTY independent local callbacks."""
    def available() -> bool:
        proof = proof_reader()
        return proof is not None and local_install_and_rollback_ready(config_dir, proof)

    return LocalApprovedUpdateExecution(
        active_release_reader=proof_reader,
        installer_preflight=available,
        rollback_preflight=available,
        execute_approved_update=execute,
        approval_path=LOCAL_APPROVAL_PATH,
    )


def _pulse_for(
    phase: str, approval: LocalReleaseApproval, *,
    config_dir: Path, risk: MachineRisk,
) -> LocalUpdatePulse:
    from .local_fabric_observer import collect_current_fabric_pulse
    observed = collect_current_fabric_pulse(config_dir)
    if observed is None:
        raise LocalCutoverError("unable to attest original local pulse")
    return LocalUpdatePulse(
        machine=observed.machine, operation_id=approval.operation_id,
        phase=phase, loaded_version=observed.loaded_version,
        loaded_commit=observed.loaded_commit,
        release_manifest_sha256=observed.release_manifest_sha256,
        self_update_ready=observed.self_update_ready, risk=risk,
        from_version=approval.source_version, from_commit=approval.source_commit,
        to_version=approval.target_version, to_commit=approval.target_commit,
        services=observed.services,
    )


def _configured_coordinators(settings, values, grant, risk):
    """Reuse existing configured transports; absent B4/AIfordable decision = NO.

    A configured Fabric bridge alone is NOT automatically an update
    coordinator. The distinct explicit update-coordinator setting is required,
    otherwise B4 would become a bootstrap prerequisite for autonomous B5.
    """
    raw = values.get("RUNNER_MCP_UPDATE_COORDINATORS", "none")
    if raw not in {"none", "fabric", "aifordable", "fabric,aifordable"}:
        raise LocalCutoverError("update coordinator selection invalid")
    if raw == "none":
        return ()
    result = []
    for name in raw.split(","):
        if name != "fabric":
            # AIfordable's existing topology route is attestation only, not a
            # valid coordination/GO endpoint. Never fabricate an OK.
            result.append(lambda _op, _deadline: None)
            continue
        def ask_fabric(operation, timeout):
            if not settings.fabric_resource_url or not settings.fabric_bearer_token:
                return None
            try:
                client = LocalMCPClient(
                    LocalMCPConfig(
                        endpoint=settings.fabric_resource_url,
                        bearer_token=settings.fabric_bearer_token,
                        request_timeout_seconds=min(timeout, 30),
                    ),
                    allowed_tools=frozenset({"local_update_coordination_decide"}),
                    required_tools=frozenset({"local_update_coordination_decide"}),
                    client_name="runner-mcp-local-update-coordination",
                    compatibility_preflight=True,
                    expected_component_id="runner-fabric-agent-mcp",
                )
                response = client._call_tool(
                    "local_update_coordination_decide",
                    {
                        "operation_id": operation,
                        "source_commit": grant.source_commit,
                        "target_commit": grant.target_commit,
                        "source_version": grant.source_version,
                        "target_version": grant.target_version,
                        "risk": risk.value,
                    },
                )
                if type(response) is not dict:
                    return None
                return CoordinationReply(
                    operation_id=response["operation_id"],
                    decision=response["decision"],
                    valid_until=datetime.fromisoformat(response["valid_until"]),
                )
            except (OSError, RuntimeError, TypeError, ValueError, KeyError):
                return None
        result.append(ask_fabric)
    return tuple(result)


def _confirm_restored_local_service(config_dir: Path, prior: LocalReleaseProof) -> bool:
    try:
        current_loaded_service(
            config_dir=config_dir,
            expected_commit=prior.source_revision,
            expected_version=prior.build_version,
            expected_manifest=prior.manifest_sha256,
            timeout_seconds=30,
        )
        return True
    except (OSError, RuntimeError, TypeError, ValueError):
        return False


def _terminal_local_grant_receipt(
    config_dir: Path, grant: LocalReleaseApproval,
) -> str | None:
    """Read only the exact, protected and completed local job journal.

    Never convert a queued/ongoing receipt or a forged operation into a
    replay exemption. The original signed owner grant remains unchanged.
    """
    if type(grant) is not LocalReleaseApproval:
        return None
    try:
        job_path = config_dir / "self-update-jobs" / (grant.operation_id + ".json")
        if job_path.is_symlink() or job_path.stat().st_uid != os.geteuid():
            return None
        raw, _ = _read_regular(job_path)
        job = json.loads(raw)
        if (
            type(job) is dict
            and job.get("job_id") == grant.operation_id
            and job.get("commit") == grant.target_commit
            and job.get("state") in {"completed", "failed"}
            and type(job.get("finished_at")) is str
            and job["finished_at"]
        ):
            return str(job["state"])
    except (OSError, ValueError, UnicodeError, LocalRecoveryError):
        return None
    return None


def completed_local_approval_is_already_loaded(
    config_dir: Path, grant: LocalReleaseApproval, proof: LocalReleaseProof,
) -> bool:
    """A consumed root grant may remain on disk until the owner replaces it.

    A scheduled second tick MUST be a harmless no-op only when the exact
    previously authorized target is now the attested loaded release AND its
    matching non-replayable job is durably COMPLETED. Unrelated or interrupted
    grants remain denied. This never approves a new install.
    """
    if (
        type(grant) is not LocalReleaseApproval
        or type(proof) is not LocalReleaseProof
        or grant.source_commit == proof.source_revision
        or grant.target_commit != proof.source_revision
        or grant.target_version != proof.build_version
        or grant.target_wheel_sha256 != proof.artifact_digest
        or grant.target_record_sha256 != proof.record_sha256
    ):
        return False
    return _terminal_local_grant_receipt(config_dir, grant) == "completed"


def verified_failed_local_rollback(
    config_dir: Path, grant: LocalReleaseApproval, proof: LocalReleaseProof,
    *, unit_dropin: Path, source_root: Path,
) -> bool:
    """Distinguish a FAILED update from a FAILED recovery, fail closed.

    The native job stays FAILED and visible. A normal oneshot exit is allowed
    only after exact B2 rollback preimages, restored source and a healthy OLD
    process/manifest are all independently read back. No supervisor, new job
    or root-grant mutation is involved.
    """
    if (
        _terminal_local_grant_receipt(config_dir, grant) != "failed"
        or grant.source_commit != proof.source_revision
        or grant.source_version != proof.build_version
        or grant.source_wheel_sha256 != proof.artifact_digest
        or grant.source_record_sha256 != proof.record_sha256
    ):
        return False
    try:
        from .source_control import clean_head

        root = (
            config_dir / "self-update-install-artifacts"
            / grant.operation_id / "local-recovery"
        )
        record = json.loads(_read_regular(root / "snapshot.json")[0])
        paths = _fixed_paths(config_dir, unit_dropin)
        if (
            type(record) is not dict
            or record.get("schema") != "runner-mcp/local-recovery-snapshot/v1"
            or record.get("operation_id") != grant.operation_id
            or record.get("previous_commit") != proof.source_revision
            or record.get("previous_version") != proof.build_version
            or record.get("previous_wheel_sha256") != proof.artifact_digest
            or record.get("previous_record_sha256") != proof.record_sha256
            or record.get("previous_manifest_sha256") != proof.manifest_sha256
            or record.get("paths") != {
                key: str(path) for key, path in paths.items()
            }
            or type(record.get("preimages")) is not dict
            or set(record["preimages"]) != set(paths)
            or clean_head(source_root)["commit"] != proof.source_revision
        ):
            return False
        for key, target in paths.items():
            saved, mode = _read_regular(root / key)
            current, current_mode = _read_regular(target)
            item = record["preimages"][key]
            if (
                type(item) is not dict
                or item.get("sha256") != hashlib.sha256(saved).hexdigest()
                or item.get("size") != len(saved)
                or item.get("mode") != mode
                or saved != current
                or current_mode != mode
            ):
                return False
        current_loaded_service(
            config_dir=config_dir,
            expected_commit=proof.source_revision,
            expected_version=proof.build_version,
            expected_manifest=proof.manifest_sha256,
            timeout_seconds=12,
        )
        return True
    except (OSError, ValueError, KeyError, TypeError, LocalRecoveryError):
        return False


def run_local_starter_once(config_dir: Path) -> bool | None:
    """Called ONLY by the existing user-systemd timer's independent oneshot.

    The server (and Fabric) may be unavailable afterward; the caller is
    independent and retains the original B2 rollback custody and job journal.
    F30 v9 must qualify the exact user service/timer configuration first.
    """
    if not local_systemd_starter_ready():
        raise LocalCutoverError("existing local systemd starter unavailable")
    paths, settings, _registry = read_private_runtime(config_dir)
    recovered = recover_interrupted_local_cutover(
        config_dir,
        confirm_old=lambda prior: _confirm_restored_local_service(config_dir, prior),
    )
    if recovered:
        if not clear_recovered_admission_hold(config_dir):
            raise LocalCutoverError("recovered timer admission hold could not clear")
        return False  # do not run a new installation in a recovery tick
    grant = read_local_release_approval()
    if grant is None:
        return None  # no owner-released candidate; harmless timer tick
    proof = _starter_proof()
    if proof is None:
        raise LocalCutoverError("starter release proof unavailable")
    if not local_install_and_rollback_ready(config_dir, proof):
        raise LocalCutoverError("local update installer/rollback prerequisites unavailable")
    if grant.source_commit != proof.source_revision:
        if completed_local_approval_is_already_loaded(config_dir, grant, proof):
            # An already COMMITTED grant is inert after a healthy new release.
            return None
        raise LocalCutoverError("starter is not running from the serving release")
    consumed = _terminal_local_grant_receipt(config_dir, grant)
    if consumed is not None:
        if consumed != "failed":
            # "completed" while the old source is still serving is NOT a
            # verified update. Never treat it as an ordinary timer tick.
            raise LocalCutoverError("completed grant does not match loaded target")
        if (
            grant.source_version != proof.build_version
            or grant.source_wheel_sha256 != proof.artifact_digest
            or grant.source_record_sha256 != proof.record_sha256
        ):
            raise LocalCutoverError("failed grant does not match restored source")
        # A previous FAILED operation must not be reattempted on each timer
        # tick. Only a genuinely restored and health-ACKed old generation
        # permits a harmless no-op. Unknown/unhealthy => explicit DENY.
        current_loaded_service(
            config_dir=config_dir,
            expected_commit=proof.source_revision,
            expected_version=proof.build_version,
            expected_manifest=proof.manifest_sha256,
            timeout_seconds=12,
        )
        return False
    prior = Path(sys.executable).parents[2]
    dropin = fixed_local_dropin(config_dir, proof)
    if dropin is None:
        raise LocalCutoverError("F30 local release unit not qualified")
    original_service = current_loaded_service(
        config_dir=config_dir,
        expected_commit=proof.source_revision,
        expected_version=proof.build_version,
        expected_manifest=proof.manifest_sha256,
        timeout_seconds=12,
    )
    from .cli import _local_self_update_manager
    values = load_env_file(paths.env_file)
    risk = MachineRisk(values.get("RUNNER_MCP_MACHINE_RISK", "managed"))
    coordinators = _configured_coordinators(settings, values, grant, risk)
    # Existing hooks: preserved process-local callbacks, not a second issuer.
    from .audit import AuditEvent, AuditLogger, utc_timestamp
    from .build_identity import runner_mcp_build_identity
    audit = AuditLogger(
        settings.audit_log, build_identity=runner_mcp_build_identity(
            proof.build_version, source_revision=proof.source_revision,
        ),
    )
    def record(action: str, success: bool = True) -> None:
        audit.append(AuditEvent(
            grant.operation_id, action, "runner-mcp", "local-owner",
            "completed" if success else "failed", utc_timestamp(),
        ))
    hooks = ExistingUpdateHooks(
        task_start=lambda *_: record("taak.start"),
        action_before=lambda *_: record("actie.voor"),
        action_after=lambda _job, _target, ok: record("actie.na", ok),
        task_end=lambda _job, _target, ok: record("taak.einde", ok),
    )
    outbox = LocalPulseOutbox(config_dir)
    pulse_sender = None
    if "fabric" in values.get("RUNNER_MCP_UPDATE_COORDINATORS", "none").split(","):
        # Deliver the just-appended intent through the SAME configured Fabric
        # transport before asking that Fabric to decide on it. No second
        # sender, endpoint or credential is created; offline remains safe.
        from .local_fabric_observer import configured_fabric_pulse_sender
        pulse_sender = configured_fabric_pulse_sender(config_dir)
    manager = None

    def execute(granted: LocalReleaseApproval, job_id: str) -> LocalExecutionReadback:
        if manager is None or granted.operation_id != job_id:
            raise LocalCutoverError("local update job binding unavailable")
        def native(grant: LocalReleaseApproval) -> bool:
            return run_independent_local_update(
                manager=manager, approval=grant,
                previous_proof=proof, previous_service=original_service,
                previous_slot=prior, unit_dropin=dropin,
                admission_guard_held=True,
                read_active=lambda: current_loaded_service(
                    config_dir=config_dir,
                    expected_commit=grant.target_commit,
                    expected_version=grant.target_version,
                    expected_manifest=(
                        # Determine the manifest from the ACTUAL prepared
                        # target slot, never a guess or target wheel digest.
                        _target_manifest_digest(prior.parent / grant.target_commit)
                    ),
                ),
                read_restored=lambda: current_loaded_service(
                    config_dir=config_dir,
                    expected_commit=proof.source_revision,
                    expected_version=proof.build_version,
                    expected_manifest=proof.manifest_sha256,
                    timeout_seconds=30,
                ),
            )
        done = run_coordinated_local_update(
            approval=granted, risk=risk, hooks=hooks, outbox=outbox,
            pulse=lambda phase, candidate: _pulse_for(
                phase, candidate, config_dir=config_dir, risk=risk,
            ),
            hold_new_jobs=lambda: local_update_admission_hold(
                config_dir, granted.operation_id,
            ),
            execute_independent=native,
            coordinators=coordinators,
            flush_outbox=(
                (lambda: outbox.flush(pulse_sender))
                if pulse_sender is not None else None
            ),
        )
        return LocalExecutionReadback(
            operation_id=job_id, target_commit=granted.target_commit,
            activation_verified=done, health_verified=done,
            durable_ack_verified=done,
        )

    manager = _local_self_update_manager(
        config_dir, enable_tests=True,
        local_approved_execution=make_local_approved_binding(
            config_dir, proof_reader=_starter_proof, execute=execute,
        ),
        active_revision_provider=lambda: (
            _starter_proof().source_revision if _starter_proof() else None
        ),
    )
    # Calls the EXISTING SelfUpdateManager. A new task ID is NOT fabricated:
    # B2 uses the root-grant's nonreplayable operation ID.
    submitted = manager.start(grant.target_commit)
    job_id = submitted["job_id"]
    deadline = time.monotonic() + 1800
    while time.monotonic() < deadline:
        status = manager.status(job_id)
        if status["state"] == "completed":
            return True
        if status["state"] == "failed":
            from .local_release_execution import verified_failed_before_cutover
            if verified_failed_before_cutover(
                config_dir=config_dir, approval=grant, previous_proof=proof,
                source_root=manager._project_config().root,
                unit_dropin=dropin,
                read_original=lambda: current_loaded_service(
                    config_dir=config_dir,
                    expected_commit=proof.source_revision,
                    expected_version=proof.build_version,
                    expected_manifest=proof.manifest_sha256,
                    timeout_seconds=12,
                ),
            ):
                return "failed-before-cutover"
            if verified_failed_local_rollback(
                config_dir, grant, proof,
                unit_dropin=dropin, source_root=manager._project_config().root,
            ):
                # The job remains durably FAILED. This is safe timer
                # termination after a separately verified OLD restore,
                # never a successful update or a fabricated target ACK.
                return False
            raise LocalCutoverError("failed local update rollback UNVERIFIED")
        if status["state"] == "interrupted":
            raise LocalCutoverError("interrupted local update recovery required")
        time.sleep(0.5)
    raise LocalCutoverError("local self-update job not terminal within bounded deadline")


def _target_manifest_digest(root: Path) -> str:
    """Reading published target manifest does not prove a running process."""
    try:
        data = (root / "release-manifest.json").read_bytes()
        if not 0 < len(data) < 4096:
            raise ValueError("manifest length invalid")
        import hashlib
        return hashlib.sha256(data).hexdigest()
    except (OSError, ValueError) as exc:
        raise LocalCutoverError("published target manifest unavailable") from exc



def trigger_existing_local_starter(commit: str) -> dict[str, str]:
    """MCP's optional manual trigger ONLY starts the already installed timer's service.

    The root-grant and exact target are re-read; the existing oneshot then
    calls the ORIGINAL SelfUpdateManager.start, independently from the server.
    Triggering is not installing and never claims a completed result.
    """
    if type(commit) is not str or _COMMIT.fullmatch(commit) is None:
        raise LocalCutoverError("local starter target revision invalid")
    grant = read_local_release_approval()
    if grant is None or grant.target_commit != commit:
        raise LocalCutoverError("root-approved target not available")
    if not local_systemd_starter_ready():
        raise LocalCutoverError("existing local update timer unavailable")
    try:
        job = subprocess.run(
            ["systemctl", "--user", "--no-block", "start", STARTER_UNIT],
            capture_output=True, text=True, timeout=30, check=False,
        )
        if job.returncode != 0:
            raise LocalCutoverError("existing local starter could not be signalled")
    except (OSError, subprocess.SubprocessError) as exc:
        raise LocalCutoverError("existing local starter unavailable") from exc
    return {
        "state": "scheduled", "job_id": grant.operation_id,
        "commit": grant.target_commit,
        "execution_verified": "false",
    }



def _running_starter_unit_properties(properties: dict[str, str]) -> bool:
    """Distinguish a *running* Type=oneshot from a queued/finished unit.

    A real systemd Type=oneshot is 'activating/start' for its entire
    ExecStart invocation, not 'active'. The previous active-only check
    misclassified a healthy in-flight native cutover as INTERRUPTED when
    the target server constructed its new SelfUpdateManager, causing the
    next timer tick to roll back an already running approved operation.
    """
    if properties.get("Id") != STARTER_UNIT:
        return False
    state = properties.get("ActiveState")
    phase = properties.get("SubState")
    def running_pid(key: str) -> bool:
        raw = properties.get(key, "")
        return raw.isascii() and raw.isdecimal() and int(raw) > 1

    # Empirical real-user-systemd B5: Type=oneshot has ActiveState=activating,
    # SubState=start, MainPID>1 and ControlPID=0 on the CI host. Other
    # supported systemd generations may report the ExecStart process under
    # ControlPID instead. Accept either *process-bearing* field, never an
    # enabled/queued/start-pre/exited unit without a valid running PID.
    if state == "activating" and phase == "start":
        return running_pid("ControlPID") or running_pid("MainPID")
    return state == "active" and phase == "running" and running_pid("MainPID")


def local_starter_oneshot_active() -> bool:
    """Read-only authoritative evidence of an executing user-systemd starter.

    Never treat merely 'enabled', 'queued', 'start-pre' or an exited oneshot
    as authority to suppress crash recovery. A process-bearing active or
    activating/start unit is required.
    """
    try:
        job = subprocess.run(
            [
                "systemctl", "--user", "show",
                "-p", "Id", "-p", "ActiveState", "-p", "SubState",
                "-p", "ControlPID", "-p", "MainPID", STARTER_UNIT,
            ],
            capture_output=True, text=True, timeout=5, check=False,
        )
        if job.returncode != 0 or len(job.stdout) > 512:
            if os.environ.get("RUNNER_MCP_B5_CI_DIAGNOSTIC") == "1":
                print("B5_CI_STARTER_OBSERVATION=manager_query_rejected", flush=True)
            return False
        properties: dict[str, str] = {}
        for line in job.stdout.splitlines():
            key, eq, value = line.partition("=")
            if not eq or not key or key in properties:
                return False
            properties[key] = value
        observed = _running_starter_unit_properties(properties)
        if os.environ.get("RUNNER_MCP_B5_CI_DIAGNOSTIC") == "1":
            state = properties.get("ActiveState")
            sub = properties.get("SubState")
            print("B5_CI_STARTER_OBSERVATION=" + repr({
                "active_state": state if state in {
                    "activating", "active", "inactive", "failed"
                } else "other",
                "sub_state": sub if sub in {
                    "start", "start-pre", "running", "dead", "exited"
                } else "other",
                "control_pid_present": properties.get("ControlPID", "0").isdecimal()
                and int(properties.get("ControlPID", "0")) > 1,
                "main_pid_present": properties.get("MainPID", "0").isdecimal()
                and int(properties.get("MainPID", "0")) > 1,
                "starter_execution_verified": observed,
            }), flush=True)
        return observed
    except (OSError, subprocess.SubprocessError):
        return False
