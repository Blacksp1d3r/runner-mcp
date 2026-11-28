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

The private executor accepts four phases for one locally prebound target:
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
