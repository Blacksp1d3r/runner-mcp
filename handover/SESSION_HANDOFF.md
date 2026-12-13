> Permanent historisch geheugen: SESSION_HANDOFF_BACKUP.md; alleen gericht raadplegen.

## 2026-12-13 - F30 P0 actueel controlepunt (GitHub-bewijs)

- #341 / AF428 continue with F30 and F35: demonstrate actual non-target surviving original owner, same epoch/lock and authorized pre-FIRST-A admission; resolve distinct old role preimages and dual-component approval before any service Job.
- Reuse existing private lifecycle adapter and native two-target effect; do not rebuild wheels, restage already qualified assets or add a new issuer/JIT/actuator. F30 owns global PRE-HOLD and source release admission, AF585 same SQL epoch, A7 protected independent recovery.
- Preserve current 0.1.232 runtime and 0.1.241 pinned candidate until all native release gates pass. Exact #341 next step: [current handoff](https://github.com/Blacksp1d3r/runner-mcp/issues/341#issuecomment-7669602147); [F30 provenance](https://github.com/Blacksp1d3r/Runner-Fabric/issues/924#issuecomment-7669587899).

## 2026-12-03 — IIT #431 fysieke AIfordable-only SSD-proef VOLTOOID; herstart uitgesteld

- De bestaande (geen tweede) Runner-Fabric-mirrormotor synchroniseerde werkelijk **één AIfordable-repository** naar een afzonderlijk begrensd SSD-volume: privé-manifest, preflight count=1, 1/1 reconcile, `git fsck` en **1.755 Git-refs** PASS. Een echte bundle-restore naar een aparte tijdelijke locatie met volledige refvergelijking slaagde. Foutinjectie behield de laatst geldige spiegel en een normale retry herstelde de gezonde inventaris. De lokale bundle op dezelfde fysieke SSD is **geen** I4-back-up in een ander foutdomein. F34 blijft stopgezet.
- Gebruiker liet uitsluitend de bestaande Linux-mount herstartbestendig configureren, **zonder de gast of fysieke host te herstarten**. Eén UUID-bound `/etc/fstab`-regel met `nofail`, exact root-only rollbackbestand, door systemd gegenereerde `local-fs.target.wants`-mount en actief volume onafhankelijk opnieuw bewezen. Hyper-V had al de bestaande automatische startvertraging; geen extra scheduler/daemon, globale Windows-schijfpolicy, actieve update of servicewijziging.
- **Actuele vervangende beslissing:** de werkelijke host-/gast-herstartacceptatie wordt expliciet **LATER** uitgevoerd. Andere actieve gast-VM's, Runner-MCP/Fabric en gateways mogen niet onderbroken worden. De fysieke SSD blijft online zolang de gekoppelde VM de VHDX gebruikt. Een cold-boot moet later aantonen dat hostvolume, VM, Linux-mount én spiegel na herstart intact terugkeren; dit is nu **NIET GETEST**.
- **Versheid herbeoordeeld zonder gast-/hosttoegang (3 december, GitHub-stand 21:00:52 UTC):** de eerdere match van AIfordable mirror-head en remote `main` gold alleen bij de fysieke pilot. AIfordable `main` is sindsdien verder gegaan tot `0def5139fc847dff83cfcc58a339179c60f42cf2`; de huidige SSD-mirror-head is tijdens deze beurt NIET fysiek gelezen en de exacte drift is **UNKNOWN**. Acht bestaande Fabric-spiegelkernbestanden en het Runner-MCP eenbronmanifest zijn bronmatig onveranderd ten opzichte van de oorspronkelijke proef. Een nieuwe, exact-doelgebonden read-only mount-/device-/Git-head-/integriteitscontrole is nodig vóór een eventueel afzonderlijk bevoegd uitgevoerde eenbronrefresh. Dit is geen doorlopend geplande spiegel; gebruik geen F34-activatie, brede remote-shell fallback of tweede scheduler. Zie de [actuele IIT-roadmap](../roadmap/IIT_INFRASTRUCTURE_INVENTORY_TOPOLOGY.md) en [IIT #431](https://github.com/Blacksp1d3r/runner-mcp/issues/431#issuecomment-7392450198).
- **Owners:** IIT/Runner-MCP #431 opslagpilot en optionele latere herstartproef; AIfordable #428 enige writer voor canonieke topology; Runner-Fabric I4 #1534 fysiek onafhankelijke back-up; F35/#341/#924 afzonderlijke runtime-/fleetuitvoering. Details en bewijzen in [IIT #431](https://github.com/Blacksp1d3r/runner-mcp/issues/431#issuecomment-7365869467). Geen klant-, host-identifiers, volume-GUIDs of private paden hier opgeslagen.
- **Hervatting:** na expliciet gecoördineerd onderhoud: bestaande exact-pinned read-only Windows SSD/VM-preflight en Linux mount-/Git-integriteitscontrole na werkelijke reboot; blijf `UNKNOWN` op unattended survival vóór de feitelijke herstart. Geen nieuwe operatoractie voor de al geslaagde eerste bron-/herstelproef.

## 2026-11-24 — IIT #952 v0.1.200 bounded self-TCP inode source MERGED; no original deployment

- [PR #1074](https://github.com/Blacksp1d3r/runner-mcp/pull/1074), source main merge `cb553c7089fe3706f1b24058096ca7addfa8d035`. The existing registered service→own PID/boot/startticks/netns guard now bounds a positive own socket FD inode→kernel TCP LISTEN correlation. Both FD/kernel and systemd/own-process snapshots double-check; UNKNOWN on any race or absent/incomplete evidence. No port/host/PID selector exposed; no new daemon, service manager, Agent Bus, F10 writer, remote tool or health check.
- Exact PR head `1ca18c688e49c26ba65949c433ab50d9234c6f95` all 3 official PR CI SUCCESS (Ruff/pytest, release gate, systemd, full demo, artifact, Ubuntu, attribution); source merge main CI `45426924394` RUNNING when docs branch prepared — verify terminal before asserting. Failure Museum entry extends existing `RMCP_662_MAIN_PUSH_CANCELLED_BY_DOCS_20261107.md` for prior 0.1.199 main validation CANCELLED (unproven cause); do not rerun old tests or label them green.
- Original physical four roles remain last owner-attested 0.1.196. v0.1.200 SOURCE ONLY / NOT INSTALLED. Actual original PID/socket ownership and loaded signed wheel remain NOT independently attested. Only original authority may activate fixed release with rollback. Real one-host-fact/Agent Bus/F10/two-AI read remains with Fabric #2084 and M6 #866. Do not create second collector or register observed ports as externally reachable.
- Canonical source: [IIT #952](https://github.com/Blacksp1d3r/runner-mcp/issues/952#issuecomment-7136243235). Status: `IIT_0200_SOURCE=MERGED_PR_CI_PASS`; `IIT_0200_PHYSICAL=NOT_DEPLOYED`; `IIT_LISTENER_LIVE_ORIGINAL=NOT_ATTESTED`; `IIT_F10_TWO_READERS=NOT_TESTED`.

## 2026-11-24 — IIT #952 0.1.199 self-process-to-registered-unit SOURCE MERGED; original host unchanged

- [Runner-MCP PR #1072](https://github.com/Blacksp1d3r/runner-mcp/pull/1072) merged to main SHA `243794d1533d49ac6c798e38ba0361622929dd06`, package source 0.1.199. Source-only change reuses existing ProjectRegistry alias→SystemdUserBackend.status with MainPID and own Linux procfs boot/PID/startticks/netns, before/after systemd+proc readbacks. No arbitrary PID or socket scan; internal observation only, not a new MCP tool or canonical fact. Concurrent process/namespace change or foreign unit MainPID => UNKNOWN; no systemd/other OS => UNSUPPORTED.
- Exact PR-head `1b5bc89a6e70516eff839669df7bb22afc2520ef` official 3/3 workflows all SUCCESS (Ruff, pytest, release gate, systemd, demo, artifact, clean Ubuntu and attribution). Check postmain acceptance separately; no fake green if still in progress. [Issue #952 receipt](https://github.com/Blacksp1d3r/runner-mcp/issues/952#issuecomment-7123623220).
- **Original live host remains earlier independent 0.1.196 four-role readback**; 0.1.199 NOT INSTALLED. Do not rerun 0.1.196 release cutover or change original Fabric/M6/SQL. Next IIT: existing allowed fixed listener/process inode evidence *on genuine source host*, otherwise UNKNOWN; never attribute configured health port or other process to self by inference. Source signing/loaded wheel #669; actual host fact→Agent Bus→F10 two-reader E2E #2084 and M6 #866 owners.
- Status: `IIT_0199_SOURCE_MERGED=PASS`, `IIT_ORIGINAL_0199_DEPLOY=NOT_PERFORMED`, `IIT_LISTENER_OWNER=NOT_ATTESTED`, `IIT_F10_2_AI_E2E=NOT_TESTED`.

## 2026-11-24 — IIT #952 0.1.198 registered-service observation MERGED SOURCE ONLY

- [Runner-MCP #1070](https://github.com/Blacksp1d3r/runner-mcp/pull/1070) merged at `c160b74b9cdfb53e1ecaf42b8425d02013966042`. Reuses the existing allowlisted `ServiceManager` and status backend for one internal `RegisteredServiceObservation`, not a new tool or systemd scanner. Present/active with UNKNOWN/UNSUPPORTED preserved; network health probe and service mutations are not called.
- Final PR-head `c2dd1664baddb3a52a04491f70d5f418b88f98b1`, all three official GitHub CI groups COMPLETED/SUCCESS. Post-main push CI check separately if not yet completed. Previous source 0.1.197 netns PR #1068 remains merged. **Original physical Runner-MCP still 0.1.196**, recovery preserved; 0.1.198 is NOT INSTALLED OR LIVE.
- Continue #952 only for the same registered service with owner-bound MainPID/startticks then namespace-aware actual listener, fail closed on missing information. Never attribute own-process netns to an unrelated systemd unit and never claim loaded wheel provenance from installed files. #669 handles loaded identity; #866/M6 handles SQL/heartbeat/ACK; Fabric #2084 is sole real F10 cache two-reader E2E owner. Zero host changes by this session.
- [#952 canonical evidence](https://github.com/Blacksp1d3r/runner-mcp/issues/952#issuecomment-7123314412). Status: `IIT_0198_SOURCE_MERGED=PASS`; `IIT_0198_ORIGINAL_HOST=NOT_INSTALLED`; `IIT_REAL_F10_2_READER_E2E=NOT_TESTED`.

## 2026-11-23 — IIT #952 PR #1068 MERGED (0.1.197 SOURCE ONLY); oorspronkelijke vierrollenrelease niet herhalen

- **Huidige main:** `2458b945c933f37a74beeb67f53d6a5e144c5a01`, package 0.1.197. Alleen eigen Linux /proc netwerknamespace-inode-label toegevoegd aan bestaande `read_current_linux_process` zonder vrije pad-/netwerk-/hostinspectie; UNKNOWN bij ontbrekend kernelbewijs, fail-closed bij PID-wissel, bestaande generation stabiel. Exact-head officiële PR/CI **ALL SUCCESS**, 17 synthetische modulefixtures lokaal PASS. Postmain push-validatie afzonderlijk verifiëren, niet aannemen.
- **Bestaande oorspronkelijke Runner-MCP:** 0.1.196 vier user-systemd-processen actief bewezen met behoud 0.1.88-recovery; exact 0.1.197 **NIET geïnstalleerd of geactiveerd**. Niet blind update/cutover/rollback herhalen. #669 in-memory signer/source-integriteit afzonderlijk nog niet bewezen.
- **Volgende IIT bronstap #952:** alleen vooraf canoniek toegelaten service/systemd, werkelijk service-proces en namespace-gebonden listener als read-only facts; bron/CI apart, originele hostenroll/live E2E door bestaande toegelaten eigenaar. #2084 beheert F10-ingest/get_facts, #866/M6 beheert topology/Agent Bus ACK, #924 beheert Fabric-update. Geen tweede registratie, controledaemon, tunnel, updater of CLI/env-admission.
- **Status:** `IIT_SELF_NETNS_SOURCE=MERGED`; `IIT_0197_HOST=NOT_DEPLOYED`; `IIT_F10_ORIGINAL_E2E=NOT_TESTED`. [PR #1068](https://github.com/Blacksp1d3r/runner-mcp/pull/1068) · [issue #952](https://github.com/Blacksp1d3r/runner-mcp/issues/952#issuecomment-7114087744).

## 2026-11-21 — #520 originele 0.1.193 rootactor + echte geauthenticeerde no-op: PASS, NIET HERHALEN

- **Oorspronkelijk AF-SVC-0003 bewezen:** owner-private SHA-gebonden rootactor 0.1.193 code-only geïnstalleerd met 0.1.189 en 0.1.188-backups retained; originele MCP user-service 0.1.188 ongewijzigd. Na aparte eigenaarstoestemming één verse oorspronkelijke client-call via bestaande nulargumententool incus_qualification_acl_revoke, actuele preflight, succesvol already_restored en MCP-audit; originele duurzame rootledger PASS_DURABLE_ALREADY_RESTORED, rootjournal PASS_DURABLE_AND_SEND; onveranderde exacte Incus ACL en geweigerde toegang voor aifordable-runner bevestigd. RMCP520_ORIGINAL_MCP_NOOP_CHAIN=PASS, RMCP520_OTHER_GUEST_ACTIONS=NONE. [Originele terminal-ACK](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7068085619).
- **Niet opnieuw:** geen tweede MCP no-op, geen nieuwe privilegeversie of installer, geen ledgerreset, geen geforceerde tijdelijke ACL-toekenning, geen herhaling van oude mislukte nonce of brede regressies. Rootactorfout op 0.1.189 historisch; 0.1.193 echte keten bevestigd.
- **Nog afzonderlijk:** een echte intrekking van een tijdelijke grant is niet getest; enkel na nieuwe eigenaarstoestemming en eigen herstel/negatieve verificatie. Workeractivatie is aparte taak, optionele extra hardening toekomstig. Centrale topology uitsluitend AIfordable AF-SVC-0003, geen nieuw beheersysteem.

## 2026-11-21 — #520 0.1.193 root-executor origineel PASS; géén post-update MCP-ACK

**Niet opnieuw installeren, preflighten of oudere no-op herhalen:** eigenaar heeft op oorspronkelijke LAB, als bevoegde beheerder, het voorbereide privé-operatorbestand met exacte checksum gecontroleerd, één gerichte preflight en één code-only `upgrade` gedaan. Resultaten: `RMCP520_0193_PREFLIGHT=PASS_READ_ONLY`, `RMCP520_0193_ROOT_ACTOR_UPGRADE=PASS_CODE_ONLY`, `RMCP520_0193_ROOT_ACTOR_ROLLBACK=RETAINED`, `RMCP520_ORIGINAL_MCP_SERVICE=0.1.188_UNCHANGED`, `RMCP520_EXISTING_SOCKET_AND_INCUS_ACL=UNCHANGED`, `RMCP520_ORIGINAL_CLIENT_ACK=NOT_REATTEMPTED`. Oude 0.1.189 en 0.1.188 actorbackups behouden. Nieuwe 0.1.193 rootactor blob `d96bb0722653940b8171167b3ea164aa78ad0b4c` door installer gepind, niet per externe 0500-readback onafhankelijk gehasht.

**Zelfstandige post-update read-only controle:** via reeds bestaande oorspronkelijke SSH-alias (geen nieuwe verbinding) zelfde originele MCP-PID en rootactorfilestatus 0500, beide herstelbestanden aanwezig, root-socket active, Incus exact basis-ACL, MCP zonder bearer antwoord 401. Deze afwijzing is geen functionele ACK. Historisch origineel cliëntverzoek op 0.1.189 faalde vóór ledger/helper in `root_context`; een nieuwe, authentieke no-op op 0.1.193 is nog **NOT_ATTEMPTED**.

**Volgende stap alleen met nieuw ownerbesluit:** behoud één originele geauthenticeerde nulargumenten-acceptatie onder actuele exact-base Incus ACL en geen-PENDING ledger, maximaal één aanroep, `already_restored` plus onafhankelijke rootjournal/ledger/ACL readback. Niet replays, geen extra service/relay/updater/auth, geen ongevraagde echte ACL-grant. Bestaande topology AF-SVC-0003 in de enige AIfordable-registry verwerken en handover bijhouden. [Owner/eigen readback #520](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7067488635). **#520 OPEN.**

## 2026-11-21 — #520 root_context diagnose en broncorrectie 0.1.193 afgerond; fysiek/ACK OPEN

- **REUSE:** originele LAB-rootactor 0.1.189 code-only geïnstalleerd, 0.1.188 rollback retained en oorspronkelijke MCP user-service 0.1.188. Centrale topology PR #963 gemerged. Eén basis-ACL-readback en precies één nieuwe originele authenticated clientcall uitgevoerd: preflight/auth PASS, resultaat niet already_restored, NO_RETRY. Rootjournal DENIED reason=runtime stage=root_context, vóór ledger/helper; geen werkelijke ACK. Herhaal niet de MCP-call en wijzig geen Incus-ACL.
- **SOURCE:** PR #1056 (https://github.com/Blacksp1d3r/runner-mcp/pull/1056) v0.1.193 MERGED f1c6570803177a6baa5008b0741f352ba8ca6d20, alle zeven CI-checks SUCCESS. Bestaande root-contextcode leest alleen de eigen initial-userns-inode, niet PID1. Geen uitbreiding van rootrechten of infrastructuur. Deze code draait nog NIET op originele LAB.
- **NEXT:** oorspronkelijke eigenaar kan na exacte actuele target-/rollbackadmission uitsluitend de bestaande rootexecutor code-only vervangen met bewaarde 0.1.189-backup; daarna onafhankelijke source/process/ACL/health-readback. Een nieuwe geauthenticeerde clientcall vraagt nieuwe afzonderlijke expliciete toestemming. Optionele latere hardening #1055; #520 OPEN, bewijzen in issuecomment 7065709588.

## 2026-11-21 — #866 M6 overdracht voor vervolg na v0.1.190 bronmerge

- **De originele fysieke toestand is 3 user-systemd + 3 cron**, niet 2/6 of 6/6. Nieuwe user-systemd rol `fabric-agent-qualification` werkelijk omgeschakeld met proces/flock-bewijs, vorige twee generaties gelijk; eigen herstelkopie aanwezig. Actuele voor volgende cutover laatst gemeten drie-cron SHA `0bdca80d508f7b0486b58f807d2216def8ecac96e81767fccc8f92923f934972`; vernieuw indien een andere actor de crontab aanraakte. Geen fysieke rol-4-afhandeling of reboot/rollbackproef.
- **Afbakening actual:** bestaande single system-tunnel na klein root-owned override heeft werkende loopback runtime-id, MCP-ready en controlplane recent authenticated en behoudt recovery. Externe topology-ACK ontbreekt. De SQL Relay is niet de separate AIfordable Control API: credential-bearing topology POST daarop gaf HTTP 403, GET API-schema/topology HTTP 404. Geen handgemaakte attestatie/nieuwe tunnel of forwarding van private machinecredentials.
- **Bron RELEASE KLAAR, GEEN LIVE UPDATE:** PR [#1047](https://github.com/Blacksp1d3r/runner-mcp/pull/1047) gemerged `abd4c7e74859f930112e990e4d552c6c97d881ff`, versie `0.1.190`, volledige officiële exact-head checks SUCCESS. Ownerprivate `RUNNER_MCP_TOPOLOGY_AUTHORITY_LOCAL=1` opt-in vervangt uitsluitend topology-refresh origin door vaste lokale Control API 8010, niet Agent Bus origin. Geen serverwijziging uitgevoerd door bronmerge; originele geïnstalleerde release is niet door GitHub bewezen.
- **Afhankelijkheden:** de andere AF227 eigenaar moet originele private Control API service daadwerkelijk starten na gepinde source fix voor eager `main.app` default-webhookimport; AF402 moet onafhankelijke echte unique-primary authority, geldig machineprincipal en private binding bevestigen. A7 eigenaar moet geïnstalleerde v0.1.190 met echte provenance/rollback leveren. Daarna live M6 topology-heartbeat met huidige 3-cron SHA, ownerprivate herstel en functionele nieuwe ACK. Zonder die voorwaarden **STOP ONLY HOST ACTUATION** maar werk onafhankelijke bron voort. Agent Bus CAS/consumerlease/queue/ACK eigen gate; `server` laatste via aparte primary-route. [#866 bewijs](https://github.com/Blacksp1d3r/runner-mcp/issues/866#issuecomment-7062070239); [AF227 root cause](https://github.com/Blacksp1d3r/AIfordable/issues/227#issuecomment-7062054532).

- **Laatste rol voorbereid in bron, NIET fysiek:** [#1051](https://github.com/Blacksp1d3r/runner-mcp/pull/1051) v0.1.191 merged `4ebf0dae` na zeven geslaagde officiële checks. De afzonderlijke final-primary-bronplanner controleert de enige servercron, vijf eerdere peerrollen en exact eigen rollbackobject; gebruikt bestaande `runner-mcp.service` en rolflock, levert nooit activeringsbevoegdheid. Vervolghardening [PR #1053](https://github.com/Blacksp1d3r/runner-mcp/pull/1053), bron **0.1.192**, MERGED `cb8845caf4c5409f62cce67dbcca7d8f5e047e05` na zeven officiële CI-checks SUCCESS: hergebruik bestaande cronconflictdetector tegen onbeheerde directe `serve`/`ensure-running`, normale vreemde cronregels behouden, geen nieuw beheer/activering. Geen nieuwe M6 host- of tunnelactie. Vervolg blijft in volgorde: AF227 nieuwe API release + werkelijke start, AF402 echte externe ACK en A7-qualified origineel v0.1.190 of nieuwere apart goedgekeurde bron voor rol 4; Agent Bus consumerlease/ACK voor rol 5; daarna primaire servercontrole/herstel voor rol 6. Fysiek 3/6.

## 2026-11-21 — #520 vervolg na bronmerge 0.1.189: originele actor-update nog NIET uitgevoerd

- **Herverbruik bestaand fysiek bewijs:** originele host-service `0.1.188` draait volgens laatste owner-boundaryreceipt; bestaande root socket/executor exact geïnstalleerd, NNP/caps/UID-map/cgroup/proc/Incus-basis-ACL gezond; root ledger ABSENT en geen geauthenticeerde root-ACK. De ENIGE echte nulargumenten origineel authenticated MCP-call is al gedaan en gaf `unavailable`; journaal `RMCP520_ROOT=DENIED reason=runtime`. Stop met herhalen van hostpreflights die onder dezelfde generatie nog geldig zijn, maar claim geen actueel bewijs bij procesdrift of latere mutatie.
- **Main/source:** PR #1046 MERGED als `41ca48c9a4e4aa5893821d4c86c4ef053b8ae875`, v0.1.189, actor Git blob `f11d97062474e508e1eda2421d25c62bb42d3506`, alle exacte CI incl. release-reservering PASS. 0.1.189 is **BRON ONLY** op originele LAB; niet verwarren met v0.1.188 serving. Rootactor blijft eerdere blob `1690bb14744b4aaeb2e88197fd828f696810446f` tot fysieke, onafhankelijke code-update readback.
- **Operatorpakket privé voorbereid, NIET gebruikt:** éénmalige exact-source/rootowner/script-unit/socket-pinned actor swap, behoud van byteidentieke 0.1.188 actorbackup; geen helper, Incus-ACL, MCP-aanroep, user-service-restart, unit of A7/Q7. Wrong-host STOP, AST en mock postrename failback lokaal getest; dit is GEEN echte hostclaim. Op werkelijke doelserver vóór mutatie user/PID/starttick, listener, geïnstalleerde bron, userns/NNP, authentieke root socket, policy/helper, ledger=absent en beide rollback releases verifieren; onverwachte mismatch => NO CHANGE. Losse eigenaarsgate voor privilegecode-update en aparte gate voor tijdelijke grant/revoke. [#520 canonical](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7061732213). **#520 OPEN.**

## 2026-11-21 — #520 NO_RETRY na root `runtime` vóór ledger; #1046 bron-only

- **Definitief laatst geldige fysieke bewijs:** originele 0.1.188 user-service, root socket en hardening blijven ongewijzigd; oorspronkelijke authenticated client riep exact EEN keer de nulargumentenrevoke aan en kreeg `unavailable`. De oorspronkelijke Incus ACL bleef exact basis; geen root ledgerrecord, geen `PENDING`, geen `DURABLE`, geen `SEND`, rootjournal `DENIED reason=runtime`. Bestaande host-readonly-grensinspectie bevestigt bron/unit/policy/helper/cgroup/procreads en ledger-directory `MODE_OK` BUITEN de systemd-instance. Niet verwarren met geslaagde sandbox-/root-helperactie.
- **Vervolg, GEEN HOSTMUTATIE:** bron-DRAFT [#1046](https://github.com/Blacksp1d3r/runner-mcp/pull/1046) voegt uitsluitend vaste, secretvrije pre-ledger fasecodes toe. CI, bronreview, nieuw release-versienummer en later afzonderlijk exact rootactor-binary-update/rollback bewijs. Pas bij gekwalificeerde fysieke herstelaanpak een afzonderlijk geautoriseerde vervolgaanroep. NO_RETRY op 0.1.188. Geen ACL-grant, unitrestart, sudo-omweg, nieuw relais, SQL/A7/Q7/VM-acties.
- [Root host boundary issue-evidentie](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7061028795). #520 OPEN.

## 2026-11-21 — #520 vervolg na 0.1.188 serving, één originele no-op als volgende stap

- **Fysiek owner-resultaat:** oorspronkelijke `aifordable-lab` service AF-SVC-0003 draait na same-unit cutover bronversie `0.1.188`, nieuwe PID **NEW_SERVING_GENERATION**, NNP/capabilities PASS; root socket, bestaande Incus-basis-ACL, 0.1.186 byte-identieke drop-in rollback en 0.1.185 herstelkandidaat behouden. Dit is hostbewijs, NIET het geauthenticeerde MCP-ACK. Bedieningsroute blijft originele, geen verbonden andere v0.1.88 instance.
- **Volgende strikt éénmalige aanroep:** hergebruik de bestaande echte private `read_private_runtime(default_config_dir())` / `LocalMCPClient(LocalMCPConfig(...))` van geïnstalleerde 0.1.188, exact loopback poort 8000, alleen `incus_qualification_acl_revoke` met `{}`. Eerst alleen relevante actuele PID/userns/cgroup, root socket, gewone Incus-basis-ACL, negatieve owner socket access, geen bestaande root PENDING. Daarna slechts 1 tool-call en volledig gescheiden root-ledger/journald + oorspronkelijke MCP private audit/ACL/security readback; STOP en NO_RETRY bij onzeker of DENY. Het operatorpakket is voorbereid, **niet uitgevoerd**; operator hoeft vorige stages niet opnieuw te draaien. Geen tijdelijke grant/revoke zonder afzonderlijke tweede eigenaarstoestemming, geen A7/Q7-migratie. [Bewijs](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7060697238). #520 OPEN.

## 2026-11-21 — #520 na `PASS_SOCKET_ONLY`: vervolg 0.1.188

- **Eigenaarrapport exact doel:** `RMCP520_ROOT_INSTALL=PASS_SOCKET_ONLY`, `RMCP520_ORIGINAL_MCP_SERVICE=UNCHANGED`, `RMCP520_EXISTING_HELPER_AND_INCUS_ACL=UNCHANGED`, `RMCP520_ORIGINAL_CLIENT_ACK=NOT_ATTEMPTED`, `RMCP520_MCP_SOURCE_0188_CUTOVER=NOT_PERFORMED`. Root socket/executor installed; no claim that root action or ACK was executed. Serving original = previously physically attested 0.1.186, previous 0.1.185 owner-private recovery kept.
- **Source:** PR #1040 final exact-head CI PASS, squash commit `b987b22ea071ac969330edf95568d4b14409ad06` on main. Earlier statements claiming draft/unmerged are historical only.
- **Next operator sequence:** do not repeat old socket installation/preflight or manually modify sudo/userns. First stage the pinned 0.1.188 source into a separate private slot using repository official install.sh, check installed module+socket path and original active generation unchanged. Then swap ONLY the original user's exact existing runner-mcp.service drop-in launcher with a newly preserved byte-identical rollback; restart same user unit, check fresh PID/port/NNP/userns and retain original socket; automatic restoration on failure. One private single-use operator script was locally syntax/synthetic swap-reviewed but **NEITHER stage nor activation on LAB has been performed**. Then perform one original authenticated zero-arg MCP `already_restored` and independent ACL/ledger/audit/negative-access/deny/replay and recovery acceptance. Separate second authorization for real grant/revoke. [Issue evidence](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7060609513).
- **Boundary:** preserve existing AIfordable topology, other six Incus guests, Q7/A7, service NNP=1, old root-helper; connected other Runner-MCP is not AF-SVC-0003. #520 OPEN.

## 2026-11-21 — #520 actuele overdracht: eigenaarstoestemming, bronfix en hostgate

- **Besluit:** JA voor de vaste root-owned socket + eenmalige executor + private ledger op oorspronkelijke AF-SVC-0003 **na** exacte doelproces-, bron-, recovery- en hostcanarygrenzen. GEEN tijdelijke Incus-ACL-grant, Q7/A7-gast-/bevoegdheidswijziging, versoepeling van userns/NNP of generieke sudo-route. Oudere passages die 'installatiegoedkeuring ontbreekt' zeggen zijn historische pre-approval snapshots. Canoniek issuecomment #520/7060181259.
- **Herbruikbaar fysiek bewijs:** operator-rootreadback 20 november koppelde PID106731 aan geïnstalleerde v0.1.186-venv/bron en bewaarde 0.1.185 recovery; recentere originele procesreadback op 21 november bevestigde PID106731/startticks 75515291, oorspronkelijke user-unit en TCP :8000. Oorspronkelijke root-check is niet onnodig herhaald. Later sudo via beperkte remote bedieningsroute werd vóór uitvoering geweigerd; geen omweg. Toekomstige hostmutatie alleen bij geldige generatie én werkelijk bevoegde terminal/first-party ownerroute.
- **Bron:** dezelfde PR #1040 is conflictvrij met upstream #866 gemerged via tweeouderige commit f1703a6c; geen #866-wijziging verloren. Ruff-fixes op b108d344. Op die codehead Python3.12 5082 passed, release-reservation, disposable systemd-user, registry en Ruff PASS; volledige validatie faalde uitsluitend op een extra EOF-lege regel in nieuwe synthetic test. Die EOF-regel is in deze commit verwijderd; exacte nieuwe volledige CI moet slagen voordat bronmerge. Clean Ubuntu en attributie op b108 PASS. Rootactorcode ongewijzigd door de lint/EOF-correcties.
- **Fysiek:** root socket/executor NIET geïnstalleerd; oorspronkelijke MCP-dienst/root-helper/Incus-ACL en zes gasten ongewijzigd. Root-installatie geblokkeerd op ontbrekende bevoegdheid binnen verbonden remote route en voor live-installatie nog noodzakelijke onafhankelijke hostcanary en rollback-readback. Geen live originele authenticated MCP-noop, replay, DENY, root-ACK of real grant/revoke. Afzonderlijke tweede eigenaarstoestemming voor grant/revoke vereist. #520 blijft OPEN tot volledige oorspronkelijke acceptatie.

## 2026-11-21 — #520 original LAB current target STOP and main reconciliation

- **Original target / readonly**: `aifordable-lab` as `gerard` original `runner-mcp` PID=106731, generation start_ticks=75515291, matching original user unit and loopback :8000 process argv; system Python 3.12.3, old sealed root helper PRESENT and new root socket ABSENT. Exact executable symlink not readable in user context; imported live runtime Python/release identity and refreshed recovery NOT_ATTESTED; no host change. Read-only `sudo -n readlink /proc/106731/exe` not invoked: Desktop Commander blocked command before execution with `INVALID_ARGUMENT`, `sudo is in blockedCommands`. No other host or shell bypass permitted.
- **Source**: draft PR #1040 synchronized content of two upstream main commits for #866; no main content overwritten in both handovers, roadmap dependencies and upstream autostart tests. PR head prior handover update `384150b4cb52a300817fec66ae45b89aaa5eb060`, still two commits behind main in history; do not call rebased/mergeable. 67 targeted source-only tests from pinned code previously PASS; full exact-head Python3.12/Ruff/project CI missing; reviewer gate missing.
- **Next safe action**: owner-authorized read-only original-service process executable / installed import release / rollback evidence, then full source CI on approved isolated path; explicit **separate** permission for privileged root socket/executor installation; separate later grant/revoke. Existing Runner-MCP current server, original helper, Incus socket ACL, guests, Q7/A7 unchanged. [Canonical #520 comment](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7046409564). #520 OPEN.
**#866 M6 NEXT GATE (2026-11-20):** niet opnieuw lokale PID of receipts onderzoeken (beide PASS). Eerst originele relay/control-owner autorisatie voor echte queued/claimed/consumer-lease en een bewezen claim-freeze/drain + Q7/A7-overleg; oude worker heeft random `consumer_id`, een nieuwe processtart krijgt andere ID, oude lease kan opvolger tijdelijk blokkeren. Geen SQL-issuer of andere gekoppelde MCP-instantie als substituut. Exact huidige vierrollenrollback van derdeniveau heeft synthetische regressie [PR #1041](https://github.com/Blacksp1d3r/runner-mcp/pull/1041) MERGED/6 checks PASS; fysiek rollback, nieuwe ACK en reboot nog NIET GETEST. Live 2/6. Details en Failure Museum in [#866](https://github.com/Blacksp1d3r/runner-mcp/issues/866#issuecomment-7045564087).

## 2026-11-21 — #520 original-source AF_UNIX negative peer test 67/67 PASS

- Source-only draft [PR #1040](https://github.com/Blacksp1d3r/runner-mcp/pull/1040): additional Linux AF_UNIX integration test with real `SO_PEERCRED` and deliberately wrong owner UID; original root-executor rejects before any helper/ledger use, fixed client returns unavailable. New source commit `41cc9da3ae06fcfd0c2ade46af0bc7d0eea042c2`, exact Git test blob `e0242492b6d99ba784d4b52fb48881e85e1beda1`.
- **Sandbox independent recheck:** 67/67 targeted exact-source pytest PASS (50 root actor, 15 client, 2 AF_UNIX integration) using Python 3.13.5/pytest9.0.2. Python3.12 AST grammar parse 5/5 PASS, `compileall` PASS; no Python3.12 interpreter installed in isolated sandbox, so 3.12 runtime and full project CI/Ruff NOT_ATTESTED. systemd template syntax `systemd-analyze verify` exit0, NOT a live unit.
- **Unchanged:** actual original AF-SVC-0003 Runner-MCP 0.1.186 service, userns/NNP, existing root helper, Incus ACL and six guests. No new privileged socket or actor, no ACL grant/revoke. Original production-client ACK and exercised rollback/reboot still NOT_ATTESTED.
- PR #1040 remains OPEN DRAFT and unmerged, currently two main commits behind (including tests and handover). Before new host-root installation obtain separate explicit owner approval after exact-target runtime/recovery qualification; before a real ACL grant obtain separate approval. Canonical evidence kept in [#520 existing comment](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7046409564).
## 2026-11-21 — #520 exact-blob socket protocol regression 66/66 PASS

- **New source**: `tests/test_incus_acl_local_socket_integration.py` in draft PR #1040 commit `b77a912297944f5cd3d25aed62f28367aa8bd354`; verifies real local AF_UNIX communication between the existing fixed client and original root-executor source (only privileged peer/helper boundaries synthetic). 2 correlated calls, 1 simulated helper action, fsynced PENDING→PASS and proper bounded ACK replay.
- **Actual exact Git-blob pytest**: new integration blob `776770724af753c1e87919b4bec56a822e78e5e1` plus previously pinned 5 source blobs. Isolated Python3.13.5 pytest9.0.2 **66 passed**; no host or Incus changes. Systemd unit templates parse offline, root socket has not been installed.
- **Remain STOP** until full source CI/Ruff/Python3.12 parity/independent review and explicit owner approval for privileged actor installation; later extra approval for grant/revoke. Original client-host live ACK, rollback/reboot not tested. [Canonical #520 evidence](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7046409564). #520 OPEN.
## 2026-11-21 — #520 exact-blob root + client test execution 65/65 PASS

- Targeted **real pytest** using exact five verified Git blobs from draft PR #1040 `84ae52548bfb79b396bcf0b1d7adef8593df6bd0`: 50 root-executor tests + 15 fixed socket-client tests = **65/65 PASS** using CPython 3.13.5 / pytest 9.0.2 in a transient, isolated non-LAB sandbox. Four .py files compile; root socket + root template rendered syntactically `systemd-analyze verify` exit 0. This proves isolated source tests, NOT a root systemd lifecycle.
- Blob hashes, source-transfer details, scope and unchanged host noted in the single [#520 canonical progress comment](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7046409564). No duplicate topology/inventory or deployment.
- Still **NOT_ATTESTED**: official full project CI/Ruff, original Python 3.12 runtime parity, independent reviewer, original MCP→real root-executor ACK, installation, ACL grant/revoke and reboot/rollback. Keep draft PR open; no merge/installation without separate explicit human authorization.
## 2026-11-21 — #520 original LAB exact namespace and root socket group parity

- **Physical original AF-SVC-0003 read-only evidence**: serving `runner-mcp` process PID 106731 (the original qualified 0.1.186 generation); NNP=1, four capability sets =0; host-bound `/proc/106731/uid_map` and `gid_map` both exactly singleton `1001 1001 1` (host-root UID/GID not mapped). Host `getent` resolves the existing original owner and primary group as `aifordable-runner` 1001; `/run` root:root mode0755. No live change.
- **Draft source-only PR #1040:** root actor now rejects any deviation from the exact singleton UID/GID mappings before helper admission; 5 synthetic test cases added (source commits `4b73f375a76eedcca7aaad889f75762bf4dde25e`, `8a0deaa193902ea912c6119affc1e629c55bbf0d`). Template `SocketUser=root`, `SocketGroup=@SERVICE_PRIMARY_GROUP@`, `SocketMode=0660` can bind to current existing group; no new group or auth. This is **NOT** a live socket installation or executed test.
- **Unresolved:** exact-PR-head Python pytest/Ruff and independent review (no GitHub workflow runs), root systemd actor/socket functionality under original userns, original-client authenticated ACK, real ACL grant/revoke and independent journal/rollback/reboot. Existing LAB service/helper/Incus/6 guests unchanged. Draft PR open; distinct explicit owner approval required for root install and later ACL grant/revoke.
- Existing canonical evidence: [#520 existing progress comment](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7046409564); topology is the original AIfordable registry, no second registry.
## 2026-11-20 — #520 source-capability parity on original serving process (READ ONLY)

- Draft [PR #1040](https://github.com/Blacksp1d3r/runner-mcp/pull/1040) gained source guard for all `CapInh/CapPrm/CapEff/CapAmb` sets and three negative synthetic test cases (source commits `6efd40a`, `29005f3`), preserving original NNP and service user namespace. 12/12 source-static consistency checks PASS; **NOT** pytest/CI.
- **Actual original AF-SVC-0003 process** read-only: previously bound PID/service generation and exact original user-unit still matched; original uid/gid and four capability fields were checked in `/proc`; all `CapInh=CapPrm=CapEff=CapAmb=0`, `NoNewPrivs=1`. No privileged changes or mutable tools. [Canonical sanitized owner evidence](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7046409564).
- This observation attests current source-admission compatibility only; new root-executor not installed, no original MCP-client root ACK, no grant/revoke, no CI on current PR head. Existing `0.1.186` service/old `0.1.185` recovery unaffected.
- Further work: exact PR-head pytest/Ruff on qualified isolated own runner, independent review, then separate owner permission for new root-installed systemd socket/actor; later separate permission for real temporary ACL grant/revoke. Keep PR DRAFT and issue #520 OPEN.
## 2026-11-20 — #520 cached PASS blocked by unresolved PENDING

**Bronstatus:** [Runner-MCP PR #1040](https://github.com/Blacksp1d3r/runner-mcp/pull/1040) DRAFT; #520 OWNER-rule comment 7044318943 unchanged. New executor source globally blocks any cached PASS ACK when any unrelated ledger PENDING remains; added explicit no-helper/no-ACK regression. Fixed source+test changes in commits 977445bef61bf493135b5c48687232fad08d6c5b and 16f3cd53a002d44ae09803df34b0e7d02ce41591.
**Evidence:** isolated manual-copy Python decision microtests 6/6 PASS (NOT exact-head pytest or official CI). First-party connected MCP is v0.1.88, NOT original LAB 0.1.186; its source-preflight for runner-mcp returned INVALID_ARGUMENT, so no invalid-origin test was started. Public raw source acquisition for local container blocked; exact PR suite remains NOT_ATTESTED.
**No changes on server:** original NNP/userns/PID, helper, systemd, Incus ACL, six guests and rollback unmodified. No new rootactor permission approval and no ACL grant approval. No GitHub Actions run started. Source PR still DRAFT; #520 OPEN.
**Next:** qualify exact PR-head isolated test source via existing first-party control path, run targeted regression suite and review. Do not merge, install or grant without independent gates and explicit owner approval.
## 2026-11-20 — #520 draft #1040 root-owned IPC and post-action peer revalidation (SOURCE ONLY)

Owner instruction and evidence: [canonical #520 progress](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7046409564).
Latest source-only design owns the new systemd IPC inode as **root** with mode 0660 and the original owner PRIMARY GROUP; real target GID mapping/permissions NOT ATTESTED. Root actor rechecks original pid/cgroup/NNP/CapEff/Groups before and after fixed revoke under locked ledger, distinguishes replay journal and rejects stale ACL ACK, short read/write, crash/PENDING and foreign peers.
20 static repo-contract checks passed; exact-PR-head CI/Python pytest and real systemd canary NOT RUN/NOT ATTESTED (no workflow runs visible on queried head). Synthetic isolated Linux SO_PEERCRED and AF_UNIX base xattr semantics passed but are NOT LAB evidence. CI source download to sandbox unavailable; no remote-shell substitute.
LAB previously proven original v0.1.186/rollback reserved; no new service, Incus, ACL, userns/NNP, A7/Q7 or guest mutation. PR DRAFT; no merge/deploy. Distinct owner approval needed before installing any new host-root executor; separate approval for real ACL grant/revoke. #520 OPEN.
## 2026-11-20 — #520 opvolging PR #1040: gecorrigeerde bron, GEEN productieactivatie

**Canonieke eigenaar:** [issue #520, bestaande voortgangscomment](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7046409564).
Een synthetische pytest-collectiefout door een verkeerd gekoppelde `parametrize` is in de bestaande PR opgelost.
Het vaste nieuwe AF_UNIX-client/socketpaar gebruikt nu een enkel path rechtstreeks onder root-beheerd `/run`; een servicebeschrijfbare tussenmap mag de serverack niet kunnen nabootsen.
Peer groeps-/capability-grens, ACL-generatiegevoelige replay-denial, onderbroken client-ACK en ledger-fsync zijn aangevuld met gerichte bronregressies.
**PR #1040 blijft DRAFT; exacte nieuwe CI ONBEKEND/NOT_ATTESTED.**
Een geïsoleerde syntactische systemd-analyse (niet op originele LAB) is PASS voor de twee templates, niet een root-/socket-/setfacl-/runuser-canary.
Originele server/fysieke versie, bestaande root-helper, Incus-ACL, gasten, NNP/userns en herstelbestanden zijn NIET GEWIJZIGD. Geen merge, service-installatie, grant of fysieke ACK.
Volgende stap: actuele exact-head CI en onafhankelijke securityreview, vervolgens afzonderlijke eigenaarstoestemming voor de nieuwe privileged unit/installatie; pas daarna gecontroleerde fysieke acceptatie. Een echte ACL-grant vereist een tweede aparte toestemming.
## #520 — 2026-11-20: vaste host-root-aanroep, draft/veiligheidsgrens

**Hergebruik, niet herhalen:** oorspronkelijke AF-SVC-0003 0.1.186 en 0.1.185 rollback-kopie; geïnstrumenteerde `root_invalid`/UID-map+NNP-oorzaak; vaste geïnstalleerde roothelper, aparte operator no-op, exacte basis-ACL en geweigerde gewone gebruiker. Vandaag uitsluitend read-only fysieke root-executor-inventaris: onafhankelijke A7 systemd-tick is niet geschikt als generieke of Incus-aanroep en geen bestaande geschikte host-root-aanroep is fysiek bewezen. Geen bestaande service gewijzigd.

**Nieuw SOURCE ONLY:** [draft #1040](https://github.com/Blacksp1d3r/runner-mcp/pull/1040), kandidaat 0.1.188. Nieuwe, nog niet geïnstalleerde eenmalige systemd AF_UNIX root-executor gebruikt bestaande root-private helper/policy; alleen exacte actie, SO_PEERCRED, vaste unit/PID, duurzame fsync replay/ACK en alleen bounded output. Synthetische regressies/CI en onafhankelijke review verplicht; niet als live PASS beschouwen.

**Volgende eigenaarshandeling:** eerst bron-HEAD CI/testproblemen oplossen en beleids-/unitreview; daarna afzonderlijke expliciete toestemming voor root-installatie met root-owned bron-SHA, root-only ledger en uitsluitend vaste socket; oorspronkelijke MCP- en Incus-isolatie intact. Grant/revoke vergt latere aparte goedkeuring. Echte oorspronkelijke client no-op/replay/audit/rollback/host-reboot **NOT TESTED**. #520 OPEN. Geen herhaling A7/Q7/RF999.

## 2026-11-20 — #866 M6 vervolg na source-only fix

**Reeds gedaan, niet herhalen:** PR #1037 merged naar `main 277f7cfdcea3e31477c9350f15b0c357f2304283` (0.1.187; 7/7 CI PASS), sourcecontract voor 2+ systemd peers, zonder hostmutatie. Live oorspronkelijke 2 systemd / 4 cron. **Volgend onafhankelijk werk:** fysieke derde-rolcontrole pas na afstemming Q7/A7 en bewijs dat Agent Bus geen in-flight claim of onopgelost resultaat heeft; andere optie topology-heartbeat alleen na herstel van bestaand tunnel-healthcontract, primaire server als laatste vanwege grotere impact. Bij elke cutover actuele vierrollen-cronrollback, exact één rolautoriteit, proces/lock/ACK en originele systeemstatus apart bewijzen. Oude zesrollenrestore nooit blind terugzetten. Reboot en rollbackacceptatie blijven NIET GETEST. [Canoniek #866](https://github.com/Blacksp1d3r/runner-mcp/issues/866#issuecomment-7043888936).

## 2026-11-20 — #520 original live Runner-MCP 0.1.186, manual cutover PASS

- Exact merged candidate `9d393c06599d57093d8d02035ecd973052abbf9b` was independently installed in a distinct inactive 0.1.186 slot, then operator activated the **same** original LAB Runner-MCP user-systemd service with original listener and NoNewPrivileges preserved. The physical receipt reports `RMCP186_CUTOVER_PREFLIGHT=PASS`, `RMCP186_ROLLBACK_COPY=PASS`, `RMCP186_ACTIVE_VERSION=0.1.186`, `RMCP186_NEW_PID=106731`, `RMCP186_SERVICE_AND_PORT=PASS`, `RMCP186_NNP_PRESERVED=PASS`, `RMCP186_OLD_RELEASE_RETAINED=PASS`, `RMCP186_ROLLBACK_READY=PASS`, `RMCP186_CUTOVER=PASS`, `RMCP186_MCP_CALL_EXECUTED=FALSE`, `RMCP186_HELPER_CALLED=FALSE`. Prior 0.1.185 slot and byte-identical unit rollback copy retained; rollback NOT exercised. Canonical AIfordable AF-SVC-0003 topology update source PR AIfordable #924. [Physical owner proof](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7031772104).
- **Next:** at most one original-client authenticated `incus_qualification_acl_revoke` no-op on the serving 0.1.186 process, only after confirming existing three-row base ACL and owner negative access. Correlate one fixed `stage=admission detail=...` service journal record, preserving identical caller result. No rereun of standalone owner-user lstat PASS, no new sudo privilege path or systemd relaxation. The transport is still `unavailable` unless physical outcome proves otherwise; no VM/ACL mutation claimed.

## 2026-11-20 — #866 systemd-migratie handover na M5: 2/6 VOLTOOID

**Behouden live mixed mode:** `github-watcher` + `completion-watcher` user-systemd, beide enabled/active op fysieke eigenaar en onafhankelijk één proces per rolgroep; `server`, `topology-heartbeat`, `agent-bus-worker`, `fabric-agent-qualification` blijven cron. M5 owner-uitvoer: all gates PASS, alleen completion-cronregel verwijderd, oorspronkelijke rol-lock overgenomen, 265 notifier-deliveries behouden, vijfrollen-prestate-herstelreceipt behouden; `M5_CUTOVER=PASS_MANAGER_TRANSITION`. Nieuwe echte notificatie-ACK, fysieke reboot, reële rollback NIET GETEST. Topology blijft functioneel WAIT wegens ontbrekende bestaande tunnel-healthbinding; bestaande systeem-tunnel ongemoeid. Agent Bus en Fabric-kwalificatie zijn bij `execve` Runner-Fabric-processen (`agent-bus-run` / `agent-serve-qualification`): exacte hostmeting ziet één elk, niet foutief nul op de originele CLI-argv. **Volgende stap:** onafhankelijke functionele baseline en eigenaarscoördinatie voor een derde rol; bij rolgebonden rollback alleen de meest recente *vierrollen* crontab terugbrengen en nooit originele zesrollenbron blind herstellen. Verboden: algemene autostart-reconcile/install/remove en parallelle eigenaarwissel. [Canoniek #866](https://github.com/Blacksp1d3r/runner-mcp/issues/866#issuecomment-7031767899).

## 2026-11-20 — #520 exact admission subreason on existing MCP transport (0.1.186 SOURCE ONLY)

Owner-qualified original `AF-SVC-0003` runs 0.1.185 and recorded one authenticated `incus_qualification_acl_revoke` result `unavailable`, with the existing journal `stage=admission`; independent same-owner installed Python checks for all root-owned directory/helper stat conditions returned PASS. The latest repeated operator result is the **same** owner-user preflight and is not evidence of a new server or process-thread probe. No call success, privilege transition, ACK or VM action is claimed.

This candidate changes only the already-installed `incus_acl_cleanup_transport.py` gate: preserve the original fixed `sudo` argv and fail-closed public response; on admission denial log the first *bounded enumerated condition* privately (`caller_root`, one of four fixed directory-type/owner/writeability/inaccessibility classes, or helper file mode/type/link/inaccessibility). No raw stat values, paths, credentials, error messages or new root path. Regression tests cover conditions and that denied calls never invoke sudo. Version metadata aligned for 0.1.186; source-only PR, **not installed on original host**.

**Next useful action:** finish all exact-head official CI and merge only if green, then reuse the existing original-owner inactive installer and same-unit rollback procedure; obtain at most one bounded authenticated MCP result and its scoped journal subreason, not the prior repeated independent owner-user stat checklist. If status stays `unavailable` with an unchanged original NNP=1 process, handle only the pinpointed root cause or leave #520 open. The separately approved host ACL-helper and original 0.1.185 continue untouched.

## 2026-11-20 — manual original LAB Runner-MCP 0.1.185 LIVE; prior 0.1.184 rollback retained

**Operator-attended original target proof:** exact source-only candidate 0.1.185 at merged revision `f10919a1e789fd0302e5cb85bd1e296345ecca14` was independently installed in the existing private inactive release slot. Original service 0.1.184 stayed untouched during stage: `RMCP185_STAGED=PASS`, `RMCP185_ACTIVE_0184_UNCHANGED=PASS`. Then existing original user-systemd service switched once under the same manual operator path: `RMCP185_CUTOVER_PREFLIGHT=PASS`, `RMCP185_ROLLBACK_COPY=PASS`, `RMCP185_ACTIVE_VERSION=0.1.185`, `RMCP185_NEW_PID=105957`, `RMCP185_SERVICE_AND_PORT=PASS`, `RMCP185_OLD_RELEASE_RETAINED=PASS`, `RMCP185_ROLLBACK_READY=PASS`, `RMCP185_CUTOVER=PASS`, `RMCP185_INCUS_TOOL_NOT_CALLED=TRUE`. No automated A7, no new service or auth. [Physical owner receipt](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7030771622). AIfordable `AF-SVC-0003` is the single canonical infrastructure entry.

**Boundary:** This proves active 0.1.185 on original LAB with retained 0.1.184 previous release; it does not prove exercised rollback or functional Incus ACL MCP tool/ACK, which remains `unavailable` and is owner-deferred. Do not re-run the earlier 0.1.184/0.1.185 installs or mutate A7, Q7 or the protected instances. Continue later normal releases using same inactivate/stage/check/cutover with independent exact target evidence.

## 2026-11-19 — #520 original LAB OS isolation restored, managed MCP call still unavailable

- **Physical original-owner receipt:** original Runner-MCP 0.1.184 service was restored from experimental `NoNewPrivileges=no` to the original `NoNewPrivileges=true` after two authenticated original-client `incus_qualification_acl_revoke` attempts returned audited `unavailable`. The second attempt also failed with NNP=0; neither is execution/ACK proof. The one temporary service drop-in alone was removed and same original user-systemd unit restarted: `SECURITY_ROLLBACK_PREFLIGHT=PASS`, `SECURITY_ROLLBACK=PASS`, `NNP_RESTORED=1`, `RELEASE_0184_UNCHANGED=PASS`, `SERVICE_AND_PORT=PASS`, `ACL_UNCHANGED=PASS`, `OWNER_ACCESS_DENIED=PASS`. Exact fixed sudoers rule and original root-only helper remain installed; no new ACL grant, Incus or worker action. [#520 owner receipt](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7022774903).
- **Source/runtime boundary:** the original static user-systemd unit sets `NoNewPrivileges=true`, while the existing managed tool invokes an exact `sudo -n` command directly from inside that same process. NNP blocks setuid privilege gain. A temporary whole-service NNP=0 override did not restore the capability; no contemporaneous accepted sudo journal entry was observed for either failed MCP call. The `lstat(/proc/PID/root)` error was in a one-shot diagnostic; direct `/` preflight passed. Do not repeat the original 0.1.184 cutover, helper install, RF999 lifecycle, or MCP calls without a new bounded plan. Keep #520 OPEN.
- **Next:** qualify the original unit's effective process sandbox and the existing first-party privileged owner/actuator boundary without creating another daemon, relay, tunnel or auth system. Retain whole-service NNP=1; no general privilege waiver. Distinguish completed manual helper no-op from the still-unavailable managed MCP result. No production activation/ACK is attested.
## 2026-11-19 — #520 real original LAB MCP 0.1.184 manual cutover PASS; fixed sudo/MCP call next

- Reuse physical owner [#520 cutover receipt](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7017588782): actual `AF-SVC-0003` user-systemd service switched from bound 0.1.38 to exact separately staged source `0c252eb8202f35c70d51aba155fb959d33c5b10b` / 0.1.184; new process and same listener PASS; old candidate and matching rollback drop-in preserved. Staging and cutover are **DONE, do not rerun**. No independent exercised rollback.
- Installed 0.1.183 root-owned fixed ACL recovery helper/no-op PASS remains reusable; no retest of helper installer, temporary ACL grant or #999 disposable VM lifecycle.
- One remaining first-party gate: root-owner independently admits only exact `/usr/bin/python3 -I -S` root helper argv for the service principal via existing sudo policy; verify visudo, old-baseline custody, and denied-by-default behavior. Then one authentic original-client zero-argument MCP invocation and negative socket access/ACL readback. No general sudo shell, new controller/relay/updater/auth, A7/Q7 or Agent Bus modification. `MANAGED_RUNTIME_INTEGRATION=NOT_ATTESTED`; #520 **OPEN**.

## 2026-11-19 — #520 fixed root helper live no-op PASS; managed MCP tool 0.1.184 SOURCE ONLY

- Original operator installer checksum PASS; exact static `0500` root-owned helper and `0600` root-private policy INSTALLED, helper already-restored no-op PASS, socket/ACL unchanged, owner Incus access denied, original MCP service generation unchanged. Reuse [issue #520 receipt](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7015845039); **do not rerun installer or RF999**.
- [PR #1027](https://github.com/Blacksp1d3r/runner-mcp/pull/1027) merged source 0.1.184, exact fixed sudo command, parameterless authenticated MCP tool, bounded status/audit and synthetic negative tests; all exact-head CI SUCCESS incl. 5,016 tests and 108-tool catalogue. No original MCP update, no exact sudoers permission or managed call/ACK proved.
- Remaining single next gate: requalify original serving process/source and unchanged rollback under existing A7 owner, then approve only exact fixed OS helper command and test authentic original-client **no-op**; actual time-bounded revoke/grant test requires a separately approved bounded campaign. Until then #520 OPEN and `MANAGED_RUNTIME_INTEGRATION=NOT_PERFORMED`. AIfordable #227 customer job/ACK, Q7 and A7 remain owned elsewhere; do not create another management plane.

## 2026-11-19 — #520 latest correct helper 0.1.183; install gate remains WAIT

- **Reuse:** `0.1.182` original standalone root-helper source/CI is complete; later [#1025](https://github.com/Blacksp1d3r/runner-mcp/pull/1025) was merged `b8a87c5fb896fb986c6c75e657cfdc646ec7b949` as `0.1.183` to use the existing exact row-set ACL parser at final readback instead of order-sensitive text; official CI all SUCCESS. Installed helper source blob `3baad08259b67696796e80289f683ca1ca2ac66c` is currently GitHub source ONLY.
- **Physical original LAB operator receipt:** latest `RMCP520_ACL_CLASS=EXACT_BASE`, three base entries, no mask/named users/named groups, `RMCP520_NO_CHANGES=TRUE`; previous in-order `DIFF_STOP` was inconsistent but does not independently prove a permission change. Prior owner write-access denied and same MCP PID/startticks receipt remain valid, helper/policy slot ABSENT.
- **Next and sole open gate:** fixed root-owned 0500 code/0600 private binding installation on actual authorized host, current parent/Python/runtime/source and rollback checks, read-only + bounded no-grant test, and only then existing control-path integration. No generic sudo, new daemon/auth/controller, Q7/A7 or repeated RF999.

## 2026-11-19 — #520 root ACL helper source merged; target-only install gate still WAIT

- **DONE source:** Existing #520 PR [#1023](https://github.com/Blacksp1d3r/runner-mcp/pull/1023) merged `65f9dd9ced24c334e9ada06c830447862af0812a` for unique version `0.1.182`. Official head validation [#44472071082](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/44472071082) SUCCESS (4,990 tests/Ruff/demo/disposable Linux/build), clean Ubuntu [#44472070913](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/44472070913) SUCCESS and attribution [#44472070910](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/44472070910) SUCCESS; main helper blob and version readback done.
- **WAIT live:** The standalone zero-argument revoke-only helper is source-only. Actual root-owned 0500 executable and 0600 fixed private-binding installation, ownership/digest/runtime evidence, negative owner-ACL and rollback under original server authority are **NOT ATTESTED**. Do not expose generic privileged sudo/shell/MCP authority, grant socket ACL, restart worker, or claim #520 complete. Existing RF999 one-off ACL restoration already PASSED; no repeat VM test.
- **Next owner:** resolve only #520 target-specific original-host installation and managed capability integration through the existing control boundary, independently of concurrent #669/A7, Q7 and AIfordable #227 owners. No new inventory, daemon, updater or authenticator.

**#866 laatste overdracht — 2026-11-19:** **NIET** opnieuw #1003-bronwerk, disposable cron/systemd-regressie, algemene back-ups of oude zesrolleninventaris uitvoeren. Runner-MCP [#1003](https://github.com/Blacksp1d3r/runner-mcp/pull/1003) staat **MERGED** op `main aca5ba6059320da3c9dc5f96cca465b14eb232b7`, versie `0.1.181`, officiële [postmerge validation #44395827050](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/44395827050) SUCCESS. Bestaande A7 whole-crontab/zesrollen-restorer is **SOURCE ONLY**; **geen geattesteerde originele installatie of rollback**, dus `M3_RECOVERY=WAIT`, fysieke M3–M6 NIET GETEST. Volgende actor: bestaande [#669](https://github.com/Blacksp1d3r/runner-mcp/issues/669)-originele-host/herstelcustodian; onder eigen bevoegdheid actuele correcte service-owner, volledige cronbytes inclusief vreemde regels, werkelijk geladen vorige wheel/launcher en onafhankelijke restore-readback attesteren, daarna afzonderlijk daadwerkelijke taakreceipt/duurzame ACK en monitor-/writer-exclusiviteit. Onbekend = STOP bij live mutatie. Eigenaar-[#1004](https://github.com/Blacksp1d3r/runner-mcp/pull/1004) DRAFT niet overnemen. Geen A7, originele cron, systemd-user, productie of extra backup wijzigen. Status en criteria [#866](https://github.com/Blacksp1d3r/runner-mcp/issues/866).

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

## 2026-11-09 — UPDATE OVERDRACHT: #341 v0.1.157 SOURCE MERGED; AIfordable staging AUTO PASS; echte Fleet rollback/ACK nog WAIT

**NIET HERHALEN:** PR #967 exacte v0.1.157-bron, 4.734 pytest, Ruff, systemd, Ubuntu, 5-minutendemo, release-reservering en attributie alle SUCCESS; merge `b024cb565954f652ccd23c47a9f3a422210c2526` en origineel main readback PASS. Dit repareert de specifieke post-v0.1.155 tweede-cleaner race: één bestaande transactie, BEGIN/CLEAR onder dezelfde private `flock` en CLEAR uitsluitend met eigen job-ID. Geen nieuwe updater of controller. Testartifact 13694655946 is *alleen kandidaat*, niet productierelease of geïnstalleerde server.

**Ook aangetoond:** AIfordable automatische staginginstallatie op oorspronkelijke `github-runner` [42658567746](https://github.com/Blacksp1d3r/AIfordable/actions/runs/42658567746) SUCCESS, nieuwe immutable staging release `a77e6c...`, oorspronkelijke live SQL :8020 health 200 en Nginx-actieve configuratie eigenaar-read-only PASS. De A6 issuer-HTTPS locaties staan NIET in de actieve Nginx-configuratie; er was geen SQL/Nginx-herstart of SQL A6 POST/ACK. Fabric e1854806… release met 33 officiële assets gepubliceerd maar niet op originele host geactiveerd.

**KORTSTE VEILIGE VERVOLG:** geen extra source of herinstallatie zonder feitelijk nieuw defect. 1) alleen bij nieuwe procesgeneratie original-host Runner-MCP #669 loaded wheel/role-identiteit herbevestigen; 2) A6 #942 eerste echte Black-off-target journal/targetverlies, zonder nogmaals A6 guest credential/autostart/claim te testen; 3) A7 #943 bestaande autonome lokale actor op exact toegelaten doel en offline rollback bewijzen; 4) één gecontroleerde updatecampagne met originele requester terminale resultaatdigest + duurzame ACK; 5) fysiek readback van werkelijk nieuwe draaiende revisie. Correcte bevoegdheid/rollback en concurrerende Claude/Qwen/SQL rollen beschermen. Geen onnodige Nginx/SQL-activering enkel voor A6 fleetfase. [#341 bewijs](https://github.com/Blacksp1d3r/runner-mcp/issues/341#issuecomment-6746253673).

---

## 2026-11-07 — UPDATE SPOOR OVERGENOMEN: #963 v0.1.154 SOURCE MERGED, fysieke uitrol nog niet geautoriseerd

- Source exacte PR-head `47c437242e3f8074b7987f21a3804f1a174b7c6f` 7/7 GitHub-checks SUCCESS; merge `d58a4c685dd2468338ea3efc41d96c78261a7d54` rechtstreeks als `main` en gewijzigde `release-artifact.needs` teruggelezen. V0.1.154 is **GEEN geïnstalleerde serverversie**. [Main-push validation 42353688456](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/42353688456) nog actief bij laatst gecontroleerde readback; indien nodig terminal eindstatus later aanvullen.
- **Volgende kortste pad**: 1) dezelfde main-run terminal controleren zonder CI opnieuw te bouwen; 2) original `github-runner` serving wheel/process #669 + onafhankelijk eigenaar source/CI/host pin; 3) bestaande originele 0.1.88 nonserving archief/isolated import PASS van Fabric #943/#1650 niet opnieuw uitvoeren; wel echte eigen off-release boot-persistente A7-herstelactor op correct toegelaten zesrollen-testguest, autonoom no-NIC herstel en off-target A6 #942 valideren; 4) pas daarna begrensde proefupdate met echte oorspronkelijke-client resultaat+duurzame ACK en automatische rollback bij weigering; 5) installatie/actieve revisie opnieuw onafhankelijk meten. Andere Qwen/Claude/SQL-sporen geen wijzigingen.
- Connected MCP is `0.1.88`, `self_update_ready=false`, `reply_source_host_verified=false`; Fabric `host:local` is geen originele `github-runner` bevoegdheid. Keyless Release/source-custody en A7-bouwstenen bestaan; voeg geen tweede updater/journal/controller of nieuwe ED-sleutel toe. Exacte faalcode `fabric_external_target_inspect`: `INVALID_ARGUMENT` (request-ID NIET GETOOND), geen mutatie; bewijs in [#341](https://github.com/Blacksp1d3r/runner-mcp/issues/341#issuecomment-6704253024).

## 2026-11-07 — #662 kandidaat 0.1.154: geen releasecandidate vóór clean demo en isolated systemd

- PR #962 bron 0.1.153 MERGED `f79f07e27b5af1d97c7019f298e42c5275af85f9`, eerste onafhankelijke main-run overlaptest `42351865566` **SUCCESS** ondanks volgende docs main commit; immutable candidate artifact ID `13566306042` aanwezig. Deze fix sluit wel lopende-CI-canceling maar niet GitHub native pending-queue-vervanging uit.
- Nieuwe beperkte patch: binnen bestaande `.github/workflows/validation.yml` `release-artifact.needs` nu `[validate, demo-smoke, disposable-systemd-user]`, zodat interne kandidaatcusto­d­y geen mislukt/afgebroken demo-/systemd-bewijs overslaat. Bestaande repo-test borgt dependency. Vier versies kandidaat 0.1.154. **Nog CI/merge af te wachten; geen nieuwe workflow/publisher**.
- Echte remote update vereist onverminderd correcte fysieke `github-runner` active wheel #669, independent owner pins, oude startbare release #341, echte off-target A6 #942, no-NIC A7 #943 en oorspronkelijke-client terminal result+ACK. No Qwen/Claude/SQL updates of ED key.

## 2026-11-07 — #662 0.1.153 MERGED; verifieer main-source-run over opvolgende docs push

- [PR #962](https://github.com/Blacksp1d3r/runner-mcp/pull/962) head `aa39aa72e65abc9e8be27d9672d5ce8c9e15e530`, validation `42351656313` (4708 pytest/Ruff/reservering/systemd/artifact/demo), clean Ubuntu `42351656367`, attribution `42351656262` alle 7/7 SUCCESS; MERGED `f79f07e27b5af1d97c7019f298e42c5275af85f9`. Twee bestaande workflows behouden in-progress `main` runs; PR-runs blijven latest-only. Geen nieuwe updater/relay/ED.
- Gedocumenteerd incident v0.1.152: exact shipping `4155e7f7219139603a167dbaa72abb84694c749b` main validation `42351052147` CANCELLED door docs push, ondanks candidate ID `13565557686`. V0.1.153 main source-run is actief bij documentatiepush; controleer na volledige CI of hij **SUCCESS** i.p.v. CANCELLED is. Op GitHub wachten/pending kunnen nog vervallen, dus niet per-commit universele levering claimen.
- Fysieke originele-host #669, owner/CI/sourcepolicy, baseline #341, echte off-target A6 #942, onafhankelijk offline A7 #943 en originele-client terminal result+ACK blijven open. Connected runtime 0.1.88 zonder active digest; niets installeren.

## 2026-11-07 — #662 main push retention gate in bestaande CI, kandidaat 0.1.153

- Source 0.1.152 PR #961 exact-head 7/7 PASS, merged `4155e7f7219139603a167dbaa72abb84694c749b`; daarna bestaande concurrency `cancel-in-progress: true` annuleerde main validation `42351052147` na succesvolle artifact-upload (candidate ID `13565557686`, NIET verlopen) maar vóór demo. Docs-only 5220b3... later volledige main validation PASS. Dat is een echt source-CI-bewijsgat, geen ontbrekend wheel.
- Branch `fix/662-preserve-main-release-ci-20261107`: in de **twee bestaande CI-workflows** cancellen alleen PR-runverversingen; elke push op `main` mag zijn eigen run correct beëindigen. Bestaand versiebeheer/artifactjob/custody onaangeroerd, vier versievelden kandidaat 0.1.153, statische regressietest. **Nog niet gemerged / niet exact-CI getest.**
- Next: exacte PR-head CI + Ubuntu/attribution, merge; bewijs dat nieuwe docs-push tijdens nieuwe source-run die source-run niet annuleert. GEEN productie-updateractie totdat #669 en Fabric #942/#943 plus originele-client result/ACK echt passen. Vermijd duplicaat updatepolicy/relay/ED sleutel en verstoor Qwen/Claude/SQL niet.

## 2026-11-07 — F30 #341 0.1.152 exact gemerged; volgende stap originele actieve generatie en offline herstel

- SOURCE VOLTOOID: [PR #961](https://github.com/Blacksp1d3r/runner-mcp/pull/961), head `ef54623fb6062f18b000345eb0ea68750cb4f10e` **7/7 CI PASS** (4707 pytest, Ruff/reservering/systemd/artifact/demo/Ubuntu/attribution), merge `4155e7f7219139603a167dbaa72abb84694c749b` teruggelezen. Reuse bestaande `verify_wheel_records` ook in drie `stage_local_bundle` checks; ongeldig wheel met mee aangepast SHA256SUMS kan niet meer READY rapporteren.
- **LIVE STILL WAIT:** fysieke `AF-HOST-0001` `github-runner` / `gha-runner` :8000 actuele wheeldigest/geladen bron #669 ontbreekt; owner/CI/hostpolicy, oude startbare herstelrelease #341, bestaande A6 #942, A7 #943 onafhankelijke boot/no-NIC herstelproef en oorspronkelijke-client terminal result+ACK ontbreken. Verbonden 0.1.88 bevestigt niet de fysieke bron. **Geen** start/apply, restart, duplicaat controller, ED key, Qwen/Claude/SQL-wijziging. Oudere kandidaattekst hieronder is historisch; CI/merge is nu wel bewezen.

## 2026-11-07 — F30 #341 vervolg na 0.1.151: begrensde stage-status correctie als 0.1.152 PR-kandidaat

- 0.1.151 head commit `22624dbf42c63f6b57d2161eaf88f6050128a6bd`, final docs/main `47b83a134b515e78acb72ed93715ff5ae6cc51ea`; post-merge main CI compleet SUCCESS. Nog open bronpunt: de bestaande `stage_local_bundle` kende drie `_validated_bootstrap`-aanroepen zonder `verify_wheel_records=True` en kon dus `bundleReady=True` claimen voor ZIP zonder geldige RECORD met bijpassend herpinde SHA256SUMS, anders dan `local_readiness`.
- Op branche `fix/f30-341-stage-local-record-consistency-20261107` nu dezelfde bestaande ZIP/METADATA/RECORD-verifier op drie lokale stage-checkpoints. Oude positieve tests + negatieve bestaande/hergebouwde bundel-tests, versie 0.1.152 vier manifesten. **Nog geen PR CI, merge of originele-server-installatie claim**; eerst exacte-head Ruff/pytest/reservering/build/systemd/demo/Ubuntu/attribution, dan versie en GitHub-status bijwerken.
- Geen parallel systeem, token, webhook, supervisor, daemon of nieuwe publicatie. First-node vereist nog original host/serving wheel #669, startbare rollback #341, off-target Fabric A6 #942, offline A7 #943 en dezelfde oorspronkelijk client result+ACK. Behandel de andere Claude/Qwen/SQL-sporen als onafhankelijk.

## 2026-11-07 — F30 #341 v0.1.151 MERGED; volgende werk = oorspronkelijke host en bewezen offline recovery

- [PR #960](https://github.com/Blacksp1d3r/runner-mcp/pull/960) **MERGED** `22624dbf42c63f6b57d2161eaf88f6050128a6bd`; geteste head `920dcf884b0d00c8149464371f867ca5d19a122e` validation `42310895233` (Ruff, 4705 pytest, reservation, artifact, disposable systemd, demo), Clean Ubuntu `42310895135`, attribution `42310895172` **7/7 SUCCESS**. Bestaande private local-custody ZIP/METADATA/RECORD-hercontrole bij readiness, na lokale copy en vóór preflight; expliciete gemanipuleerde wheel + herpinde SHA256SUMS regressie. Bronversie 0.1.151, alle 4 metadata gelijk.
- 3 eerdere CI-redenen onderzocht en gecorrigeerd: vierde manifest `glama.json` vergeten, Ruff import sortering, vijf positieve testcases met geen geldige wheel/RECORD. Historie staat in `docs/failure_museum/F30_LOCAL_WHEEL_RECORD_REPIN_FIXTURES_20261107.md`. Geen tests overdoen als geteste head identiek blijft.
- **NIET LIVE GEDEPLOYD:** fysieke original-host `AF-HOST-0001` / `AF-SVC-0001` `github-runner` :8000 `gha-runner` geladen wheel/source/host #669 onverified, actief verbonden 0.1.88 zonder source SHA. Fabrics #942 A6 + #943 A7 onafhankelijke off-release boot/no-NIC rollback en oorspronkelijke-client result/ACK ontbreken; eerst aparte originele bevoegdheid/baseline #341 en owner-approved source/CI/host pin. Geen ongeteste `apply`, service-update, ED sleutel, nieuwe controleplane of Qwen/Claude/SQL-wijziging.

## 2026-11-06 — #341 na source-merges #958 en #959: volgende stap is echte first-node bewijsvoering

- [#958](https://github.com/Blacksp1d3r/runner-mcp/pull/958) c9162aed... complete GETEST/GEMERGED; eerdere foutieve nested-final hypothese in #341 rechtgezet. [#959](https://github.com/Blacksp1d3r/runner-mcp/pull/959) head `c23f3113b66bd29a5c3646ee2d4eab35530a654f`, CI Validation `42308123075` en Attribution `42308123046` beide SUCCESS; 4704 pytest PASS, alle relevante jobs PASS; main merge `d49940b8e7116b89d1b139b010c5ed72cb50a8e8`. Originele manager voert na gesigneerde of keyless release private inactieve opslag de bestaande, read-only local_readiness correct uit en weigert lokaal gewijzigde bytes. Post-merge main validation was laatst nog aan het lopen.
- Connected Runner-MCP 0.1.88 is niet automatisch de originele `github-runner`/gha-runner/:8000 PID/wheel. Geen echte GitHub-import op host, geen activatie of bewezen watchdog-reset. **Volgende veilige stap alleen originele-host/owner/serving wheel/rollback evidence** onder bestaande AIfordable-topology; eerst #669 + behouden baseline #341, Fabric A6 #942, offline A7 #943 en echte oorspronkelijke-client result/ACK voor een enkele unattended activation. Geen tweede updater, relay, controller of ED-issuer bouwen.
- Qwen/Claude/SQL blijven onafhankelijke sporen en zijn door deze sessie niet gewijzigd; eigenaar wil eerst automatische updates operationeel, dan Qwen en Claude bruikbaar, ED ownerkey alleen later optioneel.

## 2026-11-06 — F30 #341 vervolg na #958: echte manager read-only ketentest

- #958 exact geteste head `511cdb9e4b85f3a9f84ab7378e3bec295e386c6f` 7/7 CI PASS, merge `c9162aedab64a92c291c9847a9ccce5677505944` door GitHub teruggelezen; post-merge Runner MCP validation 42307409919 SUCCESS en attribution 42307409995 SUCCESS. Oude foutieve nested-final analyse is gecorrigeerd en in Failure-context #341 bewaard.
- Volgende branch is een **alleen tests + bestaande roadmap/handover**-wijziging: private keyless GitHub-release import → final flat local-bundles → originele `FabricUpdateManager.local_readiness` (géén `start_local/apply`), met fictieve 5/33/160 assets en negatief opnieuw lezen na schijftampering. CI vóór merge nodig; versie 0.1.150 blijft.
- Geen operationele host/SQL/Claude/Qwen/Fabric wijziging of nieuwe updater. Ontbrekend: echte owner/CI/source/host policy, actieve originele wheel #669, zelfstandig rollback #341/A7 #943, off-target A6 #942 en oorspronkelijke client resultaat+ACK. Signing key optional later.

## 2026-11-06 — F30 #341 #958 gerichte CI wees gemiste renameat2-promotie aan

- Mijn voorlopige hypothese "final custody nested" was FOUT. Exacte inspectie van `fabric_update._promote_inactive_bundle_noreplace` toont: input `.incoming-<uuid>/source/bundle` wordt als directory atomair gepromoveerd naar **vlak** `local-bundles/<SHA>`; leeg `.incoming/source` blijft staan. Eerste #958 HEAD `7233aefee2f444ba649900937d36920fbaf9f2df` CI 42306368102 faalde daardoor terecht 4 tests, 4694 PASS; niet merge of als groen behandelen.
- #958 is gecorrigeerd naar flat finale verificatie plus geen dubbele bytes in forensische tijdelijke boom, zonder uitvoerende codewijzigingen. Nieuwe exact-head CI eerst controleren. Dit levert slechts bewijs voor opslaglayout, NIET toegestane installatie/rollout/rollback.
- Originele host actieve wheel/procesherkomst #669, bestaande zelfstandige recovery #341/Fabric #943, off-target A6 #942, positieve oorspronkelijke client-result/ACK zijn nog niet gekwalificeerd. Nieuwe ED-sleutel pas na werkende automatische updates/Qwen/Claude; Qwen/Claude/SQL blijven onaangeroerd.

## 2026-11-06 — F30 #341 keyless release-import naar bestaande inactieve opslag, source only

- Vóór deze kandidaat is Runner-MCP PR #956 (v0.1.149) 7/7 exact-head CI SUCCESS en merged main 0ba0e39600de47f8686c14ba1712846bd019eab1: fixed GitHub Release/tag/asset bytes, manifest+WHEEL/RECORD in RAM, zonder ED key.
- Nieuwe 0.1.150 source-kandidaat hergebruikt EXACT dezelfde bytes en bestaande signed NOREPLACE local-bundles storage in private manager; signed en Q7 blijven onaangeroerd. Geen nieuwe public tool, launcher, host/service/rollback.
- **No live activation:** connected 0.1.88 does not prove original wheel/source/host and its read-only fabric_update_readiness returns actions_run_unavailable. Physical #669, A7/#341/943 independent offline revert, A6 #942, original-client terminal result/ACK remain hard WAIT. ED product key deferred until automatic updates, Qwen and Claude work.

## 2026-11-06 — F30 #937 exacte bronacceptatie 0.1.140; eerst issuer en inactieve local-custody

- **SOURCE VOLTOOID 3 PR's:** #939 `a7833ee2d4316ce0d35dab603e5863a59a3c48a9` (0.1.138 signed generiek roster, CI 42209069315/42209069408/42209069415), #940 `c8cd8c2e49fb5e991729bae13e81a37a35a2eae6` (0.1.139 gedeelde manifest-byte-integriteit, CI 42210227804/42210227877/42210228010), #941 `fa08c76966ea526fb1bfa0d7384d6caa56001019` (0.1.140 gedeelde ZIP/METADATA/RECORD, CI 42211540637/42211540647/42211540826). Elke exacte-head CI volledig SUCCESS. Oude Q7 vaste 33 assets/29 wheels intact. Broncode ≠ procesinstallatie.
- **VOLGENDE #937 S2d/e:** Fabric #924/eigenaar moet generieke externe signer-pins/rooster daadwerkelijk verstrekken met bevoegdheid, dan bestaande assetbyte-verifier en huidige owner-private `local-bundles/<SHA>` exact bytes create-once in INACTIEVE stage testen. Hergebruik bestaande nofollow/flock/fsync/atomic-noreplace patronen, geen andere controller of updater. Q7 stage schrijft `bundle/`; `start_local` schakelt naar `apply`: beide NIET gebruiken voor inactieve voorbereiding.
- **LIVE WAIT:** verbonden 0.1.88 is niet host/geheel-wiel-attest, originele fysieke #669/#341/ Fabric #924/#942/#943 autonome recovery + oorspronkelijke requester ACK vereist vóór unattended updates. In deze sessie geen server, systemd, cron, token, relay, model, download, installatie of restart aangepast.

## 2026-11-06 — #937 S2c: ZIP/RECORD hergebruik, geen tweede wheelinspecteur

- Nieuwe 0.1.140 bron kandidaat in bestaande `fabric_release_wheelhouse`: volledige signed generic release eerst via 0.1.138-0.1.139 gates, daarna dezelfde Q7 ZIP/METADATA/RECORD per file; 5..160 assets (1..156 wheels), bestaande totale uitpaklimiet. Q7 33-assets/29-wheel contract blijft ongewijzigd. Synthetische positieve en negatieve tests toevoegen; exacte head CI is vereist.
- Nog niet veilig voor echte downloads/install: werkelijke signer authority, exact target owner/process/wheel #669, gecontroleerde aparte inactieve custody, fysieke A6 #942, A7 #943, #341 en orig-client ACK ontbreekt. Geen server/service/credential gewijzigd. Volgende #937 fase uitsluitend veilige owner-private nofollow create-once stage in bestaande `local-bundles/<commit>`, niet `bundle/`, niet `start_local` of `apply`.

## 2026-11-06 — #937 S2b geen dubbelsysteem: gedeelde manifest- en assetcontrole

- Na #939 source MERGED 0.1.138 is bron 0.1.139 kandidaat: binnen dezelfde `fabric_release_full_bundle.py` één gemeenschappelijke 5..160 in-memory byte-/SHA-/BUNDLE-/COMMIT-/SHA256SUMS-check, bestaande Q7 (33 assets) blijft eigen vaste signer/rooster en dezelfde API-respons. Nieuwe generieke `check_complete_signed_fabric_bundle` vereist de 0.1.138 ondertekende metadata-plus-Release vergelijking vooraf; geeft NO UPDATE/DOWNLOAD/INSTALL authority. Exacte head CI voor bronacceptatie eerst afwachten.
- Gebruik `stage_pinned_q7_bundle_once` NIET voor generieke inactieve stage: schrijft naar `bundle/`. Gebruik `start_local` NIET als stage: activeert proces. Bestaande generieke `local_readiness` kijkt uitsluitend naar `local-bundles/<sha>`. Volgende stap eerst complete ZIP/RECORD en dan eigenaar-geautoriseerde nofollow/atomic create-once root onder de bestaande manager.
- Trust producer/signer vanuit Fabric #924 nog niet werkelijk geleverd, origineel runner runtime 0.1.88 niet 0.1.139. Geen server, host, toolcatalogus, cron/systemd, auth, updater, model of release gemuteerd. A6/A7/ACK blijven WAIT.

## 2026-11-06 — #937 generiek read-only ondertekend rooster: bron kandidaat, generieke trust WAIT

- Werkstroom F30 S2 heeft bestaande Q7-only crypto en bestaande exacte GitHub Release-admission gecontroleerd; nieuwe `fabric_release_signed_roster.py` doet uitsluitend pure validatie voor `runner-fabric/signed-release-roster/v1`: Ed25519 over originele bytes, externe publiekesleutel-hash, vastgepinde SHA/release-ID, exacte Fabric repository/tag en dezelfde asset-regels als `inspect_exact_release`. Een vergelijking met echte metadata blijft expliciet `match_only`; geen proof of authority of download.
- SYNTHETISCHE securitytests omvatten geldige 5/33/160 assets, verkeerde handtekening/sleutel, valse ondertekende versie/commit/tag/repository, dubbele velden/namen/IDs, grootte/digest, veranderde GitHub-metadata. Dit is NIET de productie-Fabric-signer en mag de specifieke Q7-v1-contracten niet veranderen.
- Na exacte CI-verificatie van kandidaat 0.1.138: #937 volgende subtaak is Fabric-bevoegdheid voor onafhankelijke generieke trust anchor vastleggen en pas dan veilig inactief custody via de bestaande updater. Fysiek verbonden Runner-MCP laatst 0.1.88 en niet geverifieerde serving wheel/host, A6/A7 en ACK blijven geblokkeerd. Geen operationele update uitgevoerd.

## 2026-11-06 — F30 #934/#936 bronafwerking en #937 onafhankelijke importstap

- **MERGED:** #934 bron 0.1.136 GitHub Release-diagnostische fallback, #935 handover; [#936](https://github.com/Blacksp1d3r/runner-mcp/pull/936) bron 0.1.137, squash `df71f1ea6c15d271088929a5da280675ed5ceddd`, exact head `2a6e4e097f75dc791ab370ac42a3c48254f49f0a`. #936 heeft vaste foutcodes `release_not_published` (2×404), `release_provider_unavailable`, `release_digest_invalid` en bestaande unqualified, alle volledig fail-closed. Release is geen installatietoelating.
- **TESTSUCCESS finale head:** GitHub validation 42206013659, clean Ubuntu 42206013610, attribution 42206013606. Eerste CI faalde op nieuwe testfixture en oude digest-verwachting; finale volledige suite, reservering/build/demo, isolated systemd PASS. Nooit de falende eerste run als groen beschrijven.
- **VOLGENDE VEILIGE TAK:** [#937](https://github.com/Blacksp1d3r/runner-mcp/issues/937) expliciete vaste Release → bestaande inactieve local-custody met onafhankelijk ondertekende generieke roster. Huidige importer #739 is **Q7-only**, exact historische commit/release-ID en 33 assets, dus niet stilzwijgend hergebruiken als generieke update-autoriteit. Eerst pure signed pin-contracten; bij afwezige autoriteit WAIT, geen hostactie.
- **BEDRIJF/PRODUCTIE STILL BLOCKED:** origineel gekoppelde Runner-MCP runtime_status 0.1.88 zonder wheel/hostattest; GitHub main 0.1.137 is bron. A6 #942, A7 #943, #669 actieve identiteit, #341 updater, Fabric #924 lease/roostering en oorspronkelijke clientresultaat + ACK niet bewezen. Geen install, download, worker, serverwijziging of rollback uitgevoerd.

## 2026-11-06 — #934 release-metadata diagnostic merged; do not confuse source with installed runtime

- **SOURCE VOLTOOID:** Runner-MCP [#934](https://github.com/Blacksp1d3r/runner-mcp/pull/934) merged as `caeaa7aaabe826721cee964f5015ef7e3f49425a`, head `ceb864b987b20b7f4944c90c682c003ae9f46f7b`, version **0.1.136**. Reuses existing Release metadata inspection only for canonical Actions `actions_run_unavailable`; always maintains blocked Actions readiness and zero install/download authority. No need to reimplement, repeat the fallback, or add a parallel updater.
- **TESTSTATUS:** exact-head validation 42200803085, clean Ubuntu 42200803174 and commit attribution 42200803456 SUCCESS. Late post-merge PR event validation 42201446139 failed specifically on release-reservation `WAIT/FAIL (current PR branch, base or readiness changed)`; all its functional test/build/systemd/demo jobs succeeded. Treat as **separate CI-event discrepancy**; preserve the failing result and do not claim whole run green.
- **ACTUELE VERBONDEN INSTALLEERSTATUS:** one read-only `runtime_status` check returned connected instance **0.1.88** with no verified active artifact digest, `self_update_ready=false` and `reply_source_host_verified=false`. Cannot run the new #934 behavior on that process or infer original target deployment. No restart, update, download, import, host mutation or model dispatch performed.
- **VOLGENDE GATE:** exact original host + process/wheel provenance in #669; bounded update/recovery #341 and Fabric #924, physical off-target A6 #942, disconnected autonomous rollback A7 #943 and same-original-client durable ACK. Qualified Release metadata alone does not authorize installation. Check Fabric #2049 scheduled release publication separately.

## 2026-10-29 — #381 pure launcherwisselplanning; A7 herstel blijft eigen werkstroom

- De eerste bronwijziging in de bestaande Runner-MCP user-systemd component maakt de eerdere in-memory oude→nieuwe→oude executable-substitutie een vaste, fail-closed testbare API. Alleen originele SHA-256, canonieke paden en ongewijzigd vast CLI-commando worden aanvaard, zonder bestands-/proces-/servermutatie. Bron kandidaat v0.1.134 en focusregressies; PR/CI-status vanuit GitHub controleren.
- Dezelfde host heeft nog **geen onafhankelijk opstartbaar herstel voor precies één kwalificatiedienst**, noch werkelijke 0.1.131-activatie, Q7 of client-ACK. B/#381 bezit alleen wrapper/plan; A/#341 en Fabric #943 bezitten echte begrensde onafhankelijke rollback, niet dupliceren. Geen handmatige SSH-/systemd-omschakeling voordat bewijs en bevoegdheid klaar zijn.

## 2026-10-29 — Original A6 VM first-host non-serving Runner-MCP 0.1.133 stage PASS; listener/enrollment WAIT

- Original Linux operator on actual `a6tester@a6-disposable-target` (`AF-VM-0004`, under existing Hyper-V Worker) completed **exactly one** first-party `scripts/managed_host_bootstrap.py stage` using the previously confirmed owner-private six-field manifest, clean source commit `66fb36e9a6b88867744b4ccfab6f82b82530d7fb`, 30 verified offline CPython 3.12 Linux wheels, and explicit SHA256 plan `ebf469dff1d58dce1fcc8b7da6ce084ca42967118b0af64855cb6c4f68b0f5ac`. Original receipt [Runner-Fabric #1617](https://github.com/Blacksp1d3r/Runner-Fabric/issues/1617#issuecomment-6505511536) reports `stage_complete=true`, `service_activation=false`, `relay_enrollment=false`, `original_client_ack=false`, and staged executable prints **runner-mcp 0.1.133**. This is a **local isolated install, not a serving :8000 instance or authorization**. It must not be repeated.
- Target fixed isolated root `<AF-VM-0004-tester-home>/.local/share/runner-mcp-bootstrap/66fb36e9a6b88867744b4ccfab6f82b82530d7fb`. Before the one-shot stage original Hyper-V operator `Home1@DESKTOP-UF4IB0E` created (with explicit confirmation) new `A6-before-runner-mcp-0133` Standard checkpoint; actual VM has 2 checkpoints. Presence is recovery allowance for bounded stage, **not a tested restore**. Existing Fabric managed release is separately installed; neither VM checkpoint was applied.
- Previously accepted Windows `git/scp/pip` checks, exact Git bundle, copied 30 wheel SHA256 PASS, clean source/manifest/first-party plan, Ubuntu temporary Python 3.12 offline pip dry-run PASS and stage are consumed; no re-download, replay or cleanup. **Next shortest original guest read-only post-stage**: staged `runner-mcp agent-bus status` and `systemctl --user show runner-mcp.service` LoadState/ActiveState/MainPID plus TCP 8000, without setup/activation. Existing base config is expected not initialized but requires owner receipt; no credentials copy, new updater/relay/tunnel or Black service mutation.
- **Remaining open:** separate first-party original-client service setup/issuer/relay enrollment is not authorized. Black's original physically independent 11-key off-target A6 journal namespace still targets the separate LAB `runner:aifordable-lab` in existing repair code, not the guest; actual physical journal target-loss and same-original-client result/ACK remain **WAIT**. Central single AIfordable topology/handover is proposed in [AIfordable PR #744](https://github.com/Blacksp1d3r/AIfordable/pull/744); no second inventory.

## 2026-10-28 — #616 tweede request-headcontrole vóór cursor-CAS; SOURCE 0.1.113 MERGED

- [Runner-MCP PR #887](https://github.com/Blacksp1d3r/runner-mcp/pull/887) **MERGED** `add69f716d3ffa196f8a4612ee339faedfc29ecc` uit exact head `601ccf9e01cd31e3b1f4b931cf6ee1d54d6ea80e`, GitHub-source **0.1.113**. [Attributie #40651538952](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/40651538952), [schone Ubuntu #40651539028](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/40651539028), [volledige validatie #40651538991](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/40651538991) **SUCCESS** (Ruff/pytest/releaseartefact/clean demo). Main-bron, versie en merge readback PASS.
- **Oorzaak:** `GitHubMailboxWatcher.run_cycle` las de request-head vóór verwerking, maar schoof de cursor na resultaatpersistente verwerking zonder tweede externe headcontrole door. De bestaande lokale CAS beperkte alleen concurrente lokale cursorwijziging. **Herstel:** herlees/valideer de externe request-head vóór de bestaande `advance(expected_sha=cursor, new_sha=current_head)`; gewijzigde, onbereikbare of malformeerde remote head → bestaande cursor behouden, begrensd `DEGRADED`, geen nieuw tool/queue/hostrecht. Synthetische tests: head verplaatst tijdens persist, nieuwe HEAD tijdelijk onbereikbaar of ongeldig, tweede cyclus hergebruikt duurzamer resultaat zonder executor-replay en schuift dan cursor gecontroleerd.
- **Grenzen:** dit is géén atomair remote GitHub-ref + lokaal cursor-CAS contract: een race ná de tweede headlezing is nog mogelijk. Geen #615 durable poison-custody/terminal receipt, geen #616 complete B/C-convergentie, geen #617 geautoriseerde replay, geen echte originele client-ACK. #616 blijft **OPEN**. Actieve oorspronkelijke `github-runner` installatie is niet opnieuw geattesteerd of geüpdatet naar 0.1.113; release/update-eigenaarschap blijft bij Runner-MCP A/Fabric. Oorzaak en exacte CI blijvend geregistreerd in [bestaand issue #616](https://github.com/Blacksp1d3r/runner-mcp/issues/616); de eerdere zelfstandige Failure Museum-create actie was geblokkeerd, niet via alternatieve beheersystemen omzeild.

## 2026-10-28 — #866 source 0.1.111, M2 parser en foreign-unit-preflight PASS; live ONGETEST

- Runner-MCP [PR #882](https://github.com/Blacksp1d3r/runner-mcp/pull/882) MERGED `c0cd0c2f24826235d3984cba2563378f56e889fa`, tests-only: de originele gegenereerde server+tunnel-unit heeft echte Linux `systemd-analyze verify` PASS en een foutieve `ExecStart` kreeg terecht FAIL, valide CI `40647970469`. Dit bewijst alleen syntax/dependencies, **geen serviceboot**.
- [PR #884](https://github.com/Blacksp1d3r/runner-mcp/pull/884) MERGED `d7330b58fd251b3720a7a89d10a8bc278e372703`, SOURCE 0.1.111, volledige CI `40648646566`, clean Ubuntu `40648646517`, attribution `40648646484` PASS. Oorzaak gedeeltelijke overschrijving in bestaande `install_user_services`: serverunit werd vervangen vóór de oude vreemde optional unit werd afgewezen. Nu vóór alle unitupdates acht bekende paden read-only controleren; geen nieuwe supervisor of backend. Failure Museum RMCP-F-0077 toegevoegd in BESTAANDE verzameling, zonder schijnbare live incidentclaim.
- **VOLGENDE UITVOERBARE WERKSTAP:** #866 M2 echte geïsoleerde rootless `systemd --user` user-bus/boot/failure/restart/rollback-kwalificatie op een reeds geautoriseerde disposable omgeving; geen nieuwe productieomgeving, geen Blacky-script als managed Runner-MCP cron behandelen. Pas na M0–M3 plus Fabric #924/#943, #669/#341 en bewezen ACK een exclusieve enkele cron→systemd live rolactivering. Huidige oorspronkelijke cron en bestaande systemd services niet wijzigen.
- **NIET BEWEZEN:** GitHub source 0.1.111 draait NIET aantoonbaar op `github-runner` (laatst werkelijk 0.1.88), Blacky of lab; geen live migratie, echte reboot, AI-reviewopdracht of originele result-ACK door deze code-PR's.

## 2026-10-28 — #866 v0.1.109 source plan, NO cron/systemd cutover

- Runner-MCP GitHub `main` nu **source 0.1.109** via [PR #879](https://github.com/Blacksp1d3r/runner-mcp/pull/879) MERGED `878c60acef136d16cadc42709a2705ac5161e9dc` na exact-head CI `40646176117` / `40646176124` / `40646176126` SUCCESS. Oorspronkelijke releaseprioriteit #876 (0.1.108) gerespecteerd; foutieve oude draft #877 gesloten, nooit gemerged.
- M1 pure planning plus bestaande CLI `autostart plan --expected-hostname HOST --expected-uid UID --expected-port PORT --component ROLE` test alleen exact huidig owner-cronblok, bronpad/poort, Linux UID/hostname en systemd-user status zonder writes. Veilig resultaat `WAIT` of `PLAN_ONLY`; **nooit** `cutover_authorized=yes`. Code-/fixturetests groen; geen echte Linux user-bus boot/timer overgang in deze sessie.
- **Verboden conclusie:** bronversie 0.1.109 is NIET automatisch origineel-host actief (laatst werkelijk verbonden primary 0.1.88). Blacky eigen F35-uurlijkse scriptcron niet gelijkstellen aan Runner-MCP managed cron, en de fysieke Windows RTX5080-worker houdt Windows Taakplanner. Geen originele cron/service/port/update- of topologywijzigingen uitgevoerd.
- **Herbegin bij bestaande roadmap-issue #866:** gericht M1/M2 echte Linux sandbox/identiteit/rollback bewijs vóór on-actieve service/timer stage; live pas na #669/#341, Fabric #924/#943 en geaccepteerde Claude/Qwen/originele ACK; overschakelen exclusief één host/rol, geen dubbele beheerder. Maak geen nieuwe roadmap, topology, relays of supervisor.

## 2026-10-28 — #616 watcher-cursorstatus echt alleen-lezen; SOURCE 0.1.108 MERGED, live herstel open

- **Functionele bronfix** [Runner-MCP PR #876](https://github.com/Blacksp1d3r/runner-mcp/pull/876) **MERGED** squash `6762f8681dcbf42916713bf67b43ec193195e594` uit exact head `e0f5a7aa22876c20d39aaa44b93331dcfd7eb095`; source 0.1.108. Bestaande `GitHubWatcherCursorStore.read()` opent cursors met O_RDONLY en maakt/chmodt niets meer. Afwezig blijft `None`/UNINITIALIZED; onveilige bestaande rechten en ongeldige encoding falen begrensd. Bestaande `initialize/advance` mutaties en verwachte-SHA-CAS blijven onveranderd.
- **Exact-head tests**: [attributie #40644954823](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/40644954823), [Ubuntu #40644954709](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/40644954709), [volledige CI #40644954710](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/40644954710) **SUCCESS**. Geen server, cron, bronpromotie, sleutel, model of client-ACK gewijzigd. Oorzaak en fixturecorrectie geregistreerd in bestaande [Failure Museum](https://github.com/Blacksp1d3r/runner-mcp/blob/main/docs/failure_museum/WATCHER_CURSOR_STATUS_READ_CREATED_FILE_20261028.md) en [issue #616](https://github.com/Blacksp1d3r/runner-mcp/issues/616).
- **Niet afgerond:** #616 blijft OPEN voor duurzame terminale poisonquarantaine, onafhankelijke head/CAS-veilige cursorprogressie, downstream #615/#617, originele hostacceptatie en echte opdracht/ACK. De bronmerge bewijst NIET dat de actieve originele 0.1.88 watcher geüpdatet is. Eerst bestaande eigenaar Runner-MCP A/Fabric gate voor uitrol, geen nieuwe updater.

## 2026-10-28 — #866 handoff: systemd bronvoorbereiding, GEEN omschakeling

- Nieuwe bron op Runner-MCP `main`: 0.1.106 na [PR #870](https://github.com/Blacksp1d3r/runner-mcp/pull/870) merge `02759252b881d59d2f41ae4f1bcbadb680296b82` en [PR #872](https://github.com/Blacksp1d3r/runner-mcp/pull/872) merge `de41d0b44b6316366285e28d1723bf62a701bb71`. Alle PR-head CI/release/build/demo/clean Ubuntu/attributie PASS. Eén statusfix voorkomt directory-aanmaak door `user_service_status`; tweede fix laat de twee bestaande directe autostart installers bij een aanwezige/onleesbare peer fail-closed zijn vóór writes.
- **Live bewijs NIET aanwezig:** bron 0.1.106 is niet op `github-runner`, fysieke Blacky of `aifordable-lab` geïnstalleerd. Laatste bewezen verbonden primary was v0.1.88; oude cronmanagers en reeds bestaande lab systemd-units ONGEWIJZIGD. Geen Windows-omzetting (Windows Taakplanner blijft).
- **Ga verder bij bestaande issue [#866](https://github.com/Blacksp1d3r/runner-mcp/issues/866) M1:** ontwerp/test alleen het veilige niet-mutatieve plan/dry-run met exacte host/UID/rol/revisie en beide managers. Niet vooruitlopen op de juiste oorspronkelijke host/#669/#341 of Fabric #924/#943; M2 geïsoleerde VM boots/rollback en M3–M6 live canary zijn niet geaccepteerd. Never parallel active cron + systemd; geen nieuwe updater, relay, scheduler of registry. Eerst code en positieve/negatieve tests, dan pas een beheerde exclusieve rol-switch met herstel.

## 2026-10-28 — RUNNER-MCP A #669 completed source parser, retained real operator receipt; next only missing live evidence

- Source [#865](https://github.com/Blacksp1d3r/runner-mcp/pull/865) **MERGED** at `8d6365c921d4532ebe47495911c7cff842a22c54` (v0.1.104), PR-head three workflows + merged-main #40639794355 **SUCCESS**; offline parser accepts only original wheel source-bound, hashless generated CPython `.pyc` RECORD rows and rejects foreign/duplicate/malformed. Component Failure Museum RMCP-F-0080 and #669 child state retained by merged [docs PR #869](https://github.com/Blacksp1d3r/runner-mcp/pull/869).
- **REUSE, DO NOT RECHECK:** exact original `github-runner` / `gha-runner` 0.1.88 :8000 PID3217524 startticks107811168, venv launcher slot `2973f907...`. Owner read-only installed 131/131 hashed `.py` RECORD PASS with 131 unhashed generated `.pyc`; aggregate `5457900ab1e59b7b7343253219210b2102b1b69b6fa1583c119238b770205d02` equal independently downloaded v0.1.88 canonical source-wheel 131-source aggregate (wheel SHA `4cfafb747aab16f1a6b8285873f86910ea4ff836ee3da68921dcb5ac74b23567`, builder `ce327e5d...`). Original slot SHA `2973f907...` differs by docs only.
- **NOT ATTESTED:** physical on-host wheel file SHA and already-loaded process module/generation, signed trusted nonce/authority and original six-role imported identity; cannot claim `active_artifact_digest`/source, `self_update_ready` remains FALSE. Fabric #942 independent off-target journal while original target unavailable, #943 actual standalone boot persistent no-NIC six-role autonomous rollback and NEW campaign-specific original-client terminal result + durable ACK remain WAIT. #341 local update and #662 physical promotion remain WAIT. New v0.1.104 GitHub candidate artifact `12795137017` is byte verified but NOT a deployed version; no server restart, new updater, backup/cron or replay of consumed Black/LAB ACK. Q7/B and Blacky/C scopes remain other agents'.
- **NEXT**: use existing signed serving-witness implementation and owner-qualified live process evidence, never repeat original static 131-source hash, role alias roster, A7 historical archives or SQL ACK; avoid changes to AIfordable canonical registry while other writer active.

## 2026-10-26 — original github-runner primary Runner-MCP server: v0.1.88 LIVE, six cron rows switched

- **ORIGINAL PHYSICAL :8000 SERVER PASS (operator observation)**: on `github-runner`, under `gha-runner`, one-shot source-installed Runner-MCP v0.1.88 from pinned Git SHA `2973f9079ebfc806926ae5c0c56587a244d68071`: original installer verified package version and Python import smoke, CLI link switched; operator replaced exactly six existing `gha-runner` cron-run commands previously pinned to v0.1.38. Reported `NIEUWE_RELEASE=0.1.88 PASS`, `CRON_0.1.88=PASS`, `GEWIJZIGDE_REGELS=6`, `OUDE_PROCESSEN_GESTOPT=4`. New original 127.0.0.1:8000 listener PID `3217524` owner `gha-runner` was independently correlated via `/proc/PID/cmdline` to exact pinned v0.1.88 release, with `NIEUWE_RELEASE_ACTIEF=True`, `OUDE_RELEASE_ACTIEF=False`, `POORT_8000=ACTIEF`. The prior :8000 PID `520762` was using v0.1.38. Shared `/usr/bin/python3.12` `/proc/PID/exe` is not an identity check for an active venv; initial exe-only conclusion was false-negative. Existing AIfordable `config/infrastructure_registry.yml` AF-SVC-0001 original-host listener updated; full operator evidence at [Runner-MCP #669](https://github.com/Blacksp1d3r/runner-mcp/issues/669#issuecomment-6427575625). No new managers/tunnels/auth/backup.
- **LIMITS REMAIN**: only primary server serving identity was confirmed; no independent imported-wheel/six-serving-role signed witness (#669), no separate live proof for five other cron roles, no authenticated original ChatGPT result+ACK, no native self-update readiness, no A6/A7 cutover/rollback qualification. Previously protected v0.1.38 retained. Older entries claiming original :8000 still v0.1.38 were true at the historical dates but are superseded for the **primary :8000 server** by this current observed state.

## 2026-10-25 — #669 v0.1.88 source hardening merged; active serving wheel still unverified

- [PR #834](https://github.com/Blacksp1d3r/runner-mcp/pull/834) merged `ce327e5db688fe6bae835a4c181824320f01f762`, all exact-head CI SUCCESS (validation `40228298337`, clean Ubuntu `40228298330`, attribution `40228298325`). The existing signed serving witness comparator and six-role independent process-pin gate now require exact built-in types on independent authority values, removing Python string subclass equality confusion; adversarial regression test added. Failure Museum `RMCP_F_0074` and child STATE document source-only result. No new trust issuer or tool/controller.
- Do NOT restart/reinstall based on merged 0.1.88. Original attached MCP remains actually serving v0.1.38 with `active_build_provenance_verified=false`, original source/digest null and `self_update_ready=false`; live original six-role imported process/wheel-generation witness #669 is outstanding. Historical wheel/RECORD/112 aggregate and original A7 independent custody are ALREADY PASS and should not be rerun. Fabric #943/#1650 needs independent real Black no-network six-running-role rollback and campaign good ACK, not a new wheel hash; #942 A6 off-target journal still separate. No physical host, config, PID, port, storage or auth change.

## 2026-10-24 — Fabric Release artifact discovery vs update capability; bounded metadata preflight SOURCE

- Newly published existing Fabric GitHub prerelease SHA `ccb2aa334983df07a096028da4024bbe52245f0b`, exact-head owner workflow #40068489705 SUCCESS, all 33 SHA-256 assets, offline install and synthetic rollback PASS. **NOT physically installed** on original primary.
- Existing Runner-MCP `fabric_update_readiness` reads Actions artifacts only, yielding `actions_run_unavailable` for GitHub Releases. The manager already implemented independent read-only `release_assets_readiness` (fixed GitHub repo/tag/ref and digest coverage). Small source-only tool wrapper `fabric_release_assets_readiness` exposes that existing metadata validator with explicit `source=github-release`, safe failures and audit. NEVER bridge its `state=ready` to `fabric_update` or claim staged/install authority.
- Original live Runner-MCP remains v0.1.38, previously attested active PID and wheel files unchanged, old Fabric slot lacks new archive bootstrap, same-host A6/A7 six-role offline recovery and authorized private namespace provider absent; AF-SB-0001 stale/unqualified. Safe next owner: original physical first-party exact-target recovery/provenance, existing local-custody/import route, then bounded privileged provider, namespace and independent archive restore. No server changes from this source task.

## 2026-10-23 — #341 ORIGINAL machine issuer AUTH GET PASS; Fabric rollback fix SOURCE MERGED, not installed

- **PHYSICAL ORIGINAL-HOST AUTH PASS (new, no mutation):** The operator on verified physical `github-runner` as service owner `gha-runner` guarded the original serving Fabric process generation and used its *existing independently custodied* machine-issuer file over TLS, with no proxy/redirect, against the single fixed original SQL-relay GET. The returned `RELAY_ISSUER_GET=AUTHENTICATED_NO_COMMAND`, `NO_CHANGES=TRUE` is an authentication-accepted HTTP 404 for absent SQL command, **not** an unauthorized 401/403. The existing relay enforces original principal `runner:control` ahead of row lookup. Authenticated machine issuer credential custody and real acceptance at the **original** host are therefore proven. AIfordable #585 already carries private custody metadata in existing CRED-013 through merged #653/#654; do not copy its secret or repeat file/shape/GET validation. A separately custodied lab file is a different deployment.
- **FABRIC rollback SOURCE repaired, not physically present:** Fabric [PR #1730](https://github.com/Blacksp1d3r/Runner-Fabric/pull/1730) merged source at `d111ba8d5a8c6145fb1cf4e2927daa941eb827bc`, exact-head Foundation and attribution CI PASS. Existing `rollback_update` now retains the pre-switch launcher and reverts it when prior CLI doctor or post-switch rollback fails. Previous original physical Fabric slot/receipt and 407 installed RECORD hashes PASS, followed by independent prior-slot doctor PASS; **no actual service rollback or new rollback code installation occurred**. Fabric #924 still owns guarded current/previous launcher, imported wheel/RECORD, recovery and qualified managed deployment. This corrects the *older* note immediately below saying source rollback fix remained blocked; that note is historical.
- **REMAINING actual issuer bridge blocker:** Original *serving* Fabric Agent previous readout has machine-issuer mode/origin/credential OFF, therefore fixed `control_center_black_submit/status/ack` methods are not live; Runner-MCP connected installed v0.1.38 cannot load merged source-only optional private-file forwarding PR #813/v0.1.84. A proven confidential file and a successfully authenticated manual GET **do not mean the live process consumes that file**. Next is only *read-only exact original-host* parent Runner-MCP config-dir/launcher/active PID and release-slot/import mapping, with no sensitive argv/secret, before any protected six-role live upgrade. Follow existing Infrastructure Authority and Fabric #924; no blind restart or credential relocation.
- **No Black work yet:** Original `qual:black:runtime:v1` POST → SQL row → positive physical `runner:black` worker claim/generation → terminal payload+SHA256 → same-original-issuer durable ACK + readback is NOT TESTED. Existing bridge says READY but mutation and execution disabled; original connected Runner-MCP 0.1.38 active provenance unverified, self-update disabled, A6 0/11. After an independently qualified existing activation, do ONE bounded fixed Black status probe, then separately Claude and Qwen. No MFA/login/OIDC, extra issuer, updater, scheduler, tunnel or relay.
- **Ownership / evidence:** [Runner-MCP #341](https://github.com/Blacksp1d3r/runner-mcp/issues/341), [#669](https://github.com/Blacksp1d3r/runner-mcp/issues/669), [Fabric #924](https://github.com/Blacksp1d3r/Runner-Fabric/issues/924), [AIfordable #585](https://github.com/Blacksp1d3r/AIfordable/issues/585). Keep existing topology, role registry, decision log and Failure Museum; no duplicate resource registry.

---

## 2026-10-23 — #341 operator handoff: existing identity registered, original issuer not active

**Evidence cut-off: 2026-10-23 (operator-local reports and current authenticated read-only MCP). Supersedes stale 2026-10-22 claims that the existing relay lacks `runner:control`.**

- **PASS, existing SQL identity only:** the separately authorized `runner:control` is already registered in the original relay identity provider with valid hash/generation/expiry. Its real authenticated fixed-request read-only GET returned expected JSON 404 (no queued request). Do **not** enroll a duplicate, reuse a worker token, rotate a credential speculatively or treat a relay identity record as proof that Fabric has the plaintext.
- **PASS, exact original Fabric *process mapping* by owner-local read-only check:** listener/owner/parent/managed slot matched the connected Fabric peer's source revision `2ff81b299e8d0b3f156d666ddc9719b97657664e`; owner-protected runtime-slot receipt schema `runner.fabric/control-plane-runtime-slot/v2`, receipt-field set, source match, `projectWheelSha256` and `bundleSumsSha256` SHA-256 *shape* passed. The earlier `WHEEL_DIGEST_PRESENT=False` came from probing a nonexistent `wheelSha256` key; it was a diagnostic false negative, **not** missing receipt digest. This does **not** independently rehash wheel/bundle bytes, attest imported Python modules/RECORD, validate the rollback launcher, or grant mutation authority.
- **BLOCKED, issuer custody/activation:** the existing right-host optional `af585-control-issuer.env` file was absent in the single qualified parent Runner-MCP config location; active Fabric issuer mode/origin/credential are absent. This does **not** prove absence from every independently authorized custodian. Source fix Runner-MCP [#813](https://github.com/Blacksp1d3r/runner-mcp/pull/813) (v0.1.84 optional secure-file forwarding) is merged **source only**; connected live Runner-MCP still serves `0.1.38`, `active_build_provenance_verified=false`, `active_artifact_revision/digest=null`, `self_update_ready=false`. A distinct older lab serving Fabric slot must never be equated to this original listener.
- **PASS, limited Black boundary only:** Black's original worker local `runtime_status` returned `ok`; fixed external issuer route rejected anonymous with JSON 401 and worker-role credential with JSON 403. **NOT TESTED:** original machine publisher POST for `qual:black:runtime:v1` → SQL persistence → target `runner:black` positive claim/worker generation → terminal original payload + SHA-256 digest → same authenticated issuer durable ACK and post-ACK readback. Fabric `fabric_bridge_preflight=ready` is not dispatch; `agent-bus.relay=UNKNOWN` and execution is disabled.
- **Next gated work:** via the existing AIfordable private Infrastructure/Credential Authority and Fabric #924, verify **on the exact original target** private credential custody, live launcher/RECORD/module vs receipt and independently viable previous release/rollback; continue only with a qualified existing bounded activation path. If any gate fails, read-only WAIT. When real existing issuer mode and correct serving proxy tools are demonstrated, issue **one** predefined read-only Black status request and preserve durable same-original-actor ACK. Follow with real Claude, then Qwen work. Human login/MFA/OIDC is deferred. No new relay, updater, tunnel, generic host/shell route, duplicate registry or blind central six-role restart.

Canonical owners: [Runner-MCP #341](https://github.com/Blacksp1d3r/runner-mcp/issues/341) (bounded publisher proxy/receipt), [#669](https://github.com/Blacksp1d3r/runner-mcp/issues/669) (serving provenance), [Fabric #924](https://github.com/Blacksp1d3r/Runner-Fabric/issues/924) (correct-host activation, dispatch/ACK), [AIfordable #585](https://github.com/Blacksp1d3r/AIfordable/issues/585) (private issuer custody and existing relay). Real host coordinates, PID/ports, environment secrets, credential bytes and private custody pointers belong only in the existing authorized private infrastructure authority and owner evidence, **not** this public Git tree.
### Resume sequence (no repeated discovery)

1. Do not re-register relay subject or retest Black's already-proven local status/401/403; private evidence recorded on AIfordable #585 and Fabric #924.
2. Check only the remaining original-host correct-owner launcher/imported module/receipt rehash and rollback, plus independently authorized custody of the original publisher credential. The now-validated v2 key is `projectWheelSha256`, **not** `wheelSha256`.
3. Connected `0.1.38` has no source-merged v0.1.84 optional issuer loader; stop if the existing supervised update/safe rollback gates are incomplete. No direct credential copy or ad-hoc launcher.
4. After the actual original issuer has been securely bound and fixed tools exposed, Fabric performs exactly one `qual:black:runtime:v1` physical SQL command with original durable ACK; #341 cannot be closed before that receipt is independently verified.

---

## 2026-10-22 — Runner-MCP #341 v0.1.82 source: fixed Black MACHINE issuer evidence

- Owner priority: machine-native Black real status/ACK, then one real Claude and Qwen task; human login/MFA/OIDC later. New v0.1.82 extends the **existing** Black status/ACK validator to accept true `machine` requester `runner:control` ONLY when original `qual:black:runtime:v1` is present, preserving old `mfa` mode and same original actor/claim/fingerprint/result digest/ACK.
- AIfordable #636 already source merged/staging; overlapping #637 + Fabric #1714 source must be reconciled into one active SQL publisher route, with independent owner-approved issuer identity. No two relay queues, no new tunnel/updater or arbitrary host/operation. Existing central 0.1.38 remains serving, physical original Black claim/result/durable ACK is unverified; A6/A7 original-host tests and six-role cutover remain WAIT. No live mutation from this source PR.

## 2026-10-22 — #341 Black original issuer: Fabric source connected, physical ACK WAIT; v0.1.81 guard candidate

- Fabric original issuer bridge **SOURCE MERGED** [#1706](https://github.com/Blacksp1d3r/Runner-Fabric/pull/1706), duplicate adapter removed [#1708](https://github.com/Blacksp1d3r/Runner-Fabric/pull/1708), bounded Agent MCP methods **SOURCE MERGED** [#1710](https://github.com/Blacksp1d3r/Runner-Fabric/pull/1710), docs [#1711](https://github.com/Blacksp1d3r/Runner-Fabric/pull/1711). Previous handover below incorrectly says Fabric Agent MCP methods were absent: **now superseded at source level only**. Exact fixed methods `control_center_black_submit/status/ack` match merged Runner-MCP #804 source.
- AIfordable #585 [PR #632](https://github.com/Blacksp1d3r/AIfordable/pull/632) SOURCE MERGED as `a9bf1519ded257fdc73850fafad831b95a6e08b5` (active deployment and MFA issuer still unverified): existing `/control-relay/commands` MFA-operator API adds canonical digest and explicit durable ACK; no deployed real issuer bearer independently observed. Existing connected central Runner-MCP remains **0.1.38**, bridge handshake READY but has no new exposed #804 methods, source/wheel unverified; physical `runner:black` original issuer result+digest+ACK **WAIT**. Do not install/upgrade/restart protected central six roles.
- Runner-MCP source-only v0.1.81 candidate strengthens #804's result verification: no terminal data without positively claimed worker generation, post-ACK original worker generation/requester/fingerprint must remain unchanged. Failure Museum **RMCP-F-0073**, synthetic regression tests and exact-head CI required, no relay/client duplication or runtime mutation.
- Operational sequence after upstream merge: AIfordable authenticates existing original CONTROL_RUNNERS MFA issuer and existing relay, Fabric deploys only approved isolated adapter/tool path, then one original authenticated `runtime_status` with fresh request ID to exact `runner:black` -> target claim -> retained result/digest -> same-issuer explicit ACK and verified readback. Heartbeat, source CI or HTTP 200 never substitute for this receipt.

## 2026-10-22 — #669 receipt publication durability candidate v0.1.79

- Candidate follows merged #800/#801 on latest main. Fix RMCP-F-0071 post-validation parent-fsync failure: preserve 0600 receipt + classify `WheelReceiptPublicationUncertain`, no blind retry; early incomplete file sync still cleans. Exact-head tests/CI before any source merge. No physical host, A6/A7, installed runtime, original-client ACK, self-update or six-role change.
- After this bounded source fix, prioritize actual correct-host serving 0.1.38 wheel/loaded-process inventory from Fabric #924 rather than manufacturing more source versions. #669 OPEN.

## 2026-10-21 — F30 #739 source metadata/readiness decoupled from import

- Main Runner-MCP v0.1.68 source already green/merged PR #786. New branch v0.1.69 adds to existing first-host Q7 zipapp an explicit `probe-release` that requires the existing exact owner-approved signed 33-asset key/roster and calls only original bounded GitHub Q7 metadata/tag admission. A private interactive API token never enters argv or output. Source returns separate metadata-only receipt with all custody/install/ACK flags false. If unknown signer authority / private Black root, remain WAIT without another source-only releaser being mistaken for live progress. Source CI exact head then merge. Physical next: independent issuer trust enrollment/real 33-asset custody and fixed Black bootstrapping, not an update of central six serving roles.

## 2026-10-21 — first-host zipapp safe fixed private-root admission

- CI-green merged #785 v0.1.67 standalone Q7 source zipapp enables operator-local owner-held Black v0.1.30 Python to execute verified source-only `preflight` or `import` (no package/server upgrade). Next exact-head CI candidate v0.1.68 adds a **single hardcoded** `prepare-root` for `~/.local/state/runner-fabric/control-plane-update` under existing 0700 owner-private anchor; no general directory management or A6 log creation. Must not run on operator host until independently checked zipapp source hash and publisher signer authorization, with physical high-level trust. Black local HTTPS authentication PASS but original issuer→result→ACK still WAIT; original central unverified 0.1.38/A6 0/11 untouched.

## 2026-10-21 — F30 owner-Black #739 no-install private Release source milestones

- Black owner-observed `BLACK_AUTH=PASS` with existing original relay, not client ACK. Runner-MCP #782 v0.1.64 wheel RECORD validator merged; #783 v0.1.65 one-shot safe custody merged; #784 v0.1.66 signed owner-key Q7 release + 33/33 API/byte downloader merged CI-green as `0e56ec4897e0a6947cc28707750e22a1a87360de`; #739 remains OPEN. Next v0.1.67 source candidate standalone bounded Python zipapp packs these modules, no installed new Black Runner-MCP version required but signed publisher key authority and real Black owner-local bundle transfer NOT PROVEN. Owner must not execute untrusted source artifact or transfer keys via chat. `preflight` no network/mutation; `import` no install/worker.
- Original serving central 0.1.38 source/wheel unknown, self_update_ready=false, A6 0/11, Fabric #942/#943 protected rollback and #1563 original requester terminal ACK pending. Never substitute release code/CI for live host proof.

## 2026-10-20 — #615 atomic quarantine existing PR #618 MERGED; production still WAIT

- Original draft [PR #618](https://github.com/Blacksp1d3r/runner-mcp/pull/618) was preserved and reconciled with main #531 safe noncreating inspection using a lease-guarded two-parent integration; exact tested head `bcf57059aa7a345f4966f043ff7a5f4c607071e6` merged squash `6cbd6880aaacef020747c5350fcb885d1047c67b`, source version **0.1.62**.
- Existing stable owner-private lock inode, atomic temporary file+fsync+replace+directory fsync, concurrency and restart tests retained; read-only inspection never creates lock or data and refuses orphaned/untrusted hardlinks. First CI negative legacy UTF-8 test fixture repaired without loosening lock invariants; RMCP-F-0064/#0065 SOURCE_MERGED.
- Exact-head validation [#39473776219](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/39473776219), clean Ubuntu [#39473776085](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/39473776085) and attribution [#39473776100](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/39473776100) all SUCCESS. This is a source-only state guard, not power-loss qualification or authorization to advance watcher cursor.
- #531/#615 remain OPEN for actual operator evidence; #616 quarantined cursor and #617 separately authorized replay are not active. Central six-role original serving v0.1.38 remains unchanged; #669/#509 correct-host physical A6 and Fabric #1617/#942/#943/#924 still WAIT.

---

## 2026-10-20 — #531 source v0.1.61 MERGED, operational watcher WAIT

- [PR #780](https://github.com/Blacksp1d3r/runner-mcp/pull/780) v0.1.61 SOURCE MERGED `07ff88dfa34586fbfcc515b666b5482e43594fb5`; exact-head validation #39470630553, clean Ubuntu #39470630582 and attribution #39470630605 ALL SUCCESS. Missing quarantine inspection now reads noncreating (O_RDONLY, private path checks); writer/actual watcher unchanged, Failure Museum RMCP-F-0063.
- Parent #531 OPEN: draft crash-atomic #615 / PR #618 exists but remains unmerged/stale and must be reconciled, followed by #616 safe cursor and #617 authorized replay. Source main 0.1.61 != original serving 0.1.38; six roles/A6/A7 and original-client ACK gates unchanged.
- [Canonical #531 handover](https://github.com/Blacksp1d3r/runner-mcp/blob/main/handover/RECOVERY_531_READONLY_20261020.md).

---

## 2026-10-20 — continuation checkpoint: #744 safely merged, runtime admission WAIT

Existing PR #744 (not a duplicate branch) was rebased semantically onto v0.1.55 `main` by a lease-protected non-forced merge commit, CI validation #39455822522 and attribution #39455821986 both SUCCESS; squash source merge `67ebbff96dd6708fff927663c01bf0563258550b`. Synthetic long stateless `ghs_APPID_JWT` tokens are now additionally tested in wrappers/truncation, no real credentials or live server changes. #725 cross-project review remains a separate item.

Read-only original-client live central 0.1.38: serving provenance NULL, `self_update_ready=false`, A6 0/11, two Doctor FAIL, Fabric bridge ready/read-only, Agent Bus relay UNKNOWN and execution OFF, release mirror private bindings unconfigured; Q7 private configuration incomplete. Continue the independent source/test backlog without claiming live success. Core upgrade gate remains Runner-MCP #669 + Fabric #1617/#942/#943/#924 + Fabric #1556 live original-client ACK, #1563 Black target acceptance and AIfordable #585 relay continuity (AIfordable #609 concerns Claude/Qwen workspaces only). No self_update, replacement of six roles, second relay or OIDC/MFA work.

---

## 2026-10-19 — Last release sequencing source checkpoint

Shared Fabric #924/AIfordable #609/Runner-MCP #662/#669 flow is the canonical owner split. Source main 0.1.41; earlier #743 0.1.41 duplicate needs owner reconcile; stacked #745 0.1.42; independent #750 source branch now reconciled to main and candidate 0.1.44 DRAFT; #753 ready-gate source 0.1.45 DRAFT, prior head 6a2c880... CI 3/3 SUCCESS. Branch protection read 403; new admission not required/atomic, no merge queue support. Need #743/#745 unique version merges then exact-head rechecks on #750/#753. Central server 0.1.38 unverified. No installed runtime or private host mutation has occurred in this doc-only checkpoint.

---

## 2026-10-19 — PR #742 current source reconciliation

Added offline installed-wheel/RECORD comparison, composed the existing detached signature / offline evidence chain with it, tested tampering and no live-verification claims. Tightened `server.py` revision provider to require both source revision and artifact digest matching the loaded build version (still source-only, no trust issuance). Correct-host live witness/provider remains absent. CI exact prior head: version gate, 95 tools, Ruff, 3386 pytest, MCP metadata all PASS; whitespace failure at five documentation lines (this commit removes them). Rerun on current source head before merge. Fabric A6/A7 existing operator receipts are real partial acceptance, not to be repeated; their final remaining gaps are Fabric-owned. Keep historic self-update state intact, no tunnel/cron/install/deploy operation.

---

## 2026-10-19 — Complete source safety scope for PR #742, do not infer live reconciliation

Source code changes include (1) defensive active revision metadata provider `LookupError`/`AttributeError` handling (RMCP-F-0045), and (2) exact `clean_head` shape/clean/40-character lowercase commit validation and bounded ValueError (RMCP-F-0046). Their tests reject self-update readiness/job queue on missing proof; no branch code claims a trusted serving generation. Source version now 0.1.40 aligned in four registries. GitHub Actions exact-head validation is not yet terminal; keep PR draft. Remaining correct-host independently protected signer/wheel/RECORD/imported-generation and original-client proof is operator-only; historical transaction untouched and A6/A7 external.

---

## 2026-10-19 — Release version guard corrected / exact-head CI pending

2026-10-19 checkpoint: resumed PR #742 at existing branch; found independent deterministic source release-gate failure: changed src/runner_mcp/self_update.py while source candidate stayed 0.1.39. Bumped version to 0.1.40 across four metadata files and CHANGELOG (commit 4f40dd2115cd14c02ab42f08bdb58e09a8979ea2). Static parity checked in repo contents; exact-head automated CI pending, do not claim full validation or merge. GitHub-hosted jobs queued with no runner assigned, billable time zero at inspected run; outage/quota conclusion UNKNOWN. Self-update active process provenance remains unavailable from first-party version 0.1.38. Existing offline signed evidence and receipt primitives do not prove loaded serving process. Never rewrite old self-update state; do not add another updater or use shell/SSH. Source PR remains draft, separately blocked live admission #669/#341/#590 and Fabric A6/A7.

---

## 2026-10-19 — #669 PR #742 exact-head qualification and physical boundary

Resumed existing PR rather than opening another. Read AGENTS, roadmap/dependencies, current handovers, diagnostics topology, #669/#341/#590, Fabric #924/#942/#943 and existing offline provenance code. Live read-only version 0.1.38; both Doctor FAILs are safety refusals; historical transaction stays untouched. Same branch now includes synthetic provider exception containment (RMCP-F-0045: `LookupError`/`AttributeError` fail to unknown), negative source tests, separated design for independently attested serving generation and reconciled diagnostic roadmap/decision/failure records. Do NOT assume CI green: runs on older exact head `068e96ac` queued; new exact-head required. No live install/restart/tunnel/credential/secret or new updater. Once CI green, inspect branch rules and real review requirements before ready/merge; if still queued keep draft and record CI as blocked, then resume another independent safe source issue. Actual Doctor green depends on a separately authorized correct-host serving-generation witness and separate manual-baseline receipt, plus original-client ACK and Fabric A6/A7.

---

## 2026-10-17 — Source recovery PR #734 refreshed; live non-serving Black stage now COMPLETE

Previous #732 PR #734 was conflicted with independently merged v0.1.36 GitHub token masking; re-integrated **same PR**, retaining source fix and regression, reconciling main to `22c48ee78957e1da50c4da935dff90c5a79c6659` with unpublished 0.1.37 version metadata. Branch `fix/732-recovery-no-bytecode-on-current-main-20261017`, current recorded head `3f09078d6b0f5299b861d903e714aa242fafdcd3` (recheck live). Added fail-visible operator Git status guard and RMCP-F-0043 Failure Museum; three exact-head CI jobs completed SUCCESS; squash merge confirmed, PR link https://github.com/Blacksp1d3r/runner-mcp/pull/734. No source code staged/deployed to a host in this session.

**Reconciled physical operator facts (not newly performed by this agent):** on *new Black*, one-time recovery finalize against pre-approved private digest produced verified **non-serving** stage `stage_complete=true` and all activation/enrollment/ACK false. Runner-MCP #723/#716 and Fabric #1562 closed. Owner-local read-only status on Black proved default base config/env/projects all absent; `agent-bus status` generic error was setup prerequisite, not reason to redo stage. UX issue #735 open. Actual owner-private base setup, dedicated relay subject/credential, Fabric #1563 original-client command/result/ACK, A6/A7 rollback and public site are all NOT DONE. Existing central MCP serving 0.1.27 remains unqualified for foreign-host status/mutation; no credential/DNS/disk/Claude action.

**Next safe action:** #734 already CI GREEN and SOURCE MERGED `4ac5d0c85674f91ed882588cb1b323deefc73e11`; move to separately scoped #735 source-only safe NOT_INITIALIZED status and coordinate Fabric #1563 private owner-local prerequisites. No CI or source merge grants live host authority. Avoid old failed-stage operator steps and stale upstream handover below.

---

## 2026-10-17 — Fabric release metadata admission merged, GitHub token suffix guard pending

**First verified child COMPLETE / NO LIVE DEPLOYMENT:** GitHub Release publisher for Fabric Q7 was already successful and digest-qualified in Fabric; existing Runner-MCP remote updater previously only knew Actions artifacts and local custody. Read-only source child [Runner-MCP PR #729](https://github.com/Blacksp1d3r/runner-mcp/pull/729) merged squash `de7a0d7b5d51a27949cb6868125a4636411178e5`, exact PR head `75004ae076e3d3c77779a7c0a0bef3e16c5d4c02`; commit attribution workflow #39059117322, clean Ubuntu #39059117379 and validation #39059117347 (Ruff/pytest, built artifact, clean demo) ALL SUCCESS. New *source-only, unpublished* `0.1.35` `fabric_release_assets.inspect_exact_release` checks the exact fixed-repository tag and tag ref, prerelease, SHA, bounded unique file IDs/names/sha256 digests (required bootstrap/manifests and one project wheel); `FabricUpdateManager.release_assets_readiness` reads only two fixed GitHub API metadata endpoints, **does not download files, change the existing update consumer, touch private storage, upgrade Fabric/Claude or grant mutation**. Runbook: `docs/operations/FABRIC_RELEASE_ASSET_ADMISSION.md`.

**Second independent safety child COMPLETE / SOURCE_ONLY:** Synthetic inspection exposed that `gh[pousr]_` alphanumeric-only bounded log redactor could fail to hide suffixes separated by `_`/`-`, a possible token data leak (no actual incident proven). Canonical issue [#730](https://github.com/Blacksp1d3r/runner-mcp/issues/730), fix PR [#731](https://github.com/Blacksp1d3r/runner-mcp/pull/731), tested candidate `0.1.36`, head `4414524ce926ea7cea5949c29f8e663432a13531`, main base `de7a0d7b5d51a27949cb6868125a4636411178e5`. New tests cover synthetic long GitHub App stateless tokens with separators and log truncation, without real secrets. **All exact-head CI passed:** validation #39059688875 (Ruff/pytest, built artifact, five-minute demo), Clean Ubuntu #39059688876 and attribution #39059688921 SUCCESS. PR #731 squash merged to main commit `022b9e24e15e116c639aef8e6227f74e531aae4b`; GitHub main and merged PR independently verified. Issue #730 closed. This fixes source-only prospective partial log masking, not a proven leaked authentic credential nor an installed runtime; source candidate 0.1.36 is still not a public release.

**Remaining blockers**: release-asset metadata is not a trusted 33-file download + immutable manifest/SHA256 verified **owner-only local custody importer**. That next child requires a fixed source and exact GitHub Release asset ID API path, strict official redirects (never forward bearer), per-file bounds/corruption tests, atomic unique target and existing `FabricUpdateManager.start_local` under current original-host authority. Independent archive mirror remains unconfigured, so GitHub Releases isn't an independently restorable backup. The previously observed lab Fabric slot lacked Q7 inspector and the older coder worker on 8030 was not changed. Exact target first-party Agent Bus identity/rollback, source checkout and 3 real provider-free Fabric Q7 original-client ACK cases remain WAIT. **Never** use the central connected Runner-MCP's own localhost as proof of a different worker host, copy coder tokens to central, overwrite shared project storage or repeat already-passed Q7 ASGI tests.

**Next safe action**: #729 and #731 are both source-complete, exact-head CI green and merged; the next unclaimed child is the **actual fixed-repo exact release asset bytes importer** into immutable user-private local custody, with negative wrong-asset-ID/domain, token-stripping, sha256 manifest, replay and rollback tests. This must not silently install, dispatch work, or touch the current lab Fabric/Claude listeners. Keep the earlier Actions artifact consumer as-is until the new one is independently qualified. Review Runner-MCP issue #381 and Fabric #972 for first-party target identity before any physical stage.

---

## 2026-10-17 — #719 merged, Black physical pip failure remains OPEN

Runner-MCP #718 read-only old failed-stage diagnosis SOURCE_COMPLETE in PR #719, merged `e336735f1f249971a93e3666ee46387953cc377e`; exact tested source head `1b49e3052919efda1c61c857a52de2b94261ebdd`. Workflow `39045168201` validation (Ruff/pytest/artifact/demo), `39045168205` clean Ubuntu, `39045168175` attribution all SUCCESS. No outstanding review threads. Canonical child `roadmap/children/718-failed-stage-diagnosis/{TASK,STATE}.md` marks source complete. Source-only version candidate 0.1.30 NOT released, not on Black, central runtime 0.1.27.

Open physical RMCP-F-0030 [#716](https://github.com/Blacksp1d3r/runner-mcp/issues/716): original Black stage script at earlier revision `a2d34dc80550ef744acf0ff927344b000a832dcc` ran once then stopped `existing_installer_failed` with pip RC1 and no marker/CLI. Preserve evidence, no auto retry, cleanup, new site, relay credential or format. Need operator-local read-only OS package inventory to confirm the ROOT CAUSE, then separately authorized venv prerequisite correction and new checked/plan-confirmed stage generation. New `diagnose` can inspect original private manifest/old stage from a separate trusted new checkout WITHOUT executing anything in old venv; cannot repair or attest. Fabric #1562 physical stage and #1563 Agent Bus ACK blocked.

---

## 2026-10-17 — #718 failed Black stage readonly diagnosis, physical recovery BLOCKED

Physical operator's FIRST Black `stage` attempt, pinned to Runner-MCP source merge `a2d34dc80550ef744acf0ff927344b000a832dcc`, failed: `existing_installer_failed`, initial failed prefix/venv remains; read-only pip RC1, ensurepip RC1, missing runner executable and stage marker. No automatic replay, re-run, cleanup or Python/OS install authorized. Root cause UNKNOWN until separate owner-local read-only package checks. Failure Museum #716 / RMCP-F-0030, source child #718. This branch adds read-only `diagnose --manifest` for fixed old-stage metadata from a new checkout. Existing `plan`/`stage` behavior preserved; output always marks release/ACK unverified and no source-runtime privilege. Candidate source version 0.1.30 (unpublished), exact HEAD/CI not yet qualified. Fabric #1562 and #1563 BLOCKED. After CI: guarded source PR merge, evidence/handover update; next physical operator check remains mandatory; NO Black site/Claude/relay work.

---

## 2026-10-17 — #713/#714 source merge receipt; physical target still WAIT

Merge: PR #714 head `68e569d7964fe92abd8516a9cd5a6144f5f8fb97` → main squash `a2d34dc80550ef744acf0ff927344b000a832dcc`. Exact-head validation #39036840912, Clean Ubuntu #39036840935, attribution #39036840862 all SUCCESS; no unresolved review threads. Local first-host stage source, regression tests and operator docs complete. This updated record supersedes all earlier mentions of PR #714 pending CI; do not redo changes or version bumps.

Stage has NOT run physically on Black. All live first-party site operations still WAIT: connected original Runner-MCP 0.1.27 has read-only Fabric bridge and Q7 not configured, relay unknown; wrong-host status must not masquerade as `host:black` delivery. Next one-time owner/local terminal step is source review and private 0600 manifest → `identity` → `plan` → explicit `stage` (no root). Then separate owner-private Runner-MCP/Agent Bus enrollment, independently verified original-client request/result/ACK, reversible managed activation and websites. No SSH/DC fallback; no HDD formatting; no public DNS change. Failure Museum RMCP-F-0029 explains CI script import surprise.

---

## 2026-10-17 — First-host bootstrap source #713/#714, never remote-activate

User decision: build the ONE-TIME operator-local first-host bootstrap because connected central Runner-MCP/Fabric lacks qualified Black target capability; NO broad remote shell/SSH/Desktop Commander fallback. Branch `feat/713-managed-host-first-stage-20261017`, PR #714 OPEN. New `scripts/managed_host_bootstrap.py` is physically operator-run, strict private asset/host pin → read-only plan SHA → explicit stage via original `install.sh` in entirely separate non-serving private root → pip/CLI smoke → private marker `service_activation=false, relay_enrollment=false, original_client_ack=false`. No actual Black machine touched. Failed or reattempt stage never auto-deletes or restarts. Test file `tests/test_managed_host_bootstrap.py`; runbook `docs/LOCAL_HOST_BOOTSTRAP.md`.

First PR-head validation #39034626468 FAILURE on *expected* version gate `shipping tools/code changed without a new version` before tests; attribution #39034626490 SUCCESS. Four canonical version files now updated 0.1.28→0.1.29, CHANGELOG/README updated, and additional manifest TOCTOU regression included. Current final HEAD pending CI; never reuse failed earlier result for merge. Source 0.1.29 is an UNRELEASED candidate, not live Runtime 0.1.27 and not an approved package release. Next action: exact-head CI full validation, clean Ubuntu, attribution; fix real defects, guarded source merge, record merge/CI on #713 and cross-project #1554. Then separately operator-attended private Black checkout and stage, owner-issued identity/secret enrollment, Agent Bus original-client ACK, reversible activation. Not a second management agent or website deployment.

---

## 2026-10-17 — First physical Runner-MCP upgrade ACTIVE 0.1.27, rollback timer canceled

**Actual host cutover is DONE and retained.** Do not repeat v0.1.9->0.1.27 install, rerun updater, recut cron or recreate the now-canceled 15-minute revert timer. Already-connected original ChatGPT MCP client AFTER the operator stopped the transient rollback timer reports serving and installed v0.1.27, Fabric handshake ready and 2/2 workers available; operator's six managed cron roles all `installed=yes/enabled=yes/active=yes`, loopback listener reallocated to new process. User separately demonstrated `systemctl is-active <ephemeral revert timer>` -> `inactive`. Old executable/cron escrow retained. No code PR/version bump.

**Caveats:** currently running 0.1.27 is an isolated staging-path virtualenv made active by controlled cutover, so the operator MUST NOT delete or relocate it just because its directory name says stage; cron pinned executable and active launcher currently depend on this specific path. Loaded artifact SHA/source revision not independently attested; `self_update_ready=false`, doctor source_baseline_drift/active_revision_unavailable, A6/probe unavailable, Fabric mutation false. Timer inactive means no automatic local revert armed; ability to manually reinstall old release from retained escrow is distinct from an A7 independently demonstrated failback. No false healthy/green fleet claim.

**NEXT independent narrowly-scoped work:** maintain this confirmed live 0.1.27 stable, keep old release and cron backup, inspect release custody/serving python + wheel metadata read-only if authorized; create independently authenticated wheel/source receipt before any further control-plane mutation; reconcile self-update historical baseline only via supported verified operator procedure rather than manual JSON rewrite; then A6/A7 staged recovery/original-client ACK qualification. Do not launch additional update or Fabric mutation while unqualified. See #341/#669 and Fabric #924/#942/#943. All older notes that call 0.1.9 active are superseded.

---

## 2026-10-16 — Real-update-only operator handoff / immutable dependency mismatch

Directive: STOP version-development, tool/code PRs and alternative updaters; pursue actual controlled on-host installation of existing main. Existing topology known. Last observed original-client v0.1.9, source/digest NULL, `self_update_ready=false`, restart/recovery not pending, self-update job historical completed. Current source v0.1.27 CI green but NOT installed.

Static proof made in this session: source `pyproject.toml` at v0.1.9 installed-associated commit `e7cb9162d686b5992b3862a4b61f85980cbdfbd4` versus v0.1.27 `main` adds required runtime `cryptography>=44,<51`. Established `docs/SELF_UPDATE_COMPATIBILITY.md` gates exact dependency mismatch and `--no-deps` self-update; direct self_update remains ineligible even if active revision guard were repaired. Normal attended dependency-resolving isolated-prefix install is the existing safe path; do NOT ship new updater code or alter historical self-update-state to bypass. Exact staged source candidate can pin source merge `265dc1fc0866e35df07b05f6bcf3addee4f8dafa`; candidate CI artifact is explicitly unapproved, not a release approval.

Connected read-only evidence: runner_mcp_control runtime_status/doctor/build_identity/safety/bridge; Fabric host read-only inspection and snapshot (peer degraded/relay evidence unknown, mutation false); optional known_project_preflight and list_releases gave unstructured errors (UNKNOWN, not approval or absence). Host-side process/launcher/baseline independently attested? NO. Host connected via authorized controller? NO. Operator absent. A6 off-target 0 of 11, A7 actual physical revert and original-client ACK UNQUALIFIED. No update or service restart attempted. GitHub #341 and Fabric #924 source-of-truth comments include detailed safe handoff.

Next EXACT gate: when operator has access to already-known private host, run non-secret READ-ONLY exact listener PID/launcher/venv and managed-autostart ownership checks, identify old intact recoverable wheel and supervisor. Source-reviewed install.sh ALWAYS finishes with a BIN_DIR launcher symlink; separate staging MUST override BOTH RUNNER_MCP_INSTALL_ROOT and RUNNER_MCP_BIN_DIR to fresh non-serving private directories. Its internal pip install resolves the new dependency, then import/CLI stress checks are bounded. NEVER invoke installer with default BIN_DIR on serving host during stage (would overwrite current launcher). Independently build/install exact candidate with dependencies to a NEW non-live prefix using existing install.sh, verify pip check, hashes, import+CLI and isolated MCP client; do not switch active symlink until a separately documented rollback/recovery and post-switch original-client ACK are ready. Never use a CI artifact prefixed unapproved as approved custody; do not force-activate through blocked self_update API. No new version bump; if blocked, record the real permission/host constraint and stop rather than guess.

---

## 2026-10-16 — F30 Runner-MCP update-chain continuation; exact source and original-client boundaries

Completed source merges: #706 v0.1.25 sanitized optional Fabric guest read status `262fd4e25a9a0ad63a02c5ad825f288998775656` (full validation/Ubuntu/attribution GREEN); #707 v0.1.26 sanitized read-only GitHub/local update preflight `000903bde5d6f81d9507fca95c0302f7364294e6` (all GREEN); #708 authenticated in-process MCP wire regression `6e3e8e9dcffb9a6fe7b6fb4b7436612f1ad2fa1a` (validation #38933713969 and attribution #38933714024 SUCCESS; TESTS ONLY, source still 0.1.26). These ensure a missing optional guest or nonready artifact does not become a generic opaque error / implied authorization; neither deploy nor attest runtime.

PR #709 v0.1.27 A6 security restack of historic #655 squash MERGED `265dc1fc0866e35df07b05f6bcf3addee4f8dafa` from exact head `6f75e21b78badea7d0345c1125070809a5a17f83`. Terminal validation #38934210559 (Ruff/pytest/build/demo), Ubuntu #38934210595 and attribution #38934210533 all SUCCESS. Old #655 closed unmerged as superseded, no competing code path. Child STATE under `roadmap/children/509-a6-symlink-guard-restack/` COMPLETE_SOURCE_ONLY, canonical Failure Museum RMCP-F-0026 SOURCE_FIXED_LIVE_UNQUALIFIED. No host activation or real A6 journal proof.

Active connector still Runner-MCP 0.1.9, source/digest unknown, `self_update_ready=false`. Fabric handshake READY but A6 unavailable and mutation disabled. Desktop/host access not currently available through authorized controller. No server install, service restart, private storage mutation, credentials, automatic rollback timer or actual canary performed. True blocker for live rollout is independent correct-host/process wheel provenance (#669 / AIfordable #428), same-original-client ACK and separately recoverable canary (Fabric #924/#942/#943). GitHub source merge is not host acceptance. Preserve user preference to keep source development moving while rollback timer is deferred until customer rollout.

---

## 2026-10-15 — Live Runner-MCP 0.1.8 preserved; 0.1.9 stage gate BLOCKED_EXTERNAL

- Current source `main` includes Runner-MCP 0.1.9 PR #683, merged `e7cb9162d686b5992b3862a4b61f85980cbdfbd4`. Exact-head PR run `38630452366` and independent clean Ubuntu installer `38630452355` + attribution `38630452496` all SUCCESS. Source fix binds the Fabric peer to exact component identity and only mandatory core tools on reconnect. The *live original ChatGPT connector* is still 0.1.8, not the merged 0.1.9.
- Current original-client baseline: Fabric handshake ready at `51c37f1eac65951e15a5122b89f368aa6e18c1f5`, queue idle with 2 test workers, but host-inspect gives bounded unavailable and operational-snapshot still fails. Live #681 remains OPEN; no successful post-update probe exists.
- Doctor: one active-revision attestation failure + three warnings, stock self-update unready (`self_update_ready=false`), active wheel provenance #669 open, A6/A7 #942/#943 independently unqualified. Do not invoke self-update or treat unapproved CI PR artifact as authorized release.
- Private owner-only stage helper prepared and Python syntax-checked in originating conversation, not committed or executed; no staging receipt yet. Independent systemd persistent rollback activator prepared offline and syntax-checked but NOT run. Do not use the employer-managed workstation for these files or SSH. Operator must first run stage-only helper from authorized private computer, inspect printed source/wheel/cron receipts, then explicitly enter the supervised activation window while original-client checks are available.
- Relevant GitHub issue #681 and merged documentation PR #684 (squash `eb396cc10d6bbe17eb0691197c45012c0a4f0d76`). Public-safe canonical details are already at `handover/CURRENT_STATE.md` and `docs/diagnostics/topology/SYSTEM_TOPOLOGY.md`; do not duplicate private host paths or tokens. Current status `BLOCKED_EXTERNAL`, exact next step: operator stages 0.1.9 WITHOUT touching active cron/tunnel; review receipt BEFORE rollback arming or activation.
## 2026-10-10 afternoon — #638 real JSON Schema proposal regression LANDED; physical authority unchanged

Independent BPA-02-T source-test [PR #638](https://github.com/Blacksp1d3r/runner-mcp/pull/638), exact reviewed head `3c02f04167075e59f6d872359ce1b404b02c90cc`: attribution `38052880661` SUCCESS, validation `38052880714` Ruff/pytest + built artifact + clean five-minute demo all SUCCESS, Clean Ubuntu installer `38052880727` SUCCESS; squash MERGED `5231c6814d8bc80d9ddc7eba7a2e5fb44212e708`. `roadmap/children/bpa-02-schema-validation/{TASK,STATE}.md` and child index now mark COMPLETE_SOURCE_ONLY. Existing `tests/unit/test_repository_manifest_candidate.py` had self-tested with a bespoke miniature interpreter; now uses dev-only OSS `jsonschema>=4.23,<5` and real `Draft202012Validator.check_schema/validate` with synthetic fail-closed negative cases. No changes to proposal YAML/JSON schema or executable runtime configuration; Failure Museum RMCP-F-0018.

**Live authority remains BLOCKED.** #630/#634 still OPEN: no proven Git primary/single writer, physical isolated restore, independent storage receipt, correct Fabric lease/fence or operator approval; root `project.yml` remains absent. #590 installed build/tunnel request↔response lineage still unverified; #587/#588 physical backup/restore still unproven, preserve GitHub artifacts. #381 is exclusively under another active chat (that chat's #637 source changed main before this task; do not duplicate). Fabric #1428 and PR #618 remain separate owner/review lanes. No production host/tunnel/service/mount/credential/deletion/Claude action took place.

Next: #634 owner-approved private read-only Git/storage evidence and isolated restore in its own lane; #590 approved installed build/catalog plus opaque request↔response correlation. A docs/source CI pass never grants deployment or storage authority.

## 2026-10-10 afternoon — #590 mixed-result connected probe evidence MERGED (no #381 work)

[PR #636](https://github.com/Blacksp1d3r/runner-mcp/pull/636) exact head `e35513459760107e0e555f66313360b5f5884fbc`, attribution `38052251708` SUCCESS and full validation `38052251712` Ruff/pytest, built artifact, clean demo all SUCCESS; reviewed, squash MERGED `74faab4c1a5f1b9111cf0c847e2e931af91d2619`. New `docs/diagnostics/CONNECTOR_PROBE_MATRIX_2026-10-10.md` and canonical triage/Failure Museum updates record one connected session's bounded facts.

Structured responses: `list_projects` includes runner-mcp in six staging projects; `project_capabilities` generic adapter/project root available; `queue_status` zero queued/claimed/running and two available workers; `safety_status` operator stop inactive; `runtime_doctor` WARN with only 12 checks, 0 failures and 3 warnings. Generic tool errors for `build_identity`, `project_status`, `worker_status`, file metadata, project preflight and Fabric mirror/bridge/host readiness; some private Fabric preflights surfaced only generic nested `INVALID_ARGUMENT`. Same source `cfg.public_summary` supports list/status projection, so classification is **mixed-success unlocated ingress/dispatch/serialization/return-lineage**, NOT a proven bad Git project, total tunnel outage, correct installed generation or qualified physical storage.

#590 is **OPEN** for approved operator-private installed build/schema/client catalog fingerprint and single known-good vs failing request with opaque ingress/dispatch/delivery correlation; do not restart/update/rotate keys or invent host identity. #634 / #630 remain **OPEN/BLOCKED_EXTERNAL_AUTHORITY** for actual local Git primary, one-writer fencing and isolated restore. `project_root_available=true` does not qualify primary or independent archive. #587/#588 remain physically unproved; preserve provider artifacts. #381 work exclusively belongs to the separate active chat; no competing branch/runner/Claude tasks touched. No production mutation or private topology exposure.

Next safe external operator step: perform the authorized read-only first-divergent-edge correlation for #590 or approved private source authority admission for #634; independently assigned reviewers handle PR #618 and Fabric #1428. Avoid a new source-only code fix until the installed generation and failing edge are known.

## 2026-10-10 — Final #630 issue closure reconciliation
After docs-only PR #635 merged, GitHub read-only checks unexpectedly found parent #630 `CLOSED` while #634 remained `OPEN`. The closure trigger/actor is not independently proven; it must not be interpreted as acceptance. Explicitly REOPENED #630 via GitHub, with `state_reason=reopened`, and kept operator gate #634 OPEN. Failure Museum `RMCP-F-0016` records this recurrence. #381 still belongs to other active chat, not this lane. All three blueprint PRs #632/#633/#635 are merged with exact full CI green; no approved root project.yml, physical Git authority, independent restore, Fabric lease, service/tunnel/host change or archive deletion. Next owner action is read-only #634 authority qualification, not rerunning completed source changes.

## 2026-10-10 — #630 blueprint source children LANDED; #634 operational Git authority BLOCKED (final checkpoint)
This chat did **not** touch #381 (separate active Claude owner/chat).

BPA-03 [PR #632](https://github.com/Blacksp1d3r/runner-mcp/pull/632), exact head `a3614c5172a06879ac672c34033a9fb462aa8223`, attribution `38046631374` and validation `38046631455` ALL SUCCESS; merge `a59875b943441b19ba864ae6643ef9458541020c`. Legacy task index and future TASK/STATE convention merged; `bpa-03/STATE.md` COMPLETE. Historical #381 child never modified.
BPA-02 draft-only symbolic YAML and JSON Schema [PR #633](https://github.com/Blacksp1d3r/runner-mcp/pull/633), exact head `bcf90a3c7525c46956bb2a11a3d7a426d7455817`, attribution `38046821035` and validation `38046821043` ALL SUCCESS, merge `261aed632fd2539af33896ba6574ff4d6b05d536`. Synthetic invalid authority/private-field tests added; early Ruff I001 corrected, Failure Museum RMCP-F-0014. `bpa-02/STATE.md` COMPLETE means *design source only*, no qualified root manifest.
Remaining host/source authority [issue #634](https://github.com/Blacksp1d3r/runner-mcp/issues/634) has blocked `bpa-02b/{TASK,STATE}.md` from docs [PR #635](https://github.com/Blacksp1d3r/runner-mcp/pull/635), exact head `014445d226b6da6f03b77ab87bad3d02433e43fe`, attribution `38047164866` + full CI `38047164865` ALL SUCCESS, reviewed and MERGED `5e364a0224afce8ce7004bd4fd65ad326e0e9c6b`. `bpa-02b/STATE.md` remains BLOCKED explicitly; #630 and #634 must remain OPEN.

There is **no root `project.yml`**, no verified local Git primary, delegated independent storage/fenced mirror/restore evidence or true Fabric lease/approval. The proposed `project_manifest_candidate.yml` is documentation outside root, `BLOCKED_AUTHORITY` and `UNKNOWN`, not an authorized runtime input. No GitHub artifact deletion, live backup copies, restore, host/tunnel/service/restart/credential/mount/storage changes. #587/#588 still waiting for independent physical custody, #590 installed version/response lineage unqualified, Fabric #1397 owned separately.

Next safe operator-owned step: #634 BPA-02B.1 **approved private read-only** canonical Git/source authority admission; then isolated restore/fencing and separate strict promoted manifest/approval. Do not resume issue #381 from this lane or bypass AIfordable/Fabric authority. No further safe independent code mutation is implied by these docs.

## 2026-10-10 — This Runner-MCP lane excludes #381; blueprint #630 source children reconciled
User explicitly assigned operational Claude #381 to a **different active chat**. Do not claim, branch on, restart, deploy or duplicate that work; issue #381 remains operationally OPEN there.

Independent #630 outcomes:
- BPA-03 legacy/new-child mapping [PR #632](https://github.com/Blacksp1d3r/runner-mcp/pull/632), exact HEAD `a3614c5172a06879ac672c34033a9fb462aa8223`, attribution `38046631374` + full validation `38046631455` ALL SUCCESS, reviewed, squash MERGED `a59875b943441b19ba864ae6643ef9458541020c`. `roadmap/children/bpa-03/STATE.md` COMPLETE. Historical #381 and diagnostic components indexed **without edits**.
- BPA-02 symbolic manifest **proposal only** [PR #633](https://github.com/Blacksp1d3r/runner-mcp/pull/633), exact final HEAD `bcf90a3c7525c46956bb2a11a3d7a426d7455817`, attribution `38046821035` + full validation `38046821043` ALL SUCCESS; reviewed, squash MERGED `261aed632fd2539af33896ba6574ff4d6b05d536`. Strict proposal-only `project_manifest_candidate.yml` + JSON Schema and adversarial synthetic unit tests. Earlier CI `38046762677` failed a Ruff I001 blank-import separator only, corrected on final head. No root `project.yml`, no proven local Git primary, storage namespace, independent restore or Fabric lease; `BPA-02/STATE.md` COMPLETE applies **only to source design**.
- Remaining real authority is [#634](https://github.com/Blacksp1d3r/runner-mcp/issues/634) / BPA-02B. Docs-only [draft PR #635](https://github.com/Blacksp1d3r/runner-mcp/pull/635) proposed the blocked child contract and index; HEAD `014445d226b6da6f03b77ab87bad3d02433e43fe`, attribution `38047164866` and validation `38047164865` **PENDING** at checkpoint. Keep #630/#634 OPEN for verified owner-authorized physical authority, single-writer fenced Git, isolated restore and approved future operational schema/manifest. No source-only PR can grant machine authority.
- AIfordable #537 / Fabric #1397/#1428 remain separate operators; #587/#588 independent release custody and restoration remain OPEN without physical receipts; #590 current connector/source generation still unqualified. No production services, tunnel, credentials, host storage, GitHub artifacts or #381 workers touched.

Next safe step here: check PR #635 exact-head all CI and review; if source-docs green merge while keeping #634 BLOCKED; then reconcile GitHub/current handover and stop only if remaining tasks need real independent operator authority. Never infer successful restore or runner health from source CI.

## 2026-10-10 — #381 source PR #628 exact-head CI checkpoint (supersedes previous)
#381 remains highest-priority user request: Claude project acceleration. Source draft [#628](https://github.com/Blacksp1d3r/runner-mcp/pull/628) branch `feat/381-fixed-rootless-coder-actuator`, exact HEAD `e88e880c1c8db307d94c558250d12ee119c35e48`. Current attribution run `38045484328` SUCCESS; validation `38045484330` Ruff/pytest SUCCESS (after fixing duplicate `action` test-helper invocation; previous run had 2 fixture-only errors, 2,657 passes), built artifact SUCCESS, clean five-minute demo IN_PROGRESS as last confirmed. No merge until all terminal SUCCESS and exact head/mergeability reconfirmed. Original Ruff UP022 corrected on earlier branch revision. Source-only fixed rootless actuator, trusted Fabric verifier absent by default, no live service activation/Claude dispatch. Coordinated source readiness with Fabric #1172 (issue comment #6096633905), Fabric typed proposal #1422 still draft. Operator host and Fabric lease/fencing/return path remain blockers. Keep #381 OPEN after source-only merge until AIfordable #370 and Fabric #972 live proof plus safe capability projection are complete.

## 2026-10-10 — Fabric #1397 owner has active #1428; exact lint blocker localized
Fabric #1397 is actively continuing in a separate owner lane via [draft PR #1428](https://github.com/Blacksp1d3r/Runner-Fabric/pull/1428), exact HEAD `e3521f49ba996b378fdc132b8a922cc04b2bebcf`. CI attribution `38042060760` SUCCESS. Foundation `38042060585` FAILED strictly `foundation.lint` Ruff `C408` in `tests/test_storage_binding_evidence_gate.py:9` (`dict()` to literal). `foundation.tests` and `foundation.doctor` are SUCCESS. Read-only diagnosis passed to its owner as PR comment #6096292386; no competing Fabric branch or workflow rerun. After owner correction require fresh exact-head Foundation+attribution CI. #1428 is read-only fail-closed AF-SB evidence work, NOT live service/physical namespace delegation; its ongoing work must not be duplicated by Runner-MCP. Issue #1397 OPEN; #587/#588 physical acceptance remains blocked.

## 2026-10-10 — Read-only connector split evidence and #618 CI reclassified
#590 further same-session read-only evidence: `fabric_operational_snapshot` returned structured `runner.fabric/operational-snapshot/v1`, `degraded=true`, `agent-bus.relay` unknown with `reason_code=evidence-unavailable`, `execution_enabled=false`, `mutation_enabled=false`, capacity unknown. `list_projects` failed with generic internal tool error. Alongside `runtime_doctor` WARN (older 12-check vocabulary) and generic failures from `runtime_status` / `build_identity`, these prove **mixed tool outcomes**, not confirmed shared installed/runtime identity or healthy worker queue. Issue #590 comment #6096271084. No tool retry loops, host changes, tunnel resets, credential rotation or live deployment.

Independent #618 read-only review (ownership preserved): draft/open exact head `eb7e9fdc8699cd461e39176ff52f89d71669428a` is currently mergeable/clean but left OPEN. Attribution `37963241193` SUCCESS, latest validation `37963241191` all 3 jobs SUCCESS (Ruff/pytest, built artifact, clean five-minute demo). The former external MCP Registry timeout no longer blocks the current CI; source-only quarantine ledger still needs missing-vs-ever-initialized semantics and power-loss/rearm/cursor convergence review under #615/#616/#617 before merge/activation. Owner informed in PR comment #6096268341; publisher check must not be bypassed. No code changes to #618.

Source #590 PR #627 is ALREADY MERGED at `e06fe5b7f44c92ae22d4fa291a142b6b67803db3` with full exact CI green, but installed connector version/return lineage remains unknown. Physical protected archive custody still BLOCKED by AIfordable #537 `qualified:false` and Fabric #1397 unbootstrapped dedicated namespace; Runner-MCP #587/#588 remain OPEN, no 2/2 off-primary copies and no offline restore proof. Retain GitHub artifacts.

## 2026-10-10 — Final mirror re-verification #626 MERGED, #587/#588 remain physically BLOCKED
Runner-MCP source-only PR [#626](https://github.com/Blacksp1d3r/runner-mcp/pull/626), branch `fix/587-final-mirror-reverification`, exact head `abd2c4eb05348b86b87e09f65acd5cf149d98972`, attribution `38038139765` SUCCESS and validation `38038139723` SUCCESS (Ruff/pytest, clean demo, built artifact), merged squash `5aba8423594290a7837208e53721234dfe0df778`. Final mirror reporting now revalidates operator BACKUP permission, pinned release pair, full #586 independent-volume readiness, both secondary archives after the second copy, then pins again. Four added regressions confirm late unmount, first archive corruption, operator stop and pin promotion all BLOCK overall success. PR title changed from auto-close keyword before merge; **GitHub #587 and #588 independently rechecked OPEN**. No actual physical mirror or restore was performed.

#590 code/transport diagnosis documented in [issue comment](https://github.com/Blacksp1d3r/runner-mcp/issues/590#issuecomment-6095722626): `runtime_doctor` returns structured WARN, whereas `runtime_status` and `build_identity` fail internally. In server source, doctor handles `SelfUpdateError` as WARN whereas runtime_status merges runtime managers then raises a `ValueError(str(exc))` on certain errors; hypothesis only pending authorized runtime traces, and raw exception text should be sanitized in a separately tested source fix. No tunnel/host restart, credential changes or mounted volume actions.

External gate remains AIfordable #537 / PR #553 draft red test-date regression (CI `38035068769`: 9 test failures, 1352 pass; stale test clock versus 2026-10-10 authority; owner notified) then Fabric #1397 fixed release-archive namespace and owner-private host bootstrapping. Only then fresh #586 readiness -> actual 2/2 #587 independent immutable copies -> real offline #588 restore and cleanup -> artifact deletion review. Existing provider archives retained. Canonical source, roadmap and agent files reconciled in main; do not resume at stale in-progress #625/#626 checkpoints below.

## 2026-10-10 — Reconciled after chat rollback; #626 final mirror safety PR OPEN
Repository: `Blacksp1d3r/runner-mcp`; base: `main`. Canonical master: v1.2. Do not replay already merged PRs #621–#625 after an older UI/chat view. #624 merged `8460283b1fe34ffd2fe4be9426682ff3d1cf6f83`, #625 merged `2e274c5b4ed9bf14842803a832689f79cbb805c9`; #625 exact-head attribution `38030008919` and validation `38030008996` all four jobs SUCCESS. Handover/agent exchange had an outdated in-progress #625 entry; this checkpoint supersedes it.

New source-only PR [#626](https://github.com/Blacksp1d3r/runner-mcp/pull/626), branch `fix/587-final-mirror-reverification`, exact HEAD `abd2c4eb05348b86b87e09f65acd5cf149d98972`, status `PR_OPEN / WAITING_CI` (draft). It guards the window between the second copy and final "verified": reasserts BACKUP operator safety, exact protected pair, full #586 independent-volume readiness, both secondary checksums/custody verifications and pins again after final checks. Adds 4 regression tests for late mount loss, first-copy corruption during second copy, late operator stop and last-moment pin promotion. Attribution run `38038139765` SUCCESS; full validation run `38038139723` IN_PROGRESS at checkpoint. Reinspect exact HEAD, full Ruff/pytest, built artifact, clean demo and attribution before marking ready/merging. Do not close #587 on merge: this is not a physical backup.

External blocker: AIfordable issue #537 / [draft #553](https://github.com/Blacksp1d3r/AIfordable/pull/553), head `fea120cb18ab87d8ece7627b539ff27a981bd5a7`, CI `38035068769` FAILED in Test API (9 failed / 1352 passed). The registry `last_reviewed=2026-10-10` is newer than the hard-coded 2026-10-08 test clock in topology-guard tests, so the fail-closed guard rightly yields `TOPOLOGY_FUTURE_DATED/REVIEW_REQUIRED`. Exact issue diagnosed and commented on #553; owner should update fixture time without weakening runtime future-date rejection, then run full CI and separately qualify binding (currently false). Avoid duplicating concurrent AIfordable owner changes.

Fabric #1397 source-only PRs #1426/#1427 MERGED but trusted live provider/bootstrap is OPEN. Runner-MCP #587/#588 OPEN: **zero demonstrated physical 2/2 independent mirrors and zero real offline recovery proofs**. Fixed first-party same-host namespace/bootstrap and fresh private authority are prerequisites; no GitHub release/provider artifact deletions, archive pruning, generic shell/privilege escalation or live host changes. Dependency sequence: #537 qualified private machine storage registry -> Fabric #1397 host-owned namespace admission/bootstrap -> #586 live fresh readiness -> fixed protected 2/2 mirror #587 -> actual isolated no-network local-reader/bootstrap restore #588 -> only then artifact-retirement review.

Partial connector progress #590: `runtime_doctor` returned structured `warn` (0 failures, 3 warnings: continuity config, worker qualification, migration storage), while `runtime_status` and `build_identity` still returned generic transport failure; F34 mirror activation readiness returned unconfigured/storage-binding-unavailable. This is not full transport/runbook acceptance; do not restart tunnel blindly. PR #618 remains draft OPEN at `eb7e9fdc8699cd461e39176ff52f89d71669428a`; the queried validation run `37963241191` has Ruff/pytest + release artifact + demo SUCCESS and attribution `37963241193` SUCCESS, but external registry acceptance/merge remains a separate exact-head review. No production deployments, mounts, archive copy, cleanup, or credential changes in this chat.

Next safe actions: (1) reconcile PR #626 exact HEAD/CI; (2) fix failing test assumptions only in the AIfordable owning lane, not concurrently here; (3) continue source-only #590 connector diagnostic or other independent roadmap work without claiming live backup; (4) refresh canonical handover and dependencies after each material transition.

## 2026-10-10 — Mirror and restore protected pin drift guards MERGED

Source-only PR #624 head `b962dcaff11a78b2ae244fe14f59399555c41837`, attribution `38029722100` SUCCESS, validation `38029722174` SUCCESS, squash `8460283b1fe34ffd2fe4be9426682ff3d1cf6f83`. Denies MIRROR before each copy/final success if protected active/rollback pair changed.

Source-only PR #625 restacked on latest main head `ea88bb010cfc866bdf0ee8e1de7299be8c4fd8e9`, attribution `38030008919` SUCCESS, validation `38030008996` SUCCESS, squash `2e274c5b4ed9bf14842803a832689f79cbb805c9`. Denies RESTORE qualification before each disposable proof/final success if protected active/rollback pair changed. Exact-head CI includes Ruff/pytest, release artifact and clean demo.

Fabric namespace admission source #1426 and read-only authority gate source #1427 merged, but AIfordable #537 authoritative private fresh host-runtime-storage mapping and Fabric #1397 qualified live namespace/bootstrap still OPEN. No 2/2 physical second-device copy receipts, no installed reader offline recovery, no deletion authority. Keep #587 and #588 OPEN regardless source PR merge, preserve provider artifacts. No runtime host, storage, service, runner or tunnel mutation.

## 2026-10-10 — Protected pair drift hardening while physical backup gated

#587 accidental closure corrected: issue explicitly REOPENED. Fabric #1426 first policy-only admission MERGED, but #1397 fixed live namespace bootstrap and AIfordable #537 private fresh host/runtime/physical volume authority OPEN; no 2/2 second-volume archive receipts exist. Source-only PR #624 exact head `b962dcaff11a78b2ae244fe14f59399555c41837`, attribution `38029722100` SUCCESS, full validation `38029722174` SUCCESS; squash merged `8460283b1fe34ffd2fe4be9426682ff3d1cf6f83`. It compares the trusted active+rollback pin pair before every copy and final success, refusing a mid-copy release promotion; tests cover change after first and after both copies. No physical copy happened.

#588 restore source-only drift safeguard PR #625 at head `f3428d75dc0e84ed448e1da7efbc5a37ab84c2ac`, attribution `38029868858` SUCCESS, full validation `38029868889` Ruff/pytest+build SUCCESS, clean demo IN_PROGRESS at last observation. Protects against active+rollback change between disposable restore receipts or before final qualification. DO NOT MERGE before exact-head complete CI and reconciling base with newly merged #624. #588 stays OPEN; no real offline independent-volume reader/bootstrap proof. Preserve existing provider artifacts and protected release archives, no deletion, live mounts, service or tunnel modification.

## 2026-10-10 — #587 live storage still blocked; drift safety child underway

Verified at latest GitHub read: Fabric #1426 first source-only topology admission slice MERGED, but Fabric #1397 parent remains OPEN and its #1427 private authority bridge is still only source work; AIfordable #537 authoritative host/runtime/physical volume binding OPEN. There is no evidence of two actually copied immutable releases on an independent physical volume; #587 had accidentally CLOSED and was explicitly REOPENED; #588 remains OPEN without disposable off-volume recovery proof. Preserve old provider archives, no deleting to unblock other chats.

New PR #624 `fix/587-pin-snapshot-drift-gate`, exact head `b962dcaff11a78b2ae244fe14f59399555c41837`: recheck the trusted protected active+rollback pair before each copy and before final verified result, fail closed if promotion occurs. Two synthetic regressions for mid-run and finalization drift. Attribution workflow `38029722100` and validation `38029722174` started; pytest still running at last check. DO NOT merge without full exact-head green. No live storage, mounts, privilege, service, runner or tunnel touched. Next required real admission: #537 -> #1397 -> #586 live full readiness -> first-party exact pair mirroring 2/2 -> #588 isolated offline reader/bootstrap restore with cleanup; all on authorized storage-owning host.

## 2026-10-10 — #587 full pre-copy revalidation CI gate

2026-10-10 targeted source hardening for #587: existing merged mirror orchestrator rechecked full #586 readiness only during preflight but then merely `.get('ready')` before each copy. Draft PR #623 head `80058882e30487d251ff347c5e34af3ecbb30c40` replaces per-copy check with exact full versioned schema (mounted, distinct device, mirror root, no mutation enabled, etc.), tests device identity loss after first copy and schema downgrade before first copy. Attribution `38029219757` SUCCESS; validation `38029219729` Ruff/pytest SUCCESS and release artifact SUCCESS; clean five-minute demo job `114146556625` remains IN_PROGRESS at latest check and running-job log unavailable (provider 404). **DO NOT MERGE without exact-head full terminal CI**, do not blind rerun shared CI. AIfordable #537 and Fabric #1397 still OPEN; no real mirror/restore or private storage activation. #587/#588 remain OPEN; no deletion/prune. Next: review CI state, merge #623 only when full green, then integrate fixed first-party adapter only after authoritative physical machine-volume and archive namespace admission.

## 2026-10-10 — #588 auto-closure corrected

After source-only PR #622 merged, GitHub auto-closed #588 as `completed` even though the independent second-volume recovery lifecycle has NOT happened. Reopened #588 explicitly on 2026-10-10; acceptance remains blocked by actual 2/2 physical protected-mirror receipts (#587), AIfordable #537 topology and Fabric #1397 namespace authority, and real disposable no-network reader/bootstrap preflight/apply/rollback+cleanup. Never treat source-only CI as recovery proof. Both #587 and #588 now OPEN.

## 2026-10-10 — PRIORITY SHIFT: independent release custody #587/#588 ahead of other work

User prioritizes safe file preservation across project chats. #586 read-only independent-volume readiness was already merged via #610, but **no live physical-volume admission has been evidenced** through this conversation (read-only connector returned generic internal error). Fabric #1397 namespace qualification/bootstrap and private AIfordable #537 runtime-to-physical-volume authority are HARD prerequisites, and service runtime must be on qualified storage-owner host; never infer paths or devices from memory, and never reuse F34 repository mirror namespace. No generic shell/Desktop Commander/mount/sudo workaround or GitHub provider artifact deletion.

#587 source-only protected two-revision mirror orchestration PR #621 exact head `832cf4ea4157cfa32797038df297fd37831cf7f1`, attribution `38026327476` SUCCESS, full validation `38026327510` SUCCESS, squash merge `823b11160f7c0b671ae6d0b250ac1f24aae2015e`. It enforces ActionClass.BACKUP, retention/operator stop, exact two trusted distinct pinned commits, complete versioned #586 readiness, recheck readiness+primary custody before each revision, fixed first-party mirror adapter evidence and independent secondary verification. Unit tests cover copied/already/mixed, source/target failures, idempotency and denial. This is an UNBOUND gate only: no real protected pin source or mirror adapter configured, no live MCP action and zero archives copied. #587 REMAINS OPEN for private authority bindings + actual first-party Runner-Fabric separate-volume mirror and BOTH real mirror receipts.

#588 source-only restore proof gate in draft PR #622 branch `feature/588-independent-restore-proof-gate`, restacked on #621 merge/current main, latest head `d7d2eed1d97a4637769efd717a6c7b350652e62b`, CI pending exact-head. Requires both verified independent archives, real local reader, isolated no-network preflight/apply/rollback, verified disposable cleanup and unchanged live transaction per pinned revision, with receipt SHA equal to the protected pin. Tests synthetic ONLY; no actual independent volume restore or offline bootstrap performed. #588 REMAINS OPEN. Real adapter must invoke Runner-Fabric `control_plane_archive_import.stage_archive`, installed `FabricUpdateManager._validated_bootstrap` and isolated bootstrap lifecycle; cannot claim acceptance from mocked receipts.

First-party Fabric sources confirmed: `scripts/control_plane_bundle_mirror.py` enforces immutable source/target checksums, physical mount and distinct st_dev, exclusive atomic filesystem writes+fsync; `scripts/control_plane_archive_import.py` maps archive to consumer-only local bundle files; actual installed Runner-MCP parser previously accepted two primary-custody fixtures but does NOT prove independent-volume recovery. Fabric #1397 draft #1426 and AIfordable #537 are active elsewhere; avoid duplicating their branches. Next: finish exact CI #622, integrate only source-safe gate, then wait for private topology/namespace qualified admission before fixed first-party storage mutation and real #588 proof. No deletion or offsite disaster recovery claim.

## 2026-10-09 — Continuation: source drift duplicate closed, A6 doctor landed, F36 relay CI

- Existing #519 self-update source-baseline drift PR CLOSED WITHOUT MERGE: current main already has stronger installed/source alignment, active runtime revision, sanitized `runtime_doctor` source baseline and fail-closed pre-queue checks; security tests cover aligned/drift/unavailable and private error containment. Do not resurrect outdated large-file changes. Queue-to-activation TOCTOU acceptance remains a separate review.
- Existing #518 A6 `runtime_doctor` binding-state inspection was selectively restacked in-place on current main. Fixed Ruff imports and an onboarding/server circular-import hazard by deferring env-file loader import to invocation time. Exact head `8c9683a16dcbccece78a0d08a6722fa19dee5cf2`, attribution `37984556255` SUCCESS, full validation `37984556225` SUCCESS, squash merge `62c6832338370190e9b9dcee69478fa288031c61`. No A6 agent restart, private runtime query, self-update or campaign activation. Its state-root resolver was verified identical to existing restart resolver; layout qualification beyond that remains separate.
- Existing #412 F36 read-only continuity Agent Bus bridge was selectively restacked, retaining already existing MCP continuity-status tool and Fabric wrapper on main. Branch `f36-continuity-status-bridge`, current head `2c5e7c0233613ac8da76b4b734f2163efb8e1e2e`; exact-head attribution `37985552722` and validation `37985552667` IN_PROGRESS. Fixed complete adversarial action-matrix fixture and zero-argument `bridge_tool_call` mapping following pytest failures on previous heads. No merge until full exact-head green. No production connector/tunnel/Agent Bus mutation or new privilege.
- #590 intermittent external ChatGPT connector reply return/generation remains OPEN and unqualified. No live deployment, reboot, runner mutation or secret exposure.

## 2026-10-09 — Self-update source alignment and A6 dependency reconciliation

Existing PR #519 was CLOSED UNMERGED after explicit live-main proof that its requested source baseline protection is already implemented with stronger current `source_commit`, `source_baseline_aligned`, active runtime revision and `runtime_doctor` evidence. Main `SelfUpdateManager.start` rejects source drift and unavailability before queuing; current security tests cover aligned, drift, unavailable and nonleaking error outcomes. Prior #519 branch is stale; do not reopen or override current source. Queue-to-activation TOCTOU remains independently reviewable and not proven solved by queue-time checking alone.

Open PR #518 still adds a distinct, sanitized A6 binding diagnostic, NOT yet on main. Review identified possible unverified derivation of its state root from projects-config folder nesting; owner must prove it matches the same private canonical A6 root as restart on nondefault configurations or fail closed. No A6 prepare, agent restart or live update until exact proof. Reviewed on original PR, no duplicate branch created.

External #590 intermittent ChatGPT tunnel response route still OPEN. No live host, tunnel, credentials, CI runner, server service or customer workload touched.

## 2026-10-09 — Autonomous continuation: Windows adapter-injection test merged; Fabric custody #526 requalified

Test-only #620 (explicit injected ServiceBackend preserved across detected Linux/Windows/unsupported families) exact head `82a918902636376b2bc26b5a3f22475295d279b8`, commit attribution `37981372498` SUCCESS, full validation `37981372754` SUCCESS, squash merge `4f7a7d8e16ac9fe23760800bed8a313c37eb8a4e`. No production mutation, Windows SCM implementation, service action or runtime deployment.

Existing PR #526 `fix/525-local-custody-reasons` was selectively restacked in-place against that exact main without replacing unrelated current content, preserving its bounded allowlist and JSON/HTTP tests across four changed files. Latest exact head `e44bd321c0551db68560ac99bc99e36368dc6e32`; attribution `37982010408` SUCCESS, validation `37982010409` Ruff/pytest SUCCESS, built artifact and clean demo pending at last check. State WAITING_CI; do not merge before full terminal exact-head green. Purpose: return only allowlisted semantic Fabric local-custody failure reasons; never leak raw exception/path/secret. Does not authorize live Fabric staging/restart or change deployed runtime.

Separate #590 intermittent external connector response-return path remains unqualified; no tunnel action. Other owned open branches remain untouched.

## 2026-10-09 — Follow-up #489 explicit backend selection regression (WAITING_CI)

Existing source #490/#619 are already merged and preserve Linux behavior while refusing automatic systemd backend selection on Windows. Fresh tiny test-only PR #620 `test/489-explicit-backend-platform-qualification`, head `82a918902636376b2bc26b5a3f22475295d279b8`, ensures an explicitly injected `ServiceBackend` is not replaced by automatic systemd selection regardless of detected Linux, Windows or unsupported family. Exact-head attribution `37981372498` SUCCESS, validation `37981372754` Ruff/pytest SUCCESS, release/demo IN_PROGRESS as of the last observation. No production code or runtime changes in #620. Do not merge until both full validation and attribution are terminal green; broad Windows SCM adapter remains unimplemented (#489).

PR #526 read-only review: its bounded Fabric custody reason-code allowlist changes shared server/fabric files and is stale/nonmergeable against current main. Do not restack by blindly overwriting large shared files; reconcile owner and changes before progressing. The live tunnel return-path issue #590 is still separate and unproven.

## 2026-10-09 — Windows host admission and Faster-13 integration checkpoint

Existing Faster-13 PR #460 head `26580dbead954e19e1732db0770ca66a51841eaa`: exact attribution `37974721744` SUCCESS and full validation `37974721750` SUCCESS, squash merge `6a9ed29197ee7b58c8c6a672c313dfc4edccc160`. Shadow-only memfd/eventfd includes bounded response wait, fail-closed worker timeout cleanup, and positive/negative tests. No live runtime change or OCR speedup claim. Broader #383 remains open.

Existing #490 host family recognition PR head `a82f7d90bd8eb400aed329a0e9b414d6ff0f7771`: attribution `37975249864` SUCCESS and validation `37975249793` SUCCESS, squash merge `816c7e5abd5ddbf91d0e580e6a7102bb0308faf0`. Explicit `serviceAdapterImplemented` distinguishes Windows recognized family (true) from unimplemented Windows SCM backend (false), preserving Linux source behavior. First CI failure (Windows constructor missing field) corrected; full rerun green.

New bounded source-only child #619 branch `fix/windows-service-backend-admission-20261009`, head `b426692798092edf263d0182a205ae7ba9a6dc2b`, adds fail-closed default backend selection: Windows/unsupported host must not instantiate Linux SystemdUserBackend; injected test backend and Linux path unchanged. Attribution run `37975695602` SUCCESS, full validation `37975695551` IN_PROGRESS at last check. State WAITING_CI; do not merge before exact-head full green. This does not implement Windows SCM or authorize Windows service operations. Issue #489 remains open for later real Windows backend CI/qualification. No live servers, tunnels, credentials or workers changed.

#590 external connector return-path intermittence remains unqualified. Do not infer a live fix from server-side source tests or tunnel readiness alone. Existing #519 separate self-update source baseline PR received review warning about queue-time vs activation-time TOCTOU; no code mutation.

## 2026-10-09 — Faster-13 #460 merged; Windows source contract #490 pending exact CI

#460 existing shadow memfd/eventfd benchmark: head `26580dbead954e19e1732db0770ca66a51841eaa`, attribution `37974721744` SUCCESS, full Runner MCP validation `37974721750` SUCCESS, squash `6a9ed29197ee7b58c8c6a672c313dfc4edccc160`. Fixed a potential infinite `eventfd_read` wait via bounded select and guaranteed worker cleanup; added positive and timeout tests. Entirely synthetic: no live transport switch, host workload or OCR speed claim. #383 overall remains open.

#490 existing branch `feature/489-host-platform-contract` source-only Linux/Windows contract was reviewed and restacked on live main. Added explicit `serviceAdapterImplemented` flag (Linux true, Windows false, unsupported false) so Windows recognition cannot imply working SCM adapter; no production behavior changed. First new CI run `37975043315` Ruff GREEN but pytest found missing Windows constructor field (2 failures, 2539 pass); fixed in new head `a82f7d90bd8eb400aed329a0e9b414d6ff0f7771`. Validation `37975249793` IN_PROGRESS at last check; DO NOT MERGE until terminal exact-head success. #489 source-only next adapter sequence remains controlled; no Windows service activation or local host mutation.

#590 external connector response association still unqualified; prior local reply-ID gate #613 was merged. No changes to working tunnel, runner enrollment, or credentials. Source freshness #599 previously merged and closed.

## 2026-10-09 — ARCHITECTURE DECISION: ONE FABRIC CONTROL PLANE (operator accepted)
Canonical local copy: [ADR-2026-10-09-ONE-FABRIC-CONTROL-PLANE](../docs/architecture/ADR-2026-10-09-ONE-FABRIC-CONTROL-PLANE.md). **Runner Fabric alone** owns worker admission/registration/scheduling, capability/evidence, lifecycle intent, leases/fencing, recovery, audit and Cockpit control. Runner-MCP/Agent Bus provides bounded communications and host-local execution only; AIfordable Claude worker runs under dedicated coder identity with fixed actuator; EnerCue consumes qualified Fabric work units. No second control plane, no generic cross-user shell/sudo, no live activation from this decision. Cross-repo coordination: Fabric #1172/#240; runner-mcp #381/#590; AIfordable #370; EnerCue #88/#89 (dispatch BLOCKED pending end-to-end READY).

## 2026-10-09 — Faster-13 restored existing PRs (CI pending)

After exact-green merge #613 (`ae2eac3f4e38574d4405460e14f7b8cad122e4d4`) and source-level #599 closure, existing measurement PRs were reconciled instead of duplicated:
- #467 original head branch `perf/faster13-unix-envelope-e2e`, expected old head `78fa2f7832edcb85c6ec18d079900e62b8a836a5` -> restack head `f918a91c9824f747c1a3ad429cf28d9f8960dc91`; attribution `37962618491` SUCCESS, full validation `37962618480` IN_PROGRESS. Earlier GraphQL ref errors were caused by a **wrong guessed branch name**, not proven GitHub outage; correct original comment via later #467 reply. No duplicate PR.
- #465 original branch `perf/faster13-envelope-shadow` -> head `9d1344beaef929acc9bac236a6c8d692dd48b988`; attribution `37962706609` SUCCESS, validation `37962706712` IN_PROGRESS.
- #456 existing stacked PR (base old #514 feature branch) corrected to base `main` while retaining only the new Unix IPC benchmark file; exact branch `perf/faster13-unix-ipc-shadow` new head `c2ff700ed4e87cd0a6dd400975a5c47c4016c2a8`; attribution `37962833940` SUCCESS (superseding cancelled older attribution attempts), validation `37962833262` IN_PROGRESS.
All are synthetic shadow-only, no live runner, OCR, tunnel, port, service or transport switching. DO NOT merge before full latest-head green. #460 stays stacked on #456 and must not be merged ahead of it. Temporary hosted measurement PR #458 explicitly says DO NOT MERGE. Status: `WAITING_CI` for #467/#465/#456.

## 2026-10-09 — #613 exact-green MERGED; supersedes WAITING_CI below

PR #613 response-ID guard exact head `6b5dc2c2c646aba0fdc45a0ae9a08a6af83a8f97`, attribution `37962077429` SUCCESS, validation `37962077446` SUCCESS (Ruff/pytest, release, clean demo), squash merged `ae2eac3f4e38574d4405460e14f7b8cad122e4d4`. Nine tests include JSON and SSE normal/mismatched ID; missing/type-confused IDs fail closed. First Ruff and synthetic SSE fixture failures were investigated and fixed (not service faults). No live tunnel or runtime deployment. #590 remains OPEN: external ChatGPT connector responses intermittently generic internal error and actual tunnel delivery correlation unproven. Official upstream `openai/tunnel-client/docs/health.md` confirms local-only dispatcher vs response-delivery counters; see issue #590 and `docs/diagnostics/CONNECTOR_READONLY_TRIAGE.md`. #599 previously merged/closed; do not repeat. Existing #467 ref move was blocked by GitHub GraphQL; reconcile before continuation.

## 2026-10-09 — Current continuation: #599 closed; #613 source hardening awaiting CI

GitHub truth supersedes earlier handoff: #599 was already merged via PR #609 `ee29a791bb8dab96275ae3efc9987c6548a57bdd`; exact-head full validation `37957581774` SUCCESS, attribution `37958136637` SUCCESS. Current source enforces RFC3339 freshness (90-second max age, 5-second future skew; documented 30-second poll + 5-second guard). Issue #599 has now been closed as source COMPLETE. This does NOT prove live external tunnel routing; #590 remains open.

#590 internal LocalMCPClient gap discovered: requests had JSON-RPC ids but _post did not enforce reply id. Draft PR #613 branch `fix/590-local-mcp-jsonrpc-response-id-20261009` adds exact numeric reply matching, rejecting missing/mismatched/type-confused IDs, including SSE fixture regression tests. Last recorded head `6b5dc2c2c646aba0fdc45a0ae9a08a6af83a8f97`; attribution `37962077429` SUCCESS, full validation `37962077446` IN_PROGRESS; first attempts fixed Ruff and incorrect synthetic SSE line separators. State `WAITING_CI`; DO NOT merge before exact-head full green. This is LOCAL bridge hardening, not external client/tunnel proof. No deployed bridge/host/tunnel/credential modification.

Existing #467 shadow benchmark in-place restack blocked by two guarded GitHub update_ref GraphQL errors. Candidate detached Git commit `057de0267542ae5296d7c2e66891d6d0ff75d47e`; original PR #467 head remained `78fa2f7832edcb85c6ec18d079900e62b8a836a5`. No duplicate branch, rerun or merge. Temporary lab PR #458 explicitly DO NOT MERGE. #490 Windows contract reviewed: recognized host family should not be mistaken for operational Windows adapter readiness; note posted on original PR. No live environment changes. Next safe actions: await #613 exact-head CI, repair proof if needed, merge when fully green, update #590 and handover; then only resume safe independent roadmap work.

## 2026-10-09 — Next autonomous session: existing Faster-13 PR reconciliation

Latest GitHub open-PR review: #514 was already merged and removed from open set; temporary benchmark runner PR #458 explicitly states DO NOT MERGE. Existing #467 Unix-envelope E2E benchmark contains a single shadow script, not a runtime transport change. A clean tree/commit candidate `057de0267542ae5296d7c2e66891d6d0ff75d47e` was created against observed main `f9ac09a52b11f55c5b0ee9612b7dc63130d55db6`, but guarded update_ref failed twice with GitHub GraphQL internal errors. Original PR #467 head remains `78fa2f7832edcb85c6ec18d079900e62b8a836a5`; **NOT UPDATED, NOT MERGED, NO NEW CI**. Issue comment on #467 records blocking evidence. Do not blindly repeat branch rewrite or create duplicate PR; reconcile platform health and fresh main/head before any future change. #460 remains stacked on #456; cannot bypass dependency. #599 remains open pending poll producer cadence; no guessed TTL. #590 remains open for live client/tunnel response correlation. No live runner/tunnel/product changes.

## 2026-10-09 — Multi-lane exact-green landing: CI runner, tunnel freshness, release archive

Canonical handoff: `MASTER_AI_ENGINEERING_SESSION_HANDOFF_PROTOCOL.md` v1.2 in the Library. This entry supersedes earlier `WAITING_CI`/open-source-PR statuses for the items below. Main verified after latest merge: `3077381bc5d82856e6f815033dc19e833cb227bb`.

- #388 bounded runner registration CLI: exact head `ffc7f6961cacacb017047bb4d3eeb30ea190fb4c`; attribution #37955004451 SUCCESS, validation #37955004467 SUCCESS (Ruff/pytest, demo, release artifact), squash merged `13a60429cacb3f8561c1342c092dca62fb34b4d9`. Admin token separate and unequal to mailbox token, operator checklist. This is SOURCE capability only; no local registration, no host/credential mutation.
- #387 isolated qualification workflow: exact head `cd16081fd1e96d1e1c5192b44e24a842573b0921`; attribution #37956932210 SUCCESS, validation #37956932189 SUCCESS, squash merged `08bd1f9683d57df6d25ae68f66f21afc73b7eb0b`. Manual main-only dispatch; removes persisted wheelhouse/tool cache reuse, fresh no-cache dependency install and per-run SHA-verified publisher. Not an actual self-hosted job qualification.
- #609 (issue #599) bounded tunnel control-plane authentication freshness: head `04d0f493db9ba0ea00c4aa10e403e3823785e30b`, attribution #37957581720 SUCCESS and full validation #37957581774 SUCCESS (Ruff, 2470 pytest cases, registry, artifact, demo), merged `ee29a791bb8dab96275ae3efc9987c6548a57bdd`. RFC3339 `last_success` age <=90s, future skew <=5s with injected clock, conservative default based on official tunnel-client 30s long poll and 5s guard; customized longer polling/backpressure may yield unproven, NOT a diagnosis of outage. Issue #599 closed; external #590 remains unresolved.
- #610 (issue #586) previously parked immutable release-archive independent-volume read-only readiness: head `28cd7f638225c7743c9b8843d6816e185f02b298`, attribution #37958021693 and #37958297809 SUCCESS, validation #37958021764 SUCCESS (full Python/MCP integration, artifact, demo), merged `3077381bc5d82856e6f815033dc19e833cb227bb`. Issue #586 closed for SOURCE. No archive mirror/restore/copy/mount/delete/volume config occurred.

**Still blocked on live authority/evidence:** #584 disposable runner admission (do not migrate public free hosted PR checks to production/staging runner); #590 external ChatGPT connector invocation / tunnel return path; #585/#587/#588 real physical second-copy and restore (AIfordable #537 storage topology and Runner-Fabric #1397 fixed private archive namespace remain OPEN). `st_dev` mismatch proves distinct filesystem devices only, NOT a physically independent disk by itself. No production deploy, role/permission broadening, paid CI minute purchase, host changes or backup deletion.

Next safe work: qualified operator-only read-only runtime/volume evidence to locate the first failing edge, then actual separate-volume operator admission before any mirror, always preserving protected active + rollback archive custody. New code PRs must derive from current main and avoid duplicating other agents' Faster-13, #590 or Fabric ownership.

## 2026-10-09 — Faster-13 #514 exact-green MERGED (supersedes WAITING_CI above)

PR #514 existing branch `perf/faster13-local-mcp-benchmark` exact head `1f329ff57e1ef5b8262f813b4a72100aa410820a`: attribution run `37957744577` SUCCESS, full validation `37957744262` SUCCESS (Ruff/pytest, build artifact, clean demo), squash merged `46f9a8b86dc00586cfa24a2368e146f234345d2f`. Includes synthetic bounded loopback MCP benchmark + seven CLI fail-closed checks. #383 stays OPEN for later measurements and polling/event path; synthetic benchmark does not demonstrate OCR throughput or authorize production transport migration. No live benchmark/worker/server/tunnel deployment. PR #607 and #608 already merged as below; #590 external response return path and #599 poll freshness remain open. State COMPLETE #514 code merge; no further immediate dependency-safe rollout.

## 2026-10-09 — Faster-13 #514 existing-PR restack and CI checkpoint

Existing Faster-13 benchmark PR #514 was not duplicated; its original single-file benchmark was preserved and restacked onto current main via a Git object tree with an exact expected-head lease. Extra negative CLI input tests were added. First test head `080417e41941c07378265a0b93db70ebe774304d` failed **Ruff-only** import-block spacing in run `37957558080` (not an infrastructure or benchmark logic error). Corrected current head `1f329ff57e1ef5b8262f813b4a72100aa410820a`; attribution `37957744577` SUCCESS; validation `37957744262` IN_PROGRESS at last check. State `WAITING_CI`, no merge until exact-head full success. Historic synthetic benchmark results do not prove real OCR throughput. No live runner/tunnel/credential/server action. Existing #383 is tracking. Next action: inspect exact-head validation, repair any actual code failure; merge only after terminal success; then update issue/roadmap. Keep #590 external tunnel lineage unqualified and #599 freshness independent.

## 2026-10-09 — Connector response tracing qualification merged

Canonical Library master v1.2 re-read and followed. Live GitHub: PR #608 head `43176d1894250dd7dc7ac71c1754df038d633984`, attribution run `37956025846` SUCCESS, full Runner MCP validation run `37956026036` SUCCESS (Ruff/pytest, release, clean demo), squash merge `e0250205ee33cd39f5ffc501ff8fa86861679d30`. Tests cover existing HTTP RequestIdMiddleware 8-way concurrency, per-response IDs, parent span isolation and malformed inbound trace. Local endpoint test only; **does not prove remote tunnel response-route lineage**. Sanitized operational documentation PR #607 was fully green and merged `6dc5160c93815b223214302ffb50cebbb304e49d`, superseding closed unmerged #603. #590 stays OPEN pending authorized live first-failing-edge correlation. Operator observed tunnel active/enabled, local ready 200, no restarts; reboot not tested. No production/tunnel/worker/credential changes. Issue #388 now CLOSED (prior handoff showed OPEN); do not duplicate enrollment work. #599 remains OPEN: freshness of control-plane poll last_success; actual poll cadence must be sourced before picking threshold. Next safe action: reconcile #599 writer timing/spec and build deterministic clock-bounded guard; keep live tunnel unchanged. State: COMPLETE for #608/#607, BLOCKED external lineage #590.

## 2026-10-09 — CI runner admission safety, public billing and secret separation

Canonical master: Library `MASTER_AI_ENGINEERING_SESSION_HANDOFF_PROTOCOL.md` v1.2. Source of truth: GitHub current main, PR state and exact-head CI, not chat history.

**Main verified when branch was cut:** `d4d41c7bae76e42e93d90d152edcba99a670f3a4`. Previous confirmed green merges:
- #605 head `54438e950b97409f372e82dcb72d6c1494590d6e`, attribution #37953567350 SUCCESS and Foundation #37953568018 SUCCESS (Ruff/pytest, demo and built release artifact); squash merged `07362be6e13a735fe72548629b15178b2d7125ae`. Complete GitHub runner inventory now refuses any malformed/missing identity row.
- #604 head `d8b37be2b155f9860e821fd1ce26644e114ab999`, attribution #37953755539 SUCCESS and Foundation #37953755592 SUCCESS; squash merged `d4d41c7bae76e42e93d90d152edcba99a670f3a4`. Runner root, config.sh, existing work root and its nested parents must not be group/world-writable before short-lived runner-token minting. Residual process argv and TOCTOU/ownership risks require dedicated trusted VM/user; file modes alone are NOT full isolation.
- #589 admission document already merged `f597d76a4665e2c6aa6ff500caae1dc2189a442d` after stale-base recovery. Do not resurrect older snapshots.

**Still open/blocked (not reported complete):**
- #388 existing local enrollment-CLI PR, branch `ci/bounded-runner-enroll-cli`, now uses an explicit `RUNNER_MCP_CI_RUNNER_ADMIN_TOKEN` separate from `RUNNER_MCP_GITHUB_TOKEN`. Tests and operator checklist are on PR branch; exact head/CI must be reconciled before any merge. No admin credential was configured or used, and no live runner was enrolled.
- #387 existing dedicated self-hosted qualification workflow PR remains open. Its persisted `RUNNER_TOOL_CACHE` is NOT disposable-job isolation; no live runner proof. Preserve the review and do not start PR-sourced code on an untrusted shared host.
- #584 was retitled to reflect the billing correction: Runner-MCP is PUBLIC and standard GitHub-hosted runners there are free. Self-hosted migration is OPTIONAL and requires actual isolation benefit; private repo Actions artifacts/storage remain a separate billing concern.
- #590 external Runner-MCP connector generic internal errors still unqualified. Local authenticated dispatch smoke in #595 is NOT a live ChatGPT connector success.

**What was NOT done:** no runner registration, CI selector switch, local host/service/VM/credential mutation, production deployment, stored artifact deletion, paid tier change, or backup removal.

Next safe action: verify exact latest #388 CI and review its elevated auth semantics, preserve #387/#584 admission gate, then use authorized operator-only evidence to prove a disposable nonproduction runner. No downstream `runs-on` change before that proof. If CI awaits, classify `WAITING_CI`, not test failure.

## 2026-10-09 ~14:22 CEST — Runner-MCP master v1.2 safe landing reconciliation

This session's first material GitHub toolcall was approx 14:04 CEST; useful Runner-MCP-only development and reconciliation continued through the prescribed >=18-minute master window when safe. Do NOT resume Runner-Fabric implementation from this chat. No live server/tunnel, credential, worker, host, CI runner enrollment, port or customer-production changes.

**Four own PRs are exact-head GREEN and squash MERGED:**
- #595 head `0c66f43f7abede4cfa938d3f54a4e6737a720d81`, attribution 37927827207 and validation 37927827247 SUCCESS, merge `beb192fba89a0dbcadac8a5b06348e03a8d716b8`. Authenticated in-process MCP HTTP read-only smoke for list_projects/runtime_status/runtime_doctor; local schema/dispatch proof only, NOT external connector health.
- #596 head `febc3a27776c806cd81af8a7ae2dc3798e9e4e28`, attribution 37928039438 and validation 37928039405 SUCCESS, merge `30e9e50b6e7c675a1779abf57f9ec223bbcdad17`. Invalid clock in private CI secret handoff cleanup fails closed without deleting files.
- #597 head `beabb7889642ac61ae8de3de6d620de3beb22970`, attribution 37928933459 and validation 37928933273 SUCCESS, merge `6491d2972e95ec7af0bf6a0b6c5a2d7b95e801d9`. Exact bool tunnel readiness evidence, 25 negative cases; initial Ruff TRY004 diagnosed and corrected to TypeError.
- #598 head `4a0786abf6f5fa89d1b312f610a123e341e62de6`, attribution 37928825612 and validation 37928825684 SUCCESS, merge `d720a2192f0228e0b1863c27674c8eb39ff368b7`. Explicit degraded/error/stopped current local MCP health defeats stale startup success.

Existing blocked tracks remain explicitly distinct:
- #590 current ChatGPT connector generic internal errors on four read-only tools; local smoke #595 GREEN does not prove live connection. Historical #333 Oct5 tunnel loss is a plausible *pattern*, not proven present cause; Oct8 operational tunnel's different topology_refresh wrapper issue already resolved #523/#524. #540 stale catalogue fencing still open. Read-only private client/tunnel first-failing-edge evidence needed before any repair or live health claim.
- #584 hosted CI cost goal still BLOCKED on real isolated disposable runner proof; draft #589 and #387/#388 already own admission/enrollment. No workflow selector or protected host changes.
- #599 new focused risk: `collect_control_plane_authenticated` accepts any nonempty last_success timestamp as current auth. Next child must first derive actual health poll cadence and deterministic clock bounds; no speculative TTL.
- OCR full qualification previously finished. Existing #514/#458/#467/#537 own Faster microbench and timing; don't duplicate or claim synthetic transport improvements as real OCR speedup.

Permanent docs: component11 DATA_LINEAGE/FAILURES RMCP-TUN-0001/0002 (green) and 0003 (open), component14 RMCP-MCP-0005, component09 CI guard; `docs/diagnostics/CONNECTOR_READONLY_TRIAGE.md`; issue comments #333/#590. No new own code PR remains pending. Continue safe independent work from real main state in next session; do not claim connector recovered without external evidence.


## 2026-10-09 ~14:20 CEST — scope-correct Runner-MCP continuation checkpoint

This chat owns Runner-MCP ONLY, not Runner-Fabric. First material toolcall ~14:04 CEST; canonical Library master v1.2 requires productive independent work through >=18 minutes when safe and no new major lane after minute 18. Do not pretend a tooltime budget can be read directly. Public GitHub files must not expose private tunnel/host/token/port/path/credential data.

Exact-green merged this session:
- #595 head `0c66f43f7abede4cfa938d3f54a4e6737a720d81`, validation 37927827247 and attribution 37927827207 SUCCESS, squash `beb192fba89a0dbcadac8a5b06348e03a8d716b8`: authenticated in-process MCP regression tests for list_projects/runtime_status/runtime_doctor, structured/sanitized response. Does NOT prove ChatGPT live connector.
- #596 head `febc3a27776c806cd81af8a7ae2dc3798e9e4e28`, validation 37928039405 and attribution 37928039438 SUCCESS, squash `30e9e50b6e7c675a1779abf57f9ec223bbcdad17`: fail-closed cleanup clock preflight before any temporary CI registration-secret handoff deletion.
- #598 head `4a0786abf6f5fa89d1b312f610a123e341e62de6`, validation 37928825684 and attribution 37928825612 SUCCESS, squash `d720a2192f0228e0b1863c27674c8eb39ff368b7`: explicit degraded/error/failed/stopped tunnel MCP health overrides historic succeeded/auth-required startup probe.

One current session PR still waiting full CI:
- #597 branch `fix/333-tunnel-readiness-exact-bool-evidence`, latest head `beabb7889642ac61ae8de3de6d620de3beb22970`. Commit attribution 37928933459 SUCCESS; Foundation/Runner MCP validation 37928933273 IN_PROGRESS (Ruff/pytest and release artifact green; clean demo still running at last check). Initial head had only Ruff TRY004; fixed code to use TypeError for nonboolean field and test expectation. 25 negative cases cover strings/numbers/null across all five readiness gates. Merge only if entire exact-head workflow SUCCESS.

Current #590 connector generic internal error remains OPEN/UNLOCATED. Earlier read-only tool attempts (runtime_status, doctor, list_projects, worker_status) returned no structured payload. New local smoke #595 green narrows local server behavior, **not** the live client/tunnel/server boundary. Historical #333 Oct5 loss of tunnel client and Oct8 live-but-specific topology_refresh generic error; latter was already fixed in #523/#524, do not reimplement. Existing #540 handles exact runtime catalogue generation. Live read-only owner checks of connector/catalogue/tunnel needed before claiming health; no host restart attempted.

#584 isolated self-hosted CI cost migration BLOCKED on actual disposable runner proof, draft #589 owns admission docs, #387/#388 other owned lanes. Prior #594 already reduces overlapping hosted attribution jobs. No workflow selector/permission or live runner changed.

#599 newly filed: `collect_control_plane_authenticated` treats any nonempty last_success as fresh auth; must inspect actual writer/poll cadence before implementing RFC3339 freshness. Coordinate with #598 (same source file) and #333 evidence owner. No stale assumption or arbitrary TTL yet.

Other docs: component 11 DATA_LINEAGE/FAILURES maps tunnel evidence gates; component 14 maps read-only connector failures. OCR core qualification complete; only existing Faster #514/#458/#467/#537 stage-performance analysis, no duplicate tests or live OCR workloads. No customer/server/worker/credential/port/runtime mutations this session.

Next safe actions: reconcile exact-head #597 required CI, merge only if GREEN; update component11 Failure Museum / #333 and this handover with SHA. If still in progress near master landing, classify WAITING_CI and leave exact commit/run. For #590 wait for authorized private tunnel/client evidence, no blind retries or unqualified production changes.

## 2026-10-09 ~13:34 CEST — master-safe Runner-MCP completed work/landing

Scope is Runner-MCP only; do not duplicate Runner-Fabric code, #584 admission docs draft #589 or existing Runner-MCP FASTER benchmark PRs. This session continued through approximately the 18-minute productive minimum before landing. No live host, runner, credentials, tunnel, process or production state was modified.

Four independently qualified exact-head green PRs merged:
1. #591 `ea519720454b54c326ebadc2fed51e8b384fe18f` — private CI registration-secret reaper caps candidate directory scan to <=4097; refuse before deleting anything when >4096.
2. #592 `3c9e16b56d2b62978bdf5b0802dac1327e32217f` — canonical handoff ID type and positive 53-bit expiry boundaries.
3. #593 `91299d1bc71474440c923b42d5fa922253421217` — validate single bounded clock before any secret file creation; negative tests require no leftover file; exact-head CI green after fixing TRY004 authoring error.
4. #594 `3c3a2b04238d4491a7470ef87d1d96b8e78708bc` — attribution workflow now cancels superseded PR/ref runs (required check name, trigger, permissions and hosted runner selector unchanged); exact-head commit attribution 37924161842 and validation 37924161737 SUCCESS before squash merge.

Outstanding Runner-MCP blockers are **separate** and NOT claimed resolved:
- #584: actual isolated disposable self-hosted CI runner admission absent; #589 draft, #387 and #388 owners unchanged. Four workflow jobs remain hosted; #594 reduces avoidable overlap, not total hosted minutes to zero. Direct Actions runner inventory unavailable through current GitHub connector.
- #590: all four read-only connector calls previously failed internally with no structured response. Read-only triage and RMCP-MCP-0005 indexed; actual runtime health, isolation and worker capacity UNKNOWN. Authorized connector repair required before live probes.
- OCR qualification is historical COMPLETE; improvement is measurement only. Existing #514/#458/#467/#537 active, synthetic transport CI evidence noted in #514, and new `docs/OCR_ACCELERATION_MEASUREMENT_PLAN.md` guides stage timing with integrity/privacy gates. No fresh OCR job executed.

Main diagnostic/roadmap and handover notes reconciled with RMCP-CI-0001..0004, RMCP-MCP-0005 and tested commits. No new PR from this session remains open. Next: safely qualify #590 connector transport and #584 disposable runner admission without duplicated work or unapproved runtime mutation; continue Faster shadow analysis rather than requalifying OCR.


## 2026-10-09 ~13:33 CEST — Runner-MCP continuation / master-safe reconciliation

This handover supersedes the preceding pending #593 state; GitHub main and exact run state remain authoritative.

**Three green, exact-head merges in the Runner-MCP lane:**
- #591 `ea519720454b54c326ebadc2fed51e8b384fe18f`: cap and fail-close temporary CI secret-handoff directory scan, no deletion if over 4096 entries.
- #592 `3c9e16b56d2b62978bdf5b0802dac1327e32217f`: public CI handoff ID type and positive 53-bit expiry validation.
- #593 `91299d1bc71474440c923b42d5fa922253421217`: sample/validate finite, positive, TTL-safe clock BEFORE writing any CI registration secret; one sample for returned expiry and record mtime. Initial Foundation failed only Ruff TRY004, corrected on exact head `cc55d30b916f260132de9fa33151af7af145b86c`; rerun via new commit completed attribution 37924023172 and Foundation 37924023194 both SUCCESS before merge.

**One open CI PR, independent cost-saving child of #584:**
- #594 branch `ci/584-cancel-superseded-attribution`, head `57467a40bfd8a4a2c25424e416dbd9b0aab68c10`: add per-PR/ref `concurrency` with `cancel-in-progress` to commit-attribution-policy workflow (normal validation already had it); no changed job/check name, permissions, triggers, hosted runner selector, branch protections or trusted release rules. Attribution run 37924161842 SUCCESS. Foundation validation 37924161737 IN_PROGRESS at 13:32:47; Ruff/pytest and built artifact completed green; clean demo still in progress. DO NOT MERGE before entire exact-head run shows SUCCESS. This can reduce redundant GitHub-hosted minutes but is not $0 hosted migration.

**#584 isolation still BLOCKED:** Draft #589 already holds admission docs; #387 qualification workflow and #388 enrollment CLI exist; current GitHub integration disallows direct Actions runner inventory endpoint. No independent safe disposable runner capacity proven, no `runs-on` change/enrollment/deployment. Shared/private infrastructure untouched.

**#590 connector still UNLOCATED:** four read-only MCP tools all returned generic internal error (runtime_status, runtime_doctor, list_projects, worker_status). Generic error does not prove server crash or worker capacity. Read-only triage `docs/diagnostics/CONNECTOR_READONLY_TRIAGE.md` indexed from diagnostics README and failure RMCP-MCP-0005 under component14. Do not blind retry or shell/tunnel/restart bypass.

**Faster/OCR:** prior OCR qualification completed; speed improvement is distinct. Reused hosted shadow CI #458 run 37522524389 job 112471504336, noted synthetic p50 urllib 0.7799ms vs persistent HTTP 40.9038ms and Unix E2E 52.288us vs reference 132.698us. These are *not* real OCR throughput measurements. Existing #514/#458/#467/#537 own bench/measurement; no duplicate benchmarks, paid CI speed runs, OCR jobs, production workloads. New `docs/OCR_ACCELERATION_MEASUREMENT_PLAN.md` separates source/queue/VM boot/transfer/language detection/OCR CPU/postprocess/cleanup stages with privacy and safety gates.

Updated main: component 09 ROADMAP/FAILURES (RMCP-CI-0001..0004), component14 FAILURES (RMCP-MCP-0005), diagnostic README/read-only connector triage, OCR measurement plan and issue comments #584/#514/#537. Public docs exclude private deployment identifiers and secrets.

Next: check exact SHA #594 Foundation CI, merge only all green, reconcile #584 cost-saving note; then restore connector #590 through authorized owner evidence (client catalogue/transport/private bounded health) before any runtime activation or live performance assertion. This chat stays in Runner-MCP, **not** Runner-Fabric. Continue separate ongoing projects without interference.


## 2026-10-09 — Runner-MCP CI safety / connector / Faster checkpoint (updated)

This is the **Runner-MCP** lane only. Do not resume Runner-Fabric F17/F20 code from this chat. Check active PRs first; do not duplicate #584 docs-only #589, admission workflow #387 or enrollment CLI #388. No production/worker/host/port/credential/tunnel mutations performed.

Exact green merges this session:
- #591 squash `ea519720454b54c326ebadc2fed51e8b384fe18f`, head `e365787148f456ed49eb7cf4d3859d56ae4f07df`: bound private CI registration-handoff reap directory materialization to 4096 entries, fail closed with no deletion over limit.
- #592 squash `3c9e16b56d2b62978bdf5b0802dac1327e32217f`, head `09bfd4dee7bf20dacc8b29176b655ce06fdec6a0`: reject wrong-type handoff IDs and invalid public expiry timestamps with sanitized error.

Active exact-head PRs:
- #593, `fix/ci-handoff-clock-preflight`, head `cc55d30b916f260132de9fa33151af7af145b86c`: check finite/positive/TTL-safe numeric clock **before** writing any registration secret, one sample shared for mtime/expiry. First validation run failed Ruff TRY004 only; fixed exact diagnostic on new head. Commit attribution 37924023172 SUCCESS; validation 37924023194 IN_PROGRESS at checkpoint. Merge only exact green.
- #594, `ci/584-cancel-superseded-attribution`, head `57467a40bfd8a4a2c25424e416dbd9b0aab68c10`: per-PR/ref concurrency cancellation for redundant commit-attribution Actions, existing triggers/check names/permissions/runs-on remain unchanged. Commit attribution 37924161842 SUCCESS; validation 37924161737 IN_PROGRESS. Partial hosted-minute savings only, NOT #584 runner isolation.
- #584 still BLOCKED on proven disposable self-hosted runner admission. Draft #589 already contains admission docs; #387/#388 have distinct owners. GitHub runners inventory endpoint is not accessible via available connector; do not assert eligible capacity or relabel PR workflows.
- #590 live connector: four read-only tools (runtime_status, runtime_doctor, list_projects, worker_status) all return `The tool failed internally.`; no structured runtime result. Generic transport/app layer unlocated. No blind retry, shell, process or tunnel restart. Diagnosable guide `docs/diagnostics/CONNECTOR_READONLY_TRIAGE.md`, canonical RMCP-MCP-0005.
- FASTER/OCR: OCR qualification is already historical/complete; acceleration measurements only. Existing #514/#458/#467/#537 active, do not duplicate. Hosted CI #458 log showed synthetic persistent HTTP p50 ~40.90ms vs urllib ~0.78ms (slower), Unix envelope p50 52.288us vs reference 132.698us (synthetic, not real OCR throughput). Tracked in #514 comment and `docs/OCR_ACCELERATION_MEASUREMENT_PLAN.md`. No OCR job or live worker executed.

Docs updated: component 09 ROADMAP/FAILURES including RMCP-CI-0001..0004; component 14 FAILURES including RMCP-MCP-0005; diagnostic README/connector guide; OCR stage measurement plan; #584 and #514 issue comments. Public GitHub contains no private coordinates or secret values.

Next: check exact-head CI #593/#594, inspect logs before fixing failures, merge only fully green, update this handover with merge SHA. Isolated CI admission #584 requires separate host-owner proof/approval; do not move workflow selectors prematurely. Once connector #590 is resolved by authorized operator, confirm bounded list_projects/status/doctor and then measure actual OCR stage timing only if needed, not whole qualification.


## 2026-10-09 — Runner-MCP scope-correct continuation (CI admission / connector / Faster)

This session belongs exclusively to Runner-MCP; the Runner-Fabric active implementation lane remains owned by its other project chat. Read GitHub current state before edits; no production or shared infrastructure mutation has been performed.

**#584 self-hosted CI migration:** still BLOCKED on proof of a dedicated disposable isolated runner, not missing policy text. Existing docs-only draft PR #589 owns admission and selector-change plan; separate pre-existing #387 and #388 own qualification/enrollment CLI. Do not duplicate any of them or retarget untrusted PR jobs to privileged/shared runners.

**Completed in this session:** PR #591 (branch `fix/590-ci-handoff-reap-bounds`) exact head `e365787148f456ed49eb7cf4d3859d56ae4f07df` passed attribution run 37922815224 and validation run 37922815197, then squash-merged `ea519720454b54c326ebadc2fed51e8b384fe18f`. It caps private CI registration-secret handoff root scanning to 4097 candidate entries; if >4096, refuse with NO deletion, protecting against unbounded `list(root.iterdir())` memory cost. Exact-bound and over-bound tests are present. This does NOT enroll or qualify any runner. Failure record RMCP-CI-0001 linked in component 09.

**Actual connector blocker #590:** `runtime_status`, `runtime_doctor`, `list_projects`, `worker_status` all fail in this ChatGPT session with generic `The tool failed internally.` No structured payload is available, so actual runtime/worker/isolation health cannot be determined. The first failing network/catalogue/application edge has NOT been established; do not restart servers or replay arbitrary shell actions. Failure RMCP-MCP-0005 logged under component 14. Next owner-safe diagnostics: fresh client/catalogue + bounded connector/session check, then private read-only transport/health proof, then single runtime status/doctor verification.

**Faster/OCR optimization:** core OCR qualification has already been completed; only acceleration/measurement remains interesting. Existing Runner-MCP PRs #514 baseline (green last known exact head), #458 hosted shadow lab, #467 Unix envelope E2E, #537 measurement hardening are OPEN/owned and must not be duplicated/merged blindly. Read-only evidence from hosted CI #458 run 37522524389 job 112471504336: urllib loopback p50 0.7799 ms, persistent HTTP p50 40.9038 ms (worse in this setup); Unix-envelope synthetic p50 52.288 µs versus reference 132.698 µs, stated 2.538x p50 speedup. These are TRANSPORT synthetic measurements, not OCR runtime performance. Note added to #514. Next performance step: isolate staging/transfer/worker startup/OCR/page/post-process costs before optimizing transport; no real OCR work rerun without need.

Updated main docs: component 09 ROADMAP/FAILURES, component 14 FAILURES, this handover; issue #584 has an independent progress note; #590 is the generic connector error tracker. Do not publish private host paths, addresses, credentials, tunnel configuration or keys in public repo.

Next safe work: review #590 authorized connector diagnostics and #584 runner-admission evidence when tools recover; investigate other unrelated CI admission fail-safe bugs only in new bounded children after checking active projects. Preserve exact-head validation before merging.


## 2026-10-08 — Diagnostic-topology handoff

Runner-MCP #569 is a docs-only cross-project diagnostic rollout. Use `docs/diagnostics/README.md` + `component_registry.yml` for troubleshooting after this change lands. The structure deliberately does not alter or claim completion of active Fleet A6, Bewind OCR, update, qualification or runtime work.

The four migrated reusable failure classes are:
- RMCP-F-0001: local queue idle does not prove end-to-end idle;
- RMCP-F-0002: healthy Fabric agent process does not prove peer tools/private qualification binding;
- RMCP-F-0003: source authorization/reachability is independent of runtime health;
- RMCP-F-0004: live server capability does not imply an already-open client refreshed its tool catalogue.

Future fixes should register the earliest failing lineage edge and link the regression test rather than adding another ad-hoc handover-only explanation.

## 2026-10-06 — A6 live proof candidate after provenance repair

Runner-MCP #454/#455 is merged and live. `build_identity.source_revision` now derives from the canonical private self-update state and exactly matches `runtime_status.last_installed_commit` after restart convergence.

The A6 private journal/evidence bindings are configured on `aifordable-lab`; the Fabric qualification agent is healthy. This documentation-only revision is intentionally the next candidate for the canonical live A6 proof so no unrelated runtime behavior is mixed into the campaign.

Required order remains: A6 prepare -> existing bounded self_update -> restart convergence -> fresh A3 probe -> A6 finalize. Do not update to this candidate before prepare succeeds.

## 2026-10-06 — resume #451 Bewind-only source token

#445 is complete/live at `1d4957ff...`.

Active #451 branch: `source/451-bewind-dedicated-token`.
It introduces only fixed private env `RUNNER_MCP_BEWIND_GITHUB_TOKEN` plus an internal project-id credential selector. Bewind uses the dedicated token when present; all other known projects and mailbox remain on the global token. No MCP credential input/output exists.

After merge/live update, owner only needs to place the already-created Bewind read token into the private env. Then run `known_project_source_preflight(bewind)` -> `prepare_known_project(bewind)` -> `register_known_project(bewind)`. Do not replace the global token and do not touch active Bewind v3.

## 2026-10-06 — resume #445 worker qualification provisioning

Active branch: `fabric/445-worker-qualification-provision-v2`, based on main `10df2c8b...`.

Implemented: strict `fabric_worker_qualification_provision`; host-owned private template; exact fingerprint/expiry/generation/Fabric-slot checks; fixed owner-only qualification config; durable runtime binding; immediate handoff to existing `fabric_disposable_target_qualify`; normal activation false; no OCR or Bewind v3 mutation.

Next: exact-head CI/merge, live Runner-MCP update, then Fabric #1130 -> #1113 -> #1114 -> #1115. Runner-MCP #451 separately owns the least-privilege Bewind-only source token needed to close Fabric #1112 without replacing the global GitHub credential.

## 2026-10-06 — A6 live candidate after Fabric lifecycle binding fix

Runner-MCP #446/#447 is live on `0d7d281a5382d822b5cfd0fb7af263145ae51743`. The fixed qualification-agent launch and bounded restart now preserve only the exact all-or-nothing A6 private binding keys required by Runner-Fabric #1049. Live `fabric_agent_restart` after installation returned restarted/pid_changed/healthy.

Runner-Fabric is managed on exact `7ebe95ca853e45734463d3dd605474ff5e70d178`, and Runner-Fabric source plus Actions-read are healthy after least-privilege token repair.

This documentation-only revision is the next exact-main Runner-MCP candidate for the canonical A6 proof:
`prepare -> self_update -> restart convergence -> fresh A3 probe -> finalize`.

Do not count the #447 installation as A6 evidence because it occurred before this prepare boundary.

## 2026-10-06 — resume A6 after Runner-Fabric runtime authorization/update

Do not redo the connector refresh or #427/#428. Both A6 proxies are visible; the fixed Fabric qualification agent can now recover after process loss.

Current live Runner-MCP: `55fa3d1ba46d6d6bb41b2e43d3d94e97376cf309`, operational, restart/recovery clear after diagnostic restart.

Current blocker is below A6:
1. built-in `runner-fabric` source preflight says credential configured but source unreachable/unauthorized and main unavailable;
2. Actions read remains unavailable/unauthorized;
3. no tested A6-capable/current Fabric bundle is present in local custody;
4. therefore the older managed Fabric slot cannot yet be advanced to #1049+.

Once least-privilege Runner-Fabric read access or a trusted local-custody bundle is restored:
1. update Fabric through existing bounded `fabric_update` or explicit `fabric_local_update`;
2. restart/recover the fixed qualification agent if needed;
3. verify bounded Fabric read operations;
4. reconcile exact Runner-MCP main and call A6 prepare before mutation;
5. self-update to that same exact commit;
6. require restart convergence and fresh A3 probe;
7. finalize and require qualified/off_target plus succeeded update/reconnect/probe;
8. only then close Fabric #942 and begin A7/#943.

## 2026-10-06 — A6 live qualification candidate after bounded Fabric-agent recovery

Runner-MCP #427/#428 restored bounded recovery of the fixed qualification-only Runner Fabric Agent MCP after genuine process loss. Live recovery on `86708c18fe075993590caa28b32f1d73221e40ef` returned `state=restarted`, `pid_changed=true`, `healthy=true`.

The earlier A6 candidate `7493a2500411614b91fad6d298210acc74baa211` was not mutated because prepare failed before journal evidence existed. This documentation-only revision is the next exact-main candidate for the canonical A6 sequence:
`prepare -> self_update -> restart convergence -> fresh A3 probe -> finalize`.

Do not claim A6 complete or start A7 unless finalization returns qualified/off-target evidence with successful update, reconnect and probe reconstruction.

## 2026-10-06 — A6 live qualification candidate marker

The runner-mcp-control client schema now exposes both bounded A6 qualification proxies. A concurrent bounded self-update advanced the live runtime cleanly to `877f80423724cc197e3ccd39d0869f8a5611faec` before A6 prepare could start, so that update is not claimed as A6 evidence.

This documentation-only revision intentionally creates the next exact-main candidate without changing runtime behavior. Once merged, use that exact merge commit for the canonical A6 sequence only:
`prepare -> self_update -> restart convergence -> fresh A3 probe -> finalize`.

Do not start A7 unless finalization returns qualified/off-target evidence with successful update, reconnect and probe reconstruction.

## 2026-10-06 — Fleet A6 resume gate and separate #417 access issue

A6/#942 remains gated by ChatGPT client tool-schema refresh. The two bounded A6 proxy tools already exist server-side and must not be duplicated.

Separate Runner-MCP issue #417 tracks private Runner-Fabric source and Actions read access. Keep it independent from A6 qualification.

After the A6 proxy tools become visible: reconcile exact Runner-MCP main, prepare that newer exact commit, self-update to the same commit, wait for restart convergence, require a fresh post-completion A3 probe, finalize, and require qualified/off_target with succeeded update/reconnect/probe before closing Fabric #942. Start A7/#943 only afterwards.

## 2026-10-06 — customer update safety counterpart #414

Do not start with mutation. Wait for/consume Runner Fabric #1063 contracts, then add only the smallest read-only local projection needed. Keep cohort/canary/soak/freeze policy in Fabric and customer semantics in AIfordable #401. Explicitly fail closed on insufficient RAM/storage and unknown required health evidence.

## 2026-10-06 — next action: use newly live A6 proxies after connector refresh

Do not redo #411. Runner-MCP is already live on `e88e76ba...`.

After runner-mcp-control tools are refreshed in ChatGPT:
1. call `fabric_a6_update_qualification_prepare` for a newer exact Runner-MCP main commit;
2. call existing `self_update` for that same commit;
3. wait for terminal success/restart convergence;
4. require a fresh post-update A3 probe;
5. call `fabric_a6_update_qualification_finalize` with the returned correlation id and self-update job id.

If finalization is qualified, Fabric #942 may close. Only then start A7/#943.

## 2026-10-05 — resume #333 only when A3 end-to-end evidence is ready

Repository: Blacksp1d3r/runner-mcp
Canonical main at checkpoint: 9a4f9d7a2916625617aa2ef144fc40679e549129
Primary issue: #333
Completed in this continuation: #370, #371, #372, #373.

Do not redo managed tunnel autostart, process evidence, local MCP health evidence, or control-plane authentication evidence.

Current chain: COMPLETE config -> managed process active -> local /health/mcp proven -> local /health/control-plane successful poll -> end_to_end_not_routable.

Evidence boundaries: no generic process scan; health URL must come from the fixed private mode-0600 tunnel-health.url and be direct 127.0.0.1; MCP evidence requires schema v1, component mcp, status ok, initialized/discovered; control-plane evidence requires schema v1, status ok, idle/polling/backpressured plus non-empty last_success; proxy environment is disabled for local probes.

Important topology fact: tunnel-client emits X-Tunnel-Client-Instance-Id to the service, but local code cannot authoritatively enumerate all active instances. For Runner-MCP's localhost-per-host backend, keep one active client per tunnel ID. Do not infer uniqueness from the local instance id.

Next action is cross-repo: reconcile Fabric #939 and wait for its existing qualification synthetic work-unit to become a continuous bounded probe with durable evidence. Add only a minimal adapter if Fabric exposes a narrow first-party result suitable for end_to_end_routable; otherwise keep Runner-MCP fail-closed and use explicit live/topology proof. Do not build a second probe engine or direct provider client enumeration.

No live tunnel/autostart mutation was performed.
## 2026-10-05 — resume #333 from managed tunnel autostart admission

Repository: Blacksp1d3r/runner-mcp
Canonical main at landing: `2a27fb0d8236e6c06f2fd0da3b04dfced558d471`
Primary issue: #333
Completed PRs in this lane: #364, #366, #367, #368.
Parallel A3 trace PR #363 is merged; duplicate #365 is closed.

Do not redo config readiness, doctor fail-closed behavior, tunnel-status, or the fixed tunnel runtime wrapper.

Current fixed runtime contract from #368:
- local hidden command: `runner-mcp tunnel-run --port PORT`;
- PORT is bounded to 1..65535;
- only installed `tunnel-client` is resolved;
- only `tunnel-client run` is executed;
- MCP target is fixed to `http://127.0.0.1:PORT/mcp`;
- existing private `tunnel.env` must classify COMPLETE;
- `CONTROL_PLANE_TUNNEL_ID` and `CONTROL_PLANE_API_KEY` are explicitly exported to the child and never printed;
- health listener is fixed to ephemeral loopback and health URL is written to the fixed private `tunnel-health.url` path;
- unsafe/symlink health evidence path fails closed.

Exact next safe implementation:
1. add fixed `tunnel` component to `autostart.py` and `cron_autostart.py`;
2. include it only when private tunnel restart config is COMPLETE;
3. systemd unit depends on the Runner-MCP server and invokes only `tunnel-run --port <same bounded port>`;
4. cron supervision uses the existing per-component lock and the same hidden command;
5. extend bounded autostart status/tests to show tunnel installed/enabled/active;
6. then connect active evidence to `tunnel-status` / readiness classifier in a separate smallest slice;
7. later probe only the fixed private health URL for local-ready evidence. Do not collapse local ready into control-plane-authenticated or end-to-end-routable.

Upstream fact already checked against openai/tunnel-client current public source: env tunnel ID/runtime API key, fixed `--mcp-server-url`, `--health-listen-addr` and `--health-url-file` are supported; upstream writes the health URL file mode 0600.

No live runtime mutation, deployment or migration was performed. Reconcile live main and active PRs before starting. Fabric #939 has its own active lane; do not duplicate it.

## 2026-10-05 — resume Fleet Update after Runner-MCP #355

Main checkpoint: `98bd8ca0de5ecdb2c16b70bbe3ff620b882e432c`.

Do not redo #346, #348, #349 or #355.

Runner-MCP now provides aligned full BuildIdentity fields on every durable audit row, including request_id-bearing tool events. Unknown source revision/artifact digest/protocol/interface facts are explicit null by design.

Next cross-repo dependency is Fabric #938 request/connection identity stamping. Only add Runner-MCP code if Fabric needs a bounded fact that Runner-MCP uniquely owns:
- installed source revision/artifact digest from trustworthy active-runtime provenance;
- supported protocol range;
- interface/tool-schema digest.

Do not add paid observability/update software. Do not broaden shell/path/endpoint authority. Claude review remains UNCLAIMED and non-blocking.

## 2026-10-05 — resume Fleet Update work with historical-failure reproduction

Fabric umbrella #924 and reviewed v2 define the sequence. Runner-MCP should begin with A1-compatible test work: reproduce an incompatible/stale control-path peer in a lab/integration test and classify where it fails. Do not start supervisor implementation until the reproduction/observability steps are understood.

Later Runner-MCP responsibilities: build identity/log stamping, trace propagation hooks, handshake/interface digest, N/N-1 compatibility CI, bounded evidence, and #341/#943 supervisor support.

Current self-update fact: baseline wheel rollback exists for install/verification failure; durable previous-release retention plus an external commit-confirmed revert timer after activation does not yet exist.

Software budget is EUR 0 until revenue. Prefer existing/free/open-source software; paid services/tools remain out of scope.

## 2026-10-04 — bounded operational snapshot proxy in validation

Issue #269 now has PR #286 on branch `ops/269-operational-snapshot-proxy`, head `d43e472bb265a7314e59bb3109bcdddbab650e18`. It adds zero-argument `fabric_operational_snapshot`, calls only Fabric's fixed `operational_snapshot` tool, validates exact `runner.fabric/operational-snapshot/v1` shape, count relationships, capacities, ages and read-only flags, and reuses bounded/private-detail validation. Runner MCP does not reconstruct relay/Fabric truth. Commit attribution is green and Runner MCP validation is still in progress. Do not merge before Runner-Fabric #876 is green/merged and #286 validation is terminal green.

## 2026-10-04 — #108 is now a one-command local qualification drill

Runner MCP #262 is merged as `ba35f70eb9e3e489fc6936d2bc2f0fc425710c81` and the managed runtime has self-updated to that exact commit with no restart or install-recovery state pending.

New local-only command: `runner-mcp self-update-recovery-qualify <exact-current-main-commit>`. It is deliberately absent from MCP/mailbox/Agent Bus. It performs the normal exact-main validation and target wheel install, then interrupts at the deterministic post-install/pre-verification boundary so the real persisted recovery transaction remains. Ordinary self-update must then fail closed. Recovery still requires the operator emergency stop plus the existing local `runner-mcp self-update-recovery` confirmation path.

Important coordination: Runner MCP #260 also landed in parallel and the live runtime already consumed that automatic-Fabric-bundle compatibility change before #262. No managed Fabric runtime update is active.

Immediate resume:
1. read current Runner MCP main after the coordination commits and use that exact SHA as the qualifier target;
2. perform the local qualifier on the qualified service-user host;
3. from the first-party client verify `install_recovery_pending=true` and normal self-update overlap refusal;
4. locally activate emergency stop and run recovery;
5. verify exact baseline restoration and clear state;
6. self-update normally back to exact main and close #108 with scrubbed evidence.

## 2026-10-04 — Runner MCP live on exact-main guard; next session must refresh tool schemas

Runner MCP PR #258 is merged and the managed runtime successfully self-updated to exact code commit `82e4b0f133bae3a709bb29a89a9be2d98122aef9`. Live restart convergence is clean: `self_update_ready=true`, `restart_pending=false`, `pending_restart_count=0`, and no install recovery is pending. Issue #246 is also closed after the orphan-marker acceptance was proven live.

The important behavioral change is now active: normal self-update accepts only the exact fetched current `origin/main` tip. Stale normal targets fail closed; older verified baselines remain recovery-only.

Current-chat limitation:
The already-open first-party client cached its Runner MCP MCP schema before the managed Fabric update/host-inspection tools were added. The server code contains them, but this chat cannot call tool names that were absent from its startup catalog. Do not use Desktop Commander or generic shell as a workaround.

Immediate resume:
1. start a fresh first-party client session;
2. confirm `fabric_update`, its bounded status/rollback surface, and `fabric_host_inspect` are visible;
3. re-read Runner Fabric current `main` and its canonical bundle workflow at that time; select only an exact commit whose `control-plane-update-bundle` run succeeded, because Fabric may have advanced beyond the earlier #800 merge target;
4. run the bounded managed Fabric update and prove status/rollback readiness;
5. continue #110 first-party coarse work-unit proof, then #108 deliberate self-update recovery proof without widening authority.

## 2026-10-04 — first fully automatic managed Fabric update target ready

Runner Fabric #800 merged as exact target `ada2d6a691214959f88809f049c6dfa8f5db3c2a`. Its canonical control-plane bundle workflow now triggers automatically on every trusted `main` push, while keeping manual dispatch only as fallback.

Runner-MCP live code remains `cb7804bf0dbd10e9e343520aefb7b5df0f45ccc4` with self-update/restart state clear and bounded managed Fabric update code active.

Current-chat limitation:
This chat loaded the Runner-MCP connector schema before `fabric_update`, `fabric_update_status` and `fabric_update_rollback` were added, so those tools are not callable here even though the server runtime contains them.

Next:
Start a fresh first-party client session and invoke `fabric_update` for exact Fabric commit `ada2d6a691214959f88809f049c6dfa8f5db3c2a`; monitor with `fabric_update_status`. Do not use Desktop Commander/local shell merely to bypass stale client schema.

## 2026-10-04 — Runner MCP self-update and managed Fabric update are live

Live Runner MCP is now `cb7804bf0dbd10e9e343520aefb7b5df0f45ccc4` and fully converged:
- `self_update_ready=true`;
- `restart_pending=false`;
- `pending_restart_count=0`;
- `install_recovery_pending=false`;
- `fabric_update_active=false`.

Merged milestones:
- #252 fixes stale optional restart markers;
- #255 fixes public-resource/local-bind restart inference;
- #256 closes #251 and adds exact managed Runner Fabric update/status/rollback.

Important client note:
- the current chat/client tool schema was loaded before #256, so the new `fabric_update`, `fabric_update_status`, and `fabric_update_rollback` tools may require a fresh first-party client session to appear;
- do not fall back to Desktop Commander or generic shell merely because this already-open session cannot see the newly added schema.

Immediate resume:
1. reconcile Runner Fabric current `main` and its control-plane update artifact availability;
2. eliminate any remaining manual `workflow_dispatch` dependency if necessary using a bounded canonical workflow change;
3. open a fresh client session, verify the new update tools, then upgrade the managed Runner Fabric runtime by exact commit;
4. continue I5/#110 remote-control-retirement proof with bounded host inspection/work-units.

## 2026-10-02 — Task 69 self-update hardening integrated

- Current reviewed Runner MCP main checkpoint: `4b5351de6e03ab8938ebb799e2847e2195e8ee3a`.
- Issue #217 is COMPLETE via PR #219.
- Exact-head attribution #285 and validation #790 are green, including Ruff/pytest, built release artifact and clean five-minute demo.
- Autostart CLI tests no longer observe real systemd/cron state or the host's runtime-smoke result.
- Pre-install self-update failures now restore the clean source checkout to the starting/installed main commit before any install transaction becomes authoritative.
- A successful source rollback preserves the original bounded failure category; source rollback failure becomes `source_recovery_required`.
- If an install transaction was persisted or became unreadable, install-recovery remains authoritative and artifacts are preserved; post-install recovery behavior is unchanged.
- The remaining Runner MCP lanes are not safe autonomous code work: #108 is a private-host proof, #198 waits on replacement-host/CPU qualification, and #110/#125 depend on Fabric #479 plus live Agent-Bus proof. #101 is external/public discovery follow-up.
- Do not reactivate the unreliable i9 host or duplicate Fabric durability/live-proof work from Runner MCP.

## 2026-09-27 — v0.1.2 published; discovery phase active

- Canonical release is now `v0.1.2` on exact commit `83175f439c60346f92b5759a90993c3b8f5352f8`.
- Publish run #2 succeeded end-to-end: PyPI `aifordable-runner-mcp==0.1.2` -> official MCP Registry `io.github.Blacksp1d3r/runner-mcp` 0.1.2 -> GitHub pre-release v0.1.2.
- The failed 0.1.1 Registry attempt was recovered by PR #103; do not reopen the lowercase Registry identity or attempt to mutate immutable PyPI 0.1.1.
- Current focus is discoverability/distribution with no runtime-authority changes: first-party links/metadata, then Glama, Smithery, mcp.so and selected developer directories.
- External directory writes that require a separate account/OAuth/browser remain human-controlled. Do not replace them with paid submission shortcuts or spammy bulk-directory tooling.

## 2026-09-26 — v0.1.1 ready for human publication gate

- PR #102 is merged; exact merge commit `d948945034e07616d673945467e9b2e44748fa10` passed post-merge validation and attribution.
- Final package identity: `aifordable-runner-mcp`; normal command remains `runner-mcp`; the package-name alias exists for `uvx`/MCP Registry launch.
- PyPI Trusted Publisher and GitHub `pypi` environment are configured with exact environment binding and no API token.
- Do not create another distribution-fix branch. The next action is the explicit human workflow dispatch/approval for 0.1.1, followed by public verification of all three publication stages.

## 2026-09-26 — PyPI pending publisher ready; package-name fix active

- Pending Trusted Publisher is configured for `aifordable-runner-mcp` with GitHub owner `Blacksp1d3r`, repository `runner-mcp`, workflow `publish.yml`, environment `pypi`.
- `runner-mcp` was rejected by PyPI as too similar to an existing project; do not retry or bypass that protection.
- Active fix branch: `release/v0.1.1-aifordable-pypi`.
- Product/CLI remain Runner MCP / `runner-mcp`; only the PyPI distribution identifier changes to `aifordable-runner-mcp`.
- The previous umbrella brand is retired from current project materials; AIfordable is the current umbrella identity.
- Next gate: exact-head CI and review on this branch -> merge -> exact-main green -> manually dispatch `Publish Runner MCP` 0.1.1 and approve the `pypi` environment deployment.

## 2026-09-26 — distribution/discovery handoff

- Runner MCP remains released at public `v0.1.0`; `v0.1.1` is being prepared on `release/v0.1.1-discovery`.
- The slice adds PyPI/MCP Registry metadata, tokenless OIDC publishing automation, metadata consistency tests and stronger first-screen/launch copy.
- Runtime/security authority is unchanged: authenticated Streamable HTTP, local private setup and deny-by-default capability boundaries remain intact.
- Do not publish 0.1.1 until branch CI is exact-head green, the change is integrated to `main`, and the one-time PyPI Trusted Publisher + GitHub `pypi` environment setup is complete.
- After those gates, run the human-triggered `Publish Runner MCP` workflow with version `0.1.1`; it publishes PyPI first, then the official MCP Registry, then creates the GitHub pre-release.
- After Registry publication is verified, proceed to secondary MCP directories and community launch posts using `docs/LAUNCH_COPY.md`.
## 2026-09-24 — v0.1.0 published; next session starts post-release

- Runner-MCP `v0.1.0` is now a published GitHub pre-release from exact validated commit `f00ac3fd03df234cb186a4dfcd804136501c0cf7`.
- PR #98 reconciled README, CHANGELOG and launch-readiness after publication and merged as `5647aa8839af90451189d2d943ce393edfacfe78`; exact-head run #514 and merged-main run #515 are fully green.
- Do not retag or move `v0.1.0`. Post-release `main` being ahead of the release tag is expected.
- First next actions: reconcile live GitHub; confirm no new blockers; verify a clean-host install from the published tag; set the prepared repository description/topics if still missing.
- Keep Task 10 private-host self-update/recovery proof as an explicit alpha limitation until actually proven.
- Runner Fabric stays separate and must not be pulled into Runner-MCP scope.

## 2026-09-24 — RELEASE-CANDIDATE RECONCILIATION CHECKPOINT

- Runner Fabric is a separate private project/repository. Keep this repository focused on Runner-MCP release work only.
- PR #97 is merged as `9ce5fe94f417e4e7f910c9945727f70cffd33ecb`; exact PR head `91e0c1b1e737ad14a43b31750cfdfbf1bf582f24` passed run `36037258558` fully green.
- Live reconciliation after the merge shows no open Runner-MCP PRs and no open Runner-MCP issues.
- Task 41 is integrated. Task 47 is now prerequisite-safe. Task 43 remains blocked on Task 46 cross-process release-mutation locking. Task 44 is prerequisite-safe; Task 45 remains blocked on Task 44.
- None of Tasks 43–47 is automatically a blocker for the first tagged alpha; the public release gate remains exact-green candidate + accurate documented limitations.
- Task 10 private-host self-update/recovery proof is still unproven. Do not claim it in release notes; preserve the limitation unless it is safely proven later.
- After this coordination commit, require exact-main green CI before any tag/release decision.
- No tag, GitHub release, package publication, repository-setting mutation, registry submission or external announcement has been performed.

# Runner MCP — Session Handoff

Last reconciled: 2026-09-24.

## Latest checkpoint — Task 34 PR #92

- PR #91 merged to main as `11b9a4d4e508ac93cd436037563c09d08cfa43ab`; Tasks 33, 35 and 38 are complete and must not be duplicated.
- Task 34 is COMPLETE on PR #92 pending final exact-head CI/integration.
- Task 34 adds only local read-only `runner-mcp retention preview PROJECT`; no pruning/deletion, approval, MCP or mailbox authority was added.
- Retention preview is fail-closed on unsafe release/backup storage and reports advisory categories only. Manual backups remain non-eligible without a dedicated retention policy.
- Actual pruning remains deferred.
- Task 37 review is independently active on PR #93; Task 39 adapter refactor is now prerequisite-safe.
- Task 10 private-host self-update/recovery proof remains externally BLOCKED; no tag/release/publication is authorized.
- Reconcile live GitHub before any next claim; exact-head CI is authoritative.

## Current checkpoint
- Live GitHub reconciled through Tasks 32 and 36 merge plus final coordination; live GitHub always wins over this recorded checkpoint.
- Tasks 21–32 and Task 36 are COMPLETE and must not be duplicated.
- Task 31 local read-only PostgreSQL restore preflight is implemented; restore execution, restore approvals, WAL/PITR, production recovery and MCP/bridge/mailbox restore authority remain deferred.
- Task 32 COMPLETE: PR #89 merged as `e629515f9c7e7a5d44506dfb82a48343870f94da`; exact head `99c72037eff4ed54cf7e92f7a08b278b48af4e45`; CI 35967246877 fully green with Ruff, whitespace, 1267 tests, built artifact and clean demo.
- Task 36 COMPLETE: PR #90 merged as `8c971016e4fc3cd821dc52d28334567c20835ff4`; exact head `1b3567b5de1f5a4ac5a67db16c609db2edac25dd`; CI 35967550375 fully green with Ruff, whitespace, 1267 tests, built artifact and clean demo.
- The six demonstrated alpha-release documentation drifts are reconciled. `0.1.0` remains explicitly unreleased; no `v0.1.0` tag or GitHub release exists at the audited checkpoint.
- Repository description/topics, v0.1.0 tag/GitHub release, package/registry/ecosystem publication and external community posts remain explicit user-controlled actions.
- Task 10 remains BLOCKED on usable private-host self-update/recovery proof. Public alpha wording must not imply that private-host live proof exists.
- Current bounded public queue: Task 33 optional graphical administration boundary review; Task 34 local read-only retention preview; Task 35 manual historical rollback selection boundary review.
- No new task is claimed at this checkpoint. Reconcile live GitHub plus `claude_feedback/CURRENT_ASSIGNMENT.md` before the next claim.
- No tag, GitHub release, package publication, deployment, rollback, migration, restore, deletion, network exposure change, repository-setting mutation or external publication has been authorized/performed in this session.
- Desktop Commander remains unavailable due the previously reached monthly limit; private-host proof remains unresolved.
- Before asking for alpha-release authorization, verify full GitHub CI is green on the exact latest `main` commit after these final coordination updates.

## Purpose
Runner MCP is a small, auditable, deny-by-default operations interface. GitHub is the code/collaboration surface; Runner MCP is the local execution and safety boundary. It must never become a generic remote shell.

## Architecture
- public project-agnostic core in this repository;
- private configuration holds real host/repository/ref/credential values;
- strict GitHub mailbox protocol for bounded remote operations;
- replay protection, safe result envelopes and restart-safe watcher coordination;
- predefined test profiles and bounded workers/queues;
- explicit operator emergency stop;
- commit-pinned self-update with staged wheels, transaction markers, activation markers and rollback/recovery controls.

## Current state
- Task 8 merged via PR #52 (`d6821ddb0773b586b6a106b66b2e18154c90cc7a`): fail-fast local release-check wrapper plus isolated clean-demo project venv.\n- Task 6 has one demonstrated docs drift queued: `runtime_doctor` is implemented but omitted from README/public bridge action documentation.\nGitHub current state wins if anything below is stale.
- `main`: `011fcbfec4e0b75a93820ca1c4c487111da6b495` at this reconciliation checkpoint.
- No open Runner-MCP pull requests at this checkpoint.
- PR #46 merged as `a50fe7eca0c74dff8aa337e431feadf55fa3e287`: installer/operator missing-sudo robustness.
- PR #47 merged as `5d2f21409723578e7b6873f31746fac1d8ada459`: secure-I/O inventory.
- PR #48 merged as `4f84a192581015e219774b8d0a40e1172124c12b`: self-update file + directory fsync durability.
- PR #49 merged as `57d9f114dcab22df434aaa051796ae036b71ebb9`: category-only safe diagnostics contract.
- PR #50 merged as `07d9a4b1041cd20e7b2201aa4a83b674a1a1c85c`: narrow REMOVE-confirmation helper.
- PR #51 merged as `011fcbfec4e0b75a93820ca1c4c487111da6b495`: current-main recovery visibility; stale PR #45 was closed unmerged.
- The last recorded private-runtime handoff said the watcher had 4 recovery-attention items and a read-only runtime probe was pending. That private state was not re-probed in this GitHub-only session and must be treated as historical until checked again.

## Important decisions
- no arbitrary shell/executable/path/environment/process/package-manager input through MCP/mailbox;
- production restore/PITR and generic transaction reset remain outside the mailbox;
- self-update targets exact lowercase commits reachable from canonical `origin/main`;
- install recovery is local operator-only and requires the emergency stop;
- GitHub live PR/issue/CI state is authoritative over stale handoff text.

## Open PRs / issues
- No open Runner-MCP pull requests at this checkpoint.
- No open Runner-MCP issues were re-established as blockers during this GitHub reconciliation.

## Blockers
- private watcher/recovery health still needs a fresh bounded probe before mailbox-driven self-update proof; the previous degraded observation is not assumed current;
- private host still needs bootstrap/proof of the newest recovery-capable self-update baseline;
- Desktop Commander is unavailable due monthly limit; prefer GitHub + bounded Runner-MCP bridge when available.

## Current assignment
1. keep Task 6 and Task 7 as normal-chat analysis/review work, not Claude Code work;
2. use ChatGPT for Task 8 implementation unless explicitly reassigned;
3. before live self-update proof, obtain a fresh bounded private-runtime watcher/recovery status;
4. bootstrap and live-prove the current recovery-capable self-update baseline only after watcher/recovery state is clean enough for safe proof.

## Next safe steps
- Task 6: documentation/CLI contract drift audit as a CHAT REVIEW; return findings only, no code.
- Task 7: dependency-set / `--no-deps` compatibility analysis as a CHAT REVIEW.
- Task 8: local release-check convenience as ChatGPT CODE work.
- independently, re-probe private watcher/recovery state before relying on mailbox-driven self-update proof;
- never reset replay/cursor/transaction state generically.

## Definition of done for a work batch
Tests/evidence must be terminal, blockers must be recorded or resolved, and this file plus `CURRENT_STATE.md` / `AGENT_EXCHANGE.md` must make the next safe action obvious.
