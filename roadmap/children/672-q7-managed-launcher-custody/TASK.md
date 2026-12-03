# #672 — bestaand Q7 managed-launcher bronherstel

**Oorspronkelijk issue:** [Runner-MCP #672](https://github.com/Blacksp1d3r/runner-mcp/issues/672). **Eigenaar:** deze Runner-MCP ChatGPT-werksessie voor de afgebakende bronbestanden; #381 en Runner-Fabric Q7 blijven eigenaar van fysieke services/provider/leases.

**Doel:** behoud de bestaande vaste `FabricCodingAvailabilityQualificationRunner` zonder een symlink- of managed-slotwissel tussen bronverificatie en Q7-subprocess-argv. Geen generieke hostexec, nieuwe Q7-engine, scheduler, Agent Bus, tunnel, autostart, extern model, credential, service of publieke tool.

**Scope:** `src/runner_mcp/fabric_coding_availability.py`, `tests/unit/test_fabric_coding_availability.py`, bestaande Failure Museum, releasepariteit en dit bron-/bewijspaar. Behoud vaste Q7 argumenten, bestaande private environment, testsafety, bounded outputs, timeout, fail-closed publieke errors en downstream payloadschema.

**Implementatie:** managed slots/parents volledig met `lstat` op vaste owner/mode en niet-symlink valideren; vereis regular single-hardlink owner-trusted executable met X-bit en geen vreemde schrijfrechten. Pin de geselecteerde echte executable via `O_NOFOLLOW` FD en `fstat`; match het /proc-fd feit met het vooraf gecontroleerde vaste doel; start het origineel fixed Q7-commando via `/proc/self/fd/<fd>` met `pass_fds=(fd,)`; altijd sluiten. Zonder Linux/procfd: weigeren.

**Acceptatie:** de bestaande 3 Q7 scenario's blijven functioneel. Stub-subprocess moet inode/args/pass_fds zien. Een échte geïsoleerde `/bin/sh`-shellscriptfixture toont dat symlinkwissel vlak vóór subprocess nooit het alternatieve programma uitvoert. Negatieve gevallen: slots-/revision-symlink, symlinkloop, target buiten slots, wereldschrijfbaar file/dir, hardlink, directorytarget, geforceerde resolve-RuntimeError, stop/config deny vóór uitvoer. Test volledige officiële exact-head Runner-MCP-validatie + Ubuntu/release/attributie, guarded merge, onafhankelijke main-CI.

**Grenzen:** GitHub-bron/CI is nooit een fysiek Q7-programma- of Agent Bus-ACK-bewijs. Geen gebruikerstoestemming voor server/hostwijzigingen in deze bronclaim; aparte oorspronkelijke recovery/issuer blijft bij bestaande eigenaars. Geen roadmapprioriteit of nieuwe componentarchitectuur toegevoegd.
