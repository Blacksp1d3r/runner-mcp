# KOP | Eigenaar: Blacksp1d3r | Project: Runner-MCP | Programma: F35 | Aangemaakt in versie: 0.1.201 | Datum: 2026-11-28 | Doel: disposable fixed lifecycle proof
"""Test-only real user-systemd proof on the existing #866 disposable fixture.

Do not execute on a real serving host. The synthetic guard does not establish
Fabric authority. No new service, workflow, installed dependency or host path.
"""
from __future__ import annotations

import hashlib
import os
import subprocess
from pathlib import Path

from runner_mcp.bounded_maintenance_executor import (
    Binding,
    BoundedMaintenanceExecutor,
    CustodyProof,
    CustodyState,
    Generation,
    Observation,
    Outcome,
    Phase,
    Promotion,
    PromotionLineage,
    Release,
    Request,
)

UNIT = "runner-mcp-866-disposable-lifecycle.service"
ORIGINAL = b"""[Unit]
Description=Runner-MCP isolated M2 lifecycle proof
[Service]
Type=simple
ExecStart=/usr/bin/sleep 300
Restart=on-failure
RestartSec=1
[Install]
WantedBy=default.target
"""
CANDIDATE = ORIGINAL.replace(b"/usr/bin/sleep 300", b"/usr/bin/sleep 301")
READY = CANDIDATE + b"\n# synthetic separately sealed ready selector\n"
PROPERTIES = (
    "LoadState", "ActiveState", "MainPID", "NeedDaemonReload",
    "ExecStart", "FragmentPath", "ControlGroup",
)


def require(ok, reason):
    if not ok:
        raise RuntimeError(reason)


def ctl(*args):
    return subprocess.run(
        ["/usr/bin/systemctl", *args],
        check=True, capture_output=True, text=True, timeout=15,
        stdin=subprocess.DEVNULL,
    ).stdout


def sha(value):
    return hashlib.sha256(value).hexdigest()


def boot():
    return Path("/proc/sys/kernel/random/boot_id").read_text().strip()


def generation(pid):
    proc = Path("/proc") / str(pid)
    require(proc.stat().st_uid == os.getuid(), "wrong fixture process owner")
    ticks = int((proc / "stat").read_text().rsplit(")", 1)[1].split()[19])
    return Generation(boot(), pid, ticks)


def manager():
    pid = int(ctl("show", f"user@{os.getuid()}.service", "-p", "MainPID", "--value"))
    require(pid > 1, "missing disposable user manager")
    value = generation(pid)
    return sha(f"{value.boot}:{value.pid}:{value.start_ticks}".encode())


def props():
    raw = ctl("--user", "show", UNIT, *(f"--property={p}" for p in PROPERTIES))
    values = dict(line.split("=", 1) for line in raw.splitlines() if "=" in line)
    require(set(values) == set(PROPERTIES), "missing fixture properties")
    return values


def artifact(seconds):
    # This is a synthetic release identity for the fixed sleep fixture only.
    binary = Path("/usr/bin/sleep").read_bytes()
    return sha(hashlib.sha256(binary).digest() + str(seconds).encode("ascii"))


