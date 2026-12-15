#!/usr/bin/env bash
# Disposable CI: four OFFICIAL main commit wheels; root-drill rollback and preserved retry.
set -Eeuo pipefail
if [[ "$GITHUB_ACTIONS" != true || "$RUNNER_ENVIRONMENT" != github-hosted ||
      "$RUNNER_MCP_B5_CI_ONLY" != 1 || "$(id -u)" == 0 ||
      "$(ps -p 1 -o comm=)" != systemd ||
      "$RUNNER_TEMP" != /home/runner/work/_temp* ]]; then
  echo 'B5_CI_DENIED: not disposable GitHub-hosted systemd' >&2
  exit 1
fi
cd "$GITHUB_WORKSPACE"
test "$(git rev-parse HEAD)" = "$GITHUB_SHA"
test -n "$B5_MAIN_0249" && test -n "$B5_MAIN_0250" &&
  test -n "$B5_MAIN_0251" && test -n "$B5_MAIN_0252"
base_sha="$B5_MAIN_0249"
base_version=0.1.249
candidate_version=0.1.250
second_version=0.1.251
third_version=0.1.252
for commit in "$B5_MAIN_0249" "$B5_MAIN_0250" "$B5_MAIN_0251" "$B5_MAIN_0252"; do
  [[ "$commit" =~ ^[0-9a-f]{40}$ ]]
  git cat-file -e "$commit^{commit}"
