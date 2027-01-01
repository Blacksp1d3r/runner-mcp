#!/usr/bin/env bash
# Disposable CI: two automatic successes, root-only drill rollback and retry.
set -Eeuo pipefail
if [[ "$GITHUB_ACTIONS" != true || "$RUNNER_ENVIRONMENT" != github-hosted ||
      "$RUNNER_MCP_B5_CI_ONLY" != 1 || "$(id -u)" == 0 ||
      "$(ps -p 1 -o comm=)" != systemd ||
      "$RUNNER_TEMP" != /home/runner/work/_temp* ]]; then
  echo 'B5_CI_DENIED: not disposable GitHub-hosted systemd' >&2
  exit 1
fi
repo_root="$(git -C "$(dirname "${BASH_SOURCE[0]}")" rev-parse --show-toplevel)"
cd "$repo_root"
base_sha="$(git rev-parse HEAD)"
test "$base_sha" = "$EXACT_PR_HEAD"
fabric_url="${RF_UPD_02_FABRIC_URL:-}"
fabric_bearer="${RF_UPD_02_FABRIC_BEARER:-}"
if [[ -n "$fabric_url" || -n "$fabric_bearer" ]]; then
  test -n "$fabric_url" && test -n "$fabric_bearer"
fi
read -r base_version candidate_version second_version < <(python - <<'PY_VERSIONS'
import tomllib
v = tomllib.load(open("pyproject.toml", "rb"))["project"]["version"]
major, minor, patch = (int(x) for x in v.split("."))
assert (major, minor) == (0, 1) and patch >= 250
print(v, f"{major}.{minor}.{patch+1}", f"{major}.{minor}.{patch+2}")
PY_VERSIONS
)
root="$(mktemp -d "$RUNNER_TEMP/b5-disposable.XXXXXX")"
unitdir="$HOME/.config/systemd/user"
unit="$unitdir/runner-mcp.service"
dropdir="$unitdir/runner-mcp.service.d"
drop="$dropdir/zzzzz-f30-0249.conf"
starter="$unitdir/runner-mcp-local-update.service"
timer="$unitdir/runner-mcp-local-update.timer"
owner=/etc/runner-mcp
grant="$owner/local-release-approval.json"
drill="$owner/rollback-drill.json"
if [[ -e "$unit" || -L "$unit" || -e "$dropdir" ||
      -e "$starter" || -e "$timer" || -e "$owner" || -L "$owner" ]]; then
  echo 'B5_CI_DENIED: foreign user unit or root-grant store' >&2
  exit 1
fi
cleanup() {
  # The main ERR trap already reports real test failures. EXIT cleanup may
  # legitimately find services/files absent after either scenario; those
  # idempotent removals must not print spurious FAIL after a proven PASS.
  trap - ERR
  set +e
  systemctl --user disable --now runner-mcp-local-update.timer >/dev/null 2>&1
  systemctl --user stop runner-mcp-local-update.service runner-mcp.service >/dev/null 2>&1
  rm -f -- "$unit" "$drop" "$starter" "$timer"
  rmdir "$dropdir" >/dev/null 2>&1
  systemctl --user daemon-reload >/dev/null 2>&1
  sudo rm -f -- "$grant" "$drill"
  sudo rmdir "$owner" >/dev/null 2>&1
  git config --global --unset-all "url.file://$root/origin.git.insteadOf" >/dev/null 2>&1
  rm -rf -- "$root"
}
trap cleanup EXIT
trap 'printf "B5_DISPOSABLE_GATE=FAIL line=%s\n" "$LINENO" >&2' ERR
mkdir -p "$unitdir" "$dropdir"
sudo systemctl start "user@$(id -u).service"
export XDG_RUNTIME_DIR="/run/user/$(id -u)"
systemctl --user show-environment >/dev/null
git clone -q --bare "$repo_root" "$root/origin.git"
git -C "$root/origin.git" update-ref refs/heads/main "$base_sha"
git -C "$root/origin.git" symbolic-ref HEAD refs/heads/main
# Only this disposable HOME rewrites fetches: source control still verifies
# its fixed canonical GitHub origin and the actual origin/main ancestry.
git config --global "url.file://$root/origin.git.insteadOf" \
  "https://github.com/Blacksp1d3r/runner-mcp.git"
