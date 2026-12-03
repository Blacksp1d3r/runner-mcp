# Local host bootstrap — first staged Runner-MCP instance

Tracking: Runner-MCP #713; AIfordable #428/#584/#585; Runner-Fabric #1554/#1556/#924.

This is the **one-time physically attended, local** prerequisite to later
Runner-MCP → Fabric management of a new host. No Desktop Commander, SSH,
remote installation command, generic host agent, cloud installer or GitHub
Actions host-control task is created here. The script stages but **never
activates** the host.

## Safety contract

- Run only on the intended privately owned Ubuntu/Linux machine, as its
  intended *unprivileged* service user. It **refuses root**.
- Python >=3.12, /usr/bin/git and /usr/bin/bash are required. Default stage
  needs venv with pip; the optional, SHA-pinned offline wheel mode below works
  without ensurepip. The installer performs **no apt/sudo**.
- The local source checkout must be clean, on a full immutable commit, with
  the canonical runner-mcp GitHub origin. The preapproved SHA-256 of its
  **existing** install.sh must match.
- Private operator manifest: regular 0600 file, owned by the invoking user,
  without symlinks. Record the exact registered physical-host `AF-HOST-xxxx` or
  virtual-machine `AF-VM-xxxx` asset ID from the **existing** AIfordable
  Infrastructure Authority; use a dedicated new runner subject. A VM ID is
  valid for local non-serving stage identity only: it does **not** imply that
  the VM or its owner is enrolled, updateable, recoverable or authorized. The
  machine_id_sha256 is a locally observed, operator-confirmed fingerprint
  and **not independent remote attestation**.
- plan is read-only. stage requires exactly the full plan SHA-256.
  It creates only a new private isolated *non-serving* installation under
  that user's home, reusing the normal upstream install.sh.
- Existing live Runner-MCP, launchers, crontab, systemd, Agent Bus relay,
  AIfordable website, control tunnels, SSD/HDD partitions, filesystems,
  network ports, credentials and service accounts remain untouched.
- Partial failure leaves the stage in place and refuses automatic replay
  or cleanup. Never bypass with a different host alias.
- Successful stage records service_activation=false,
  relay_enrollment=false and original_client_ack=false.
  **Do not** interpret stage success or CI as host enrollment.

## Locally inspect and prepare the private manifest

Use a **clean immutable checkout** obtained by the physical operator from the
existing canonical GitHub repository. Verify the intended approved source
commit through the repository release/issue and an **independent trusted
channel** before using it. The script does not fetch a floating branch.

On that host, obtain the **local** machine digest (do not paste it into public
GitHub issues or ChatGPT):

~~~bash
python3 scripts/managed_host_bootstrap.py identity
git rev-parse --verify HEAD
sha256sum install.sh
~~~

Create an operator-private file OUTSIDE the repository, mode 0600, with
exactly these keys (example IDs and placeholder digests only):

~~~json
{
  "schema_version": "runner-mcp/local-host-bootstrap/v1",
  "asset_id": "AF-HOST-0000",
  "runner_subject": "runner:example-host",
  "machine_id_sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "source_commit": "1111111111111111111111111111111111111111",
  "installer_sha256": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
}
~~~

This private manifest contains no relay token, bearer, password, network
destination, port, installer command or arbitrary executable path. Its
presence is operator intent, **not** proof that AIfordable authorized that
host, or that the relay credential belongs to it.

Run from the exact checked-out repository directory (replace the
illustrative private path with the local private file):

~~~bash
python3 scripts/managed_host_bootstrap.py plan \
  --manifest /PRIVATE/host-bootstrap.json --source "$PWD"
~~~

Read the local, secret-free plan. Check exact asset/runner identity and
approved source digest. Only then, locally and intentionally:

~~~bash
python3 scripts/managed_host_bootstrap.py stage \
  --manifest /PRIVATE/host-bootstrap.json --source "$PWD" \
  --accept-plan THE_FULL_PLAN_SHA256 --with-onboarding-status
~~~

The stage uses the existing installer in a fresh isolated install root
and a fresh isolated launcher directory, without changing ~/.local/bin.
It checks installed pip check and runner-mcp --help. A failed stage
must be diagnosed, not retried automatically. Never use a sudo invocation.

### Optional local onboarding closeout (#735)