done
test "$(git rev-parse "$B5_MAIN_0250^")" = "$B5_MAIN_0249"
test "$(git rev-parse "$B5_MAIN_0251^")" = "$B5_MAIN_0250"
test "$(git rev-parse "$B5_MAIN_0252^")" = "$B5_MAIN_0251"
[[ "$B5_MAIN_ARCHIVES" == /home/runner/work/_temp/* ]]
for version in 249 250 251 252; do
  dir="$B5_MAIN_ARCHIVES/$version"
  test -d "$dir"
  test "$(find "$dir" -maxdepth 1 -name '*.whl' -type f | wc -l)" = 1
  case "$version" in
    249) expected="$B5_MAIN_0249" ;;
    250) expected="$B5_MAIN_0250" ;;
    251) expected="$B5_MAIN_0251" ;;
    252) expected="$B5_MAIN_0252" ;;
  esac
  test "$(cat "$dir/SOURCE_COMMIT")" = "$expected"
  (cd "$dir" && sha256sum --status -c SHA256SUMS)
  python - "$dir" "$version" <<'PY_WHEEL'
import sys,zipfile,hashlib
from pathlib import Path
directory = Path(sys.argv[1])
version = sys.argv[2]
wheels = list(directory.glob('*.whl'))
assert len(wheels) == 1
assert wheels[0].name == f'aifordable_runner_mcp-0.1.{version}-py3-none-any.whl'
with zipfile.ZipFile(wheels[0]) as z:
    records = [name for name in z.namelist() if name.endswith('.dist-info/RECORD')]
    assert len(records) == 1
    assert len(z.read(records[0])) > 50
PY_WHEEL
  case "$version" in
    249) expected_wheel_sha=1424c6d38610b7fd59069987571d70e760231fb4f8b337df22ef166713d6c753 ;;
    250) expected_wheel_sha=b0eb51c5f5e6b45fbffc702ce20be9e3a44f4d9084cf3853dbad571bc0fae51a ;;
    251) expected_wheel_sha=94714f8d164e5f2dbb00a3b3117f7b825209f272926d4adc2b6484efefe292eb ;;
    252) expected_wheel_sha=35bfd163b37d247f029a65d82b9098efdb90ec5e385c91df0f17e3400cbd89bb ;;
  esac
  test "$(sha256sum "$dir/aifordable_runner_mcp-0.1.$version-py3-none-any.whl" | cut -d' ' -f1)" = "$expected_wheel_sha"
done
echo 'B5_OFFICIAL_CI_ARCHIVES_0249_0250_0251_0252=PASS'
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
git clone -q --bare "$GITHUB_WORKSPACE" "$root/origin.git"
git -C "$root/origin.git" update-ref refs/heads/main "$base_sha"
git -C "$root/origin.git" symbolic-ref HEAD refs/heads/main
# Only this disposable HOME rewrites fetches: source control still verifies
# its fixed canonical GitHub origin and the actual origin/main ancestry.
git config --global "url.file://$root/origin.git.insteadOf" \
  "https://github.com/Blacksp1d3r/runner-mcp.git"
mkdir -p "$root/base-wheels" "$root/candidate-sources"
cp -- "$B5_MAIN_ARCHIVES/249/aifordable_runner_mcp-0.1.249-py3-none-any.whl" "$root/base-wheels/"
test "$(find "$root/base-wheels" -maxdepth 1 -name '*.whl' | wc -l)" = 1
base_wheel="$(find "$root/base-wheels" -maxdepth 1 -name '*.whl' -print -quit)"
git clone -q "$root/origin.git" "$root/candidate-sources/edit"
git -C "$root/candidate-sources/edit" config user.email disposable@example.invalid
git -C "$root/candidate-sources/edit" config user.name 'Disposable B5 qualification'

stage_official_candidate() {
  local scenario="$1" from="$2" commit="$3" version="$4"
  local work="$root/candidate-sources/edit"
  test "$(git -C "$root/origin.git" rev-parse refs/heads/main)" = "$from"
  test "$(git -C "$root/origin.git" rev-parse "$commit^")" = "$from"
  git -C "$root/origin.git" cat-file -e "$commit^{commit}"
  git -C "$root/origin.git" update-ref refs/heads/main "$commit" "$from"
  git -C "$work" checkout -q --detach "$commit"
  test -z "$(git -C "$work" status --porcelain)"
  mkdir -p "$root/$scenario-wheel"
  cp -- "$B5_MAIN_ARCHIVES/$version/aifordable_runner_mcp-0.1.$version-py3-none-any.whl" "$root/$scenario-wheel/"
  test "$(find "$root/$scenario-wheel" -maxdepth 1 -name '*.whl' | wc -l)" = 1
  printf '%s\n' "$commit"
}

setup_scenario() {
  local scenario="$1"
  local dir="$root/$scenario"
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

# Exactly one systemd user manager, one F30-shaped service + one recurring
# timer. All four releases are OFFICIAL, postmerge GitHub Actions wheels.
setup_scenario official
cfg="$root/official/private"
verify_live_status "$cfg" "$B5_MAIN_0249" "$base_version"

wait_for_terminal() {
  local receipt="$1" state=""
  for i in {1..300}; do
    if [[ -f "$receipt" ]]; then
      state="$(python - "$receipt" <<'PY_STATUS'
import json,sys
with open(sys.argv[1], encoding='utf-8') as stream:
    print(json.load(stream).get("state", ""))
PY_STATUS
)"
      case "$state" in completed|failed) printf '%s\n' "$state"; return 0 ;; esac
    fi
    sleep 2
  done
  echo 'B5_OFFICIAL_TERMINAL_TIMEOUT=FAIL' >&2
  return 1
}

do_approved_update() {
  local case_name="$1" from="$2" to="$3" from_version="$4" to_version="$5"
  local expected_state="$6" operation previous receipt state
  operation="$(python -c 'import secrets; print(secrets.token_hex(16))')"
  previous="$(systemctl --user show runner-mcp.service -p MainPID --value)"
  test "$previous" -gt 1
  stage_approval "$case_name" "$cfg" "$from" "$to" "$operation" "$from_version" "$to_version"
  receipt="$cfg/self-update-jobs/$operation.json"
  # This is a genuine timer firing: NEVER direct local-update-once.
  state="$(wait_for_terminal "$receipt")"
  test "$state" = "$expected_state"
  test "$(systemctl --user show runner-mcp.service -p MainPID --value)" -gt 1
  test "$(systemctl --user show runner-mcp.service -p MainPID --value)" != "$previous"
  wait_starter_idle
  if [[ "$state" == completed ]]; then
    verify_live_status "$cfg" "$to" "$to_version" >&2
    verify_starter_binding "$cfg" "$to" "$to_version" >&2
    curl --silent --fail http://127.0.0.1:8000/healthz >/dev/null
  else
    verify_live_status "$cfg" "$from" "$from_version" >&2
    verify_starter_binding "$cfg" "$from" "$from_version" >&2
    test "$(git -C "$root/official/src/runner-mcp" rev-parse HEAD)" = "$from"
    curl --silent --fail http://127.0.0.1:8000/healthz >/dev/null
  fi
  printf '%s\n' "$operation"
}

fingerprint_tree() {
  python - "$1" <<'PY_FINGERPRINT'
import hashlib, os, stat, sys
from pathlib import Path
root = Path(sys.argv[1])
assert root.is_dir() and not root.is_symlink()
digest = hashlib.sha256()
for path in sorted(root.rglob('*')):
    relative = path.relative_to(root).as_posix().encode()
    mode = path.lstat().st_mode
    if stat.S_ISDIR(mode):
        kind = b'D'
        data = b''
    elif stat.S_ISLNK(mode):
        kind = b'L'
        data = os.readlink(path).encode()
    elif stat.S_ISREG(mode):
        kind = b'F'
        with path.open('rb') as stream:
            checksum = hashlib.sha256()
            while chunk := stream.read(1024 * 1024):
                checksum.update(chunk)
        data = checksum.digest()
    else:
        raise RuntimeError("unapproved object in preserved target")
    digest.update(kind + b'\0' + relative + b'\0' + data + b'\0')
print(digest.hexdigest())
PY_FINGERPRINT
}

# A: 0.1.249 -> official 0.1.250
stage_official_candidate first "$B5_MAIN_0249" "$B5_MAIN_0250" 250 >/dev/null
first_op="$(do_approved_update first "$B5_MAIN_0249" "$B5_MAIN_0250" 0.1.249 0.1.250 completed)"
echo 'B5_OFFICIAL_A_0249_TO_0250=PASS'

# B: 0.1.250 -> official 0.1.251
stage_official_candidate second "$B5_MAIN_0250" "$B5_MAIN_0251" 251 >/dev/null
second_op="$(do_approved_update second "$B5_MAIN_0250" "$B5_MAIN_0251" 0.1.250 0.1.251 completed)"
echo 'B5_OFFICIAL_B_0250_TO_0251=PASS'

# C: the first exact official 0.1.252 attempt must FAIL HEALTH and roll back
# to 0.1.251, with its native FAILED journal, original snapshot and retained
# target wheel untouched. The file is provisioned only by the disposable root.
stage_official_candidate third "$B5_MAIN_0251" "$B5_MAIN_0252" 252 >/dev/null
python - "$B5_MAIN_0252" "$root/root-drill.json" <<'PY_DRILL'
import json,sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
Path(sys.argv[2]).write_text(json.dumps({
    "project":"runner-mcp",
    "target_commit":sys.argv[1],
    "expires_at":(datetime.now(UTC)+timedelta(hours=1)).isoformat().replace("+00:00","Z"),
}, sort_keys=True) + "\n")
PY_DRILL
sudo install -o 0 -g "$(id -g)" -m 0640 "$root/root-drill.json" "$drill"
test "$(stat -c '%u:%a' "$drill")" = 0:640
drill_op="$(do_approved_update third "$B5_MAIN_0251" "$B5_MAIN_0252" 0.1.251 0.1.252 failed)"
failed_root="$root/official/releases/$B5_MAIN_0252"
first_recovery="$cfg/self-update-install-artifacts/$drill_op/local-recovery"
first_journal="$cfg/self-update-jobs/$drill_op.json"
test -f "$first_recovery/snapshot.json"
test -f "$first_journal"
test -d "$failed_root"
test "$(python - "$first_journal" <<'PY_FAILED'
import json,sys
with open(sys.argv[1], encoding='utf-8') as stream:
    print(json.load(stream)['state'])
PY_FAILED
)" = failed
old_failed_fingerprint="$(fingerprint_tree "$failed_root")"
old_recovery_fingerprint="$(fingerprint_tree "$first_recovery")"
old_journal_sha="$(sha256sum "$first_journal" | cut -d' ' -f1)"
echo 'B5_OFFICIAL_C_0251_TO_0252_DRILL_FAILED_ROLLED_BACK_0251=PASS'

# D: remove root-only drill and grant a fresh different operation_id, SAME
# official 0.1.252 SHA and wheel. The prior FAILED target and full B2 proof
# MUST survive byte-for-byte, not be deleted, overwritten or relabelled.
sudo rm -f -- "$drill"
retry_op="$(do_approved_update third "$B5_MAIN_0251" "$B5_MAIN_0252" 0.1.251 0.1.252 completed)"
test "$retry_op" != "$drill_op"
test "$(fingerprint_tree "$failed_root")" = "$old_failed_fingerprint"
test "$(fingerprint_tree "$first_recovery")" = "$old_recovery_fingerprint"
test "$(sha256sum "$first_journal" | cut -d' ' -f1)" = "$old_journal_sha"
test -f "$cfg/self-update-install-artifacts/$retry_op/local-recovery/snapshot.json"
test "$(python - "$first_journal" "$cfg/self-update-jobs/$retry_op.json" <<'PY_BOTH'
import json,sys
with open(sys.argv[1], encoding='utf-8') as stream:
    first=json.load(stream)
with open(sys.argv[2], encoding='utf-8') as stream:
    second=json.load(stream)
assert first['state']=='failed'
assert second['state']=='completed'
assert first['job_id']!=second['job_id']
assert first['commit']==second['commit']
print('EXACT')
PY_BOTH
)" = EXACT
echo 'B5_OFFICIAL_D_REMOVED_DRILL_0252_COMPLETED_FIRST_FAILED_SLOT_AND_B2_PROOF_INTACT=PASS'

systemctl --user disable --now runner-mcp-local-update.timer >/dev/null
systemctl --user stop runner-mcp.service >/dev/null
echo 'B5_OFFICIAL_MAIN_A_B_C_D_GATE=PASS'
