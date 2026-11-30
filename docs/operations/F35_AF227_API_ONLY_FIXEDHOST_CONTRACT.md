# #341 / F35 API-only e8 — exact native executable contract (source gate)

Owner: Runner-MCP #341 (FixedHost); AIfordable AF227 (#1060/#1062 native
files and retained Original custody); Runner-Fabric F35 #1400 (phase authority,
exclusive resource owner, SQL ACK); existing #943 (original MCP rollback).

This is **one existing executor**. No new updater, issuer, writer, database,
controller, generic shell, user-facing tool, lease or test-only permit. The
first original-host operation remains **NOT ADMITTED** until every condition
below is physically proved. A source merge, isolated file test and authenticated
C3 head do not each imply a live systemd/SQL operation.

## Real code ports

- Runner-MCP `BoundedMaintenanceExecutor.execute(Request)`, existing
  `FixedHost` and F35 `FabricPhaseAuthority.execute_once(request, action)`
  remain unchanged.
- `AF227OwnerFixedHost` composes the original-owner
  `OriginalOwnerUserSystemd` (exact UID/user bus, actual MainPID+startticks,
  boot, cgroup, exclusive socket inode, net namespace, effective systemd
  Restart policy, daemon-reload state, pending jobs) with *original* AF227
  `E8NativeFiles`, `E8NativeCustodyReader` and
  `E8NativeFixedHostFileSide`.
- `GuardedAF227PhaseAuthority` forwards the **real** F35 guard only for the
  synchronous original callback. Every file preparation, publish, recovery,
  stop, reload and start revalidates that exact callback request, binding and
  phase. No stale authorization after callback return.
- `AF227VerifiedCustodyAdapter` reads genuine AF inode, Original selector,
  anchored profile, recovery receipts. Native `selector_digest` is the
  original release symlink: only the independently verified active profile may
  be mapped to its fixed Held/Ready/Normal profile hash. Never infer owner
  receipts or loaded artifact identity from matching bytes.
- `AF227LoadedOwnerReader.inspect_loaded(Generation)` is an **externally
  qualified original-owner provider** of the *actual* serving executable,
  imported e8 code, wheel/source digest, readiness, PID/startticks and
  listener. It must not repeat the expected release from the plan, read only
  an HTTP version, or use an unverified self-report.
- C3 only: owner-private zero-arg
  `current_c3_phase_receipt = lambda: authority.current_c3_phase_receipt(
  exact_C3_request)` evaluated *during* its actual reserved callback, after
  `PhaseGuard.revalidate`. No future SHA at P time, bearer/late setter or
  fabricated receipt.

## Original one-host preparation (F35 owner)

1. Re-read original process/installed wheel/RECORD/source, manager, original
   immutable unit and rollback files + independent later readback. The serving
   original MCP 0.1.200 currently lacks independent source and wheel
   attestation; no self-update is allowed. #943 must qualify the existing
   previous executable and armed local rollback before changing the running MCP.
2. Prove original API/SQL resource set, all competing API selector writers,
   CI/Agent Bus/provisioning producers and ingress are held *continuously*
   under a single original-owner F35 fence. Keep original SQL relay SERVING
   for result and ACK; do not apply Held to SQL. If exclusivity cannot be
   demonstrated, no mutation.
3. Existing F35 manual single-host authority `acquire()` under original
   SQL request/fingerprint, original kernel lock and durable journal. The
   fleet-wide SQLite writer with independent witness is **not** the manual
   witnessless mode; do not fake that witness. F35 picks the actual mode.
4. Under F35 authentic bootstrap callback:
   `files.initialize_private_recovery(op, admitted_receipt)`, then
   `custody.create_original_receipt(op, genuine_bootstrap_sha)`. Reopen native
   FDs twice to verify original selector, original service unit, recovery
   inode, owner scope and retained Original rollback receipt. An uncertain
   bootstrap retains HOLD and cannot be retried blindly.

## Native phase sequence; one F35 reservation and fresh JIT check per effect

