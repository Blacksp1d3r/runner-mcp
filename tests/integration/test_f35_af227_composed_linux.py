"""#341 physically composed *disposable* user-systemd + AF227 V3 + F35 JIT trial.

Uses pinned, genuine first-party AF227 E8NativeFiles and custody and the
genuine first-party F35 ManualSingleHostAPIAuthority journaling/guard/C3.
The Linux service and AF profile are real. The binary at the immutable AF e8
path is an explicitly **test-only** loopback responder, NOT the production
e8 wheel; SQL is an isolated fake relay. This tests native process/file/phase
coupling and restoration, not production source-wheel or SQL ACK acceptance.

Run ONLY on a disposable GitHub-hosted Linux runner with a user systemd bus.
"""
from __future__ import annotations

import hashlib
import http.client
import json
import os
import shutil
import socket
import subprocess
import sys
from dataclasses import replace
from pathlib import Path

import pytest

if os.environ.get("RUN_F35_AF227_NATIVE_INTEGRATION") != "1":
    pytest.skip("separate disposable native integration job only", allow_module_level=True)

from aifordable_api.af227_e8_native_custody import (
    CANDIDATE_RELEASE,
    ORIGINAL_RELEASE,
    E8NativeCustodyReader,
)
from aifordable_api.af227_e8_native_files import (
    HELD_HASH,
    NORMAL_HASH,
    READY_HASH,
    E8NativeFiles,
)
from aifordable_api.af227_unit_profile_templates import E8_REVIEW_IMMUTABLE_ROOT
from runner_fabric.f35_manual_single_host import (
    Exclusion,
    ManualScope,
    ManualSingleHostAPIAuthority,
    ManualSQLClaim,
)

from runner_mcp.bounded_maintenance_executor import (
    Binding,
    BoundedMaintenanceExecutor,
    Generation,
    NormalPolicyPhasePlan,
    NormalPolicyProfile,
    NormalPublicationEvidence,
    Phase,
    Promotion,
    PromotionLineage,
    Release,
    Request,
)
from runner_mcp.f35_af227_native_fixedhost import (
    AF227LoadedOwnerObservation,
    AF227OwnerFixedHost,
    AF227VerifiedCustodyAdapter,
    native_policy_digest,
)
from runner_mcp.f35_original_api_native_manager import OriginalOwnerUserSystemd


UNIT = "aifordable-control-api.service"
PORT = 8010
OP_A = "a" * 32
OP_B = "b" * 32
TEST_ONLY_HEADER = b"runner-mcp-341-disposable-response"
ROOT = Path(os.environ["AF227_PINNED_ROOT"]).resolve()


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def invoke(*args: str) -> str:
    result = subprocess.run(
        list(args), check=True, capture_output=True, text=True, timeout=30,
    )
    return result.stdout.strip()


class TestLoadedCode:
    """Actually inspect the test process executable, cmdline, boot/ticks and file.

    Does NOT assert the fake e8 test responder is the genuine AIfordable wheel.
    """

    def __init__(self, manager: OriginalOwnerUserSystemd, old: Path, e8: Path):
        self.manager = manager
        self.old = old
        self.e8 = e8

    def inspect_loaded(self, generation: Generation) -> AF227LoadedOwnerObservation:
        if self.manager._generation(generation.pid, generation.boot) != generation:
            raise AssertionError("real test process generation changed")
        raw = (Path("/proc") / str(generation.pid) / "cmdline").read_bytes()
        exe = os.readlink(Path("/proc") / str(generation.pid) / "exe")
        assert Path(exe).is_file(), "loaded executable absent"
        env = (
            Path("/proc") / str(generation.pid) / "environ"
        ).read_bytes().split(b"\x00")
        if os.fsencode(self.e8) in raw.split(b"\x00"):
            target = self.e8
            readiness = (
                "held" if b"AIFORDABLE_F35_PRE_ADMISSION_HOLD=1" in env else "ready"
            )
        elif os.fsencode(self.old) in raw.split(b"\x00"):
            target = self.old
            readiness = "ready"
        else:
            raise AssertionError("real loaded process is not our owned test executable")
        before = target.stat()
        with target.open("rb") as source:
            loaded = source.read()
            current = os.fstat(source.fileno())
        assert (
            before.st_ino, before.st_size, before.st_mtime_ns
        ) == (current.st_ino, current.st_size, current.st_mtime_ns)
        assert self.manager._generation(generation.pid, generation.boot) == generation
        return AF227LoadedOwnerObservation(generation, digest(loaded), readiness)


