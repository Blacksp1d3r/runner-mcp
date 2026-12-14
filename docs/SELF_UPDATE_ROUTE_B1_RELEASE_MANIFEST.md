# #341 Route B — B1 local release manifest (source-only)

**Scope:** per-release manifest, current loaded-process/source/wheel verification,
and an installer-owned once-only publisher. No service changes, owner approvals,
timers, rollback actuator, A7, F35, Fabric issuer or FIRST-A chain.

## Release contract

An immutable install slot `releases/<40-character-source-commit>/` contains:
- `venv/bin/python` and `venv/lib/pythonX.Y/site-packages/runner_mcp`;
- `wheels/<one exact CI wheel filename>.whl` (retained for readback);
- `release-manifest.json` with exactly `schema`, `project`, `commit`,
  `version`, `wheel_sha256` and `record_sha256`.

`SelfUpdatePackageInstaller.publish_release_manifest` is the release installer
handoff. Call it ONLY after the target venv was built and its pinned wheel SHA,
wheel RECORD and installed RECORD checked. It rejects an existing manifest or
occupied wheel directory, so an interrupted publication requires installer-owned
recovery rather than overwrite. The historical in-place pip installer does **not**
call it: this occurs at the per-release activation boundary in B2.

At service startup and on readback, `observe_local_serving_release` requires:
correct venv and package origins; matching installed distribution version;
manifest+wheel+RECORD+installed RECORD; pre-start installed source ctimes;
actual loaded imports and compiled code; same PID/start generation and repeated
observation. Absent/tampered/stale/in-place upgraded bytes => `None`.
This is a **LOCAL** serving observation; it cannot by itself attest the host
or remote signer. The stronger existing owner path remains available separately.

## Existing 0.1.245 installed by assisted route A

The source-only B1 PR **does not modify github-runner**. The unchanged .245
wheel cannot execute B1 code simply because a manifest is placed beside it.
The one-time manual installation owner's manifest backfill must reuse the
*original*, SHA-pinned .245 CI wheel and wheel RECORD (NOT rebuild from Git).
After checking the actual .245 service/venv/slot identity, the owner invokes
the B1 publisher using that .245 venv, retains the exact pinned wheel in the
release slot, and keeps the existing backup and current metadata. No rewriting
`self-update-state.json`; no pip install or new release activation for backfill.
When B1-enabled code itself is subsequently loaded, only then can its local
provider expose .245 provenance. A staged manifest on a still-running old process
does not make the old process trustworthy; restart and current loaded code/wheel
verification remain mandatory.

**Open deployment question for F30/B2:** how to deploy B1-bearing executable
code without modifying the already-known original .245 wheel/commit identity.
A manifest-only backfill must not be reported as `active_revision_unavailable`
resolved until the B1 provider is genuinely loaded. Do not silently replace the
`.245` package under its existing commit and claim original provenance.

## Acceptance

New isolated tests cover valid publisher/no-clobber, wrong SHA, altered
manifest, wheel tampering, absent identity, and pre-start generation. CI for
the exact PR head must be green. B2 retains ownership of root-only local
candidate approval, rollback and changing `self_update_ready`.
