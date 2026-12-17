from __future__ import annotations

import argparse
import getpass
import os
import secrets
import socket
import sys
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from urllib.parse import urlsplit

import uvicorn

from .active_build_provenance import ActiveBuildOwnerInputs
from .agent_bus_worker import (
    agent_bus_convergence_status,
    agent_bus_worker_preflight,
    run_agent_bus_worker_process,
)
from .approval_manager import ApprovalError, ApprovalManager
from .autostart import (
    MANAGED_MARKER,
    TUNNEL_UNIT,
    AutostartError,
    configured_autostart_components,
    default_user_unit_dir,
    has_managed_user_units,
    install_user_services,
    plan_cron_to_systemd,
    remove_user_services,
    systemd_user_available,
    user_service_status,
)
from .autostart_activation import AutostartActivationPermit
from .bewind_disposable_bootstrap import BewindDisposableBootstrapRestorer
from .bewind_worker_qualification_policy import (
    BewindWorkerQualificationPolicyConfigurator,
)
from .ci_runner_cron import (
    CIRunnerCronError,
    ci_runner_cron_status,
    install_ci_runner_cron,
    remove_ci_runner_cron,
)
from .ci_runner_enrollment import CIRunnerEnrollmentManager
from .ci_runner_github import CIRunnerGitHubController
from .ci_runner_lifecycle import (
    CIRunnerLifecycleError,
    parse_ci_runner_specs,
)
from .ci_runner_supervisor import (
    CIRunnerSupervisor,
    CIRunnerSupervisorError,
)
from .completion_delivery import (
    CompletionDeliveryError,
    CompletionNotifierRuntime,
    completion_notifier_status,
    configure_github_issue_notifier,
    remove_completion_notifier,
)
from .config_manager import (
    ConfigManagerError,
    add_database_config,
    add_deployment_config,
    add_migration_config,
    add_project,
    add_service_config,
    add_test_profile,
    agent_bus_config_status,
    configure_agent_bus,
    configure_github_mailbox,
    configure_project_test_capacity,
    github_mailbox_config_status,
    list_database_configs,
    list_deployment_configs,
    list_project_adapters,
    list_projects,
    list_service_configs,
    list_test_profiles,
    project_capabilities,
    remove_agent_bus,
    remove_database_config,
    remove_deployment_config,
    remove_github_mailbox,
    remove_migration_config,
    remove_project,
    remove_service_config,
    remove_test_profile,
    upgrade_agent_bus_local_bridge,
)
from .cron_autostart import (
    cron_available,
    cron_status,
    has_managed_cron,
    install_cron_services,
    remove_cron_services,
    run_cron_component,
)
from .database_manager import DatabaseManager, DatabaseManagerError
from .fabric_agent_qualification import (
    FabricAgentQualificationError,
    run_fabric_agent_qualification_process,
)
from .fabric_bridge import FabricBridgeClient, FabricBridgeConfig, FabricBridgeError
from .fabric_live_overview import (
    FabricLiveOverviewError,
    run_fabric_live_overview_process,
)
from .github_mailbox import GitHubApiSession
from .github_runtime import (
    DEFAULT_HEARTBEAT_SECONDS,
    DEFAULT_POLL_SECONDS,
    GitHubWatcherRuntime,
)
from .github_watcher import GitHubWatcherCursorStore
from .host_integrity import HostIntegrityState, HostRuntimeIntegrityGate
from .host_integrity_linux import LinuxJournalDiagnosticAdapter
from .local_update_starter import local_systemd_starter_ready, run_local_starter_once
from .onboarding import (
    OnboardingError,
    default_config_dir,
    disable_operator_stop,
    enable_operator_stop,
    install_private_configuration,
    load_env_file,
    operator_stop_status,
    prompt_setup_answers,
    read_private_runtime,
    run_doctor,
)
from .plugin_package import (
    PluginPackageError,
    render_http_plugin,
    render_registered_app_plugin,
)
from .retention_preview import RetentionPreviewPlanner
from .retention_pruning import RetentionPruner
from .runtime_smoke import run_autostart_runtime_smoke
from .self_update import SelfUpdateManager, restart_pending_count
from .self_update_candidate_admission import OriginalTargetApproval
from .self_update_install import OriginalCommittedActivation, install_recovery_state
from .server import create_app
from .service_journal import ServiceJournalReader
from .source_control import SourceSynchronizer
from .test_runner import TestRunner
from .tunnel_config_readiness import collect_tunnel_config_readiness
from .tunnel_health_evidence import (
    collect_control_plane_authenticated,
    collect_local_mcp_ready,
    collect_tunnel_runtime_instance_id,
)
from .tunnel_runtime import run_managed_tunnel
from .tunnel_topology import collect_tunnel_topology_evidence
from .tunnel_topology_heartbeat import (
    run_topology_heartbeat_forever,
    run_topology_heartbeat_once,
)


@dataclass(frozen=True, slots=True)
class OriginalOwnerServePort:
    """Trusted in-process seam for the ORIGINAL, independently approved owner.

    Only the original UID/service-manager-owned bootstrap launcher may create
    and supply this object to cmd_serve. Its Python type is NOT authentication:
    the owner's implementation must independently verify its machine principal,
    exact job/target/wheel/RECORD, serving generation, rollback path, SQL/A6/A7
    and durable requester ACK. Never derive it from CLI arguments, env, JSON,
    an MCP request, historical markers or a synthetic test receipt.
    """

    target_approval_reader: Callable[[], OriginalTargetApproval]
    committed_activation_reader: Callable[[], OriginalCommittedActivation]
    # Existing ORIGINAL four-role systemd actor; job/target pinned per effect.
    # The normal public console never creates or receives this callback.
    activation_scheduler: Callable[[str, str], object]
    finalization_registrar: Callable[[Callable[[], dict[str, str]]], bool]
    active_build_owner: ActiveBuildOwnerInputs
    # The SAME authenticated owner can register its already-existing
    # post-bootstrap source/wheel reconciliation callback. Never called by
    # the ordinary CLI, and never an issuer or native GO by itself.
    baseline_reconciliation_registrar: (
        Callable[[Callable[[], dict[str, str]]], bool] | None
    ) = None
    # Delegates metadata effects to the already-existing A7 original
    # paired adoption (#1151), NEVER to local individual JSON writers.
    baseline_metadata_adopter: (
        Callable[[str, str, dict[str, object]], bool] | None
    ) = None


def _qualified_owner_serve_port(
    owner_port: OriginalOwnerServePort | None,
) -> OriginalOwnerServePort | None:
    """Reject incomplete source wiring; actual authority remains owner-owned."""
    if owner_port is None:
        return None
    if (
        type(owner_port) is not OriginalOwnerServePort
        or not callable(owner_port.target_approval_reader)
        or not callable(owner_port.committed_activation_reader)
        or not callable(owner_port.activation_scheduler)
        or not callable(owner_port.finalization_registrar)
        or type(owner_port.active_build_owner) is not ActiveBuildOwnerInputs
        or not callable(owner_port.active_build_owner.independent_owner_verifier)
        or (
            owner_port.baseline_reconciliation_registrar is not None
            and not callable(owner_port.baseline_reconciliation_registrar)
        )
        or (
            owner_port.baseline_metadata_adopter is not None
            and not callable(owner_port.baseline_metadata_adopter)
        )
    ):
        raise OnboardingError("Original authenticated self-update owner port unavailable")
    return owner_port


def package_version() -> str:
    try:
        return version("aifordable-runner-mcp")
    except PackageNotFoundError:
        return "development"


def _config_dir(value: str | None) -> Path:
    return Path(value).expanduser().resolve() if value else default_config_dir()


def _require_removal_confirmation(expected: str, cancellation_error: Exception) -> None:
    confirmation = input(f"Type {expected} to continue: ").strip()
    if confirmation != expected:
        raise cancellation_error


def cmd_setup(args: argparse.Namespace) -> int:
    config_dir = _config_dir(args.config_dir)
    print("Runner MCP setup")
    print()
    print("This wizard creates private local configuration.")
    print("No server-specific values are written to the public Git repository.")
    print()

    answers = prompt_setup_answers()

    print()
    print("Rollback and recovery retention")
    print(f"  Minimum releases kept : {answers.min_releases_to_keep}")
    print(f"  Minimum release age   : {answers.min_release_age_days} days")
    print(f"  Database PITR         : {answers.pitr_retention_days} days")
    print(f"  Pre-migration backups : {answers.pre_migration_backup_days} days")
    print()
    confirmation = input("Type YES to accept these retention settings: ").strip()
    if confirmation != "YES":
        print("Setup cancelled. No configuration was written.")
        return 1

    paths = install_private_configuration(
        config_dir=config_dir,
        answers=answers,
        overwrite=args.overwrite,
        rotate_token=args.rotate_token,
    )

    print()
    print("Configuration created successfully.")
    print("  Private configuration : ready")
    print("  Emergency stop        : inactive")
    print("  Retention policy      : confirmed")
    print("  Test job storage      : ready")
    print(f"  Project               : {answers.project_code}")
    print()
    print("The generated bearer token was stored privately and was not displayed.")
    print("Next: run runner-mcp doctor.")
    if args.show_config_location:
        print(f"Private config location: {paths.config_dir}")
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    config_dir = _config_dir(args.config_dir)
    _, settings, registry = read_private_runtime(config_dir)
    _, guard = operator_stop_status(config_dir)
    status = guard.status()

    print(f"Runner MCP {package_version()}")
    print(f"Mode: {status.mode}")
    print("Emergency stop: " + ("ACTIVE" if status.stop_active else "inactive"))
    print(
        "Retention confirmed: "
        + ("yes" if settings.retention_confirmed else "no")
    )
    print(
        "Retention: "
        f"{settings.retention_policy.min_releases_to_keep} releases / "
        f"{settings.retention_policy.min_release_age_days} days minimum"
    )
    print(f"PITR retention: {settings.retention_policy.pitr_retention_days} days")
    print(
        "Pre-migration backups: "
        f"{settings.retention_policy.pre_migration_backup_days} days"
    )
    print(
        "Test execution: "
        + ("configured" if settings.test_jobs_root is not None else "not configured")
    )
    recovery_state = install_recovery_state(config_dir)
    if recovery_state == "pending":
        print("Self-update install recovery: REQUIRED")
    elif recovery_state == "invalid":
        print("Self-update install recovery: INVALID")
    else:
        print("Self-update install recovery: clear")
    print(f"Projects: {len(registry.projects)}")
    for code in sorted(registry.projects):
        project = registry.projects[code]
        print(f"  - {code}: {project.display_name}")
    return 0


def _managed_tunnel_process_running(config_dir: Path) -> bool:
    managed_cron = has_managed_cron() if cron_available() else False
    managed_systemd = has_managed_user_units()
    if managed_cron and managed_systemd:
        raise AutostartError(
            "multiple managed autostart backends are present; remove one before continuing"
        )

    if managed_cron:
        components = configured_autostart_components(config_dir)
        rows = cron_status(
            config_dir=config_dir,
            components=components,
            executable=(Path(sys.executable).parent / "runner-mcp").resolve(),
        )
        tunnel = next((row for row in rows if row.component == "tunnel"), None)
        return bool(tunnel is not None and tunnel.installed and tunnel.active)

    if managed_systemd:
        unit_path = default_user_unit_dir() / TUNNEL_UNIT
        if not unit_path.exists():
            return False
        if unit_path.is_symlink() or not unit_path.is_file():
            raise AutostartError("managed tunnel unit path is unsafe")
        try:
            content = unit_path.read_text(encoding="utf-8")
        except OSError as exc:
            raise AutostartError("managed tunnel unit could not be inspected") from exc
        if not content.startswith(MANAGED_MARKER + "\n"):
            return False
        tunnel = next(
            (row for row in user_service_status() if row.component == "tunnel"),
            None,
        )
        return bool(tunnel is not None and tunnel.installed and tunnel.active)

    return False



def cmd_bewind_disposable_bootstrap(args: argparse.Namespace) -> int:
    config_dir = _config_dir(args.config_dir)
    paths, _settings, _registry = read_private_runtime(config_dir)
    environment = load_env_file(paths.env_file)
    _stop_path, safety = operator_stop_status(config_dir)

    result = BewindDisposableBootstrapRestorer(
        safety=safety,
        environment=environment,
        config_dir=config_dir,
    ).restore()

    print(f"State: {result['state']}")
    print(f"Worker: {result['workerId']}")
    print(f"Capability: {result['capabilityProfile']}")
    print(f"Generation: {result['generation']}")
    print(f"Qualification: {result['qualificationId']}")
    print("Normal activation enabled: no")
    return 0


def cmd_bewind_worker_policy(args: argparse.Namespace) -> int:
    config_dir = _config_dir(args.config_dir)
    paths, _settings, _registry = read_private_runtime(config_dir)
    environment = load_env_file(paths.env_file)
    _stop_path, safety = operator_stop_status(config_dir)

    result = BewindWorkerQualificationPolicyConfigurator(
        safety=safety,
        environment=environment,
        config_dir=config_dir,
    ).configure()

    print(f"State: {result['state']}")
    print(f"Worker: {result['workerId']}")
    print(f"Capability: {result['capabilityProfile']}")
    print(f"Generation: {result['generation']}")
    print(
        "Agent restart required: "
        + ("yes" if result["agentRestartRequired"] else "no")
    )
    print(
        "Normal activation enabled: "
        + ("yes" if result["normalActivationEnabled"] else "no")
    )
    return 0