class DisposableHost:
    def __init__(self, promotion=False):
        self.promotion = promotion
        self.path = Path.home() / ".config/systemd/user" / UNIT
        self.manager = manager()
        self.boot = boot()
        self.cgroup = None
        self.original = Release(sha(ORIGINAL), artifact(300))
        self.candidate = Release(sha(CANDIDATE), artifact(301))
        self.receipt_digest = sha(ORIGINAL + CANDIDATE)
        self.ready = Release(sha(READY), artifact(301))
        self.ready_receipt_digest = sha(ORIGINAL + CANDIDATE + READY)

    def fixture_bytes(self):
        require(
            not self.path.is_symlink() and self.path.is_file()
            and self.path.stat().st_uid == os.getuid(),
            "fixture unit identity",
        )
        value = self.path.read_bytes()
        allowed = (ORIGINAL, CANDIDATE, READY) if self.promotion else (ORIGINAL, CANDIDATE)
        require(value in allowed, "unexpected fixture bytes")
        return value

    def observe(self):
        require(manager() == self.manager and boot() == self.boot, "manager drift")
        raw = self.fixture_bytes()
        seconds = 300 if raw == ORIGINAL else 301
        release = self.original if raw == ORIGINAL else (
            self.candidate if raw == CANDIDATE else self.ready
        )
        current = props()
        require(
            current["FragmentPath"] == str(self.path)
            and current["LoadState"] == "loaded"
            and current["NeedDaemonReload"] == "no"
            and f"argv[]=/usr/bin/sleep {seconds} ;" in current["ExecStart"],
            "fixture selector not effective",
        )
        state = current["ActiveState"]
        pid = int(current["MainPID"])
        jobs = ctl("--user", "list-jobs", "--no-legend", "--no-pager")
        pending = sum(
            len(line.split()) > 1 and line.split()[1] == UNIT
            for line in jobs.splitlines()
        )
        if current["ControlGroup"]:
            group = Path("/sys/fs/cgroup") / current["ControlGroup"].lstrip("/")
            require(group.name == UNIT and group.is_relative_to("/sys/fs/cgroup"),
                    "wrong fixture cgroup")
            require(self.cgroup is None or self.cgroup == group, "cgroup drift")
            self.cgroup = group
        require(self.cgroup is not None, "fixture cgroup not previously observed")
        if self.cgroup.exists():
            events = dict(
                line.split() for line in (self.cgroup / "cgroup.events").read_text().splitlines()
            )
            require(events.get("populated") in ("0", "1"), "cgroup state unavailable")
            empty = events["populated"] == "0"
        else:
            empty = True
        if state == "active":
            require(pid > 1 and not empty, "active fixture process missing")
            process = generation(pid)
            proc = Path("/proc") / str(pid)
            require(
                (proc / "exe").resolve() == Path("/usr/bin/sleep").resolve()
                and (proc / "cmdline").read_bytes()
                == b"/usr/bin/sleep\0" + str(seconds).encode() + b"\0",
                "running fixture artifact differs",
            )
            # The fixed fixture has no network listener. Check actual process
            # socket inodes against the current kernel TCP listener roster.
            held = set()
            for fd in (proc / "fd").iterdir():
                try:
                    held.add(os.readlink(fd))
                except FileNotFoundError:
                    continue
            for name in ("tcp", "tcp6"):
                for line in Path("/proc/net", name).read_text().splitlines()[1:]:
                    columns = line.split()
                    if len(columns) >= 10 and columns[3] == "0A":
                        require(f"socket:[{columns[9]}]" not in held, "fixture listener")
            require(generation(pid) == process, "process generation drift")
            identity = release.artifact_digest
            # Synthetic readiness label only; not an HTTP hold proof.
            ready = "held" if self.promotion and raw == CANDIDATE else "ready"
        else:
            require(state == "inactive" and pid == 0 and empty, "fixture not stopped")
            process, identity, ready = None, None, "not-running"
        require(
            props() == current and self.fixture_bytes() == raw
            and manager() == self.manager and boot() == self.boot,
            "fixture readback drift",
        )
        return Observation(
            "disposable-fixture", self.manager, self.boot, release.selector_digest,
            process, identity, "absent", empty, pending, True, state, ready,
            custody=CustodyProof(
                CustodyState.ORIGINAL if raw == ORIGINAL else CustodyState.CANDIDATE,
                self.ready_receipt_digest if raw == READY else self.receipt_digest,
            ),
        )

    def generation_absent(self, old):
        require(old.boot == boot() == self.boot, "boot drift")
        try:
            return generation(old.pid) != old
        except FileNotFoundError:
            return True

    def stop(self):
        ctl("--user", "stop", UNIT)

    def start(self):
        ctl("--user", "start", UNIT)

    def reload_manager(self):
        ctl("--user", "daemon-reload")

    def replace(self, old, new):
        # Test-only exact preimage replacement. Production owner uses retained
        # F35/AF227 custody; this fixture is not a replacement for that code.
        require(self.fixture_bytes() == old, "fixture preimage drift")
        tmp = self.path.with_suffix(".disposable-f35-next")
        with tmp.open("xb") as stream:
            stream.write(new)
            stream.flush()
            os.fsync(stream.fileno())
        require(self.fixture_bytes() == old, "fixture preimage changed")
        os.replace(tmp, self.path)

    def select_candidate(self):
        self.replace(ORIGINAL, CANDIDATE)

    def select_ready_candidate(self):
        require(self.promotion, "promotion not enabled")
        self.replace(CANDIDATE, READY)

    def select_original(self):
        previous = self.fixture_bytes()
        require(previous in (CANDIDATE, READY), "unexpected restore preimage")
        self.replace(previous, ORIGINAL)