For a **new**, not-yet-staged host, the operator invocation above includes
`--with-onboarding-status`. Existing machine consumers may omit this flag.
Do not rerun a completed stage to obtain this guidance.

This preserves the original private `stage-result.json` byte format and
the default CLI output for existing machine consumers. The optional stdout
envelope `runner-mcp/local-host-stage-closeout/v1` contains the canonical
`stage_result` and a separate, advisory `onboarding` observation. It uses
the existing staged CLI's read-only `agent-bus status` for the default
configuration under the same owner's home, after the successful stage
marker has been persisted.

- `base_config=NOT_INITIALIZED`: the existing strict reader confirmed
  absent/empty valid base config. Only the same unprivileged local owner
  (local account and UID in the advisory, same pinned source) may separately
  decide to run the staged `runner-mcp setup` with an approved real project.
- `base_config=INITIALIZED`: retain existing configuration; relay
  configuration presence is not live authentication, enrollment or ACK.
- `base_config=UNKNOWN`: review the existing configuration; an unsafe,
  partial, inaccessible, unexpected, older CLI or explicitly overridden
  config is never treated as missing. No automatic setup or retry.

The advisory has no activation authority and neither performs setup nor
prints config contents, a credential, private path or raw subprocess output.
It is local-only output; do not copy the operator account into public issues.
A failed status observation does not invalidate a successful non-serving
stage. Existing owner-approved setup and independent Fabric issuer admission
remain separate steps. For an already staged host, use the existing read-only
`agent-bus status` procedure below; never restage solely for this report.

## Offline local wheelhouse (isolated target; no new network route)

The **existing** source-pinned operator-only `plan` and `stage` support
an optional `--wheelhouse /ABSOLUTE/OWNER-PRIVATE-WHEELS` argument.
This is for a physically controlled isolated Linux target, not a new updater
or an Agent Bus/relay authority.

First obtain a **complete CPython 3.12 / Linux x86_64** binary-wheel dependency
closure for the exact approved release and its `pyproject.toml` build
requirements on an independently connected, approved operator machine.
Transfer it over the already authorized operator-controlled offline media/path.
Do **not** use an arbitrary operating-system wheelhouse, a Windows-only wheel,
a source distribution, an extracted foreign venv, or the separate Fabric release
wheel set as if it were a complete Runner-MCP dependency closure.

The wheelhouse must be an absolute, owner-owned, private directory (0700),
with only regular, owner-owned 0600, single-hardlink `.whl` files.
Symlinks, other file types, public permissions, empty sets and overlarge
bundles are refused. The SHA256 of sorted wheel names, sizes and **actual
file bytes** becomes part of the existing local plan digest. The guest
still checks the exact source commit, approved Git origin and `install.sh`
SHA256 in the original private manifest.

Use exactly the same `--wheelhouse` argument for both `plan` and
`stage`. `plan` is read-only; no stage files are created. During `stage`,
only the existing upstream installer runs, with `PIP_NO_INDEX=1`,
`PIP_FIND_LINKS` set to the validated local directory, and pip config
disabled. No pip index, extra internet, new service, relay, credential,
SSH listener or user launcher is enabled. The wheel set is rehashed before
any success receipt; changed bytes cause failure and a preserved partial
stage, **never an automatic rerun**.

These checks establish file custody and a pinned plan; **they do not prove
that a wheel set is complete, safe, independently approved or compatible**.
Before a one-shot stage, require a validated real offline pip dependency
resolution (including isolated setuptools/build requirements) on a
matching disposable Python 3.12 Linux environment and separately confirm
the exact original VM recovery allowance. Neither an online validation
CI run nor a Fabric bundle proves offline guest installation.

## Optional ensurepip-free first stage (#713, Python 3.12+)