1. **Original STOP**: `host.stop()`; require old exact
   `Generation(boot,pid,start_ticks)` retired, cgroup empty, listener absent,
   no pending systemd job, original bytes/receipt still anchored.
2. **Held**: `E8NativeFiles.prepare_held(op)` writes pinned Held pending
   bytes/receipt (fsync); `E8NativeFixedHostFileSide.select_candidate()`
   does true AF CAS; two native post-CAS readbacks; guarded
   `host.reload_manager(); host.start()`; prove actual Held loaded e8
   process+port+readiness and new independent PID generation.
   **Before F35 persists Held OBSERVED**, under that SAME JIT callback:
   revalidate, independently observe the unchanged Held process twice,
   stage `E8NativeFiles.prepare_ready_from_held(op,actual_held_sha)`,
   capture its inode-bound READY receipt and read Held/process/manager twice
   again. A changed effective manager or unknown pending file => HOLD.
   Original STOP/START uses `Binding.promotion=None`, never a guessed
   future Ready receipt.
3. **Held→Ready**: after durable F35 Held OBSERVED, bind a *one-way*
   `Promotion(Release(exact_READY_HASH,same_e8_artifact),
   real_staged_ready_receipt)` using `host.bind_prepared_promotion`;
   all other Binding operation/owner/target/plan/fence fields remain unchanged.
   Stop Held and prove retirement; `select_ready_candidate()` now performs
   only genuine pre-staged Ready CAS, NOT duplicate prepare. Two independent
   Ready disk observations precede guarded daemon-reload/start and real
   Ready loaded executable, generation, cgroup and port checks.
4. **Normal staged under same Ready callback**: *after* Ready
   `Outcome(OBSERVED)` and two Ready/process observations, but **before**
   F35 persists that Ready receipt, separately revalidate the SAME F35 guard
   and call **real** `prepare_normal(op,ready_sha,original_sha)`. Capture
   actual inode-bound Normal receipt SHA, then perform two native reads proving
   Ready active, identical actual PID/manager/restart policy/listener, and
   immutable Normal pending+receipt. F35 then persists Ready OBSERVED.
   Construct NormalPolicyPhasePlan/P request from those real stored receipts,
   never an expected digest or a value invented at P.
5. **P**: guarded `host.publish_normal_policy()` delegates actual AF native
   Normal CAS with pinned receipt. Two native file readbacks must show
   Normal selected, correct retained Ready/Normal anchors and custody,
   manager daemon-reload **pending**, while previously started Ready PID,
   loaded artifact, listener and Restart policy remain unchanged.
6. **N**: guarded `host.reload_manager()` (NO restart), then two genuine
   native effective `Restart=on-failure` policy readings, unchanged Ready
   PID/startticks, cgroup, listener and loaded e8 code. Only original
   authenticated exact-result SQL receipt and original requester ACK allows
   F35 terminal release.

## Recovery, explicitly distinct from SQL/DB restore

- **Before P, from stopped Held:** AF original
  `E8NativeCustodyReader.recover_original_from_held(op,held_sha,original_sha)`,
  never a Ready preimage. Two independent native Original reads before
  separate guarded manager reload/start.
- **Before P, from stopped Ready:** real
  `E8NativeFiles.recover_original_before_p(op,ready_sha,original_sha)`;
  when Normal was staged but not published, this must first durably CANCEL
  exact pinned Normal pending inode and preserve cancellation intent/done,
  then restore Original; unknown extras or ambiguous partial cancellation
  => HOLD and external reconcile only. Double original FD readback, then
  manager reload/start, prove original executable/wheel/port and NEW generation.
- **After P/C3, including lost Ready before N:** stop still running Normal-
  published Ready and prove retirement. Native C3 callback-only authenticated
  `current_c3_phase_receipt(exact_request)` is fetched *inside* guarded
  `E8FixedHostFileEffects.recover_published_normal()` one-time actual
  anchored AF CAS. Double independently reopened original native file/inode
  and custody reads BEFORE separately guarded daemon reload or restart.
  Then original manager reload/start, reobserve Original loaded executable,
  new non-retired PID/startticks, original port ownership, no pending jobs.
  Final original SQL native-result receipt + same-request authenticated
  requester ACK must be independently re-read. No automatic retry.
