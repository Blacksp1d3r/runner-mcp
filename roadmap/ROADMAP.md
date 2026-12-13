> Historie: ROADMAP_BACKUP.md (permanent; gericht raadplegen).

# Runner-MCP — uitvoeringsroadmap

Peildatum: 2026-12-13. Kleine zelfstandige MCP-executielaag; geen tweede Fabric scheduler, fleetcontroller of algemene remote shell. Alpha/MVP-kern gerealiseerd; resterende werk is concrete functionele acceptatie, onderhoud, gecontroleerde updates en bewust geplande uitbreidingen. Fabric beslist en orkestreert, Runner-MCP voert bounded acties uit, AIfordable beheert canonieke infrastructuur/credentials.

**Leesvolgorde:** AGENTS.md → actuele roadmap → relevante sectie van [DEPENDENCIES.md](DEPENDENCIES.md), detailroadmap, live issue, CURRENT_STATE en claim. GitHub en originele actuele receipts winnen van oudere status; nieuwe eigenaarsbesluiten/AGENTS winnen van verouderde algemene toestemmingsteksten in beschermde historische secties. Archieven alleen gericht raadplegen op issue, SHA, datum of oude sectienaam; niet integraal als bootstrap-context. [Volledig origineel op vastgezette commit](https://github.com/Blacksp1d3r/runner-mcp/blob/c799dc63afe2a5a662d1b5fbbf2b1547b3e960e6/roadmap/ROADMAP.md); archiefbranch archive/roadmap-2026-12-13. Doc-memory manifest bewijst verliesvrije reconstructie. Open archiefverwijzingen zijn een zoekindex, geen opdracht om elke oude PR opnieuw uit te voeren. [Alle actuele open issues](https://github.com/Blacksp1d3r/runner-mcp/issues?q=is%3Aissue+is%3Aopen), [open PR's](https://github.com/Blacksp1d3r/runner-mcp/pulls?q=is%3Apr+is%3Aopen).

## 1. P0 — automatische updates (enige actuele uitvoeringsprioriteit)

Eigenaar [#341](https://github.com/Blacksp1d3r/runner-mcp/issues/341) / AIfordable AF428; centrale integratie [Fabric #924](https://github.com/Blacksp1d3r/Runner-Fabric/issues/924), F35 #1400/#1401, A7 #943, A6 #942/#1617, AF585/AF227. Gebruik uitsluitend bestaande updater, systemd, private lifecycle-adapter, owner, custody en rollback. Geen nieuwe actuator, JIT, issuer, Black-self protocol of monitoring-/installatieproject. Geen herhaling van geldige source/wheel/stagingproeven.

### Laatste relevante acceptatie
- A1 reproduceert stale-client/tool-surface mismatch (#346); build identity, requestcorrelatie, schema/protocol en beveiligde inactieve staging ontwikkeld (#669/#739/#937). Release conveyor #662 blijft één canonical publisher; bron-, wheel-, installed- en serving-identiteit apart.
- Laatste operationele overdracht: 0.1.232 serving, self_update_ready=false; 0.1.241 en 0.1.242 wheel/RECORD gekwalificeerd, 0.1.241 inactieve A met 33 assets/29 wheels/17 modules PASS. Geen nieuwe wheelkwalificatie tenzij bytes/target echt veranderen. Qualification service en Agent Bus worker blijven oorspronkelijke rollen.
- Fabric #2716 HEAD 14bd53cd CI SUCCESS; noodzakelijke #2726 HEAD 1cab03dd CI SUCCESS en gemerged. Bestaande private lifecycle-adapter bronmatig gekwalificeerd; live native ownerbinding en echte FIRST-A nog open. F30 gezamenlijke #2721 nieuwste HEAD dc9371f3 CI SUCCESS, #2725 633e5ff7 en #2699 d92527ca CI SUCCESS. Deze open PR's zijn niet hetzelfde als geïnstalleerde code. AIfordable #1141 eerdere 74bd571e groen, nieuwe HEAD 45048ff8 CI FAILURE (run 49091356082); AF585 corrigeert concrete regressie.
- #866 zesrollen cron→systemd-migratie uitgevoerd; bestaande afzonderlijke native Control API eveneens actief bij eerdere ownerreadback. Geen migratieherhaling; alleen werkelijke end-to-end/boot-acceptatie nog open.
- A7 rootactor d92527ca fysiek geïnstalleerd 8/8 actieve en 8/8 intacte rollbackmodules volgens oorspronkelijke eigenaar; NO_ARM/watchdog niet actief. Echte automatische offline OLD/OLD revert van beide systemd-doelen en onafhankelijke custody nog niet bewezen.

- Actuele 13 december broncontrole (#924/#1400/#341): de oude Agent Bus worker ondersteunt de nieuwe atomic claimhold niet; oorspronkelijke native owner moet daarom ook oude claimers uitsluiten en reconciliatie bewijzen. De kandidaat-queue bewaakt claim_next maar niet enqueue; producer-ingress apart uitsluiten. #2721 is nog geen gepubliceerde release, en de bestaande NativeOwner Protocol/wrapper is geen bewijs van een concrete bevoegde actor. Geen effect totdat de oorspronkelijke owner, PRE-HOLD en beide servicegrenzen aantoonbaar zijn.

### Resterende eindketen
1. Bind bestaande private lifecycle-adapter aan oorspronkelijke bevoegde F35 NativeOwner buiten beide herstartdoelen; dezelfde authorize_store(scope)/epoch als AF585. Gebruik bestaande OriginalConductorF35CampaignBinding, original_native_two_service_owner_hold, SystemdUserBackend en OriginalTwoUnitNativeEffect. Qualification service mag eigen noodzakelijke bevoegdheidscontext niet vernietigen; geen tweede owneractor.
2. Met F30 één exacte integratie, merge/release/roster/assetbytes en originele doelidentiteit. Reuse inactive custody (#739/#937), exact wheel/RECORD, beschermde rollbackgeneratie, source/installed/actually loaded versie; geen 'latest' zonder pinned contract. #582 respecteer project-scoped qualification lease; #642 fixed host-local denial bij MCP dispatch.
3. Met F35 echte PRE-HOLD, writer exclusion en zero ambiguous inflight; relevante CI/cron/systemd/GitHub/Agent Bus/SQL schrijvers en claims in dezelfde native epoch. AF585 private owner-bound SQL lifecycle houdt dezelfde fence over COMMIT; identity helper is geen authority. Onafhankelijke A6 journal/POST en A7 originele NO-PUBLISH owneruitsluiting, systemd mountqualification en offline exact OLD/OLD herstel vóór echte mutatie. Voorbereiding niet afhankelijk maken van al uitgegeven FIRST-A/F30_GO; echte effecten alleen via bevoegde gate.
4. Met F30 één uitvoerbare systemd-updatevolgorde: staging/rollback bewezen → authority en PRE-HOLD → echte FIRST-A → terminale native Job-reconciliatie van beide doelen → werkelijk geladen nieuwe generatie, correcte process pins/health, tool-contract en originele requester ACK → COMMIT of automatisch OLD/OLD herstel → gecontroleerde vrijgave. Ambiguïteit nooit met nieuwe claim of replay verbergen. Controleer succes én herstel, ook bij verlies van control path.
5. Herhaalbaarheid aantonen bij een volgende echte versie-update; N/N-1 protocolskew, reconnect, failure/partial Jobs, restart/rollback, exact artifact provenance, independent recovery. #669 build provenance, #662 unieke versiereservering/promotie, #757 release admission (exact current main required checks), #664 stable legacy tool contracts, #665 tool identity/build negotiation/mismatch alerts. #688 provider-independent artifact transport. #414 klantupdate alleen na P0 en customer gate; terugkerende updates volgens eigenaarbeleid.

## 2. P1 — volledige originele functionele acceptatie (na P0)

### M6 #866: vier ontbrekende acceptatiegrenzen
- Topology: bind echte originale topology-heartbeat/authority route; bepaal oorzaak ontbrekende attestation, geauthenticeerde primary, active_client_count=1 en hernieuwde verse TTL (of formeel geaccepteerd equivalent). Health alleen is geen bewijs; geen blind forced heartbeat.
- Agent Bus: één echte bestaande oorspronkelijke route via control relay, actuele consumer lease/claim/owner generation, durable work-result en onafhankelijke originele requester ACK. Nul pending files is geen ACK. Hergebruik geaccepteerde receipt waar passend; geen replay, lease reset, drain of synthetische productietaak.
- First-party beheer: verbonden MCP moet canonieke echte doelhost, boot, owner, actieve geïmporteerde bron/RECORD en Fabric identity aantonen. Bestaande private allowlist/list_services/service_status; zeven aliassen, read-only status; geen conclusies uit andere local-only MCP. #590 runtime_status/runtime_doctor en wire/readiness/auditlineage herstellen aan werkelijk origineel.
- Bij volgende reeds geplande reboot: zes systemd-rollen + native Control API auto-start, single-owner/lock, verse topology en resultaat-aflevering. Geen extra reboot uitsluitend om een test te herhalen. #530 reboot-safe reconstructie. M6 DONE alleen met één actuele doel/boot/source gebonden oorspronkelijke receipt van alle vier grenzen.

### Bounded worker- en testketen
- #381 oorspronkelijke Claude worker lifecycle, Fabric Q7/Qwen/Blacky/RTX #844: echte bounded coding/review task met origineel result/ACK en rollbackbare service; #381 alleen bestaande servicealias, geen ongecontroleerde Q7 credentialactivering. #520 Incus ACL: echte no-op already_restored op oorspronkelijke LAB/rootactor 0.1.193 is PASS; geen replay. Echte grant/revoke nog niet uitgevoerd, alleen als concrete behoefte + juiste bevoegdheid. #503 bootstrap TTL en #392 qualification control.
- #319/#340/#380/#401/#527/#710/#1062 known-project bootstrap en private source authority (inclusief Hive, Academy, Computer Cleaner) met exact repo/target, lokale trusted source tijdens GitHub-uitval; #1043 RASFF Lens lokale vaste staging test/servicealias.
- #721/#726 first-host venv/pip preflight, exact interpreter, private immutable stage, clean install/bytecode/import en source_dirty handling zonder incomplete generatie te wissen. #442 Fabric updatebundle exact custody. #583 bounded host-enforced executor, geen shell. #777 alleen concrete batch workspace/Git capability voor bestaande Fabric work-unit, geen algemene orchestrator.
- #270/#285/#289/#293/#310/#313/#386/#584 bounded CI supervisor/enrollment/guest, single-use credentials, isolated self-hosted capacity, fallback alleen declared; oude cron-autostart #292/#295 niet heractiveren als doel, migreren naar bestaande systemd-architectuur; live issue bijwerken bij eigenaarreview. #400/#405 local demo/release smoke, vermijd per-PR onnodige zware runs zonder verplichte checks weg te nemen.
- #537/#554/#555 Bewind/document OCR reproduceerbare kwalificatie, English en adaptive page language voor herbruikbare workloads. Geen onbewezen resultaat of cross-tenant data.

### Betrouwbare uitvoerings- en observabilitycontracten
- #269 bounded end-to-end operational snapshot van canonical Fabric #867: relay → bus → work-unit → capacity → execution → durable result → ACK; queued/inflight/running/waiting-result/ACK/retry, ages, available/used, transport primary/fallback/degraded/UNKNOWN. Lokale 0/0/0 testqueue mag upstream busy nooit verbergen; één coarse read, geen tweede store/raw data.
- #333/#378 tunnel readiness, fail-visible restart en duplicate-client fencing; prefer bestaande private outbound HTTPS/secure tunnel, geen inbound klantpoort, nieuwe tunnel of betaalde gateway. #531/#615/#616/#617 poison recovery: crash-atomic quarantine, cursor convergence zonder verlies, operator authorized bounded resolution; ambiguous claimed work nooit automatisch heruitvoeren, geen generic replay/reset. Completion notification is onafhankelijk en idempotent.
- F13/F18 optional coarse Fabric work-unit transport (default absent indien onconfigured): MCP auth, bounded schema, rate limits, per-thread sessions en exact response identity/revision; Fabric owns work lifecycle, authorization, lease, scheduling, source/CI; geen willekeurige tool dispatch.
- Legacy Phase 3.8.9/3.8.10: live bounded operational bridge read-only + één toegelaten low-risk mutation na upgrade, runtime_status/doctor werkelijk origineel; migration/deploy/rollback met onafhankelijke bestaande approval ID. Mailbox/Agent Bus resultaten veilig geredigeerd, idempotent; stale/invalid/auth failures niet ongecontroleerd retryen. Fallback transport blijft optioneel, geen GitHub mailbox als runtime authority.

## 3. P2 — IIT / Facts, uitgaande status en herstel (gate-gebonden)

- [IIT detailroadmap](IIT_INFRASTRUCTURE_INVENTORY_TOPOLOGY.md), #950/#951/#952/#953/#954, Fabric #2062/#2084. Eén echte host → originele authenticated ingest → één F10 ephemeral cache → twee AI-readers, meet tijdswinst vóór schaal. Linux systemd/proc/socket/loaded artifact read-only met eigen registered process en veilige scope; Windows SCM/CIM/TCP/Hyper-V native; macOS/andere OS adaptercontract HOLD (geen installatie), Sysmon alleen aparte expliciete toestemming. #489 first-class Windows; platform-neutrale contracts, no root escalation.
- Privé Git JSON-declaratieprojecties, meaningfully changed snapshots, existing AIfordable asset authority en Fabric topology; OBSERVED/VERIFIED/STALE/UNKNOWN, installed ≠ loaded ≠ desired. Ontwerp 100+ chats/1000 hosts, bestaande outbound Agent Bus, single-flight cache; geen per-heartbeat commit, tweede DB/registry/agent/poort.
- #431 eenmalige fysieke SSD-pilot AIfordable bare mirror 1/1, git fsck, 1755 refs, bundle restore en fout/retry PASS. Automatische start-/UUID-mountconfiguratie PASS; werkelijke host/gast cold boot uitgesteld tot gepland onderhoud. Zelfde SSD ≠ onafhankelijk herstelmedium. F34 aparte mirroractivatie stopgezet; geen omweg via IIT. #585/#587/#652 alleen bestaande protected release-custody en onafhankelijke off-host encrypted restore indien nog vereist en expliciet toegelaten; eigenaar I4/Fabric #1534. Geen extra backups zonder herstelwaarde.
- Na M6 volledige P0 functionele acceptatie: uitgaande status voor eigen/klantservers via bestaande Agent Bus/Fabric aanwezigheid, control_channel_status, service_status/last-seen; voorstel 2 min, STALE na 6 min, OFFLINE na 10 min (niet actief). Centrale ontvanger detecteert stilte; privacy-safe bounded status, geen prompts/payloads/private paden, credentials, process argv; geen tweede pollingcontroller, relay, dashboard, updater of database.
- #1153 Contextoptimalisatie 02C pas na operationele automatische updates; 01/02A alleen nieuwe/gewijzigde GH-comments sinds checkpoint, ongedateerde behouden, geen HTML+Markdown duplicatie, volledige metadata en rollback. Geen archief/history preload als standaard.

## 4. P3 — onderhoud en concrete toekomstige uitbreiding

Alpha/MVP phases 0–3.8.8 (basis design/MCP/safe files/predefined tests, onboarding, mailbox protocol/replay, notification, watcher resilience, transport-neutral processor/GitHub transport/incremental watcher/loopback executor/private CLI en concurrency), 3.8.9a Playwright, 4–9 stagingservice/backup/migrations/release/rollback/adapters/approval zijn bestaande baseline. Geen nieuwe feature om alleen roadmap te laten groeien; alleen concrete defecten, compatibiliteit en operatorbehoefte. Resterend:
- **Phase 3.9/public launch #101:** canonical aifordable-runner-mcp package en io.github.Blacksp1d3r/runner-mcp registry identity behouden; demo/Quickstart/install/release checklist synchroon. PyPI/registry eerdere 0.1.3 publicatie DONE; discovery non-blocking, stale metadata #263; technische launchpost pas wanneer aifordable.com klaar is. Externe directories alleen gratis discovery, nooit hosted dependency/alternative identity, betaalde boost, Gateway of productwijziging.
- **Phase 4–7:** staging-only servicealias, backup/migration/deploy/rollback safety. Database-restore nog DEFERRED: afzonderlijke lege recovery target, complete writer quiescence, cutover, pre_restore retention en semantische post-restore verificatie bewijzen; WAL/PITR orchestration/verification later. Automatische/unattended release/backup pruning en backup pair deletion DEFERRED tot crash-safe contract; bestaande lokale één-orphan-release pruning alleen vers plan/typed confirmation, geen migratiegebonden of rollback-beschermde resources. Geen automatische productie-DB restore, geen auto rollback na migration; directe previous één stap met fresh approval/health. Arbitrary historical target/production deploy/rollback pas expliciete gates.
- **Phase 8/9/10:** framework adapters alleen concrete herbruikbare vraag; local read-only graphical admin optioneel later; generic/python typed fixed recipes, geen dynamic untrusted plugins. Optional restricted semantic command templates alleen bewezen behoefte; #1005 snelle SSH/PowerShell/shell voor klantservers HOLD na A7/systemd/Fabric/website/AIfordable; moet audit, target identity, scope, operator authority en no-general-shell boundary respecteren, niet uitrollen als workaround. Geen generieke remote shell.
- #630/#634 legacy repository blueprint, local Git/storage authority; #725 nieuwe stateless GitHub App ghs_ JWT redaction; #640 fleet-wide exact security releases, #642 qualified local tool denials. Security hardening/Ed25519/PQC pas nadat automatische updates/functionele basis bewezen zijn, behoud bestaande noodzakelijke safety controls. Code clarity alleen bij echte aanraking, geen massale rewrite.

## 5. Blijvende invarianten en roadmaponderhoud

Deny by default; Green-contained reads/tests autonoom, controlled staging acties met deterministische policy/fresh state/fence, protected productie/database/credential/security alleen onafhankelijke bevoegdheid. Intent uit AI/client is geen authorization; managed aliases/IDs, geen caller-shell/argv/executable/hostpath/env/endpoint/unit/secret. Onafhankelijke emergency stop, least privilege, exact postcondition/rollback. Retentie min count én leeftijd, pre-migration apart, PITR apart. Projectallowlist en private config; geen geheimen in logs of openbare documentatie. Geen derde-partij install/upgrade zonder toestemming; eigen software onder bestaande proof/rollback/health en AGENTS. Softwarekosten EUR 0. Canonieke AIfordable Infrastructure + Credential Authority, geen tweede topology.

Voortgang OPEN / SOURCE PASS / STAGED / LIVE PASS / HOLD / DONE onderscheiden. Bij echte wijziging update bestaande taak en handover, geen chronologische secties toevoegen; na resultaat volgende uitvoerbare roadmaptaak binnen scope; onafhankelijk parallel waar mogelijk. DONE alleen met toepasselijke terminale acceptatie. Verouderde of vervangen tussenstappen en historische experimenten blijven uitsluitend in archief, geen heropening wegens oude vermelding. Open child-/issue details via live backlog en detailroadmaps. Archiveer met split + verify-split, actieve roadmap streefwaarde 25.000 tekens; archieven niet integraal inlezen.

## Open werk - aanvullende historische verwijzingen (2026-12-13)

Open op het gecontroleerde inventarismoment; GitHub is gezaghebbend. Details blijven op het issue en in ROADMAP_BACKUP.md.

- #634 BPA-02B: qualify local Git/storage authority before root project manifest
- #617 Recovery #531-D: operator-authorized bounded poison replay and audit
- #616 Recovery #531-C: quarantine-aware watcher cursor without lost requests
- #615 Recovery #531-B: crash-atomic quarantine custody and invariant tests
- #587 I5/F34: mirror only the protected Runner Fabric release set to independent
- #584 Isolated runner admission gate (optional public-repo CI migration)
- #653 docs(#341): exact A6 diagnosis and two-host security release gates

## 2026-11-22 — IIT / Infrastructure Inventory & Topology: nieuw eigenaarsbesluit binnen bestaand Facts-programma

**CANONIEKE DETAILROADMAP:** [IIT_INFRASTRUCTURE_INVENTORY_TOPOLOGY.md](IIT_INFRASTRUCTURE_INVENTORY_TOPOLOGY.md). **Hoofdeigenaar: Runner-MCP [#950](https://github.com/Blacksp1d3r/runner-mcp/issues/950); eerste actieve end-to-end pilot: Runner-Fabric [#2084](https://github.com/Blacksp1d3r/Runner-Fabric/issues/2084) onder bestaande Facts-programma [#2062](https://github.com/Blacksp1d3r/Runner-Fabric/issues/2062).** Geen tweede project/framework/registry/agent of grote parallellisatie.

**Besluit:** eigen private Git met JSON-declaratieprojecties, beperkte periodieke snapshots en betekenisvolle wijzigingen; bestaande AIfordable-declaratieve asset-autoriteit en Fabric topology-v1 blijven gerespecteerd. Runner-MCP verzamelt OS-native read-only facts; Linux via systemd (oneshot/timers), Windows via native API's/Windows planning; Sysmon Event ID 3 later uitsluitend na afzonderlijke expliciete toestemming. Bestaande uitgaande Agent Bus, F10 latest-facts cache en facts-readinterface hergebruiken. Geen NetBox/osquery/nieuwe centrale DB, geen per-heartbeat Git-commit, geen nieuwe inkomende poorten of dubbele updater. Ontwerp voor 1.000 hosts/100+ chats, bouw **eerst één echte host→ingest/cache→AI-read-pilot** en meet tijdswinst. Declaratief/OBSERVED/VERIFIED/STALE/UNKNOWN strikt onderscheiden; installed ≠ loaded ≠ desired.

**Eigenaarstoestemming:** geen software-installatie/upgrade, service-activering of serverwijziging op eigen of testhosts zonder voorafgaande expliciete goedkeuring. Geen automatische periodieke software-updates; latere updates alleen operatorgestuurd met impact-/capaciteits-/datacontrole en gecontroleerde opruiming via bestaande Fleet Update Plane. Dit is uitsluitend een roadmapbronwijziging, geen live activering. Bij twijfel de nieuwe detailroadmap en bestaande harde AGENTS.md-regels volgen.

---

## 2026-11-22 — #866 M6: EERST volledige functionele acceptatie; periodieke uitgaande status later

**Prioriteitsbesluit eigenaar:** na de zesrollen-systemd-migratie volgt geen nieuw monitoringproject of extra beheerinfrastructuur. Eerst aantoonbare end-to-end werking van de bestaande Runner-MCP / Fabric Agent Bus / AIfordable-keten. Daarna pas periodieke statusrapportering voor eigen en klantservers. **Geen onnodige back-ups. Geen software-installatie of upgrade zonder aparte voorafgaande toestemming, ook niet op testhosts. Geen ongecontroleerde herstart of productieaanpassing.**

**Reeds geaccepteerd — NIET opnieuw uitvoeren:** op het originele doel bevestigde de eigenaar zeven bestaande user-systemd-units `loaded/active/enabled` (zes Runner-MCP-rollen plus aparte native Control API); dezelfde processen en drie bestaande lokale HTTP-gezondheidscontroles werden onafhankelijk gecontroleerd. Eigenaarreadback: `TOPOLOGY_ATTESTATION=ABSENT` en `AGENT_BUS_PENDING_RESULT_FILES=0`. Dit bewijst **proces-/basisgezondheid**, geen actieve unieke-primary-topology, geen durable-result/requester-ACK en geen via de verbonden ChatGPT-MCP geattesteerde doelserver. De vorige API-herstel/enable-actie is reeds voltooid en wordt niet herhaald. Bewijs: [#866](https://github.com/Blacksp1d3r/runner-mcp/issues/866) en [AIfordable #402](https://github.com/Blacksp1d3r/AIfordable/issues/402).

### P0 — volledige functionele acceptatie, in deze volgorde

1. **Topologieketen — OPEN:** reuse bestaande privé-versie-/processource-receipts voor de werkelijke `topology-heartbeat`-rol en bestaande geselecteerde authority-route. Bepaal waarom owner-cached attestatie ontbreekt (niet ingeschakelde lokale opt-in, nog niet geïmporteerde bron of alternatieve relayroute), **zonder credentials te tonen of blind een nieuwe heartbeat te forceren**. Als de lokale authority-route onderdeel is van de gekozen configuratie: kwalificeer na afzonderlijke bevoegdheidscontrole een echte bestaande geauthenticeerde `primary`, `active_client_count=1` en **meermaals vernieuwde verse TTL**. Anders leg formeel vast welke bestaande relayroute dezelfde functionele garantie biedt. `/healthz=200` is hiervoor onvoldoende.
2. **Agent Bus werkelijk result→ACK — OPEN:** kwalificeer de originele relay-eigenaar, actuele consumer lease/claim/owner generation, bestaande opdracht, durable resultaat en onafhankelijk bevestigde originele opdrachtgever-ACK. **Nul pending files is alleen lokale convergentie, geen ACK-bewijs.** Hergebruik een bestaande reeds geaccepteerde werk-ID/receipt waar mogelijk; geen synthetische productietaak, lease reset, drain, restart of replay zonder onafhankelijke admission.
3. **First-party beheer vanaf de correcte instantie — OPEN:** bind het verbonden Runner-MCP-beheerantwoord aan de canonieke echte doelserver, actuele bootgeneratie, service-owner, actieve geïmporteerde module/source en bestaande Fabric identity. Hergebruik bestaande `list_services/service_status` en de private services-allowlist; rapporteer de zeven bestaande service-aliassen en concrete status alleen via een aantoonbaar juiste serverbinding, mutaties standaard uitgeschakeld. De momenteel verbonden andere instantie geeft een ongebonden local-only runtime en lege service-registratie; haar `0.1.88`-versie mag **niet** als oorspronkelijke hostversie worden opgevat.
4. **Herstel/boot — LAATSTE acceptatiestap:** na de P0-eindketen en bij een **volgende reeds geplande** reboot het automatisch terugkomen van de zes rollen en de native Control API, blijvende single-owner/lock, hernieuwde topology en Agent Bus resultaat-aflevering aantonen. **Geen extra reboot uitsluitend voor bewijs** zonder aparte eigenaarbeslissing.

**P0 DONE-criterium:** één actuele, doel-/boot-/brongebonden eigenaarreceipt met zes werkende systemd-rollen, native authority, echte en verse topology of equivalent bestaande authority-garantie, durable relay-work-result + origineel requestor-ACK, en first-party `Runner-MCP → juiste host` status; geen claim `VOLTOOID` uit alleen proces/PID/health of uit een ander verbonden MCP-proces.

### P1 — later: uitgaande fleetstatus voor eigen en klantservers

Zodra **P0** werkt: bestaande outbound HTTPS Agent Bus/Fabric/Runner-MCP-route en bestaande `agent_bus_presence`, `control_channel_status`, `service_status` en last-seen/freshness hergebruiken voor lokale **alleen-lezen** statusprojectie en veilige centrale ontvangst. **Geen inkomende klantpoort**, geen tweede pollingcontroller, relay, tunnel, database, authenticatiesysteem, dashboard of aparte updater. Geplande beleidswaarden (nog niet actief): compacte status om de 2 minuten; na 6 minuten zonder ontvangst `STALE`, na 10 minuten `OFFLINE/ONBEREIKBAAR`; exacte opname-, backoff- en foutsemantiek pas na P0-functionele acceptatie. Voor klanten uitsluitend toegestane gegevensvelden, geen private paden, namen, credentials, process-argv of payloads. Een uitval wordt door de **centrale bestaande ontvangstzijde** gedetecteerd op basis van verlopen last-seen; een volledig offline server kan zichzelf immers niet aanmelden. Monitortransport mag operationele claim-/ACK-uitvoering niet blokkeren en wordt geen tweede controle-plane.

**Status:** P0 functionele acceptatie = `IN UITVOERING` / ontbrekende oorspronkelijke end-to-end receipts = `NIET GETEST`; P1 uitgaande status = `ROADMAP / NIET GEÏMPLEMENTEERD`. Geen back-ups, hostaanpassingen, nieuwe diensten of installaties door deze roadmapbeslissing.

---

## 2026-11-21 — #520 originele geauthenticeerde Incus-ACL no-op end-to-end PASS

**Fysieke acceptatie bereikt op oorspronkelijke LAB Runner-MCP 0.1.188 met rootactor 0.1.193:** de door eigenaar goedgekeurde, exact éénmalige originele MCP-clientaanroep incus_qualification_acl_revoke zonder argumenten antwoordde already_restored. Originele operatoruitvoer: RMCP520_ACCEPTANCE_PREFLIGHT=PASS, RMCP520_ORIGINAL_CLIENT_AUTH=PASS, RMCP520_ORIGINAL_CLIENT_NOOP=PASS_ALREADY_RESTORED, RMCP520_ORIGINAL_MCP_AUDIT=PASS, RMCP520_INCUS_ACL_EXACT_BASE=PASS, RMCP520_OWNER_SOCKET_ACCESS_DENIED=PASS, RMCP520_ROOT_LEDGER=PASS_DURABLE_ALREADY_RESTORED, RMCP520_ROOT_JOURNAL=PASS_DURABLE_AND_SEND, RMCP520_ORIGINAL_MCP_NOOP_CHAIN=PASS, RMCP520_OTHER_GUEST_ACTIONS=NONE.

**Afbakening:** de eerdere root_context-fout op actor 0.1.189 is voor de echte no-op-keten opgelost door de reeds geïnstalleerde 0.1.193. Authentieke toolrespons, onafhankelijk MCP-audit, duurzame rootledger en rootjournal zijn bevestigd; Incus ACL bleef exact basis, servicegebruiker kreeg geen toegang, andere gasten werden niet gewijzigd. Dit is GEEN bewijs van een tijdelijke ACL-grant met echte intrekking; die vergt aparte expliciete toestemming en is NIET uitgevoerd. **NO-OP ACCEPTANCE DONE; een eventuele echte revoke-kwalificatie blijft apart OPEN.** Herhaal deze geaccepteerde call niet. Optionele atomische baseline-only-hardening niet-blokkerend later volgens #1055. [Origineel PASS-bewijs #520](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7068085619).

## 2026-11-21 — #520 origineel rootactor 0.1.193 CODE-ONLY LIVE PASS; originele MCP-tool-ACK OPEN

**Echte eigenaarsterminal, bestaande updater:** private SHA256-pinned 0.1.193 installer op het oorspronkelijke AF-SVC-0003-doel gaf PREFLIGHT=PASS_READ_ONLY, ROOT_ACTOR_UPGRADE=PASS_CODE_ONLY en ROOT_ACTOR_ROLLBACK=RETAINED; oorspronkelijke Runner-MCP-service 0.1.188, root-socket en Incus ACL UNCHANGED, en ORIGINAL_CLIENT_ACK=NOT_REATTEMPTED. Broncommit van de nieuwe rootactor is de reeds gemergede [#1056](https://github.com/Blacksp1d3r/runner-mcp/pull/1056) (0.1.193), Git blob `d96bb0722653940b8171167b3ea164aa78ad0b4c`; vorige 0.1.189 (`f11d97062474e508e1eda2421d25c62bb42d3506`) plus oudere 0.1.188 actor-backup retained.

**Onafhankelijke alleen-lezen SSH-readback op werkelijk origineel:** zelfde oorspronkelijke MCP-procesgeneratie/PID, root-owned executor mode 0500, beide recoverybestanden, bestaande systemd root-socket active, Incus-ACL exact basis en HTTP401 zonder bearer op bestaande loopback MCP. De externe onprivileged readback kan de 0500 actorbytes niet zelf hashen: de bronpin is door de oorspronkelijke ownerinstaller geattesteerd; dit is geen live root-helper of nieuwe model-/tool-ACK.

**Resterend:** het eerdere originele geauthenticeerde MCP-verzoek liep tegen `runtime stage=root_context` op oude actor. **Na nieuwe actor is geen verzoek uitgevoerd**, dus `already_restored` niet bewezen. Een NIEUWE expliciete one-shot-ownerbeslissing + contemporane exact-basis-ACL/geen-PENDING ledger-admission is vereist, daarna maximaal één bestaande geauthenticeerde call en originele duurzame ACK-reconciliatie. Geen retry van eerdere transactie, helper/ACL grant of extra service/tunnel/updater; optionele hardening blijft later volgens #1055. Zie [#520 fysieke receipt](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7067488635). **#520 OPEN.**

## 2026-11-21 — #520 root-context DENIED; fix 0.1.193 BRON GEMERGED, LIVE OPEN

- Originele LAB: root-executor 0.1.189 code-only geïnstalleerd; vorige actor 0.1.188 behouden, oorspronkelijke MCP-user-service 0.1.188 ongewijzigd. AIfordable topology #963 gemerged. De eigenaar bevestigde exact de drie basis-ACL-regels.
- Eén echte originele geauthenticeerde post-upgrade MCP-aanroep: preflight/auth PASS, maar geen already_restored en NO_RETRY. Het rootjournal geeft DENIED reason=runtime stage=root_context, nog vóór policy/ledger/helper. Geen ACK en geen bewezen ACL-mutatie door die poging.
- Broncorrectie: PR #1056 (https://github.com/Blacksp1d3r/runner-mcp/pull/1056), versie 0.1.193, MERGED f1c6570803177a6baa5008b0741f352ba8ca6d20 met zeven geslaagde officiële checks. Vervangt uitsluitend de cross-PID namespacecheck door het gereserveerde Linux initial-userns-inode; geen CAP_SYS_PTRACE, nieuwe diensten of ACL-mutaties. NIET geïnstalleerd op LAB.
- Volgende stap: exacte oorspronkelijke LAB via bestaande owner-route 0.1.189→0.1.193 code-only upgraden met 0.1.189 rollback en gerichte readback. Een nieuwe originele MCP-aanroep vereist afzonderlijke toestemming; de eerdere transactie niet replayen. Optionele extra hardening blijft uitgesteld via #1055. #520 OPEN.

## 2026-11-21 — #866 M6 rolmigratie 3/6: topical authority pad nu beschikbaar in bron 0.1.190

**VOLTOOID FYSIEK:** drie oorspronkelijke user-systemd rollen `github-watcher`, `completion-watcher`, `fabric-agent-qualification` geattesteerd met één generatie/flock per rol. Drie originele cronrollen `topology-heartbeat`, `agent-bus-worker`, `server` blijven in dienst. Laatst gemeten actuele 3-cron SHA `0bdca80d508f7b0486b58f807d2216def8ecac96e81767fccc8f92923f934972`; originele restore geattesteerd opgeslagen, functionele ACK/reboot/daadwerkelijke rollback nog open. Bestaande system-tunnel health hersteld met oude unitbackup en exact één tunnelprocess; geen topology-authority-ACK.

**VOLTOOID BRON:** [PR #1047](https://github.com/Blacksp1d3r/runner-mcp/pull/1047) v0.1.190 op main `abd4c7e74859f930112e990e4d552c6c97d881ff` na volledige officiële exact-HEAD-validatie en SHA-beperkte release. Eén private exacte lokale topology-authority-opt-in, nooit algemene Agent Bus/SQL-relay reroute; fail-closed vóór credential egress bij onbekende opt-in. Geen live origineel source-procesupdate.

**BLOKKERS vóór rol 4:** AIfordable #227 bestaande native loopback private Control API 8010 werkelijk activeren na de geïsoleerde eager modulelevel default-webhook startupfout (AF227 eigenaar); AIfordable #402 echte onafhankelijke unieke-primary-topology attestation/auth; originele A7 Runner-MCP 0.1.190 geïnstrueerde installatie/rollback; rol 4 eigen actuele 3-cron herstelsnapshot en post-processwisseling ACK. Daarna rol 5 `agent-bus-worker` uitsluitend na originele queue hold/consumerlease in-flight/ACK, en rol 6 `server` **als laatste** met afzonderlijke primary-control-path/rollback. Standaard `autostart install/reconcile/remove` blijft ongeschikt in mixed mode. Geen root/SQL/live mutatie door source-only merge. [Canoniek #866](https://github.com/Blacksp1d3r/runner-mcp/issues/866#issuecomment-7062070239). **#866 OPEN.**

**F6 laatste primary — BRON VOLTOOID, LIVE GEBLOKKEERD:** [Runner-MCP #1051](https://github.com/Blacksp1d3r/runner-mcp/pull/1051) (0.1.191, main `4ebf0dae`, volledige officiële PR-CI groen) implementeert een uitsluitend in-memory, fail-closed eindrolpreview op de reeds bestaande primaire `runner-mcp.service`, met servercronflock, één actuele rollback-SHA en alle vijf eerder omgeschakelde systemd-peerrollen als afzonderlijk te attesteren voorwaarde. Geen generieke mixed-mode install/reconcile, geen nieuwe service of beheerlaag; `cutover_authorized=False`. **LIVE pas nadat rol 4/5 functioneel en herstelbaar zijn geattesteerd**, gevolgd door afzonderlijke control-path/single-primary/PID/poort/rollback/ACK en bootacceptatie voor server. Bovendien [#1053](https://github.com/Blacksp1d3r/runner-mcp/pull/1053), v0.1.192, MERGED `cb8845caf4c5409f62cce67dbcca7d8f5e047e05`, zeven officiële CI-checks groen: de bestaande unbeheerde-cronconflictdetector wordt ook voor de laatste primaire preview hergebruikt, zodat een directe onbeheerde `serve` of legacy `ensure-running` niet onopgemerkt blijft. Vreemde cronregels byte-identiek, geen nieuw bedieningspad. Bestaande 3/6 blijft ongewijzigd.

## 2026-11-21 — #520 bron 0.1.189 MERGED; bestaande rootactor op originele LAB nog ongewijzigd

**SOURCE DONE:** PR #1046 merged op main `41ca48c9a4e4aa5893821d4c86c4ef053b8ae875` na exact-head officiële CI, release-reservering, schone Ubuntu-installatie, Python/Ruff/pytest en attributie PASS. De bestaande afgebakende host-root-executor heeft nu uitsluitend vaste foutfasecodes voor pre-ledger runtime- en individuele peer-/cgroup-lezingen. Geen nieuwe privilegeroute, no-grant-policy of extra service.

**PHYSICAL WAIT:** de oorspronkelijke 0.1.188 user-service en rootactor/socket bleven volgens laatste originele hostreadback unchanged, ledger absent, Incus ACL exact basis. Eén authentieke originele nulargumenten-MCP-toolcall gaf `unavailable` en rootjournal `reason=runtime`; er is geen `already_restored`-ACK en geen second call geautoriseerd. Volgende aparte gate is uitsluitend bounded existing-root-actor code replacement met byte-identieke vorige actor als rollback, na actuele bron-/proces-/unit-/helper-/ACL-/hersteladmission; geen nieuwe MCP-call totdat fysiek gekwalificeerd. Tijdelijke Incus grant/revoke vereist nogmaals afzonderlijke eigenaarsbeslissing. [Actuele #520-evidentie](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7061732213). **#520 OPEN.**

## 2026-11-21 — #520 originele service 0.1.188 fysiek geactiveerd; CLIENT-ACK NOG OPEN

- **OWNER-RECEIPT:** op originele AF-SVC-0003 is de exact gecommitde 0.1.188 eerst inactief gestaged en vervolgens op dezelfde bestaande user-systemd `runner-mcp.service` ingeschakeld. `RMCP520_0188_STAGE=PASS_INACTIVE`, `RMCP520_0188_CUTOVER=PASS`, `RMCP520_0188_NEW_PID=NEW_SERVING_GENERATION`, `RMCP520_0188_NNP_AND_CAPS=PASS`. Root socket behouden, 0.1.186 byte-identieke override-rollback behouden, oudere 0.1.185 herstelkandidaat behouden, Incus ACL ongewijzigd. De eigenaar vermeldt expliciet `RMCP520_ORIGINAL_CLIENT_ACK=NOT_ATTEMPTED`.
- **NOG TE DOEN:** één echte oorspronkelijke geauthenticeerde `LocalMCPClient` nul-argumenten `incus_qualification_acl_revoke` bij vooraf bewezen exacte basis-ACL en negatieve serviceaccounttoegang. Onafhankelijke root-ledger/journald, private MCP-audit, security-readback en eventuele DENY/replay/restart/rollback blijven aparte gates; geen live succes verzinnen. De eigenaar heeft één eenmalig, fail-closed privéacceptatiescript dat **niet** op de host is uitgevoerd; na elke onbekende of mislukte transactie geen automatische herhaling. Echte grant→revoke vraagt afzonderlijke tweede toestemming. [Issue #520/7060697238](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7060697238). #520 OPEN.

## 2026-11-21 — #520 root-owned socket geinstalleerd; originele clientacceptatie OPEN

- **FYSIEK OWNER-RECEIPT:** na expliciet beperkte installatiegoedkeuring en exacte origineel-host-preflight bevestigt de operator `RMCP520_ROOT_INSTALL=PASS_SOCKET_ONLY`. Het nieuwe vaste root-owned AF_UNIX/systemd-socketpaar is geinstalleerd en enabled; de oorspronkelijke Runner-MCP user-service bleef op de eerder geattesteerde v0.1.186 en de Incus-ACL/helper bleven ongemoeid. Dit is nog **geen** originele authenticated client-ACK of fysieke revoke.
- **SOURCE:** [#1040](https://github.com/Blacksp1d3r/runner-mcp/pull/1040) 0.1.188 gemerged als `b987b22ea071ac969330edf95568d4b14409ad06`; exacte PR-head validatie 5082 tests/Ruff/clean Ubuntu/attributie geslaagd. Bron is niet gelijk aan serving release.
- **NEXT:** hergebruik officiële `install.sh` en bestaande afzonderlijke owner-private kandidaatrelease/zelfde user-systemd override met byte-identieke rollback om 0.1.188 inactief te installeren en later gecontroleerd te activeren. Pas daarna één originele authenticated fixed-zero-argument MCP no-op, onafhankelijke ACL/negative-access/ACK+journald/ledger readback, DENY/replay/restart/rollback. Echte tijdelijke ACL grant/revoke enkel na afzonderlijke tweede eigenaarstoestemming. #520 OPEN. [Canonieke actuele receipt](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7060609513).

## 2026-11-20 — #520 fysiek rootgrensherstel in ontwerp; bron #1040 draft

- **DONE read-only:** AF-SVC-0003 userns/NNP oorzakelijkheid reeds bewezen, onafhankelijke A7-root-tick fysiek aanwezig maar geen toegelaten Incus-aanroep, geen geschikt bestaande toegankelijke host-executor bewezen.
- **IN REVIEW/SOURCE ONLY:** [#1040](https://github.com/Blacksp1d3r/runner-mcp/pull/1040) voor 0.1.188: exact één vaste systeem-AF_UNIX socket-activated host-root-executor + root-helper SHA/peer-unit/fail-closed idempotency/ACK; geen tweede relay, updater, auth of algemene root-shell. Exact HEAD CI, isolatie/replay/security-review en systemd sandbox canary nog open.
- **WAIT expliciete afzonderlijke toestemming:** nieuwe privileged rootactor-installatie, eventuele oude sudoerspermits uitfaseren en runtime-activatie; aparte ACL-grant/revoke-toestemming later. Daarna originele authenticated MCP no-op, negatieve toegang en host-ACL, audit/ACK, denied/replay, onderbreking/restart, exacte rollback en onveranderde protected guests/NNP. #520 blijft OPEN tot volledig fysieke acceptatie volgens [canonieke opdracht](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7044318943).

## 2026-11-20 — #866 M6 multi-peer bron 0.1.187 MERGED; fysieke migratie 2/6

**VOLTOOID in bron:** [PR #1037](https://github.com/Blacksp1d3r/runner-mcp/pull/1037), main `277f7cfdcea3e31477c9350f15b0c357f2304283`, versie 0.1.187, zeven exacte PR-head CI-checks PASS. De bestaande pure mixed-status en reconcilevoorstelfuncties kunnen vooraf expliciet, uniek en actief geattesteerde systemd-peers onderscheiden van ongekwalificeerde extra units. Ingebouwde autorisatie blijft FALSE; bestaande eenrols- en negatieve regressies behouden. **Niet geïnstalleerd op fysieke eigenaar.** Live: 2 user-systemd-rollen en 4 cronrollen. Nog OPEN: tunnel-healthcontract voor topology-heartbeat, huidige vierrollenprestate/rolgebonden restore, Q7/A7-coördinatie en Agent Bus in-flight claim/lease/outbox gate, functionele nieuwe ACK en echte reboot-/rollbackkwalificatie. Geen gewone autostart reconcile/install/remove in mixed mode. [#866](https://github.com/Blacksp1d3r/runner-mcp/issues/866#issuecomment-7043920738).

## 2026-11-20 — #866 M5 tweede fysieke cron→systemd-rol VOLTOOID (2/6)

**Operationeel bewijs:** de bestaande `completion-watcher` is door de originele eigenaar exclusief van cron naar de user-systemd-unit verplaatst: eigenaar-preflight PASS, alleen deze cronregel verwijderd, nieuwe MainPID met overgenomen cron-flock actief, boot-enabled, bestaande systemd-`github-watcher` ongemoeid en 265 bestaande notifier-deliveryrecords behouden. Onafhankelijke, uitsluitend read-only hostreadback ziet precies één proces in ieder van beide user-systemd-rolcgroups. Het **huidige vijfrollen-cronprestate**-herstelbewijs is behouden; de oudere zesrollencrontab mag niet als M5-rollback worden gebruikt. Na M5: systemd `github-watcher` + `completion-watcher` (2), cron `server`, `topology-heartbeat`, `agent-bus-worker`, `fabric-agent-qualification` (4). **Niet getest:** nieuwe notificatie-ACK, host-reboot, daadwerkelijke rollback. `topology-heartbeat` heeft nog geen geldig bewijs wegens ontbrekende tunnel-healthbinding. De Fabric-workerprocessen moeten als `runner-fabric agent-bus-run` en `runner-fabric agent-serve-qualification` worden geobserveerd (beide één proces bevestigd; oude argv-zoeker gaf vals 0). Volgende rol alleen na eigen functionele baselinemeting en afstemming met actieve eigenaars; geen generieke autostart-reconcile in gemengde toestand. [Operationele receipt #866](https://github.com/Blacksp1d3r/runner-mcp/issues/866#issuecomment-7031767899).

## 2026-11-20 — #520 exact admission subreason on existing MCP transport (0.1.186 SOURCE ONLY)

Owner-qualified original `AF-SVC-0003` runs 0.1.185 and recorded one authenticated `incus_qualification_acl_revoke` result `unavailable`, with the existing journal `stage=admission`; independent same-owner installed Python checks for all root-owned directory/helper stat conditions returned PASS. The latest repeated operator result is the **same** owner-user preflight and is not evidence of a new server or process-thread probe. No call success, privilege transition, ACK or VM action is claimed.

This candidate changes only the already-installed `incus_acl_cleanup_transport.py` gate: preserve the original fixed `sudo` argv and fail-closed public response; on admission denial log the first *bounded enumerated condition* privately (`caller_root`, one of four fixed directory-type/owner/writeability/inaccessibility classes, or helper file mode/type/link/inaccessibility). No raw stat values, paths, credentials, error messages or new root path. Regression tests cover conditions and that denied calls never invoke sudo. Version metadata aligned for 0.1.186; source-only PR, **not installed on original host**.

**Next useful action:** finish all exact-head official CI and merge only if green, then reuse the existing original-owner inactive installer and same-unit rollback procedure; obtain at most one bounded authenticated MCP result and its scoped journal subreason, not the prior repeated independent owner-user stat checklist. If status stays `unavailable` with an unchanged original NNP=1 process, handle only the pinpointed root cause or leave #520 open. The separately approved host ACL-helper and original 0.1.185 continue untouched.

## 2026-11-20 — eigenaar: eerst updates opleveren; bijkomende verharding UITGESTELD

**Huidige prioriteit:** afgeronde Runner-MCP-bronupdates gecontroleerd in de bestaande release-/installatieketen klaarzetten en handmatig activeren op de werkelijk gebonden doelservice, met bestaande rollback. De bestaande 0.1.185-revisie en eventuele toekomstige versies moeten onafhankelijk worden gestaged; een groene GitHub-CI is geen bewijs van live installatie. Geen nieuwe security-workstream, tweede uitvoeringskanaal, relay, updater, tunnel, managementsysteem of onbeperkte roottool bouwen. Automatische updates blijven afzonderlijk A7-eigendom.

**Uitgestelde beveiligings-/technische schuld (#520):** de originele 0.1.184-server heeft zijn oorspronkelijke `NoNewPrivileges=true` terug (owner-readback, nieuw PID, poort/ACL behouden). De vaste remote Incus-ACL-helper blijft via MCP `unavailable`; de exact vastgepinde helper werkt alleen apart in de bestaande toegelaten operatorroute. Aanvullende foutanalyse, privilege-architectuur en hardening **niet** als extra gate voor ongerelateerde normale versie-updates gebruiken; houd de nog niet werkende specifieke tool begrensd `unavailable`, claim geen remote succes. Pas hernemen na expliciete prioritering. [Operatorreceipt](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7022774903).

**Operator-updatevolgorde:** hergebruik canonieke AIfordable-topology, reële originele host/proces/exe/venv/revisie/poort, reeds bestaande oude release/rollback; stage de volgende CI-groene release **inactief** in de bestaande owner-private candidate root, verifieer kandidaat en ongewijzigde service. Schakel daarna alleen diezelfde bestaande service handmatig om met readback en herstelmogelijkheid. Geen unverified target-autocutover.

## 2026-11-19 — #520 original LAB OS isolation restored, managed MCP call still unavailable

- **Physical original-owner receipt:** original Runner-MCP 0.1.184 service was restored from experimental `NoNewPrivileges=no` to the original `NoNewPrivileges=true` after two authenticated original-client `incus_qualification_acl_revoke` attempts returned audited `unavailable`. The second attempt also failed with NNP=0; neither is execution/ACK proof. The one temporary service drop-in alone was removed and same original user-systemd unit restarted: `SECURITY_ROLLBACK_PREFLIGHT=PASS`, `SECURITY_ROLLBACK=PASS`, `NNP_RESTORED=1`, `RELEASE_0184_UNCHANGED=PASS`, `SERVICE_AND_PORT=PASS`, `ACL_UNCHANGED=PASS`, `OWNER_ACCESS_DENIED=PASS`. Exact fixed sudoers rule and original root-only helper remain installed; no new ACL grant, Incus or worker action. [#520 owner receipt](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7022774903).
- **Source/runtime boundary:** the original static user-systemd unit sets `NoNewPrivileges=true`, while the existing managed tool invokes an exact `sudo -n` command directly from inside that same process. NNP blocks setuid privilege gain. A temporary whole-service NNP=0 override did not restore the capability; no contemporaneous accepted sudo journal entry was observed for either failed MCP call. The `lstat(/proc/PID/root)` error was in a one-shot diagnostic; direct `/` preflight passed. Do not repeat the original 0.1.184 cutover, helper install, RF999 lifecycle, or MCP calls without a new bounded plan. Keep #520 OPEN.
- **Next:** qualify the original unit's effective process sandbox and the existing first-party privileged owner/actuator boundary without creating another daemon, relay, tunnel or auth system. Retain whole-service NNP=1; no general privilege waiver. Distinguish completed manual helper no-op from the still-unavailable managed MCP result. No production activation/ACK is attested.
## 2026-11-19 — #520 manual live LAB 0.1.184 cutover PASS; bounded managed-root-helper acceptance open

Original LAB service asset `AF-SVC-0003` is **LIVE on Runner-MCP 0.1.184** following separately staged exact source `0c252eb8202f35c70d51aba155fb959d33c5b10b`, unchanged service/listener identity, changed real PID, preserved old 0.1.38 candidate and byte-identical rollback drop-in copy. Same-unit operator cutover and stage PASS; independent rollback rehearsal and signed in-memory source attestation **not claimed**. [#520 operator proof](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7017588782). **Next only:** independently install/read back one exact OS sudo privilege permit for existing pinned root-only revoke helper (no generic shell), authenticated original-client parameterless MCP no-op and independent denied socket/ACL result. Keep #520 OPEN; do not repeat install/cutover, prior RF999 guest lifecycle or root-helper installer; A7, Q7, Agent Bus and six protected instances unchanged.

## 2026-11-19 — #520 root-helper fysiek geïnstalleerd; beperkte MCP-bronroute 0.1.184 gemerged

Exact originele LAB-operatoruitvoer bewijst root-only helper + privébinding INSTALLED, correcte no-op bij reeds ingetrokken tijdelijke Incus-ACL, gewone socketrechten en negatieve service-accounttoegang, met ongewijzigde actieve MCP-dienst. [#520](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7015845039). [PR #1027](https://github.com/Blacksp1d3r/runner-mcp/pull/1027) voor bronversie `0.1.184` MERGED, official CI 5.016 tests/Ruff, 108-toolcatalogus, Clean Ubuntu en attributie PASS. Eén vaste geauthenticeerde revoke-only MCP-actie gebruikt uitsluitend exacte `sudo -n`-helperargv; ongekwalificeerde OS-toelating blijft fail-closed. **Nog geen live beheerde uitvoering:** originele draaiende service niet bijgewerkt, exacte OS-opdrachttoestemming niet geïnstalleerd/geattesteerd, werkelijke revoke onder actieve grant en herstartrollback niet aangetoond. Vervolg onder bestaande originele A7-service-owner: actuele host/proces/venv/rollback, exact bron-updatepad en *één* vaste OS-bevoegdheidsregel kwalificeren; daarna eigen oorspronkelijke MCP-client readback. Nooit nieuwe relay/tunnel/auth/controller of nieuwe RF999-VM-ronde.

## 2026-11-19 — #520 ACL-helper 0.1.183 broncorrectie gemerged; rootinstallatie nog open

Na de geslaagde `0.1.182`-bronfase is de concrete ordergevoelige ACL-eindcontrole hersteld via [PR #1025](https://github.com/Blacksp1d3r/runner-mcp/pull/1025), MERGED `b8a87c5fb896fb986c6c75e657cfdc646ec7b949`, `0.1.183`; officiële validatie/Clean Ubuntu/attributie SUCCESS. De helper accepteert alleen exact dezelfde drie basisrechten ongeacht tekstvolgorde, extra ACL-vermeldingen en maskers blijven STOP. Laatste originele LAB-readback heeft exact basisrechten, geen extra grant of masker, gebruiker kan niet schrijven. **Fysieke root-codeinstallatie, privébinding, beheerintegratie en onafhankelijke rollbacktest blijven OPEN #520;** GitHub-code is geen actieve servercode. Geen nieuwe VM-, Q7-/A7- of serviceupdate; geen tweede beheer- of authenticatiesysteem.

## 2026-11-18 — Eigenaarsbesluit: A7 eerst via bestaande SSH/PowerShell, geïntegreerde geregistreerde-login-interface LATER

**NIEUWE BESLISSING — primeert op eventuele oudere, te strikte tekst in deze roadmap en #1005:**

- **A7 automatisch updaten heeft voorrang.** De nog niet beschikbare geïntegreerde Runner-MCP-login/terminalinterface is **geen blocker**. Het is uitdrukkelijk toegestaan om de reeds bestaande **geautoriseerde SSH- en PowerShell-beheersessies** te gebruiken voor voorbereiding, beveiligde inbedrijfstelling en gecontroleerde handmatige updates op de juiste bestaande hosts.
- **Niet zonder de eigenaar SSH of PowerShell voor updates uitsluiten.** Voordat een agent, wijziging of beleidsaanpassing de bestaande SSH-/PowerShell-updatewerkwijze verbiedt, standaard blokkeert of afschaft, **eerst de eigenaar vragen en diens expliciete toestemming krijgen**. Dit is **geen verplichting om vóór ieder afzonderlijk normaal commando opnieuw toestemming te vragen**.
- **Geen versoepeling van werkelijk vereiste veiligheidscontroles:** actuele doelhost/VM, service-eigenaar/UID, PID/poort, werkelijk geïmporteerde code, bestaande bevoegdheid, vast herstelpunt en rollback controleren vóór hostwijzigingen. Geen alternatieve SSH/sudo-bevoegdheid gebruiken om een eerder expliciet geweigerde handeling te omzeilen. Geen nieuwe credentials of login zonder afzonderlijke bevoegdheid; originele geregistreerde host (`AF-HOST-0001`), A7-testgast-watchdog en andere live installaties behouden hun geldende bescherming. Voor hoogrisico-/productieacties blijft de bestaande afzonderlijke operationele goedkeuring vereist.
- **Later / roadmap #1005:** dezelfde verbindingen via de **bestaande Runner-MCP/Fabric-beheerarchitectuur** beschikbaar maken in een beheerde interface met geregistreerde login, sterke machine-/gebruikersidentiteit, afgebakende bevoegdheden per project/server/handeling, sessieherverbinding en audit. Linux via SSH, Windows via SSH/PowerShell en later passende native adapters voor andere OS'en. Geen tweede relay, updater, tunnel, controller of authenticator. Die interface is niet vereist om A7 nu af te werken.
- **A7 vervolgstap:** hergebruik bestaande project-`#943` en Runner-MCP `#341`; ga verder vanuit de huidige geverifieerde bron-/CI-status, zonder geslaagde tests opnieuw te doen. Voor het werkelijke A6 Black-journalrecord en elke live activatie blijft een echte beveiligde geauthenticeerde eigenaarsbinding/uitvoer en onafhankelijke result/ACK vereist. Dit beleidsbesluit zelf start geen SSH-sessie, geen release en geen update.

Canonieke verwijzingen: [Runner-MCP #1005](https://github.com/Blacksp1d3r/runner-mcp/issues/1005), [Runner-MCP #341](https://github.com/Blacksp1d3r/runner-mcp/issues/341), [Runner-Fabric #943](https://github.com/Blacksp1d3r/Runner-Fabric/issues/943) en de bestaande A7-draft PR #2283.

---

## 2026-11-19 — #520 afgeronde bronfase root-only ACL-herstel; geïnstalleerde activering later

[PR #1023](https://github.com/Blacksp1d3r/runner-mcp/pull/1023) is als Runner-MCP `0.1.182` gemerged (`65f9dd9ced24c334e9ada06c830447862af0812a`) met officiële volledige validatie (4.990 tests/Ruff/disposable Linux/demo/wheel), Clean Ubuntu en attributie **PASS**. De first-party standalone helper trekt enkel de vertrouwde tijdelijke Incus-socket-ACL of een exact toegelaten achtergebleven masker in; hij gebruikt geen service-venv-code als root, heeft geen vrije argumenten, geen generieke sudo/MCP-actie en vereist een onafhankelijke root-owned bronhash + private hostbinding. **Bron/CI voltooid, LIVE/helperinstallatie NIET UITGEVOERD; #520 open.** Volgende stap is de bestaande werkelijke server- en beheerdersbinding, root-custody/rollback en uitsluitend begrensde runtime-integratie kwalificeren vóór ooit privileges te activeren. De eerdere RF999-LAB-cyclus en ACL-restauratie blijven bestaande geldige bewijzen, geen herhaling. Geen tweede autorisatielaag, controller, tunnel, updater of topologie.

**#866 actuele P2-roadmap — 2026-11-19:** M1 bron en M2 disposable Linux-kwalificatie zijn **VOLTOOID** in [PR #1003](https://github.com/Blacksp1d3r/runner-mcp/pull/1003), gemerged als unieke source-versie `0.1.181` op `main aca5ba6059320da3c9dc5f96cca465b14eb232b7`. De officiële postmerge [validation #44395827050](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/44395827050) is SUCCESS. **Geen nieuwe #1003-bronfase of versiereservering nodig.** Fysieke M3–M6 blijven **WAIT/NIET GETEST**: onder bestaande #669-service-owner eerst de werkelijke originele crontab (inclusief vreemde regels) en vorige geladen wheel/launcher met onafhankelijke herstel-readback kwalificeren; daarna huidige host-/proces-/scheduler-writerbinding, externe cronconsumenten en echte taakreceipt plus duurzame ACK. Hergebruik bestaande Fabric A7 whole-crontab- en zesrollen-herstelcontracten alleen binnen hun eigen bevoegdheid; deze zijn **SOURCE ONLY** en bewijzen geen geïnstalleerde originele restorer. Eén rol-canary pas na alle onafhankelijke poorten. [#866](https://github.com/Blacksp1d3r/runner-mcp/issues/866), [#669](https://github.com/Blacksp1d3r/runner-mcp/issues/669). A7, originele cron/systemd en productie onveranderd.

## 2026-11-14 — #866 M3: onderbroken disable hervatten + strikt managed-cronblock (DRAFT, uitsluitend geïsoleerd)

**Testcode en bronwijzigingen op bestaande [draft PR #1003](https://github.com/Blacksp1d3r/runner-mcp/pull/1003), NIET op de originele server.** De read-only `assess_single_peer_migration_checkpoint` en `assess_single_peer_mixed_backend_status` herkennen nu aanvullend `peer_disabled_idle`: 5 originele cronrollen behouden, gepinde systemd-unit nog aanwezig maar **disabled/inactive**, MainPID=0, lock vrij, geen nieuwe ACK. Het zuivere `propose_single_peer_reconciliation` retourneert dan `REMOVE_EXACT_DISABLED_PEER_THEN_RECHECK`, altijd met `action_authorized=False`. Bij ontbrekend unitbestand, andere cronbytes, verkeerde status, PID, lock of ACK → STOP. De mixed-status parser eist exact `MAILTO=""` gevolgd door uitsluitend herkenbare cron-run-rolregels en weigert een extra PATH/SHELL/MAILTO/comment/andere schedule binnen het managed block, zelfs als een vervalste preview en waarneming onderling gelijk zijn.

**Echte disposable Linux test:** het bestaande GitHub-hosted/nonroot script onderbreekt de éénrolstest na `systemctl --user disable --now`, vóór unit-unlink. Een nieuw Python-proces kwalificeert bron, crontab, eigenaar/inode, disabled systemd-status, PID, lock en het eerder opgeslagen rollback-SHA opnieuw, verwijdert alleen het eigen test-unitbestand, herlaadt de user manager en herstelt exact de volledige 6rollen-plus-vreemde crontab. Bewezen op vorige CI-run: `M3_DISPOSABLE_INTERRUPTED_AFTER_DISABLE_CHECKPOINT=PASS` en `M3_DISPOSABLE_INTERRUPTED_DISABLE_RESUME_AND_EXACT_CRON_ROLLBACK=PASS`. Extra negatieve test na onderbreking: gewijzigde vreemde cronregel moet STOP zonder unit/cron-mutatie. Nieuwe bron-/unit- en fail-close-regressietests zijn op dezelfde PR-branch toegevoegd. **Exacte nieuwste CI staat apart te kwalificeren; niet vooruitlopen op resultaat.**

**GEEN productiebevoegdheid:** de test-only actuator blijft beperkt tot de disposable GitHub-hosted testomgeving. Generieke `autostart install/remove/reconcile` en A7 worden niet gewijzigd; géén merge/deploy/cron/unit/credential/Agent Bus/SQL-/updatewijziging op fysieke `AF-HOST-0001`. Originele hostidentiteit, actief wheel/proces, A7-callgraph, onafhankelijk werkresultaat+duurzame ACK en fysiek reboot/offlineherstel blijven WAIT.

---
## 2026-11-14 — #866 M3 geïsoleerde rolgebonden hersteluitvoering, draft 0.1.175 (GEEN originele omschakeling)

**VOLTOOID: bron- en geïsoleerd uitvoeringsbewijs; NIET GEMERGED of op het origineel geïnstalleerd.** De bestaande [draft PR #1003](https://github.com/Blacksp1d3r/runner-mcp/pull/1003) bevat kandidaat 0.1.175 op branch `feat/866-mixed-role-readonly-contract-20261114`, geteste code-head `4d10d538a92a8327b4f9b1409e822e258487f4cf`. De bestaande `SinglePeerSystemdMigrationPreview`, `assess_single_peer_migration_checkpoint` en `assess_single_peer_mixed_backend_status` controleren een exacte zesrollenbron met vijf cronrollen plus één systemd-peer. `propose_single_peer_reconciliation` blijft **zuiver read-only**: alle voorstellen hebben `action_authorized=False`; algemene `autostart install/reconcile/remove` blijft mixed-mode blokkeren.

**Nieuwe ECHTE uitvoeringsproef, UITSLUITEND op GitHub-hosted disposable Linux:** de bestaande `scripts/qualify_systemd_user_lifecycle_ci.sh` voegt nu een streng afgebakende `recover_failed_peer`-testroute toe. Deze weigert alles buiten `GITHUB_ACTIONS=true`, `RUNNER_ENVIRONMENT=github-hosted`, non-root, RUNNER_TEMP en de exacte test-owned user-unit; controleert volle crontab, vastgelegde bron-unitbytes, owner/inode, MainPID, lock en synthetische ACK vóór wijzigingen. Na opzettelijke uitvoerfout: exact één `systemctl --user disable --now`, bewijs dat de PID/lock weg is, alleen het gepinde unitbestand verwijderen, `daemon-reload`, vervolgens de volledige oorspronkelijke cronbytes via `crontab -` herstellen met exacte readback. **Een gezonde worker** en **tussentijdse wijziging van een vreemde cronregel** worden vóór enige herstelmutatie geweigerd. Geen dubbele uitvoering of verlies van andere vijf rollen in de wegwerpproef. CI-marker `M3_DISPOSABLE_BOUNDED_SINGLE_ROLE_EXECUTOR_EXACT_ROLLBACK=PASS` en `M3_DISPOSABLE_BOUNDED_EXECUTOR_FOREIGN_CRON_DRIFT_DENIED=PASS` op exacte test-head; Ruff en 4.838 pytest, echte disposable systemd, clean Ubuntu en commit-attributie PASS. De vijfminutendemo werd op het registratiemoment nog afgerond.

**Failure Museum no-repeat:** een eerdere testharnasvariant probeerde bij een opzettelijk kapotte executable een nieuwe preview te renderen en werd terecht geblokkeerd door de bestaande `_validate_executable`. De test hergebruikt nu de vóóraf gepinde bron-/rollbackbytes; de productierenderer is NIET versoepeld. De extra nieuwe uitvoeringsroute is **uitsluitend CI-testcode, geen productie-API of algemene actuator**. De fysieke originele `AF-HOST-0001`, alle cron-/systemd-user services, A7/credentials, Agent Bus, SQL-relay en automatische updates bleven ongemoeid. Echt M3/M4/M5/M6 blijft WAIT op originele hostidentiteit, geïmporteerde wheel/PID/startticks/poort, externe A7-callgraph, eigenaar-/monitorcontract, onafhankelijke duurzame functie+ACK en boot-/offline-herstelproef; bron- of CI-PASS is daarvoor geen vergunning.

---
## 2026-11-14 — #866 v0.1.174: bronauthentieke zesrollen-cron ↔ systemd-fases ↔ exact rollback op echte disposable Linux PASS

**VOLTOOID bron/M2 + voorbereidende M3; NIET originele M3-activering:** [PR #1000](https://github.com/Blacksp1d3r/runner-mcp/pull/1000), exact geverifieerde head `664e014cda839aeb00358b9a99c59745fb7ace8b`, is na drie officiële terminal-SUCCESS workflows **MERGED** als `main 2686f2ebc6f0d8e999b410cf35a04a1da6b46df6`; versie **0.1.174 uitsluitend GitHub-bron**, niet de fysiek geïnstalleerde versie. Officiële [validation 43586169404](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43586169404), [Clean Ubuntu 43586169460](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43586169460) en [attribution 43586169471](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43586169471) alle SUCCESS, inclusief **4.812 pytest**, Ruff, echte disposable nonroot `systemd --user`, schone installatie, vijfminutendemo en release-artifact.

**Gevonden en herstelde fout in v0.1.173:** een ‘consistent’ in-memory migratievoorstel kon ten onrechte een andere cronrol verwijderen of een externe cronregel veranderen, als de aanroeper dezelfde foutieve kandidaat als waarneming opgaf. De nieuwe pure `_exact_single_role_cron_delta` herleidt opnieuw dat exact één juiste managed `cron-run`-regel binnen het ene beheerde blok verdwijnt, **alle andere bytes identiek** blijven en executable plus config-dir van de geselecteerde cronrol exact overeenkomen met de gegenereerde systemd-`ExecStart`. Negatieve tests met aangepaste vreemde regel, andere verwijderde rol en extra regel geven fail-closed. Dit was een bron-/testbevinding, geen geconstateerde fysieke productie-uitval. Zie bestaande Failure Museum onder `docs/failure_museum/RMCP_866_CANDIDATE_DELTA_NOT_VERIFIED_20261114.md`.

**Nieuwe echte geïntegreerde CI-proef:** `render_cron_block` genereert exact zes brongebonden cronrollen plus een vreemde regel en schrijft die op een geïsoleerde GitHub-host in een echte gebruikerscrontab. `plan_single_peer_systemd_migration` en `assess_single_peer_migration_checkpoint` doorlopen alle zes fases tegen werkelijk `crontab -l`, de bron-gerenderde enabled unit, `systemctl --user`-status, werkelijke MainPID, geërfde `flock` en **synthetisch test-taakrecord**. Slechts één watcher wordt uitgesloten; na gecontroleerd stoppen en wissen van zijn testunit komt precies de volledige oorspronkelijke zes+vreemde crontab terug. Letterlijk `M2_DISPOSABLE_SOURCE_RENDERED_SIX_ROLE_PHASE_CHECKPOINT_ROUNDTRIP=PASS`, naast acht eerdere M2 PASS-markers. Dit is géén echt Fabric-ACK, productie-executor of fysiek rebootbewijs.

**M3–M6 fysiek GEBLOKKEERD / NIET GETEST:** geen enkele oorspronkelijke cronregel, managed unit, proces, A6/A7, Agent Bus, relay of automatische update gewijzigd. Eerst echte `github-runner` owner/UID, draaiende wheel/imported source, PID/startticks/kinderen/poort, volledige originele cronbytes, actieve cronreconciler en externe cron-afhankelijke monitors, A7-/offline-/reboot-rollback en **duurzaam echt werkresultaat+ACK** onafhankelijk kwalificeren. De zes oorspronkelijke cronrollen blijven actieve eigenaar. Het aflopen van M2-validatie maakt een fysieke omschakeling niet automatisch toegestaan.

---
## 2026-11-14 — #866 v0.1.173: alleen-lezen M3-fasecontrole weigert volledige cron-/unit-/procesdrift (CI PASS)

**VOLTOOID bron en CI, NIET fysieke M3-migratie:** [PR #998](https://github.com/Blacksp1d3r/runner-mcp/pull/998), exact gevalideerde head `786e7c1f2fa412008927f8a67b0baaac8c7386c2`, is **MERGED** als `main ede99e271983168d1f411ca31348b22d79c2f686`. Versie **0.1.173** uitsluitend bron. Officiële [Runner MCP validation 43584760593](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43584760593), [Clean Ubuntu 43584760565](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43584760565) en [commit attribution 43584760587](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43584760587) **alle terminal SUCCESS**, inclusief Ruff, **4.812 pytest**, echte disposable nonroot Linux `systemd --user`, vijfminutendemo en release-artifact. Eerste Ruff-fout uitsluitend twee tests-importformatregels hersteld op dezelfde PR-branch; nieuwe exacte PR-head volledig groen.

**Nieuw broncontract op reeds bestaande `plan_single_peer_systemd_migration`:** het zuiver in-memory voorstel bindt nu óók de exacte herstartbestendige `boot_unit_contents` aan de statische cron-`flock`-kandidaat; er wordt nog steeds geen managed-unit geschreven. `assess_single_peer_migration_checkpoint` beoordeelt **zes** afzonderlijke alleen-lezen fasen (`before_exclusion`, `ready_to_stage`, `staged_inactive`, `new_worker_ack`, `rollback_ready`, `rollback_confirmed`) tegen volledige oorspronkelijke of kandidaat-cronbytes, exacte bootunitbron/afwezigheid, enabled/active, proces-PID, lock- en nieuw functioneel ACK-signaal. Volledige cron-drifts (ook niet-beheerde regels), gewijzigde unitbytes, typefouten, status- of PID-afwijking, ontbrekende lock/ACK, en onbetrouwbaar gemuteerde preview geven fail-closed. Iedere uitslag — zelfs `consistent=True` — houdt `next_action_authorized=False`. Het zijn **door de aanroeper geleverde observaties**, dus geen echte host-/bron-/ACK-attestatie of toestemming voor uitvoering; geen systemctl, crontab of procesaanroep in deze functie.

**M3–M6 GEBLOKKEERD / NIET GETEST op het fysieke origineel:** De juiste `github-runner` owner, werkelijk geïmporteerde wheel/source en actuele proces-/poortgeneratie, originele crontabbytes, cronreconciler/externe monitorcontracten, gecoördineerde A7-/offline-/reboot-rollback en duurzaam functioneel ACK moeten fysiek en onafhankelijk worden bewezen vóór een echte rol-voor-rol switch. Geen productie-actuator/automatische rollback geïmplementeerd. De zes echte cronrollen, A6/A7, Agent Bus, relay, automatische updates, serverprocessen en managed unitmap zijn **niet gewijzigd**. De parallelle automatische-updateschat behoudt het eigenaarschap.

---

## 2026-11-14 — #866 v0.1.172: enabled peer crasht na user-manager-herstart; blijvend exact cronherstel PASS (disposable)

**VOLTOOID — bron + M2/voorbereidende M3-negatieve test, NIET originele productiemigratie.** [PR #996](https://github.com/Blacksp1d3r/runner-mcp/pull/996) exact geteste head `8ffee67d867233d55680f39f350d129dc5e36bbe` is MERGED naar `main bf4eb7be4ef4ab473ff055e31378c87303b7e08e` als source **0.1.172**. Officiële [validation 43583504538](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43583504538), [Clean Ubuntu 43583504553](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43583504553), [attribution 43583504611](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43583504611) **alle terminal SUCCESS**; Ruff, **4.795 pytest**, echte disposable Linux `systemd --user`, schone installatie, vijfminutendemo en release-artifact PASS.

**Nieuwe negatieve bewijsvariant:** de bestaande echte, `enable --now` geactiveerde en over de managerherstart heen succesvol herstartte bron-gerenderde lockende *test*-peer krijgt uitsluitend op een disposable GitHub-host een `chmod 000` van zijn nep-executable. Alleen zijn exact gemeten test-MainPID wordt beëindigd. De echte systemd `Restart=on-failure`-route levert `Result=exit-code`, `MainPID=0`, **geen vijfde werkrecord** en nog steeds exact de vijf onaangeroerde cronfixture-rollen plus vreemde regel. De test voert vervolgens `disable --now`, herstel testbinary, lock-vrijgave, verwijderen test-owned unit en `daemon-reload` uit; herstelt **exact de volledige oorspronkelijke zes+vreemde crontab**; herstart zijn user-manager een **tweede keer** en bewijst géén systemd-heractivering, géén extra uitvoer en ongewijzigde cronbytes. Exacte marker: `M2_DISPOSABLE_BOOT_PEER_CRASH_RESTART_FAIL_AND_PERSISTENT_CRON_ROLLBACK=PASS`; alle zeven bestaande markers blijven PASS.

**GEBLOKKEERD / NIET GETEST op fysiek origineel:** Het herstel wordt door de **test** aangestuurd; géén automatische productie-rollback, hostreboot, rolmigratie, duurzame werk-ACK of externe monitoracceptatie. Voor echte M3–M6 blijft gerichte verificatie nodig van originele `github-runner` service-UID, werkelijk geladen module/wheel/revisie, PID/startticks/children/poort, exacte volledige cronbytes, concurrerende supervisors/monitors, A7/offline/herstart-herstel, per-rol functionele ACK. Geen wijziging aan zes echte cronrollen, A6/A7, Agent Bus, relay of automatische updates. Niet alvast een disabled managed user-unit op het origineel plaatsen zolang cron daar reconcilet.

---

## 2026-11-14 — #866 v0.1.171: echt gegenereerde lockbehoudende boot-peer, disposable user-manager-herstart en exact cronherstel PASS

**VOLTOOID bron en echte disposable M2/voorbereidende M3-test; NIET originele productiemigratie:** [PR #994](https://github.com/Blacksp1d3r/runner-mcp/pull/994), exact geteste head `b910d506a47c4fca4c8fda797a3e9280e8bf22f8`, **MERGED** als `06ee4cb148ccb1ab03878fa70588d798ed02d331` en bronversie **0.1.171**. Officiële [validation 43582064047](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43582064047), [Clean Ubuntu 43582064027](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43582064027) en [commit attribution 43582064022](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43582064022) zijn **alle drie terminal SUCCESS**. Ruff, **4.795 pytest**, disposable non-root echte `systemd --user`, clean installer, vijfminutendemo en release-artifact PASS.

**Nieuw:** `render_boot_candidate_cron_peer_unit` is een **puur berekenende Python-functie**: zij hergebruikt byte-identiek de bestaande gevalideerde statische lockende peer (zelfde `autostart cron-run <role>`, geërfde `flock`, hardening, géén `Requires=runner-mcp.service`) en voegt enkel `[Install] WantedBy=default.target` toe. Er is **geen** nieuwe aansturingsservice, cron-write, systemctl-call of activeringsvergunning. Op de GitHub-hosted disposable Linux-testhost werden zes onschuldige `/usr/bin/true`-cronrollen + vreemde regel geplaatst, exclusief één watcher uit cron gehaald, die daadwerkelijk gerenderde kandidaat enabled en gestart, PID+werkrecord en enable-link bewezen, daarna **alleen de wegwerp-host haar user-manager** herstart en een nieuw manager-PID, worker-PID en volgend record bevestigd. Daarna nieuwe unit `disable --now`, vrijgave gedeelde lock, verwijderen test-unit, `daemon-reload` en **exact alle zes+vreemde cronregels** teruggeplaatst. Letterlijke marker `M2_DISPOSABLE_BOOTABLE_LOCKED_PEER_USER_MANAGER_RESTART_AND_ROLLBACK=PASS`; de zes eerdere M2-markers zijn eveneens PASS.

**GEBLOKKEERD / NIET GETEST:** Dit is echte *user-manager*-restart, **geen fysieke hostreboot**, geen productie-rollbacktransactie en geen oorspronkelijke M3–M6-activering. Echte `github-runner`-host/UID/actief imported wheel+procesgeneratie+poort, volledige crontabbytes, actieve cron-/systemd-/andere monitorconsumenten, A7/offline recovery, duurzame functie-/resultaat-ACK en exclusieve operatorcutover vereisen apart geldig live-bewijs. Geen systeemunit of zelfs disabled managed peer stagen op de originele unitlocatie zolang cron daar draait. **Geen wijziging aan de zes echte cronrollen, oorspronkelijke host, A6/A7, Agent Bus, relay, Fleet-updateketen of automatische updates.**

---

## 2026-11-14 — #866 v0.1.170: mislukte systemd ExecStart met exact zesrollen-cronherstel op disposable Linux PASS

**VOLTOOID bron/M2-negatieve test; géén originele M3-activatie:** [PR #992](https://github.com/Blacksp1d3r/runner-mcp/pull/992) is na exacte PR-head `8a3563950599967d461a4530628a2b411241c50c` en drie officiële terminal-SUCCESS workflows [validation 43580599925](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43580599925), [Clean Ubuntu 43580599941](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43580599941), [attribution 43580599936](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43580599936) **MERGED** als `main 5505343a4cf9ae9a33a6598e89d3e234075e9577`, source-versie **0.1.170**. CI had Ruff PASS, **4.794 pytest PASS**, een echte disposable nonroot `systemd --user`-unit, schone Ubuntu, vijfminutendemo en release-artifact PASS. Geen uitrol of productiehostmutatie.

**Nieuw onafhankelijk negatievepadbewijs op bestaande disposable-testhost:** de bestaande zes onschuldige `/usr/bin/true`-cronrollen inclusief één vreemde cronregel worden exact geplaatst, alleen de gesimuleerde `github-watcher` wordt uit crontab gehaald. De reeds daadwerkelijk door `render_inactive_cron_server_peer_unit` berekende static systemd-unit wordt uitsluitend met een `chmod 000` van de test-only nep-executable onuitvoerbaar gemaakt. Na `systemctl --user start` moet de werkelijke manager `Result=exit-code`, `MainPID=0` en geen extra taakrecord tonen. De test stopt de mislukte unit, verwijdert het test-owned unitbestand, herlaadt de user-manager, herstelt de nep-executable en exact **zes plus vreemde** oorspronkelijke cronregels; controle op behoud van vijf niet-geselecteerde rollen, byte-identiteit en cleanup is PASS. Letterlijke marker: `M2_DISPOSABLE_FAILED_EXEC_START_EXACT_CRON_ROLLBACK=PASS`. Alle vijf voorgaande M2-markerproeven blijven PASS. Deze restore wordt door de **test** georkestreerd; er bestaat nog geen productie-autotransactie.

**OPEN/GEBLOKKEERD:** M3–M6 echte fysieke `github-runner`-migratie: actuele host/service-UID, echt draaiende wheel/imported modules, rol-PID/startticks/children, poort, exact originele cronbytes, cron-/user-unitconflict, externe monitorconsumenten, functioneel resultaat+duurzame ACK en originele A7-/offline reboot-rollback. Staging van een zelfs inactieve managed unit op het origineel kan cron-reconcile blokkeren; geen enkele oorspronkelijke cronregel, A6/A7, Agent Bus, relay of automatische update gewijzigd. De onafhankelijke automatische-updateschat blijft eigenaar van die keten.

---

## 2026-11-14 — #866 v0.1.169 geïntegreerde zesrollen-cron + echt gegenereerde systemd-peer: disposable PASS

**VOLTOOID op bestaande GitHub-hosted disposable Linux; geen productiecutover:** [PR #990](https://github.com/Blacksp1d3r/runner-mcp/pull/990) met exact gevalideerde head `8910d3716fc277badda05bc48ef513eb9c1c55d6` is **MERGED** op `main 120b28e0b068d8230bf5a31e662f1ec805e54949`. Officiële [Runner MCP validation 43579198174](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43579198174), [Clean Ubuntu installer proof 43579198173](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43579198173) en [commit attribution 43579198238](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43579198238) **terminal SUCCESS**; Ruff, **4.794 pytest**, echte `systemd --user`, vijfminutendemo, schone installatie en release-artifact PASS. Versie 0.1.169 is uitsluitend GitHub-bron en testartifact, **niet** originele hostruntime.

**Nieuwe gezamenlijke M2-acceptatieproef:** De bestaande `scripts/qualify_systemd_user_lifecycle_ci.sh` gebruikt één non-root GitHub-hosted Linux-testuser met vooraf lege crontab, uitsluitend zes onschuldige `/usr/bin/true`-fixture-rollen en één vreemde regel. Met alle zes regels in de werkelijk geïnstalleerde testcrontab bezit een nep-watcher de echte `cron_autostart.run_cron_component`-lock via overgeërfde `flock/execv`. `systemctl --user start` van de daadwerkelijk door `render_inactive_cron_server_peer_unit` gegenereerde static-unit maakt bij die lock **geen tweede PID/werkrecord** en blijft `inactive`; een succesvol startcommando geldt niet als ACK. Daarna verdwijnt alleen die ene testcronregel: vijf rollen en de vreemde regel blijven exact. De oude worker wordt gedraind, dezelfde static-unit start met één nieuwe `MainPID` en bewijsrecord. Bij mislukte functionele toelating stopt de test de nieuwe rol, verifieert vrije lock, verwijdert het test-owned unitbestand en herlaadt systemd **vóór** exact herstel van de originele zes cronregels plus vreemde regel. Geen extra unit, cronregel of werkproces op de oorspronkelijke server. Letterlijke CI-marker: `M2_DISPOSABLE_SIX_ROLE_RENDERED_PEER_EXCLUSIVE_SWITCH_AND_ROLLBACK=PASS`.

**Fysieke M3–M6 nog OPEN/WAIT:** Echt `github-runner`-/`gha-runner`-UID/role-to-source/wheel/PID/child/poort/generatiebewijs, origineel volledige cronbytes, gedeelde lock/uitsluitingsclaim, managerconflicten, onafhankelijke originele A7/herstart-/offline rollback en echte functionele result+duurzame ACK blijven per rol te kwalificeren. De oorspronkelijke zes cronrollen en A6/A7/Agent Bus/relay/automatische updates zijn bij deze bron-/CI-test **niet aangeraakt**. Zet geen zelfs inactieve managed-unit op de originele user-unitmap en gebruik geen full-set `autostart install/remove/reconcile` voor één rol. De bestaande automatische-updateschat blijft zelfstandig eigenaar van die keten.

---

## 2026-11-14 — #866 ECHT gegenereerde systemd-peer vs overerfde cron-flock: real disposable PASS; source 0.1.168 MERGED

**VOLTOOID bron/M2 CI, niet originele productie:** [PR #988](https://github.com/Blacksp1d3r/runner-mcp/pull/988) sourcehead `e9567250576a3c6b75867ee90d8fdea305c35b4e`, officiële [validation 43577673346](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43577673346), [Clean Ubuntu 43577673291](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43577673291), [attribution 43577673286](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43577673286) **allemaal terminal SUCCESS**. De pytest-suite **4.794/4.794 PASS**, Ruff, echte disposable systemd-user, vijfminutendemo, release-artifact en schone Ubuntu PASS. **MERGED main `e51b2bfc51794dff61ddb9f4fcffdf79bbae1602`**, package/discovery/runtime 0.1.168 exact bronreadback PASS. Niet als actuele fysieke `github-runner` installatie claimen.

**Nieuwe échte source-renderer integratie op alleen bestaande disposable Linux-host:** huidige `scripts/qualify_systemd_user_lifecycle_ci.sh` gebruikt enkel GitHub-hosted, nonroot systemd PID1 met eerder bewezen pre-existing cron-denial en eigen EXIT cleanup. Onder uniek `RUNNER_TEMP` een tijdelijk bronvenv, nep-`runner-mcp` zonder geheimen/netwerk en private config; neprol dispatcht **de echte `runner_mcp.cron_autostart.run_cron_component`** en het echte `fcntl.flock`/overgeërfde `execv`. De **daadwerkelijk uit `render_inactive_cron_server_peer_unit` geproduceerde** static `runner-mcp-github-watcher.service` draait via precies datzelfde argv; geen `Requires=runner-mcp.service`, geen `[Install]`, uitsluitend op test-user-unitmap. Teststart bij bezette lock resulteert in **geen tweede rol/PID/startrecord** en eindigt `inactive`. Na beëindigen/wachten op oude test-worker, lock read-only vrij, laat dezelfde systemd-unit exact één nieuwe `MainPID` en extra startrecord zien; daarna stop, MainPID=0, lock vrij, geen enabled unit of andere crontab. Exact job-output **`M2_DISPOSABLE_REAL_RENDERED_PEER_AND_SHARED_CRON_LOCK=PASS`** plus vorige drie PASS-markers incl. zesrol-schedulerrollback. Geen nieuw servicebeheer of testhost.

**Vervolg-gates M3–M6 blijven NIET GETEST op oorspronkelijke host:** de oude echte zes cronrollen blijven ongewijzigd. Een `systemctl start` met lockconflict kan SUCCESS melden terwijl unit `inactive` wordt; service-start is NOOIT functioneel ACK. Voor fysieke rol-voor-rol-cutover eerst actuele host/UID/imported wheel/port/procesgeneratie en huidige exacte cronbytes, onafhankelijke unitfile-conflict- en externe-managercontrole, enige old worker plus children drain, exacte rollback / A7 herstel en eerste echte same-campaign result+duurzame ACK kwalificeren; geen `autostart install/remove/reconcile` full-set voor een rol, geen inactieve managed unit naar originele `~/.config/systemd/user` zolang cron reconcilet. **GEEN** fysieke productie-activatie/update/cron-delete, geen wijzigingen Agent Bus/A6/A7 en deze #866 baan blokkeert de zelfstandige automatische updates niet.

---

## 2026-11-14 — #866 zes cronrollen → vijf cron + één systemd → exact herstel REAL DISPOSABLE PASS, v0.1.167

**SOURCE/CI VOLTOOID, NIET FYSIEK ORIGINEEL:** [PR #986](https://github.com/Blacksp1d3r/runner-mcp/pull/986), exact geteste head `64b85fef834d65e0f2bba9030e89d30a8349a415`, official [validation 43576189820](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43576189820), [Clean Ubuntu 43576188742](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43576188742), [commit attribution 43576188746](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43576188746) **ALLE TERMINAL SUCCESS**. De volledige Python-testsuite (4794/4794), Ruff, releasepoort, schone Ubuntu, echte geïsoleerde systemd-user, vijfminutendemo en release-artifact opnieuw PASS. **MERGED/main `aff9ce6863d780c04b8685a66540fb9bdae4f1a3`**, bron/discovery/runtime **0.1.167** teruggelezen. Geen originele hostdeploy of unit/cron-activatie.

**Eigen bestaande testinfrastructuur uitgebreid, niet verdubbeld:** `scripts/qualify_systemd_user_lifecycle_ci.sh` draait **uitsluitend** op wegwerp-GitHub-hosted Ubuntu, eis `GITHUB_ACTIONS=true`, `RUNNER_ENVIRONMENT=github-hosted`, nonroot systemd PID1 en vooraf lege crontab. De bestaande echte `systemd --user` test-unit en EXIT cleanup worden hergebruikt. De test maakt precies zes **onschuldige /usr/bin/true** cronregels in een managed-markerblok en één vreemde cronregel, vergelijkt echt `crontab -l`; sluit uitsluitend één gesimuleerde `github-watcher` uit, leest vijf overgebleven rollen plus exact vreemde regel terug; start één bestaande niet-enabled test-owned systemd-`sleep`-unit en leest echte `MainPID>0`; stopt die unit, leest `MainPID=0`, herstelt daarna de **volledige oorspronkelijke crontab exact**, verifieert zes rollen terug en ruimt alleen tijdelijke testtoestand op. Letterlijke CI-bevestiging: **`M2_DISPOSABLE_ONE_OF_SIX_CRON_TO_SYSTEMD_AND_FULL_ROLLBACK=PASS`**, plus eerdere `M2_DISPOSABLE_CRON_TO_SYSTEMD_TO_CRON_ROUNDTRIP=PASS` en `M2_DISPOSABLE_ACTUAL_SYSTEMD_RESTART_AND_UNIT_ROLLBACK=PASS`. Dit is een echte OS-scheduler/rollbackproef met synthetic role executables, **niet** een echte zesrollen functie/ACK- of rebootacceptatie.

**Afzonderlijke grenzen M3–M6 blijven OPEN:** bron 0.1.167 niet bewezen geïnstalleerd/ingeladen op fysieke originele `github-runner`; actuele originele zes echte role process-PIDs/children en locks, exact werkelijke crontabbytes, eigenaar/private permissies, externe cron-consumenten, geen dubbelrol, A7 originele boot/revert, dezelfde updatecampagne-result+ACK, per-rol functionele activiteit en werkelijk fysieke herstartproef **NIET GETEST**. Oude fysieke :8000 en on-disk 0.1.88 baseline blijft historisch herbruikbaar, maar geen moderne imported-source-autoriteit. **Geen productiecron/systemd-cutover, geen unit op originele `~/.config/systemd/user` plaatsen (zelfs disabled managed marker blokkeert reconcile), geen volledige `autostart install/remove/reconcile` voor een enkele rol.** #866 vormt GEEN extra blokkade voor zelfstandig A7/automatische-updateswerk.

---

## 2026-11-14 — #866 v0.1.166 lockgedeelde inactieve systemd-nevenunit SOURCE MERGED; fysieke M3–M6 WAIT

**VOLTOOID SOURCE/CI; GEEN LIVE ACTIE:** [PR #984](https://github.com/Blacksp1d3r/runner-mcp/pull/984), exacte oorspronkelijke PR-head `7ce1ae8b6cb74b291d4be59172eaf8b6453269c8`, drie officiële workflows terminal **SUCCESS**: validation [43575111102](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43575111102) incl. **4794/4794 pytest**, echte Linux cross-`execv` `flock`-proeven voor 3 belangrijke rollen, Ruff, geïsoleerde bestaande echte systemd-user-cyclus, vijfminutendemo en artifact; schone Ubuntu [43575111055](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43575111055); attribution [43575111040](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43575111040). **MERGED `main eca7330b1c2a2bef77f1911a305623d5985dddba`**, pakket-/runtime-/discoveryversie **0.1.166**, daadwerkelijke bronreadback PASS. Niet werkelijk geïnstalleerd/geactiveerd op de oorspronkelijke server.

**Eén gerichte bronfix, geen tweede scheduler:** vorige `render_inactive_cron_server_peer_unit` gaf `ExecStart=<exe> --config-dir <config> <component> run`. Daardoor zou de systemd-kandidaat de oude `cron_autostart.run_cron_component`-flock omzeilen en met een nog actieve cronworker dezelfde rol uitvoeren. De bestaande **alleen-berekenende** migratiekandidaat gebruikt nu exact dezelfde `<exe> --config-dir <config> autostart cron-run <component>` als de oude cronwrapper; dezelfde owner-private `autostart-<component>.lock` wordt via `execv` aan de daadwerkelijke rol overgeërfd. De oorspronkelijke `run_cron_component`, normale systemd-user-multirole-installatie, alle zes cronregels, updateketen, Agent Bus en A7 blijven **ONVERANDERD**. Het pure `plan_single_peer_systemd_migration` verwerpt expliciet onbeschermd/direct-ExecStart, bewaart volledig rollback-crontab + SHA en retourneert `cutover_authorized=False`.

**Belangrijke limiet:** bij een bezette lock retourneert `cron-run` 0 zonder de rol te starten; deze statische unit kan dan `inactive` worden en start niet vanzelf opnieuw. Een geleverde kandidaat, afwezigheid van lock, status `active` of eerdere Linux proces-/bron-test is **GEEN** functioneel origineel rol-/proces-/client-ACK-bewijs. Exact huidige oorspronkelijke rol/child-PID, UID, actieve geïmporteerde bron/wheel, cronbytes, bewaarde echte herstelbron, exclusieve switch, poststartfunctie, A7 zesrollenrollback en dezelfde UPDATE ACK blijven onafhankelijk OPEN. De statische, managed-marker unit mag ook disabled **niet** in de live originele `~/.config/systemd/user` worden gestaged, omdat deze de bestaande cron-reconciler kan blokkeren. **Eerst disposable exclusieve één-rol omschakel- en rollbackproef; M3–M6 niet getest, geen productiebevoegdheid**. #866 is geen extra gate voor de afzonderlijke automatische updates.

---

## 2026-11-14 — #866 beperkte cron→systemd herstel-preview 0.1.165 SOURCE/CI GEMERGED, originele M3–M6 OPEN

**VOLTOOID bron / GEEN LIVE OMSCHAKELING:** [PR #982](https://github.com/Blacksp1d3r/runner-mcp/pull/982) exact geaccepteerde head `3ae16aea769fe696bb441881cc92caf1c65f16ec`; alle drie officiële workflows TERMINAL **SUCCESS**: [validation 43573158496](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43573158496) incl. 4790/4790 pytest, Ruff, echte geïsoleerde systemd-user lifecycle, schone vijfminutendemo en artifactbuild; [Clean Ubuntu 43573158445](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43573158445); [commit attribution 43573158447](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43573158447). **MERGED main `c347cec9f0e9284d362a9e74875d9a4649cf98ea`**, package/registry/runtime **0.1.165** en nieuwe bron op main exact teruggelezen. GitHub releasebron **NIET** als fysieke originele installatie claimen.

**Nieuw hergebruik in de BESTAANDE `autostart.py`:** `plan_single_peer_systemd_migration` combineert `plan_single_role_cron_exclusion` (#973, v0.1.159) en `render_inactive_cron_server_peer_unit` (#974, v0.1.160) zonder unitwrite, crontab-write, subprocess, activatie of parallelle manager. Exact read-only `AutostartMigrationPlan(PLAN_ONLY)` vereist, control/server/tunnel uitgesloten, oude volledige bytegetrouwe crontab als rollback plus SHA256 bewaard; kandidaat schrapt slechts één cronrol en bevat exact één statische nevenunit zonder `Requires=runner-mcp.service` en zonder `[Install]`. Vijf positieve nevenrolscenario's en elf fail-closed scenario's; geen nieuwe scheduler, relay, updater, registry of autoriteit. `cutover_authorized=False` ALTIJD. De kandidaat-unit is **uitsluitend geheugenbytes** en mag ook uitgeschakeld NIET in `~/.config/systemd/user` op originele host worden geplaatst: bestaande `has_managed_user_units()` en cron-reconcile zouden de andere vijf rollen kunnen hinderen.

**NIET GETEST/GEBLOKKEERD voor fysieke M0/M3–M6:** exacte actuele oorspronkelijke crontabbytes, alle zes echte rol-/proces- en PID-lockgeneraties, werkelijk geladen source/wheel/issuer, beheerde user-unit coexistentie, authentieke original-host boot-/rollbackproef en dezelfde echte updatecampagne-resultaat + duurzame ACK. Bestaande originele `github-runner` owner/poort/PID/on-disk 0.1.88 historisch PASS blijft herbruikbaar maar vervangt geen live imported-source-readback. `0.1.165` niet live geattesteerd; A7-actor/ACK en productie-update blijven onder eigen zelfstandige updatechat. **Verbod op bulk `autostart install/remove/reconcile` voor een enkele rol blijft gelden.** De onafhankelijke automatische updates worden door #866 niet geblokkeerd en zijn niet gewijzigd. Volgende gerichte M3-ontwikkeling: exclusieve één-rol schedulerhand-off met echte old-process/lock/cadence/pid-state, host-readback en bytegetrouwe rollback, eerst disposable Linux; daarna afzonderlijke fysieke toelating.

---

## Customer/on-prem update readiness counterpart

Tracking: #414. Orchestration/policy owner: Blacksp1d3r/Runner-Fabric#1063. Customer/product semantics: Blacksp1d3r/AIfordable#401.

Runner-MCP may later expose only bounded local primitives required by Fabric: read-only semantic disk/RAM/memory-pressure/swap/OOM/CPU/thermal/storage/power/network/restart/build/schema/recovery readiness; returning-node trust-generation state; exact release staging/activation/rollback only after separate authorization; and bounded failover/failback hooks only for fixed target adapters.

Runner-MCP does not choose customers, cohorts, rollout order, canaries, soak windows or failure cause. Missing/unsupported health remains explicit unknown. Insufficient RAM/storage or unsafe resource pressure blocks before mutation. No arbitrary path, shell, package manager, endpoint, service selector, raw hardware log or customer data is exposed.

## Fleet Update Track A — control-path protection

Canonical umbrella: Blacksp1d3r/Runner-Fabric#924. Reviewed design: Runner-Fabric `roadmap/FLEET_UPDATE_PLANE_BUILD_VS_BORROW.md` v2. Runner-MCP execution issue: #341. Fabric Track A: #937–#943.

Runner-MCP owns the concrete bounded execution and local safety pieces, not fleet orchestration. Near-term order:
1. reproduce the historical stale/incompatible peer failure in automated tests;
2. expose build identity and version-stamped logs;
3. propagate correlation context and support the synthetic end-to-end probe;
4. exchange/enforce protocol range plus interface/tool-schema compatibility;
5. implement CI evidence for N/N-1 first-party skew;
6. emit bounded journal evidence needed by Fabric;
7. reuse the existing staged baseline/self-update recovery machinery while adding support for a separate local commit-confirmed supervisor that can revert after activation without network/Fabric.

Important existing capability: install-time rollback already stages a baseline wheel and can restore it when installation/runtime verification fails. The missing mechanism is post-activation independent recovery: successful updates currently clear the install transaction/artifacts and restart is scheduled by Runner-MCP itself.

Economic constraint until AIfordable has revenue: **incremental software spend is EUR 0**. Use existing code and free/open-source dependencies only. No paid SaaS, commercial update manager, paid Fleet tier, Mender Enterprise or other paid runtime dependency. Hardware, connectivity and electricity are accepted owner costs; software cost remains time only until revenue supports a new explicit decision.

Status update — 2026-10-05:
- Step 1/A1 COMPLETE via #346 / `c37f60dc...`.
- Step 2/A2 ACTIVE. Initial component/version audit stamping #348 / `c73298e6...`; full aligned BuildIdentity fields on every existing audit row #355 / `98bd8ca0...`.
- A2 is not complete until installed provenance, protocol range/interface digest and cross-hop request reconstruction are proven.
- Next Runner-MCP contribution is to expose/propagate the provenance/protocol/interface facts needed by Fabric A2/A4 without broadening remote authority.

# Runner MCP roadmap

This public roadmap is intentionally infrastructure-neutral. Real deployment details belong only in private configuration.


Handoff policy: `roadmap/ROADMAP.md` is the canonical architectural roadmap; `roadmap/DEPENDENCIES.md` is the canonical cross-stream build/integration order when parallel work exists. GitHub live state wins if either document lags.

Status policy: this roadmap is the architectural source of truth for implemented and remaining phases. `handover/CURRENT_STATE.md` is chronological evidence of completed work, while GitHub CI and release records are authoritative for exact validation results such as test counts.

## Maintenance mode — alpha/MVP core complete

Runner MCP's technical alpha/MVP core is complete and the project is in maintenance mode.

Maintenance-mode rules:

- do not add speculative features merely to keep the roadmap moving;
- accept security fixes, correctness bugs, compatibility work and concrete operator needs;
- preserve the small deny-by-default transport/execution boundary rather than growing into a general remote-control platform;
- keep orchestration, scheduling, provider/API behavior, change planning, higher-level autonomy and fleet-scale control in Runner Fabric;
- deferred items in later phases are not launch blockers and should be revisited only when a real use case justifies them;
- discovery/marketing work is non-blocking and must not cause provider-specific runtime, package, auth or hosting changes.

The canonical public alpha release is v0.1.3. Live acceptance covers bounded first-party control, self-update/restart convergence and deliberate interrupted-install recovery. Remaining open issues are external/owner-controlled follow-up rather than core runtime blockers.

## Cross-cutting — end-to-end operational snapshot

Tracking: #269; cross-repo source of orchestration truth: Runner Fabric #867.

A concrete operator-correctness gap was observed on 2026-10-04: the local Runner MCP test queue could correctly report `0 queued / 0 claimed / 0 running` with all test workers available while the first-party client still reported that systems were busy. Therefore local test-queue idleness must never be presented as end-to-end idleness.

Runner MCP will expose one coarse, read-only, bounded `operational_snapshot` over the existing canonical control path:

`client -> control relay -> Agent Bus -> Runner MCP -> Runner Fabric -> worker/work-unit -> durable result -> acknowledgement`.

The snapshot must, where canonical evidence exists, distinguish queued, claimed/inflight, running, waiting-for-result, waiting-for-ack/replay and retrying work; expose oldest-pending and last-activity age; show bounded worker capacity/saturation and primary/fallback/degraded transport state; and return explicit `unknown` / `not_configured` instead of false green when a layer cannot be observed.

Runner MCP must not create a second queue, scheduler or orchestration state store. Runner Fabric remains the owner of orchestration truth; Runner MCP performs only bounded validation/projection. The tool exposes no payloads, prompts, file names, host paths, endpoints, credentials, raw logs, arbitrary queue browsing, shell, process or network authority.

Acceptance requires a synthetic and live-observable case where the local test queue is idle while upstream relay/Agent-Bus/Fabric work is pending to report the system as non-idle and attribute the correct layer; a truly idle path must converge to clear across all observable layers. One coarse snapshot call is preferred over many small status calls.

## Cross-cutting — AI fault containment with proportional security gates

Runner MCP assumes that an AI/client can misunderstand instructions, hallucinate, follow prompt
injection, call the wrong tool, or otherwise request an unsafe action. The model/client is never
the final authority.

The execution boundary must therefore preserve fast autonomous work where mistakes are contained
while applying stronger deterministic checks only as blast radius increases.

### Operating zones

- **Green / contained:** read-only inspection, safe file reads, predefined tests, bounded logs and
  other actions confined to declared project/runtime limits should remain automatic and must not
  require human approval merely because an AI requested them.
- **Controlled:** staging mutation, known managed service/release actions, migrations and equivalent
  bounded operations require deterministic policy, fresh-state validation, exact plan/target
  binding and replay/fencing protection. Human approval is required only where policy says so.
- **Protected:** production mutation, database restore/destructive recovery, credential/security
  policy changes, emergency-stop changes and equivalent high-blast-radius actions require
  independent operator authority and are not enabled merely by client or agent text.

### Security invariants

- AI/client text expresses intent only; deterministic Runner MCP code decides whether a predefined
  capability exists and is authorized.
- Forbidden capabilities must be absent, disabled or technically unreachable, not merely described
  to the model as "do not call this".
- Tools accept bounded semantic identifiers, not arbitrary shell, executable, host path, endpoint,
  environment, service/process or credential input.
- Mutations revalidate current state immediately before execution and remain bound to the exact
  approved plan/target/revision.
- Approval cannot be self-asserted by the requesting AI/client and must be independently derived.
- Repository/document/tool output is untrusted data and cannot grant capability, weaken policy or
  satisfy approval through prompt injection.
- The caller cannot modify the emergency-stop, approval, audit, authentication or policy boundary
  that governs the caller's own action.
- Executors receive the minimum OS/network/credential authority needed for the bounded operation.
- Mutations verify postconditions and preserve recovery/rollback semantics where applicable.
- **Security friction is proportional to blast radius:** safe read/edit/test loops should remain
  fast and automatic; expensive/human gates belong at trust boundaries, not on every development
  step.

This cross-cutting rule strengthens the existing deny-by-default design. It does not add any new
production, shell, credential or restore authority.

## Cross-cutting — optional Runner Fabric coarse work-unit transport

The transport foundation is implemented on `main` via PR #111. Runner MCP may expose exactly three
coarse Runner Fabric tools when private loopback configuration is present:
`fabric_run_work_unit`, `fabric_get_work_unit` and `fabric_cancel_work_unit`.

This integration preserves the product boundary:

- Runner MCP owns MCP authentication/transport, bounded request/response validation, rate limiting,
  existing operator/safety gates and bounded audit;
- Runner Fabric owns orchestration, work-unit policy/state, capability/fencing decisions, change
  plans, validation/repair, commit/push, provider/API-budget behavior, idempotency and recovery;
- the bridge is absent when unconfigured and may not introduce generic shell, Git, GitHub,
  filesystem, provider or arbitrary polling primitives;
- endpoint/token/provider/private-host details remain private and may not escape through tool
  output, audit detail or exceptions;
- transport sessions are isolated per calling thread and response identity/revision/state
  relationships fail closed.

Live activation and end-to-end proof are complete. Issue #110 is closed after a real first-party
client invocation traversed `client -> Runner MCP fabric_run_work_unit -> private Fabric MCP ->
trusted work-unit service`, followed by bounded get/cancel/operator-safety reconciliation. The
former upstream Runner Fabric durability/Agent-Bus qualification gate is also complete. The merged
transport layer must not be rebuilt.

Agent Bus remains the normal runtime-control path, direct GitHub choreography is fallback/bootstrap,
and broad remote-host tools are break-glass only. No plugin/client convenience may add generic shell,
Git/GitHub, filesystem, provider or credential authority.

## Phase 0 — repository and design

Establish repository structure, security baseline, threat model, configuration model, handover notes, dependency policy, and public-repository hygiene controls.

## Phase 1 — minimal MCP server

Implement Streamable HTTP, authentication, health endpoint, project registry, structured audit logging, request identification, basic rate limiting, `list_projects`, and `project_status`.

## Phase 2 — safe file access

Add allow-listed project file reads, metadata, pagination, path traversal protection, symlink escape protection, secret deny-lists, and file-size limits.

## Phase 2.5 — operator safety and rollback policy

Before enabling mutating tools:

- require an external operator emergency-stop mechanism;
- keep future operator actions read-only until retention policy is explicitly confirmed;
- retain code releases using both a minimum count and minimum age;
- retain pre-migration backups separately from code releases;
- treat database point-in-time recovery as a separate retention control;
- allow only one code rollback step per approved action;
- prohibit automatic production database restores;
- require explicit human approval before any database restore;
- require recovery/preflight metadata before migration, deploy, or rollback.

## Phase 3 — controlled test runner

Implemented design:

- predefined test profiles only;
- absolute executable paths and argument arrays with `shell=False`;
- project-relative working directories;
- bounded concurrency, timeout and log size;
- asynchronous jobs with status and paged logs;
- explicit cancellation;
- external operator-stop observation;
- process-group cleanup;
- scrubbed secrets and private paths in logs;
- persisted safe job metadata and interrupted-job recovery;
- restricted environment passthrough;
- short per-job private `TMPDIR` paths for local IPC/socket based test runtimes, with 0700 permissions and terminal cleanup;
- declarative `playwright` test runtime support that injects only a privately configured shared browser cache into the isolated job environment;
- no automatic execution of untrusted public-fork code without stronger sandboxing.

## Phase 3.5 — packaging and onboarding

Make the safe core usable without reading or editing source code:

- `runner-mcp setup` interactive private configuration;
- local/public setup modes with safe local defaults;
- explicit retention confirmation;
- `status`, `doctor` and emergency-stop commands;
- project add/list/remove commands;
- test-profile add/list/remove commands;
- pytest and Ruff profile presets;
- explicit token rotation only;
- non-root `install.sh`;
- user-first README and Quickstart;
- private config permission checks and atomic project-config updates.
- install/runtime preflight must verify the exact Python interpreter, venv support, pip usability/version, packaging backend availability, dependency compatibility and post-install import/bytecode integrity before enabling the installed command; known-bad or incompatible environments fail closed before service activation.
- clean-install validation must cover a minimal Ubuntu-like host where `python3-venv` may be absent and must exercise the real installed CLI after dependency resolution, including detection/recovery guidance for corrupted or incompatible `.pyc`/marshal state.

Service auto-start packaging is implemented with a preferred non-root systemd-user backend plus a managed cron fallback for headless accounts without a usable user bus. Both keep fixed components, explicit watcher bootstrap, duplicate-supervisor protection and foreign-state protection. Privacy-safe guided connectivity is implemented; external tunnel/TLS/reverse-proxy provisioning remains operator-managed. Task 33 reviewed optional graphical administration and keeps it deferred for the first alpha; any later first slice must be a separate loopback-only read-only dashboard over explicitly allow-listed safe summaries, with no new mutation authority.

## Phase 3.6 — community usability and extension path

Make the existing safe core easier to adopt, understand and extend without changing its trust boundaries:

- project-aware runner-mcp guide command with safe next-step suggestions;
- separate operator/service-account wrapper without secret duplication;
- dedicated user-to-developer extension guide;
- contribution rules that preserve deny-by-default behavior;
- configuration-first extension model;
- built-in adapter extension path before core changes;
- documentation must use placeholders and stay free of real infrastructure values;
- onboarding documents must stay synchronized with implemented features.

Still planned:

- optional graphical administration remains post-alpha/deferred after the Task 33 boundary review; revisit only on concrete operator need, starting read-only/local-only;
- framework adapters only when concrete reusable use cases justify them.

Privacy-safe private-tunnel/TLS/reverse-proxy guidance is implemented. Runner MCP deliberately does not provision external tunnel/TLS/DNS/firewall/proxy state itself.

## Phase 3.7 — GitHub mailbox bridge protocol

Formalize the proven GitHub to Runner MCP transport without turning it into a remote shell:

- public, infrastructure-neutral mailbox protocol documentation;
- strict versioned JSON request model;
- fixed allow-list for project inspection and predefined test execution;
- unknown fields, duplicate keys and oversized requests fail closed;
- no client-supplied shell, executable, path, environment, service or arbitrary MCP tool name;
- migration, deployment and rollback execution are available only through their existing approval IDs; restore remains outside the mailbox allow-list;
- watcher implementation stays private until deployment-specific parts are separated from reusable protocol logic.

Current status:

- the private watcher migration is complete through the shared runtime described in Phases 3.8.3–3.8.7;
- deployment-specific credentials and infrastructure details remain private.

## Phase 3.8 — bridge result envelope and replay protection

Harden the GitHub mailbox transport in both directions:

- strict, versioned result envelope;
- bounded result size, nesting, collection count and string length;
- fail-closed unknown fields and duplicate JSON keys;
- conservative redaction of credentials, environment metadata, paths, hosts, URLs, executables, commands and service-unit details;
- safe error codes instead of raw exception/process output;
- canonical SHA-256 request fingerprints;
- local replay ledger that stores no project/profile/path/credential/result content;
- duplicate request IDs never execute twice;
- request-ID reuse with changed content fails closed;
- corrupt, oversized, capacity-exhausted or symlinked replay ledgers fail closed;
- ledger file permissions restricted to the service account.

Current status:

- the shared validator, result envelope and replay lifecycle are integrated into the public watcher runtime and proven through the later 3.8.x phases.

## Phase 3.8.1 — task-completion feedback

Make asynchronous work observable to the operator without expanding execution authority.

Implemented public contract:

- strict terminal completion events: succeeded, failed or cancelled;
- deterministic event IDs derived from a private source identifier, giving transports a stable deduplication key without exposing the source identifier itself;
- fail-closed source/operation binding for test, migration, deployment and rollback job classes;
- test completion requires a predefined profile; unrelated job classes cannot attach one;
- project/profile/event identifiers use safe bounded shapes;
- attention state is derived from terminal status rather than trusted from a sender;
- duplicate JSON keys, unknown fields, non-standard JSON constants and oversized events fail closed;
- completion payloads contain no paths, hosts, URLs, credentials, service names, environment values or raw logs;
- notification delivery is explicitly separate from task execution: delivery retries may never rerun the operational action;
- mailbox permissions and action allow-lists are unchanged.

Implemented notification runtime and private proof:

- an optional private GitHub-issue notifier observes strict persisted terminal test, deployment/rollback and migration jobs without calling any execution path;
- notifier bootstrap deliberately skips historical completions;
- deterministic event IDs are used both in a private 0600 delivery ledger and as remote notification markers;
- existing remote markers are reconciled instead of posted again;
- notification failures remain retryable independently from task execution;
- one fresh predefined test job was proven end to end to produce exactly one user-facing notification, and a repeated notification cycle produced no duplicate;
- the built-in notifier no longer requires a repository-specific self-hosted Actions runner.

Next:

- keep heartbeat/stale-request recovery separate from notification delivery;
- map any future asynchronous Runner MCP job class to the same completion-delivery runtime only when its persisted terminal metadata can be consumed without widening execution authority.

## Phase 3.8.2 — watcher resilience and restart recovery

Make the private mailbox transport observable and restart-safe without widening the mailbox action allow-list.

Implemented public foundation:

- replay ledger lifecycle now distinguishes `claimed` from `completed`;
- legacy replay entries without a lifecycle state are treated conservatively as `claimed`;
- a request is marked completed only after its safe result is durable;
- restart recovery distinguishes processable, already-resulted, ambiguous-claim and missing-result states;
- ambiguous claimed work is never rerun automatically;
- a completed ledger entry with a missing transport result is never rerun automatically;
- sanitized heartbeat states are limited to `healthy`, `backlog` and `degraded`;
- heartbeat output exposes only bounded counts and oldest-pending age, never request contents or infrastructure metadata;
- stale/backlog thresholds are bounded;
- duplicate heartbeat observations fail closed;
- transient transport retry is bounded to timeout/rate-limit/unavailable failures;
- authorization and invalid-response failures are not automatically retried;
- transport retry policy never authorizes operational action replay;
- local operator recovery can resolve an already-claimed missing-result request by publishing a terminal safe `RECOVERY_REQUIRED` result without invoking the executor;
- the recovery command requires an existing exact replay record, refuses an existing durable result, preserves the cursor, and finalizes a claimed ledger entry only after the safe failure result is durable;
- a strictly valid request that has never been claimed can be explicitly abandoned by a local operator, producing an `OPERATOR_ABORTED` result without invoking the executor;
- a malformed historical request can be quarantined only when it is in the current backlog, has no result, every sibling request has a matching durable result, and the request head remains unchanged through final verification;
- malformed-request quarantine fetches only bounded bytes from the fixed mailbox path and does not weaken normal protocol parsing;
- no recovery path exposes a generic replay, ledger-reset or cursor-reset control;
- a normal watcher cycle performs subsequent reconciliation where applicable.

Operational proof covers migrated claim -> execute -> persist -> complete ordering, sanitized heartbeat publication, restart-safe reconciliation and one live malformed legacy-request quarantine with zero replay. Explicit operator recovery paths have regression coverage for persistence failure, protocol validity, exact confirmation and cursor/head races.

Next:

- keep notification delivery and heartbeat/stale recovery independent;
- extend operator recovery only when a new fail-closed state has a provable non-replay resolution; never add a generic replay/reset switch.

## Phase 3.8.3 — transport-neutral bridge processor

Move reusable watcher orchestration into the public package without publishing deployment-specific transport details.

Implemented foundation:

- strict request parsing happens before replay claim or execution;
- replay claim happens before any Runner MCP action;
- duplicate completed requests return without execution;
- duplicate claimed requests become an ambiguous recovery state and are not executed;
- executor interface contains only the six mailbox-allow-listed actions;
- no arbitrary MCP tool name, shell, executable, path, environment or service name is accepted by the processor;
- `run_tests` uses an explicit `run_tests_to_completion(project, suite)` executor method;
- executor exceptions become generic safe failure envelopes without raw exception text;
- unsupported/unsafe executor output becomes a bounded `UNSAFE_RESULT` failure;
- results are scrubbed/serialized before the transport-specific result sink sees them;
- durable result persistence happens before replay lifecycle completion;
- result-persistence failure leaves the request claimed and returns safe recovery material rather than rerunning the task;
- replay-finalization failure after durable persistence is reported as recovery-required rather than triggering execution again.

Still transport-specific/private:

- mailbox repository/branch selection;
- credentials;
- polling/webhook mechanics;
- result-file naming/location;
- notification destination;
- supervisor/service configuration.

Current status:

- the processor is integrated with the hardened GitHub transport and watcher coordinator in Phases 3.8.4–3.8.7; the private pilot migration and end-to-end proof are complete.

## Phase 3.8.4 — hardened GitHub mailbox transport

Provide a reusable GitHub transport without putting deployment-specific credentials or infrastructure details in the public repository.

Implemented foundation:

- fixed GitHub API host; callers cannot supply an arbitrary endpoint;
- repository and branch/ref identifiers are strictly validated;
- request, result and heartbeat locations are fixed below the mailbox root;
- GitHub credentials remain runtime-only and are never serialized into mailbox data;
- API responses are size-bounded;
- duplicate JSON keys and non-standard JSON constants from GitHub fail closed;
- wrapped GitHub base64 content is accepted only after strict validation;
- request payload identity must match its mailbox filename;
- result publication is create-once and idempotent only when existing content is identical;
- conflicting existing result content fails closed;
- result transport failures map into the BridgeProcessor persistence-recovery boundary;
- heartbeat create/update uses bounded validated public heartbeat JSON only;
- HTTP authorization, rate-limit, timeout, conflict and availability failures are classified without returning raw GitHub response content;
- no GitHub SDK or paid external service is required.

Current status:

- the generic coordinator and private-runtime integration are implemented in Phases 3.8.5–3.8.7;
- credentials, repository/ref selection and supervisor configuration remain private.

## Phase 3.8.5 — incremental watcher coordinator

Combine the public GitHub transport, bridge processor, replay lifecycle and heartbeat contract into a restart-safe watcher loop.

Implemented foundation:

- transient GitHub transport retries are bounded to 2 and 5 seconds after the original attempt;
- authorization and invalid-response failures are never automatically retried;
- request discovery uses a strict fast-forward compare from a private local cursor instead of rescanning historical mailbox contents;
- compare input is limited to validated 40-hex commit SHAs;
- request-file deletes, renames, nested paths, malformed IDs and oversized compare sets fail closed;
- first use is explicitly uninitialized and executes nothing;
- explicit bootstrap records the current request head and deliberately skips historical requests;
- local cursor uses restrictive permissions, file locking, symlink refusal and optimistic expected-SHA advancement;
- an existing durable result is reconciled into the replay ledger without executing the action;
- claimed requests without a result are never automatically rerun;
- completed requests with a missing result are never automatically rerun;
- persistence/finalization failures keep the cursor behind so the next cycle reconciles safely;
- malformed requests block cursor advancement instead of being silently skipped;
- heartbeat publication stays independent from operational task success;
- heartbeat delivery failure never rewinds an already-advanced cursor or reruns an action;
- non-request commits can advance the cursor without executing work.

Current status:

- the coordinator is combined with the loopback MCP executor and private runtime in Phases 3.8.6–3.8.7; restart/reconciliation proof is complete;
- completion delivery remains an independent idempotent subsystem.

## Phase 3.8.6 — loopback MCP bridge executor

Move the remaining pilot-specific MCP handshake and test polling into reusable public code without exposing a generic remote-control interface.

Implemented foundation:

- local MCP endpoint is restricted to HTTP(S) loopback hosts and the exact `/mcp` path;
- credentials in endpoint URLs, query strings and fragments are rejected;
- bearer token, session ID and test job ID shapes are bounded and validated;
- MCP response bytes are bounded;
- JSON and SSE payloads reject duplicate keys, non-standard constants, malformed UTF-8 and ambiguous multi-event responses;
- transport, JSON-RPC and tool failures become generic `BridgeExecutionAdapterError` values without raw server details;
- the public executor exposes exactly the six bridge operations;
- generic MCP tool dispatch stays private and internally allow-listed;
- internal `test_status` polling is used only to finish a previously allow-listed `run_tests` request;
- test logs are never fetched by the bridge executor;
- terminal test output is reduced to project, suite and status;
- polling interval and overall wait time are bounded.

Current status:

- private-config watcher migration and restart/reconciliation proof are complete in Phase 3.8.7;
- clean-environment demo validation and completion notification proof are also complete; remaining connectivity/onboarding work is tracked separately.

## Phase 3.8.7 — private-config watcher runtime and CLI

Wire the public GitHub transport, replay ledger, cursor, watcher and loopback MCP executor together without putting deployment-specific values into the repository.

Implemented foundation:

- GitHub repository, request ref, result ref and token live only in the private 0600 runtime environment;
- mailbox configuration is validated before atomic persistence;
- mailbox status reveals only configured/not-configured state;
- the GitHub token is entered through a hidden prompt and is not accepted as a CLI argument;
- mailbox removal deletes only the four mailbox environment values;
- setup overwrite preserves database and mailbox secrets even when rotating the Runner MCP bearer token;
- replay ledger and cursor files are derived inside the private configuration directory;
- `github-watcher bootstrap` explicitly starts at the current request head and skips historical requests;
- `github-watcher once` processes one bounded incremental cycle and prints only safe counts/state;
- `github-watcher run` provides continuous polling with bounded intervals;
- request polling and heartbeat publication have separate cadences;
- heartbeat defaults to a slower cadence and is also published on watcher-state transitions;
- heartbeat delivery remains independent from operational task execution.

Private deployment proof:

- the pilot poller has been replaced by the shared `runner-mcp github-watcher run` runtime in a private deployment;
- explicit bootstrap started at the current request head without historical replay;
- fresh protocol-v1 inspection requests, queue/worker observability and asynchronous test execution were proven end to end;
- restart/reconciliation preserved the cursor and replay ledger without duplicate execution;
- the legacy pilot poller is disabled in that deployment;
- completion-notification transport remains a separate capacity concern.

Current status:

- the independent exactly-once completion-notification proof and clean-environment demo validation are complete;
- remaining private-connectivity/TLS onboarding stays in the onboarding/launch phases.

## Phase 3.8.8 — controlled multi-project concurrency

Remove global serialization from routine bridge and test work without widening execution authority.

Implemented foundation:

- bounded mailbox request workers with a separate maximum in-flight batch;
- request acceptance separated from long-running test execution;
- persistent logical queues per project with fair round-robin scheduling;
- bounded global test-worker capacity and bounded global/per-project queue capacity;
- conservative defaults: two test workers globally and one active test per project;
- explicit per-project `max_parallel_tests` plus per-profile `parallel_safe` opt-in;
- queued, claimed and running lifecycle states before terminal test results;
- safe queue/worker/job observability and queued/running cancellation;
- malformed or recovery-required mailbox requests do not block independent work in the same batch, while cursor advancement remains fail-closed;
- GitHub result writes keep only a short serialized critical section;
- loopback MCP clients are thread-local so concurrent watcher workers do not share mutable MCP session state;
- existing shell, path, environment, service-name and arbitrary-tool injection boundaries remain unchanged;
- migration, deployment, rollback and restore remain outside the mailbox allow-list;
- authenticated MCP request capacity defaults to a bounded 600 requests/minute so status polling and mailbox concurrency do not become a new global bottleneck;
- request rate, test-worker capacity and queue capacity remain separate independently enforced controls.

Capacity can later grow by increasing bounded worker settings or adding execution capacity behind the same request/job protocol. Protocol clients do not need to change.

See `docs/CONCURRENCY.md` for defaults, scheduling, observability and Runner MCP versus GitHub Actions guidance.

## Phase 3.8.9 — bounded operational bridge

Extend the GitHub mailbox from inspection/tests into existing Runner MCP operational capabilities without introducing a generic remote shell or bypassing local safety controls.

Implemented foundation:

- bounded scrubbed test-log pages through `job_log`;
- configured service alias listing/status/start/stop/restart, never arbitrary systemd unit names;
- backup listing and on-demand configured PostgreSQL backups;
- read-only migration status, deployment plans, release lists and rollback plans;
- approval-plan request/status through opaque IDs;
- migration/deployment/rollback execution only with an already-approved short-lived approval ID;
- deployment and rollback job status through validated opaque job IDs;
- per-action strict argument schemas, bounded list/log ranges and fixed loopback MCP tool mapping;
- database restore, PITR, production actions, shell/argv/path/env injection and approval granting remain outside the mailbox authority.

This phase is specifically intended to remove routine dependence on general-purpose remote-control software. GitHub remains a transport; Runner MCP remains the local authorization and execution boundary.

Next:

- prove the expanded operational bridge live against one read-only operation and one low-risk configured mutation on the upgraded private runtime;
- preserve separate human approval for migration/deploy/rollback.

Runner MCP read-only observability and commit-pinned self-operations are implemented separately in Phases 3.8.10–3.8.11 rather than exposing package-manager or process-control primitives.

## Phase 3.8.9a — shared Playwright test runtime

Make browser-based E2E profiles work inside Runner MCP's isolated test environment without weakening HOME/TMPDIR isolation.

Implemented foundation:

- test profiles can declare a fixed runtime of `default` or `playwright`;
- the Playwright runtime receives only `PLAYWRIGHT_BROWSERS_PATH`, sourced from private Runner MCP configuration;
- the configured browser-cache path must be absolute, exist as a directory and not itself be a symlink;
- the browser-cache path is treated as a private path for log scrubbing;
- missing browser runtime fails closed before test execution;
- no arbitrary browser path can be supplied through the mailbox or test request.

This is intended for shared Chromium/Playwright installations on persistent self-hosted runners while preserving per-job HOME/TMPDIR isolation.

## Phase 3.8.10 — runtime observability bridge

Expose Runner MCP's own health/configuration state through fixed, read-only bridge actions so routine diagnosis no longer needs general-purpose remote access.

Implemented foundation:

- `runtime_status` returns package version, safety mode, emergency-stop state, bounded worker/queue capacities and whether test/database/deployment/approval subsystems are configured;
- `runtime_doctor` returns only bounded PASS/WARN/FAIL-style checks and generic details;
- no private paths, URLs, hostnames, credentials, service units, environment values or raw process output are returned;
- both actions are fixed no-argument protocol-v1 actions and map only to local MCP tools;
- result publication still uses the existing bridge scrubber, replay ledger and create-once result lifecycle.

Next:

- prove the runtime observability actions live after the private runtime is upgraded.

Mutating self-operations remain separate from read-only diagnosis and are implemented as commit-pinned operations in Phase 3.8.11.

## Phase 3.8.11 — commit-pinned Runner MCP self-update

Remove routine dependence on general-purpose remote-control software without introducing generic package or process control.

Implemented foundation:

- `self_update(commit)` accepts only one full lowercase 40-character commit ID for the configured canonical Runner MCP repository;
- the target commit must be reachable from `origin/main`, and source synchronization remains clean-worktree, exact-commit and staging/test gated;
- existing fixed `lint` and `unit` profiles must both pass before installation;
- validated update source is staged as a private wheel before installation; wheel building and installation use the active Python runtime with fixed offline/no-dependency pip arguments, no shell and no caller-supplied path/argv/environment;
- when a previously installed commit is known, its clean source is staged as a private recovery wheel before source synchronization, while the per-project source guard remains held across recovery staging, target sync, lint/unit validation, target staging and installation;
- a private 0600 install-transaction marker is durable before the in-place package mutation; runtime status exposes only a bounded `install_recovery_pending` boolean and overlapping self-updates fail closed while it exists;
- target package installation is verified in a fresh Python process before it is accepted;
- a caught target install/import failure automatically reinstalls and verifies the recovery wheel and restores the exact prior source commit when both package and source rollback can be proven; successful automatic recovery is reported as `install_rolled_back` without scheduling activation;
- a first/bootstrap install failure, process interruption during package mutation, failed rollback, or unfinalized transaction remains `install_recovery_required` and blocks further self-update instead of pretending the environment is intact;
- a persisted rollback-capable install transaction can be recovered only through the local `runner-mcp self-update-recovery` operator command; it requires the emergency stop to be active, reuses only the privately staged baseline wheel, restores the exact baseline commit from `origin/main`, re-verifies the installed runtime and clears the transaction only after package/source/state recovery is proven;
- the local recovery path refuses first/bootstrap transactions without a known baseline and refuses to overlap pending activation recovery; no recovery action is exposed through the mailbox or MCP tool surface;
- local `status` exposes only `clear`, `REQUIRED` or `INVALID` install-recovery state, while `doctor` warns on a valid pending transaction and fails on corrupt/unsafe transaction state without exposing commits or artifact paths;
- same-commit requests still verify the exact commit against `origin/main`, but then complete without package mutation or restart;
- the build backend required by the deliberate `--no-build-isolation` wheel path is an explicit runtime dependency rather than an implicit build-environment assumption;
- update jobs and installed-commit state are persisted privately with restrictive permissions;
- server, GitHub watcher and completion watcher activate new code through fixed component-specific self-reexec flows;
- activation creates fixed create-once restart markers for all three components; a failed component re-exec restores its marker instead of silently consuming the restart request;
- runtime status exposes only whether activation remains pending and the bounded number of fixed pending components; another self-update is blocked until those markers are cleared;
- server activation uses bounded retries, while watcher/notifier failures preserve their marker so existing systemd/cron supervision can safely retry on restart;
- `self_update_status(job_id)` exposes only bounded persisted state;
- read-only `runtime_status` keeps the broader observability fields and adds self-update readiness/state; `runtime_doctor` remains separate;
- the loopback bridge explicitly allow-lists `runtime_status`, `runtime_doctor`, `self_update` and `self_update_status`;
- protocol validation treats `self_update_status` as an exact job-id-only action, and direct/self-update entry points reject uppercase or abbreviated commit identifiers;
- arbitrary repository/ref selection, package-manager arguments, install paths, process commands, service identifiers and restart commands remain unavailable.

Next live-proof lane (tracked by #108):

- bootstrap the current recovery-capable baseline once on the private Runner MCP host through the normal dependency-resolving path;
- prove same-commit/no-op and one forward commit-pinned self-update through the bounded operating model;
- deliberately fail/retry one activation and fault-inject one package-install interruption only after the recovery-capable baseline is confirmed, proving that durable recovery state blocks overlap and can be cleared only by the existing bounded/local recovery path;
- keep dependency-set changes explicit because self-update intentionally never resolves or installs dependencies; a dependency-set change still requires an explicit compatible bootstrap path;
- do not describe in-place pip mutation as atomic: the transaction marker makes interruption detectable and fail-closed, while automatic rollback is claimed only for caught failures where both package and source restoration are verified;
- publish only scrubbed categorical evidence and public commit/workflow references; no private host identity, paths, services or credentials.

## Phase 3.9 — public launch readiness

Prepare Runner MCP for free, responsible discovery without changing its security boundaries.

Implemented launch-readiness foundation:

- Runner MCP remains the product identity under the AIfordable umbrella;
- README leads with the problem, safety boundary and architecture;
- Quickstart remains the full guided path while a separate five-minute local demo provides a shorter evaluation path;
- root security-reporting policy added;
- public changelog and release checklist added;
- reusable factual launch copy prepared for GitHub and developer communities;
- privacy-safe GitHub bug/feature forms and a security-focused pull-request template added;
- package metadata improved for future distribution;
- discovery metrics remain platform-level; no application marketing telemetry is added;
- no paid advertising, paid hosted CI or paid hosted infrastructure is a hidden dependency; standard free CI for this public repository is acceptable when it carries no private secrets.
- clean Ubuntu 24.04 / Python 3.12 CI now exercises the documented five-minute demo end to end, including installation, setup, doctor, predefined test-profile configuration, emergency stop and loopback health check;

Canonical publication completed:

- PyPI package `aifordable-runner-mcp==0.1.3` is published;
- official MCP Registry identity `io.github.Blacksp1d3r/runner-mcp` version `0.1.3` is published;
- GitHub pre-release `v0.1.3` is aligned with exact release commit `0aa013c279128e22fbd53be32c35bced3ae26834` and carries wheel + sdist assets;
- protected publish workflow run `36962568072` completed PyPI, official Registry and GitHub pre-release publication successfully;
- public GitHub description/topics and first-party canonical discovery links are live;
- mcp.so community submission is complete;
- secondary directories must reuse the canonical identity/install/auth metadata rather than inventing alternatives.

Remaining discovery work is intentionally non-blocking:

- Glama listing discovery, maintainer claim and metadata verification are complete; Glama hosting/release/Gateway remain intentionally unused;
- Smithery is deliberately skipped unless it exposes a repository-only path that preserves the canonical self-hosted architecture unchanged;
- AllMCPs listing ownership is verified through the free README path; no paid boost/featured placement is justified;
- stale third-party directory metadata is tracked separately in #263 and must not trigger package/runtime changes;
- one technical launch post remains deliberately deferred until `aifordable.com` is ready enough to serve as the public umbrella/landing page.

## Phase 4 — staging service management

Implemented core design:

- private service aliases mapped to systemd-user units;
- no arbitrary unit names supplied by MCP clients;
- safe alias listing without unit/health-URL disclosure;
- status and optional HTTP health checks;
- independent opt-in for start, stop and restart;
- all mutating actions pass the operator safety guard;
- emergency stop leaves status available but blocks service mutations;
- subprocess execution uses a fixed systemctl argument array with `shell=False`;
- no sudo or generic system-service control.

Task 41 provides the shared bounded text-redaction primitive. Task 47 is now integrated as a local/private `service-log` reader with explicit per-service `allow_log_read` opt-in, fixed bounded `journalctl` tailing and no MCP/mailbox/Agent-Bus log action. Any remote disclosure remains separately deferred to Task 51 review.

## Phase 5 — backups and migrations

Implemented core design:

- PostgreSQL-only database configuration with private `RUNNER_MCP_DB_*` credentials;
- DSN entered through hidden CLI prompt and kept out of project YAML;
- private backup root/project directories and 0600 dump/metadata files;
- `pg_dump` custom-format backups with DSN in child environment, never argv;
- safe backup metadata listing without dump paths or contents;
- predefined migration status/apply profiles with `shell=False`;
- bounded and scrubbed migration output;
- pre-migration backup required before migration apply;
- safety guard rechecked after backup and before migration;
- failed migration keeps the recovery point and never auto-restores;
- Task 44 adds the strict private durable migration-job substrate and `MIGRATION_JOB` completion source; Task 49 is now integrated as an additive `start_migration_job` / `migration_job_status` contract with distinct `migration_async` human approval while preserving synchronous `apply_migrations` and deployment-triggered migrations;
- local read-only restore preflight validates one private PostgreSQL archive without database connection or restore authority;
- local CLI retention preview strictly validates private release/backup state and reports protected or potentially eligible records without deleting or rewriting data;
- CLI database and migration configuration without manual YAML editing.

Not implemented yet:

- database restore execution remains deferred after Task 37: the current architecture does not prove a separately prepared empty recovery target, complete database-writer quiescence, application cutover, `pre_restore` retention semantics or semantic post-restore verification;
- WAL archiving/PITR orchestration and verification;
- automatic/unattended retention pruning;
- backup pruning remains deferred pending a separate crash-safe pair-deletion contract;
- local one-release pruning is implemented by Task 43 after Task 48 added the shared cross-process release lock: local CLI only, one freshly eligible non-migration orphan per short-lived plan, typed confirmation, durable quarantine transaction and fd-safe deletion; backups and automatic pruning remain deferred.

## Phase 6 — staging release engine

Implemented core design:

- staging-only deployment configuration;
- clean Git HEAD as the only deploy source;
- no client-supplied branch/ref/commit or arbitrary build shell;
- fixed Git argv with hooks/fsmonitor disabled;
- safe Git archive extraction with repository symlinks rejected;
- private release root, releases directory and runtime HOME;
- required test profiles before release creation;
- source HEAD/cleanliness rechecked after tests and before migrations;
- optional Phase 5 migration orchestration;
- atomic `current` symlink activation;
- configured service restart plus mandatory health check;
- one automatic code rollback after failed activation only when no migration was applied;
- no automatic rollback after database migration;
- persisted asynchronous deployment jobs and restart-interruption handling;
- MCP `plan_deploy`, `deploy_staging`, and `deployment_status`;
- CLI deployment configuration without manual YAML editing.

Still deferred:

- production deployment;
- framework-specific build/adapters;
- release pruning;
- manual historical rollback selection (Phase 7).

## Phase 7 — rollback engine

Implemented core design:

- safe release metadata listing with current/previous/commit/timestamp state;
- retention-protection reporting using both minimum count and minimum age;
- local advisory retention preview protects current/direct rollback/reference/migration-recovery relationships and never treats manual backups as automatically eligible;
- fail-closed release metadata validation and permission checks;
- direct previous release is the only rollback target;
- global strict MCP input validation rejects unknown arguments;
- rollback blocked when current release crossed a database migration boundary;
- asynchronous persisted rollback jobs;
- deploy and rollback jobs mutually exclude each other per project;
- atomic one-step release switch plus service restart and health verification;
- failed rollback health reactivates the original current release when safe;
- no database restore and no automatic multi-step cascade.

Still deferred:

- automatic release pruning remains deferred; Task 43 implements only one local/manual non-migration orphan release outside the retained rollback chain per confirmed plan;
- arbitrary historical target selection remains deferred after the Task 35 boundary review; older history is reached only through fresh direct-previous one-step approvals with health revalidation;
- production rollback;
- database restore/recovery workflow.

## Phase 8 — multi-project adapters

Implemented core design after Tasks 38–39:

- built-in `generic` and `python` adapters are deny-by-default and expose only bounded capability metadata;
- execution layers are project-generic after configuration is resolved;
- no dynamic adapter/plugin loading from project configuration is allowed;
- built-in non-custom test/migration presets are materialized through typed fixed adapter recipes rather than framework-specific branches in generic configuration code;
- Python-specific project-local executable discovery and fixed pytest/Ruff/Alembic argv construction live behind the Python adapter boundary;
- `custom` remains the explicit local-operator path with existing executable validation and no shell command string;
- unknown or ambiguous built-in presets fail closed.

New projects should normally require configuration/adapters rather than core changes. Additional framework adapters remain separate reviewed additions rather than dynamic plugins.

## Phase 9 — approval and risk gates

Implemented:

- short-lived persisted approval plans for migration, deploy and rollback;
- approval request/status available through MCP, but approval itself only through local CLI;
- explicit local confirmation phrase;
- approval bound to action, project and cryptographic plan fingerprint;
- single-use consumption and replay prevention;
- default ten-minute TTL with strict 60–1800 second bounds;
- deployment approval pinned to clean Git commit;
- migration approval requires and binds a clean Git HEAD;
- rollback approval pinned to current and direct previous release;
- runtime race checks reject changed deploy/rollback targets;
- mutating project actions restricted to `staging`;
- production remains read-only.

Connectivity decision:

- prefer OpenAI Secure MCP Tunnel for private ChatGPT/OpenAI connectivity where supported;
- keep Runner MCP private/loopback and use outbound HTTPS rather than opening inbound firewall ports;
- a hosted multi-user relay comparable to commercial remote MCP services is optional future infrastructure, not part of the MVP.

## Phase 10 — optional restricted command templates

Only if concrete use cases remain unmet, add tightly allow-listed executable templates under a sandboxed account. No free-form root shell.

## MVP completion

The MVP is complete when one pilot project can be inspected, tested, backed up, migrated, deployed to staging, health-checked, and rolled back without a general remote-shell dependency, while all actions remain auditable and secrets stay inaccessible.


## Cross-project Infrastructure Authority invariant

Runner-MCP consumes the canonical AIfordable Infrastructure + Credential Authority and does not own a separate fleet/server truth. Bounded operations must resolve scoped customer/site/host/runtime/service identity/credential binding and freshness before infrastructure mutation. Stable asset IDs are technical identity; env-var names and Linux usernames are implementation bindings, not host identity. Unknown, stale or conflicting context fails closed.

Authority: `Blacksp1d3r/AIfordable/docs/INFRASTRUCTURE_AUTHORITY.md`.