On a **new target with no existing stage**, if Python supports
\`python3 -m venv --copies --without-pip\` but the distribution lacks
\`ensurepip\`, reuse the SAME existing \`plan\` and \`stage\` tools with the
complete owner-private wheelhouse described above. Include exactly one
independently approved \`pip-<version>-py3-none-any.whl\`, version 23.2 or
newer. The operator checks its genuine SHA-256 through an independent
trusted source and keeps that SHA private.

~~~bash
python3 scripts/managed_host_bootstrap.py plan \
  --manifest /PRIVATE/host-bootstrap.json --source "$PWD" \
  --wheelhouse /PRIVATE/OWNER-ONLY-WHEELS \
  --pip-bootstrap-sha256 EXACT_APPROVED_PIP_WHEEL_SHA256

# ONLY after verifying and accepting the printed plan digest:
python3 scripts/managed_host_bootstrap.py stage \
  --manifest /PRIVATE/host-bootstrap.json --source "$PWD" \
  --wheelhouse /PRIVATE/OWNER-ONLY-WHEELS \
  --pip-bootstrap-sha256 EXACT_APPROVED_PIP_WHEEL_SHA256 \
  --accept-plan THE_FULL_PLAN_SHA256
~~~

Both the whole wheelhouse and single pip-wheel digest enter the existing
plan's SHA-256. A changed, missing, duplicate, too-old, symlinked or
wrong-owner pip wheel is rejected. The real preflight creates a
**temporary** \`--without-pip\` venv, installs pip from the approved wheel
with \`PYTHONPATH\` and no index, verifies pip in that venv, and removes
the temporary probe. Only after confirmation does the unchanged upstream
\`install.sh\` create the separately isolated, non-serving stage, using
the same pinned wheel and \`PIP_NO_INDEX=1\`; it verifies local wheel
custody and hash independently. No global pip, APT, Python upgrade,
network fallback, setup, new service, cron or Agent Bus is involved.

**Never run this against the old failed Black stage** or a different
host/manifest/source commit. Failure preserves the new partial stage
for diagnosis with no automatic cleanup/retry. The successful receipt
still means stage-only, not a loaded service, authorized relay subject
or original-client ACK.

## Diagnose a blocked physical stage without rerunning it (RMCP-F-0030)

A real operator-local stage returned `existing_installer_failed` on the new
Black in October 2026. Its partially created venv lacked a usable pip command;
the root cause and exact Ubuntu packaging state remain **unconfirmed**. Preserve
the failed stage; **never** re-run `stage`, `install.sh`, `pip install`,
`sudo`, or remove/overwrite the old prefix as a shortcut. Do not enroll
Agent Bus or claim original-client ACK.

An independently verified **new source checkout** with the added diagnosis
command may examine the already-failed, original manifest-pinned stage on the
**same** physically controlled host. It does **not** need to match the old
manifest source commit because it cannot stage, run, repair or activate it.
Do not edit the original private 0600 manifest or old source checkout:

~~~bash
python3 scripts/managed_host_bootstrap.py diagnose \\
  --manifest /PRIVATE/original-host-bootstrap.json
~~~

This checks owner custody of the private manifest and stage, exact local
machine identity match, and `lstat`-only file/dir types in the fixed original
stage location. It executes **no staged Python, pip, installer or shell**, makes
no filesystem writes, and prints **no machine fingerprint, stage path,
credential, command stdout, or installed package list**. A pip `__init__.py`
presence is *only* a file observation, not evidence `pip` can run. Likewise,
a `stage-result.json` presence is **not** trusted release/activation proof.
All admission flags remain false and installer root cause remains undetermined.

Separately, a physically attended operator may run limited **read-only** OS
package inventory for `python3.12-venv`, `python3-venv` and Python wheel
packages. System `python3 -m ensurepip --version` failing on Ubuntu does not
on its own prove that `python3.12-venv` is missing. A package fix or fresh
stage generation requires separate owner-approved bounded recovery; the
source merge and diagnosis command never grant that approval. See Runner-MCP
#716/#718 and Runner-Fabric #1562/#1563.

## Recovery checkout guard: fail visibly before local finalize (#732)

The *recovery-tool checkout* is distinct from the original, deliberately
preserved incomplete stage and its original source checkout. Before any
operator-attended recovery invocation, inspect the recovery-tool checkout
itself. An ignored Python import cache means it is no longer clean, even if
the tracked files still match. Never silently skip `finalize` because a shell
runs with `set -e`; classify a rejected preflight visibly and preserve the
forensic checkout. This example is for a **fresh, independently pinned,
operator-controlled tool checkout only**, after verifying its exact commit
against the separately approved source and recovery plan:

~~~bash
# Run inside the fresh approved recovery-tool Git checkout, not the old stage.
if ! status="$(git status --porcelain=v1 --untracked-files=all --ignored=matching)"; then
  printf '%s\n' 'BLOCKED_RECOVERY_SOURCE_STATUS_UNAVAILABLE' >&2
  exit 2
fi
if [ -n "$status" ]; then
  printf '%s\n' 'BLOCKED_RECOVERY_SOURCE_NOT_CLEAN: preserve checkout; investigate and use a different fresh pinned checkout' >&2
  exit 2
fi
# For subsequent inspect/finalize use the already approved private manifest,
# original-plan SHA and recovery SHA only in this local operator session:
# PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/managed_host_recovery.py ...
~~~

Do not echo full Git status, manifests, paths, plan SHA or recovery digest to
public logs. `sys.dont_write_bytecode` on the direct recovery CLI prevents the
known import-cache self-dirty regression, but it never authorizes removal of
pre-existing files or bypass of the checkout gate. A successful non-serving
stage receipt still has no relay enrollment, service activation or
original-client ACK.

---

## After a successful *non-serving* stage: read-only base setup status (#735)

The local physical stage NEVER creates the general `runner-mcp` configuration,
projects file, bearer, relay subject or service. On a first unconfigured machine,
the staged CLI `runner-mcp agent-bus status` reports
`base_config_not_initialized` and an operator-local `runner-mcp setup`
next step; this is not a relay failure. The setup needs a **real owner-approved
project repository, existing checkout and correct unprivileged UID**. Do not
use a placeholder or source build/stage directory as a mutable project, or
copy credentials from any other server. Setup must be independently approved
by the operator. It is not automatic in `stage`.

An unsafe/symlinked, wrong-owner, wrong-mode or partially missing private
configuration stays BLOCKED, never reclassified as `not initialized`.
A fully initialized base without Agent Bus credentials still reports
`not configured`, not permission to enroll a subject. Even a successful
local setup remains separate from Fabric #1563 private issuer/CAS identity
and original-client result/ACK admission.

## New local static worker preflight (Runner-MCP v0.1.74 source)

After the usual **separately authorized** initial host setup and existing
Agent Bus private configuration, the current CLI offers
`runner-mcp agent-bus preflight`. It is **read-only** and reports only
`state=<ready|wait|blocked> reason_code=<bounded-code>
original_client_ack_proven=false`.

`wait/fabric_launcher_unavailable` means the fixed launcher under the
correct operator's `~/.local/bin` is still missing. A successful isolated
disposable-HOME Fabric `BOOTSTRAP.py install` does **not** create that
normal-home launcher and must not be described as Agent Bus activation.
`ready/local_static_prerequisites_ready` only checks local config and the
existing fixed launcher; it is **not** proof of original-client authenticated
remote reachability, a running receiver, a terminal result/ACK, generation
fence or network recovery. The command creates no durable state, runs no
service and performs no network request. Never supply relay secrets or local
paths to ChatGPT or GitHub to diagnose a WAIT. Owner-private issuer and real
original-client ACK remain separately required by Fabric #1563.

## Separate admission before turning on a service

**Not implemented or authorized by this child.** Next, via the existing
first-party and owner-controlled surfaces only:

1. Bind the exact physical host, user and process to its stable
   AIfordable asset ID; attest the installed wheel/source and original
   first-party listener. Validate the already-mounted storage without
   formatting it.
2. Have the owner configure the *existing* Runner-MCP setup and existing
   agent-bus configure private secret custodian; never copy another
   runner's subject, credential, listener or control token.
3. Qualify the managed Agent Bus worker and protected Fabric release
   using existing product steps with authenticated issuer, lease/fence,
   generation, outbox, original-client command→result→ACK and verified
   error/recovery paths.
4. Only after separate protected activation/rollback admission enable
   bounded local services, the AIfordable public web release, isolated
   synthetic demos and the authenticated Fabric Cockpit.

The current central bridge has been observed handshaking while
mutation_enabled=false and Agent Bus relay health unavailable.
This cannot authorize a Black install or Claude dispatch.

## Failure Museum seed — first-host identity confusion

Avoid replay of Runner-Fabric #1202 wrong-host control-path incident: a
reasonable-looking version/heartbeat from a connected **different host**
is not evidence that this target is online, enrolled or authorized.
Also avoid reformatting an already-mounted disk because an earlier
bootstrap issue described a now-obsolete destructive provisioning step.
