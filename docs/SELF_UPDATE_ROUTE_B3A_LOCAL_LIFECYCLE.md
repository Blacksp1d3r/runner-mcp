# #341 Route B — B3a independent local lifecycle (source version 0.1.248)

B1 (0.1.246) and B2 (0.1.247) are merged. B3a implements the
**effect phase** for the pre-existing local systemd timer/start callback:
exact approved candidate source and two existing test profiles; exact
locally built wheel SHA256 and wheel RECORD match; install ONLY in a new
`releases/<target commit>/venv` by copying the old venv and reinstalling
ONLY the Runner-MCP wheel offline. Never pip-install over the running
release. Publish the exact B1 `wheels/` and `release-manifest.json`.

`activate_or_rollback` requires a process with a **different cgroup** from
the managed `runner-mcp.service`, the existing B2 snapshot, and a
F30-owned exact previous slot-bound user-systemd drop-in beginning
`# runner-mcp-local-release-v1`. F30 v9 must provide a direct
`venv/bin/python -m runner_mcp.cli ... serve` ExecStart; ambiguous,
symlinked, third-party or wrapper-only drop-ins are **not** rewritten.
It reuses the installed user-systemd manager via `systemctl --user`,
observes a NEW PID/start generation and authenticated local-MCP
loaded-commit/version/manifest/health+ACK, then and only then commits
the existing state and compatibility metadata pair.

For failure, B2 restores exact previous `projects.yml`, state,
compatibility and unit drop-in and RESTARTS the original process;
the caller also restores the clean Git checkout to its old commit.
The old release, recovery custody and failed target slot remain intact.
No new background service, daemon, watchdog, F35, Fabric issuer or A7.

**Bounded B3a/B3b handoff:** B3a is an effect library, NOT a new server
launcher or a claim that the existing .245 installation self-updates.
The normal `serve` command still has no default independent native
executor. B3b (0.1.249) must wire this library to the existing systemd
timer starter OUTSIDE `runner-mcp.service`, implement the authenticated
`read_active` callback and persistent job/ACK handoff, and extend
heartbeat/hooks with local buffer. Only .249 is installed by F30 v9,
and B5 then tests .249 -> .250. A green B3a PR alone never makes
`self_update_ready` true on github-runner.

**Accept with checks:** Ruff, full pytest, exact-source .248 admission,
disposable unit lifecycle, demo and release artifact. Additional tests
cover cgroup exclusion, exact F30 drop-in rewrite, wrong target wheel,
health-gated metadata, and rollback on a false new generation.