- Any lost guard, missing receipt, late selector drift, alternative UID,
  competing writer, uncertain disk/process effect or SQL result: **HOLD**,
  keep recovery/phase journal and the original supervisor/rollback custody.
  Never silently continue to the next phase or restart a candidate.

## Remaining acceptance evidence (do not misstate)

- AF227 #1062 supplies first-party retained role SHA readers, true Ready
  custody during Normal pending, and native pre-P staged Normal cancellation;
  this PR must be merged with exact source/CI before an actual deployment.
  #341 must prove the same receipt coupling during isolated real systemd
  execution, including the newly required staging of Ready under Held JIT.
- F35 #2574 manual original owner claim, continuous actual exclusion, fixed
  SQL backend and native ACK are in F35 ownership. AIs are not the authority.
- #943 exact original MCP 0.1.200 source+wheel attestation, local armed
  rollback, independent serving process/port readback and reversion proof.
- A single **new, fully disposable** real Linux user-systemd + AF227 native
  CAS/receipt + authentic F35 callback (not a forwarding-only fake) exercise
  must pass both pre-P and post-P paths, with original files, process and port
  independently proven after restoration, BEFORE any live API switch.
  GitHub main source acceptance and partial CI are not that proof.

## Verified F35 observed phase journal receipt (no invented lineage)

The **existing** `ManualSingleHostAPIAuthority.observed_phase_receipt(request)`
added by F35 #2574 returns ONLY its latest already-OBSERVED fsynced journal
record under the original owner lock + original SQL claim, with one original
phase, binding, issuer and JIT custody. It is not the AF227 native inode
receipt and never grants a new permission to execute.

Runner-MCP #341 uses `host.observed_phase_receipt(request, outcome)` immediately
after `BoundedMaintenanceExecutor.execute` returns authentic OBSERVED for:
- `START_CANDIDATE`: retain F35's real durable Held receipt for the later
  `PromotionLineage.prior_receipt_digest` before binding the actual staged
  Ready inode receipt to `Promotion`;
- `START_READY_CANDIDATE`: retain the original F35 Ready receipt for
  `NormalPolicyPhasePlan.ready_receipt_digest` before binding Normal;
- `PUBLISH_NORMAL_POLICY`: retain the original P journal digest for
  the later `NormalPolicyPhasePlan.publication_receipt_digest`.

Each call proves the exact request belongs to the original owner binding, the
Outcome is OBSERVED with the proper executor postcondition, and TWO fresh
native process/filesystem observations equal the Outcome. F35 then validates
its own journal, lock, SQL claim, phase and last observed result. Wrong
phase/fence, HOLD, native drift and unrecognized SHA are rejected. Call before
any subsequent phase: a historical receipt is intentionally not fetched from
an assumed journal index. This is one narrow bridge, not a duplicate authority.

## 29 November 2026 — isolated test location and exact source limits

The exploratory public GitHub-hosted Runner-MCP cross-repo job was removed:
its default repository-scoped token cannot read private AIfordable and
Runner-Fabric source. Do not copy credentials to public CI or vendor those
private files into this public repository. The bounded integration fixture is
preserved under a DISTINCT **private AIfordable branch** owned by #341; it is
opt-in and does not confer a test PASS merely by being committed. An actual
cross-repo run requires an already authorized private disposable Linux
execution environment with all three exact source revisions and a genuine
F35 authenticated per-phase issuer/receipt. The original process and API
remain unchanged until those proofs and existing #943 rollback succeed.


### Original API without new in-process identity headers (source-only compatibility)

The installed historical Original API cannot serve the four post-#1064
`x-af227-*` headers. An explicit, optional `AF227LegacyOriginalReader` is
accepted **only** if the independently authenticated AF227 native selector and
retained custody say `original`. It must return an
`AF227LegacyOriginalObservation` with exact original owner boot/PID/startticks,
the already separately pinned immutable Original wheel SHA256, `ready`
liveness, and `legacy-original-process-wheel-record/v1` evidence scope.
The private AF227 producer must attest the old executable, argv/interpreter,
actual process owner, installed wheel/RECORD and source bytes, and owner-only
loopback health. The existing FixedHost repeats manager and native custody
readbacks around that evidence. The resulting artifact digest means
**installed pinned wheel**, not independently witnessed imported Python code.

