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

## Aanvullend incident 2026-12-11 — te strikte venv-directoryvoorwaarde

**Trigger.** Na een afzonderlijk bevoegde en exact gebonden offline *inactieve* Fabric-stage bleef het historische servicepaar ongewijzigd. Een volgende alleen-lezencontrole van 17 geïnstalleerde Conductor-bronmodules stopte op `HOLD_SLOT_SITEPACKAGES_CHANGED`, vóór enige module-/RECORD-/importcontrole. Het auditprogramma wees alle directorymodi met groepsschrijfrechten categorisch af.

**Oorspronkelijke feiten en reikwijdte.** De stagingbootstrap had haar eigen syntactische/kwalificatiecontrole en terugleesreceipt afgerond. De als eigenaar gestarte Python-venv plaatste enkele ingesloten package-, dist-info- en librarymappen met modus `0775`; de vooraf gecontroleerde private oudermappen van de nieuwe, inactieve runtime waren `0700` en in bezit van dezelfde oorspronkelijke dienst-UID. De actuele primaire GID had op de betrokken Linux-host uitsluitend die ene geregistreerde account. Daardoor **bewijst modus `0775` op de ingesloten mappen op zichzelf niet dat niet-eigenaars de code kunnen wijzigen**. Een ACL, afwijkende bestands-GID, gewijzigde groepsleden of een schrijfbare bovenliggende map kan dat oordeel veranderen. De oorspronkelijke audit meldde die attributen niet en verhief één modussymptoom ten onrechte tot een algemene bronafwijking.

**Gerichte correctie.** Gebruik een afzonderlijke ingesloten operatorcontrole, zonder installaties of `chmod`, die eerst de originele host-/UID-/GID-/groepsidentiteit, private `0700`-bovenliggende mappen, directorytypen, uitgesloten andere gebruikers en eventuele uitgebreide POSIX-ACL's controleert. Pas daarna leest ze de exact vastgepinde 17 bronbestanden en hun geïnstalleerde pip-RECORD en probeert ze een inactieve `-I -B`-Pythonimport. Onverwacht groepslidmaatschap, andere eigenaar/GID, ACL's, wereldschrijfbaarheid, gewijzigde originele procesgeneratie of bronbytes blijft een harde HOLD; de controle **wijzigt geen rechten**. De rechtenvoorwaarde is hiermee expliciet effectgebonden, niet stilzwijgend versoepeld. De laatste 17 module-imports zijn bij deze documentatiewijziging **niet operationeel geattesteerd**.

**Herstartverwarring.** De gebruiker meldde een herstart van de eigen werkcomputer. Een afzonderlijke, alleen-lezen servercontrole bevestigde dat de oorspronkelijke externe Linux-host niet opnieuw was opgestart. Een herstart van de operatorswerkplek mag daarom niet worden vertaald naar nieuwe server-PID-, service-, rollback- of leasebevoegdheid.

**Voorkoming en herstel.** Geen tweede release-import, wheelinstallatie of onnodige `chmod -R` als reactie op een vóórtijdige audit-HOLD. Behoud het oude actieve servicepaar en de nieuwe inactieve kandidaat. Een eventuele latere eigenaarsgebonden permissieverharding moet gericht, herstelbaar en onafhankelijk geverifieerd zijn; zij vervangt nooit de oorspronkelijke root-policy, operation, Black-/SQL-epoch, resourceclosure of native JIT.

