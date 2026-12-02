# F30 first central node: attended release versus automatic A6/A7 admission

Status (2026-12-02): Runner-MCP **0.1.234 SOURCE/MAIN CI PASS**, exact source commit `cedec006ec4bf538eeb62fa3ccbf1058e7f6efe3` (PR #1122, independent main validation #46954034437 and attribution #46954034565). The connected main Runner-MCP remains **installed/serving 0.1.232**, with trusted loaded-wheel and original-host issuer evidence unavailable to its own client. The original owner already performed one **attended 0.1.200→0.1.232 four-role cutover** with preserved old release, guarded rollback, HTTP 200 and independent 0.1.232 readback (Fabric #943, 2026-12-02). **0.1.234 is NOT installed.** The 2026-12-02 operator decision distinguishes that bounded existing **attended** cutover/recovery route from the later **automatic** A6/A7 update/restore/ACK chain; neither route may bypass correct-host ownership, source and recovery evidence. This public, host-path-free runbook is not permission to change any server.

## Fixed observed facts and interpretation

| Evidence | Observed | Meaning |
| --- | --- | --- |
| Central original-client `runtime_status` | running/installed 0.1.232; `self_update_ready=false`, `reply_source_host_verified=false` | MCP route works; `self_update` must NOT be called |
| `build_identity` | source revision NULL; artifact digest NULL | active source/wheel is NOT attested |
| Doctor | `source_baseline_drift`, `active_revision_unavailable` both FAIL | preserve failures, historical self-update transaction is NOT active-generation proof |
| Doctor A6 | **`warn / not_configured_0_of_11`** (current 0.1.232) | unconfigured is **NOT A6 update readiness**; older doctor versions classified safe absence as PASS |
| Fabric bridge | `ready` for older serving peer; `a6_prepare_available=false`, `mutation_enabled=false` | connectivity only; source-merged fleet tool on newer Fabric is **not** proven serving |
| Fabric snapshot | `agent-bus.relay=unknown/probe-provider-not-configured`, execution=false | not evidence the independently inspected relay transport is down |
| Repo main | package v0.1.234, source PR #1122 merged with full main-CI PASS | not installed; `fabric_get_fleet_versions` must not be reported as a live tool |
| Service continuity | four original user-systemd Runner-MCP roles on 0.1.232; Fabric and SQL peers separately owned | preserve all serving launchers, independent peers and existing rollback escrow |

Previous operator-observed relay listener/health routing already passed; do NOT rebuild a relay, reissue credentials or repeat that physical test to disguise missing target-bound ACK.

## A6 state-machine cause (Runner-MCP #509 / Fabric #942)

Source `fabric_a6_binding_repair.inspect_a6_binding_state` reads **11 fixed** private env keys and the pair of owner-only A6 journal/evidence roots. Doctor reports `not_configured_0_of_11` when both roots are absent and no keys are configured. The connected 0.1.232 doctor calls this **WARN**; historical older versions marked safe absence PASS. Treat this as safe intentionally uninitialized, not a completed update qualification. Mixed roots or partial keys must be WARN/BLOCKED and never automatically repaired.

The existing `repair_a6_qualification_binding` is triggered through the already-defined bounded `fabric_agent_restart` path **only after** BOTH durable A6 state roots exist and are safe, correct owner, private 0700, non-symlink, and the existing private `runner-mcp.env` is safe. It requires an existing authenticated runner bearer and a trusted 40-hex Fabric source revision. It merges ONLY the 11 fixed keys; it does not create missing roots, mint credentials, produce separate-volume guarantees or qualify A6/A7. Do **not** call `fabric_agent_restart` just because 0/11 appears: it restarts a running agent and is a service mutation. Do not manually type arbitrary environment keys, set dummy bearer values, copy credentials from another host or expose private paths in public issues.

If both private roots do not already exist, the next missing capability is **fixed, operator-approved, correct-host, off-target A6 root admission and storage-domain proof** under Fabric #942 and Runner-MCP #509; absent that bounded capability, WAIT. A6 roots on the same target disk are not proven off-target evidence. Once the private owner supplies independent evidence, authorize one guarded A6 preparation, bounded restart and post-restart preflight in a separate controlled step with read-only categorical receipts. No alternate shell/sudo/mount/remote-desktop fallback.

## Separate route: existing original-owner attended release transition (not self-update)

The 2026-12-02 [owner decision in Fabric #943](https://github.com/Blacksp1d3r/Runner-Fabric/issues/943#issuecomment-7351597121) and [actual 0.1.232 owner receipt](https://github.com/Blacksp1d3r/Runner-Fabric/issues/943#issuecomment-7353221713) explicitly qualify a **limited attended** process-slot transition as distinct from the *autonomous* A6/A7 qualification. Do not claim that full autonomous A7/A6 seals are an unconditional prerequisite for every operator-attended release; conversely, do not mislabel a successful attended rollback as A7 offline-recovery, self-update readiness, fleet lease/ACK or independent loaded-wheel signature.

For a proposed **0.1.232→0.1.234** transition, only the original authorized owner, through the **previously accepted exact-host attended operator route**, may proceed after all of the following are independently current and PASS:

1. Bind the real original host, service account, **all four current** managed role/unit/MainPID/startticks, exact current executable/slot and original SQL/Fabric process generations. A connected process's version string alone does not authenticate another host. Any changed owner, PID, peer or F35 protected pending/ACK state means **STOP**.
2. Keep the **0.1.232 original recovery preimage**, every old unit drop-in and service generation available; prove the one-step reversal for the four exact existing roles *without running it on a healthy service*. Never overwrite unrelated processes, F35 SQL/API/Fabric, service units or the historical escrow.
3. Build or obtain one **separately approved, immutable 0.1.234 operator release** from the exact fully CI-qualified source, validate exact package members/wheel/metadata/digest and permanently-free pinned dependency contents in an **inactive** owner-private release slot. A GitHub Actions artifact labeled `UNAPPROVED_SOURCE_CANDIDATE` is **not** itself live installation permission.
4. Re-run a fresh *read-only* correct-host admission for role set, current source/release custody, exact rollback selector, protected peer generations and idle/busy leases. If and only if all predicates PASS and the original operator has the required authority, use the existing bounded **four-role cutover/revert procedure**, not `self_update`, a new updater, generic remote shell or an A7/Agent Bus impersonation. Recover the exact prior four-role generation on any failed cutover, with independent post-recovery readback.
5. Independently confirm the same original client returns **0.1.234**, each selected role has a new matching executable/manager generation and original SQL/Fabric/other protected peers are unchanged. Record health, rollback retained and whether authenticated loaded-wheel/source proof is still UNKNOWN. Only a separate genuine Fabric lease/result/original requester ACK can close **automatic fleet E2E**, not a manual HTTP 200.

If the original private attended script/preimage, exact wheel custody, correct-host readback or a required original-owner capability is unavailable, classify the **manual transition itself WAIT**; neither publication of source 0.1.234 nor this documentation authorizes installation. A7/#943 and A6/#942 may advance independently on their existing dedicated authority tracks.

## Automatic A6/A7 fleet promotion: additional admission dependencies (strict order)

1. **Correct host and immutable old generation** — independently read and bind actual central listener/serving PID, the six managed role owners and launch targets, source checkout, imported module bytes, installed RECORD/wheel digest, previous intact known-good install and recovery artifacts. Validate on the actual serving host, not another host's localhost. Report public status only. A matching version string or GitHub artifact hash is insufficient.
2. **Trusted active-generation witness** — compare installed RECORD/module bytes to a wheel independently pinned and signed by approved authority, bind correct serving process and generation with fresh nonce/expiry, then compare via existing #669 offline witness primitive. Keep `self-update-state.json` immutable; never falsely mark provenance verified from a self-update history commit.
3. **A6 off-target durable journal** — independently qualify the physically separate storage and two private state roots, fixed 11/11 binding plus actual Fabric peer tools, protected journal integrity and a genuine off-target lab update receipt (#509/#942).
4. **A7 independent offline restore** — verified exact old wheel/launcher custody, independent supervisor armed BEFORE switching, locally tested rollback with control path unavailable, bounded deadline and documented disarm/commit; supervisor cannot be updated with the protected component (#341/#943).
5. **One first-node Fabric lease and real ACK** — Fabric #924 alone authorizes a single target update after all above checks and compat N/N-1. Original authenticated requester must receive an exact terminal result and ACK digest through the existing scoped Agent Bus (#609). Only then accept `SERVING_VERIFIED` and provision worker-local Q7/Claude/Qwen paths, never centrally cross-UID.

## Non-mutating checks safe to repeat through the existing original MCP client

- `runtime_status`, `build_identity`, `runtime_doctor`, `fabric_bridge_preflight`, `fabric_operational_snapshot`.
- Where already supported, fixed `fabric_release_archive_mirror_readiness()` is diagnostic only; an unconfigured separate-volume mirror is neither backup proof nor permission to mount or copy.
- Existing GitHub PR/CI/artifact SHA inspection is SOURCE evidence only.

**NEVER** invoke `self_update`, `fabric_agent_restart`, A6 prepare/finalize, Fabric update/rollback, worker start, or production restore while the qualifying authority/lease/recovery chain is unknown. An unavailable tool / generic connector error is UNKNOWN rather than PASS or host outage.

## Operator handover receipt (redacted categories only)

Record `observed_at`, correct host/role reference, source+installed+loaded versions as separately identified, `activeBuildVerified`, `baselineReady`, `a6StateRootsReady`, `a6FixedBindingsCount`, `a6OffTargetDeviceProven`, `a6JournalVerified`, `a7IndependentOfflineRestoreProven`, `sameRequesterAckVerified`, `releaseCandidateSha`, `mutationAllowed`, and categorized blocker/next owner. No host paths, UID, token, PID, command-line, filesystem device, raw log or private bytes in public issues.

Expected at this 2026-12-02 automatic-update checkpoint: connected loaded/installed 0.1.232, candidate source 0.1.234, `activeBuildVerified=false`, `a6FixedBindingsCount=0`, `mutationAllowed=false`. Treat all unmeasured physical fields as UNKNOWN, never auto-fill true. Defer OIDC/MFA change; existing authentication remains mandatory. No incremental paid software or unbounded external provider use.

Owners: Runner-MCP #669 serving provenance and #509 fixed binding; Fabric #942 A6, #943 A7, #924 only activation; AIfordable #609 original-client receipt. Definition of DONE requires actual original-client and physical evidence, not this document, synthetic tests or merged code.
