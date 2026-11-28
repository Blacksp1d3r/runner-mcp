# FASTER-13 baseline — state

- Status: COMPLETE_SOURCE_ONLY (actual loopback MCP RTT not measured).
- Branch: chatgpt/383-mcp-local-fastpath-synthetic-baseline.
- Parent source main: 3411ea8dc861bde0f2f3773362c2a04781d313d3; source version candidate 0.1.20.
- Module/tests/CLI are completely local and synthetic; no live networking.
- Next: exact-head CI and source merge, then record bounded evidence and continue independent functional roadmap while real loopback host benchmark remains externally scoped.

- 2026-10-16: PR #698 squash MERGED `844062bec7602df5131f7157f1a8ff074a41653f` from exact CI-green head `79633aabd751a761d9b4b27ab45b7cde03f668a4`. Runner MCP validation `38891328157` Ruff/pytest/release/demo, Ubuntu `38891327629`, attribution `38891327767` all SUCCESS. RMCP-F-0037 loop-variable closure fix qualified. Phase 1b real loopback HTTP MCP/CPU benchmark still not performed and requires authorized host environment; no end-to-end speedup claim.

## 2026-11-28 — actual isolated MCP TCP qualification (#383)

- Historical status above applies to the original synthetic serialization slice. Native Phase 1b now passes: #1084 and #1086 MERGED; #1086 exact tested head 52adfd8b4adcea4cc12188aa10864352ed722d03, merge a474b7197d917ada6b2a3602d70649ab90edbb91; official PR 46191888535 and attribution 46191888566 SUCCESS, 5442 pytest. Independent main 46192265293 was running at this checkpoint.
- Failure Museum evidence: earlier prebound benchmark socket omitted TCP protocol metadata. Actual accepted socket NODELAY=0 caused a ~40ms response-body plateau; explicit TCP or normal Uvicorn self-bind NODELAY=1 removed it. Keep the former only as a negative control. Corrected native own-bind median canonical 15.708367ms vs reused 1.790518ms, 20 alternating pairs, actual one reused TCP, all audit and stale-session checks passed. No live/runtime speedup claim, no transport deployed. See issue #383 comments 7246057263 and 7246091522.
- Next candidate 0.1.208: bounded stateless HTTP-only opener avoids unused SSL context; original HTTPS path, no ambient proxies, no redirects/replay, fresh connection per request. Native and egress qualification required; do not claim PASS until exact CI. No changes to shared docs or other owners' work.

## 2026-11-28 — 0.1.208 and native process replacement

- #1087 merged `932bda69db27a1d24b29e9f5e3b86e27cb54ccf1`; independent main 46192908903 SUCCESS, 5467 tests. Official artifact 15282113195 verified ZIP/wheel/sdist and complete package Git tree (143 Python files), 109 tools. Same native job-read sample old/new p50 20.349130/3.145357ms, p95 21.112293/4.829268ms. No live rollout. See #383 c7246276410.
- #1088 merged `ed8dcbcfafb64a80c0e8141db6aba96468f27104` after exact-head 46193266057 and attribution 46193266009 SUCCESS, 5468 tests. Two genuine isolated server process generations; same client; one actual stale HTTP 404; zero replay; explicit tools/list + build_identity before next read; two correlated audits. Independent main 46193630857 was running at this checkpoint.
- Next bounded test: compare actual disposable predefined local TestRunner jobs through the existing MCP submit/status/log interface with fixed 500ms caller polling, trace and durable terminal readback. This does not measure actual Fabric/model/OCR or requester ACK performance. No production event-path or scheduler change; cross-project #983/#985 retain their scope.