def cmd_tunnel_status(args: argparse.Namespace) -> int:
    config_dir = _config_dir(args.config_dir)
    _, settings, _ = read_private_runtime(config_dir)
    process_running = _managed_tunnel_process_running(config_dir)
    local_mcp_ready = (
        collect_local_mcp_ready(config_dir)
        if process_running
        else False
    )
    control_plane_authenticated = (
        collect_control_plane_authenticated(config_dir)
        if local_mcp_ready
        else False
    )

    topology_qualified = False
    probe_fresh_success = False

    if control_plane_authenticated:
        runtime_instance_id = collect_tunnel_runtime_instance_id(config_dir)
        if runtime_instance_id is not None:
            topology = collect_tunnel_topology_evidence(
                config_dir,
                runtime_instance_id=runtime_instance_id,
            )
            topology_qualified = topology.qualified

    if (
        topology_qualified
        and settings.fabric_resource_url is not None
        and settings.fabric_bearer_token is not None
    ):
        try:
            probe_fresh_success = FabricBridgeClient(
                FabricBridgeConfig(
                    endpoint=settings.fabric_resource_url,
                    bearer_token=settings.fabric_bearer_token,
                )
            ).synthetic_probe_fresh_success()
        except (FabricBridgeError, ValueError):
            probe_fresh_success = False

    result = collect_tunnel_config_readiness(
        config_dir,
        process_running=process_running,
        local_mcp_ready=local_mcp_ready,
        control_plane_authenticated=control_plane_authenticated,
        end_to_end_routable=topology_qualified and probe_fresh_success,
    ).public_dict()
    print(f"Restart config: {result['restart_config']}")
    print(f"Readiness: {result['state']}")
    print(f"Reason: {result['reason']}")
    return 0


def cmd_tunnel_run(args: argparse.Namespace) -> int:
    return run_managed_tunnel(
        _config_dir(args.config_dir),
        port=args.port,
    )


def cmd_doctor(args: argparse.Namespace) -> int:
    checks = run_doctor(_config_dir(args.config_dir))
    width = max((len(check.name) for check in checks), default=10)

    print("Runner MCP doctor")
    print()
    for check in checks:
        print(f"{check.status:4}  {check.name:<{width}}  {check.detail}")

    failed = sum(check.failed for check in checks)
    warned = sum(check.status == "WARN" for check in checks)
    print()
    if failed:
        print(f"Doctor found {failed} failing check(s) and {warned} warning(s).")
        return 2
    print(f"Doctor found no failures ({warned} warning(s)).")
    return 0


def _connectivity_category(resource_url: str) -> str:
    parsed = urlsplit(resource_url)
    host = (parsed.hostname or "").lower()
    if parsed.scheme in {"http", "https"} and host in {
        "localhost",
        "127.0.0.1",
        "::1",
    }:
        return "loopback"
    if parsed.scheme == "https" and host:
        return "https_external_identity"
    return "unsafe_non_loopback_http"


def cmd_guide(args: argparse.Namespace) -> int:
    config_dir = _config_dir(args.config_dir)
    _, settings, registry = read_private_runtime(config_dir)
    _, guard = operator_stop_status(config_dir)
    stop_active = guard.status().stop_active

    databases = {row["project"]: row for row in list_database_configs(config_dir)}
    deployments = {row["project"]: row for row in list_deployment_configs(config_dir)}

    print("Runner MCP guide")
    print()
    if stop_active:
        print("Emergency stop is ACTIVE; mutating actions are currently blocked.")
        print()

    connectivity = _connectivity_category(settings.resource_url)
    print("Connectivity:")
    print(f"- category: {connectivity}")
    if connectivity == "loopback":
        print("- local loopback is ready for same-host evaluation.")
        print(
            "- remote use: prefer an outbound private MCP tunnel where supported, "
            "or an externally managed HTTPS reverse proxy to loopback."
        )
    elif connectivity == "https_external_identity":
        print(
            "- setup records external HTTPS identity only; it does not open a bind, "
            "install TLS, edit DNS/firewalls, or configure a proxy/tunnel."
        )
        print(
            "- remote use: prefer an outbound private MCP tunnel for private access, "
            "or terminate TLS in an externally managed reverse proxy."
        )
    else:
        print("- external plaintext/non-HTTP(S) identity is unsupported.")
        print("- correct the private configuration before any remote use.")
    print("- verify after connectivity changes: runner-mcp doctor")
    print()

    print("Configured projects:")
    for code in sorted(registry.projects):
        project = registry.projects[code]
        profiles = list_test_profiles(config_dir, project=code)
        services = list_service_configs(config_dir, project=code)
        database = databases.get(code, {})
        deployment = deployments.get(code, {})

        print(f"- {code}: {project.display_name}")
        print(f"  adapter: {project.adapter}")

        if profiles:
            names = ", ".join(profile["name"] for profile in profiles)
            print(f"  test profiles: {names}")
        elif project.adapter == "python":
            print("  test profiles: not configured")
            print(f"    next: runner-mcp test-profile add {code} unit --preset auto")
        else:
            print("  test profiles: not configured")
            print(
                "    next: runner-mcp test-profile add "
                f"{code} NAME --preset custom --executable /absolute/path/to/tool"
            )

        if services:
            aliases = ", ".join(service["name"] for service in services)
            print(f"  staging services: {aliases}")
        else:
            print("  staging services: not configured (optional)")
            print(
                "    next: runner-mcp service-config add "
                f"{code} ALIAS --unit USER.service"
            )

        if database.get("configured"):
            migration_state = (
                "configured"
                if database.get("migrations_configured")
                else "not configured"
            )
            print(f"  PostgreSQL: configured; migrations: {migration_state}")
        else:
            print("  PostgreSQL: not configured (optional)")
            print(f"    next: runner-mcp database-config add {code}")

        if deployment.get("configured"):
            print("  staging deployment: configured")
        elif services:
            service_alias = services[0]["name"]
            print("  staging deployment: not configured (optional)")
            print(
                "    next: runner-mcp deployment-config add "
                f"{code} --release-root /private/path --service {service_alias}"
            )
        else:
            print("  staging deployment: not configured (optional)")

    print()
    print("Before serving: runner-mcp doctor")
    print("Start locally: runner-mcp serve")
    print(
        "High-risk migration/deploy/rollback actions require a short-lived "
        "approval that is approved locally."
    )
    print("More help: QUICKSTART.md and docs/USING_AND_EXTENDING.md")
    return 0


def cmd_emergency_stop(args: argparse.Namespace) -> int:
    config_dir = _config_dir(args.config_dir)

    if args.stop_action == "on":
        enable_operator_stop(config_dir)
        print("Emergency stop is ACTIVE.")
        print(
            "New operator actions are blocked; "
            "read-only and cancel operations remain available."
        )
        return 0

    if args.stop_action == "status":
        _, guard = operator_stop_status(config_dir)
        status = guard.status()
        print("ACTIVE" if status.stop_active else "inactive")
        return 0

    if args.stop_action == "off":
        print("Clearing the emergency stop re-enables operator actions.")
        confirmation = input("Type UNLOCK to continue: ").strip()
        disable_operator_stop(config_dir, confirmation=confirmation)
        print("Emergency stop is inactive.")
        return 0

    raise OnboardingError("Unknown emergency-stop action")


def cmd_project(args: argparse.Namespace) -> int:
    config_dir = _config_dir(args.config_dir)

    if args.project_action == "list":
        projects = list_projects(config_dir)
        for project in projects:
            adapter = project.get("adapter", "generic")
            print(
                f"{project['code']}: {project['name']} "
                f"({project['repository']}), adapter={adapter}"
            )
        return 0

    if args.project_action == "add":
        display_name = args.name or input("Project display name: ").strip()
        repository = args.repository or input("Git repository (owner/name): ").strip()
        root_value = args.root or input("Project folder: ").strip()
        if not display_name or not repository or not root_value:
            raise ConfigManagerError("Project name, repository and folder are required")

        result = add_project(
            config_dir,
            code=args.code,
            display_name=display_name,
            repository=repository,
            root=Path(root_value),
            adapter=args.adapter,
        )
        print(f"Project added: {result['code']} ({result['name']})")
        return 0

    if args.project_action == "capacity":
        result = configure_project_test_capacity(
            config_dir,
            project=args.code,
            max_parallel_tests=args.max_parallel_tests,
            max_queued_tests=args.max_queued_tests,
        )
        print(
            f"Project test capacity updated: {result['project']} "
            f"(parallel={result['max_parallel_tests']}, "
            f"queued={result['max_queued_tests']})"
        )
        return 0

    if args.project_action == "remove":
        expected = f"REMOVE {args.code}"
        _require_removal_confirmation(
            expected,
            ConfigManagerError("Project removal cancelled"),
        )
        remove_project(config_dir, code=args.code)
        print(f"Project removed: {args.code}")
        return 0

    raise ConfigManagerError("Unknown project action")


def cmd_adapter(args: argparse.Namespace) -> int:
    if args.adapter_action == "list":
        for adapter in list_project_adapters():
            tests = ",".join(adapter["test_presets"]) or "none"
            migrations = ",".join(adapter["migration_presets"]) or "none"
            print(
                f"{adapter['id']}: {adapter['name']}; "
                f"tests={tests}; migrations={migrations}"
            )
        return 0

    if args.adapter_action == "inspect":
        result = project_capabilities(
            _config_dir(args.config_dir),
            project=args.project,
        )
        print(f"Project: {result['project']}")
        print(f"Adapter: {result['adapter']} ({result['adapter_name']})")
        print("Test presets: " + ", ".join(result["test_presets"]))
        print("Migration presets: " + ", ".join(result["migration_presets"]))
        inspection = result["inspection"]
        for key in sorted(inspection):
            print(f"{key}: {inspection[key]}")
        return 0

    raise ConfigManagerError("Unknown adapter action")


def cmd_test_profile(args: argparse.Namespace) -> int:
    config_dir = _config_dir(args.config_dir)

    if args.profile_action == "list":
        profiles = list_test_profiles(config_dir, project=args.project)
        if not profiles:
            print("No test profiles configured.")
            return 0
        for profile in profiles:
            print(
                f"{profile['name']}: timeout={profile['timeout_seconds']}s, "
                f"log_limit={profile['max_log_bytes']} bytes, "
                f"runtime={profile.get('runtime', 'default')}, "
                f"parallel_safe={str(profile['parallel_safe']).lower()}"
            )
        return 0

    if args.profile_action == "add":
        executable = Path(args.executable) if args.executable else None
        result = add_test_profile(
            config_dir,
            project=args.project,
            name=args.name,
            preset=args.preset,
            executable=executable,
            arguments=args.arg,
            cwd=args.cwd,
            timeout_seconds=args.timeout,
            max_log_bytes=args.max_log_bytes,
            env_passthrough=args.env,
            runtime=args.runtime,
            parallel_safe=args.parallel_safe,
        )
        print(
            f"Test profile added: {result['name']} "
            f"(timeout {result['timeout_seconds']}s)"
        )
        return 0

    if args.profile_action == "remove":
        expected = f"REMOVE {args.name}"
        _require_removal_confirmation(
            expected,
            ConfigManagerError("Test-profile removal cancelled"),
        )
        remove_test_profile(
            config_dir,
            project=args.project,
            name=args.name,
        )
        print(f"Test profile removed: {args.name}")
        return 0

    raise ConfigManagerError("Unknown test-profile action")


def cmd_service_config(args: argparse.Namespace) -> int:
    config_dir = _config_dir(args.config_dir)

    if args.service_config_action == "list":
        services = list_service_configs(config_dir, project=args.project)
        if not services:
            print("No services configured.")
            return 0
        for service in services:
            allowed = [
                action
                for action, enabled in (
                    ("start", service["can_start"]),
                    ("stop", service["can_stop"]),
                    ("restart", service["can_restart"]),
                    ("log-read", service["log_read"]),
                )
                if enabled
            ]
            actions = ",".join(allowed) if allowed else "read-only"
            health = "health-check" if service["health_check"] else "no-health-check"
            print(f"{service['name']}: {actions}, {health}")
        return 0

    if args.service_config_action == "add":
        result = add_service_config(
            config_dir,
            project=args.project,
            name=args.name,
            unit=args.unit,
            health_url=args.health_url,
            allow_start=args.allow_start,
            allow_stop=args.allow_stop,
            allow_restart=args.allow_restart,
            allow_log_read=args.allow_log_read,
        )
        print(f"Service alias added: {result['name']}")
        return 0

    if args.service_config_action == "remove":
        expected = f"REMOVE {args.name}"
        _require_removal_confirmation(
            expected,
            ConfigManagerError("Service removal cancelled"),
        )
        remove_service_config(
            config_dir,
            project=args.project,
            name=args.name,
        )
        print(f"Service alias removed: {args.name}")
        return 0

    raise ConfigManagerError("Unknown service-config action")


