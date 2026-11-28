# F35 — original selector matched while pending recovery remained

AF227 exact-source review [#341](https://github.com/Blacksp1d3r/runner-mcp/issues/341#issuecomment-7244434656) reproduced the issue with the merged executor and existing V19 disposable file custody. An incomplete adapter could report OBSERVED after restoring an already-selected original while PENDING_ONLY remained. No deployed defect or original host action is claimed.

Root cause: selector equality was used to skip select_original even when the retained operation still required reconciliation. Correction: private typed custody proof bound to exact retained receipt; original prepared requires guarded recovery, followed by exact clean custody pre/post start. Missing/uncertain proof fails closed. Preserve receipt and existing recovery implementation; no new store, authority or host route. Native qualification and separate actual F35 authority remain required.


## CI vervolg 0.1.203

Initial exact candidate ae713331: two I001 import-order failures in the test
fixtures corrected at fcfeeb75. Clean Ubuntu run 46181143887 job141090729746
installed the new candidate, then stopped before manual upgrade testing:
the inherited #1004 CI step fixed the baseline/candidate to 0.1.201/0.1.202.
Reuse the same existing roundtrip, bind the actual synthetic PR merge to
both immutable event parents, require exact next patch, preserve the pinned
historical 0.1.88 and its legacy-only systemd branch, and use the actual
registered ServiceManager for every version from 0.1.202. No skipped
upgrade/rollback proof or production changes. Exact fresh CI required.

## Prior phase HOLD flattened into BLOCKED (0.1.203)

Exact main artifact 15277878207 (validation 46182215313), executor Git blob
79479e5b7e5b345cd99be2cc07c69945583f0bff. A synthetic Fabric authority
returning HOLD for a prior possible effect without a fresh callback was
flattened into BLOCKED/attempted=false; an unavailable response or unexpected
previous OBSERVED was similarly misclassified. No host effects or actual
deployed failure asserted. Root cause: the final no-callback branch treated
all responses as an explicit no-effect denial.

Forty failing boundary cases and nine passing controls on the exact wheel
module; 49/49 pass after the narrow classification correction. All four
phases, explicit denial, malformed results, transport loss, delayed
callback and retained normal lifecycle exercised with synthetic authority
and host. Full exact-head CI remains required. No new authority, transport,
dependency, deployment or automatic recovery. See [#341](https://github.com/Blacksp1d3r/runner-mcp/issues/341#issuecomment-7244943608).


## Conflicting durable receipt after a blocked callback (0.1.205)

Exact merged source 72eead5bb9ab696736c564fa57c1b7a5b4962ac8 still classified
a contradictory durable receipt as BLOCKED when its local callback was
blocked before host access. Across all four phases, 12 failing review
cases and four exact-denial controls. Narrow local correction plus prior
49 boundary cases: 65/65 PASS using synthetic authority/host, no host access
for the new cases. New canonical tests and full exact-head CI are required.
No deployed failure asserted, no new authority or live action.

## Lifetime hold cannot become ready in the same generation (0.1.206)

F35 [review](https://github.com/Blacksp1d3r/Runner-Fabric/issues/1400#issuecomment-7245490217)
identified that #1050's process-lifetime hold cannot be removed by changing
environment, and the baseline executor/store refuse repeated candidate start.
A distinct stopped-held -> fresh-ready phase under the same owner/fence
is necessary. No observed deployed failure. The new optional sealed ready
profile preserves the candidate artifact and original rollback custody;
explicit prior receipt/generation lineage and distinct phase names prevent
a disguised replay. 48 local source tests cover the synthetic full cycle,
phase/receipt mismatch, missing original/held absence, selector/custody,
guard loss, same-generation rejection and uncertain result. Existing isolated
systemd qualification extends the same disposable unit, not a new service.
Actual owner/phase-store/native profile integration remains mandatory.