Bronbewijs: [Runner-MCP #341](https://github.com/Blacksp1d3r/runner-mcp/issues/341); [Fabric #924](https://github.com/Blacksp1d3r/Runner-Fabric/issues/924). Geen private padnamen, proces-ID's of configuratiewaarden zijn in dit document opgenomen.

### Twee afzonderlijke issuerstarts — ownerbevoegdheid is geen broninstallatie

De eigenaargebonden inactieve Fabric-stage en de onafhankelijke **17/17** bron-/RECORD-/importcontrole slaagden fysiek. Dat betekent niet dat de oorspronkelijke draaiende service de nieuwe FIRST-A-imports heeft geladen. Een aanvullende broncontrole in de exacte vrijgegeven Fabric-CLI en de bestaande native-issuerproeven verklaart de operationele volgorde:

1. De originele root-owner legt pas **vlak vóór de bevoegde source-cutover** een authentieke, exacte en tijdsgebonden rootpolicy vast (`activation.ttl_seconds <= 3600`); zonder policy valt de originele CLI bewust op de legacy qualification terug.
2. Bij de **eerste** beheerste opstart onder de juiste nieuwe Conductorbron wordt de echte pre-epoch-operation na bestaande backend-/listenerpreflight fsynced in de originele UID1001-Conductorstore. De rootgoedkeuring bestaat dan nog niet; de private FIRST-A-registratie wordt daarom **niet** attached. De service kan wel zijn gewone listener bedienen.
3. Terwijl het exact oorspronkelijke uitgevende serviceproces nog leeft, leest de originele onafhankelijke root-helper de werkelijke uitgegeven operation/selection/issuer-digest. Alleen de echte bevoegde root-owner mag die kandidaat afzonderlijk goedkeuren; de helper verwerpt een historische of vervangen uitgevende PID voor deze muterende stap.
4. De **tweede** eigenaargebonden en herstelbaar uitgevoerde opstart van dezelfde oorspronkelijke qualification unit moet vervolgens de al goedgekeurde operation opnieuw lezen, niet een nieuwe uitgeven, en de bestaande private pre-epoch ownerregistratie/seal laden. Het eerste PID wordt daarna historisch; onafhankelijke readback accepteert dat uitsluitend met passende rootgoedkeuring én het ongewijzigde originele, duurzame seal.

**Faalmodus.** Eén launcherwijziging of één geslaagde herstart is geen bewijs van volledige FIRST-A. Voorbereide policy die vervalt vóór beide ceremonies, een tweede start vóór rootgoedkeuring, een voortijdig gestopt eerste PID, of een poging een ambigu issuerbestand te wissen en opnieuw uit te geven moet leiden tot `HOLD`, niet tot synthetisch herstel. Geïnstalleerde Conductorbron mag de huidige F35/A7 global-fence- en offline-herstelvereisten niet overschrijven. De gebruikersserver heeft die source-cutover, huidige rootpolicy, native issuer en actuele approval **nog niet** uitgevoerd.

Dit is een documentatiecorrectie in de reeds bestaande reversibele PR; geen nieuwe software, controller, rootauthenticatie, serviceactor of productiewijziging.


**Eenmalige policywrite en vervaldatum.** Aanvullende review van de exacte gepubliceerde eerste-partij-root-helper toonde aan dat zijn `authorize-policy`-pad de vaste FIRST-A-bron-, wheel- en RECORD-revisies verifieert en daarna het oorspronkelijke rootbeleid create-once wegschrijft, maar de volledige getypeerde `activation.issued_at`-/`ttl_seconds`-geldigheid niet zelf vóór die write controleert. De Conductor valideert de vervaldatum later wel. Een reeds verlopen policy kan dus als onvervangbare write-once-grant worden vastgelegd die de issuer vervolgens terecht weigert. Het eerder fysiek geïnstalleerde root-helper-V2-artifact heeft een afzonderlijk gepinde hash; of die specifieke lokale versie deze voorcontrole toevoegt, is niet via deze bronreview vastgesteld. **Preventie:** valideer onmiddellijk vóór elke echte fysieke policywrite, onafhankelijk van de helper en met exact oorspronkelijke actuele ownerplan/provenance, alle verplichte policyvelden en volledige Conductor-acceptatie inclusief versheid, TTL, topologie, bron en herstelvenster. Voer geen proefpolicywrite uit. Deze vaststelling is alleen een bron-/procedurecorrectie; er is geen rootpolicy uitgegeven.