def _local_service_journal_reader(config_dir: Path) -> ServiceJournalReader:
    paths, _settings, registry = read_private_runtime(config_dir)
    values = load_env_file(paths.env_file)

    private_paths = {
        str(paths.config_dir),
        str(paths.env_file),
        str(paths.projects_file),
        str(paths.stop_file),
        str(paths.jobs_dir),
        str(paths.database_backups_dir),
        str(paths.deployment_jobs_dir),
        str(paths.migration_jobs_dir),
        str(paths.approvals_dir),
        str(paths.audit_log),
    }
    secret_values: set[str] = set()
    for value in values.values():
        if not value:
            continue
        if Path(value).is_absolute():
            private_paths.add(value)
        elif len(value) >= 8:
            secret_values.add(value)

    return ServiceJournalReader(
        registry=registry,
        secret_values=secret_values,
        private_paths=private_paths,
    )


def cmd_service_log(args: argparse.Namespace) -> int:
    config_dir = _config_dir(args.config_dir)
    result = _local_service_journal_reader(config_dir).tail(
        args.project,
        args.service,
        lines=args.lines,
    )
    print(f"Service journal: {result['project']}/{result['service']}")
    print(
        f"Lines: {result['line_count']}; "
        f"truncated: {'yes' if result['truncated'] else 'no'}"
    )
    content = str(result["content"])
    if content:
        print(content, end="" if content.endswith("\n") else "\n")
    return 0


def cmd_database_config(args: argparse.Namespace) -> int:
    config_dir = _config_dir(args.config_dir)

    if args.database_action == "list":
        rows = list_database_configs(config_dir)
        for row in rows:
            state = "configured" if row["configured"] else "not-configured"
            migrations = (
                "migrations" if row["migrations_configured"] else "no-migrations"
            )
            engine = row["engine"] or "-"
            print(f"{row['project']}: {state}, {engine}, {migrations}")
        return 0

    if args.database_action == "add":
        dsn = getpass.getpass("PostgreSQL connection string (hidden): ").strip()
        result = add_database_config(
            config_dir,
            project=args.project,
            dsn=dsn,
        )
        print(f"Database configured for {result['project']}; credential stored privately.")
        return 0

    if args.database_action == "remove":
        expected = f"REMOVE DATABASE {args.project}"
        _require_removal_confirmation(
            expected,
            ConfigManagerError("Database removal cancelled"),
        )
        remove_database_config(config_dir, project=args.project)
        print(f"Database configuration removed: {args.project}")
        return 0

    raise ConfigManagerError("Unknown database-config action")


def _local_readonly_database_manager(config_dir: Path) -> DatabaseManager:
    _paths, settings, registry = read_private_runtime(config_dir)
    _, safety = operator_stop_status(config_dir)
    return DatabaseManager(
        registry=registry,
        safety=safety,
        backup_root=settings.database_backup_root,
        secret_values={},
        prepare_storage=False,
    )


def _local_retention_preview_planner(
    config_dir: Path,
) -> RetentionPreviewPlanner:
    _paths, settings, registry = read_private_runtime(config_dir)
    _, safety = operator_stop_status(config_dir)
    return RetentionPreviewPlanner(
        registry=registry,
        safety=safety,
        backup_root=settings.database_backup_root,
    )


def _local_retention_pruner(config_dir: Path) -> RetentionPruner:
    paths, settings, registry = read_private_runtime(config_dir)
    _, safety = operator_stop_status(config_dir)
    return RetentionPruner(
        config_dir=paths.config_dir,
        registry=registry,
        safety=safety,
        backup_root=settings.database_backup_root,
    )


def cmd_retention(args: argparse.Namespace) -> int:
    config_dir = _config_dir(args.config_dir)
    if args.retention_action == "preview":
        result = _local_retention_preview_planner(config_dir).preview(args.project)

        print("Retention preview")
        print(f"Project: {result['project']}")
        print(f"Environment: {result['environment']}")
        print("Advisory only: yes")
        print("Deletion authorized: no")

        print("Releases:")
        if not result["releases"]:
            print("  none")
        for row in result["releases"]:
            categories = ",".join(row["categories"]) or "none"
            eligible = "yes" if row["potentially_eligible"] else "no"
            print(
                f"  {row['release_id']}  {row['created_at']}  "
                f"categories={categories}  potentially-eligible={eligible}"
            )

        print("Backups:")
        if not result["backups"]:
            print("  none")
        for row in result["backups"]:
            categories = ",".join(row["categories"]) or "none"
            eligible = "yes" if row["potentially_eligible"] else "no"
            print(
                f"  {row['backup_id']}  {row['kind']}  {row['created_at']}  "
                f"categories={categories}  potentially-eligible={eligible}"
            )

        print("No release, backup or metadata file was changed.")
        return 0

    pruner = _local_retention_pruner(config_dir)
    if args.retention_action == "prune-plan":
        result = pruner.plan(args.project)
        if not result["planned"]:
            print("No release is currently eligible for local pruning.")
            return 0
        print("Retention prune plan")
        print(f"Project: {result['project']}")
        print(f"Plan: {result['plan_id']}")
        print(f"Candidate: {result['candidate_release']}")
        print(f"Created: {result['created_at']}")
        print(f"Expires: {result['expires_at']}")
        print("Single release only: yes")
        print("Backups affected: no")
        print("Execute locally with:")
        print(
            f"  runner-mcp retention prune-release {result['project']} "
            f"{result['plan_id']}"
        )
        return 0

    if args.retention_action == "prune-release":
        plan = pruner.inspect_plan(args.plan_id)
        if plan["project"] != args.project:
            raise RuntimeError("Prune plan does not match this project")
        phrase = f"PRUNE RELEASE {args.project} {plan['candidate_release']}"
        print("This permanently removes exactly one already-eligible staging release.")
        print("No backup will be deleted.")
        confirmation = input(f"Type {phrase} to continue: ").strip()
        result = pruner.execute(
            args.project,
            args.plan_id,
            confirmation=confirmation,
        )
        print(
            "Release pruning completed: "
            f"project={result['project']} release={result['release_id']}"
        )
        print("Backups affected: no")
        return 0

    raise RuntimeError("Unknown retention action")


def cmd_database(args: argparse.Namespace) -> int:
    config_dir = _config_dir(args.config_dir)
    if args.database_action == "restore-plan":
        result = _local_readonly_database_manager(config_dir).restore_preflight(
            args.project,
            args.backup_id,
        )
        print("Database restore preflight")
        print(f"Project: {result['project']}")
        print(f"Backup: {result['backup_id']}")
        print(f"State: {result['preflight_state']}")
        print("Eligible: " + ("yes" if result["eligible"] else "no"))
        if result["eligible"]:
            print(f"Kind: {result['kind']}")
            print(f"Created: {result['created_at']}")
            print(f"Size: {result['size_bytes']} bytes")
            print(f"Engine: {result['engine']}")
            print("Archive: parseable")
        print("No database restore was performed.")
        return 0

    raise DatabaseManagerError("Unknown database action")


def cmd_migration_config(args: argparse.Namespace) -> int:
    config_dir = _config_dir(args.config_dir)

    if args.migration_action == "add":
        status_executable = (
            Path(args.status_executable) if args.status_executable else None
        )
        apply_executable = (
            Path(args.apply_executable) if args.apply_executable else None
        )
        result = add_migration_config(
            config_dir,
            project=args.project,
            preset=args.preset,
            dsn_target_env=args.dsn_target_env,
            status_executable=status_executable,
            status_arguments=args.status_arg,
            apply_executable=apply_executable,
            apply_arguments=args.apply_arg,
            cwd=args.cwd,
            timeout_seconds=args.timeout,
        )
        print(
            f"Migration profile configured for {result['project']} "
            f"({result['preset']})."
        )
        return 0

    if args.migration_action == "remove":
        expected = f"REMOVE MIGRATIONS {args.project}"
        _require_removal_confirmation(
            expected,
            ConfigManagerError("Migration-profile removal cancelled"),
        )
        remove_migration_config(config_dir, project=args.project)
        print(f"Migration profile removed: {args.project}")
        return 0

    raise ConfigManagerError("Unknown migration-config action")


def cmd_deployment_config(args: argparse.Namespace) -> int:
    config_dir = _config_dir(args.config_dir)

    if args.deployment_action == "list":
        rows = list_deployment_configs(config_dir)
        for row in rows:
            state = "configured" if row["configured"] else "not-configured"
            tests = ",".join(row["required_tests"]) or "no-required-tests"
            migrations = "migrations" if row["run_migrations"] else "no-migrations"
            service = row["service"] or "-"
            print(f"{row['project']}: {state}, service={service}, {tests}, {migrations}")
        return 0

    if args.deployment_action == "add":
        result = add_deployment_config(
            config_dir,
            project=args.project,
            release_root=Path(args.release_root),
            service=args.service,
            required_tests=args.require_test,
            run_migrations=args.run_migrations,
            activation_timeout_seconds=args.activation_timeout,
        )
        print(f"Staging deployment configured for {result['project']}.")
        return 0

    if args.deployment_action == "remove":
        expected = f"REMOVE DEPLOYMENT {args.project}"
        _require_removal_confirmation(
            expected,
            ConfigManagerError("Deployment configuration removal cancelled"),
        )
        remove_deployment_config(config_dir, project=args.project)
        print(
            f"Deployment configuration removed: {args.project}. "
            "Existing release data was preserved."
        )
        return 0

    raise ConfigManagerError("Unknown deployment-config action")


def _approval_manager(config_dir: Path) -> ApprovalManager:
    _, settings, _ = read_private_runtime(config_dir)
    if settings.approval_root is None:
        raise ApprovalError("Human approval storage is not configured")
    return ApprovalManager(
        root=settings.approval_root,
        ttl_seconds=settings.approval_ttl_seconds,
    )


def _print_approval(plan: dict) -> None:
    print(f"Approval: {plan['approval_id']}")
    print(f"Action: {plan['action']}")
    print(f"Project: {plan['project']}")
    print(f"State: {plan['state']}")
    print(f"Expires: {plan['expires_at']}")
    summary = plan.get("summary") or {}
    if summary:
        print("Summary:")
        for key in sorted(summary):
            print(f"  {key}: {summary[key]}")


def cmd_approval(args: argparse.Namespace) -> int:
    approvals = _approval_manager(_config_dir(args.config_dir))

    if args.approval_action == "list":
        plans = approvals.list_recent(limit=args.limit)
        if not plans:
            print("No approval plans found.")
            return 0
        for plan in plans:
            print(
                f"{plan['approval_id']}  {plan['state']}  "
                f"{plan['action']}  {plan['project']}  expires={plan['expires_at']}"
            )
        return 0

    if args.approval_action == "status":
        _print_approval(approvals.status(args.approval_id))
        return 0

    if args.approval_action == "approve":
        plan = approvals.status(args.approval_id)
        if plan["state"] != "pending":
            raise ApprovalError("Approval is not pending")
        _print_approval(plan)
        phrase = f"APPROVE {args.approval_id[:8]}"
        print()
        confirmation = input(f"Type {phrase} to approve this one action: ").strip()
        if confirmation != phrase:
            raise ApprovalError("Approval cancelled")
        approved = approvals.approve(args.approval_id)
        print(f"Approved until {approved['expires_at']}. This approval is single-use.")
        return 0

    raise ApprovalError("Unknown approval action")


def _format_autostart_role_status(item, *, prefix: str = "") -> str:
    """Toon alleen vaste rolclaims, nooit private bron-, unit- of procespaden."""
    return (
        f"{prefix}{item.component}: "
        f"installed={'yes' if item.installed else 'no'}, "
        f"enabled={'yes' if item.enabled else 'no'}, "
        f"active={'yes' if item.active else 'no'}"
    )


def _print_autostart_rows(backend: str, rows) -> None:
    print(f"backend: {backend}")
    for item in rows:
        print(_format_autostart_role_status(item))


def _autostart_activation_preflight(
    config_dir: Path,
    executable: Path,
) -> tuple[str, AutostartActivationPermit | None]:
    _, guard = operator_stop_status(config_dir)
    if guard.status().stop_active:
        return "emergency_stop_active", None

    if install_recovery_state(config_dir) != "clear":
        return "install_recovery_blocked", None

    try:
        if restart_pending_count(config_dir):
            return "self_update_restart_pending", None
    except RuntimeError:
        return "self_update_restart_pending", None

    runtime_ok = run_autostart_runtime_smoke(
        python_executable=Path(sys.executable),
        runner_mcp_executable=executable,
    )
    integrity = HostRuntimeIntegrityGate(
        diagnostics=LinuxJournalDiagnosticAdapter(),
    ).evaluate(runtime_smoke_passed=runtime_ok)
    if integrity is not HostIntegrityState.CLEAR:
        return integrity.value, None

    return "autostart_activation_clear", AutostartActivationPermit.clear()