mkdir -p "$root/base-wheels" "$root/candidate-sources"
python -m pip wheel --no-deps --no-build-isolation \
  --wheel-dir "$root/base-wheels" "$repo_root" >/dev/null
test "$(find "$root/base-wheels" -maxdepth 1 -name '*.whl' | wc -l)" = 1
base_wheel="$(find "$root/base-wheels" -maxdepth 1 -name '*.whl' -print -quit)"
git clone -q "$root/origin.git" "$root/candidate-sources/edit"
git -C "$root/candidate-sources/edit" config user.email disposable@example.invalid
git -C "$root/candidate-sources/edit" config user.name 'Disposable B5 qualification'

create_candidate() {
  local scenario="$1" from_version="$2" to_version="$3" from_commit="$4"
  local work="$root/candidate-sources/edit"
  git -C "$work" checkout -q --detach "$from_commit"
  python - "$work" "$scenario" "$from_version" "$to_version" <<'PY_EDIT'
from pathlib import Path
import sys
repo, scenario = Path(sys.argv[1]), sys.argv[2]
from_version, to_version = sys.argv[3:]
for name in ("pyproject.toml", "server.json", "glama.json", "src/runner_mcp/__init__.py"):
    path = repo / name
    text = path.read_text()
    assert from_version in text
    path.write_text(text.replace(from_version, to_version))
PY_EDIT
  git -C "$work" add -A
  git -C "$work" -c commit.gpgsign=false commit -qm "ci-only $scenario $to_version candidate"
  local sha
  sha="$(git -C "$work" rev-parse HEAD)"
  # A ref cannot point at a commit object absent from the bare remote!
  # Push ONLY to this disposable FILE remote. Never to the real GitHub URL.
  git -C "$work" push --quiet --force "$root/origin.git" "$sha:refs/heads/main"
  test "$(git -C "$root/origin.git" rev-parse --verify refs/heads/main)" = "$sha"
  git -C "$root/origin.git" cat-file -e "$sha^{commit}"
  mkdir -p "$root/$scenario-wheel"
  python -m pip wheel --no-deps --no-build-isolation --wheel-dir "$root/$scenario-wheel" "$work" >/dev/null
  test "$(find "$root/$scenario-wheel" -maxdepth 1 -name '*.whl' | wc -l)" = 1
  printf '%s\n' "$sha"
}

