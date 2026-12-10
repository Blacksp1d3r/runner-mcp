# Runner-MCP wrong-version confusion — 2026-10-21

## Observed, no speculation

On `AF-VM-0001`, the `<AF-VM-0001-runner-user>` interactive `runner-mcp --version` returned `0.1.3`; an independent operator check of the already-running `runner-mcp.service` MainPID executable returned `runner-mcp 0.1.38`, with no service restart. These are different installed entrypoints and **may legitimately differ**. Meanwhile the ChatGPT-connected primary Runner-MCP on `AF-HOST-0001` independently returned its own 0.1.38, with neither live source revision nor wheel digest verified. A matching package version on two hosts does NOT establish the answer route.

## Root cause and prevention

A shell PATH CLI is not process evidence. Older client responses only expose package version and lack verified source/wheel/instance, while source/self-update history can diverge after manual installs. A caller must never treat a PATH version, source GitHub `main`, old transaction SHA, or another host as current runtime proof. Existing source `build_identity` already suppresses unverified wheel/source; Fabric #1694 source now tracks canonical host/route and rejects ambiguous replies.

The v0.1.76 code change adds a **stable current-MCP-server epoch** across the two existing read-only tools. Tests ensure epochs differ on fork/instance creation. This is a correlation **hint only**; not a signed/process/host/source attestation. Real original-client route receipt, A6/A7 and wheel/source trust remain separate. No live service update was performed to hide this failure.

## Regression

Unit test `tests/unit/test_serving_instance_epoch.py`; match active session epoch from two tools once version v0.1.76 is separately installed into an isolated disposable target. Independently test wrong-route/version/source negatives in Fabric #1694.

## Aanvullend incident 2026-12-10 — oorspronkelijke kwalificatiewrapper versus MCP-server

**Trigger.** Een alleen-lezen kwalificatiescript voor de oorspronkelijke updateketen ging ervan uit dat de Python-omgeving van een bestaande service-wrapper dezelfde pakketversie moest hebben als een *afzonderlijk* actief MCP-serverendpoint. De wrapper gebruikte een bewust apart beheerde, oudere `0.1.88`-installatie; de los gekoppelde hoofd-Runtime rapporteerde `0.1.232`. De te strenge versievoorwaarde leidde tot `HOLD_INSTALLED_OWNER_SOURCE_UNAVAILABLE` voordat de feitelijke bronmodules konden worden ingelezen. Die melding bewees geen defect in de live dienst.

**Tweede fout in het operatorscript.** Een voorafgaand script zette `set -euo pipefail` op de interactieve SSH-login-shell. De verwacht niet-nul afbreekcode van een bewuste HOLD beëindigde daardoor óók de operatorsessie. De SSH-disconnect was geen bewijs van een servicecrash, reboot, geslaagde release, of vervanging van de draaiende software.

**Gerichte correctie en bewijs.** De volgende uitsluitend lezende controle draaide in een afzonderlijk kind-shellproces, hield de loginverbinding open, bepaalde de pakketversie via de interpreter uit de reeds geverifieerde owner-wrapper en las alleen de geregistreerde, vooraf exact gehashte bronbestanden. Beide modulebestanden bleken in de bestaande pakketregistratie aanwezig, syntactisch geldig en niet schrijfbaar door andere gebruikers; het console-entrypoint wees naar de gekende CLI. Geen broninstallatie, policy, issuer-actie, servicewijziging, herstart of update werd uitgevoerd. De nog uit te voeren controle van daadwerkelijke launcherselectie moet dezelfde oude owner-interpreter en zijn eigen hashes gebruiken, niet die van de afzonderlijke hoofd-Runtime.

**Preventie / omkeerbaarheid.**
- Bind het verwachte versienummer aan de exacte geattesteerde **service-interpreter**, niet aan een andere MCP-server, shell-PATH, source branch of kandidaat-release.
- Laat bewust afwijzende read-only SSH-diagnoses altijd in een geïsoleerde `bash`-subshell lopen. Een opzettelijke HOLD mag de actieve operator-SSH-sessie niet beëindigen.
- Classificeer en toon sanitair het type van een subprocessfout; maskeer niet alle verschillende oorzaken als `SOURCE_UNAVAILABLE`.
- Verwijder geen bestaande geïnstalleerde wrapper en forceer geen versieconvergentie. Behoud de originele PID/generatie, rollback-preimages, owner-bevoegdheid en latere bron-/releaseadmission.
- Dit document heeft geen runtimeeffect. Een eventuele documentwijziging is via normale Git-revert omkeerbaar; geen release van automatische updates op basis van dit incident.

Bewijsketen: [Runner-MCP #341](https://github.com/Blacksp1d3r/runner-mcp/issues/341) en [Runner-Fabric #924](https://github.com/Blacksp1d3r/Runner-Fabric/issues/924). Het gedetailleerde oorspronkelijke operatorbewijs blijft alleen in de bevoegde werkomgeving; publiceer geen private hostpaden, identificatoren of configuratiewaarden.

**Afgeronde aanvullende ownerreadback (10 december).** De geïsoleerde SSH-check rapporteerde hetzelfde onveranderde serviceproces; de vooraf vastgepinde twee bronbestanden van de oudere kwalificatiewrapper voldeden exact aan hun hashes. De *daadwerkelijk geïnstalleerde* wrapperfunctie selecteert de bestaande HOME-launcher, valideert de opgeloste symlinkdoelbestemming en draagt met `execve` over aan de Fabric-kwalificatierol. Het huidige launcherdoel was exact gelijk aan het historische actieve Fabric-entrypoint; de SSH-sessie bleef open en de controle wijzigde niets. **Gevolg:** geen nieuwe launcher of service nodig voor de bestaande startketen. Een toekomstige beheerde wijziging/restart vereist nog een afzonderlijk authentiek release-/owner-/rollback-/geladen-bronbewijs; deze read-onlycontrole is geen updatevrijgave.
