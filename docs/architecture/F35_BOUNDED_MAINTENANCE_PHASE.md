# F35 #341 — bounded maintenance phase, source-only

Owner priority 2026-11-28: implement independently of complete A7. Existing
[#341](https://github.com/Blacksp1d3r/runner-mcp/issues/341),
[Fabric #924](https://github.com/Blacksp1d3r/Runner-Fabric/issues/924),
[#1398](https://github.com/Blacksp1d3r/Runner-Fabric/issues/1398) and
[#1400](https://github.com/Blacksp1d3r/Runner-Fabric/issues/1400) retain ownership.

The ordinary ServiceManager per-process/per-alias lock is not a maintenance
lease (F35 exact-source review #341 comment 7243939773). Do not extend its
public alias API. The fixed coding worker actuator and root ACL revocation
actor have DIFFERENT scopes and cannot be reused as live privileges.

The private executor accepts four baseline phases for one locally prebound target:
STOP_ORIGINAL, START_CANDIDATE, STOP_CANDIDATE, RESTORE_ORIGINAL. F35 retains
multi-service ordering, ingress/producer/worker exclusion, the actual
operation/owner/fence and prior durable phase receipts. No new service,
database, scheduler, updater, transport, credentials, root capability or
backup is introduced. No automatic retry, automatic restore, ACK or lease
release follows the return. STOP requires old generation and exact selector
and artifact; START/RESTORE require stopped cgroup, absent listener, no
pending systemd jobs, retired generation absence and exact post-start
revision/selector/new generation and admitted role-specific readiness (normal
or explicitly held). Held is not functional readiness. Any possible side effect without complete
postcondition and matching durable result returns HOLD.

Integration contract: existing trusted Fabric owner must supply
FabricPhaseAuthority.execute_once, atomically reserving the exact phase and
keeping effective exclusion through its synchronous callback and durable
receipt. The callback receives a reservation-bound PhaseGuard which revalidates
before every STOP, selector CAS, manager reload, START and final proof. Lost
fence after possible effect => HOLD. Selector update must independently use
the existing exact retained preimage; manager reload is within the same
admitted resource closure. The reference #1400 store explicitly has mutation_permitted=false
and cannot provide that authority. A separately qualified owner-local
FixedHost adapter must use only the existing fixed role and sealed candidate/
preimage recovery; no command, unit, user, path or selector input. It must
independently read process generation, manager, effective and on-disk selector,
NeedDaemonReload, cgroup, listener and jobs,
and verify old-generation absence within the admitted role. For actual
recovery after an ambiguous action F35 first reconciles the original
operation; do not infer STOP from a failed command or expired lease. Database
restore and ingress changes remain with F35, not this executor.

Status: SOURCE CANDIDATE, no MCP endpoint, host adapter installation or
physical authority. Synthetic unit tests exercise the full four-phase
sequence and fail-closed cases, not native systemd or cross-host exclusion.
F35 must independently review exact contract and integrate the actual
existing owner reservation/receipt and local adapter before live execution.

Integration note: F35 V8's existing fixed ctl/replace_exact/generation_gone
and AF227 V19's existing fixed_api_action and durable_dropin
publish_prepared/recover are the reuse points for the private owner adapter.
They are not themselves a continuous Fabric fence. No live invocation or
change to these retained review packages is part of this source PR.

Native test target: reuse the existing #866 disposable user-systemd CI job
and its exact synthetic sleep unit. Exercise real stop/new process/start/stop/
byte-exact restore/new process, with kernel generation and cgroup readback.
The test-only gate remains synthetic; no original F35 authority is inferred.


## Retained receipt custody (AF227 follow-up)

AF227 exact-source review reproduced a pending-only recovery transaction
while the original selector already matched. Selector equality alone is not
custody proof. Every observation must now carry a typed CustodyProof from
the existing role-native file/receipt inspection, bound to the immutable
receipt digest in Binding; missing, malformed, foreign or uncertain proof
fails closed. Original clean and prepared original are distinct. Candidate
requires candidate-active custody. STOP preserves custody; RESTORE_ORIGINAL
must invoke the existing retained-preimage recovery even if the selector
already matches when custody is prepared. Verify clean original custody or
candidate-active custody before and after START. No unconditional cleanup,
no automatic reacquire, no alternate recovery or new receipt store.

For AF227 the native existing inspect states ABSENT, PENDING_ONLY and
ACTIVE_ONLY map to ORIGINAL, PREPARED and CANDIDATE only after validating
the exact retained receipt and preimage. BOTH_OWNED/unknown must remain
blocked for the existing explicit reconciliation. Native SQL role adapters
must independently define and verify equivalent state from their existing
retained recovery custody; do not manufacture a proof from a selector or
a caller boolean. Existing synthetic adapters need the new typed proof;
this is a private source contract, not a public MCP schema or live upgrade.

## Prior-phase ambiguity without a new callback

An existing owner reservation may return HOLD without invoking a new
callback, or its durable response may be unavailable. The absence of a new
callback does not prove absence of earlier effects. Only a typed explicit
BLOCKED with attempted=false and no observation is a no-effect denial.
Every other no-callback response (including transport failure and a prior
OBSERVED receipt) stays HOLD with possible prior effects and no new
observation. A late callback cannot execute after return. This is a
conservative result classification, not a new reservation, retry, receipt
store or authority; the owner must reconcile its existing durable phase.


## Conflicting durable receipt after local no-effect callback

A callback blocked before its first host access does not establish the
durable authority's historical phase result. Preserve HOLD/possible effects
when the returned receipt is missing, contradictory or repeated, even if
the local callback attempted nothing. An exact matching BLOCKED receipt
retains the no-effect classification. This does not create another
reservation or permit retry/recovery without the existing owner.

## Optional held-to-ready promotion (new plan only)

F35's exact #1050 review established that the deny-only middleware is fixed
for the process lifetime. Reusing START_CANDIDATE or relabeling the same
generation is not a valid promotion. The optional private Promotion binds a
distinct ready selector of the SAME candidate artifact and a separate exact
native custody receipt. No arbitrary profile or caller-supplied path.

The explicit sequence after the observed held start is
STOP_HELD_FOR_PROMOTION -> START_READY_CANDIDATE. A later rollback uses
STOP_READY_CANDIDATE -> RESTORE_ORIGINAL. Rollback before ready start
retains the existing STOP_CANDIDATE (or already stopped held) and original
recovery. Each promotion phase and rollback from the planned candidate
requires PromotionLineage: exact held generation and prior durable owner
receipt digest. The original and held generations must be absent before
and after subsequent effects; ready start and restoration require a fresh
generation. Ambiguous start is HOLD until owner reconciliation; no guessing
an absent ready generation. Native ready publication must keep the original
preimage/recovery custody intact; the original receipt is never rebound.

The existing Fabric authority must check actual predecessor receipts and
generation lineage, same operation/fence/plan/topology and effective
cross-role exclusions before accepting each phase. A digest's syntax is
not authentication; local observation alone cannot authorize promotion.
Keep ingress/producer/poll/LAB exclusion through joint terminal acceptance.
The new request/binding shape is for a new prebound plan; no reinterpretation
or reuse of an earlier serialized operation/receipt chain. Existing four
phase callers with no promotion retain their source behavior, subject to
the unchanged existing authority. No new scheduler, store, service or
public tool. The existing disposable systemd fixture also exercises actual
stop/start/new PID/selector/recovery with synthetic held/ready labels only.
