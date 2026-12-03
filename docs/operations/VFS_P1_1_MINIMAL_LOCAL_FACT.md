# VFS-V1 P1.1 — minimal existing Linux self-process candidate (SOURCE ONLY)

**Scope:** Runner-MCP [#951](https://github.com/Blacksp1d3r/runner-mcp/issues/951), first slice for [VFS-V1 #2084](https://github.com/Blacksp1d3r/Runner-Fabric/issues/2084). This adds no second facts registry, host collector, scheduler, service, credential or AIfordable wire schema.

The internal Python module "fact_collector_contract.py" is **not** a registered MCP tool or end-to-end fact. "local_fact_capabilities()" reuses existing "host_platform.platform_contract" and distinguishes Linux source support "implemented_unverified" from Windows/other OS "unsupported". Implemented source support is not proof of a running backend or loaded package.

"read_registered_self_process_candidate(manager, project, alias)" delegates **only** to the existing "ServiceManager.observe_registered_self_process" route. Its already-registered service alias selects the unit; that Linux reader binds the service MainPID to **its own process** before/after two kernel generation reads. The candidate accepts only this typed, same-service/scope/source observation, a bounded "boot_id:pid:start_ticks" value and optional valid network-namespace inode. Changed/malformed/untrusted identity becomes UNKNOWN; unavailable OS/backend stays UNSUPPORTED. A valid generation without optional network namespace is partial.

Illustrative **synthetic** local-only candidate (NOT authenticated or published):

~~~json
{
  "schemaVersion": "runner-mcp/local-process-fact-candidate/v1",
  "platform": "linux",
  "field": "runtime.process_generation",
  "status": "observed",
  "reasonCode": "registered_self_generation_observed",
  "value": "01234567-89ab-cdef-0123-456789abcdef:123:456",
  "bootId": "01234567-89ab-cdef-0123-456789abcdef",
  "networkNamespaceInode": 4242,
  "scope": "this_running_process_only",
  "source": "linux:registered-systemd-self",
  "partial": false,
  "independentlyVerified": false,
  "assetBound": false,
  "dispatchAuthorized": false
}
~~~

**Absent by design:** canonical asset/service ID from AIfordable, observed/received timestamps, TTL, authority revision, trustworthy source artifact identity, external witness, authenticated issuer, route and durable original requester ACK. These are owned by [AIfordable #819](https://github.com/Blacksp1d3r/AIfordable/issues/819) and Fabric #2084. Do NOT serialize this local candidate directly into F10, and never use it for an update or production authorization.

**Tests:** synthetic Linux/Windows/unsupported-platform fixtures, wrong project/service, forged source and scope, invalid process generation, optional namespace uncertainty, unavailable backend, sanitized service exceptions; zero mutating commands. No real host probe, network, third-party packages, Q7/provider or private keys. Existing Linux native reader #952 is unchanged.

**Next acceptance gate:** qualify source and exact GitHub CI. The original host owner, AIfordable and Fabric can subsequently bind the same original service to the canonical authenticated 1-host/1-service fact with observed_at/received_at/TTL and original request/result/ACK. That end-to-end task is NOT TESTED by this PR. No Windows native adapter #953 or macOS #954 development is authorized by this source-only slice.
