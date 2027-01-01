"""Send B3b runtime pulse from the EXISTING topology-heartbeat worker.

The AIfordable tunnel attestation is a separate, unchanged exchange.
B4 eventually implements runner-fabric/runtime_pulse_ingest. Until then the
bounded existing-config outbox retains events and never blocks Runner-MCP.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
from pathlib import Path
from typing import Any

from .autostart import KNOWN_UNITS
from .bridge_mcp_executor import LocalMCPClient, LocalMCPConfig
from .local_update_telemetry import (
    LocalPulseError,
    LocalPulseOutbox,
    LocalServicePulse,
    LocalUpdatePulse,
    MachineRisk,
)
from .onboarding import load_env_file, read_private_runtime

_COMMIT = re.compile(r"[a-f0-9]{40}\Z")
_SHA = re.compile(r"[a-f0-9]{64}\Z")
_VERSION = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+\Z")
_MAX_MANAGER_OUTPUT = 4096


def _systemd_properties(unit: str) -> dict[str, str] | None:
    try:
        completed = subprocess.run(
            ["systemctl", "--user", "show",
             "-p", "Id", "-p", "ActiveState", "-p", "MainPID", unit],
            input=None, capture_output=True, text=True, timeout=5,
            check=False,
        )
        if completed.returncode != 0 or len(completed.stdout) > _MAX_MANAGER_OUTPUT:
            return None
        values = {}
        for line in completed.stdout.splitlines():
            k, _, v = line.partition("=")
            if k not in {"Id", "ActiveState", "MainPID"} or k in values:
                return None
            values[k] = v
        if values.get("Id") != unit:
            return None
        return values
    except (OSError, subprocess.SubprocessError):
        return None


def _process_observation(pid: int) -> tuple[int | None, str | None]:
    """Only read process birth and bounded executable cmdline. No secret output."""
    try:
        line = Path(f"/proc/{pid}/stat").read_text(encoding="utf-8")
        fields = line.rsplit(") ", 1)[1].split()
        birth = int(fields[19])
        raw = Path(f"/proc/{pid}/cmdline").read_bytes()
        if not 0 < len(raw) < 4096 or birth < 1:
            return None, None
        exe = raw.split(b"\x00", 1)[0].decode("utf-8")
        if not Path(exe).is_absolute():
            return birth, None
        return birth, exe
    except (OSError, UnicodeError, IndexError, ValueError):
        return None, None


def observed_service_roster() -> tuple[LocalServicePulse, ...]:
    """Observe all installed user-systemd Runner-MCP roles, never guess PIDs."""
    rows: list[LocalServicePulse] = []
    for unit in KNOWN_UNITS:
        observed = _systemd_properties(unit)
        if observed is None:
            continue
        state = observed.get("ActiveState", "unknown")
        if state not in {"active", "inactive", "failed", "activating"}:
            state = "unknown"
        try:
            pid = int(observed.get("MainPID", "0"))
        except ValueError:
            pid = 0
        birth, path = _process_observation(pid) if pid > 1 else (None, None)
        source = "unknown"
        identity = "unverified"
        commit = None
        if path is not None:
            match = re.search(r"/releases/([a-f0-9]{40})/venv/bin/python", path)
            if match:
                source, identity, commit = "release", match.group(1), match.group(1)
            elif "fabric" in path.lower():
                source, identity = "fabric-slot", "unverified-fabric-slot"
        rows.append(LocalServicePulse(
            role=unit.removeprefix("runner-mcp-").removesuffix(".service"),
            unit=unit,
            state=state,
            pid=pid if birth is not None else None,
            start_ticks=birth,
            source_kind=source,
            source_identity=identity,
            version=None,  # process version is UNKNOWN without its own proof
            commit=commit,
        ))
    return tuple(rows)


def _local_runtime_status(endpoint: str, bearer_token: str) -> dict[str, Any] | None:
    try:
        client = LocalMCPClient(
            LocalMCPConfig(endpoint=endpoint, bearer_token=bearer_token,
                           request_timeout_seconds=30),
            allowed_tools=frozenset({"runtime_status"}),
            required_tools=frozenset({"runtime_status"}),
            client_name="runner-mcp-fabric-runtime-heartbeat",
            compatibility_preflight=False,
        )
        status = client._call_tool("runtime_status", {})
        return status if type(status) is dict else None
    except (OSError, RuntimeError, TypeError, ValueError, TimeoutError):
        return None


def collect_current_fabric_pulse(config_dir: Path) -> LocalUpdatePulse | None:
    """No manifest+current local serving proof => never invent live release."""
    try:
        paths, settings, _registry = read_private_runtime(config_dir)
        status = _local_runtime_status(settings.resource_url, settings.bearer_token)
        if (
            status is None
            or status.get("local_release_manifest_verified") is not True
            or type(status.get("self_update_ready")) is not bool
        ):
            return None
        version = status.get("version")
        commit = status.get("active_artifact_revision")
        digest = status.get("active_release_manifest_sha256")
        if (
            type(version) is not str or _VERSION.fullmatch(version) is None
            or type(commit) is not str or _COMMIT.fullmatch(commit) is None
            or type(digest) is not str or _SHA.fullmatch(digest) is None
        ):
            return None
        services = observed_service_roster()
        if not services:
            return None
        values = load_env_file(paths.env_file)
        risk_raw = values.get("RUNNER_MCP_MACHINE_RISK", "managed")
        risk = MachineRisk(risk_raw)
        machine = os.uname().nodename.split(".", 1)[0]
        if not machine or len(machine) > 80:
            return None
        return LocalUpdatePulse(
            machine=machine, operation_id=None, phase="heartbeat",
            loaded_version=version, loaded_commit=commit,
            release_manifest_sha256=digest,
            self_update_ready=status["self_update_ready"],
            risk=risk, from_version=None, from_commit=None,
            to_version=None, to_commit=None, services=services,
        )
    except (OSError, ValueError, RuntimeError, TypeError, LocalPulseError):
        return None


def configured_fabric_pulse_sender(config_dir: Path):
    """Reuse the already configured Fabric local MCP transport, if present.

    B4 must add the new ingest tool to Fabric. No AIfordable topology API is
    used for runtime observations or as a second state register.
    """
    try:
        _paths, settings, _registry = read_private_runtime(config_dir)
        if not settings.fabric_resource_url or not settings.fabric_bearer_token:
            return None
        client = LocalMCPClient(
            LocalMCPConfig(
                endpoint=settings.fabric_resource_url,
                bearer_token=settings.fabric_bearer_token,
                request_timeout_seconds=8,
            ),
            allowed_tools=frozenset({"runtime_pulse_ingest"}),
            required_tools=frozenset({"runtime_pulse_ingest"}),
            client_name="runner-mcp-fabric-runtime-heartbeat",
            compatibility_preflight=False,
            expected_component_id="runner-fabric",
        )
        def send(payload):
            raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
            response = client._call_tool(
                "runtime_pulse_ingest",
                {"pulse": payload, "sha256": hashlib.sha256(raw).hexdigest()},
            )
            return (
                type(response) is dict
                and response.get("accepted") is True
                and response.get("digest") == hashlib.sha256(raw).hexdigest()
            )
        return send
    except (OSError, RuntimeError, ValueError, TypeError):
        return None


def emit_current_fabric_heartbeat(config_dir: Path) -> bool:
    """Always preserve old tunnel heartbeat. Offline Fabric is nonfatal."""
    try:
        pulse = collect_current_fabric_pulse(config_dir)
        if pulse is None:
            return False
        outbox = LocalPulseOutbox(config_dir)
        outbox.append(pulse)
        send = configured_fabric_pulse_sender(config_dir)
        if send is not None:
            outbox.flush(send)
        return True
    except (OSError, RuntimeError, TypeError, ValueError):
        return False


# Existing private name retained for internal callers and focused tests.
_configured_fabric_sender = configured_fabric_pulse_sender