def cmd_ci_runner(args: argparse.Namespace) -> int:
    config_dir = _config_dir(args.config_dir)
    paths, _settings, _registry = read_private_runtime(config_dir)
    values = load_env_file(paths.env_file)
    try:
        specs = parse_ci_runner_specs(
            values.get("RUNNER_MCP_CI_RUNNERS_JSON")
        )
    except CIRunnerLifecycleError as exc:
        raise RuntimeError("CI runner private configuration is invalid") from exc

    if args.ci_runner_action == "cron-status":
        result = ci_runner_cron_status(specs=specs).to_payload()
        aliases = ",".join(result["aliases"]) or "-"
        print(
            f"installed={'yes' if result['installed'] else 'no'} "
            f"aliases={aliases}"
        )
        return 0

    if args.ci_runner_action == "cron-install":
        executable = (Path(sys.executable).parent / "runner-mcp").resolve()
        result = install_ci_runner_cron(
            executable=executable,
            config_dir=config_dir,
            specs=specs,
        ).to_payload()
        aliases = ",".join(result["aliases"])
        print(f"installed=yes aliases={aliases}")
        return 0

    if args.ci_runner_action == "cron-remove":
        _require_removal_confirmation(
            "REMOVE CI RUNNER CRON",
            CIRunnerCronError("CI runner cron removal cancelled"),
        )
        removed = remove_ci_runner_cron()
        print(f"removed={'yes' if removed else 'no'}")
        return 0

    spec = specs.get(args.alias)
    if spec is None:
        raise RuntimeError("Unknown or disabled CI runner")

    if args.ci_runner_action == "enroll":
        # Runner enrollment needs elevated repository Actions administration.
        # Never silently reuse the normal mailbox/transport token for it.
        github_token = values.get("RUNNER_MCP_CI_RUNNER_ADMIN_TOKEN", "").strip()
        if not github_token:
            raise RuntimeError("CI runner enrollment is not configured")
        mailbox_token = values.get("RUNNER_MCP_GITHUB_TOKEN", "").strip()
        if mailbox_token and secrets.compare_digest(github_token, mailbox_token):
            raise RuntimeError("CI runner enrollment requires distinct credentials")
        manager = CIRunnerEnrollmentManager(
            github=CIRunnerGitHubController(
                GitHubApiSession(token=github_token)
            ),
            environment=values,
        )
        result = manager.enroll(spec).to_payload()
        print(
            f"alias={result['alias']} "
            f"state={result['state']} "
            f"registered={'yes' if result['registered'] else 'no'} "
            f"online={'yes' if result['online'] else 'no'} "
            f"busy={'yes' if result['busy'] else 'no'}"
        )
        return 0

    supervisor = CIRunnerSupervisor(environment=values)

    if args.ci_runner_action == "status":
        result = supervisor.status(spec).to_payload()
        print(
            f"alias={result['alias']} "
            f"registered={'yes' if result['registered'] else 'no'} "
            f"active={'yes' if result['active'] else 'no'}"
        )
        return 0

    if args.ci_runner_action == "run":
        supervisor.run_once(spec)
        return 0

    raise CIRunnerSupervisorError("unknown CI runner action")


def cmd_autostart(args: argparse.Namespace) -> int:
    config_dir = _config_dir(args.config_dir)
    executable = (Path(sys.executable).parent / "runner-mcp").resolve()

    if args.autostart_action == "cron-run":
        return run_cron_component(
            config_dir=config_dir,
            executable=executable,
            component=args.component,
            port=args.port,
        )

    if args.autostart_action == "preflight":
        state, activation_permit = _autostart_activation_preflight(
            config_dir,
            executable,
        )
        if activation_permit is None:
            print(f"Autostart activation: blocked ({state})")
            return 2
        print(f"Autostart activation: ready ({state})")
        return 0

    if args.autostart_action == "plan":
        # Refuse to probe another owner or host. These local names are only
        # bounded consistency checks, not issuer identity or wheel attestation.
        observed_hostname = socket.gethostname().split(".", 1)[0]
        observed_uid = os.getuid()
        if (
            args.expected_hostname != observed_hostname
            or args.expected_uid != observed_uid
            or args.expected_uid <= 0
        ):
            print("migration_plan=WAIT")
            print("reason=host_or_uid_mismatch")
            print("cutover_authorized=no")
            return 0

        components = configured_autostart_components(config_dir)
        cron_present = cron_available()
        cron_managed = has_managed_cron() if cron_present else False
        rows = (
            tuple(
                cron_status(
                    config_dir=config_dir,
                    components=components,
                    executable=executable,
                    port=args.expected_port,
                )
            )
            if cron_managed
            else ()
        )
        manager_reachable = systemd_user_available()
        unit_rows = tuple(user_service_status())
        plan = plan_cron_to_systemd(
            component=args.component,
            expected_hostname=args.expected_hostname,
            expected_uid=args.expected_uid,
            observed_hostname=observed_hostname,
            observed_uid=observed_uid,
            configured_components=components,
            cron_managed=cron_managed,
            cron_rows=rows,
            systemd_rows=unit_rows,
            systemd_manager_reachable=manager_reachable,
        )
        print(f"migration_plan={plan.state}")
        print(f"component={plan.component}")
        print(f"reason={plan.reason_code}")
        print(f"cron_installed={'yes' if plan.cron_installed else 'no'}")
        print(f"systemd_user_manager={'yes' if plan.systemd_manager_reachable else 'no'}")
        print(f"systemd_units_absent={'yes' if plan.systemd_units_absent else 'no'}")
        print("cutover_authorized=no")
        return 0

    managed_cron = has_managed_cron() if cron_available() else False
    managed_systemd = has_managed_user_units()

    if args.autostart_action == "status":
        if managed_cron and managed_systemd:
            # De algemene reconciler blijft FAIL CLOSED. De operator moet
            # echter beide bestaande rolclaims kunnen bekijken zonder eerst
            # de gevaarlijke configuratie te verwijderen of te veranderen.
            # Dit is een inventaris, geen PID/lock-/bron-/ACK-attestatie.
            components = configured_autostart_components(config_dir)
            cron_rows = tuple(cron_status(
                config_dir=config_dir,
                components=components,
                executable=executable,
            ))
            systemd_rows = tuple(user_service_status())
            # Verzamel BEIDE observaties vóór de eerste uitvoer. Een niet
            # bereikbare systemd-manager mag geen schijnbaar gezonde
            # gedeeltelijke rolstatus achterlaten.
            print("backend: mixed-unqualified")
            print("reason: multiple_managed_backends")
            for prefix, rows in (("cron/", cron_rows), ("systemd-user/", systemd_rows)):
                for item in rows:
                    print(_format_autostart_role_status(item, prefix=prefix))
            print("reconcile_authorized=no")
            print("cutover_authorized=no")
            return 2
        if managed_cron:
            components = configured_autostart_components(config_dir)
            _print_autostart_rows(
                "cron",
                cron_status(
                    config_dir=config_dir,
                    components=components,
                    executable=executable,
                ),
            )
            return 0
        if managed_systemd:
            _print_autostart_rows("systemd-user", user_service_status())
            return 0
        if systemd_user_available():
            _print_autostart_rows("none", user_service_status())
        elif cron_available():
            components = configured_autostart_components(config_dir)
            _print_autostart_rows(
                "none",
                cron_status(
                    config_dir=config_dir,
                    components=components,
                    executable=executable,
                ),
            )
        else:
            print("backend: none")
            for component in (
                "server",
                "tunnel",
                "topology-heartbeat",
                "github-watcher",
                "completion-watcher",
                "agent-bus-worker",
                "fabric-agent-qualification",
                "fabric-live-overview",
            ):
                print(
                    f"{component}: installed=no, enabled=no, active=no"
                )
        return 0

    if args.autostart_action == "install":
        if managed_cron or managed_systemd:
            raise AutostartError(
                "managed autostart is already installed; remove it before changing backend"
            )
        state, activation_permit = _autostart_activation_preflight(
            config_dir,
            executable,
        )
        if activation_permit is None:
            raise AutostartError(f"autostart activation is blocked ({state})")

        backend = args.backend
        if backend == "auto":
            backend = "systemd" if systemd_user_available() else "cron"

        if backend == "systemd":
            if not systemd_user_available():
                raise AutostartError(
                    "systemd user manager is unavailable; use --backend cron"
                )
            installed = install_user_services(
                config_dir,
                executable=executable,
                port=args.port,
                activation_permit=activation_permit,
            )
            print("Runner MCP autostart installed with systemd user services.")
            for unit_name in installed:
                component = unit_name.removeprefix("runner-mcp-").removesuffix(
                    ".service"
                )
                if unit_name == "runner-mcp.service":
                    component = "server"
                print(f"  - {component}")
        else:
            components = configured_autostart_components(config_dir)
            installed = install_cron_services(
                executable=executable,
                config_dir=config_dir,
                components=components,
                port=args.port,
                activation_permit=activation_permit,
            )
            print("Runner MCP autostart installed with managed cron supervision.")
            for component in installed:
                print(f"  - {component}")
        print("No private configuration values were written to the public repository.")
        return 0

    if args.autostart_action == "reconcile":
        if managed_cron and managed_systemd:
            raise AutostartError(
                "multiple managed autostart backends are present; remove one before continuing"
            )
        if not managed_cron and not managed_systemd:
            raise AutostartError(
                "managed autostart is not installed"
            )
        state, activation_permit = _autostart_activation_preflight(
            config_dir,
            executable,
        )
        if activation_permit is None:
            raise AutostartError(f"autostart activation is blocked ({state})")
        if managed_systemd:
            installed = install_user_services(
                config_dir,
                executable=executable,
                port=args.port,
                activation_permit=activation_permit,
            )
            print("Runner MCP autostart reconciled with systemd user services.")
            for unit_name in installed:
                component = unit_name.removeprefix("runner-mcp-").removesuffix(
                    ".service"
                )
                if unit_name == "runner-mcp.service":
                    component = "server"
                print(f"  - {component}")
        else:
            components = configured_autostart_components(config_dir)
            installed = install_cron_services(
                executable=executable,
                config_dir=config_dir,
                components=components,
                port=args.port,
                activation_permit=activation_permit,
            )
            print("Runner MCP autostart reconciled with managed cron supervision.")
            for component in installed:
                print(f"  - {component}")
        return 0

    if args.autostart_action == "remove":
        # De brede verwijderactie is géén rolgebonden M3-rollback. In
        # mixed mode zou zij achtereenvolgens zowel de nog benodigde cron-
        # als systemd-bron wissen. Weiger vóór zelfs de bevestigingsvraag:
        # geen partiële destructieve uitvoering of schijnbare toestemming.
        if managed_cron and managed_systemd:
            raise AutostartError(
                "mixed managed cron/systemd state; blanket autostart removal is forbidden"
            )
        _require_removal_confirmation(
            "REMOVE RUNNER MCP AUTOSTART",
            AutostartError("autostart removal cancelled"),
        )

        removed_count = 0
        if managed_cron:
            removed_count += int(remove_cron_services())
        if managed_systemd:
            removed_count += len(remove_user_services())
        print(f"Removed {removed_count} Runner MCP autostart backend(s).")
        return 0

    raise AutostartError("unknown autostart action")


def cmd_topology_heartbeat(args: argparse.Namespace) -> int:
    config_dir = _config_dir(args.config_dir)
    if args.topology_heartbeat_action == "once":
        outcome = run_topology_heartbeat_once(config_dir)
        payload = outcome.public_dict()
        print(
            f"state={payload['state']} "
            f"reason={payload['reason']} "
            f"qualified={'yes' if payload['qualified'] else 'no'}"
        )
        return 0 if outcome.healthy and payload["qualified"] is True else 2
    if args.topology_heartbeat_action == "run":
        print("Runner MCP topology heartbeat running.")
        try:
            run_topology_heartbeat_forever(config_dir)
        except KeyboardInterrupt:
            print("Runner MCP topology heartbeat stopped.")
            return 0
    raise RuntimeError("unknown topology heartbeat action")


def cmd_agent_bus_worker(args: argparse.Namespace) -> int:
    config_dir = _config_dir(args.config_dir)
    if args.agent_bus_worker_action == "run":
        return run_agent_bus_worker_process(config_dir)
    if args.agent_bus_worker_action == "once":
        return run_agent_bus_worker_process(config_dir, once=True)
    raise RuntimeError("unknown Agent Bus worker action")


def cmd_fabric_agent_qualification(args: argparse.Namespace) -> int:
    if args.fabric_agent_qualification_action == "run":
        return run_fabric_agent_qualification_process(
            _config_dir(args.config_dir)
        )
    raise FabricAgentQualificationError(
        "unknown Runner Fabric qualification agent action"
    )


def cmd_fabric_live_overview(args: argparse.Namespace) -> int:
    if args.fabric_live_overview_action == "run":
        return run_fabric_live_overview_process(
            _config_dir(args.config_dir)
        )
    raise FabricLiveOverviewError(
        "unknown Runner Fabric live overview action"
    )


