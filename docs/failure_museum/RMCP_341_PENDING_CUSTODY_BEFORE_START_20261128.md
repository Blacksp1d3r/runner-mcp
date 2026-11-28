# F35 — original selector matched while pending recovery remained

AF227 exact-source review [#341](https://github.com/Blacksp1d3r/runner-mcp/issues/341#issuecomment-7244434656) reproduced the issue with the merged executor and existing V19 disposable file custody. An incomplete adapter could report OBSERVED after restoring an already-selected original while PENDING_ONLY remained. No deployed defect or original host action is claimed.

Root cause: selector equality was used to skip select_original even when the retained operation still required reconciliation. Correction: private typed custody proof bound to exact retained receipt; original prepared requires guarded recovery, followed by exact clean custody pre/post start. Missing/uncertain proof fails closed. Preserve receipt and existing recovery implementation; no new store, authority or host route. Native qualification and separate actual F35 authority remain required.
