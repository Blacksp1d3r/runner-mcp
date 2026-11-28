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