def cmd_completion_notifier(args: argparse.Namespace) -> int:
    config_dir = _config_dir(args.config_dir)

    if args.completion_notifier_action == "status":
        result = completion_notifier_status(config_dir)
        print("configured" if result["configured"] else "not configured")
        if result["configured"]:
            print("initialized" if result["initialized"] else "not initialized")
        return 0

    if args.completion_notifier_action == "configure":
        repository = args.repository or input(
            "Private GitHub notification repository (owner/name): "
        ).strip()
        if not repository:
            raise CompletionDeliveryError(
                "completion notification repository is required"
            )
        mention = args.mention
        if mention is None:
            entered = input(
                "GitHub login to mention for notification (optional): "
            ).strip()
            mention = entered or None
        if args.token_stdin:
            token = sys.stdin.readline(4098).strip()
        else:
            token = getpass.getpass("GitHub notification token: ").strip()
        if not token:
            raise CompletionDeliveryError(
                "completion notification GitHub token is required"
            )
        configure_github_issue_notifier(
            config_dir,
            repository=repository,
            issue_number=args.issue,
            mention=mention,
            token=token,
        )
        print("Completion notifier configured.")
        print("The token and destination were stored privately and were not displayed.")
        print("Next: runner-mcp completion-watcher bootstrap")
        return 0

    if args.completion_notifier_action == "remove":
        _require_removal_confirmation(
            "REMOVE COMPLETION NOTIFIER",
            CompletionDeliveryError("completion notifier removal cancelled"),
        )
        remove_completion_notifier(config_dir)
        print("Completion notifier configuration removed.")
        return 0

    raise CompletionDeliveryError("unknown completion notifier action")


def cmd_completion_watcher(args: argparse.Namespace) -> int:
    runtime = CompletionNotifierRuntime.from_private_config(
        _config_dir(args.config_dir)
    )

    if args.completion_watcher_action == "bootstrap":
        runtime.bootstrap()
        print("Completion notifier initialized at the current time.")
        print("Historical test completions were not replayed.")
        return 0

    if args.completion_watcher_action == "once":
        outcome = runtime.run_once()
        print(
            "state="
            f"{'healthy' if outcome.healthy else 'degraded'} "
            f"discovered={outcome.discovered_events} "
            f"delivered={outcome.delivered_events} "
            f"reconciled={outcome.reconciled_events} "
            f"already_delivered={outcome.already_delivered_events} "
            f"failures={outcome.delivery_failures}"
        )
        return 0 if outcome.healthy else 2

    if args.completion_watcher_action == "run":
        print("Runner MCP completion watcher running.")
        try:
            runtime.run_forever(poll_seconds=args.poll_seconds)
        except KeyboardInterrupt:
            print("Runner MCP completion watcher stopped.")
            return 0

    raise CompletionDeliveryError("unknown completion watcher action")


def cmd_agent_bus(args: argparse.Namespace) -> int:
    config_dir = _config_dir(args.config_dir)

    if args.agent_bus_action == "status":
        # _config_dir resolves symlinks for established commands. Preserve
        # caller-supplied path components for this new deny-by-default
        # diagnostic so a symlink to a missing/private root is not hidden.
        raw = args.config_dir or os.getenv("RUNNER_MCP_CONFIG_DIR", "").strip()
        status_dir = (
            Path(raw).expanduser() if raw else Path.home() / ".config" / "runner-mcp"
        )
        if not status_dir.is_absolute():
            status_dir = Path.cwd() / status_dir
        result = agent_bus_config_status(status_dir)
        if result.get("base_config_not_initialized"):
            print("base_config_not_initialized")
            print("Next: run runner-mcp setup locally with an approved real project.")
        else:
            print("configured" if result["configured"] else "not configured")
        return 0

    if args.agent_bus_action == "preflight":
        result = agent_bus_worker_preflight(config_dir)
        print(
            f"state={result['state']} reason_code={result['reason_code']} "
            "original_client_ack_proven=false"
        )
        return 0 if result["state"] == "ready" else 2

    if args.agent_bus_action == "convergence":
        result = agent_bus_convergence_status(config_dir)
        print(
            f"state={result['state']} "
            f"pending_results={result['pending_results']}"
        )
        return 0 if result["state"] != "invalid" else 2

    if args.agent_bus_action == "configure":
        origin = args.origin or input("AIfordable relay HTTPS origin: ").strip()
        subject = args.subject or input("Runner subject (runner:...): ").strip()
        if not origin:
            raise ConfigManagerError("Agent Bus relay origin is required")
        if not subject:
            raise ConfigManagerError("Agent Bus runner subject is required")
        if args.credential_stdin:
            credential = sys.stdin.readline(4098).strip()
        else:
            credential = getpass.getpass("Agent Bus relay credential: ").strip()
        if not credential:
            raise ConfigManagerError("Agent Bus relay credential is required")
        configure_agent_bus(
            config_dir,
            origin=origin,
            subject=subject,
            credential=credential,
            agent_resource_url=args.agent_resource_url,
        )
        print("Agent Bus configured.")
        print("Relay and local bridge credentials were stored privately.")
        return 0

    if args.agent_bus_action == "upgrade-local-bridge":
        result = upgrade_agent_bus_local_bridge(
            config_dir,
            agent_resource_url=args.agent_resource_url,
        )
        print(
            "Agent Bus local bridge "
            + ("upgraded." if result["upgraded"] else "already configured.")
        )
        print("The local bridge credential was not displayed.")
        return 0

    if args.agent_bus_action == "remove":
        _require_removal_confirmation(
            "REMOVE AGENT BUS",
            ConfigManagerError("Agent Bus removal cancelled"),
        )
        remove_agent_bus(config_dir)
        print("Agent Bus configuration removed.")
        return 0

    raise ConfigManagerError("Unknown Agent Bus configuration action")


def cmd_github_mailbox(args: argparse.Namespace) -> int:
    config_dir = _config_dir(args.config_dir)

    if args.github_mailbox_action == "status":
        result = github_mailbox_config_status(config_dir)
        print("configured" if result["configured"] else "not configured")
        return 0

    if args.github_mailbox_action == "configure":
        repository = args.repository or input(
            "Private GitHub mailbox repository (owner/name): "
        ).strip()
        if not repository:
            raise ConfigManagerError("GitHub mailbox repository is required")
        if args.token_stdin:
            token = sys.stdin.readline(4098).strip()
        else:
            token = getpass.getpass("GitHub mailbox token: ").strip()
        if not token:
            raise ConfigManagerError("GitHub mailbox token is required")
        configure_github_mailbox(
            config_dir,
            repository=repository,
            request_ref=args.request_ref,
            result_ref=args.result_ref,
            token=token,
        )
        print("GitHub mailbox configured.")
        print("The token was stored privately and was not displayed.")
        return 0

    if args.github_mailbox_action == "remove":
        _require_removal_confirmation(
            "REMOVE GITHUB MAILBOX",
            ConfigManagerError("GitHub mailbox removal cancelled"),
        )
        remove_github_mailbox(config_dir)
        print("GitHub mailbox configuration removed.")
        return 0

    raise ConfigManagerError("Unknown GitHub mailbox configuration action")


def cmd_github_watcher(args: argparse.Namespace) -> int:
    runtime = GitHubWatcherRuntime.from_private_config(
        _config_dir(args.config_dir)
    )

    if args.github_watcher_action == "bootstrap":
        runtime.bootstrap()
        print("GitHub watcher initialized at the current request head.")
        print("Historical mailbox requests were not replayed.")
        return 0

    if args.github_watcher_action == "once":
        outcome = runtime.run_once()
        print(
            "state="
            f"{outcome.state.value} "
            f"discovered={outcome.discovered_requests} "
            f"processed={outcome.processed_requests} "
            f"reconciled={outcome.reconciled_requests} "
            f"attention={outcome.recovery_attention}"
        )
        return 0 if outcome.state.value in {"idle", "processed"} else 2

    if args.github_watcher_action == "abandon":
        phrase = f"ABANDON {args.request_id}"
        print(
            "This publishes a terminal operator-aborted result for a strictly "
            "valid request that has never been claimed."
        )
        print("It does not execute the requested action.")
        confirmation = input(f"Type {phrase} to continue: ").strip()
        if confirmation != phrase:
            raise RuntimeError("GitHub watcher request abandonment cancelled")
        resolution = runtime.abandon_unclaimed_request_fail_closed(
            args.request_id
        )
        print(
            "Abandonment result persisted: "
            f"action={resolution.action.value}"
        )
        print("No action was executed.")
        print("Next: runner-mcp github-watcher once")
        return 0

    if args.github_watcher_action == "quarantine":
        phrase = f"QUARANTINE {args.request_id}"
        print(
            "This accepts exactly one malformed backlog request only when all "
            "other backlog requests already have durable results."
        )
        print("It does not execute any backlog action.")
        confirmation = input(f"Type {phrase} to continue: ").strip()
        if confirmation != phrase:
            raise RuntimeError("GitHub watcher malformed-request quarantine cancelled")
        outcome = runtime.quarantine_malformed_request_fail_closed(
            args.request_id
        )
        print(
            "Malformed request quarantined: "
            f"discovered={outcome.discovered_requests} "
            f"reconciled={outcome.reconciled_requests} "
            f"attention={outcome.recovery_attention}"
        )
        print("No action was executed.")
        return 0

    if args.github_watcher_action == "resolve":
        phrase = f"RESOLVE {args.request_id}"
        print(
            "This publishes a terminal safe failure for an already-claimed "
            "request with no durable result."
        )
        print("It does not execute or replay the requested action.")
        confirmation = input(f"Type {phrase} to continue: ").strip()
        if confirmation != phrase:
            raise RuntimeError("GitHub watcher recovery resolution cancelled")
        resolution = runtime.resolve_missing_result_fail_closed(args.request_id)
        print(
            "Recovery result persisted: "
            f"action={resolution.action.value} "
            f"prior_state={resolution.prior_state.value}"
        )
        print("No action was replayed.")
        print("Next: runner-mcp github-watcher once")
        return 0

    if args.github_watcher_action == "run":
        print("Runner MCP GitHub watcher running.")
        try:
            runtime.run_forever(
                poll_seconds=args.poll_seconds,
                heartbeat_seconds=args.heartbeat_seconds,
            )
        except KeyboardInterrupt:
            print("Runner MCP GitHub watcher stopped.")
            return 0

    raise RuntimeError("Unknown GitHub watcher action")


def _local_self_update_manager(
    config_dir: Path,
    *,
    enable_tests: bool = False,
    local_approved_execution=None,
    active_revision_provider=None,
) -> SelfUpdateManager:
    paths, settings, registry = read_private_runtime(config_dir)
    _, safety = operator_stop_status(config_dir)
    tests = None
    if enable_tests:
        if settings.test_jobs_root is None:
            raise RuntimeError(
                "Self-update recovery qualification requires configured test execution"
            )
        tests = TestRunner(
            registry=registry,
            safety=safety,
            jobs_root=settings.test_jobs_root,
            playwright_browsers_path=settings.playwright_browsers_path,
            max_concurrent_jobs=settings.max_test_jobs,
            max_queued_jobs=settings.max_queued_tests,
        )
    source = SourceSynchronizer(
        registry=registry,
        safety=safety,
        tests=tests,
    )
    return SelfUpdateManager(
        config_dir=paths.config_dir,
        registry=registry,
        safety=safety,
        tests=tests,
        source=source,
        resource_url=settings.resource_url,
        local_approved_execution=local_approved_execution,
        active_revision_provider=active_revision_provider,
    )


def cmd_local_update_once(args: argparse.Namespace) -> int:
    """The F30 v9 fixed user-systemd timer/oneshot runs OUTSIDE the server.

    Independently shield every subprocess-created wheel/RECORD, source test,
    recovery preimage and target release against permissive inherited systemd
    UMask settings. This does NOT relax any B1/B2 offline byte validation.
    """
    config_dir = _config_dir(args.config_dir)
    previous_umask = os.umask(0o077)
    os.umask(previous_umask | 0o077)
    try:
        result = run_local_starter_once(config_dir)
    finally:
        # Keep test harnesses and other callers unaffected after completion.
        # The real independent oneshot process exits directly after this.
        os.umask(previous_umask)
    if result is None:
        print("LOCAL_UPDATE_STARTER=NO_APPROVED_CANDIDATE")
        return 0
    if result is True:
        print("LOCAL_UPDATE_STARTER=COMPLETED_DURABLE_ACK")
        return 0
    if result == "failed-before-cutover":
        print("LOCAL_UPDATE_STARTER=FAILED_BEFORE_CUTOVER")
        return 0
    # False is returned ONLY after old-generation restoration/health readback
    # (including recovered interrupted cutovers). The durable native job
    # remains FAILED. Do not poison the recurring systemd timer with an
    # expected nonzero oneshot exit after VERIFIED rollback.
    print("LOCAL_UPDATE_STARTER=FAILED_UPDATE_PREVIOUS_RELEASE_RESTORED")
    return 0


def cmd_self_update_bootstrap(args: argparse.Namespace) -> int:
    config_dir = _config_dir(args.config_dir)
    commit = args.commit
    if (
        len(commit) != 40
        or commit.lower() != commit
        or any(char not in "0123456789abcdef" for char in commit)
    ):
        raise RuntimeError(
            "Self-update baseline requires a full lowercase commit ID"
        )

    _, safety = operator_stop_status(config_dir)
    if not safety.status().stop_active:
        raise RuntimeError(
            "Self-update baseline bootstrap requires the operator emergency stop to be active"
        )

    phrase = f"BOOTSTRAP SELF UPDATE {commit}"
    print(
        "This records the already-installed Runner MCP runtime as the initial "
        "self-update rollback baseline. It does not install or change the runtime."
    )
    confirmation = input(f"Type {phrase} to continue: ").strip()
    if confirmation != phrase:
        raise RuntimeError("Self-update baseline bootstrap cancelled")

    result = _local_self_update_manager(config_dir).bootstrap_baseline(commit)
    print("Runner MCP self-update baseline recorded.")
    print(f"Baseline commit: {result['commit'][:12]}")
    return 0