class DisposableAuthority:
    """Synthetic guard ONLY; no real Fabric lease or durable authority."""

    def __init__(self):
        self.used = set()
        self.current = None
        self.previous = None
        self.held_generation = None

    def revalidate(self, request):
        require(self.current == request, "fixture reservation changed")

    def execute_once(self, request, action):
        if request.phase in self.used:
            return Outcome("BLOCKED", "fixture-replay")
        if request.lineage is not None:
            require(
                request.lineage == PromotionLineage(self.held_generation, self.previous),
                "fixture predecessor receipt drift",
            )
        self.used.add(request.phase)
        self.current = request
        try:
            result = action(self)
            if result.state == "OBSERVED":
                self.previous = sha(repr((request, result)).encode())
                if request.phase is Phase.START_CANDIDATE:
                    self.held_generation = result.after.generation
            return result
        finally:
            self.current = None


def qualify_cycle(promotion=False):
    host = DisposableHost(promotion)
    require(host.fixture_bytes() == ORIGINAL, "original fixture absent")
    state = props()
    require(
        state["ActiveState"] == "inactive" and state["MainPID"] == "0"
        and state["NeedDaemonReload"] == "no"
        and state["FragmentPath"] == str(host.path),
        "STOP: unexpected preexisting fixture state",
    )
    # Setup only the existing synthetic unit; outer shell owns cleanup.
    host.start()
    before = host.observe()
    old = before.generation
    require(old is not None, "old fixture generation absent")
    binding = Binding(
        "disposable-operation", "disposable-owner", 1, "disposable-registry",
        sha(ORIGINAL + CANDIDATE + READY if promotion else ORIGINAL + CANDIDATE),
        "disposable-fixture", host.manager, host.original, host.candidate, old, False,
        candidate_readiness="held" if promotion else "ready",
        receipt_digest=host.receipt_digest,
        promotion=Promotion(host.ready, host.ready_receipt_digest) if promotion else None,
    )
    authority = DisposableAuthority()
    executor = BoundedMaintenanceExecutor(binding=binding, host=host, authority=authority)

    def execute(phase, retired, lineage=None):
        result = executor.execute(Request(binding, phase, host.observe(), retired, lineage))
        require(result.state == "OBSERVED" and result.after is not None,
                f"fixture phase failed: {phase.value}:{result.reason}")
        return result.after

    stopped = execute(Phase.STOP_ORIGINAL, old)
    require(stopped.cgroup_empty and host.generation_absent(old), "old fixture not gone")
    started = execute(Phase.START_CANDIDATE, old)
    candidate = started.generation
    require(candidate is not None and candidate != old, "candidate generation missing")
    retired = candidate
    lineage = None
    if promotion:
        require(started.readiness == "held", "held fixture not observed")

        def predecessor():
            return PromotionLineage(candidate, authority.previous)

        execute(Phase.STOP_HELD_FOR_PROMOTION, candidate, predecessor())
        ready = execute(Phase.START_READY_CANDIDATE, candidate, predecessor())
        require(
            ready.generation is not None and ready.generation not in (old, candidate)
            and ready.readiness == "ready" and host.fixture_bytes() == READY,
            "fresh ready fixture not observed",
        )
        retired = ready.generation
        execute(Phase.STOP_READY_CANDIDATE, retired, predecessor())
        lineage = predecessor()
    else:
        execute(Phase.STOP_CANDIDATE, candidate)
    restored = execute(Phase.RESTORE_ORIGINAL, retired, lineage).generation
    require(
        restored is not None and restored not in (old, candidate, retired)
        and host.fixture_bytes() == ORIGINAL
        and host.generation_absent(old) and host.generation_absent(candidate)
        and host.generation_absent(retired),
        "original fixture recovery not proved",
    )
    # Return to the outer test's inactive, byte-identical fixture prestate.
    host.stop()
    require(host.observe().cgroup_empty and host.generation_absent(restored),
            "fixture cleanup not proved")


def main():
    require(
        os.environ.get("GITHUB_ACTIONS") == "true"
        and os.environ.get("RUNNER_ENVIRONMENT") == "github-hosted"
        and os.geteuid() != 0 and Path("/proc/1/comm").read_text().strip() == "systemd",
        "STOP: not the existing disposable CI target",
    )
    qualify_cycle()
    print("F35_DISPOSABLE_SYSTEMD_STOP_START_RESTORE=PASS")
    qualify_cycle(promotion=True)
    print("F35_DISPOSABLE_SYSTEMD_HELD_TO_READY_RESTORE=PASS")
    print("F35_ACTUAL_FABRIC_AUTHORITY=NOT_TESTED")


if __name__ == "__main__":
    main()
