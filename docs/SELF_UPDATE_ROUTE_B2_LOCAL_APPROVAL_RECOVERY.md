# #341 Route B v1 — B2 local release admission and recovery (0.1.247)

**Scope:** only Runner-MCP. B1 is merged in main as 0.1.246; B2's
source-only candidate is 0.1.247. B3 heartbeat/hooks/buffer is 0.1.248,
and **only 0.1.248** will be installed on github-runner through F30 v9.
No manifest backfill or installation of 0.1.246/0.1.247 is authorized.

## Root-controlled one-operation grant

An owner provisions `/etc/runner-mcp/local-release-approval.json` in a
root-owned, non-service-writable directory. The record is root-owned, private
(0600) or root-owned/group-readable (0640) for the non-root runner service.
No group or world write, symlinks, extra JSON keys, duplicate keys or stale
inode snapshots are accepted. Root controls issuance; no new auth daemon.

Schema `runner-mcp/local-release-approval/v1`: project, operation_id,
source_commit, source_version, source_wheel_sha256, source_record_sha256,
target_commit, target_version, target_wheel_sha256, target_record_sha256,
risk_level (low/medium/high) and expires_at UTC. One exact next patch and
up to 30 days of validity, never a generic "latest main" authorization.
B2 binds the grant against B1's **currently loaded** manifest/wheel/RECORD
proof; the target's four pins are rechecked in B3 before any installation.

## Recovery

B2 `prepare_local_recovery` reuses **SelfUpdatePackageInstaller's existing
private job artifacts root**, captures complete originals of projects.yml,
self-update-state.json, self-update-compatibility.json and the exact existing
runner-mcp user-systemd drop-in before a write, and retains the previously
loaded immutable release slot. A per-operation manifest binds those bytes,
the original release, and the original locations. The fail-closed
`rollback_local_release` verifies every protected preimage and previous
wheel/RECORD before replacing any target; invokes the **existing** systemd
activation callback and requires post-restart health/readback. It does NOT
delete recovery custody after success or failure.

The B3 *existing* lifecycle hooks must call prepare/rollback from a process
that survives the target process: it is not safe for a dying server to
claim its own successful restart. No second watchdog or daemon is added.

## Readiness and release order

SelfUpdateManager's existing job/ACK lifecycle now has an **optional**
`LocalApprovedUpdateExecution` binding. The production default is ABSENT,
so B2 by itself never enables self-update. Once B3 wires a first-party
installer, independently executable rollback and durable post-activation
readback, readiness requires the B1 loaded-proof, matching historical
baseline/source, root-controlled live approval, zero pending transaction,
managed restart, existing test profiles, no active job, and no stop.
Absent or stale evidence => `self_update_ready=false`, and `start` denies.

Readiness describes the availability of the operator-owned *approval channel*
and the working installer/recovery path, not authorization of a future target:
`self_update_ready=true` may precede the existence of the .249 wheel.
A missing candidate file in the existing root-owned directory is safe;
a malformed candidate file is not. `start(.249)` always requires the exact
root-issued .248→.249 grant and full commit/wheel/RECORD pins.

The generic local path does not require OriginalOwnerServePort, F35, A7,
Fabric or AF585. Those existing original-owner gates remain unchanged when
B3's local binding is absent. None of B1/B2/B3 merges itself updates
any actual service; F30 retains exclusive attended .248 installation.

## Acceptance

Full CI on exact PR HEAD, negative grant tests (expiry, wrong digest,
symlink, owner/mode, replay), snapshot restoration, corruption denial,
and synthetic manager readiness/start/ACK tests. These are isolated source
tests: **a callback is not actual server/host/ACK evidence**.