def cmd_self_update_recovery_qualify(args: argparse.Namespace) -> int:
    config_dir = _config_dir(args.config_dir)
    commit = args.commit
    phrase = f"QUALIFY SELF UPDATE RECOVERY {commit}"
    print(
        "This local-only qualification performs the normal self-update validation and "
        "target package install, then deliberately stops before runtime verification "
        "and finalization. A persisted recovery transaction will remain on success."
    )
    print(
        "Recovery stays local-only: ordinary self-update will be blocked until the "
        "operator activates the emergency stop and runs self-update-recovery."
    )
    confirmation = input(f"Type {phrase} to continue: ").strip()
    if confirmation != phrase:
        raise RuntimeError("Self-update recovery qualification cancelled")

    result = _local_self_update_manager(
        config_dir,
        enable_tests=True,
    ).qualify_install_recovery(commit)
    print("Runner MCP self-update recovery qualification interruption created.")
    print(f"Recovery job: {result['job_id']}")
    print("Self-update install recovery: REQUIRED")
    print("Next: activate the operator emergency stop and run self-update-recovery.")
    return 0


def cmd_self_update_recovery(args: argparse.Namespace) -> int:
    config_dir = _config_dir(args.config_dir)
    _, safety = operator_stop_status(config_dir)
    if not safety.status().stop_active:
        raise RuntimeError(
            "Self-update install recovery requires the operator emergency stop to be active"
        )

    phrase = "RECOVER SELF UPDATE"
    print(
        "This reinstalls the previously staged Runner MCP baseline, restores the exact "
        "baseline source commit, and clears the pending install transaction only after "
        "verification succeeds."
    )
    confirmation = input(f"Type {phrase} to continue: ").strip()
    if confirmation != phrase:
        raise RuntimeError("Self-update install recovery cancelled")

    result = _local_self_update_manager(config_dir).recover_installation()
    print("Runner MCP self-update installation recovered to the prior verified baseline.")
    print(f"Recovery job: {result['job_id']}")
    return 0


def cmd_plugin_package(args: argparse.Namespace) -> int:
    output_dir = Path(args.output)

    if args.plugin_package_action == "registered-app":
        render_registered_app_plugin(
            output_dir,
            registered_app_id=args.app_id,
            version=package_version(),
            overwrite=args.overwrite,
        )
        mode = "registered-app"
    elif args.plugin_package_action == "http":
        render_http_plugin(
            output_dir,
            endpoint=args.url,
            bearer_env_var=args.bearer_env,
            version=package_version(),
            overwrite=args.overwrite,
        )
        mode = "http"
    else:
        raise PluginPackageError("unknown plugin package mode")

    print("Runner MCP first-party plugin package created.")
    print(f"Mode: {mode}")
    print("No bearer token value was written to the package.")
    if args.show_output_location:
        print(f"Output: {output_dir.expanduser().resolve(strict=False)}")
    return 0


def _self_update_restart_components(config_dir: Path) -> frozenset[str]:
    components = {"server"}

    mailbox = github_mailbox_config_status(config_dir)
    if mailbox["configured"]:
        cursor = GitHubWatcherCursorStore(
            config_dir / "github-mailbox-cursor.json"
        )
        if cursor.read() is not None:
            components.add("github-watcher")

    notifier = completion_notifier_status(config_dir)
    if notifier["configured"] and notifier["initialized"]:
        components.add("completion-watcher")

    return frozenset(components)