setup_scenario() {
  local scenario="$1" dir="$root/$scenario"
  local cfg="$dir/private" src="$dir/src/runner-mcp"
  local release="$dir/releases/$base_sha"
  mkdir -p "$dir/src" "$dir/releases"
  git clone -q "$root/origin.git" "$src"
  git -C "$src" remote set-url origin https://github.com/Blacksp1d3r/runner-mcp.git
  git -C "$src" checkout -q --detach "$base_sha"
  test -z "$(git -C "$src" status --porcelain)"
  python - "$cfg" "$src" <<'PY_CONFIG'
from pathlib import Path
import sys
from runner_mcp.onboarding import SetupAnswers, install_private_configuration
cfg, checkout = map(Path, sys.argv[1:])
install_private_configuration(
    config_dir=cfg,
    answers=SetupAnswers(
        resource_url="http://127.0.0.1:8000/mcp",
        auth_issuer="http://127.0.0.1:8000",
        project_code="runner-mcp", project_name="Disposable B5",
        repository="Blacksp1d3r/runner-mcp", project_root=checkout,
    ),
)
PY_CONFIG
  echo 'RUNNER_MCP_MACHINE_RISK=experiment' >> "$cfg/runner-mcp.env"
  if [[ -n "$fabric_url" ]]; then
    # RF-UPD-02: use the real existing Fabric bridge/coordinator transport.
    # The Fabric Agent MCP process is started by the disposable CI job.
    cat >> "$cfg/runner-mcp.env" <<EOF
RUNNER_MCP_FABRIC_RESOURCE_URL=$fabric_url
RUNNER_MCP_FABRIC_BEARER_TOKEN=$fabric_bearer
RUNNER_MCP_UPDATE_COORDINATORS=fabric
EOF
  fi
  chmod 0600 "$cfg/runner-mcp.env"
  mkdir -p "$release"
  python -m venv --system-site-packages "$release/venv"
  "$release/venv/bin/python" -m pip install -q --no-deps --no-index "$base_wheel"
  "$release/venv/bin/python" - "$release" "$base_wheel" "$base_sha" <<'PY_MANIFEST'
import hashlib, sys
from pathlib import Path
from runner_mcp.local_release_manifest import publish_release_manifest
release, wheel, commit = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
package = next((release / "venv/lib").glob("python*/site-packages/runner_mcp"))
digest = publish_release_manifest(
    release_root=release, source_revision=commit, wheel=wheel,
    installed_package=package,
    expected_wheel_sha256=hashlib.sha256(wheel.read_bytes()).hexdigest(),
)
print("B5_DISPOSABLE_BASE_MANIFEST=" + digest, flush=True)
PY_MANIFEST
  "$release/venv/bin/python" -m runner_mcp.cli --config-dir "$cfg" test-profile add \
    runner-mcp lint --preset custom --executable "$(command -v ruff)" \
    --arg check --arg src/runner_mcp --timeout 120 >/dev/null
  "$release/venv/bin/python" -m runner_mcp.cli --config-dir "$cfg" test-profile add \
    runner-mcp unit --preset custom --executable "$(command -v pytest)" \
    --arg=-q --arg tests/unit/test_local_update_route_b2.py --timeout 180 >/dev/null
  "$release/venv/bin/python" -m runner_mcp.cli --config-dir "$cfg" emergency-stop on >/dev/null
  printf 'BOOTSTRAP SELF UPDATE %s\n' "$base_sha" |
    "$release/venv/bin/python" -m runner_mcp.cli --config-dir "$cfg" \
      self-update-bootstrap "$base_sha" >/dev/null
  printf 'UNLOCK\n' |
    "$release/venv/bin/python" -m runner_mcp.cli --config-dir "$cfg" \
      emergency-stop off >/dev/null
  cat > "$unit" <<'UNIT_BASE'
# Managed by Runner MCP autostart.
[Unit]
Description=Disposable Runner MCP baseline for B5
[Service]
Type=simple
ExecStart=/usr/bin/false
Restart=no
[Install]
WantedBy=default.target
UNIT_BASE
  cat > "$drop" <<UNIT_DROP
# runner-mcp-local-release-v1
[Service]
ExecStart=
ExecStart=$release/venv/bin/python -m runner_mcp.cli --config-dir $cfg serve --host 127.0.0.1 --port 8000
Environment=RUNNER_MCP_B5_CI_DIAGNOSTIC=1
UNIT_DROP
  cp "$drop" "$dir/original-dropin"
  chmod 0600 "$drop"
  cat > "$starter" <<UNIT_STARTER
# runner-mcp-local-starter-v1
[Unit]
Description=Disposable independent Runner MCP local update starter
[Service]
Type=oneshot
Environment=RUNNER_MCP_B5_CI_ONLY=1
ExecStart=$release/venv/bin/python -m runner_mcp.cli --config-dir $cfg local-update-once
TimeoutStartSec=900
UNIT_STARTER
  cat > "$timer" <<'UNIT_TIMER'
[Unit]
Description=Disposable B5 automatic local updater
[Timer]
# One harmless initial tick may precede the root-owned grant. The timer
# must continue afterwards; re-running enable --now does not rearm a
# one-shot OnActiveSec trigger.
OnActiveSec=6s
OnUnitInactiveSec=6s
AccuracySec=1s
Unit=runner-mcp-local-update.service
[Install]
WantedBy=timers.target
UNIT_TIMER
  systemctl --user daemon-reload
  systemctl --user enable --now runner-mcp.service >/dev/null
  # READY describes a REAL pre-existing scheduled oneshot; no candidate
  # grant is needed. The timer may fire harmlessly with no approval.
  systemctl --user enable --now runner-mcp-local-update.timer >/dev/null
  # The root-controlled authorization directory is a readiness prerequisite,
  # but the next-version approval FILE must still be absent until B5 starts.
  sudo install -d -o 0 -g "$(id -g)" -m 0750 "$owner"
  test ! -e "$grant"
  for i in {1..30}; do
    if curl --silent --fail http://127.0.0.1:8000/healthz >/dev/null; then break; fi
    sleep 1
  done
  curl --silent --fail http://127.0.0.1:8000/healthz >/dev/null
}