class IsolatedRelay:
    """No original SQL: fake only the issuer/ACK port of genuine F35 journal."""

    def __init__(self):
        self.claimed = False
        self.acknowledged = False
        self.terminal = None

    def claim(self, scope: ManualScope) -> ManualSQLClaim:
        assert not self.claimed
        self.claimed = True
        return ManualSQLClaim(
            "f35:api:" + scope.plan_digest[:32], digest(b"isolated-claim"), 1, 2,
        )

    def verify_claim(self, scope: ManualScope, claim: ManualSQLClaim) -> None:
        assert self.claimed and claim.fingerprint == digest(b"isolated-claim")

    def publish_terminal(
        self, scope, claim, phase_head: str, native_digest: str, expected_outcome: str,
    ) -> str:
        assert self.terminal is None
        assert len(phase_head) == len(native_digest) == 64
        self.terminal = (phase_head, native_digest, expected_outcome)
        return digest((phase_head + native_digest + expected_outcome).encode("ascii"))

    def verify_terminal_ack(
        self, scope, claim, result_ref, phase_head, native_digest, expected_outcome,
    ) -> None:
        assert self.terminal == (phase_head, native_digest, expected_outcome)
        assert result_ref == digest(
            (phase_head + native_digest + expected_outcome).encode("ascii")
        )
        self.acknowledged = True


class IsolatedOwner:
    """The F35 guard reads the *real test-only* manager/cgroup/port each time."""

    def __init__(self, manager: OriginalOwnerUserSystemd, actor: E8NativeFiles):
        self.manager = manager
        self.actor = actor
        self.host = None

    def authorize(self, scope) -> None:
        assert os.geteuid() == scope.expected_uid

    def exclusions(self, scope) -> Exclusion:
        actual = self.manager.observe()
        assert actual.boot and actual.unit_loaded and actual.pending_jobs == 0
        return Exclusion(
            os.uname().nodename, os.geteuid(), digest(b"isolated-one-host"),
            True, True, True, True,
        )

    def revalidate_effect(self, scope, request, claim) -> None:
        sample = self.manager.observe()
        assert sample.unit_loaded and sample.pending_jobs == 0

    def native_result_digest(self, scope, request, result) -> str:
        assert result.after is not None and self.host is not None
        actual = self.host.observe()
        assert result.after == actual, "F35 native result != actual live process/files"
        return digest(repr(actual).encode("ascii"))

    def verify_native_recovery(self, scope, request, receipt_sha256) -> None:
        path = self.actor.recovery / (
            "af227-e8-recovery-bootstrap-" + scope.operation + ".json"
        )
        assert digest(path.read_bytes()) == receipt_sha256

    def verify_terminal_native(self, scope, claim, outcome, native_digest) -> None:
        assert self.host is not None
        sample = self.host.observe()
        assert sample.state == "active" and sample.listener == "owned"
        assert sample.readiness == "ready"
        assert outcome == "restored_original"
        assert sample.selector_digest == self.host._binding.original.selector_digest
        assert sample.artifact_digest == self.host._binding.original.artifact_digest


LOOPBACK_SCRIPT = """#!/usr/bin/env python3
import http.server
import os

class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != '/healthz':
            self.send_error(404)
            return
        held = os.environ.get('AIFORDABLE_F35_PRE_ADMISSION_HOLD') == '1'
        body = (b'{"status":"held","reason":"original-pre-admission"}'
                if held else b'{"status":"ok"}')
        self.send_response(503 if held else 200)
        self.send_header('Content-Type', 'application/json')
        if held:
            self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_args):
        pass

http.server.HTTPServer(('127.0.0.1', 8010),Handler).serve_forever()
"""


