# #341 Route B — B3b runtime heartbeat, four hooks, offline buffer (0.1.249)

**Owner-controlled release order:** B1 0.1.246 merged; B2 0.1.247 merged; B3a 0.1.248 PR #1160 merged; B3b 0.1.249 is the **ONLY** version that F30 v9 may install on github-runner through attended route A (.245 to .249). B5's first locally autonomous update is .249 to .250. Do not backfill .245 or install .246/.247/.248. Keep the old checkout/backups until B5's rollback proof.

## Existing user-systemd manager and service

F30 v9 must configure the ORIGINAL user-systemd runner-mcp.service with one F30-owned runner-mcp.service.d/zzzzz-f30-0249.conf. The exact drop-in begins with # runner-mcp-local-release-v1 and uses a literal releases/<.249-commit>/venv/bin/python -m runner_mcp.cli --config-dir ... serve ExecStart (no mutable hidden wrapper). F30 also configures the pre-approved existing user-systemd service manager's fixed runner-mcp-local-update.service ONESHOT and runner-mcp-local-update.timer identities. The one-shot runs local-update-once from the current pinned release, in a **different cgroup** from the server. No independent new controller, watchdog or issuer is built; these are ordinary existing systemd units with first-party code. F30 independently checks manager identity, exact unit/drop-in preimages, old release wheel/manifest, and old/old rollback before GO.

Root owner creates /etc/runner-mcp as a non-service-writable grant channel (e.g. root-owned 0755 or root:reader-group 0750). An exact root-issued local-release-approval.json (root 0600 or group-readable 0640) is NOT required for idle readiness but IS required to start one target: it pins source/target version, commits, wheel/RECORD SHA256, risk, expiry and unique operation_id. The independent job revalidates the pin at each effect boundary; it uses the existing source synchronizer, test profiles, installer, B1 manifest and B2 durable recovery snapshots. No in-place installation over the serving environment.

self_update(commit) on the MCP server only signals existing user-systemd oneshot with --no-block and returns scheduled (never a false terminal ACK). The independent local-update-once calls existing SelfUpdateManager.start and retains a durable private job journal through actual native restart, new PID/birth, B1-loaded manifest and health readback, and B2 rollback on failure. The new server refreshes the terminal job result from the journal. The next timer tick recovers any INTERRUPTED B2 snapshot before considering a candidate. Ambiguous native manager jobs forbid overlapping restarts.

## Existing hook/coordinator model

Four existing platform-independent callbacks run: taak.start, actie.voor, actie.na, taak.einde. The original task admission guard spans intent through health; no second task manager. Optional RUNNER_MCP_UPDATE_COORDINATORS=none|fabric|aifordable|fabric,aifordable defaults to none. A coordinator can only delay or deny, never install or rollback. All configured peers must OK. Experiment may proceed after missing reply; Managed aborts after timeout; Protected never proceeds without OK. No configured peer = standalone operation.

## Fabric runtime; AIfordable legacy attestation unchanged

The EXISTING topology-heartbeat worker continues the old AIfordable tunnel-attestation request unchanged. Alongside, it emits a separate B1-verified version/commit/manifest digest, self_update_ready, machine risk, from/to update phase, per-unit role/PID/process-birth/state and source kind release/fabric-slot/unknown. Unknowns remain unknown. Events intent, done and failed survive in the existing private 0700 config dir buffer, capped at 128; heartbeat rows may coalesce but transition events never silently disappear. Events are only dequeued after a valid Fabric response. B4 Fabric creates the receiver and central runtime register independently; AIfordable reads current runtime data there and maintains only its existing tunnel attestation.

## Claims and acceptance

Source code and green CI are not host activation proof. F30 v9's attended installation of **only .249** must prove runtime-doctor self_update_runtime_activation=pass, local_release_manifest_verified=true, self_update_ready=true. B5 then proves one real autonomous .249→.250 update, separate systemd process, durable ACK and independent rollback. There is NO .245 manifest backfill or .249 premature deployment from this PR.