stage_approval() {
  local scenario="$1" cfg="$2" old="$3" commit="$4" operation="$5"
  local from_version="$6" to_version="$7"
  local wheel stage
  wheel="$(find "$root/$scenario-wheel" -name '*.whl' -print -quit)"
  stage="$cfg/self-update-install-artifacts/$operation/target"
  mkdir -p "$stage"
  chmod 0700 "$cfg/self-update-install-artifacts/$operation" "$stage"
  cp -- "$wheel" "$stage/"
  chmod 0600 "$stage"/*.whl
  python - "$cfg" "$old" "$commit" "$wheel" "$operation" "$root/approval.json" "$from_version" "$to_version" <<'PY_GRANT'
import hashlib, json, sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from runner_mcp.local_update_approval import SCHEMA
from runner_mcp.local_release_manifest import _wheel_record_digest
cfg, old, target, wheel, operation, output, from_version, to_version = sys.argv[1:]
wheel = Path(wheel)
baseline = json.loads((Path(cfg).parent / "releases" / old / "release-manifest.json").read_text())
doc = {
    "schema": SCHEMA, "project": "runner-mcp", "operation_id": operation,
    "source_commit": old, "source_version": from_version,
    "source_wheel_sha256": baseline["wheel_sha256"],
    "source_record_sha256": baseline["record_sha256"],
    "target_commit": target, "target_version": to_version,
    "target_wheel_sha256": hashlib.sha256(wheel.read_bytes()).hexdigest(),
    "target_record_sha256": _wheel_record_digest(wheel),
    "risk_level": "low",
    "expires_at": (datetime.now(UTC) + timedelta(hours=2)).isoformat().replace("+00:00", "Z"),
}
Path(output).write_text(json.dumps(doc, sort_keys=True) + "\n")
PY_GRANT
  sudo install -d -o 0 -g "$(id -g)" -m 0750 "$owner"
  sudo install -o 0 -g "$(id -g)" -m 0640 "$root/approval.json" "$grant"
  test "$(stat -c '%u:%a' "$grant")" = 0:640
}

verify_live_status() {
  local cfg="$1" expected_commit="$2" expected_version="$3"
  python - "$cfg" "$expected_commit" "$expected_version" <<'PY_LIVE'
from pathlib import Path
import sys
from runner_mcp.bridge_mcp_executor import LocalMCPClient, LocalMCPConfig
from runner_mcp.onboarding import load_env_file
cfg, commit, version = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
env = load_env_file(cfg / "runner-mcp.env")
client = LocalMCPClient(
    LocalMCPConfig(
        endpoint=env["RUNNER_MCP_RESOURCE_URL"],
        bearer_token=env["RUNNER_MCP_BEARER_TOKEN"],
        request_timeout_seconds=30,
    ),
    allowed_tools=frozenset({"runtime_status"}),
    required_tools=frozenset({"runtime_status"}),
    client_name="runner-mcp-b5-disposable-proof",
)
status = client._call_tool("runtime_status", {})
assert type(status) is dict, "runtime_status absent"
assert status.get("version") == version, "loaded version differs"
if status.get("local_release_manifest_verified") is not True:
    # Disposable only: categorical diagnostics, never bearer or private paths.
    fields = ("version", "installed_distribution_version",
        "selected_loaded_code_observation_complete",
        "selected_loaded_code_wheel_verified", "active_artifact_revision",
        "active_release_manifest_sha256", "runtime_activation_aligned",
        "self_update_ready", "local_update_binding_registered",
        "local_update_capability_verified", "source_baseline_aligned")
    print("B5_DISPOSABLE_PROVENANCE_DIAGNOSTIC=" + str({
        field: status.get(field) for field in fields
    }), flush=True)
    print("B5_DISPOSABLE_IN_PROCESS=" + str(
        status.get("b5_disposable_provenance_check", {})), flush=True)
    # Independent disposable same-wheel process. Categorically diagnose
    # SOURCE/RECORD/code/ctime without exposing private paths or credentials.
    import subprocess
    diagnostic = r"""
import sys
from pathlib import Path
import runner_mcp.cli
from runner_mcp import local_release_manifest as m
from runner_mcp import active_build_provenance as a
from runner_mcp.serving_process_readonly import observe_current_process_modules
p = Path(m.__file__).parent
e = Path(sys.executable)
r = m._installed_release_root(e,p)
g = a._process_generation()
modules = sys.modules
print('B5_B1_DIAG=' + repr({
 'release_layout': r is not None,
 'disk_record_and_wheel': r is not None and m._release_material(r,p,'0.1.249') is not None,
 'generation': g is not None,
 'source_before_pid': g is not None and a._installed_files_predate_process(p,g[1]),
 'imports_in_release': a._current_python_imports_are_installed(p,modules),
 'loaded_code_matches_source': a._loaded_code_matches_installed_sources(p,modules),
 'module_observation': observe_current_process_modules(
 imported_version='0.1.249',
 installed_distribution_version='0.1.249',modules=modules
 ).get('loadedCodeObservationComplete'),
}))
"""
    diagnostic_python = cfg.parent / "releases" / commit / "venv" / "bin" / "python"
    done = subprocess.run(
        [str(diagnostic_python), "-c", diagnostic],
        capture_output=True, text=True, timeout=30, check=False,
    )
    print(done.stdout[:1400], flush=True)
    print("B5_DIAG_PROCESS_RETURN=" + str(done.returncode), flush=True)
assert status.get("local_release_manifest_verified") is True, "manifest not observed"
assert status.get("active_artifact_revision") == commit, "loaded commit differs"
if status.get("self_update_ready") is not True:
    fields = ("self_update_ready", "local_update_binding_registered",
              "local_update_capability_verified", "local_update_approval_verified",
              "local_update_installer_and_rollback_ready",
              "source_baseline_aligned", "runtime_activation_aligned",
              "managed_server_supervisor_ready", "candidate_owner_admission_required",
              "pending_restart_count", "install_recovery_pending",
              "self_update_history_last_installed_commit")
    print("B5_DISPOSABLE_READY_DIAGNOSTIC=" + str({
        name: status.get(name) for name in fields
    }), flush=True)
assert status.get("self_update_ready") is True, "autonomous updater not ready"
print("B5_DISPOSABLE_LOADED_PROOF=PASS " + version + " " + commit[:12])
PY_LIVE
}


verify_starter_binding() {
  local cfg="$1" sha="$2" ver="$3"
  local release="$(dirname "$cfg")/releases/$sha/venv/bin/python"
  local expected="ExecStart=$release -m runner_mcp.cli --config-dir $cfg local-update-once"
  grep -Fqx "$expected" "$starter"
  # Check systemd's *loaded* unit too, not only its on-disk contents.
  systemctl --user show runner-mcp-local-update.service -p ExecStart --value |
    grep -F -- "$release" >/dev/null
  echo "B5_STARTER_BOUND=PASS $ver $sha"
}

verify_fabric_register() {
  local op="$1" expected="$2"
  test -n "$fabric_url"
  python - "$fabric_url" "$fabric_bearer" "$op" "$expected" <<'PY_FABRIC_REGISTER'
import sys
from runner_mcp.bridge_mcp_executor import LocalMCPClient, LocalMCPConfig
url, token, operation, expected = sys.argv[1:]
client = LocalMCPClient(
    LocalMCPConfig(endpoint=url, bearer_token=token, request_timeout_seconds=30),
    allowed_tools=frozenset({"get_facts", "get_fleet_versions"}),
    required_tools=frozenset({"get_facts", "get_fleet_versions"}),
    client_name="runner-mcp-b5-fabric-verify",
    compatibility_preflight=True,
    expected_component_id="runner-fabric-agent-mcp",
)
register = client._call_tool(
    "get_facts", {"field": f"local_update.{operation}.events"},
)
assert register.get("state") == "observed", "Fabric register missing operation"
assert register.get("operation_id") == operation
assert register.get("durability") == "in_memory_process_only"
phases = [row.get("phase") for row in register.get("events", [])]
assert phases == expected.split(","), f"unexpected Fabric phases: {phases}"
decision = register.get("coordinator_decision") or {}
if "done" in phases:
    assert decision.get("decision") == "ok", "done without Fabric ok receipt"
assert register.get("mutation_permitted") is False
print(
    "RF_UPD_02_B5_FABRIC_REGISTER=PASS",
    f"phases={','.join(phases)}", f"durability={register.get('durability')}",
)
PY_FABRIC_REGISTER
}

wait_starter_idle() {
  local state
  for i in {1..30}; do
    state="$(systemctl --user show runner-mcp-local-update.service -p ActiveState --value)"
    if [[ "$state" == inactive ]]; then return 0; fi
    sleep 1
  done
  # These bounded categorical fields help diagnose timer re-arming without
  # exposing the private unit, environment, paths or service journal.
  systemctl --user show runner-mcp-local-update.service \
    -p ActiveState -p SubState -p Result |
    sed 's/^/B5_STARTER_IDLE_DIAG=/'
  echo 'B5_STARTER_IDLE=FAIL' >&2
  return 1
}

run_case() {
  local scenario="$1" commit="$2" op cfg terminal receipt old_pid new_pid
  op="$(python -c 'import secrets; print(secrets.token_hex(16))')"
  echo "B5_DISPOSABLE_CASE=$scenario source=$base_sha target=$commit"
  setup_scenario "$scenario"
  cfg="$root/$scenario/private"
  # Approval channel can be absent while the updater is already READY.
  verify_live_status "$cfg" "$base_sha" "$base_version"
  old_pid="$(systemctl --user show runner-mcp.service -p MainPID --value)"
  test "$old_pid" -gt 1
  stage_approval "$scenario" "$cfg" "$base_sha" "$commit" "$op" "$base_version" "$candidate_version"
  if [[ "$scenario" == broken ]]; then
    # Candidate is healthy on disk; only the root-owned exact-commit
    # drill makes the *loaded* version unhealthy after activation.
    python - "$commit" "$root/rollback-drill.json" <<'PY_DRILL'
import json, sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
Path(sys.argv[2]).write_text(json.dumps({
    "project": "runner-mcp",
    "target_commit": sys.argv[1],
    "expires_at": (datetime.now(UTC) + timedelta(hours=1)).isoformat().replace(
        "+00:00", "Z",
    ),
}, sort_keys=True) + "\n")
PY_DRILL
    sudo install -o 0 -g "$(id -g)" -m 0640 "$root/rollback-drill.json" "$drill"
    test "$(stat -c '%u:%a' "$drill")" = 0:640
  fi
  # This is a genuine timer firing: NO direct invocation of local-update-once.
  systemctl --user enable --now runner-mcp-local-update.timer >/dev/null
  receipt="$cfg/self-update-jobs/$op.json"
  terminal=""
  for i in {1..300}; do
    if [[ -f "$receipt" ]]; then
      terminal="$(python - "$receipt" <<'PY_STATUS'
import json,sys
print(json.load(open(sys.argv[1])).get("state",""))
PY_STATUS
)"
      case "$terminal" in completed|failed) break ;; esac
    fi
    sleep 2
  done
  test -n "$terminal"
  # On a failed disposable job print only allowlisted durable status fields.
  # Never dump the private config, bearer, full journald or wheel paths.
  if [[ "$terminal" == failed ]]; then
    journalctl --user --no-pager --output=cat \
      -u runner-mcp-local-update.service \
      | grep '^B5_CI_' | tail -n 25 || true
    # CI-only serving generation reports *categorical* systemd and job-load
    # state; never emit the full server journal or environment.
    journalctl --user --no-pager --output=cat \
      -u runner-mcp.service \
      | grep '^B5_CI_' | tail -n 35 || true
    python - "$receipt" "$cfg" <<'PY_DIAG'
import json, re, sys
from pathlib import Path
from runner_mcp.onboarding import load_env_file
with open(sys.argv[1], encoding="utf-8") as handle:
    job = json.load(handle)
fields = ("state", "current_step", "error_category", "restart_required")
print("B5_DISPOSABLE_JOB_DIAGNOSTIC=" + str({
    name: job.get(name) for name in fields
}), flush=True)
# Read only isolated disposable TestRunner receipts; no full log, credential,
# absolute runtime paths or unrelated test suite output leaves the process.
env = load_env_file(Path(sys.argv[2]) / "runner-mcp.env")
jobs = Path(env["RUNNER_MCP_TEST_JOBS_ROOT"])
for meta in sorted(jobs.glob("*.json"))[:20]:
    try:
        row = json.loads(meta.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        continue
    if row.get("suite") not in {"unit", "lint"}:
        continue
    print("B5_CI_TEST_STATUS=" + str({
        name: row.get(name) for name in ("suite", "status", "exit_code", "error_category")
    }), flush=True)
    if row.get("suite") != "unit" or row.get("status") != "failed":
        continue
    logfile = meta.with_suffix(".log")
    if not logfile.is_file():
        continue
    lines = logfile.read_text(encoding="utf-8", errors="replace").splitlines()
    safe = [line[:220] for line in lines if re.match(
        r"^(?:FAILED tests/unit/[A-Za-z0-9_./-]+::[A-Za-z0-9_\[\]-]+|"
        r"=+ (?:short test summary info|FAILURES|ERRORS) =+|"
        r"E   (?:AssertionError|AttributeError|TypeError|ValueError|RuntimeError|LocalRecoveryError):)",
        line)]
    print("B5_CI_UNIT_FAILING_TESTS=" + repr(safe[:12]), flush=True)
    # The TestRunner has already scrubbed credential values and private
    # paths. A second bounded filter removes any remaining absolute paths.
    # This is CI-only: no real customer, host, or user data is in the fixture.
    relevant = [line for line in lines if (
        line.lstrip().startswith(("E ", "E\t", ">", "FAILED ", "Failed:"))
        or "LocalRecoveryError" in line or "AssertionError" in line
    )]
    def public(line):
        line = re.sub(r"/(?:home|tmp|run|var|etc)/[^\s]+", "<masked>", line)
        return line[:190]
    print("B5_CI_UNIT_FAILURE_DETAILS=" + repr(
        [public(line) for line in relevant[-30:]]), flush=True)
PY_DIAG
  fi
  new_pid="$(systemctl --user show runner-mcp.service -p MainPID --value)"
  test "$new_pid" -gt 1
  test "$new_pid" != "$old_pid"
  curl --silent --fail http://127.0.0.1:8000/healthz >/dev/null
  if [[ "$scenario" == good ]]; then
    test "$terminal" = completed
    verify_live_status "$cfg" "$commit" "$candidate_version"
    python - "$cfg" "$commit" <<'PY_GOOD'
import json, sys
from pathlib import Path
cfg, commit = Path(sys.argv[1]), sys.argv[2]
assert json.loads((cfg / "self-update-state.json").read_text())["commit"] == commit
assert (cfg.parent / "releases" / commit / "release-manifest.json").is_file()
PY_GOOD
    wait_starter_idle
    verify_starter_binding "$cfg" "$commit" "$candidate_version"
    if [[ -n "$fabric_url" ]]; then
      verify_fabric_register "$op" "intent,done"
    fi
    echo 'B5_REAL_SYSTEMD_GOOD_BASE_TO_FIRST=PASS'
    # A *second* timer-owned real update, from the newly active .250
    # executable, to a different owner-granted .251 candidate.
    local next second_op second_receipt second_terminal
    next="$(create_candidate next "$candidate_version" "$second_version" "$commit")"
    test "$(git -C "$root/origin.git" rev-parse "$next^")" = "$commit"
    second_op="$(python -c 'import secrets; print(secrets.token_hex(16))')"
    stage_approval next "$cfg" "$commit" "$next" "$second_op" "$candidate_version" "$second_version"
    second_receipt="$cfg/self-update-jobs/$second_op.json"
    second_terminal=""
    for i in {1..300}; do
      if [[ -f "$second_receipt" ]]; then
        second_terminal="$(python - "$second_receipt" <<'PY_SECOND'
import json,sys
print(json.load(open(sys.argv[1])).get("state",""))
PY_SECOND
)"
        case "$second_terminal" in completed|failed) break ;; esac
      fi
      sleep 2
    done
    test "$second_terminal" = completed
    verify_live_status "$cfg" "$next" "$second_version"
    test "$(python - "$cfg" <<'PY_NEXT'
import json,sys
from pathlib import Path
print(json.loads((Path(sys.argv[1]) / "self-update-state.json").read_text())["commit"])
PY_NEXT
)" = "$next"
    test -f "$root/good/releases/$next/release-manifest.json"
    wait_starter_idle
    verify_starter_binding "$cfg" "$next" "$second_version"
    if [[ -n "$fabric_url" ]]; then
      verify_fabric_register "$second_op" "intent,done"
    fi
    echo 'B5_REAL_SYSTEMD_SECOND_FIRST_TO_SECOND=PASS'
  else
    test "$terminal" = failed
    verify_live_status "$cfg" "$base_sha" "$base_version"
    test "$(python - "$cfg" <<'PY_BAD'
import json,sys
from pathlib import Path
print(json.loads((Path(sys.argv[1]) / "self-update-state.json").read_text())["commit"])
PY_BAD
)" = "$base_sha"
    test "$(git -C "$root/$scenario/src/runner-mcp" rev-parse HEAD)" = "$base_sha"
    cmp -s "$drop" "$root/$scenario/original-dropin"
    wait_starter_idle
    verify_starter_binding "$cfg" "$base_sha" "$base_version"
    if [[ -n "$fabric_url" ]]; then
      verify_fabric_register "$op" "intent,failed"
    fi
    echo 'B5_REAL_SYSTEMD_ROOT_DRILL_ROLLBACK=PASS'
    # Removing a root drill allows a NEW owner-granted operation with the
    # exact retained, previously FAILED and fully verified target wheel.
    sudo rm -f -- "$drill"
    local retry_op retry_receipt retry_terminal
    retry_op="$(python -c 'import secrets; print(secrets.token_hex(16))')"
    stage_approval "$scenario" "$cfg" "$base_sha" "$commit" "$retry_op" "$base_version" "$candidate_version"
    retry_receipt="$cfg/self-update-jobs/$retry_op.json"
    retry_terminal=""
    for i in {1..300}; do
      if [[ -f "$retry_receipt" ]]; then
        retry_terminal="$(python - "$retry_receipt" <<'PY_RETRY'
import json,sys
print(json.load(open(sys.argv[1])).get("state",""))
PY_RETRY
)"
        case "$retry_terminal" in completed|failed) break ;; esac
      fi
      sleep 2
    done
    test "$retry_terminal" = completed
    verify_live_status "$cfg" "$commit" "$candidate_version"
    wait_starter_idle
    verify_starter_binding "$cfg" "$commit" "$candidate_version"
    if [[ -n "$fabric_url" ]]; then
      verify_fabric_register "$retry_op" "intent,done"
    fi
    echo 'B5_REAL_SYSTEMD_ROOT_DRILL_REMOVED_SAME_WHEEL_RETRY=PASS'
  fi
  systemctl --user disable --now runner-mcp-local-update.timer >/dev/null
  systemctl --user stop runner-mcp.service >/dev/null
  rm -f "$unit" "$drop" "$starter" "$timer"
  systemctl --user daemon-reload
  sudo rm -f -- "$grant" "$drill"
  sudo rmdir "$owner"
}
good="$(create_candidate good "$base_version" "$candidate_version" "$base_sha")"
run_case good "$good"
bad="$(create_candidate broken "$base_version" "$candidate_version" "$base_sha")"
run_case broken "$bad"
echo 'B5_DISPOSABLE_SYSTEMD_DRILL_AND_RETRY_GATE=PASS'