def prepare_executable() -> Path:
    """Test executable at AF's *unchanged* immutable path, only on GH-hosted CI."""
    assert os.environ.get("GITHUB_ACTIONS") == "true"
    assert os.environ.get("RUNNER_ENVIRONMENT") == "github-hosted"
    assert Path("/proc/1/comm").read_text().strip() == "systemd"
    bin_dir = Path(E8_REVIEW_IMMUTABLE_ROOT)
    assert bin_dir.is_absolute() and str(bin_dir).startswith("/home/")
    assert not bin_dir.exists(), "never replace an existing (possibly real) release"
    # All paths come from pinned AF227 source; don't publish private target data.
    uid, gid = os.geteuid(), os.getegid()
    first = Path("/home") / bin_dir.parts[2]
    assert not first.exists(), "host already has this user home; STOP"
    invoke("sudo", "install", "-d", "-m", "0700", "-o", str(uid), "-g", str(gid), str(first))
    bin_dir.mkdir(parents=True, mode=0o700)
    venv = bin_dir.parent
    # The stock Python venv is our own, no PyPI or third-party package install.
    invoke(sys.executable, "-m", "venv", "--without-pip", str(venv))
    python = bin_dir / "python"
    site = invoke(
        str(python), "-c", "import site;print(site.getsitepackages()[0])",
    )
    package = Path(site) / "aifordable_api"
    package.mkdir(mode=0o700)
    (package / "__init__.py").write_text("", encoding="utf8")
    source = ROOT / "services/api/src/aifordable_api/af227_startpost.py"
    shutil.copyfile(source, package / "af227_startpost.py")
    exe = bin_dir / "aifordable-control-api"
    exe.write_text(
        "#!" + str(python) + "\n" + LOOPBACK_SCRIPT.split("\n", 1)[1],
        encoding="utf8",
    )
    exe.chmod(0o700)
    return exe


@pytest.fixture(scope="module")
def fake_source_executable() -> Path:
    return prepare_executable()


@pytest.fixture
def actual_owner(tmp_path, fake_source_executable):
    assert os.environ.get("GITHUB_ACTIONS") == "true"
    uid = os.geteuid()
    assert uid != 0
    assert Path("/proc/1/comm").read_text().strip() == "systemd"
    unit_dir = Path.home() / ".config/systemd/user"
    unit_dir.mkdir(parents=True, exist_ok=True)
    unit = unit_dir / UNIT
    dropin = unit_dir / (UNIT + ".d")
    assert not unit.exists() and not unit.is_symlink() and not dropin.exists()
    # Confirm 8010 isn't occupied by a foreign process on the disposable runner.
    probe = socket.socket()
    try:
        probe.bind(("127.0.0.1", PORT))
    finally:
        probe.close()
    baseline_script = tmp_path / "original-test-api.py"
    baseline_script.write_text(LOOPBACK_SCRIPT, encoding="utf8")
    baseline_script.chmod(0o700)
    baseline = (
        "[Unit]\nDescription=disposable AF227 original-test unit\n"
        "[Service]\nType=simple\nRestart=no\nRestartForceExitStatus=\n"
        "ExecStart=" + str(baseline_script) + "\n"
        "[Install]\nWantedBy=default.target\n"
    ).encode("ascii")
    assert len(baseline) > 100
    unit.write_bytes(baseline)
    unit.chmod(0o644)
    invoke("systemctl", "--user", "daemon-reload")
    try:
        invoke("systemctl", "--user", "start", UNIT)
        manager = OriginalOwnerUserSystemd(
            unit=UNIT, owner_uid=uid, listener_port=PORT,
        )
        first = manager.observe()
        assert first.state == "active" and first.listener == "owned"
        yield (tmp_path, manager, baseline, baseline_script, fake_source_executable)
    finally:
        invoke("systemctl", "--user", "stop", UNIT)
        unit.unlink()
        invoke("systemctl", "--user", "daemon-reload")
        if dropin.exists():
            raise AssertionError("native AF227 test did not restore original dropin")
        # The GH runner, including the first-party test fake at AF's pinned
        # release path, is disposed of after this job. No production host touch.