def cmd_serve(
    args: argparse.Namespace,
    *,
    original_owner_port: OriginalOwnerServePort | None = None,
) -> int:
    """Normal CLI stays update-denied unless the original manager injects its port.

    The currently deployed systemd ExecStart invokes plain 'runner-mcp serve':
    it cannot provide this in-process owner port. Its absence is deliberately
    NOT interpreted as an authenticated installer, A7 COMMITTED or rollback.
    The original authorised release manager must own the future private
    owner-bound launcher; this method never selects a manager from environment.
    """
    owner_port = _qualified_owner_serve_port(original_owner_port)
    config_dir = _config_dir(args.config_dir)
    paths, settings, registry = read_private_runtime(config_dir)
    secret_values = load_env_file(paths.env_file)

    bind_host = args.host
    if bind_host not in {"127.0.0.1", "::1", "localhost"} and not args.allow_public_bind:
        raise OnboardingError(
            "Non-loopback bind requires --allow-public-bind; prefer a TLS reverse proxy"
        )

    local_native_enabled = owner_port is None and local_systemd_starter_ready()
    if os.environ.get("RUNNER_MCP_B5_CI_DIAGNOSTIC") == "1":
        print("B5_CI_SERVER_GATE=" + repr({
            "original_owner_active": owner_port is not None,
            "local_native_enabled": local_native_enabled,
        }), flush=True)
    app = create_app(
        settings=settings,
        registry=registry,
        secret_values=secret_values,
        self_update_restart_components=_self_update_restart_components(config_dir),
        self_update_retain_activation_baseline=(owner_port is not None),
        self_update_server_activation_scheduler=(
            owner_port.activation_scheduler if owner_port is not None else None
        ),
        self_update_target_owner_reader=(
            owner_port.target_approval_reader if owner_port is not None else None
        ),
        self_update_committed_owner_reader=(
            owner_port.committed_activation_reader if owner_port is not None else None
        ),
        self_update_owner_finalization_registrar=(
            owner_port.finalization_registrar if owner_port is not None else None
        ),
        self_update_owner_baseline_registrar=(
            owner_port.baseline_reconciliation_registrar
            if owner_port is not None else None
        ),
        self_update_owner_metadata_adopter=(
            owner_port.baseline_metadata_adopter if owner_port is not None else None
        ),
        active_build_owner=(
            owner_port.active_build_owner if owner_port is not None else None
        ),
        server_bind_host=bind_host,
        server_bind_port=args.port,
        local_update_enabled=local_native_enabled,
    )
    uvicorn.run(
        app,
        host=bind_host,
        port=args.port,
        log_level=args.log_level,
        access_log=False,
        proxy_headers=False,
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="runner-mcp",
        description="Secure, self-hosted MCP operations runner.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {package_version()}",
    )
    parser.add_argument(
        "--config-dir",
        help="Private configuration directory. Defaults to the user config directory.",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    setup = subparsers.add_parser(
        "setup",
        help="Create private Runner MCP configuration interactively.",
    )
    setup.add_argument(
        "--overwrite",
        action="store_true",
        help="Replace an existing private configuration.",
    )
    setup.add_argument(
        "--show-config-location",
        action="store_true",
        help="Show the local private configuration path after setup.",
    )
    setup.add_argument(
        "--rotate-token",
        action="store_true",
        help="Generate a new bearer credential while overwriting configuration.",
    )
    setup.set_defaults(func=cmd_setup)

    status = subparsers.add_parser(
        "status",
        help="Show a safe summary of Runner MCP configuration and safety state.",
    )
    status.set_defaults(func=cmd_status)

    doctor = subparsers.add_parser(
        "doctor",
        help="Validate private configuration, permissions, projects and safety settings.",
    )
    doctor.set_defaults(func=cmd_doctor)

    tunnel_status = subparsers.add_parser(
        "tunnel-status",
        help="Show bounded local tunnel readiness without exposing private values.",
    )
    tunnel_status.set_defaults(func=cmd_tunnel_status)

    tunnel_run = subparsers.add_parser(
        "tunnel-run",
        help=argparse.SUPPRESS,
    )
    tunnel_run.add_argument(
        "--port",
        type=int,
        default=8000,
        choices=range(1, 65536),
        metavar="PORT",
    )
    tunnel_run.set_defaults(func=cmd_tunnel_run)

    guide = subparsers.add_parser(
        "guide",
        help="Show safe, project-aware next steps without exposing private values.",
    )
    guide.set_defaults(func=cmd_guide)

    stop = subparsers.add_parser(
        "emergency-stop",
        help="Activate, inspect or clear the operator emergency stop.",
    )
    stop.add_argument("stop_action", choices=("on", "status", "off"))
    stop.set_defaults(func=cmd_emergency_stop)

    local_once = subparsers.add_parser(
        "local-update-once",
        help="Run the root-approved update from the existing independent systemd timer.",
    )
    local_once.set_defaults(func=cmd_local_update_once)

    self_update_bootstrap = subparsers.add_parser(
        "self-update-bootstrap",
        help=(
            "Locally record an already-verified installed Runner MCP commit "
            "as the initial self-update rollback baseline."
        ),
    )
    self_update_bootstrap.add_argument(
        "commit",
        help="Exact full lowercase commit of the already-installed runtime.",
    )
    self_update_bootstrap.set_defaults(func=cmd_self_update_bootstrap)

    self_update_recovery_qualify = subparsers.add_parser(
        "self-update-recovery-qualify",
        help=(
            "Locally create one deterministic interrupted self-update transaction "
            "for recovery qualification."
        ),
    )
    self_update_recovery_qualify.add_argument(
        "commit",
        help="Exact full lowercase current-main commit to qualify.",
    )
    self_update_recovery_qualify.set_defaults(
        func=cmd_self_update_recovery_qualify
    )

    self_update_recovery = subparsers.add_parser(
        "self-update-recovery",
        help=(
            "Locally recover a pending Runner MCP self-update install transaction. "
            "Requires the operator emergency stop."
        ),
    )
    self_update_recovery.set_defaults(func=cmd_self_update_recovery)

    project = subparsers.add_parser(
        "project",
        help="List, add or remove configured projects without editing YAML.",
    )
    project_sub = project.add_subparsers(dest="project_action", required=True)

    project_list = project_sub.add_parser("list", help="List configured projects.")
    project_list.set_defaults(func=cmd_project)

    project_add = project_sub.add_parser("add", help="Add a project.")
    project_add.add_argument("code")
    project_add.add_argument("--name")
    project_add.add_argument("--repository")
    project_add.add_argument("--root")
    project_add.add_argument(
        "--adapter",
        choices=("generic", "python"),
        default="generic",
    )
    project_add.set_defaults(func=cmd_project)

    project_capacity = project_sub.add_parser(
        "capacity",
        help="Set bounded per-project test concurrency and queue limits.",
    )
    project_capacity.add_argument("code")
    project_capacity.add_argument("--max-parallel-tests", type=int, required=True)
    project_capacity.add_argument("--max-queued-tests", type=int, default=16)
    project_capacity.set_defaults(func=cmd_project)

    project_remove = project_sub.add_parser("remove", help="Remove a project.")
    project_remove.add_argument("code")
    project_remove.set_defaults(func=cmd_project)

    profile = subparsers.add_parser(
        "test-profile",
        help="List, add or remove predefined test profiles.",
    )
    profile_sub = profile.add_subparsers(dest="profile_action", required=True)

    profile_list = profile_sub.add_parser("list", help="List safe test-profile summaries.")
    profile_list.add_argument("project")
    profile_list.set_defaults(func=cmd_test_profile)

    profile_add = profile_sub.add_parser("add", help="Add a predefined test profile.")
    profile_add.add_argument("project")
    profile_add.add_argument("name")
    profile_add.add_argument(
        "--preset",
        choices=("auto", "pytest", "ruff", "custom"),
        default="pytest",
    )
    profile_add.add_argument("--executable")
    profile_add.add_argument(
        "--arg",
        action="append",
        default=[],
        help="Additional literal argument. Repeat for multiple arguments.",
    )
    profile_add.add_argument("--cwd", default=".")
    profile_add.add_argument("--timeout", type=int, default=300)
    profile_add.add_argument("--max-log-bytes", type=int, default=2_000_000)
    profile_add.add_argument(
        "--runtime",
        choices=("default", "playwright"),
        default="default",
        help="Select a fixed Runner MCP test runtime integration.",
    )
    profile_add.add_argument(
        "--parallel-safe",
        action="store_true",
        help="Allow this profile to overlap with other explicitly parallel-safe profiles.",
    )
    profile_add.add_argument(
        "--env",
        action="append",
        default=[],
        help="Explicit environment variable name to pass through.",
    )
    profile_add.set_defaults(func=cmd_test_profile)

    profile_remove = profile_sub.add_parser("remove", help="Remove a test profile.")
    profile_remove.add_argument("project")
    profile_remove.add_argument("name")
    profile_remove.set_defaults(func=cmd_test_profile)

    service_config = subparsers.add_parser(
        "service-config",
        help="List, add or remove private service aliases.",
    )
    service_sub = service_config.add_subparsers(
        dest="service_config_action",
        required=True,
    )

    service_list = service_sub.add_parser("list", help="List safe service summaries.")
    service_list.add_argument("project")
    service_list.set_defaults(func=cmd_service_config)

    service_add = service_sub.add_parser("add", help="Add a private service alias.")
    service_add.add_argument("project")
    service_add.add_argument("name")
    service_add.add_argument("--unit", required=True)
    service_add.add_argument("--health-url")
    service_add.add_argument("--allow-start", action="store_true")
    service_add.add_argument("--allow-stop", action="store_true")
    service_add.add_argument("--allow-restart", action="store_true")
    service_add.add_argument(
        "--allow-log-read",
        action="store_true",
        help="Explicitly allow bounded local service-journal reads.",
    )
    service_add.set_defaults(func=cmd_service_config)

    service_remove = service_sub.add_parser("remove", help="Remove a service alias.")
    service_remove.add_argument("project")
    service_remove.add_argument("name")
    service_remove.set_defaults(func=cmd_service_config)

    service_log = subparsers.add_parser(
        "service-log",
        help="Read a bounded redacted local service journal tail.",
    )
    service_log.add_argument("project")
    service_log.add_argument("service")
    service_log.add_argument(
        "--lines",
        type=int,
        default=50,
        help="Tail 1-100 configured service journal entries.",
    )
    service_log.set_defaults(func=cmd_service_log)

    database = subparsers.add_parser(
        "database-config",
        help="Configure private PostgreSQL credentials without editing YAML.",
    )
    database_sub = database.add_subparsers(dest="database_action", required=True)
    database_list = database_sub.add_parser("list", help="List safe database summaries.")
    database_list.set_defaults(func=cmd_database_config)
    database_add = database_sub.add_parser("add", help="Add a private PostgreSQL connection.")
    database_add.add_argument("project")
    database_add.set_defaults(func=cmd_database_config)
    database_remove = database_sub.add_parser("remove", help="Remove a database configuration.")
    database_remove.add_argument("project")
    database_remove.set_defaults(func=cmd_database_config)

    retention = subparsers.add_parser(
        "retention",
        help="Inspect advisory release/backup retention state without deleting data.",
    )
    retention_sub = retention.add_subparsers(
        dest="retention_action",
        required=True,
    )
    retention_preview = retention_sub.add_parser(
        "preview",
        help="Show protected and potentially eligible release/backup records.",
    )
    retention_preview.add_argument("project")
    retention_preview.set_defaults(func=cmd_retention)
    retention_plan = retention_sub.add_parser(
        "prune-plan",
        help="Create one short-lived local plan for the oldest eligible staging release.",
    )
    retention_plan.add_argument("project")
    retention_plan.set_defaults(func=cmd_retention)
    retention_execute = retention_sub.add_parser(
        "prune-release",
        help="Execute one short-lived local release-pruning plan after typed confirmation.",
    )
    retention_execute.add_argument("project")
    retention_execute.add_argument("plan_id")
    retention_execute.set_defaults(func=cmd_retention)

    database_ops = subparsers.add_parser(
        "database",
        help="Inspect local database recovery readiness without restoring data.",
    )
    database_ops_sub = database_ops.add_subparsers(
        dest="database_action",
        required=True,
    )
    restore_plan = database_ops_sub.add_parser(
        "restore-plan",
        help="Validate one private PostgreSQL backup without restoring it.",
    )
    restore_plan.add_argument("project")
    restore_plan.add_argument("backup_id")
    restore_plan.set_defaults(func=cmd_database)

    migration = subparsers.add_parser(
        "migration-config",
        help="Configure fixed migration status/apply commands.",
    )
    migration_sub = migration.add_subparsers(dest="migration_action", required=True)
    migration_add = migration_sub.add_parser("add", help="Add a migration profile.")
    migration_add.add_argument("project")
    migration_add.add_argument("--preset", choices=("auto", "alembic", "custom"), default="auto")
    migration_add.add_argument("--dsn-target-env", default="DATABASE_URL")
    migration_add.add_argument("--status-executable")
    migration_add.add_argument("--status-arg", action="append", default=[])
    migration_add.add_argument("--apply-executable")
    migration_add.add_argument("--apply-arg", action="append", default=[])
    migration_add.add_argument("--cwd", default=".")
    migration_add.add_argument("--timeout", type=int, default=600)
    migration_add.set_defaults(func=cmd_migration_config)
    migration_remove = migration_sub.add_parser("remove", help="Remove a migration profile.")
    migration_remove.add_argument("project")
    migration_remove.set_defaults(func=cmd_migration_config)

    deployment = subparsers.add_parser(
        "deployment-config",
        help="Configure staging releases without editing YAML.",
    )
    deployment_sub = deployment.add_subparsers(
        dest="deployment_action",
        required=True,
    )
    deployment_list = deployment_sub.add_parser(
        "list",
        help="List safe staging deployment summaries.",
    )
    deployment_list.set_defaults(func=cmd_deployment_config)
    deployment_add = deployment_sub.add_parser(
        "add",
        help="Add a staging deployment configuration.",
    )
    deployment_add.add_argument("project")
    deployment_add.add_argument("--release-root", required=True)
    deployment_add.add_argument("--service", required=True)
    deployment_add.add_argument("--require-test", action="append", default=[])
    deployment_add.add_argument("--run-migrations", action="store_true")
    deployment_add.add_argument("--activation-timeout", type=int, default=60)
    deployment_add.set_defaults(func=cmd_deployment_config)
    deployment_remove = deployment_sub.add_parser(
        "remove",
        help="Remove deployment configuration without deleting releases.",
    )
    deployment_remove.add_argument("project")
    deployment_remove.set_defaults(func=cmd_deployment_config)

    adapter = subparsers.add_parser(
        "adapter",
        help="List built-in project adapters or inspect project capabilities.",
    )
    adapter_sub = adapter.add_subparsers(dest="adapter_action", required=True)
    adapter_list = adapter_sub.add_parser("list", help="List built-in adapters.")
    adapter_list.set_defaults(func=cmd_adapter)
    adapter_inspect = adapter_sub.add_parser(
        "inspect",
        help="Inspect safe adapter capabilities for one project.",
    )
    adapter_inspect.add_argument("project")
    adapter_inspect.set_defaults(func=cmd_adapter)

    approval = subparsers.add_parser(
        "approval",
        help="List, inspect or locally approve short-lived high-risk action plans.",
    )
    approval_sub = approval.add_subparsers(dest="approval_action", required=True)
    approval_list = approval_sub.add_parser("list", help="List recent approval plans.")
    approval_list.add_argument("--limit", type=int, default=20)
    approval_list.set_defaults(func=cmd_approval)
    approval_status = approval_sub.add_parser("status", help="Inspect one approval plan.")
    approval_status.add_argument("approval_id")
    approval_status.set_defaults(func=cmd_approval)
    approval_approve = approval_sub.add_parser(
        "approve",
        help="Approve one pending plan locally after explicit confirmation.",
    )
    approval_approve.add_argument("approval_id")
    approval_approve.set_defaults(func=cmd_approval)

    ci_runner = subparsers.add_parser(
        "ci-runner",
        help="Inspect or run one preconfigured CI runner supervisor.",
    )
    ci_runner_sub = ci_runner.add_subparsers(
        dest="ci_runner_action",
        required=True,
    )
    ci_runner_status = ci_runner_sub.add_parser(
        "status",
        help="Show bounded local CI runner supervisor state.",
    )
    ci_runner_status.add_argument("alias")
    ci_runner_status.set_defaults(func=cmd_ci_runner)
    ci_runner_enroll = ci_runner_sub.add_parser(
        "enroll",
        help="Register one preconfigured CI runner without exposing its token.",
    )
    ci_runner_enroll.add_argument("alias")
    ci_runner_enroll.set_defaults(func=cmd_ci_runner)
    ci_runner_run = ci_runner_sub.add_parser(
        "run",
        help=argparse.SUPPRESS,
    )
    ci_runner_run.add_argument("alias")
    ci_runner_run.set_defaults(func=cmd_ci_runner)
    ci_runner_cron_status_parser = ci_runner_sub.add_parser(
        "cron-status",
        help="Show bounded managed cron admission state for configured CI runners.",
    )
    ci_runner_cron_status_parser.set_defaults(func=cmd_ci_runner)
    ci_runner_cron_install = ci_runner_sub.add_parser(
        "cron-install",
        help="Install managed cron admission for configured CI runners only.",
    )
    ci_runner_cron_install.set_defaults(func=cmd_ci_runner)
    ci_runner_cron_remove = ci_runner_sub.add_parser(
        "cron-remove",
        help="Remove only the managed CI runner cron admission block.",
    )
    ci_runner_cron_remove.set_defaults(func=cmd_ci_runner)

    autostart = subparsers.add_parser(
        "autostart",
        help="Install, inspect or remove safe systemd user services.",
    )
    autostart_sub = autostart.add_subparsers(
        dest="autostart_action",
        required=True,
    )
    autostart_status = autostart_sub.add_parser(
        "status",
        help="Show safe Runner MCP user-service state.",
    )
    autostart_status.set_defaults(func=cmd_autostart)
    autostart_preflight = autostart_sub.add_parser(
        "preflight",
        help="Run the local read-only autostart activation gate.",
    )
    autostart_preflight.set_defaults(func=cmd_autostart)
    autostart_plan = autostart_sub.add_parser(
        "plan",
        help="Read-only per-owner cron-to-systemd plan; never permits cutover.",
    )
    autostart_plan.add_argument("--expected-hostname", required=True)
    autostart_plan.add_argument("--expected-uid", required=True, type=int)
    autostart_plan.add_argument(
        "--expected-port", required=True, type=int,
        choices=range(1, 65536), metavar="PORT",
    )
    autostart_plan.add_argument(
        "--component",
        required=True,
        choices=(
            "server",
            "tunnel",
            "topology-heartbeat",
            "github-watcher",
            "completion-watcher",
            "agent-bus-worker",
            "fabric-agent-qualification",
            "fabric-live-overview",
        ),
    )
    autostart_plan.set_defaults(func=cmd_autostart)
    autostart_install = autostart_sub.add_parser(
        "install",
        help="Install and start managed loopback Runner MCP user services.",
    )
    autostart_install.add_argument(
        "--port",
        type=int,
        default=8000,
        choices=range(1, 65536),
        metavar="PORT",
    )
    autostart_install.add_argument(
        "--backend",
        choices=("auto", "systemd", "cron"),
        default="auto",
        help="Prefer systemd user services, or fall back to managed cron in auto mode.",
    )
    autostart_install.set_defaults(func=cmd_autostart)
    autostart_reconcile = autostart_sub.add_parser(
        "reconcile",
        help="Reconcile the installed managed backend with current optional components.",
    )
    autostart_reconcile.add_argument(
        "--port",
        type=int,
        default=8000,
        choices=range(1, 65536),
        metavar="PORT",
    )
    autostart_reconcile.set_defaults(func=cmd_autostart)
    autostart_remove = autostart_sub.add_parser(
        "remove",
        help="Remove only autostart scheduling/state managed by Runner MCP.",
    )
    autostart_remove.set_defaults(func=cmd_autostart)
    autostart_cron_run = autostart_sub.add_parser(
        "cron-run",
        help=argparse.SUPPRESS,
    )
    autostart_cron_run.add_argument(
        "component",
        choices=(
            "server",
            "tunnel",
            "topology-heartbeat",
            "github-watcher",
            "completion-watcher",
            "agent-bus-worker",
            "fabric-agent-qualification",
            "fabric-live-overview",
        ),
    )
    autostart_cron_run.add_argument(
        "--port",
        type=int,
        default=8000,
        choices=range(1, 65536),
        metavar="PORT",
    )
    autostart_cron_run.set_defaults(func=cmd_autostart)

    bewind_disposable_bootstrap = subparsers.add_parser(
        "bewind-disposable-bootstrap",
        help=(
            "Restore the fixed aifordable-lab Bewind disposable qualification "
            "bootstrap."
        ),
    )
    bewind_disposable_bootstrap_sub = bewind_disposable_bootstrap.add_subparsers(
        dest="bewind_disposable_bootstrap_action",
        required=True,
    )
    bewind_disposable_bootstrap_restore = bewind_disposable_bootstrap_sub.add_parser(
        "restore",
        help="Restore only the fixed private Bewind disposable-target bootstrap.",
    )
    bewind_disposable_bootstrap_restore.set_defaults(
        func=cmd_bewind_disposable_bootstrap
    )

    bewind_worker_policy = subparsers.add_parser(
        "bewind-worker-policy",
        help="Prepare the fixed local Bewind OCR worker qualification policy.",
    )
    bewind_worker_policy_sub = bewind_worker_policy.add_subparsers(
        dest="bewind_worker_policy_action",
        required=True,
    )
    bewind_worker_policy_configure = bewind_worker_policy_sub.add_parser(
        "configure",
        help="Configure the fixed aifordable-lab Bewind worker policy.",
    )
    bewind_worker_policy_configure.set_defaults(func=cmd_bewind_worker_policy)

    topology_heartbeat = subparsers.add_parser(
        "topology-heartbeat",
        help="Keep external tunnel topology evidence fresh.",
    )
    topology_heartbeat_sub = topology_heartbeat.add_subparsers(
        dest="topology_heartbeat_action",
        required=True,
    )
    topology_heartbeat_once = topology_heartbeat_sub.add_parser(
        "once",
        help="Run one bounded topology heartbeat.",
    )
    topology_heartbeat_once.set_defaults(func=cmd_topology_heartbeat)
    topology_heartbeat_run = topology_heartbeat_sub.add_parser(
        "run",
        help="Continuously keep topology evidence fresh.",
    )
    topology_heartbeat_run.set_defaults(func=cmd_topology_heartbeat)

    agent_bus_worker = subparsers.add_parser(
        "agent-bus-worker",
        help="Run the outbound-only AIfordable Agent Bus worker.",
    )
    agent_bus_worker_sub = agent_bus_worker.add_subparsers(
        dest="agent_bus_worker_action",
        required=True,
    )
    agent_bus_worker_run = agent_bus_worker_sub.add_parser(
        "run",
        help="Run the fixed Runner Fabric Agent Bus worker.",
    )
    agent_bus_worker_run.set_defaults(func=cmd_agent_bus_worker)
    agent_bus_worker_once = agent_bus_worker_sub.add_parser(
        "once",
        help="Run exactly one fixed Runner Fabric Agent Bus iteration.",
    )
    agent_bus_worker_once.set_defaults(func=cmd_agent_bus_worker)

    fabric_agent_qualification = subparsers.add_parser(
        "fabric-agent-qualification",
        help="Run the fixed qualification-only Runner Fabric Agent MCP.",
    )
    fabric_agent_qualification_sub = fabric_agent_qualification.add_subparsers(
        dest="fabric_agent_qualification_action",
        required=True,
    )
    fabric_agent_qualification_run = fabric_agent_qualification_sub.add_parser(
        "run",
        help="Run the fixed loopback-only qualification Agent MCP.",
    )
    fabric_agent_qualification_run.set_defaults(
        func=cmd_fabric_agent_qualification
    )

    fabric_live_overview = subparsers.add_parser(
        "fabric-live-overview",
        help="Run the fixed read-only Runner Fabric live overview.",
    )
    fabric_live_overview_sub = fabric_live_overview.add_subparsers(
        dest="fabric_live_overview_action",
        required=True,
    )
    fabric_live_overview_run = fabric_live_overview_sub.add_parser(
        "run",
        help="Run the fixed loopback-only live overview service.",
    )
    fabric_live_overview_run.set_defaults(func=cmd_fabric_live_overview)

    completion_notifier = subparsers.add_parser(
        "completion-notifier",
        help="Configure a private idempotent GitHub issue completion notifier.",
    )
    completion_notifier_sub = completion_notifier.add_subparsers(
        dest="completion_notifier_action",
        required=True,
    )
    completion_notifier_status_parser = completion_notifier_sub.add_parser(
        "status",
        help="Show whether completion notification is configured and initialized.",
    )
    completion_notifier_status_parser.set_defaults(func=cmd_completion_notifier)
    completion_notifier_configure = completion_notifier_sub.add_parser(
        "configure",
        help="Configure a private GitHub issue notification destination.",
    )
    completion_notifier_configure.add_argument("--repository")
    completion_notifier_configure.add_argument("--issue", type=int, required=True)
    completion_notifier_configure.add_argument("--mention")
    completion_notifier_configure.add_argument(
        "--token-stdin",
        action="store_true",
        help="Read the GitHub token from standard input instead of prompting.",
    )
    completion_notifier_configure.set_defaults(func=cmd_completion_notifier)
    completion_notifier_remove = completion_notifier_sub.add_parser(
        "remove",
        help="Remove completion notification destination configuration.",
    )
    completion_notifier_remove.set_defaults(func=cmd_completion_notifier)

    completion_watcher = subparsers.add_parser(
        "completion-watcher",
        help="Deliver supported terminal job notifications without rerunning work.",
    )
    completion_watcher_sub = completion_watcher.add_subparsers(
        dest="completion_watcher_action",
        required=True,
    )
    completion_watcher_bootstrap = completion_watcher_sub.add_parser(
        "bootstrap",
        help="Ignore historical completions and notify only future terminal jobs.",
    )
    completion_watcher_bootstrap.set_defaults(func=cmd_completion_watcher)
    completion_watcher_once = completion_watcher_sub.add_parser(
        "once",
        help="Process one completion-notification cycle.",
    )
    completion_watcher_once.set_defaults(func=cmd_completion_watcher)
    completion_watcher_run = completion_watcher_sub.add_parser(
        "run",
        help="Continuously watch supported terminal jobs and deliver notifications.",
    )
    completion_watcher_run.add_argument(
        "--poll-seconds",
        type=float,
        default=5.0,
    )
    completion_watcher_run.set_defaults(func=cmd_completion_watcher)

    agent_bus = subparsers.add_parser(
        "agent-bus",
        help="Configure the private AIfordable Agent Bus relay.",
    )
    agent_bus_sub = agent_bus.add_subparsers(
        dest="agent_bus_action",
        required=True,
    )
    agent_bus_status = agent_bus_sub.add_parser(
        "status",
        help="Show whether the private Agent Bus relay is configured.",
    )
    agent_bus_status.set_defaults(func=cmd_agent_bus)
    agent_bus_preflight = agent_bus_sub.add_parser(
        "preflight",
        help="Check fixed local Agent Bus worker prerequisites without starting services.",
    )
    agent_bus_preflight.set_defaults(func=cmd_agent_bus)
    agent_bus_convergence = agent_bus_sub.add_parser(
        "convergence",
        help="Show bounded durable-result convergence without private result details.",
    )
    agent_bus_convergence.set_defaults(func=cmd_agent_bus)
    agent_bus_configure = agent_bus_sub.add_parser(
        "configure",
        help="Configure Agent Bus without exposing its relay credential.",
    )
    agent_bus_configure.add_argument("--origin")
    agent_bus_configure.add_argument("--subject")
    agent_bus_configure.add_argument(
        "--agent-resource-url",
        default="http://127.0.0.1:9020/mcp",
        help="Private loopback Runner Fabric Agent-MCP resource URL.",
    )
    agent_bus_configure.add_argument(
        "--credential-stdin",
        action="store_true",
        help="Read the relay credential from standard input instead of prompting.",
    )
    agent_bus_configure.set_defaults(func=cmd_agent_bus)
    agent_bus_upgrade = agent_bus_sub.add_parser(
        "upgrade-local-bridge",
        help="Add the private local Agent-MCP bridge to an existing relay config.",
    )
    agent_bus_upgrade.add_argument(
        "--agent-resource-url",
        default="http://127.0.0.1:9020/mcp",
        help="Private loopback Runner Fabric Agent-MCP resource URL.",
    )
    agent_bus_upgrade.set_defaults(func=cmd_agent_bus)
    agent_bus_remove = agent_bus_sub.add_parser(
        "remove",
        help="Remove only the private Agent Bus relay configuration.",
    )
    agent_bus_remove.set_defaults(func=cmd_agent_bus)

    github_mailbox = subparsers.add_parser(
        "github-mailbox",
        help="Configure the private GitHub mailbox transport.",
    )
    github_mailbox_sub = github_mailbox.add_subparsers(
        dest="github_mailbox_action",
        required=True,
    )
    github_mailbox_status = github_mailbox_sub.add_parser(
        "status",
        help="Show whether the private GitHub mailbox is configured.",
    )
    github_mailbox_status.set_defaults(func=cmd_github_mailbox)
    github_mailbox_configure = github_mailbox_sub.add_parser(
        "configure",
        help="Configure the private GitHub mailbox without exposing its token.",
    )
    github_mailbox_configure.add_argument("--repository")
    github_mailbox_configure.add_argument(
        "--request-ref",
        default="runner-control",
    )
    github_mailbox_configure.add_argument(
        "--result-ref",
        default="runner-results",
    )
    github_mailbox_configure.add_argument(
        "--token-stdin",
        action="store_true",
        help="Read the GitHub token from standard input instead of prompting.",
    )
    github_mailbox_configure.set_defaults(func=cmd_github_mailbox)
    github_mailbox_remove = github_mailbox_sub.add_parser(
        "remove",
        help="Remove the private GitHub mailbox configuration.",
    )
    github_mailbox_remove.set_defaults(func=cmd_github_mailbox)

    github_watcher = subparsers.add_parser(
        "github-watcher",
        help="Run the private GitHub mailbox watcher.",
    )
    github_watcher_sub = github_watcher.add_subparsers(
        dest="github_watcher_action",
        required=True,
    )
    github_watcher_bootstrap = github_watcher_sub.add_parser(
        "bootstrap",
        help="Start after the current request head without replaying history.",
    )
    github_watcher_bootstrap.set_defaults(func=cmd_github_watcher)
    github_watcher_once = github_watcher_sub.add_parser(
        "once",
        help="Process one incremental mailbox cycle.",
    )
    github_watcher_once.set_defaults(func=cmd_github_watcher)
    github_watcher_abandon = github_watcher_sub.add_parser(
        "abandon",
        help=(
            "Abandon one strictly valid unclaimed request by publishing a "
            "terminal safe failure without executing the action."
        ),
    )
    github_watcher_abandon.add_argument("request_id")
    github_watcher_abandon.set_defaults(func=cmd_github_watcher)
    github_watcher_quarantine = github_watcher_sub.add_parser(
        "quarantine",
        help=(
            "Quarantine one malformed backlog request only when every other "
            "backlog request already has a durable result."
        ),
    )
    github_watcher_quarantine.add_argument("request_id")
    github_watcher_quarantine.set_defaults(func=cmd_github_watcher)
    github_watcher_resolve = github_watcher_sub.add_parser(
        "resolve",
        help=(
            "Resolve one already-claimed missing-result request by publishing "
            "a terminal safe failure without replaying the action."
        ),
    )
    github_watcher_resolve.add_argument("request_id")
    github_watcher_resolve.set_defaults(func=cmd_github_watcher)
    github_watcher_run = github_watcher_sub.add_parser(
        "run",
        help="Continuously poll the mailbox with a slower heartbeat cadence.",
    )
    github_watcher_run.add_argument(
        "--poll-seconds",
        type=float,
        default=DEFAULT_POLL_SECONDS,
    )
    github_watcher_run.add_argument(
        "--heartbeat-seconds",
        type=float,
        default=DEFAULT_HEARTBEAT_SECONDS,
    )
    github_watcher_run.set_defaults(func=cmd_github_watcher)

    plugin_package = subparsers.add_parser(
        "plugin-package",
        help=(
            "Render a private first-party ChatGPT/Codex plugin package "
            "without embedding bearer-token values."
        ),
    )
    plugin_package_sub = plugin_package.add_subparsers(
        dest="plugin_package_action",
        required=True,
    )

    plugin_registered = plugin_package_sub.add_parser(
        "registered-app",
        help="Bind a local plugin package to an already-registered MCP app.",
    )
    plugin_registered.add_argument(
        "--app-id",
        required=True,
        help="Registered MCP app technical identifier.",
    )
    plugin_registered.add_argument("--output", required=True)
    plugin_registered.add_argument("--overwrite", action="store_true")
    plugin_registered.add_argument(
        "--show-output-location",
        action="store_true",
        help="Explicitly print the generated local package path.",
    )
    plugin_registered.set_defaults(func=cmd_plugin_package)

    plugin_http = plugin_package_sub.add_parser(
        "http",
        help=(
            "Render a Codex/self-hosted HTTP MCP plugin package that reads "
            "its bearer token from an environment variable."
        ),
    )
    plugin_http.add_argument("--url", required=True)
    plugin_http.add_argument(
        "--bearer-env",
        default="RUNNER_MCP_PLUGIN_TOKEN",
        help="Environment variable name containing the bearer token.",
    )
    plugin_http.add_argument("--output", required=True)
    plugin_http.add_argument("--overwrite", action="store_true")
    plugin_http.add_argument(
        "--show-output-location",
        action="store_true",
        help="Explicitly print the generated local package path.",
    )
    plugin_http.set_defaults(func=cmd_plugin_package)

    serve = subparsers.add_parser(
        "serve",
        help="Run Runner MCP using the private local configuration.",
    )
    serve.add_argument(
        "--host",
        default="127.0.0.1",
        help="Bind host. Loopback is the safe default.",
    )
    serve.add_argument(
        "--port",
        type=int,
        default=8000,
        choices=range(1, 65536),
        metavar="PORT",
    )
    serve.add_argument(
        "--allow-public-bind",
        action="store_true",
        help="Explicitly allow a non-loopback bind. TLS termination is still required.",
    )
    serve.add_argument(
        "--log-level",
        choices=("critical", "error", "warning", "info"),
        default="info",
    )
    serve.set_defaults(func=cmd_serve)

    return parser



def main_from_original_owner(
    argv: Sequence[str],
    *,
    original_owner_port: OriginalOwnerServePort,
) -> int:
    """Private, in-process serve entry for the authenticated original owner.

    The owner itself must independently construct and authenticate the
    existing callbacks, each CURRENT post-bootstrap service generation and
    its original wheel/serving identity (not historical .232 OLD slots). This entry does not discover an owner via
    environment/CLI/files, create a principal, grant installer authority or
    make a new service. The ordinary published console entrypoint remains
    main and must never call this function without a trusted owner.

    Preserve the original service's fixed argv while allowing the original
    manager to pass its already-authenticated owner object directly. Never
    allow that object to be carried into another CLI command.
    """
    port = _qualified_owner_serve_port(original_owner_port)
    if port is None:
        raise OnboardingError("Original authenticated self-update owner port unavailable")
    args = build_parser().parse_args(argv)
    if args.func is not cmd_serve:
        raise OnboardingError("Original owner launcher is restricted to serve")
    return cmd_serve(args, original_owner_port=port)


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except (OnboardingError, RuntimeError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