### Historical Original installed directly from Git (no retained wheel)

The earlier wheel-based observation remains unchanged for actual pinned
wheel installs. Some historical Original installations were installed directly
from pinned Git sources without retaining the built wheel. In that **separate**
case the owner must supply an immutable `AF227OriginalGitSourcePin` containing
an exact 40-character Git commit, a 64-character AF227 domain-separated
source manifest SHA256 of the independently pinned Git package subtree, and
independent installed RECORD SHA256. The AF227 source reader reconstructs
this tree from ALL installed Git source blobs and checks exact subtree identity.
Its digest is computed as `sha256(b"af227/git-original-source-manifest/v1\0"
+ bytes.fromhex(original_git_package_tree_sha1))` (binary concatenation).
This is NOT the F35 TSV audit-file SHA256, nor a wheel digest. The existing
`Binding.original.artifact_digest` must equal this AF227 source digest.
The owner-only `inspect_original`
returns the distinct `AF227LegacyOriginalGitSourceObservation` with the exact
same pins, current real `Generation`, `readiness=ready`, and evidence scope
`legacy-original-process-git-source-record/v1`. All package source blobs
must be checked against the pinned original Git subtree and installed RECORD,
with actual console script,
executable/argv, UID, manager/PID/startticks and live listener, before and after
health. A missing Git manifest, an altered single file, absent owner evidence
or mismatched pin is an unproved Original, not a wheel fallback.

The immutable source digest in `Observation.artifact_digest` means **disk source
matched exact independent Git blobs**, not historical in-memory imported-code
proof. AF227 separately owns the genuine owner-local read-only producer.

This weaker path is never used for `held`, `ready`, or `normal`, even if
their headers are absent. For new candidates `inspect_loaded` must still
prove actual process generation, imported-code and module-origin digests,
wheel/RECORD and health. The legacy reader is not a privilege, F35
reservation, phase receipt or installation permit; missing independent owner
proof refuses the original phase. Genuine original release and candidate
binding, SQL exclusion/result/ACK, and physical rollback remain separately
owned. No implicit retry, service change or novel updater.

## 30 November 2026 — typed D1 native actor bridge (source-only)

AF227's separate D1-native owner actor/reader/file-side belongs to its own
release source (AF227 PR #1068), not to the previously sealed D1 API candidate
wheel. The original-host operator must independently authenticate the actual
actor code/release before using it; inactive API-wheel custody alone cannot
prove the newly introduced actor module is installed or serving.

Runner-MCP `AF227VerifiedCustodyAdapter` recognizes only exact original E8
`E8NativeCustodyReader`/`E8NativeFiles` or exact new D1
`D1NativeCustodyReader`/`D1NativeFiles`, not inherited lookalikes. It checks
all three owner-generated native profile byte hashes, source/tree/wheel/installed
RECORD family identity, actual AF inode/retained-receipt observation and exact
Original receipt before mapping them to the existing `AF227NativeDiskObservation`.
The existing `bind_existing_af227_file_side` selects only the paired native
E8 or D1 AF227 file side and rejects cross-family or a different actor object.
The same independently checked role bytes bind Prepared Ready and Normal;
previous E8 immutable role values remain intact. No second engine, updater,
state machine, F35 phase authority, SQL issuer or credentials are introduced.

This is a SOURCE contract. Isolated tests of the genuine AF D1 CAS reader and
file side with Runner's adapter do not establish live API owner UID, a loaded
candidate's four process identity headers, writer exclusion, actual F35 phase
reservation, SQL result/ACK or physical M/P/N/C3 recovery. F35 owns its own
original-host factory and live admission; Runner's original serving 0.1.200
must not be confused with this source-only candidate version.