def prepared_operation(owner, op: str):
    tmp_path, manager, baseline, old, fake_e8 = owner
    serving = tmp_path / "serving"
    serving.mkdir(mode=0o700)
    releases = serving / "releases"
    releases.mkdir(mode=0o700)
    for name in (ORIGINAL_RELEASE, CANDIDATE_RELEASE):
        (releases / name).mkdir(mode=0o700)
    (serving / "current").symlink_to("releases/" + ORIGINAL_RELEASE)
    recovery = tmp_path / "private-recovery"
    fixture = (
        ROOT / "services/api/deploy/control-api/aifordable-control-api-private.service.in"
    ).read_bytes()
    files = E8NativeFiles(
        Path.home() / ".config/systemd/user", recovery, fixture,
        uid=os.geteuid(), gid=os.getegid(),
        original_unit_hash=digest(baseline),
    )
    reader = E8NativeCustodyReader(files, serving)
    root = tmp_path / "f35-private"
    root.mkdir(mode=0o700)
    plan = digest(("plan-" + op).encode("ascii"))
    scope = ManualScope(
        operation=op, owner="isolated-owner", source_revision="1" * 40,
        topology_revision="disposable-v1", topology_digest=digest(b"topology"),
        plan_digest=plan, resource_digest=digest(b"resource"),
        target="api", resources=("api", "sql"), expected_uid=os.geteuid(),
    )
    owner_adapter = IsolatedOwner(manager, files)
    relay = IsolatedRelay()
    authority = ManualSingleHostAPIAuthority(
        scope=scope, root=root, owner=owner_adapter, relay=relay,
        expected_host=os.uname().nodename,
    )
    fence = authority.acquire()
    assert fence == 1
    start_request = Request(
        binding=Binding(
            operation=op, owner=scope.owner, fence=fence,
            topology_revision=scope.topology_revision, plan_digest=plan,
            target=scope.target, manager=UNIT,
            original=Release(digest(b"placeholder-original"), digest(old.read_bytes())),
            candidate=Release(HELD_HASH, digest(fake_e8.read_bytes())),
            original_generation=manager.observe().generation,
            listener_required=True, candidate_readiness="held",
            receipt_digest=digest(b"placeholder-recovery"),
        ),
        phase=Phase.STOP_ORIGINAL,
        expected_before=None, retired=manager.observe().generation,
    )
    bootstrap_sha = authority.bootstrap_native_recovery(
        start_request,
        lambda active_digest: files.initialize_private_recovery(op, active_digest),
    )
    origin = reader.create_original_receipt(op, bootstrap_sha)
    binding = replace(
        start_request.binding,
        original=Release(origin.selector_digest, digest(old.read_bytes())),
        receipt_digest=origin.receipt_digest,
    )
    loaded = TestLoadedCode(manager, old, fake_e8)
    host = AF227OwnerFixedHost(
        binding=binding, manager=manager, files=files,
        custody=AF227VerifiedCustodyAdapter(
            reader, original_receipt_sha256=origin.receipt_digest,
        ),
        loaded=loaded, normal_profile=None, authority=authority,
    )
    owner_adapter.host = host
    return authority, relay, files, reader, binding, host


def event_receipt(authority, phase: Phase) -> str:
    """Read actual fsynced F35 owner journal, never fabricate previous receipts."""
    path = authority._root / ".f35-manual-api-only.v1.jsonl"
    from runner_fabric.f35_manual_single_host import _canonical
    found = []
    for raw in path.read_bytes().splitlines():
        pair = json.loads(raw)
        assert digest(_canonical(pair["event"])) == pair["sha256"]
        if pair["event"]["phase"] == phase.value and pair["event"]["state"] == "observed":
            found.append(pair["sha256"])
    assert len(found) == 1
    return found[0]


def action(host, binding: Binding, phase: Phase, retired: Generation, *,
           lineage: PromotionLineage | None = None,
           normal_plan: NormalPolicyPhasePlan | None = None):
    before = host.observe()
    request = Request(binding, phase, before, retired, lineage)
    outcome = BoundedMaintenanceExecutor(
        binding=binding, host=host, authority=host.executor_authority(),
        normal_plan=normal_plan,
    ).execute(request)
    assert outcome.state == "OBSERVED", (phase.value, outcome)
    assert outcome.after == host.observe()
    return request, outcome


