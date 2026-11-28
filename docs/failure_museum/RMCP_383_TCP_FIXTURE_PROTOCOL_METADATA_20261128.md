# RMCP #383 — TCP benchmark fixture protocol metadata

Date: 2026-11-28. Status: resolved in test code; no production transport configuration change.

## Symptom and first divergent edge

A test-only persistent HTTP opener measured about 42 ms per native MCP call despite lower CPU usage. This was not a qualified production latency observation. The disposable listener was created with AF_INET/SOCK_STREAM but omitted the explicit TCP protocol. The accepted sockets therefore had TCP_NODELAY=0 in this asyncio/Uvicorn configuration; the delay localized to the SSE response body (about 40 ms), not the headers. The client's TCP_NODELAY was already 1.

## Reproduction and correction

- Native real MCP diagnostic exact-head CI 46191575789: server NODELAY [0,0], default total p50 41.938658 ms; response body 39.816240 ms; test-only QUICKACK-after-headers total 3.561939 ms.
- Corrected #1086 exact-head CI 46191888535: explicit TCP and normal Uvicorn own-bind accepted NODELAY [1,1]; respective native diagnostic p50 1.798172 and 1.888423 ms, with no QUICKACK required. Retained the omitted-protocol case only as an intentional negative control (p50 41.836204 ms).
- #1086 merge `a474b7197d917ada6b2a3602d70649ab90edbb91`; independent main 46192265293 SUCCESS. Actual MCP auth, session, audit and response framing remained unchanged.
- #1087 then demonstrated the main avoidable cost was constructing an unused HTTPS/SSL context for each plain HTTP call; selected the simpler stateless opener rather than persistent production TCP. Independent 0.1.208 main 46192908903 SUCCESS.

## Prevention

Measure actual socket options and response stages before attributing a transport plateau to production. Qualify normal launcher-equivalent binding, preserve exact same app/auth/audit, use explicit protocol on reserved test sockets, distinguish body bytes from TCP wire bytes and isolated CI observations from deployed work-unit latency. No need to adjust kernel settings, production sockets, durable audit or add a new transport/relay. Detailed evidence: #383 comments 7246057263, 7246091522, 7246180604 and 7246276410.