def prepare_to_ready(owner, op: str):
    authority, relay, files, reader, binding, host = prepared_operation(owner, op)
    old_generation = binding.original_generation
    _req_stop, stopped = action(host, binding, Phase.STOP_ORIGINAL, old_generation)
    assert stopped.after.state == "inactive"
    _req_held, held = action(host, binding, Phase.START_CANDIDATE, old_generation)
    held_generation = held.after.generation
    assert held_generation != old_generation
    assert host._ready_sha and host._held_sha
    native = reader.observe(op, binding.receipt_digest)
    assert native.phase == "held" and native.ready_receipt_sha256 == host._ready_sha
    admitted = host.bind_prepared_promotion(
        Promotion(Release(READY_HASH, binding.candidate.artifact_digest),
                  host._ready_sha),
        previous=held,
    )
    binding = admitted
    lineage = PromotionLineage(held_generation, event_receipt(authority, Phase.START_CANDIDATE))
    _, stop_held = action(
        host, binding, Phase.STOP_HELD_FOR_PROMOTION, held_generation, lineage=lineage,
    )
    assert stop_held.after.state == "inactive"
    ready_request, ready_outcome = action(
        host, binding, Phase.START_READY_CANDIDATE, held_generation, lineage=lineage,
    )
    assert ready_outcome.after.state == "active" and ready_outcome.after.readiness == "ready"
    assert host._normal_sha and reader.observe(op,binding.receipt_digest).normal_receipt_sha256 == host._normal_sha
    return authority, relay, files, reader, binding, host, lineage, ready_request, ready_outcome


@pytest.mark.parametrize("recover_after_p", [False, True])
def test_actual_disposable_owner_native_recovery(actual_owner, recover_after_p):
    op = OP_B if recover_after_p else OP_A
    authority, relay, _files, reader, binding, host, lineage, ready_request, ready_outcome = (
        prepare_to_ready(actual_owner, op)
    )
    ready_generation = ready_outcome.after.generation
    original_generation = binding.original_generation
    if not recover_after_p:
        _, stopped = action(
            host, binding, Phase.STOP_READY_CANDIDATE, ready_generation,
            lineage=lineage,
        )
        assert stopped.after.state == "inactive"
        _, restored = action(
            host, binding, Phase.RESTORE_ORIGINAL, ready_generation,
            lineage=lineage,
        )
        assert restored.after.generation not in (
            original_generation, lineage.held_generation, ready_generation,
        )
        assert reader.observe_original_twice(op, binding.receipt_digest)[0].phase == "original"
    else:
        sample = host._manager.observe()
        assert sample.effective_restart == "no"
        normal_profile = NormalPolicyProfile(
            Release(NORMAL_HASH, binding.promotion.ready.artifact_digest),
            host.prepared_normal_receipt_sha256(),
            native_policy_digest(sample),
            native_policy_digest(replace(sample, effective_restart="on-failure")),
            True,
        )
        host.bind_prepared_normal_profile(normal_profile)
        ready_f35_sha = event_receipt(authority, Phase.START_READY_CANDIDATE)
        plan = NormalPolicyPhasePlan(
            profile=normal_profile, ready_request=ready_request,
            ready_outcome=ready_outcome, ready_receipt_digest=ready_f35_sha,
        )
        pre_p = host.observe_policy()
        _, _published = action(
            host, binding, Phase.PUBLISH_NORMAL_POLICY, original_generation,
            lineage=lineage, normal_plan=plan,
        )
        post_p = host.observe_policy()
        assert post_p.observation.selector_digest == NORMAL_HASH
        assert post_p.observation.generation == ready_generation
        assert post_p.effective_restart == "no" and post_p.observation.need_daemon_reload
        publication = NormalPublicationEvidence(
            binding, ready_f35_sha, pre_p, post_p, host.observe_policy(),
        )
        plan = replace(
            plan, publication=publication,
            publication_receipt_digest=event_receipt(authority, Phase.PUBLISH_NORMAL_POLICY),
        )
        _, stopped = action(
            host, binding, Phase.STOP_PUBLISHED_NORMAL, ready_generation,
            lineage=lineage, normal_plan=plan,
        )
        assert stopped.after.state == "inactive"
        _, restored = action(
            host, binding, Phase.RESTORE_ORIGINAL_AFTER_P, ready_generation,
            lineage=lineage, normal_plan=plan,
        )
        assert restored.after.generation not in (
            original_generation, lineage.held_generation, ready_generation,
        )
        a,b=reader.observe_original_twice(op,binding.receipt_digest)
        assert a==b and a.phase=="original"
    sample = host.observe()
    assert sample.state == "active" and sample.listener == "owned"
    assert sample.artifact_digest == binding.original.artifact_digest
    conn = http.client.HTTPConnection("127.0.0.1", PORT, timeout=2)
    try:
        conn.request("GET", "/healthz")
        response = conn.getresponse()
        assert response.status == 200 and response.read() == b'{"status":"ok"}'
    finally:
        conn.close()
    ref = authority.publish_terminal_result()
    authority.acknowledge_and_release(binding.fence, ref)
    assert relay.acknowledged is True
