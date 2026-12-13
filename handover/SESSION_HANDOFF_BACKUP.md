# Permanent doc-memory backup (append-only)

<!-- doc-memory-backup/v1 sha256=bcf5c310cd13bb6ed2b1bc36280247c9fc3f014770074d6f02543bb5f9d0056f bytes=3288 -->
## 2026-12-03 — IIT #431 fysieke AIfordable-only SSD-proef VOLTOOID; herstart uitgesteld

- De bestaande (geen tweede) Runner-Fabric-mirrormotor synchroniseerde werkelijk **één AIfordable-repository** naar een afzonderlijk begrensd SSD-volume: privé-manifest, preflight count=1, 1/1 reconcile, `git fsck` en **1.755 Git-refs** PASS. Een echte bundle-restore naar een aparte tijdelijke locatie met volledige refvergelijking slaagde. Foutinjectie behield de laatst geldige spiegel en een normale retry herstelde de gezonde inventaris. De lokale bundle op dezelfde fysieke SSD is **geen** I4-back-up in een ander foutdomein. F34 blijft stopgezet.
- Gebruiker liet uitsluitend de bestaande Linux-mount herstartbestendig configureren, **zonder de gast of fysieke host te herstarten**. Eén UUID-bound `/etc/fstab`-regel met `nofail`, exact root-only rollbackbestand, door systemd gegenereerde `local-fs.target.wants`-mount en actief volume onafhankelijk opnieuw bewezen. Hyper-V had al de bestaande automatische startvertraging; geen extra scheduler/daemon, globale Windows-schijfpolicy, actieve update of servicewijziging.
- **Actuele vervangende beslissing:** de werkelijke host-/gast-herstartacceptatie wordt expliciet **LATER** uitgevoerd. Andere actieve gast-VM's, Runner-MCP/Fabric en gateways mogen niet onderbroken worden. De fysieke SSD blijft online zolang de gekoppelde VM de VHDX gebruikt. Een cold-boot moet later aantonen dat hostvolume, VM, Linux-mount én spiegel na herstart intact terugkeren; dit is nu **NIET GETEST**.
- **Versheid herbeoordeeld zonder gast-/hosttoegang (3 december, GitHub-stand 21:00:52 UTC):** de eerdere match van AIfordable mirror-head en remote `main` gold alleen bij de fysieke pilot. AIfordable `main` is sindsdien verder gegaan tot `0def5139fc847dff83cfcc58a339179c60f42cf2`; de huidige SSD-mirror-head is tijdens deze beurt NIET fysiek gelezen en de exacte drift is **UNKNOWN**. Acht bestaande Fabric-spiegelkernbestanden en het Runner-MCP eenbronmanifest zijn bronmatig onveranderd ten opzichte van de oorspronkelijke proef. Een nieuwe, exact-doelgebonden read-only mount-/device-/Git-head-/integriteitscontrole is nodig vóór een eventueel afzonderlijk bevoegd uitgevoerde eenbronrefresh. Dit is geen doorlopend geplande spiegel; gebruik geen F34-activatie, brede remote-shell fallback of tweede scheduler. Zie de [actuele IIT-roadmap](../roadmap/IIT_INFRASTRUCTURE_INVENTORY_TOPOLOGY.md) en [IIT #431](https://github.com/Blacksp1d3r/runner-mcp/issues/431#issuecomment-7392450198).
- **Owners:** IIT/Runner-MCP #431 opslagpilot en optionele latere herstartproef; AIfordable #428 enige writer voor canonieke topology; Runner-Fabric I4 #1534 fysiek onafhankelijke back-up; F35/#341/#924 afzonderlijke runtime-/fleetuitvoering. Details en bewijzen in [IIT #431](https://github.com/Blacksp1d3r/runner-mcp/issues/431#issuecomment-7365869467). Geen klant-, host-identifiers, volume-GUIDs of private paden hier opgeslagen.
- **Hervatting:** na expliciet gecoördineerd onderhoud: bestaande exact-pinned read-only Windows SSD/VM-preflight en Linux mount-/Git-integriteitscontrole na werkelijke reboot; blijf `UNKNOWN` op unattended survival vóór de feitelijke herstart. Geen nieuwe operatoractie voor de al geslaagde eerste bron-/herstelproef.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=6afdf543e8a7b3f1de73131f128ff9a7d0944274d43c60ed0e766a5e33189295 bytes=1776 -->
## 2026-11-24 — IIT #952 v0.1.200 bounded self-TCP inode source MERGED; no original deployment

- [PR #1074](https://github.com/Blacksp1d3r/runner-mcp/pull/1074), source main merge `cb553c7089fe3706f1b24058096ca7addfa8d035`. The existing registered service→own PID/boot/startticks/netns guard now bounds a positive own socket FD inode→kernel TCP LISTEN correlation. Both FD/kernel and systemd/own-process snapshots double-check; UNKNOWN on any race or absent/incomplete evidence. No port/host/PID selector exposed; no new daemon, service manager, Agent Bus, F10 writer, remote tool or health check.
- Exact PR head `1ca18c688e49c26ba65949c433ab50d9234c6f95` all 3 official PR CI SUCCESS (Ruff/pytest, release gate, systemd, full demo, artifact, Ubuntu, attribution); source merge main CI `45426924394` RUNNING when docs branch prepared — verify terminal before asserting. Failure Museum entry extends existing `RMCP_662_MAIN_PUSH_CANCELLED_BY_DOCS_20261107.md` for prior 0.1.199 main validation CANCELLED (unproven cause); do not rerun old tests or label them green.
- Original physical four roles remain last owner-attested 0.1.196. v0.1.200 SOURCE ONLY / NOT INSTALLED. Actual original PID/socket ownership and loaded signed wheel remain NOT independently attested. Only original authority may activate fixed release with rollback. Real one-host-fact/Agent Bus/F10/two-AI read remains with Fabric #2084 and M6 #866. Do not create second collector or register observed ports as externally reachable.
- Canonical source: [IIT #952](https://github.com/Blacksp1d3r/runner-mcp/issues/952#issuecomment-7136243235). Status: `IIT_0200_SOURCE=MERGED_PR_CI_PASS`; `IIT_0200_PHYSICAL=NOT_DEPLOYED`; `IIT_LISTENER_LIVE_ORIGINAL=NOT_ATTESTED`; `IIT_F10_TWO_READERS=NOT_TESTED`.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=a3739666951d8dcd257633f86abf267073818beffd8368b40a388a8559102cf4 bytes=1636 -->
## 2026-11-24 — IIT #952 0.1.199 self-process-to-registered-unit SOURCE MERGED; original host unchanged

- [Runner-MCP PR #1072](https://github.com/Blacksp1d3r/runner-mcp/pull/1072) merged to main SHA `243794d1533d49ac6c798e38ba0361622929dd06`, package source 0.1.199. Source-only change reuses existing ProjectRegistry alias→SystemdUserBackend.status with MainPID and own Linux procfs boot/PID/startticks/netns, before/after systemd+proc readbacks. No arbitrary PID or socket scan; internal observation only, not a new MCP tool or canonical fact. Concurrent process/namespace change or foreign unit MainPID => UNKNOWN; no systemd/other OS => UNSUPPORTED.
- Exact PR-head `1b5bc89a6e70516eff839669df7bb22afc2520ef` official 3/3 workflows all SUCCESS (Ruff, pytest, release gate, systemd, demo, artifact, clean Ubuntu and attribution). Check postmain acceptance separately; no fake green if still in progress. [Issue #952 receipt](https://github.com/Blacksp1d3r/runner-mcp/issues/952#issuecomment-7123623220).
- **Original live host remains earlier independent 0.1.196 four-role readback**; 0.1.199 NOT INSTALLED. Do not rerun 0.1.196 release cutover or change original Fabric/M6/SQL. Next IIT: existing allowed fixed listener/process inode evidence *on genuine source host*, otherwise UNKNOWN; never attribute configured health port or other process to self by inference. Source signing/loaded wheel #669; actual host fact→Agent Bus→F10 two-reader E2E #2084 and M6 #866 owners.
- Status: `IIT_0199_SOURCE_MERGED=PASS`, `IIT_ORIGINAL_0199_DEPLOY=NOT_PERFORMED`, `IIT_LISTENER_OWNER=NOT_ATTESTED`, `IIT_F10_2_AI_E2E=NOT_TESTED`.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=24d7e9e2435cc9808045ce638d13b0c86bd7d64a88f84c69745a79a07162be90 bytes=1478 -->
## 2026-11-24 — IIT #952 0.1.198 registered-service observation MERGED SOURCE ONLY

- [Runner-MCP #1070](https://github.com/Blacksp1d3r/runner-mcp/pull/1070) merged at `c160b74b9cdfb53e1ecaf42b8425d02013966042`. Reuses the existing allowlisted `ServiceManager` and status backend for one internal `RegisteredServiceObservation`, not a new tool or systemd scanner. Present/active with UNKNOWN/UNSUPPORTED preserved; network health probe and service mutations are not called.
- Final PR-head `c2dd1664baddb3a52a04491f70d5f418b88f98b1`, all three official GitHub CI groups COMPLETED/SUCCESS. Post-main push CI check separately if not yet completed. Previous source 0.1.197 netns PR #1068 remains merged. **Original physical Runner-MCP still 0.1.196**, recovery preserved; 0.1.198 is NOT INSTALLED OR LIVE.
- Continue #952 only for the same registered service with owner-bound MainPID/startticks then namespace-aware actual listener, fail closed on missing information. Never attribute own-process netns to an unrelated systemd unit and never claim loaded wheel provenance from installed files. #669 handles loaded identity; #866/M6 handles SQL/heartbeat/ACK; Fabric #2084 is sole real F10 cache two-reader E2E owner. Zero host changes by this session.
- [#952 canonical evidence](https://github.com/Blacksp1d3r/runner-mcp/issues/952#issuecomment-7123314412). Status: `IIT_0198_SOURCE_MERGED=PASS`; `IIT_0198_ORIGINAL_HOST=NOT_INSTALLED`; `IIT_REAL_F10_2_READER_E2E=NOT_TESTED`.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=7e52e345827c0da4b6ce96530340768a89146e90b150802dc4a6cba79366435a bytes=1586 -->
## 2026-11-23 — IIT #952 PR #1068 MERGED (0.1.197 SOURCE ONLY); oorspronkelijke vierrollenrelease niet herhalen

- **Huidige main:** `2458b945c933f37a74beeb67f53d6a5e144c5a01`, package 0.1.197. Alleen eigen Linux /proc netwerknamespace-inode-label toegevoegd aan bestaande `read_current_linux_process` zonder vrije pad-/netwerk-/hostinspectie; UNKNOWN bij ontbrekend kernelbewijs, fail-closed bij PID-wissel, bestaande generation stabiel. Exact-head officiële PR/CI **ALL SUCCESS**, 17 synthetische modulefixtures lokaal PASS. Postmain push-validatie afzonderlijk verifiëren, niet aannemen.
- **Bestaande oorspronkelijke Runner-MCP:** 0.1.196 vier user-systemd-processen actief bewezen met behoud 0.1.88-recovery; exact 0.1.197 **NIET geïnstalleerd of geactiveerd**. Niet blind update/cutover/rollback herhalen. #669 in-memory signer/source-integriteit afzonderlijk nog niet bewezen.
- **Volgende IIT bronstap #952:** alleen vooraf canoniek toegelaten service/systemd, werkelijk service-proces en namespace-gebonden listener als read-only facts; bron/CI apart, originele hostenroll/live E2E door bestaande toegelaten eigenaar. #2084 beheert F10-ingest/get_facts, #866/M6 beheert topology/Agent Bus ACK, #924 beheert Fabric-update. Geen tweede registratie, controledaemon, tunnel, updater of CLI/env-admission.
- **Status:** `IIT_SELF_NETNS_SOURCE=MERGED`; `IIT_0197_HOST=NOT_DEPLOYED`; `IIT_F10_ORIGINAL_E2E=NOT_TESTED`. [PR #1068](https://github.com/Blacksp1d3r/runner-mcp/pull/1068) · [issue #952](https://github.com/Blacksp1d3r/runner-mcp/issues/952#issuecomment-7114087744).


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=6d05f3ac0aaa9eca2a52484b83dbdb2315da145d9bbd58c0e4e471864ec1e487 bytes=1447 -->
## 2026-11-21 — #520 originele 0.1.193 rootactor + echte geauthenticeerde no-op: PASS, NIET HERHALEN

- **Oorspronkelijk AF-SVC-0003 bewezen:** owner-private SHA-gebonden rootactor 0.1.193 code-only geïnstalleerd met 0.1.189 en 0.1.188-backups retained; originele MCP user-service 0.1.188 ongewijzigd. Na aparte eigenaarstoestemming één verse oorspronkelijke client-call via bestaande nulargumententool incus_qualification_acl_revoke, actuele preflight, succesvol already_restored en MCP-audit; originele duurzame rootledger PASS_DURABLE_ALREADY_RESTORED, rootjournal PASS_DURABLE_AND_SEND; onveranderde exacte Incus ACL en geweigerde toegang voor aifordable-runner bevestigd. RMCP520_ORIGINAL_MCP_NOOP_CHAIN=PASS, RMCP520_OTHER_GUEST_ACTIONS=NONE. [Originele terminal-ACK](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7068085619).
- **Niet opnieuw:** geen tweede MCP no-op, geen nieuwe privilegeversie of installer, geen ledgerreset, geen geforceerde tijdelijke ACL-toekenning, geen herhaling van oude mislukte nonce of brede regressies. Rootactorfout op 0.1.189 historisch; 0.1.193 echte keten bevestigd.
- **Nog afzonderlijk:** een echte intrekking van een tijdelijke grant is niet getest; enkel na nieuwe eigenaarstoestemming en eigen herstel/negatieve verificatie. Workeractivatie is aparte taak, optionele extra hardening toekomstig. Centrale topology uitsluitend AIfordable AF-SVC-0003, geen nieuw beheersysteem.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=fd82aa8e3baafe394fc2cb796ca4c349870fc6033e3f2be42cc4e1213b75a414 bytes=1909 -->
## 2026-11-21 — #520 0.1.193 root-executor origineel PASS; géén post-update MCP-ACK

**Niet opnieuw installeren, preflighten of oudere no-op herhalen:** eigenaar heeft op oorspronkelijke LAB, als bevoegde beheerder, het voorbereide privé-operatorbestand met exacte checksum gecontroleerd, één gerichte preflight en één code-only `upgrade` gedaan. Resultaten: `RMCP520_0193_PREFLIGHT=PASS_READ_ONLY`, `RMCP520_0193_ROOT_ACTOR_UPGRADE=PASS_CODE_ONLY`, `RMCP520_0193_ROOT_ACTOR_ROLLBACK=RETAINED`, `RMCP520_ORIGINAL_MCP_SERVICE=0.1.188_UNCHANGED`, `RMCP520_EXISTING_SOCKET_AND_INCUS_ACL=UNCHANGED`, `RMCP520_ORIGINAL_CLIENT_ACK=NOT_REATTEMPTED`. Oude 0.1.189 en 0.1.188 actorbackups behouden. Nieuwe 0.1.193 rootactor blob `d96bb0722653940b8171167b3ea164aa78ad0b4c` door installer gepind, niet per externe 0500-readback onafhankelijk gehasht.

**Zelfstandige post-update read-only controle:** via reeds bestaande oorspronkelijke SSH-alias (geen nieuwe verbinding) zelfde originele MCP-PID en rootactorfilestatus 0500, beide herstelbestanden aanwezig, root-socket active, Incus exact basis-ACL, MCP zonder bearer antwoord 401. Deze afwijzing is geen functionele ACK. Historisch origineel cliëntverzoek op 0.1.189 faalde vóór ledger/helper in `root_context`; een nieuwe, authentieke no-op op 0.1.193 is nog **NOT_ATTEMPTED**.

**Volgende stap alleen met nieuw ownerbesluit:** behoud één originele geauthenticeerde nulargumenten-acceptatie onder actuele exact-base Incus ACL en geen-PENDING ledger, maximaal één aanroep, `already_restored` plus onafhankelijke rootjournal/ledger/ACL readback. Niet replays, geen extra service/relay/updater/auth, geen ongevraagde echte ACL-grant. Bestaande topology AF-SVC-0003 in de enige AIfordable-registry verwerken en handover bijhouden. [Owner/eigen readback #520](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7067488635). **#520 OPEN.**


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=106e74ecf5eb2b305032559c4385132b0c1de2147ba1c7cdb99e42c98307e7a2 bytes=1329 -->
## 2026-11-21 — #520 root_context diagnose en broncorrectie 0.1.193 afgerond; fysiek/ACK OPEN

- **REUSE:** originele LAB-rootactor 0.1.189 code-only geïnstalleerd, 0.1.188 rollback retained en oorspronkelijke MCP user-service 0.1.188. Centrale topology PR #963 gemerged. Eén basis-ACL-readback en precies één nieuwe originele authenticated clientcall uitgevoerd: preflight/auth PASS, resultaat niet already_restored, NO_RETRY. Rootjournal DENIED reason=runtime stage=root_context, vóór ledger/helper; geen werkelijke ACK. Herhaal niet de MCP-call en wijzig geen Incus-ACL.
- **SOURCE:** PR #1056 (https://github.com/Blacksp1d3r/runner-mcp/pull/1056) v0.1.193 MERGED f1c6570803177a6baa5008b0741f352ba8ca6d20, alle zeven CI-checks SUCCESS. Bestaande root-contextcode leest alleen de eigen initial-userns-inode, niet PID1. Geen uitbreiding van rootrechten of infrastructuur. Deze code draait nog NIET op originele LAB.
- **NEXT:** oorspronkelijke eigenaar kan na exacte actuele target-/rollbackadmission uitsluitend de bestaande rootexecutor code-only vervangen met bewaarde 0.1.189-backup; daarna onafhankelijke source/process/ACL/health-readback. Een nieuwe geauthenticeerde clientcall vraagt nieuwe afzonderlijke expliciete toestemming. Optionele latere hardening #1055; #520 OPEN, bewijzen in issuecomment 7065709588.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=31550a98289c7eb724fb7b8166122eb13316c39f87113ce665d9a70c632a0e9c bytes=3433 -->
## 2026-11-21 — #866 M6 overdracht voor vervolg na v0.1.190 bronmerge

- **De originele fysieke toestand is 3 user-systemd + 3 cron**, niet 2/6 of 6/6. Nieuwe user-systemd rol `fabric-agent-qualification` werkelijk omgeschakeld met proces/flock-bewijs, vorige twee generaties gelijk; eigen herstelkopie aanwezig. Actuele voor volgende cutover laatst gemeten drie-cron SHA `0bdca80d508f7b0486b58f807d2216def8ecac96e81767fccc8f92923f934972`; vernieuw indien een andere actor de crontab aanraakte. Geen fysieke rol-4-afhandeling of reboot/rollbackproef.
- **Afbakening actual:** bestaande single system-tunnel na klein root-owned override heeft werkende loopback runtime-id, MCP-ready en controlplane recent authenticated en behoudt recovery. Externe topology-ACK ontbreekt. De SQL Relay is niet de separate AIfordable Control API: credential-bearing topology POST daarop gaf HTTP 403, GET API-schema/topology HTTP 404. Geen handgemaakte attestatie/nieuwe tunnel of forwarding van private machinecredentials.
- **Bron RELEASE KLAAR, GEEN LIVE UPDATE:** PR [#1047](https://github.com/Blacksp1d3r/runner-mcp/pull/1047) gemerged `abd4c7e74859f930112e990e4d552c6c97d881ff`, versie `0.1.190`, volledige officiële exact-head checks SUCCESS. Ownerprivate `RUNNER_MCP_TOPOLOGY_AUTHORITY_LOCAL=1` opt-in vervangt uitsluitend topology-refresh origin door vaste lokale Control API 8010, niet Agent Bus origin. Geen serverwijziging uitgevoerd door bronmerge; originele geïnstalleerde release is niet door GitHub bewezen.
- **Afhankelijkheden:** de andere AF227 eigenaar moet originele private Control API service daadwerkelijk starten na gepinde source fix voor eager `main.app` default-webhookimport; AF402 moet onafhankelijke echte unique-primary authority, geldig machineprincipal en private binding bevestigen. A7 eigenaar moet geïnstalleerde v0.1.190 met echte provenance/rollback leveren. Daarna live M6 topology-heartbeat met huidige 3-cron SHA, ownerprivate herstel en functionele nieuwe ACK. Zonder die voorwaarden **STOP ONLY HOST ACTUATION** maar werk onafhankelijke bron voort. Agent Bus CAS/consumerlease/queue/ACK eigen gate; `server` laatste via aparte primary-route. [#866 bewijs](https://github.com/Blacksp1d3r/runner-mcp/issues/866#issuecomment-7062070239); [AF227 root cause](https://github.com/Blacksp1d3r/AIfordable/issues/227#issuecomment-7062054532).

- **Laatste rol voorbereid in bron, NIET fysiek:** [#1051](https://github.com/Blacksp1d3r/runner-mcp/pull/1051) v0.1.191 merged `4ebf0dae` na zeven geslaagde officiële checks. De afzonderlijke final-primary-bronplanner controleert de enige servercron, vijf eerdere peerrollen en exact eigen rollbackobject; gebruikt bestaande `runner-mcp.service` en rolflock, levert nooit activeringsbevoegdheid. Vervolghardening [PR #1053](https://github.com/Blacksp1d3r/runner-mcp/pull/1053), bron **0.1.192**, MERGED `cb8845caf4c5409f62cce67dbcca7d8f5e047e05` na zeven officiële CI-checks SUCCESS: hergebruik bestaande cronconflictdetector tegen onbeheerde directe `serve`/`ensure-running`, normale vreemde cronregels behouden, geen nieuw beheer/activering. Geen nieuwe M6 host- of tunnelactie. Vervolg blijft in volgorde: AF227 nieuwe API release + werkelijke start, AF402 echte externe ACK en A7-qualified origineel v0.1.190 of nieuwere apart goedgekeurde bron voor rol 4; Agent Bus consumerlease/ACK voor rol 5; daarna primaire servercontrole/herstel voor rol 6. Fysiek 3/6.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=7589b4308ac504985659ae4b3b773047500199d8871d211e3c8e99b9bceb966c bytes=1849 -->
## 2026-11-21 — #520 vervolg na bronmerge 0.1.189: originele actor-update nog NIET uitgevoerd

- **Herverbruik bestaand fysiek bewijs:** originele host-service `0.1.188` draait volgens laatste owner-boundaryreceipt; bestaande root socket/executor exact geïnstalleerd, NNP/caps/UID-map/cgroup/proc/Incus-basis-ACL gezond; root ledger ABSENT en geen geauthenticeerde root-ACK. De ENIGE echte nulargumenten origineel authenticated MCP-call is al gedaan en gaf `unavailable`; journaal `RMCP520_ROOT=DENIED reason=runtime`. Stop met herhalen van hostpreflights die onder dezelfde generatie nog geldig zijn, maar claim geen actueel bewijs bij procesdrift of latere mutatie.
- **Main/source:** PR #1046 MERGED als `41ca48c9a4e4aa5893821d4c86c4ef053b8ae875`, v0.1.189, actor Git blob `f11d97062474e508e1eda2421d25c62bb42d3506`, alle exacte CI incl. release-reservering PASS. 0.1.189 is **BRON ONLY** op originele LAB; niet verwarren met v0.1.188 serving. Rootactor blijft eerdere blob `1690bb14744b4aaeb2e88197fd828f696810446f` tot fysieke, onafhankelijke code-update readback.
- **Operatorpakket privé voorbereid, NIET gebruikt:** éénmalige exact-source/rootowner/script-unit/socket-pinned actor swap, behoud van byteidentieke 0.1.188 actorbackup; geen helper, Incus-ACL, MCP-aanroep, user-service-restart, unit of A7/Q7. Wrong-host STOP, AST en mock postrename failback lokaal getest; dit is GEEN echte hostclaim. Op werkelijke doelserver vóór mutatie user/PID/starttick, listener, geïnstalleerde bron, userns/NNP, authentieke root socket, policy/helper, ledger=absent en beide rollback releases verifieren; onverwachte mismatch => NO CHANGE. Losse eigenaarsgate voor privilegecode-update en aparte gate voor tijdelijke grant/revoke. [#520 canonical](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7061732213). **#520 OPEN.**


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=af1f8a8c5432e1a35c736b4b1a3c262a28a761ba1f1366ec0d3fa84058b68bfe bytes=1275 -->
## 2026-11-21 — #520 NO_RETRY na root `runtime` vóór ledger; #1046 bron-only

- **Definitief laatst geldige fysieke bewijs:** originele 0.1.188 user-service, root socket en hardening blijven ongewijzigd; oorspronkelijke authenticated client riep exact EEN keer de nulargumentenrevoke aan en kreeg `unavailable`. De oorspronkelijke Incus ACL bleef exact basis; geen root ledgerrecord, geen `PENDING`, geen `DURABLE`, geen `SEND`, rootjournal `DENIED reason=runtime`. Bestaande host-readonly-grensinspectie bevestigt bron/unit/policy/helper/cgroup/procreads en ledger-directory `MODE_OK` BUITEN de systemd-instance. Niet verwarren met geslaagde sandbox-/root-helperactie.
- **Vervolg, GEEN HOSTMUTATIE:** bron-DRAFT [#1046](https://github.com/Blacksp1d3r/runner-mcp/pull/1046) voegt uitsluitend vaste, secretvrije pre-ledger fasecodes toe. CI, bronreview, nieuw release-versienummer en later afzonderlijk exact rootactor-binary-update/rollback bewijs. Pas bij gekwalificeerde fysieke herstelaanpak een afzonderlijk geautoriseerde vervolgaanroep. NO_RETRY op 0.1.188. Geen ACL-grant, unitrestart, sudo-omweg, nieuw relais, SQL/A7/Q7/VM-acties.
- [Root host boundary issue-evidentie](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7061028795). #520 OPEN.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=476f976fe782edd6eccf6a7a8dd566afb970399d643274f93cd27f349c33a435 bytes=1429 -->
## 2026-11-21 — #520 vervolg na 0.1.188 serving, één originele no-op als volgende stap

- **Fysiek owner-resultaat:** oorspronkelijke `aifordable-lab` service AF-SVC-0003 draait na same-unit cutover bronversie `0.1.188`, nieuwe PID **NEW_SERVING_GENERATION**, NNP/capabilities PASS; root socket, bestaande Incus-basis-ACL, 0.1.186 byte-identieke drop-in rollback en 0.1.185 herstelkandidaat behouden. Dit is hostbewijs, NIET het geauthenticeerde MCP-ACK. Bedieningsroute blijft originele, geen verbonden andere v0.1.88 instance.
- **Volgende strikt éénmalige aanroep:** hergebruik de bestaande echte private `read_private_runtime(default_config_dir())` / `LocalMCPClient(LocalMCPConfig(...))` van geïnstalleerde 0.1.188, exact loopback poort 8000, alleen `incus_qualification_acl_revoke` met `{}`. Eerst alleen relevante actuele PID/userns/cgroup, root socket, gewone Incus-basis-ACL, negatieve owner socket access, geen bestaande root PENDING. Daarna slechts 1 tool-call en volledig gescheiden root-ledger/journald + oorspronkelijke MCP private audit/ACL/security readback; STOP en NO_RETRY bij onzeker of DENY. Het operatorpakket is voorbereid, **niet uitgevoerd**; operator hoeft vorige stages niet opnieuw te draaien. Geen tijdelijke grant/revoke zonder afzonderlijke tweede eigenaarstoestemming, geen A7/Q7-migratie. [Bewijs](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7060697238). #520 OPEN.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=aec9e6765a190cbe88e39b5f8dda2fef43a389269f6843c1389c07c068e101c1 bytes=1862 -->
## 2026-11-21 — #520 na `PASS_SOCKET_ONLY`: vervolg 0.1.188

- **Eigenaarrapport exact doel:** `RMCP520_ROOT_INSTALL=PASS_SOCKET_ONLY`, `RMCP520_ORIGINAL_MCP_SERVICE=UNCHANGED`, `RMCP520_EXISTING_HELPER_AND_INCUS_ACL=UNCHANGED`, `RMCP520_ORIGINAL_CLIENT_ACK=NOT_ATTEMPTED`, `RMCP520_MCP_SOURCE_0188_CUTOVER=NOT_PERFORMED`. Root socket/executor installed; no claim that root action or ACK was executed. Serving original = previously physically attested 0.1.186, previous 0.1.185 owner-private recovery kept.
- **Source:** PR #1040 final exact-head CI PASS, squash commit `b987b22ea071ac969330edf95568d4b14409ad06` on main. Earlier statements claiming draft/unmerged are historical only.
- **Next operator sequence:** do not repeat old socket installation/preflight or manually modify sudo/userns. First stage the pinned 0.1.188 source into a separate private slot using repository official install.sh, check installed module+socket path and original active generation unchanged. Then swap ONLY the original user's exact existing runner-mcp.service drop-in launcher with a newly preserved byte-identical rollback; restart same user unit, check fresh PID/port/NNP/userns and retain original socket; automatic restoration on failure. One private single-use operator script was locally syntax/synthetic swap-reviewed but **NEITHER stage nor activation on LAB has been performed**. Then perform one original authenticated zero-arg MCP `already_restored` and independent ACL/ledger/audit/negative-access/deny/replay and recovery acceptance. Separate second authorization for real grant/revoke. [Issue evidence](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7060609513).
- **Boundary:** preserve existing AIfordable topology, other six Incus guests, Q7/A7, service NNP=1, old root-helper; connected other Runner-MCP is not AF-SVC-0003. #520 OPEN.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=2df11f015630b3049fe93ed0c0f330b5f8a7bde250f5302ccb00664177937d81 bytes=2165 -->
## 2026-11-21 — #520 actuele overdracht: eigenaarstoestemming, bronfix en hostgate

- **Besluit:** JA voor de vaste root-owned socket + eenmalige executor + private ledger op oorspronkelijke AF-SVC-0003 **na** exacte doelproces-, bron-, recovery- en hostcanarygrenzen. GEEN tijdelijke Incus-ACL-grant, Q7/A7-gast-/bevoegdheidswijziging, versoepeling van userns/NNP of generieke sudo-route. Oudere passages die 'installatiegoedkeuring ontbreekt' zeggen zijn historische pre-approval snapshots. Canoniek issuecomment #520/7060181259.
- **Herbruikbaar fysiek bewijs:** operator-rootreadback 20 november koppelde PID106731 aan geïnstalleerde v0.1.186-venv/bron en bewaarde 0.1.185 recovery; recentere originele procesreadback op 21 november bevestigde PID106731/startticks 75515291, oorspronkelijke user-unit en TCP :8000. Oorspronkelijke root-check is niet onnodig herhaald. Later sudo via beperkte remote bedieningsroute werd vóór uitvoering geweigerd; geen omweg. Toekomstige hostmutatie alleen bij geldige generatie én werkelijk bevoegde terminal/first-party ownerroute.
- **Bron:** dezelfde PR #1040 is conflictvrij met upstream #866 gemerged via tweeouderige commit f1703a6c; geen #866-wijziging verloren. Ruff-fixes op b108d344. Op die codehead Python3.12 5082 passed, release-reservation, disposable systemd-user, registry en Ruff PASS; volledige validatie faalde uitsluitend op een extra EOF-lege regel in nieuwe synthetic test. Die EOF-regel is in deze commit verwijderd; exacte nieuwe volledige CI moet slagen voordat bronmerge. Clean Ubuntu en attributie op b108 PASS. Rootactorcode ongewijzigd door de lint/EOF-correcties.
- **Fysiek:** root socket/executor NIET geïnstalleerd; oorspronkelijke MCP-dienst/root-helper/Incus-ACL en zes gasten ongewijzigd. Root-installatie geblokkeerd op ontbrekende bevoegdheid binnen verbonden remote route en voor live-installatie nog noodzakelijke onafhankelijke hostcanary en rollback-readback. Geen live originele authenticated MCP-noop, replay, DENY, root-ACK of real grant/revoke. Afzonderlijke tweede eigenaarstoestemming voor grant/revoke vereist. #520 blijft OPEN tot volledige oorspronkelijke acceptatie.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=7579b81af6f94fb45439e0c82d70310ceeea218ccefd499009372451ffdaeab1 bytes=2467 -->
## 2026-11-21 — #520 original LAB current target STOP and main reconciliation

- **Original target / readonly**: `aifordable-lab` as `gerard` original `runner-mcp` PID=106731, generation start_ticks=75515291, matching original user unit and loopback :8000 process argv; system Python 3.12.3, old sealed root helper PRESENT and new root socket ABSENT. Exact executable symlink not readable in user context; imported live runtime Python/release identity and refreshed recovery NOT_ATTESTED; no host change. Read-only `sudo -n readlink /proc/106731/exe` not invoked: Desktop Commander blocked command before execution with `INVALID_ARGUMENT`, `sudo is in blockedCommands`. No other host or shell bypass permitted.
- **Source**: draft PR #1040 synchronized content of two upstream main commits for #866; no main content overwritten in both handovers, roadmap dependencies and upstream autostart tests. PR head prior handover update `384150b4cb52a300817fec66ae45b89aaa5eb060`, still two commits behind main in history; do not call rebased/mergeable. 67 targeted source-only tests from pinned code previously PASS; full exact-head Python3.12/Ruff/project CI missing; reviewer gate missing.
- **Next safe action**: owner-authorized read-only original-service process executable / installed import release / rollback evidence, then full source CI on approved isolated path; explicit **separate** permission for privileged root socket/executor installation; separate later grant/revoke. Existing Runner-MCP current server, original helper, Incus socket ACL, guests, Q7/A7 unchanged. [Canonical #520 comment](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7046409564). #520 OPEN.
**#866 M6 NEXT GATE (2026-11-20):** niet opnieuw lokale PID of receipts onderzoeken (beide PASS). Eerst originele relay/control-owner autorisatie voor echte queued/claimed/consumer-lease en een bewezen claim-freeze/drain + Q7/A7-overleg; oude worker heeft random `consumer_id`, een nieuwe processtart krijgt andere ID, oude lease kan opvolger tijdelijk blokkeren. Geen SQL-issuer of andere gekoppelde MCP-instantie als substituut. Exact huidige vierrollenrollback van derdeniveau heeft synthetische regressie [PR #1041](https://github.com/Blacksp1d3r/runner-mcp/pull/1041) MERGED/6 checks PASS; fysiek rollback, nieuwe ACK en reboot nog NIET GETEST. Live 2/6. Details en Failure Museum in [#866](https://github.com/Blacksp1d3r/runner-mcp/issues/866#issuecomment-7045564087).


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=59c69d1447b70f28bcf4c4e8e85cdc47f8adb9f254e7f0b6a7ba5ab898a6eb2d bytes=1570 -->
## 2026-11-21 — #520 original-source AF_UNIX negative peer test 67/67 PASS

- Source-only draft [PR #1040](https://github.com/Blacksp1d3r/runner-mcp/pull/1040): additional Linux AF_UNIX integration test with real `SO_PEERCRED` and deliberately wrong owner UID; original root-executor rejects before any helper/ledger use, fixed client returns unavailable. New source commit `41cc9da3ae06fcfd0c2ade46af0bc7d0eea042c2`, exact Git test blob `e0242492b6d99ba784d4b52fb48881e85e1beda1`.
- **Sandbox independent recheck:** 67/67 targeted exact-source pytest PASS (50 root actor, 15 client, 2 AF_UNIX integration) using Python 3.13.5/pytest9.0.2. Python3.12 AST grammar parse 5/5 PASS, `compileall` PASS; no Python3.12 interpreter installed in isolated sandbox, so 3.12 runtime and full project CI/Ruff NOT_ATTESTED. systemd template syntax `systemd-analyze verify` exit0, NOT a live unit.
- **Unchanged:** actual original AF-SVC-0003 Runner-MCP 0.1.186 service, userns/NNP, existing root helper, Incus ACL and six guests. No new privileged socket or actor, no ACL grant/revoke. Original production-client ACK and exercised rollback/reboot still NOT_ATTESTED.
- PR #1040 remains OPEN DRAFT and unmerged, currently two main commits behind (including tests and handover). Before new host-root installation obtain separate explicit owner approval after exact-target runtime/recovery qualification; before a real ACL grant obtain separate approval. Canonical evidence kept in [#520 existing comment](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7046409564).

<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=d8b95ae4868a1db1c0dc3b78cd44678b5ea9e2fca0101567a4b72f43a8f82233 bytes=1120 -->
## 2026-11-21 — #520 exact-blob socket protocol regression 66/66 PASS

- **New source**: `tests/test_incus_acl_local_socket_integration.py` in draft PR #1040 commit `b77a912297944f5cd3d25aed62f28367aa8bd354`; verifies real local AF_UNIX communication between the existing fixed client and original root-executor source (only privileged peer/helper boundaries synthetic). 2 correlated calls, 1 simulated helper action, fsynced PENDING→PASS and proper bounded ACK replay.
- **Actual exact Git-blob pytest**: new integration blob `776770724af753c1e87919b4bec56a822e78e5e1` plus previously pinned 5 source blobs. Isolated Python3.13.5 pytest9.0.2 **66 passed**; no host or Incus changes. Systemd unit templates parse offline, root socket has not been installed.
- **Remain STOP** until full source CI/Ruff/Python3.12 parity/independent review and explicit owner approval for privileged actor installation; later extra approval for grant/revoke. Original client-host live ACK, rollback/reboot not tested. [Canonical #520 evidence](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7046409564). #520 OPEN.

<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=7f861a34db01c03f335891647d90dc6a187451a49c35966be0ef0452ea98d160 bytes=1065 -->
## 2026-11-21 — #520 exact-blob root + client test execution 65/65 PASS

- Targeted **real pytest** using exact five verified Git blobs from draft PR #1040 `84ae52548bfb79b396bcf0b1d7adef8593df6bd0`: 50 root-executor tests + 15 fixed socket-client tests = **65/65 PASS** using CPython 3.13.5 / pytest 9.0.2 in a transient, isolated non-LAB sandbox. Four .py files compile; root socket + root template rendered syntactically `systemd-analyze verify` exit 0. This proves isolated source tests, NOT a root systemd lifecycle.
- Blob hashes, source-transfer details, scope and unchanged host noted in the single [#520 canonical progress comment](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7046409564). No duplicate topology/inventory or deployment.
- Still **NOT_ATTESTED**: official full project CI/Ruff, original Python 3.12 runtime parity, independent reviewer, original MCP→real root-executor ACK, installation, ACL grant/revoke and reboot/rollback. Keep draft PR open; no merge/installation without separate explicit human authorization.

<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=cf455b33c65996fce17bc0fdfed76bb5d42b98bba6cd9a127e5508c3badfbb65 bytes=1616 -->
## 2026-11-21 — #520 original LAB exact namespace and root socket group parity

- **Physical original AF-SVC-0003 read-only evidence**: serving `runner-mcp` process PID 106731 (the original qualified 0.1.186 generation); NNP=1, four capability sets =0; host-bound `/proc/106731/uid_map` and `gid_map` both exactly singleton `1001 1001 1` (host-root UID/GID not mapped). Host `getent` resolves the existing original owner and primary group as `aifordable-runner` 1001; `/run` root:root mode0755. No live change.
- **Draft source-only PR #1040:** root actor now rejects any deviation from the exact singleton UID/GID mappings before helper admission; 5 synthetic test cases added (source commits `4b73f375a76eedcca7aaad889f75762bf4dde25e`, `8a0deaa193902ea912c6119affc1e629c55bbf0d`). Template `SocketUser=root`, `SocketGroup=@SERVICE_PRIMARY_GROUP@`, `SocketMode=0660` can bind to current existing group; no new group or auth. This is **NOT** a live socket installation or executed test.
- **Unresolved:** exact-PR-head Python pytest/Ruff and independent review (no GitHub workflow runs), root systemd actor/socket functionality under original userns, original-client authenticated ACK, real ACL grant/revoke and independent journal/rollback/reboot. Existing LAB service/helper/Incus/6 guests unchanged. Draft PR open; distinct explicit owner approval required for root install and later ACL grant/revoke.
- Existing canonical evidence: [#520 existing progress comment](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7046409564); topology is the original AIfordable registry, no second registry.

<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=50f5ce469cf7746f14be69583da1648e92da0bd22f1316ec26024322f5a50b53 bytes=1347 -->
## 2026-11-20 — #520 source-capability parity on original serving process (READ ONLY)

- Draft [PR #1040](https://github.com/Blacksp1d3r/runner-mcp/pull/1040) gained source guard for all `CapInh/CapPrm/CapEff/CapAmb` sets and three negative synthetic test cases (source commits `6efd40a`, `29005f3`), preserving original NNP and service user namespace. 12/12 source-static consistency checks PASS; **NOT** pytest/CI.
- **Actual original AF-SVC-0003 process** read-only: previously bound PID/service generation and exact original user-unit still matched; original uid/gid and four capability fields were checked in `/proc`; all `CapInh=CapPrm=CapEff=CapAmb=0`, `NoNewPrivs=1`. No privileged changes or mutable tools. [Canonical sanitized owner evidence](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7046409564).
- This observation attests current source-admission compatibility only; new root-executor not installed, no original MCP-client root ACK, no grant/revoke, no CI on current PR head. Existing `0.1.186` service/old `0.1.185` recovery unaffected.
- Further work: exact PR-head pytest/Ruff on qualified isolated own runner, independent review, then separate owner permission for new root-installed systemd socket/actor; later separate permission for real temporary ACL grant/revoke. Keep PR DRAFT and issue #520 OPEN.

<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=b78a6ca136075c8b669c7663b7c6fa441d12f2950122fcc0bd8f543e6a7c79bd bytes=1314 -->
## 2026-11-20 — #520 cached PASS blocked by unresolved PENDING

**Bronstatus:** [Runner-MCP PR #1040](https://github.com/Blacksp1d3r/runner-mcp/pull/1040) DRAFT; #520 OWNER-rule comment 7044318943 unchanged. New executor source globally blocks any cached PASS ACK when any unrelated ledger PENDING remains; added explicit no-helper/no-ACK regression. Fixed source+test changes in commits 977445bef61bf493135b5c48687232fad08d6c5b and 16f3cd53a002d44ae09803df34b0e7d02ce41591.
**Evidence:** isolated manual-copy Python decision microtests 6/6 PASS (NOT exact-head pytest or official CI). First-party connected MCP is v0.1.88, NOT original LAB 0.1.186; its source-preflight for runner-mcp returned INVALID_ARGUMENT, so no invalid-origin test was started. Public raw source acquisition for local container blocked; exact PR suite remains NOT_ATTESTED.
**No changes on server:** original NNP/userns/PID, helper, systemd, Incus ACL, six guests and rollback unmodified. No new rootactor permission approval and no ACL grant approval. No GitHub Actions run started. Source PR still DRAFT; #520 OPEN.
**Next:** qualify exact PR-head isolated test source via existing first-party control path, run targeted regression suite and review. Do not merge, install or grant without independent gates and explicit owner approval.

<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=2bff8c93c40c4408f059a3c6d71f869322987373d0ca82741943f08c16932066 bytes=1241 -->
## 2026-11-20 — #520 draft #1040 root-owned IPC and post-action peer revalidation (SOURCE ONLY)

Owner instruction and evidence: [canonical #520 progress](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7046409564).
Latest source-only design owns the new systemd IPC inode as **root** with mode 0660 and the original owner PRIMARY GROUP; real target GID mapping/permissions NOT ATTESTED. Root actor rechecks original pid/cgroup/NNP/CapEff/Groups before and after fixed revoke under locked ledger, distinguishes replay journal and rejects stale ACL ACK, short read/write, crash/PENDING and foreign peers.
20 static repo-contract checks passed; exact-PR-head CI/Python pytest and real systemd canary NOT RUN/NOT ATTESTED (no workflow runs visible on queried head). Synthetic isolated Linux SO_PEERCRED and AF_UNIX base xattr semantics passed but are NOT LAB evidence. CI source download to sandbox unavailable; no remote-shell substitute.
LAB previously proven original v0.1.186/rollback reserved; no new service, Incus, ACL, userns/NNP, A7/Q7 or guest mutation. PR DRAFT; no merge/deploy. Distinct owner approval needed before installing any new host-root executor; separate approval for real ACL grant/revoke. #520 OPEN.

<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=2abec6b27d216dec6bbe6dc23dd47722b14be96f39781d0be69323f1f1abe592 bytes=1348 -->
## 2026-11-20 — #520 opvolging PR #1040: gecorrigeerde bron, GEEN productieactivatie

**Canonieke eigenaar:** [issue #520, bestaande voortgangscomment](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7046409564).
Een synthetische pytest-collectiefout door een verkeerd gekoppelde `parametrize` is in de bestaande PR opgelost.
Het vaste nieuwe AF_UNIX-client/socketpaar gebruikt nu een enkel path rechtstreeks onder root-beheerd `/run`; een servicebeschrijfbare tussenmap mag de serverack niet kunnen nabootsen.
Peer groeps-/capability-grens, ACL-generatiegevoelige replay-denial, onderbroken client-ACK en ledger-fsync zijn aangevuld met gerichte bronregressies.
**PR #1040 blijft DRAFT; exacte nieuwe CI ONBEKEND/NOT_ATTESTED.**
Een geïsoleerde syntactische systemd-analyse (niet op originele LAB) is PASS voor de twee templates, niet een root-/socket-/setfacl-/runuser-canary.
Originele server/fysieke versie, bestaande root-helper, Incus-ACL, gasten, NNP/userns en herstelbestanden zijn NIET GEWIJZIGD. Geen merge, service-installatie, grant of fysieke ACK.
Volgende stap: actuele exact-head CI en onafhankelijke securityreview, vervolgens afzonderlijke eigenaarstoestemming voor de nieuwe privileged unit/installatie; pas daarna gecontroleerde fysieke acceptatie. Een echte ACL-grant vereist een tweede aparte toestemming.

<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=f9f6c6cfcc05c1d9d4fe1e27413530724c11cc7b18a8604cf9724d82ddf58b51 bytes=1452 -->
## #520 — 2026-11-20: vaste host-root-aanroep, draft/veiligheidsgrens

**Hergebruik, niet herhalen:** oorspronkelijke AF-SVC-0003 0.1.186 en 0.1.185 rollback-kopie; geïnstrumenteerde `root_invalid`/UID-map+NNP-oorzaak; vaste geïnstalleerde roothelper, aparte operator no-op, exacte basis-ACL en geweigerde gewone gebruiker. Vandaag uitsluitend read-only fysieke root-executor-inventaris: onafhankelijke A7 systemd-tick is niet geschikt als generieke of Incus-aanroep en geen bestaande geschikte host-root-aanroep is fysiek bewezen. Geen bestaande service gewijzigd.

**Nieuw SOURCE ONLY:** [draft #1040](https://github.com/Blacksp1d3r/runner-mcp/pull/1040), kandidaat 0.1.188. Nieuwe, nog niet geïnstalleerde eenmalige systemd AF_UNIX root-executor gebruikt bestaande root-private helper/policy; alleen exacte actie, SO_PEERCRED, vaste unit/PID, duurzame fsync replay/ACK en alleen bounded output. Synthetische regressies/CI en onafhankelijke review verplicht; niet als live PASS beschouwen.

**Volgende eigenaarshandeling:** eerst bron-HEAD CI/testproblemen oplossen en beleids-/unitreview; daarna afzonderlijke expliciete toestemming voor root-installatie met root-owned bron-SHA, root-only ledger en uitsluitend vaste socket; oorspronkelijke MCP- en Incus-isolatie intact. Grant/revoke vergt latere aparte goedkeuring. Echte oorspronkelijke client no-op/replay/audit/rollback/host-reboot **NOT TESTED**. #520 OPEN. Geen herhaling A7/Q7/RF999.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=206d69ce76a1829c7451a97f35e641f7ab5984a14544a8852337919ca6acfce5 bytes=904 -->
## 2026-11-20 — #866 M6 vervolg na source-only fix

**Reeds gedaan, niet herhalen:** PR #1037 merged naar `main 277f7cfdcea3e31477c9350f15b0c357f2304283` (0.1.187; 7/7 CI PASS), sourcecontract voor 2+ systemd peers, zonder hostmutatie. Live oorspronkelijke 2 systemd / 4 cron. **Volgend onafhankelijk werk:** fysieke derde-rolcontrole pas na afstemming Q7/A7 en bewijs dat Agent Bus geen in-flight claim of onopgelost resultaat heeft; andere optie topology-heartbeat alleen na herstel van bestaand tunnel-healthcontract, primaire server als laatste vanwege grotere impact. Bij elke cutover actuele vierrollen-cronrollback, exact één rolautoriteit, proces/lock/ACK en originele systeemstatus apart bewijzen. Oude zesrollenrestore nooit blind terugzetten. Reboot en rollbackacceptatie blijven NIET GETEST. [Canoniek #866](https://github.com/Blacksp1d3r/runner-mcp/issues/866#issuecomment-7043888936).


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=c7ac2758f7bf3423e90fc1d909219977793f7ea358a7ca87900ed5c65969f34c bytes=1506 -->
## 2026-11-20 — #520 original live Runner-MCP 0.1.186, manual cutover PASS

- Exact merged candidate `9d393c06599d57093d8d02035ecd973052abbf9b` was independently installed in a distinct inactive 0.1.186 slot, then operator activated the **same** original LAB Runner-MCP user-systemd service with original listener and NoNewPrivileges preserved. The physical receipt reports `RMCP186_CUTOVER_PREFLIGHT=PASS`, `RMCP186_ROLLBACK_COPY=PASS`, `RMCP186_ACTIVE_VERSION=0.1.186`, `RMCP186_NEW_PID=106731`, `RMCP186_SERVICE_AND_PORT=PASS`, `RMCP186_NNP_PRESERVED=PASS`, `RMCP186_OLD_RELEASE_RETAINED=PASS`, `RMCP186_ROLLBACK_READY=PASS`, `RMCP186_CUTOVER=PASS`, `RMCP186_MCP_CALL_EXECUTED=FALSE`, `RMCP186_HELPER_CALLED=FALSE`. Prior 0.1.185 slot and byte-identical unit rollback copy retained; rollback NOT exercised. Canonical AIfordable AF-SVC-0003 topology update source PR AIfordable #924. [Physical owner proof](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7031772104).
- **Next:** at most one original-client authenticated `incus_qualification_acl_revoke` no-op on the serving 0.1.186 process, only after confirming existing three-row base ACL and owner negative access. Correlate one fixed `stage=admission detail=...` service journal record, preserving identical caller result. No rereun of standalone owner-user lstat PASS, no new sudo privilege path or systemd relaxation. The transport is still `unavailable` unless physical outcome proves otherwise; no VM/ACL mutation claimed.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=15fcd736c16cef6d3d200c02e640a7d64d3d233f79c583e7a7700ec229ae2708 bytes=1373 -->
## 2026-11-20 — #866 systemd-migratie handover na M5: 2/6 VOLTOOID

**Behouden live mixed mode:** `github-watcher` + `completion-watcher` user-systemd, beide enabled/active op fysieke eigenaar en onafhankelijk één proces per rolgroep; `server`, `topology-heartbeat`, `agent-bus-worker`, `fabric-agent-qualification` blijven cron. M5 owner-uitvoer: all gates PASS, alleen completion-cronregel verwijderd, oorspronkelijke rol-lock overgenomen, 265 notifier-deliveries behouden, vijfrollen-prestate-herstelreceipt behouden; `M5_CUTOVER=PASS_MANAGER_TRANSITION`. Nieuwe echte notificatie-ACK, fysieke reboot, reële rollback NIET GETEST. Topology blijft functioneel WAIT wegens ontbrekende bestaande tunnel-healthbinding; bestaande systeem-tunnel ongemoeid. Agent Bus en Fabric-kwalificatie zijn bij `execve` Runner-Fabric-processen (`agent-bus-run` / `agent-serve-qualification`): exacte hostmeting ziet één elk, niet foutief nul op de originele CLI-argv. **Volgende stap:** onafhankelijke functionele baseline en eigenaarscoördinatie voor een derde rol; bij rolgebonden rollback alleen de meest recente *vierrollen* crontab terugbrengen en nooit originele zesrollenbron blind herstellen. Verboden: algemene autostart-reconcile/install/remove en parallelle eigenaarwissel. [Canoniek #866](https://github.com/Blacksp1d3r/runner-mcp/issues/866#issuecomment-7031767899).


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=27700b1d9b9913e0cb38a06794ba550aac2a441282a22ffdbe9334a506d850d5 bytes=1750 -->
## 2026-11-20 — #520 exact admission subreason on existing MCP transport (0.1.186 SOURCE ONLY)

Owner-qualified original `AF-SVC-0003` runs 0.1.185 and recorded one authenticated `incus_qualification_acl_revoke` result `unavailable`, with the existing journal `stage=admission`; independent same-owner installed Python checks for all root-owned directory/helper stat conditions returned PASS. The latest repeated operator result is the **same** owner-user preflight and is not evidence of a new server or process-thread probe. No call success, privilege transition, ACK or VM action is claimed.

This candidate changes only the already-installed `incus_acl_cleanup_transport.py` gate: preserve the original fixed `sudo` argv and fail-closed public response; on admission denial log the first *bounded enumerated condition* privately (`caller_root`, one of four fixed directory-type/owner/writeability/inaccessibility classes, or helper file mode/type/link/inaccessibility). No raw stat values, paths, credentials, error messages or new root path. Regression tests cover conditions and that denied calls never invoke sudo. Version metadata aligned for 0.1.186; source-only PR, **not installed on original host**.

**Next useful action:** finish all exact-head official CI and merge only if green, then reuse the existing original-owner inactive installer and same-unit rollback procedure; obtain at most one bounded authenticated MCP result and its scoped journal subreason, not the prior repeated independent owner-user stat checklist. If status stays `unavailable` with an unchanged original NNP=1 process, handle only the pinpointed root cause or leave #520 open. The separately approved host ACL-helper and original 0.1.185 continue untouched.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=cb641a6e595e54204a4feaf7ec3161df2e1fc8dc149804a959bb0eedbdb6b44b bytes=1463 -->
## 2026-11-20 — manual original LAB Runner-MCP 0.1.185 LIVE; prior 0.1.184 rollback retained

**Operator-attended original target proof:** exact source-only candidate 0.1.185 at merged revision `f10919a1e789fd0302e5cb85bd1e296345ecca14` was independently installed in the existing private inactive release slot. Original service 0.1.184 stayed untouched during stage: `RMCP185_STAGED=PASS`, `RMCP185_ACTIVE_0184_UNCHANGED=PASS`. Then existing original user-systemd service switched once under the same manual operator path: `RMCP185_CUTOVER_PREFLIGHT=PASS`, `RMCP185_ROLLBACK_COPY=PASS`, `RMCP185_ACTIVE_VERSION=0.1.185`, `RMCP185_NEW_PID=105957`, `RMCP185_SERVICE_AND_PORT=PASS`, `RMCP185_OLD_RELEASE_RETAINED=PASS`, `RMCP185_ROLLBACK_READY=PASS`, `RMCP185_CUTOVER=PASS`, `RMCP185_INCUS_TOOL_NOT_CALLED=TRUE`. No automated A7, no new service or auth. [Physical owner receipt](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7030771622). AIfordable `AF-SVC-0003` is the single canonical infrastructure entry.

**Boundary:** This proves active 0.1.185 on original LAB with retained 0.1.184 previous release; it does not prove exercised rollback or functional Incus ACL MCP tool/ACK, which remains `unavailable` and is owner-deferred. Do not re-run the earlier 0.1.184/0.1.185 installs or mutate A7, Q7 or the protected instances. Continue later normal releases using same inactivate/stage/check/cutover with independent exact target evidence.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=a56f66985048cd49871f87cb189da49b8f6fdd9519ea5708e19a7bee05c69861 bytes=1958 -->
## 2026-11-19 — #520 original LAB OS isolation restored, managed MCP call still unavailable

- **Physical original-owner receipt:** original Runner-MCP 0.1.184 service was restored from experimental `NoNewPrivileges=no` to the original `NoNewPrivileges=true` after two authenticated original-client `incus_qualification_acl_revoke` attempts returned audited `unavailable`. The second attempt also failed with NNP=0; neither is execution/ACK proof. The one temporary service drop-in alone was removed and same original user-systemd unit restarted: `SECURITY_ROLLBACK_PREFLIGHT=PASS`, `SECURITY_ROLLBACK=PASS`, `NNP_RESTORED=1`, `RELEASE_0184_UNCHANGED=PASS`, `SERVICE_AND_PORT=PASS`, `ACL_UNCHANGED=PASS`, `OWNER_ACCESS_DENIED=PASS`. Exact fixed sudoers rule and original root-only helper remain installed; no new ACL grant, Incus or worker action. [#520 owner receipt](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7022774903).
- **Source/runtime boundary:** the original static user-systemd unit sets `NoNewPrivileges=true`, while the existing managed tool invokes an exact `sudo -n` command directly from inside that same process. NNP blocks setuid privilege gain. A temporary whole-service NNP=0 override did not restore the capability; no contemporaneous accepted sudo journal entry was observed for either failed MCP call. The `lstat(/proc/PID/root)` error was in a one-shot diagnostic; direct `/` preflight passed. Do not repeat the original 0.1.184 cutover, helper install, RF999 lifecycle, or MCP calls without a new bounded plan. Keep #520 OPEN.
- **Next:** qualify the original unit's effective process sandbox and the existing first-party privileged owner/actuator boundary without creating another daemon, relay, tunnel or auth system. Retain whole-service NNP=1; no general privilege waiver. Distinguish completed manual helper no-op from the still-unavailable managed MCP result. No production activation/ACK is attested.

<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=4b26da95cc075abeb7cddd4782e39663b514aeaaa5e4f50f56b671083f4c77f2 bytes=1222 -->
## 2026-11-19 — #520 real original LAB MCP 0.1.184 manual cutover PASS; fixed sudo/MCP call next

- Reuse physical owner [#520 cutover receipt](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7017588782): actual `AF-SVC-0003` user-systemd service switched from bound 0.1.38 to exact separately staged source `0c252eb8202f35c70d51aba155fb959d33c5b10b` / 0.1.184; new process and same listener PASS; old candidate and matching rollback drop-in preserved. Staging and cutover are **DONE, do not rerun**. No independent exercised rollback.
- Installed 0.1.183 root-owned fixed ACL recovery helper/no-op PASS remains reusable; no retest of helper installer, temporary ACL grant or #999 disposable VM lifecycle.
- One remaining first-party gate: root-owner independently admits only exact `/usr/bin/python3 -I -S` root helper argv for the service principal via existing sudo policy; verify visudo, old-baseline custody, and denied-by-default behavior. Then one authentic original-client zero-argument MCP invocation and negative socket access/ACL readback. No general sudo shell, new controller/relay/updater/auth, A7/Q7 or Agent Bus modification. `MANAGED_RUNTIME_INTEGRATION=NOT_ATTESTED`; #520 **OPEN**.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=44370c778746b7db051193e9d05b44216422956211b9b09667656d081fc84e0e bytes=1324 -->
## 2026-11-19 — #520 fixed root helper live no-op PASS; managed MCP tool 0.1.184 SOURCE ONLY

- Original operator installer checksum PASS; exact static `0500` root-owned helper and `0600` root-private policy INSTALLED, helper already-restored no-op PASS, socket/ACL unchanged, owner Incus access denied, original MCP service generation unchanged. Reuse [issue #520 receipt](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7015845039); **do not rerun installer or RF999**.
- [PR #1027](https://github.com/Blacksp1d3r/runner-mcp/pull/1027) merged source 0.1.184, exact fixed sudo command, parameterless authenticated MCP tool, bounded status/audit and synthetic negative tests; all exact-head CI SUCCESS incl. 5,016 tests and 108-tool catalogue. No original MCP update, no exact sudoers permission or managed call/ACK proved.
- Remaining single next gate: requalify original serving process/source and unchanged rollback under existing A7 owner, then approve only exact fixed OS helper command and test authentic original-client **no-op**; actual time-bounded revoke/grant test requires a separately approved bounded campaign. Until then #520 OPEN and `MANAGED_RUNTIME_INTEGRATION=NOT_PERFORMED`. AIfordable #227 customer job/ACK, Q7 and A7 remain owned elsewhere; do not create another management plane.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=ce4680d9a1e05073916ea89426f51b2afd66f74446216ae3c45ab418fa85f34d bytes=1227 -->
## 2026-11-19 — #520 latest correct helper 0.1.183; install gate remains WAIT

- **Reuse:** `0.1.182` original standalone root-helper source/CI is complete; later [#1025](https://github.com/Blacksp1d3r/runner-mcp/pull/1025) was merged `b8a87c5fb896fb986c6c75e657cfdc646ec7b949` as `0.1.183` to use the existing exact row-set ACL parser at final readback instead of order-sensitive text; official CI all SUCCESS. Installed helper source blob `3baad08259b67696796e80289f683ca1ca2ac66c` is currently GitHub source ONLY.
- **Physical original LAB operator receipt:** latest `RMCP520_ACL_CLASS=EXACT_BASE`, three base entries, no mask/named users/named groups, `RMCP520_NO_CHANGES=TRUE`; previous in-order `DIFF_STOP` was inconsistent but does not independently prove a permission change. Prior owner write-access denied and same MCP PID/startticks receipt remain valid, helper/policy slot ABSENT.
- **Next and sole open gate:** fixed root-owned 0500 code/0600 private binding installation on actual authorized host, current parent/Python/runtime/source and rollback checks, read-only + bounded no-grant test, and only then existing control-path integration. No generic sudo, new daemon/auth/controller, Q7/A7 or repeated RF999.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=bbfae7cd1d63cf09b9e5935c3ffc7f62ccdd76da097f9f82ac389063d2683f53 bytes=2749 -->
## 2026-11-19 — #520 root ACL helper source merged; target-only install gate still WAIT

- **DONE source:** Existing #520 PR [#1023](https://github.com/Blacksp1d3r/runner-mcp/pull/1023) merged `65f9dd9ced24c334e9ada06c830447862af0812a` for unique version `0.1.182`. Official head validation [#44472071082](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/44472071082) SUCCESS (4,990 tests/Ruff/demo/disposable Linux/build), clean Ubuntu [#44472070913](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/44472070913) SUCCESS and attribution [#44472070910](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/44472070910) SUCCESS; main helper blob and version readback done.
- **WAIT live:** The standalone zero-argument revoke-only helper is source-only. Actual root-owned 0500 executable and 0600 fixed private-binding installation, ownership/digest/runtime evidence, negative owner-ACL and rollback under original server authority are **NOT ATTESTED**. Do not expose generic privileged sudo/shell/MCP authority, grant socket ACL, restart worker, or claim #520 complete. Existing RF999 one-off ACL restoration already PASSED; no repeat VM test.
- **Next owner:** resolve only #520 target-specific original-host installation and managed capability integration through the existing control boundary, independently of concurrent #669/A7, Q7 and AIfordable #227 owners. No new inventory, daemon, updater or authenticator.

**#866 laatste overdracht — 2026-11-19:** **NIET** opnieuw #1003-bronwerk, disposable cron/systemd-regressie, algemene back-ups of oude zesrolleninventaris uitvoeren. Runner-MCP [#1003](https://github.com/Blacksp1d3r/runner-mcp/pull/1003) staat **MERGED** op `main aca5ba6059320da3c9dc5f96cca465b14eb232b7`, versie `0.1.181`, officiële [postmerge validation #44395827050](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/44395827050) SUCCESS. Bestaande A7 whole-crontab/zesrollen-restorer is **SOURCE ONLY**; **geen geattesteerde originele installatie of rollback**, dus `M3_RECOVERY=WAIT`, fysieke M3–M6 NIET GETEST. Volgende actor: bestaande [#669](https://github.com/Blacksp1d3r/runner-mcp/issues/669)-originele-host/herstelcustodian; onder eigen bevoegdheid actuele correcte service-owner, volledige cronbytes inclusief vreemde regels, werkelijk geladen vorige wheel/launcher en onafhankelijke restore-readback attesteren, daarna afzonderlijk daadwerkelijke taakreceipt/duurzame ACK en monitor-/writer-exclusiviteit. Onbekend = STOP bij live mutatie. Eigenaar-[#1004](https://github.com/Blacksp1d3r/runner-mcp/pull/1004) DRAFT niet overnemen. Geen A7, originele cron, systemd-user, productie of extra backup wijzigen. Status en criteria [#866](https://github.com/Blacksp1d3r/runner-mcp/issues/866).


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=faeace53ab6bdc6c9f16cfc008603ce5a170e61eb79e09fc0e92cd5cd48f7a5f bytes=2361 -->
## 2026-11-14 — #866 M3: onderbroken disable hervatten + strikt managed-cronblock (DRAFT, uitsluitend geïsoleerd)

**Testcode en bronwijzigingen op bestaande [draft PR #1003](https://github.com/Blacksp1d3r/runner-mcp/pull/1003), NIET op de originele server.** De read-only `assess_single_peer_migration_checkpoint` en `assess_single_peer_mixed_backend_status` herkennen nu aanvullend `peer_disabled_idle`: 5 originele cronrollen behouden, gepinde systemd-unit nog aanwezig maar **disabled/inactive**, MainPID=0, lock vrij, geen nieuwe ACK. Het zuivere `propose_single_peer_reconciliation` retourneert dan `REMOVE_EXACT_DISABLED_PEER_THEN_RECHECK`, altijd met `action_authorized=False`. Bij ontbrekend unitbestand, andere cronbytes, verkeerde status, PID, lock of ACK → STOP. De mixed-status parser eist exact `MAILTO=""` gevolgd door uitsluitend herkenbare cron-run-rolregels en weigert een extra PATH/SHELL/MAILTO/comment/andere schedule binnen het managed block, zelfs als een vervalste preview en waarneming onderling gelijk zijn.

**Echte disposable Linux test:** het bestaande GitHub-hosted/nonroot script onderbreekt de éénrolstest na `systemctl --user disable --now`, vóór unit-unlink. Een nieuw Python-proces kwalificeert bron, crontab, eigenaar/inode, disabled systemd-status, PID, lock en het eerder opgeslagen rollback-SHA opnieuw, verwijdert alleen het eigen test-unitbestand, herlaadt de user manager en herstelt exact de volledige 6rollen-plus-vreemde crontab. Bewezen op vorige CI-run: `M3_DISPOSABLE_INTERRUPTED_AFTER_DISABLE_CHECKPOINT=PASS` en `M3_DISPOSABLE_INTERRUPTED_DISABLE_RESUME_AND_EXACT_CRON_ROLLBACK=PASS`. Extra negatieve test na onderbreking: gewijzigde vreemde cronregel moet STOP zonder unit/cron-mutatie. Nieuwe bron-/unit- en fail-close-regressietests zijn op dezelfde PR-branch toegevoegd. **Exacte nieuwste CI staat apart te kwalificeren; niet vooruitlopen op resultaat.**

**GEEN productiebevoegdheid:** de test-only actuator blijft beperkt tot de disposable GitHub-hosted testomgeving. Generieke `autostart install/remove/reconcile` en A7 worden niet gewijzigd; géén merge/deploy/cron/unit/credential/Agent Bus/SQL-/updatewijziging op fysieke `AF-HOST-0001`. Originele hostidentiteit, actief wheel/proces, A7-callgraph, onafhankelijk werkresultaat+duurzame ACK en fysiek reboot/offlineherstel blijven WAIT.

---

<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=1229d1c6bcf73e19bd141af2292f6583f3bd6d04cf3bb97c7846ca5739bc8124 bytes=2957 -->
## 2026-11-14 — #866 M3 geïsoleerde rolgebonden hersteluitvoering, draft 0.1.175 (GEEN originele omschakeling)

**VOLTOOID: bron- en geïsoleerd uitvoeringsbewijs; NIET GEMERGED of op het origineel geïnstalleerd.** De bestaande [draft PR #1003](https://github.com/Blacksp1d3r/runner-mcp/pull/1003) bevat kandidaat 0.1.175 op branch `feat/866-mixed-role-readonly-contract-20261114`, geteste code-head `4d10d538a92a8327b4f9b1409e822e258487f4cf`. De bestaande `SinglePeerSystemdMigrationPreview`, `assess_single_peer_migration_checkpoint` en `assess_single_peer_mixed_backend_status` controleren een exacte zesrollenbron met vijf cronrollen plus één systemd-peer. `propose_single_peer_reconciliation` blijft **zuiver read-only**: alle voorstellen hebben `action_authorized=False`; algemene `autostart install/reconcile/remove` blijft mixed-mode blokkeren.

**Nieuwe ECHTE uitvoeringsproef, UITSLUITEND op GitHub-hosted disposable Linux:** de bestaande `scripts/qualify_systemd_user_lifecycle_ci.sh` voegt nu een streng afgebakende `recover_failed_peer`-testroute toe. Deze weigert alles buiten `GITHUB_ACTIONS=true`, `RUNNER_ENVIRONMENT=github-hosted`, non-root, RUNNER_TEMP en de exacte test-owned user-unit; controleert volle crontab, vastgelegde bron-unitbytes, owner/inode, MainPID, lock en synthetische ACK vóór wijzigingen. Na opzettelijke uitvoerfout: exact één `systemctl --user disable --now`, bewijs dat de PID/lock weg is, alleen het gepinde unitbestand verwijderen, `daemon-reload`, vervolgens de volledige oorspronkelijke cronbytes via `crontab -` herstellen met exacte readback. **Een gezonde worker** en **tussentijdse wijziging van een vreemde cronregel** worden vóór enige herstelmutatie geweigerd. Geen dubbele uitvoering of verlies van andere vijf rollen in de wegwerpproef. CI-marker `M3_DISPOSABLE_BOUNDED_SINGLE_ROLE_EXECUTOR_EXACT_ROLLBACK=PASS` en `M3_DISPOSABLE_BOUNDED_EXECUTOR_FOREIGN_CRON_DRIFT_DENIED=PASS` op exacte test-head; Ruff en 4.838 pytest, echte disposable systemd, clean Ubuntu en commit-attributie PASS. De vijfminutendemo werd op het registratiemoment nog afgerond.

**Failure Museum no-repeat:** een eerdere testharnasvariant probeerde bij een opzettelijk kapotte executable een nieuwe preview te renderen en werd terecht geblokkeerd door de bestaande `_validate_executable`. De test hergebruikt nu de vóóraf gepinde bron-/rollbackbytes; de productierenderer is NIET versoepeld. De extra nieuwe uitvoeringsroute is **uitsluitend CI-testcode, geen productie-API of algemene actuator**. De fysieke originele `AF-HOST-0001`, alle cron-/systemd-user services, A7/credentials, Agent Bus, SQL-relay en automatische updates bleven ongemoeid. Echt M3/M4/M5/M6 blijft WAIT op originele hostidentiteit, geïmporteerde wheel/PID/startticks/poort, externe A7-callgraph, eigenaar-/monitorcontract, onafhankelijke duurzame functie+ACK en boot-/offline-herstelproef; bron- of CI-PASS is daarvoor geen vergunning.

---

<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=13ee215d239f60bf62f6db7df9726fa679ca9dc4b19ef8e49ffcc3e8853f6360 bytes=3275 -->
## 2026-11-14 — #866 v0.1.174: bronauthentieke zesrollen-cron ↔ systemd-fases ↔ exact rollback op echte disposable Linux PASS

**VOLTOOID bron/M2 + voorbereidende M3; NIET originele M3-activering:** [PR #1000](https://github.com/Blacksp1d3r/runner-mcp/pull/1000), exact geverifieerde head `664e014cda839aeb00358b9a99c59745fb7ace8b`, is na drie officiële terminal-SUCCESS workflows **MERGED** als `main 2686f2ebc6f0d8e999b410cf35a04a1da6b46df6`; versie **0.1.174 uitsluitend GitHub-bron**, niet de fysiek geïnstalleerde versie. Officiële [validation 43586169404](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43586169404), [Clean Ubuntu 43586169460](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43586169460) en [attribution 43586169471](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43586169471) alle SUCCESS, inclusief **4.812 pytest**, Ruff, echte disposable nonroot `systemd --user`, schone installatie, vijfminutendemo en release-artifact.

**Gevonden en herstelde fout in v0.1.173:** een ‘consistent’ in-memory migratievoorstel kon ten onrechte een andere cronrol verwijderen of een externe cronregel veranderen, als de aanroeper dezelfde foutieve kandidaat als waarneming opgaf. De nieuwe pure `_exact_single_role_cron_delta` herleidt opnieuw dat exact één juiste managed `cron-run`-regel binnen het ene beheerde blok verdwijnt, **alle andere bytes identiek** blijven en executable plus config-dir van de geselecteerde cronrol exact overeenkomen met de gegenereerde systemd-`ExecStart`. Negatieve tests met aangepaste vreemde regel, andere verwijderde rol en extra regel geven fail-closed. Dit was een bron-/testbevinding, geen geconstateerde fysieke productie-uitval. Zie bestaande Failure Museum onder `docs/failure_museum/RMCP_866_CANDIDATE_DELTA_NOT_VERIFIED_20261114.md`.

**Nieuwe echte geïntegreerde CI-proef:** `render_cron_block` genereert exact zes brongebonden cronrollen plus een vreemde regel en schrijft die op een geïsoleerde GitHub-host in een echte gebruikerscrontab. `plan_single_peer_systemd_migration` en `assess_single_peer_migration_checkpoint` doorlopen alle zes fases tegen werkelijk `crontab -l`, de bron-gerenderde enabled unit, `systemctl --user`-status, werkelijke MainPID, geërfde `flock` en **synthetisch test-taakrecord**. Slechts één watcher wordt uitgesloten; na gecontroleerd stoppen en wissen van zijn testunit komt precies de volledige oorspronkelijke zes+vreemde crontab terug. Letterlijk `M2_DISPOSABLE_SOURCE_RENDERED_SIX_ROLE_PHASE_CHECKPOINT_ROUNDTRIP=PASS`, naast acht eerdere M2 PASS-markers. Dit is géén echt Fabric-ACK, productie-executor of fysiek rebootbewijs.

**M3–M6 fysiek GEBLOKKEERD / NIET GETEST:** geen enkele oorspronkelijke cronregel, managed unit, proces, A6/A7, Agent Bus, relay of automatische update gewijzigd. Eerst echte `github-runner` owner/UID, draaiende wheel/imported source, PID/startticks/kinderen/poort, volledige originele cronbytes, actieve cronreconciler en externe cron-afhankelijke monitors, A7-/offline-/reboot-rollback en **duurzaam echt werkresultaat+ACK** onafhankelijk kwalificeren. De zes oorspronkelijke cronrollen blijven actieve eigenaar. Het aflopen van M2-validatie maakt een fysieke omschakeling niet automatisch toegestaan.

---

<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=02ad19dbeeaf8a8bcb634099997e8e331311a4d16d6183a10b514913120075b7 bytes=2746 -->
## 2026-11-14 — #866 v0.1.173: alleen-lezen M3-fasecontrole weigert volledige cron-/unit-/procesdrift (CI PASS)

**VOLTOOID bron en CI, NIET fysieke M3-migratie:** [PR #998](https://github.com/Blacksp1d3r/runner-mcp/pull/998), exact gevalideerde head `786e7c1f2fa412008927f8a67b0baaac8c7386c2`, is **MERGED** als `main ede99e271983168d1f411ca31348b22d79c2f686`. Versie **0.1.173** uitsluitend bron. Officiële [Runner MCP validation 43584760593](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43584760593), [Clean Ubuntu 43584760565](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43584760565) en [commit attribution 43584760587](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43584760587) **alle terminal SUCCESS**, inclusief Ruff, **4.812 pytest**, echte disposable nonroot Linux `systemd --user`, vijfminutendemo en release-artifact. Eerste Ruff-fout uitsluitend twee tests-importformatregels hersteld op dezelfde PR-branch; nieuwe exacte PR-head volledig groen.

**Nieuw broncontract op reeds bestaande `plan_single_peer_systemd_migration`:** het zuiver in-memory voorstel bindt nu óók de exacte herstartbestendige `boot_unit_contents` aan de statische cron-`flock`-kandidaat; er wordt nog steeds geen managed-unit geschreven. `assess_single_peer_migration_checkpoint` beoordeelt **zes** afzonderlijke alleen-lezen fasen (`before_exclusion`, `ready_to_stage`, `staged_inactive`, `new_worker_ack`, `rollback_ready`, `rollback_confirmed`) tegen volledige oorspronkelijke of kandidaat-cronbytes, exacte bootunitbron/afwezigheid, enabled/active, proces-PID, lock- en nieuw functioneel ACK-signaal. Volledige cron-drifts (ook niet-beheerde regels), gewijzigde unitbytes, typefouten, status- of PID-afwijking, ontbrekende lock/ACK, en onbetrouwbaar gemuteerde preview geven fail-closed. Iedere uitslag — zelfs `consistent=True` — houdt `next_action_authorized=False`. Het zijn **door de aanroeper geleverde observaties**, dus geen echte host-/bron-/ACK-attestatie of toestemming voor uitvoering; geen systemctl, crontab of procesaanroep in deze functie.

**M3–M6 GEBLOKKEERD / NIET GETEST op het fysieke origineel:** De juiste `github-runner` owner, werkelijk geïmporteerde wheel/source en actuele proces-/poortgeneratie, originele crontabbytes, cronreconciler/externe monitorcontracten, gecoördineerde A7-/offline-/reboot-rollback en duurzaam functioneel ACK moeten fysiek en onafhankelijk worden bewezen vóór een echte rol-voor-rol switch. Geen productie-actuator/automatische rollback geïmplementeerd. De zes echte cronrollen, A6/A7, Agent Bus, relay, automatische updates, serverprocessen en managed unitmap zijn **niet gewijzigd**. De parallelle automatische-updateschat behoudt het eigenaarschap.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=f9277ea9da7375b3bbbbb5d15745ed443e1e048fbc6495788d8acda881675845 bytes=2558 -->
## 2026-11-14 — #866 v0.1.172: enabled peer crasht na user-manager-herstart; blijvend exact cronherstel PASS (disposable)

**VOLTOOID — bron + M2/voorbereidende M3-negatieve test, NIET originele productiemigratie.** [PR #996](https://github.com/Blacksp1d3r/runner-mcp/pull/996) exact geteste head `8ffee67d867233d55680f39f350d129dc5e36bbe` is MERGED naar `main bf4eb7be4ef4ab473ff055e31378c87303b7e08e` als source **0.1.172**. Officiële [validation 43583504538](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43583504538), [Clean Ubuntu 43583504553](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43583504553), [attribution 43583504611](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43583504611) **alle terminal SUCCESS**; Ruff, **4.795 pytest**, echte disposable Linux `systemd --user`, schone installatie, vijfminutendemo en release-artifact PASS.

**Nieuwe negatieve bewijsvariant:** de bestaande echte, `enable --now` geactiveerde en over de managerherstart heen succesvol herstartte bron-gerenderde lockende *test*-peer krijgt uitsluitend op een disposable GitHub-host een `chmod 000` van zijn nep-executable. Alleen zijn exact gemeten test-MainPID wordt beëindigd. De echte systemd `Restart=on-failure`-route levert `Result=exit-code`, `MainPID=0`, **geen vijfde werkrecord** en nog steeds exact de vijf onaangeroerde cronfixture-rollen plus vreemde regel. De test voert vervolgens `disable --now`, herstel testbinary, lock-vrijgave, verwijderen test-owned unit en `daemon-reload` uit; herstelt **exact de volledige oorspronkelijke zes+vreemde crontab**; herstart zijn user-manager een **tweede keer** en bewijst géén systemd-heractivering, géén extra uitvoer en ongewijzigde cronbytes. Exacte marker: `M2_DISPOSABLE_BOOT_PEER_CRASH_RESTART_FAIL_AND_PERSISTENT_CRON_ROLLBACK=PASS`; alle zeven bestaande markers blijven PASS.

**GEBLOKKEERD / NIET GETEST op fysiek origineel:** Het herstel wordt door de **test** aangestuurd; géén automatische productie-rollback, hostreboot, rolmigratie, duurzame werk-ACK of externe monitoracceptatie. Voor echte M3–M6 blijft gerichte verificatie nodig van originele `github-runner` service-UID, werkelijk geladen module/wheel/revisie, PID/startticks/children/poort, exacte volledige cronbytes, concurrerende supervisors/monitors, A7/offline/herstart-herstel, per-rol functionele ACK. Geen wijziging aan zes echte cronrollen, A6/A7, Agent Bus, relay of automatische updates. Niet alvast een disabled managed user-unit op het origineel plaatsen zolang cron daar reconcilet.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=a8caeacd80b99fab4c455f0d63ece22714e1799926f23cd79656ed7fa8856025 bytes=2729 -->
## 2026-11-14 — #866 v0.1.171: echt gegenereerde lockbehoudende boot-peer, disposable user-manager-herstart en exact cronherstel PASS

**VOLTOOID bron en echte disposable M2/voorbereidende M3-test; NIET originele productiemigratie:** [PR #994](https://github.com/Blacksp1d3r/runner-mcp/pull/994), exact geteste head `b910d506a47c4fca4c8fda797a3e9280e8bf22f8`, **MERGED** als `06ee4cb148ccb1ab03878fa70588d798ed02d331` en bronversie **0.1.171**. Officiële [validation 43582064047](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43582064047), [Clean Ubuntu 43582064027](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43582064027) en [commit attribution 43582064022](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43582064022) zijn **alle drie terminal SUCCESS**. Ruff, **4.795 pytest**, disposable non-root echte `systemd --user`, clean installer, vijfminutendemo en release-artifact PASS.

**Nieuw:** `render_boot_candidate_cron_peer_unit` is een **puur berekenende Python-functie**: zij hergebruikt byte-identiek de bestaande gevalideerde statische lockende peer (zelfde `autostart cron-run <role>`, geërfde `flock`, hardening, géén `Requires=runner-mcp.service`) en voegt enkel `[Install] WantedBy=default.target` toe. Er is **geen** nieuwe aansturingsservice, cron-write, systemctl-call of activeringsvergunning. Op de GitHub-hosted disposable Linux-testhost werden zes onschuldige `/usr/bin/true`-cronrollen + vreemde regel geplaatst, exclusief één watcher uit cron gehaald, die daadwerkelijk gerenderde kandidaat enabled en gestart, PID+werkrecord en enable-link bewezen, daarna **alleen de wegwerp-host haar user-manager** herstart en een nieuw manager-PID, worker-PID en volgend record bevestigd. Daarna nieuwe unit `disable --now`, vrijgave gedeelde lock, verwijderen test-unit, `daemon-reload` en **exact alle zes+vreemde cronregels** teruggeplaatst. Letterlijke marker `M2_DISPOSABLE_BOOTABLE_LOCKED_PEER_USER_MANAGER_RESTART_AND_ROLLBACK=PASS`; de zes eerdere M2-markers zijn eveneens PASS.

**GEBLOKKEERD / NIET GETEST:** Dit is echte *user-manager*-restart, **geen fysieke hostreboot**, geen productie-rollbacktransactie en geen oorspronkelijke M3–M6-activering. Echte `github-runner`-host/UID/actief imported wheel+procesgeneratie+poort, volledige crontabbytes, actieve cron-/systemd-/andere monitorconsumenten, A7/offline recovery, duurzame functie-/resultaat-ACK en exclusieve operatorcutover vereisen apart geldig live-bewijs. Geen systeemunit of zelfs disabled managed peer stagen op de originele unitlocatie zolang cron daar draait. **Geen wijziging aan de zes echte cronrollen, oorspronkelijke host, A6/A7, Agent Bus, relay, Fleet-updateketen of automatische updates.**

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=adec05d6e4e309e4715f0f20b6aca84c2e632b342ec7a9c48895be51bd81ff6d bytes=2589 -->
## 2026-11-14 — #866 v0.1.170: mislukte systemd ExecStart met exact zesrollen-cronherstel op disposable Linux PASS

**VOLTOOID bron/M2-negatieve test; géén originele M3-activatie:** [PR #992](https://github.com/Blacksp1d3r/runner-mcp/pull/992) is na exacte PR-head `8a3563950599967d461a4530628a2b411241c50c` en drie officiële terminal-SUCCESS workflows [validation 43580599925](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43580599925), [Clean Ubuntu 43580599941](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43580599941), [attribution 43580599936](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43580599936) **MERGED** als `main 5505343a4cf9ae9a33a6598e89d3e234075e9577`, source-versie **0.1.170**. CI had Ruff PASS, **4.794 pytest PASS**, een echte disposable nonroot `systemd --user`-unit, schone Ubuntu, vijfminutendemo en release-artifact PASS. Geen uitrol of productiehostmutatie.

**Nieuw onafhankelijk negatievepadbewijs op bestaande disposable-testhost:** de bestaande zes onschuldige `/usr/bin/true`-cronrollen inclusief één vreemde cronregel worden exact geplaatst, alleen de gesimuleerde `github-watcher` wordt uit crontab gehaald. De reeds daadwerkelijk door `render_inactive_cron_server_peer_unit` berekende static systemd-unit wordt uitsluitend met een `chmod 000` van de test-only nep-executable onuitvoerbaar gemaakt. Na `systemctl --user start` moet de werkelijke manager `Result=exit-code`, `MainPID=0` en geen extra taakrecord tonen. De test stopt de mislukte unit, verwijdert het test-owned unitbestand, herlaadt de user-manager, herstelt de nep-executable en exact **zes plus vreemde** oorspronkelijke cronregels; controle op behoud van vijf niet-geselecteerde rollen, byte-identiteit en cleanup is PASS. Letterlijke marker: `M2_DISPOSABLE_FAILED_EXEC_START_EXACT_CRON_ROLLBACK=PASS`. Alle vijf voorgaande M2-markerproeven blijven PASS. Deze restore wordt door de **test** georkestreerd; er bestaat nog geen productie-autotransactie.

**OPEN/GEBLOKKEERD:** M3–M6 echte fysieke `github-runner`-migratie: actuele host/service-UID, echt draaiende wheel/imported modules, rol-PID/startticks/children, poort, exact originele cronbytes, cron-/user-unitconflict, externe monitorconsumenten, functioneel resultaat+duurzame ACK en originele A7-/offline reboot-rollback. Staging van een zelfs inactieve managed unit op het origineel kan cron-reconcile blokkeren; geen enkele oorspronkelijke cronregel, A6/A7, Agent Bus, relay of automatische update gewijzigd. De onafhankelijke automatische-updateschat blijft eigenaar van die keten.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=8248f90397ee02d2d7f68c7d0fe7420e5db8f5aebdeab2dc790b82aa1f8b4cf7 bytes=2906 -->
## 2026-11-14 — #866 v0.1.169 geïntegreerde zesrollen-cron + echt gegenereerde systemd-peer: disposable PASS

**VOLTOOID op bestaande GitHub-hosted disposable Linux; geen productiecutover:** [PR #990](https://github.com/Blacksp1d3r/runner-mcp/pull/990) met exact gevalideerde head `8910d3716fc277badda05bc48ef513eb9c1c55d6` is **MERGED** op `main 120b28e0b068d8230bf5a31e662f1ec805e54949`. Officiële [Runner MCP validation 43579198174](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43579198174), [Clean Ubuntu installer proof 43579198173](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43579198173) en [commit attribution 43579198238](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43579198238) **terminal SUCCESS**; Ruff, **4.794 pytest**, echte `systemd --user`, vijfminutendemo, schone installatie en release-artifact PASS. Versie 0.1.169 is uitsluitend GitHub-bron en testartifact, **niet** originele hostruntime.

**Nieuwe gezamenlijke M2-acceptatieproef:** De bestaande `scripts/qualify_systemd_user_lifecycle_ci.sh` gebruikt één non-root GitHub-hosted Linux-testuser met vooraf lege crontab, uitsluitend zes onschuldige `/usr/bin/true`-fixture-rollen en één vreemde regel. Met alle zes regels in de werkelijk geïnstalleerde testcrontab bezit een nep-watcher de echte `cron_autostart.run_cron_component`-lock via overgeërfde `flock/execv`. `systemctl --user start` van de daadwerkelijk door `render_inactive_cron_server_peer_unit` gegenereerde static-unit maakt bij die lock **geen tweede PID/werkrecord** en blijft `inactive`; een succesvol startcommando geldt niet als ACK. Daarna verdwijnt alleen die ene testcronregel: vijf rollen en de vreemde regel blijven exact. De oude worker wordt gedraind, dezelfde static-unit start met één nieuwe `MainPID` en bewijsrecord. Bij mislukte functionele toelating stopt de test de nieuwe rol, verifieert vrije lock, verwijdert het test-owned unitbestand en herlaadt systemd **vóór** exact herstel van de originele zes cronregels plus vreemde regel. Geen extra unit, cronregel of werkproces op de oorspronkelijke server. Letterlijke CI-marker: `M2_DISPOSABLE_SIX_ROLE_RENDERED_PEER_EXCLUSIVE_SWITCH_AND_ROLLBACK=PASS`.

**Fysieke M3–M6 nog OPEN/WAIT:** Echt `github-runner`-/`gha-runner`-UID/role-to-source/wheel/PID/child/poort/generatiebewijs, origineel volledige cronbytes, gedeelde lock/uitsluitingsclaim, managerconflicten, onafhankelijke originele A7/herstart-/offline rollback en echte functionele result+duurzame ACK blijven per rol te kwalificeren. De oorspronkelijke zes cronrollen en A6/A7/Agent Bus/relay/automatische updates zijn bij deze bron-/CI-test **niet aangeraakt**. Zet geen zelfs inactieve managed-unit op de originele user-unitmap en gebruik geen full-set `autostart install/remove/reconcile` voor één rol. De bestaande automatische-updateschat blijft zelfstandig eigenaar van die keten.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=aaaed2e0739fcd59d87addebe59e14f530bec52f5b76345982de70febe318ea0 bytes=3066 -->
## 2026-11-14 — #866 ECHT gegenereerde systemd-peer vs overerfde cron-flock: real disposable PASS; source 0.1.168 MERGED

**VOLTOOID bron/M2 CI, niet originele productie:** [PR #988](https://github.com/Blacksp1d3r/runner-mcp/pull/988) sourcehead `e9567250576a3c6b75867ee90d8fdea305c35b4e`, officiële [validation 43577673346](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43577673346), [Clean Ubuntu 43577673291](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43577673291), [attribution 43577673286](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43577673286) **allemaal terminal SUCCESS**. De pytest-suite **4.794/4.794 PASS**, Ruff, echte disposable systemd-user, vijfminutendemo, release-artifact en schone Ubuntu PASS. **MERGED main `e51b2bfc51794dff61ddb9f4fcffdf79bbae1602`**, package/discovery/runtime 0.1.168 exact bronreadback PASS. Niet als actuele fysieke `github-runner` installatie claimen.

**Nieuwe échte source-renderer integratie op alleen bestaande disposable Linux-host:** huidige `scripts/qualify_systemd_user_lifecycle_ci.sh` gebruikt enkel GitHub-hosted, nonroot systemd PID1 met eerder bewezen pre-existing cron-denial en eigen EXIT cleanup. Onder uniek `RUNNER_TEMP` een tijdelijk bronvenv, nep-`runner-mcp` zonder geheimen/netwerk en private config; neprol dispatcht **de echte `runner_mcp.cron_autostart.run_cron_component`** en het echte `fcntl.flock`/overgeërfde `execv`. De **daadwerkelijk uit `render_inactive_cron_server_peer_unit` geproduceerde** static `runner-mcp-github-watcher.service` draait via precies datzelfde argv; geen `Requires=runner-mcp.service`, geen `[Install]`, uitsluitend op test-user-unitmap. Teststart bij bezette lock resulteert in **geen tweede rol/PID/startrecord** en eindigt `inactive`. Na beëindigen/wachten op oude test-worker, lock read-only vrij, laat dezelfde systemd-unit exact één nieuwe `MainPID` en extra startrecord zien; daarna stop, MainPID=0, lock vrij, geen enabled unit of andere crontab. Exact job-output **`M2_DISPOSABLE_REAL_RENDERED_PEER_AND_SHARED_CRON_LOCK=PASS`** plus vorige drie PASS-markers incl. zesrol-schedulerrollback. Geen nieuw servicebeheer of testhost.

**Vervolg-gates M3–M6 blijven NIET GETEST op oorspronkelijke host:** de oude echte zes cronrollen blijven ongewijzigd. Een `systemctl start` met lockconflict kan SUCCESS melden terwijl unit `inactive` wordt; service-start is NOOIT functioneel ACK. Voor fysieke rol-voor-rol-cutover eerst actuele host/UID/imported wheel/port/procesgeneratie en huidige exacte cronbytes, onafhankelijke unitfile-conflict- en externe-managercontrole, enige old worker plus children drain, exacte rollback / A7 herstel en eerste echte same-campaign result+duurzame ACK kwalificeren; geen `autostart install/remove/reconcile` full-set voor een rol, geen inactieve managed unit naar originele `~/.config/systemd/user` zolang cron reconcilet. **GEEN** fysieke productie-activatie/update/cron-delete, geen wijzigingen Agent Bus/A6/A7 en deze #866 baan blokkeert de zelfstandige automatische updates niet.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=b94ad166dbe3acc6d5ba1c44fb51b3fc6279133d816fc3c993ef99fdefd421c3 bytes=3091 -->
## 2026-11-14 — #866 zes cronrollen → vijf cron + één systemd → exact herstel REAL DISPOSABLE PASS, v0.1.167

**SOURCE/CI VOLTOOID, NIET FYSIEK ORIGINEEL:** [PR #986](https://github.com/Blacksp1d3r/runner-mcp/pull/986), exact geteste head `64b85fef834d65e0f2bba9030e89d30a8349a415`, official [validation 43576189820](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43576189820), [Clean Ubuntu 43576188742](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43576188742), [commit attribution 43576188746](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43576188746) **ALLE TERMINAL SUCCESS**. De volledige Python-testsuite (4794/4794), Ruff, releasepoort, schone Ubuntu, echte geïsoleerde systemd-user, vijfminutendemo en release-artifact opnieuw PASS. **MERGED/main `aff9ce6863d780c04b8685a66540fb9bdae4f1a3`**, bron/discovery/runtime **0.1.167** teruggelezen. Geen originele hostdeploy of unit/cron-activatie.

**Eigen bestaande testinfrastructuur uitgebreid, niet verdubbeld:** `scripts/qualify_systemd_user_lifecycle_ci.sh` draait **uitsluitend** op wegwerp-GitHub-hosted Ubuntu, eis `GITHUB_ACTIONS=true`, `RUNNER_ENVIRONMENT=github-hosted`, nonroot systemd PID1 en vooraf lege crontab. De bestaande echte `systemd --user` test-unit en EXIT cleanup worden hergebruikt. De test maakt precies zes **onschuldige /usr/bin/true** cronregels in een managed-markerblok en één vreemde cronregel, vergelijkt echt `crontab -l`; sluit uitsluitend één gesimuleerde `github-watcher` uit, leest vijf overgebleven rollen plus exact vreemde regel terug; start één bestaande niet-enabled test-owned systemd-`sleep`-unit en leest echte `MainPID>0`; stopt die unit, leest `MainPID=0`, herstelt daarna de **volledige oorspronkelijke crontab exact**, verifieert zes rollen terug en ruimt alleen tijdelijke testtoestand op. Letterlijke CI-bevestiging: **`M2_DISPOSABLE_ONE_OF_SIX_CRON_TO_SYSTEMD_AND_FULL_ROLLBACK=PASS`**, plus eerdere `M2_DISPOSABLE_CRON_TO_SYSTEMD_TO_CRON_ROUNDTRIP=PASS` en `M2_DISPOSABLE_ACTUAL_SYSTEMD_RESTART_AND_UNIT_ROLLBACK=PASS`. Dit is een echte OS-scheduler/rollbackproef met synthetic role executables, **niet** een echte zesrollen functie/ACK- of rebootacceptatie.

**Afzonderlijke grenzen M3–M6 blijven OPEN:** bron 0.1.167 niet bewezen geïnstalleerd/ingeladen op fysieke originele `github-runner`; actuele originele zes echte role process-PIDs/children en locks, exact werkelijke crontabbytes, eigenaar/private permissies, externe cron-consumenten, geen dubbelrol, A7 originele boot/revert, dezelfde updatecampagne-result+ACK, per-rol functionele activiteit en werkelijk fysieke herstartproef **NIET GETEST**. Oude fysieke :8000 en on-disk 0.1.88 baseline blijft historisch herbruikbaar, maar geen moderne imported-source-autoriteit. **Geen productiecron/systemd-cutover, geen unit op originele `~/.config/systemd/user` plaatsen (zelfs disabled managed marker blokkeert reconcile), geen volledige `autostart install/remove/reconcile` voor een enkele rol.** #866 vormt GEEN extra blokkade voor zelfstandig A7/automatische-updateswerk.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=69b3b87c99164aa0d91a51599376caeb2b81d985b5ef85f8de669c92ca066364 bytes=2882 -->
## 2026-11-14 — #866 v0.1.166 lockgedeelde inactieve systemd-nevenunit SOURCE MERGED; fysieke M3–M6 WAIT

**VOLTOOID SOURCE/CI; GEEN LIVE ACTIE:** [PR #984](https://github.com/Blacksp1d3r/runner-mcp/pull/984), exacte oorspronkelijke PR-head `7ce1ae8b6cb74b291d4be59172eaf8b6453269c8`, drie officiële workflows terminal **SUCCESS**: validation [43575111102](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43575111102) incl. **4794/4794 pytest**, echte Linux cross-`execv` `flock`-proeven voor 3 belangrijke rollen, Ruff, geïsoleerde bestaande echte systemd-user-cyclus, vijfminutendemo en artifact; schone Ubuntu [43575111055](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43575111055); attribution [43575111040](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43575111040). **MERGED `main eca7330b1c2a2bef77f1911a305623d5985dddba`**, pakket-/runtime-/discoveryversie **0.1.166**, daadwerkelijke bronreadback PASS. Niet werkelijk geïnstalleerd/geactiveerd op de oorspronkelijke server.

**Eén gerichte bronfix, geen tweede scheduler:** vorige `render_inactive_cron_server_peer_unit` gaf `ExecStart=<exe> --config-dir <config> <component> run`. Daardoor zou de systemd-kandidaat de oude `cron_autostart.run_cron_component`-flock omzeilen en met een nog actieve cronworker dezelfde rol uitvoeren. De bestaande **alleen-berekenende** migratiekandidaat gebruikt nu exact dezelfde `<exe> --config-dir <config> autostart cron-run <component>` als de oude cronwrapper; dezelfde owner-private `autostart-<component>.lock` wordt via `execv` aan de daadwerkelijke rol overgeërfd. De oorspronkelijke `run_cron_component`, normale systemd-user-multirole-installatie, alle zes cronregels, updateketen, Agent Bus en A7 blijven **ONVERANDERD**. Het pure `plan_single_peer_systemd_migration` verwerpt expliciet onbeschermd/direct-ExecStart, bewaart volledig rollback-crontab + SHA en retourneert `cutover_authorized=False`.

**Belangrijke limiet:** bij een bezette lock retourneert `cron-run` 0 zonder de rol te starten; deze statische unit kan dan `inactive` worden en start niet vanzelf opnieuw. Een geleverde kandidaat, afwezigheid van lock, status `active` of eerdere Linux proces-/bron-test is **GEEN** functioneel origineel rol-/proces-/client-ACK-bewijs. Exact huidige oorspronkelijke rol/child-PID, UID, actieve geïmporteerde bron/wheel, cronbytes, bewaarde echte herstelbron, exclusieve switch, poststartfunctie, A7 zesrollenrollback en dezelfde UPDATE ACK blijven onafhankelijk OPEN. De statische, managed-marker unit mag ook disabled **niet** in de live originele `~/.config/systemd/user` worden gestaged, omdat deze de bestaande cron-reconciler kan blokkeren. **Eerst disposable exclusieve één-rol omschakel- en rollbackproef; M3–M6 niet getest, geen productiebevoegdheid**. #866 is geen extra gate voor de afzonderlijke automatische updates.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=4b08d90cd434a9f2b67f44d8a2bfb1b273bc6c6dc59a01a2e6d86be8867f01a2 bytes=2976 -->
## 2026-11-14 — #866 beperkte cron→systemd herstel-preview 0.1.165 SOURCE/CI GEMERGED, originele M3–M6 OPEN

**VOLTOOID bron / GEEN LIVE OMSCHAKELING:** [PR #982](https://github.com/Blacksp1d3r/runner-mcp/pull/982) exact geaccepteerde head `3ae16aea769fe696bb441881cc92caf1c65f16ec`; alle drie officiële workflows TERMINAL **SUCCESS**: [validation 43573158496](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43573158496) incl. 4790/4790 pytest, Ruff, echte geïsoleerde systemd-user lifecycle, schone vijfminutendemo en artifactbuild; [Clean Ubuntu 43573158445](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43573158445); [commit attribution 43573158447](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43573158447). **MERGED main `c347cec9f0e9284d362a9e74875d9a4649cf98ea`**, package/registry/runtime **0.1.165** en nieuwe bron op main exact teruggelezen. GitHub releasebron **NIET** als fysieke originele installatie claimen.

**Nieuw hergebruik in de BESTAANDE `autostart.py`:** `plan_single_peer_systemd_migration` combineert `plan_single_role_cron_exclusion` (#973, v0.1.159) en `render_inactive_cron_server_peer_unit` (#974, v0.1.160) zonder unitwrite, crontab-write, subprocess, activatie of parallelle manager. Exact read-only `AutostartMigrationPlan(PLAN_ONLY)` vereist, control/server/tunnel uitgesloten, oude volledige bytegetrouwe crontab als rollback plus SHA256 bewaard; kandidaat schrapt slechts één cronrol en bevat exact één statische nevenunit zonder `Requires=runner-mcp.service` en zonder `[Install]`. Vijf positieve nevenrolscenario's en elf fail-closed scenario's; geen nieuwe scheduler, relay, updater, registry of autoriteit. `cutover_authorized=False` ALTIJD. De kandidaat-unit is **uitsluitend geheugenbytes** en mag ook uitgeschakeld NIET in `~/.config/systemd/user` op originele host worden geplaatst: bestaande `has_managed_user_units()` en cron-reconcile zouden de andere vijf rollen kunnen hinderen.

**NIET GETEST/GEBLOKKEERD voor fysieke M0/M3–M6:** exacte actuele oorspronkelijke crontabbytes, alle zes echte rol-/proces- en PID-lockgeneraties, werkelijk geladen source/wheel/issuer, beheerde user-unit coexistentie, authentieke original-host boot-/rollbackproef en dezelfde echte updatecampagne-resultaat + duurzame ACK. Bestaande originele `github-runner` owner/poort/PID/on-disk 0.1.88 historisch PASS blijft herbruikbaar maar vervangt geen live imported-source-readback. `0.1.165` niet live geattesteerd; A7-actor/ACK en productie-update blijven onder eigen zelfstandige updatechat. **Verbod op bulk `autostart install/remove/reconcile` voor een enkele rol blijft gelden.** De onafhankelijke automatische updates worden door #866 niet geblokkeerd en zijn niet gewijzigd. Volgende gerichte M3-ontwikkeling: exclusieve één-rol schedulerhand-off met echte old-process/lock/cadence/pid-state, host-readback en bytegetrouwe rollback, eerst disposable Linux; daarna afzonderlijke fysieke toelating.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=e69952e2b56eb03003d8cd399058378485b64770f2e1ba0e95c87de8fcb30e40 bytes=3076 -->
## 2026-11-11 — #341 Runner-MCP 0.1.164 dubbele managed-supervisor preflight SOURCE MERGED; originele productie WAIT

**SOURCE VOLTOOID — NIET HERHALEN:** [Runner-MCP PR #980](https://github.com/Blacksp1d3r/runner-mcp/pull/980) exact geteste head `79fcb036d4aa58ff5afd06382a97046537941dab`, official [validation #43001648400](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43001648400), [Clean Ubuntu #43001648332](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43001648332) en [commit attribution #43001648186](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/43001648186) **ALLE TERMINAL SUCCESS**. Source squash **MERGED `a63fc8ec423733153df7b3a06758bac71bfe2aeb`**, GitHub-main en packageversie **0.1.164** exact gecontroleerd. De volledige Python-/Ruff-regressies, echte disposable systemd-user, schone Ubuntu-installer, release-reservering, vijfminutendemonstratie en artifactbuild zijn geslaagd.

**GERICHTE VERBETERING:** al bestaande v0.1.163 managed cron/systemd-user SERVER-preflight werd uitsluitend bij `start()` gecontroleerd. Gedurende asynchrone bron-sync, lint/tests en wheel-staging kon de manager daarna verdwijnen. De bestaande `_restart_ready()` wordt nu **opnieuw** geraadpleegd ná de wheel/baseline-seal en onmiddellijk vóór `begin_transaction`. Verloren/inactieve/onleesbare manager → bounded `restart_supervisor_unavailable`, geen install-transactie/wheel-installatie/restartmarker, bestaand pre-install source-rollbackpad behoudt de baseline. Nieuwe negatieve test simuleert verlies ná geslaagde unit-test voor zowel cron als systemd-user. Dit verkleint alleen het tijdvenster, garandeert geen manager-levensduur ná die hercontrole en is **GEEN A7-bevestiging**. Geen tweede updater, daemon, relayer of service.

**FYSIEKE GRENS:** originele `github-runner` owner `gha-runner` :8000 PID2202/startticks7503 fysiek geverifieerd 2026-11-11, originele `0.1.88` op disk/RECORD en bewaarde wheel/TAR-restore historisch PASS; NIET opnieuw testen zonder veranderde procesgeneratie. **0.1.164 NIET LIVE GEÏNSTALLEERD**; volledige werkelijk geladen wheel/source- en originele issuerbinding #669 OPEN; oorspronkelijke 4/4 A7-escrow, onafhankelijke boot-persistente zesrollen-restorer/rollback #943 OPEN; A6 echte exact dezelfde UPDATE-campagne-resultaat + duurzame originele ACK #942 OPEN (oudere disposable status-ACK is een andere scope). Verbonden Runtime/Fabric-continuïteit blijft `self_update_ready=false` / `fabric_continuity_status_configuration_unavailable`. **PRODUCTIE-UPDATE NIET GEKWALIFICEERD.** Geen ARM, SQL, cron-/systemd-cutover, source-activatie, backup, service of originele hostwijziging.

**SYSTEMD-MIGRATIE ONDER #866:** systemd-user blijft doel voor Linux; bestaande cron blijft actief totdat één rol per keer met originele UID, echt proces/poort, lock, functionele ACK en onafhankelijk rollbackpad aangetoond werkt. Het updatespoor blokkeert die aparte migratie niet en voert ze niet uit. Ontbrekende oude formele escrowbestanden worden zonder nieuwe concrete aanwijzing niet opnieuw gezocht.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=a40ddfd6c70167ce5249da094fc166101a1f7b466ad2376637048b0fde52f895 bytes=2695 -->
## 2026-11-11 — #341 managed update supervisor-preflight 0.1.163 MERGED; #866 systemd-user is doel, cron faseert uit

**SOURCE/CI VOLTOOID — NIET HERHALEN:** [Runner-MCP PR #978](https://github.com/Blacksp1d3r/runner-mcp/pull/978) exact geteste head `2d1694c89f509e287c931cd749da7636e3e45104`, validation [42999039044](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/42999039044), Clean Ubuntu [42999039016](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/42999039016), attribution [42999038791](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/42999038791) **alle drie SUCCESS**; squash **MERGED `58b0cafedd83bc22cb3a3a1cc65e5e2b65a0c229`**, originele GitHub-main exact gecontroleerd, package **0.1.163**. `SelfUpdateManager` hergebruikt de **al bestaande** 0.1.162 `managed_server_activation_status()` als read-only poort vóór `start()` een job mag maken, uitsluitend wanneer expliciet managed activation ingeschakeld is. Alleen één exacte beheerder van de MCP-SERVER, installed/enabled/active (cron of systemd-user) mag door; onbekend/inactief/ambigu/onleesbaar: **geen job/installer/restartmarker**. Statusvelden `managed_server_supervisor_ready/backend` zijn niet A7- of geladen-wheelbewijs. Bestaande niet-gemanagede reexec-route blijft ongewijzigd; nieuwe securitytests en werkelijke disposable systemd-test PASS. Er is geen tweede updater of service aangemaakt.

**EIGENAARSBESLUIT — SYSTEMD-FIRST:** [bestaand #866](https://github.com/Blacksp1d3r/runner-mcp/issues/866#issuecomment-6792825878) en aparte systemd-migratiechat zijn eigenaar van **gefaseerd cron → bestaande systemd --user** voor Linux-langlopers. Cron is uitsluitend tijdelijke compatibiliteit en wordt **per rol pas uitgeschakeld als de juiste systemd-processource, exclusieve rol-lock, poort, boot/rollback en herstel bewezen zijn**. Deze updatebron-PR migreert of installeert NIETS en mag geen cron uitbreiden. Black/Blacky/LAB/Windows zijn afzonderlijke doelen; Windows gebruikt Task Scheduler. De bestaande single-role cutover uit #866 nog niet live aanroepen; geen dubbele supervisorgeneraties.

**LIVE AFBAKENING:** originele `github-runner` owner `gha-runner` :8000 PID2202/startticks7503 fysiek 2026-11-11 dezelfde 0.1.88-generatie, on-disk versie/RECORD en historische wiel/TAR-herstelproef PASS. **0.1.163 is NIET geïnstalleerd**, actieve wheel/source-identiteit #669 NIET ATTESTED, A7 originele onafhankelijke zesrollenrollback/formeel 4/4-escrow #943 OPEN, originele A6 dezelfde UPDATE-result/ACK #942 OPEN. Geen originele process-, cron-, systemd-, backup-, ARM- of credentialmutaties. `PRODUCTION_UPDATE_AUTHORIZED=FALSE`. Bronacceptatie is niet productieacceptatie.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=9174af7ec80e8fe40a89f7c921b52fc1bc74c366a5c096cbddb9fb0de9014f03 bytes=3129 -->
## 2026-11-11 — #341 retained rollback-wheel SOURCE 0.1.161 MERGED/CI PASS; fysieke originele UPDATE WAIT

**SOURCE/CI VOLTOOID — NIET HERHALEN:** [Runner-MCP PR #975](https://github.com/Blacksp1d3r/runner-mcp/pull/975) exact geteste head `0a9aa301ea3f689eb8b8d7b8862a743ffbfd07e6`, volledige [validation CI #42982913614](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/42982913614) **SUCCESS** (Ruff/volledige pytest, release-reservering, geïsoleerde echte systemd, vijfminutendemonstratie en candidate-build), [Clean Ubuntu #42982883670](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/42982883670) **SUCCESS**, [attribution #42982911862](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/42982911862) **SUCCESS**; squash **MERGED `fcebbd34ce4c1764d663e8be4aecda6ecbfe95e4`**, GitHub `main`, packageversie `0.1.161`, bestaande bron `self_update_install.py` blob `e8cca9437e8493c157299ce49b360178b59cac45` en regressietests blob `00a25b89236d882cc986efc956bc70e714273112` exact herlezen. #973 v0.1.159 en #974 v0.1.160 waren reeds gemerged en zijn NIET overschreven. De eerste bronhead met v0.1.160 werd door de **juiste** release-reservering tegen #974 geweigerd; oorzaak vastgelegd in bestaand [#341](https://github.com/Blacksp1d3r/runner-mcp/issues/341#issuecomment-6790343266). Er is nooit geprobeerd de reservering te omzeilen.

**BESTAANDE WERKING HARDER GEMAAKT, GEEN NIEUWE ACTOR:** `SelfUpdatePackageInstaller.staged_wheel_sha256()` bindt het originele behouden baseline-wheel aan één `O_NOFOLLOW`-FD en vergelijkt dev/ino/mode/uid/gid/nlink/size/mtime/ctime vóór/tijdens/na hashen en tegen de originele pathname. Metadatawijziging met byte-identiek wheel en ontbrekende symlinkbescherming leveren veilig `None` op. Dit is een **lokale rollback-wheelseal**, geen bewijs van geïmporteerde Python-code of authentieke wheel-source op het originele proces.

**LAATSTE FYSIEKE OORSPRONKELIJKE #669 — HERGEBRUIKEN:** echte `github-runner` `gha-runner`, loopback :8000, Python3.12, PID `2202` + startticks `7503` op 2026-11-11 **SAME_GENERATION=TRUE** als 9-november op dezelfde fysieke machine; on-disk v0.1.88/RECORD en historische officiële wheel 131/131, originele escrow-/isolatierestore bestanden blijven PASS. De actieve in-memory wheel/source binding blijft **NOT ATTESTED**, geen herhaalde PID/wheel/backup-scan. De verbonden 0.1.88 MCP-tool geeft nog `active_artifact_digest=null` en `self_update_ready=false`. Bronversie 0.1.161 is **NIET fysiek geïnstalleerd**.

**VOLGENDE OPEN POORTEN:** oorspronkelijke #669 loaded source/wheel/issuer, #341 + Fabric A7 #943 originele onafhankelijk geïnstalleerde, boot-persistente zes-real-role-herstelactor en formele 4/4 escrow, Fabric A6 #942 authentieke exact dezelfde UPDATE-campagne voorbereidingsreceipt, uitval/herstel en originele requester terminal result + duurzame ACK. Afzonderlijk behaalde Black-noNIC runtime+hele-crontab rollback en originele A6-disposable runtime_status/ACK zijn NIET hetzelfde bewijs. `PRODUCTION_UPDATE_AUTHORIZED=FALSE`, geen oorspronkelijke server-/service-/cron-/back-up-/ARM-/credentialwijziging.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=7f397435d7a7ddcc67ab341758ff49f847eb1b790616eb43ae005a8890e93408 bytes=2401 -->
## 2026-11-11 — #866 één-rol cron→systemd BRON 0.1.159/0.1.160 MERGED; LIVE NIET GETEST

**SOURCE/CI VOLTOOID:** [PR #973](https://github.com/Blacksp1d3r/runner-mcp/pull/973), v0.1.159, exact-head `c25eaa34fe84a3c6ed2af8f224298a92603fb94a`, validation `42981553411`, clean Ubuntu `42981553376`, attribution `42981553386` SUCCESS; MERGED `cc736f79313b55bf24e80e70529e16fb394a7c41`. `cron_autostart.py` berekent uit de exact brongebonden originele managed crontab een kandidaat zonder één rol en bewaart de originele bytes, vijf andere rollen en vreemde cronregels. Positieve/negatieve regressies PASS; geen crontabmutatie.

**SOURCE/CI VOLTOOID:** [PR #974](https://github.com/Blacksp1d3r/runner-mcp/pull/974), v0.1.160, exact-head `01b0c38016e566dea80dcc2358e277d4d7d00878`, validation `42982220300`, clean Ubuntu `42982220320`, attribution `42982220314` SUCCESS; MERGED `3d53e11fe5decfb955cda7052ebd27689d6efb01`. `autostart.py` kan één statische kandidaat-nevenunit berekenen zonder `Requires=runner-mcp.service` (dat anders een tweede server naast de cronserver kan starten), zonder `[Install]`/`WantedBy`. De normale volledige installer en systemd-unitgraph blijven intact.

**CUTOVER WAIT:** reguliere `autostart install/remove/reconcile` handelt nog de volledige managed set af, niet één rol. Een zelfs disabled unitbestand onder de vaste user-systemd-directory voldoet aan `has_managed_user_units()` en kan cron-reconcile blokkeren. Nieuwe kandidaatbytes **niet op originele live unitlocatie plaatsen**. Nog open: exclusieve één-rol write/start/old PID-exit/rollback, werkelijke functionele ontvangst/ACK, originele boot/linger en cronafhankelijke externe monitors. De zes originele cronrollen en automatische updates blijven **ONAANGEROERD**.

**HISTORIE HERGEBRUIKT (NIET HERHALEN):** oorspronkelijke fysieke `github-runner` operatorcontrole 11 november: TCP8000, PID2202/startticks7503, zelfde generatie als 9 november, eigenaar/Python executable PASS; historische on-disk wheel v0.1.88 RECORD 131/131 PASS. In-memory geladen wheel/source/issuer is **NIET ATTESTED**. A7 bootpersistente echte zesrollenrollback/4-escrow en een echte updatecampagne-eigen ACK nog OPEN; de andere originele A6 disposable result+duurzame ACK is wel apart PASS. GitHub-bron 0.1.160 is niet live geïnstalleerd. #866 M3–M6 WAIT; onafhankelijke automatische updates mogen normaal voortlopen.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=1631e9bc263a1826daf132057aa662011a94fb102d1b1f1880e86c26cfaa92dc bytes=3625 -->
## 2026-11-11 — #669 originele github-runner :8000 PID2202/startticks7503 ONGEWIJZIGD PASS; volledig geladen wheel WAIT

**NIEUW ORIGINEEL FYSIEK BEWIJS — VOLTOOID, NIET HERHALEN:** eigenaar voerde het bestaande SHA256-gebonden Home1 PowerShell-script `RMCP669_originele_live_procesbinding_readonly_20261111.ps1` via vaste SSH-alias `runner` op de fysieke `github-runner` uit, als `gerard` met bestaand attended sudo root. De fixed read-only loopback/socket→owner→kernel-PID/startticks→Python-executable readback is `PASS`: `ORIGINAL_HOST_AND_OWNER=PASS`, `ORIGINAL_LISTENER_OWNER=PASS`, `LOOPBACK_TCP8000=PASS`, `LIVE_PYTHON_EXECUTABLE=PASS`, `LIVE_PROCESS_PID=2202`, `LIVE_PROCESS_STARTTICKS=7503`, `20261109_PID2202_SAME_GENERATION=TRUE`, `ORIGINAL_LIVE_BINDING_EXIT=PASS`, `NO_CHANGES=TRUE`. De eerdere 9-november fysieke `on-disk` v0.1.88/RECORD-broncontrole voor exact PID2202/ticks7503 is daarmee procesmatig **nog dezelfde generatie**; geen schijf-, wheel-, proces- of zesrolleninventaris herhalen zolang die generatie gelijk blijft. [Volledig origineel afgebakend bewijs #669](https://github.com/Blacksp1d3r/runner-mcp/issues/669#issuecomment-6789942780).

**AFBAKENING (NIET VERWARREN MET LOADED SHA):** dit bewijst de fysieke host, eigenaar, poort, Python-executable en processtartgeneratie, **NIET** dat de geladen `runner_mcp` Python-code-objecten 131/131 bij de historische officiële v0.1.88-wheel horen, noch onafhankelijke signature/source-revision/issuer-binding. De historische oorspronkelijke v0.1.88-wheelhash `4cfafb747aab16f1a6b8285873f86910ea4ff836ee3da68921dcb5ac74b23567` en 131/131 wheel→schijf-pariteit blijven geldig maar zijn geen in-memory attest. De A7 originele geïsoleerde herstel-TAR (3.614 files) is al PASS, niet de onafhankelijk geïnstalleerde boot-persistente zesrollenherstelactor. Geen ptrace, heap-scan of productieherstart om ontbrekend bewijs te simuleren.

**ACTUELE VERBONDEN MCP TOOLTEST (eigen scope):** `runtime_status` rapporteerde `version=0.1.88`, `installed_distribution_version=0.1.88`, `active_build_provenance_verified=false`, `active_artifact_revision=null`, `active_artifact_digest=null`, `self_update_ready=false`, `reply_source_host_verified=false`, `loaded_module_wheel_identity_verified=false`, `six_role_process_roster_verified=false`. Dit is de **verbonden procesreactie**, niet onafhankelijk tot de origineel fysieke PID gebonden. De huidige GitHub-main `serving_process_readonly.py`-CodeType-fingerprint uit reeds gemergde PR #913/#914 is SOURCE >= 0.1.128 en zit **NIET** in oorspronkelijke live 0.1.88; zelfs die deelhash is niet het hele wheel. De huidige `build_identity.py` geeft terecht `artifact_digest=None` zonder onafhankelijke bronherkomst. De bestaande open source-PR #965 voor Linux-procesfacts niet dupliceren en niet als geïnstalleerd bestempelen.

**VOLGENDE ECHTE GATES:** in bestaande #669/#341-keten de huidige actief ingeladen procesgeneratie onafhankelijk verbinden met echt authentiek wheel/source- en installer-/uitgeverreceipt; daarnaast A7 #943 vaste, zelfstandig boot-persistente originele zesrollenherstelactor + formele 4/4-escrow, en A6 #942 campagne-specifieke voorbereidingsketen en exact die UPDATE-result/duurzame ACK. De eerdere **afzonderlijke** A6 disposable `runtime_status` + originele-client ACK en Black no-NIC offline-runtimecrontab-rollback blijven PASS, **NIET** herbruikbaar als originele UPDATE-campagne-ACK/zesrollenrollback. `PRODUCTION_UPDATE_AUTHORIZED=FALSE`; originele `0.1.158` GitHub-bron/CI niet geïnstalleerd en geen update, ARM, service, backups, crontab of credentials gewijzigd.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=369fa563dbcec9b610d68a65ff559a1532517ad8d5e48e49dce7edd80a51c953 bytes=2976 -->
## 2026-11-10 — #669 originele wielcapturereceipt per inode: v0.1.158 SOURCE MERGED/CI PASS, LIVE WAIT

**DEFINITIEVE SOURCE-ACCEPTATIE:** [PR #969](https://github.com/Blacksp1d3r/runner-mcp/pull/969) exact PR-head `ad47733469184c470c91a390601e95a364eb708a`; officiële Runner MCP validation `42906852580` SUCCESS (Ruff, volledige pytest incl. adversariële swaptest, reserved version, echte isolated systemd, complete demo en candidate), Clean Ubuntu `42906852624` SUCCESS, attribution `42906852753` SUCCESS; squash MERGED `4de0625642542b2a743fed6faf448fc564e47e56` en huidige `main`+bronblob+versie 0.1.158 fysiek GitHub-readback PASS. PR-kandidaatartifact `13806575029` **UNAPPROVED / NO_INSTALL**. Deze wijziging geeft GEEN serving wheel-provenance en activeert GEEN automatische productieupdate.

- **Geschiedenis eerst:** officiële v0.1.88-wheel SHA256 `4cfafb747aab16f1a6b8285873f86910ea4ff836ee3da68921dcb5ac74b23567` is op 30 oktober reeds fysiek bewaard in bestaande `AF-SB-0002` op `github-runner`; op 31 oktober werd de originele complete v0.1.88-runtime/crontab SHA256 `b8c2003f169c52a60d9f7c43c3ed27324e95d173b612b17956cdbfa02a31aefe` volledig niet-dienend hersteld (3.614 bestanden, 510 directories, 3 links, originele Python-import PASS). Geen oude back-up of wheel opnieuw aanmaken of scannen. Zie [A7 #1650 fysieke restore](https://github.com/Blacksp1d3r/Runner-Fabric/issues/1650#issuecomment-6547553981).
- **Nauw afgebakende bronoorzaak:** bestaande `artifact_receipt_capture.capture_candidate_wheel_receipt()` leest ZIP met `ZipFile(wheel)` en opent hetzelfde pad pas daarna opnieuw voor `_sha256(wheel)`. Bij vervanging tussen beide lezingen kan de individuele modulemanifest uit oude ZIP komen en de SHA uit een nieuwe ZIP met identieke Python-modules; het oude `offline_artifact_receipt_preflight` kan dat niet onderscheiden. Dit is een bronrisico, **geen gemeld werkelijk serverincident**.
- **Beperkte correctie in BESTAANDE helper:** open één `O_NOFOLLOW`-descriptor; pin eigenaar/inode/link/mode/size/mtime/ctime vóór ZIP, lees ZIP én SHA256 via dezelfde descriptor, controleer na beide lezingen de oorspronkelijke inode én het actuele pad. Een vervanging of wijziging sluit de receipt fail-closed; de bestaande create-once/0600/fsync/publication-uncertain en negatieve vorige tests blijven ongewijzigd. Nieuwe regressie vervangt ZIP na ledenlezing door een wheel met dezelfde Python-bytes maar andere WHEEL-metadata, verwacht STOP/no receipt.
- **Beperkingen:** uitsluitend GitHub-versie `0.1.158` SOURCE MERGED/CI PASS; dit **is geen geverifieerde actieve wheel**, signing/issuer, alle zes rolidentiteiten, formele 4/4 A7-escrow, automatische echte zesrollenrollback, A6 voorbereide same-campaign-event of nieuwe update-ACK. Geen originele `github-runner`/Black/LAB-server- of dienstactie; de bestaande onafhankelijke A7-actor en overige backups blijven behouden. Geen tweede updater/journal/controller, geen Ed-productiesleutel.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=b1ff4063c3738e8c21aeb983def68774f6ce50f163df16eaa14255d83d13d2c6 bytes=2068 -->
## 2026-11-09 — UPDATE OVERDRACHT: #341 v0.1.157 SOURCE MERGED; AIfordable staging AUTO PASS; echte Fleet rollback/ACK nog WAIT

**NIET HERHALEN:** PR #967 exacte v0.1.157-bron, 4.734 pytest, Ruff, systemd, Ubuntu, 5-minutendemo, release-reservering en attributie alle SUCCESS; merge `b024cb565954f652ccd23c47a9f3a422210c2526` en origineel main readback PASS. Dit repareert de specifieke post-v0.1.155 tweede-cleaner race: één bestaande transactie, BEGIN/CLEAR onder dezelfde private `flock` en CLEAR uitsluitend met eigen job-ID. Geen nieuwe updater of controller. Testartifact 13694655946 is *alleen kandidaat*, niet productierelease of geïnstalleerde server.

**Ook aangetoond:** AIfordable automatische staginginstallatie op oorspronkelijke `github-runner` [42658567746](https://github.com/Blacksp1d3r/AIfordable/actions/runs/42658567746) SUCCESS, nieuwe immutable staging release `a77e6c...`, oorspronkelijke live SQL :8020 health 200 en Nginx-actieve configuratie eigenaar-read-only PASS. De A6 issuer-HTTPS locaties staan NIET in de actieve Nginx-configuratie; er was geen SQL/Nginx-herstart of SQL A6 POST/ACK. Fabric e1854806… release met 33 officiële assets gepubliceerd maar niet op originele host geactiveerd.

**KORTSTE VEILIGE VERVOLG:** geen extra source of herinstallatie zonder feitelijk nieuw defect. 1) alleen bij nieuwe procesgeneratie original-host Runner-MCP #669 loaded wheel/role-identiteit herbevestigen; 2) A6 #942 eerste echte Black-off-target journal/targetverlies, zonder nogmaals A6 guest credential/autostart/claim te testen; 3) A7 #943 bestaande autonome lokale actor op exact toegelaten doel en offline rollback bewijzen; 4) één gecontroleerde updatecampagne met originele requester terminale resultaatdigest + duurzame ACK; 5) fysiek readback van werkelijk nieuwe draaiende revisie. Correcte bevoegdheid/rollback en concurrerende Claude/Qwen/SQL rollen beschermen. Geen onnodige Nginx/SQL-activering enkel voor A6 fleetfase. [#341 bewijs](https://github.com/Blacksp1d3r/runner-mcp/issues/341#issuecomment-6746253673).

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=7ab45c7a6dca1f8c2aa052958ac5f632751d1026a6632ccf901bfbb23abd8b52 bytes=2645 -->
## 2026-11-07 — #341 hersteltransactie kan andere updater niet meer overschrijven: v0.1.155 SOURCE/CI MERGED

- **ACTUELE HOOFDBRANCH SOURCE**: [PR #964](https://github.com/Blacksp1d3r/runner-mcp/pull/964) exact PR-head `3aac20c8b8425c5fbde2e51fe57335ed2a92b8f3`, guarded squash MERGED `ecb5a52d3b6517c0787cbf2eafa924ca6ffcc2df`; zelfde SHA + versie `0.1.155` en gewijzigde `SelfUpdatePackageInstaller.begin_transaction` op originele GitHub `main` onafhankelijk herlezen. [Validatie 42358658671](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/42358658671) all 5 applicable jobs SUCCESS: Ruff/full pytest, echte disposable systemd, releaseversie-reservering, volledige vijfminutendemo, pas daarna immutable PR kandidaat-artifact ID 13568961752; [clean Ubuntu 42358658676](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/42358658676) SUCCESS, [commit-attributie 42358658624](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/42358658624) SUCCESS. 7/7 CI-controles SUCCESS. Main push validatie [42358919769](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/42358919769) **IN PROGRESS** op laatst gecontroleerd moment; geen terminal claim.
- **OORZAAK/OPLOSSING**: bestaande `begin_transaction` controleerde vooraf op afwezigheid maar gebruikte vervolgens `os.replace`; een tweede updater die tussen die twee stappen zijn herstelinformatie publiceerde, kon overschreven worden. De bestaandezelfde-map-transactie wordt nu atomair met `os.link(..., follow_symlinks=False)` gepubliceerd. `os.link` conflict/ongeschiktheid = FAIL CLOSED zonder `os.replace` fallback. Alleen de eigen .tmp wordt verwijderd; bestaande bestands-`fsync` en oudermap-`fsync` en 0600 blijven behouden. Twee nieuwe negatieve regressies: volledig geldig concurrerend record blijft byte-identiek en een niet-ondersteunde atomic-link faalt zonder nieuwe transactie. Geen tweede updater of scheduler.
- **FYSIEK NIET GEACTIVEERD**: actuele originele host `github-runner` Runner-MCP is volgens laatste onafhankelijk fysieke meting 0.1.88, dus nieuwe source-versie 0.1.155 is niet daarop geïnstalleerd. #669 originele ingeladen wheel/source/herkomst, #341 onafhankelijke rollback, Fabric A6 #942, fysiek autonome Black A7 zesrollen-herstel #943/#1650 en echte campagnegebonden oorspronkelijke-client terminal result + durable ACK blijven open. Black bestaande gast UUID, `ephemeral=false`, RUNNING is read-only PASS; dat bewijst géén zesrollenactivering. Claude/Qwen/SQL/producerende diensten en hostprocessen niet gewijzigd. Ed25519 blijft uitgesteld. Issuebewijs [#341](https://github.com/Blacksp1d3r/runner-mcp/issues/341#issuecomment-6704952029).


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=1226ca06f16f207a59a5682e1687dc45859645ab4d2d0df73d0a920a01b25fbe bytes=1792 -->
## 2026-11-07 — UPDATE SPOOR OVERGENOMEN: #963 v0.1.154 SOURCE MERGED, fysieke uitrol nog niet geautoriseerd

- Source exacte PR-head `47c437242e3f8074b7987f21a3804f1a174b7c6f` 7/7 GitHub-checks SUCCESS; merge `d58a4c685dd2468338ea3efc41d96c78261a7d54` rechtstreeks als `main` en gewijzigde `release-artifact.needs` teruggelezen. V0.1.154 is **GEEN geïnstalleerde serverversie**. [Main-push validation 42353688456](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/42353688456) nog actief bij laatst gecontroleerde readback; indien nodig terminal eindstatus later aanvullen.
- **Volgende kortste pad**: 1) dezelfde main-run terminal controleren zonder CI opnieuw te bouwen; 2) original `github-runner` serving wheel/process #669 + onafhankelijk eigenaar source/CI/host pin; 3) bestaande originele 0.1.88 nonserving archief/isolated import PASS van Fabric #943/#1650 niet opnieuw uitvoeren; wel echte eigen off-release boot-persistente A7-herstelactor op correct toegelaten zesrollen-testguest, autonoom no-NIC herstel en off-target A6 #942 valideren; 4) pas daarna begrensde proefupdate met echte oorspronkelijke-client resultaat+duurzame ACK en automatische rollback bij weigering; 5) installatie/actieve revisie opnieuw onafhankelijk meten. Andere Qwen/Claude/SQL-sporen geen wijzigingen.
- Connected MCP is `0.1.88`, `self_update_ready=false`, `reply_source_host_verified=false`; Fabric `host:local` is geen originele `github-runner` bevoegdheid. Keyless Release/source-custody en A7-bouwstenen bestaan; voeg geen tweede updater/journal/controller of nieuwe ED-sleutel toe. Exacte faalcode `fabric_external_target_inspect`: `INVALID_ARGUMENT` (request-ID NIET GETOOND), geen mutatie; bewijs in [#341](https://github.com/Blacksp1d3r/runner-mcp/issues/341#issuecomment-6704253024).


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=429ced025f80fa3cfe4ba059c4f714abb7ca6d323eb276b9cfa0c1f46a28a8ea bytes=1087 -->
## 2026-11-07 — #662 kandidaat 0.1.154: geen releasecandidate vóór clean demo en isolated systemd

- PR #962 bron 0.1.153 MERGED `f79f07e27b5af1d97c7019f298e42c5275af85f9`, eerste onafhankelijke main-run overlaptest `42351865566` **SUCCESS** ondanks volgende docs main commit; immutable candidate artifact ID `13566306042` aanwezig. Deze fix sluit wel lopende-CI-canceling maar niet GitHub native pending-queue-vervanging uit.
- Nieuwe beperkte patch: binnen bestaande `.github/workflows/validation.yml` `release-artifact.needs` nu `[validate, demo-smoke, disposable-systemd-user]`, zodat interne kandidaatcusto­d­y geen mislukt/afgebroken demo-/systemd-bewijs overslaat. Bestaande repo-test borgt dependency. Vier versies kandidaat 0.1.154. **Nog CI/merge af te wachten; geen nieuwe workflow/publisher**.
- Echte remote update vereist onverminderd correcte fysieke `github-runner` active wheel #669, independent owner pins, oude startbare release #341, echte off-target A6 #942, no-NIC A7 #943 en oorspronkelijke-client terminal result+ACK. No Qwen/Claude/SQL updates of ED key.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=6c8349fa56bf3af3d9f38893881424a9c5a56998e3c4e37e6820350f81b1b3c9 bytes=1178 -->
## 2026-11-07 — #662 0.1.153 MERGED; verifieer main-source-run over opvolgende docs push

- [PR #962](https://github.com/Blacksp1d3r/runner-mcp/pull/962) head `aa39aa72e65abc9e8be27d9672d5ce8c9e15e530`, validation `42351656313` (4708 pytest/Ruff/reservering/systemd/artifact/demo), clean Ubuntu `42351656367`, attribution `42351656262` alle 7/7 SUCCESS; MERGED `f79f07e27b5af1d97c7019f298e42c5275af85f9`. Twee bestaande workflows behouden in-progress `main` runs; PR-runs blijven latest-only. Geen nieuwe updater/relay/ED.
- Gedocumenteerd incident v0.1.152: exact shipping `4155e7f7219139603a167dbaa72abb84694c749b` main validation `42351052147` CANCELLED door docs push, ondanks candidate ID `13565557686`. V0.1.153 main source-run is actief bij documentatiepush; controleer na volledige CI of hij **SUCCESS** i.p.v. CANCELLED is. Op GitHub wachten/pending kunnen nog vervallen, dus niet per-commit universele levering claimen.
- Fysieke originele-host #669, owner/CI/sourcepolicy, baseline #341, echte off-target A6 #942, onafhankelijk offline A7 #943 en originele-client terminal result+ACK blijven open. Connected runtime 0.1.88 zonder active digest; niets installeren.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=8c9af029db0bfcb93ccfd39e85d29eda6b58c83acdfdea7872d983d82159efee bytes=1171 -->
## 2026-11-07 — #662 main push retention gate in bestaande CI, kandidaat 0.1.153

- Source 0.1.152 PR #961 exact-head 7/7 PASS, merged `4155e7f7219139603a167dbaa72abb84694c749b`; daarna bestaande concurrency `cancel-in-progress: true` annuleerde main validation `42351052147` na succesvolle artifact-upload (candidate ID `13565557686`, NIET verlopen) maar vóór demo. Docs-only 5220b3... later volledige main validation PASS. Dat is een echt source-CI-bewijsgat, geen ontbrekend wheel.
- Branch `fix/662-preserve-main-release-ci-20261107`: in de **twee bestaande CI-workflows** cancellen alleen PR-runverversingen; elke push op `main` mag zijn eigen run correct beëindigen. Bestaand versiebeheer/artifactjob/custody onaangeroerd, vier versievelden kandidaat 0.1.153, statische regressietest. **Nog niet gemerged / niet exact-CI getest.**
- Next: exacte PR-head CI + Ubuntu/attribution, merge; bewijs dat nieuwe docs-push tijdens nieuwe source-run die source-run niet annuleert. GEEN productie-updateractie totdat #669 en Fabric #942/#943 plus originele-client result/ACK echt passen. Vermijd duplicaat updatepolicy/relay/ED sleutel en verstoor Qwen/Claude/SQL niet.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=645c6f97023026c279aefd0435c946b380d1ee41ae179e3954d4decdd2a8a375 bytes=1079 -->
## 2026-11-07 — F30 #341 0.1.152 exact gemerged; volgende stap originele actieve generatie en offline herstel

- SOURCE VOLTOOID: [PR #961](https://github.com/Blacksp1d3r/runner-mcp/pull/961), head `ef54623fb6062f18b000345eb0ea68750cb4f10e` **7/7 CI PASS** (4707 pytest, Ruff/reservering/systemd/artifact/demo/Ubuntu/attribution), merge `4155e7f7219139603a167dbaa72abb84694c749b` teruggelezen. Reuse bestaande `verify_wheel_records` ook in drie `stage_local_bundle` checks; ongeldig wheel met mee aangepast SHA256SUMS kan niet meer READY rapporteren.
- **LIVE STILL WAIT:** fysieke `AF-HOST-0001` `github-runner` / `gha-runner` :8000 actuele wheeldigest/geladen bron #669 ontbreekt; owner/CI/hostpolicy, oude startbare herstelrelease #341, bestaande A6 #942, A7 #943 onafhankelijke boot/no-NIC herstelproef en oorspronkelijke-client terminal result+ACK ontbreken. Verbonden 0.1.88 bevestigt niet de fysieke bron. **Geen** start/apply, restart, duplicaat controller, ED key, Qwen/Claude/SQL-wijziging. Oudere kandidaattekst hieronder is historisch; CI/merge is nu wel bewezen.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=78cbde401e7bf76748dfd7faeeec54832aece84afcf04c59e2f92ba536f0d2f5 bytes=1289 -->
## 2026-11-07 — F30 #341 vervolg na 0.1.151: begrensde stage-status correctie als 0.1.152 PR-kandidaat

- 0.1.151 head commit `22624dbf42c63f6b57d2161eaf88f6050128a6bd`, final docs/main `47b83a134b515e78acb72ed93715ff5ae6cc51ea`; post-merge main CI compleet SUCCESS. Nog open bronpunt: de bestaande `stage_local_bundle` kende drie `_validated_bootstrap`-aanroepen zonder `verify_wheel_records=True` en kon dus `bundleReady=True` claimen voor ZIP zonder geldige RECORD met bijpassend herpinde SHA256SUMS, anders dan `local_readiness`.
- Op branche `fix/f30-341-stage-local-record-consistency-20261107` nu dezelfde bestaande ZIP/METADATA/RECORD-verifier op drie lokale stage-checkpoints. Oude positieve tests + negatieve bestaande/hergebouwde bundel-tests, versie 0.1.152 vier manifesten. **Nog geen PR CI, merge of originele-server-installatie claim**; eerst exacte-head Ruff/pytest/reservering/build/systemd/demo/Ubuntu/attribution, dan versie en GitHub-status bijwerken.
- Geen parallel systeem, token, webhook, supervisor, daemon of nieuwe publicatie. First-node vereist nog original host/serving wheel #669, startbare rollback #341, off-target Fabric A6 #942, offline A7 #943 en dezelfde oorspronkelijk client result+ACK. Behandel de andere Claude/Qwen/SQL-sporen als onafhankelijk.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=97c9cd7264c1ca7440e84c86985289c1b1a6cce1042fe4767967421ebdf5e96a bytes=1503 -->
## 2026-11-07 — F30 #341 v0.1.151 MERGED; volgende werk = oorspronkelijke host en bewezen offline recovery

- [PR #960](https://github.com/Blacksp1d3r/runner-mcp/pull/960) **MERGED** `22624dbf42c63f6b57d2161eaf88f6050128a6bd`; geteste head `920dcf884b0d00c8149464371f867ca5d19a122e` validation `42310895233` (Ruff, 4705 pytest, reservation, artifact, disposable systemd, demo), Clean Ubuntu `42310895135`, attribution `42310895172` **7/7 SUCCESS**. Bestaande private local-custody ZIP/METADATA/RECORD-hercontrole bij readiness, na lokale copy en vóór preflight; expliciete gemanipuleerde wheel + herpinde SHA256SUMS regressie. Bronversie 0.1.151, alle 4 metadata gelijk.
- 3 eerdere CI-redenen onderzocht en gecorrigeerd: vierde manifest `glama.json` vergeten, Ruff import sortering, vijf positieve testcases met geen geldige wheel/RECORD. Historie staat in `docs/failure_museum/F30_LOCAL_WHEEL_RECORD_REPIN_FIXTURES_20261107.md`. Geen tests overdoen als geteste head identiek blijft.
- **NIET LIVE GEDEPLOYD:** fysieke original-host `AF-HOST-0001` / `AF-SVC-0001` `github-runner` :8000 `gha-runner` geladen wheel/source/host #669 onverified, actief verbonden 0.1.88 zonder source SHA. Fabrics #942 A6 + #943 A7 onafhankelijke off-release boot/no-NIC rollback en oorspronkelijke-client result/ACK ontbreken; eerst aparte originele bevoegdheid/baseline #341 en owner-approved source/CI/host pin. Geen ongeteste `apply`, service-update, ED sleutel, nieuwe controleplane of Qwen/Claude/SQL-wijziging.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=2980248d5f7cecd440dc6ea98305fd9f0eb87bb4348ce823dd38eab966f48736 bytes=1496 -->
## 2026-11-06 — #341 na source-merges #958 en #959: volgende stap is echte first-node bewijsvoering

- [#958](https://github.com/Blacksp1d3r/runner-mcp/pull/958) c9162aed... complete GETEST/GEMERGED; eerdere foutieve nested-final hypothese in #341 rechtgezet. [#959](https://github.com/Blacksp1d3r/runner-mcp/pull/959) head `c23f3113b66bd29a5c3646ee2d4eab35530a654f`, CI Validation `42308123075` en Attribution `42308123046` beide SUCCESS; 4704 pytest PASS, alle relevante jobs PASS; main merge `d49940b8e7116b89d1b139b010c5ed72cb50a8e8`. Originele manager voert na gesigneerde of keyless release private inactieve opslag de bestaande, read-only local_readiness correct uit en weigert lokaal gewijzigde bytes. Post-merge main validation was laatst nog aan het lopen.
- Connected Runner-MCP 0.1.88 is niet automatisch de originele `github-runner`/gha-runner/:8000 PID/wheel. Geen echte GitHub-import op host, geen activatie of bewezen watchdog-reset. **Volgende veilige stap alleen originele-host/owner/serving wheel/rollback evidence** onder bestaande AIfordable-topology; eerst #669 + behouden baseline #341, Fabric A6 #942, offline A7 #943 en echte oorspronkelijke-client result/ACK voor een enkele unattended activation. Geen tweede updater, relay, controller of ED-issuer bouwen.
- Qwen/Claude/SQL blijven onafhankelijke sporen en zijn door deze sessie niet gewijzigd; eigenaar wil eerst automatische updates operationeel, dan Qwen en Claude bruikbaar, ED ownerkey alleen later optioneel.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=491c2c4928ff2a2da47a9b5be8797257e1c2fd66c1f6685aa8aaa5614cf7460e bytes=1042 -->
## 2026-11-06 — F30 #341 vervolg na #958: echte manager read-only ketentest

- #958 exact geteste head `511cdb9e4b85f3a9f84ab7378e3bec295e386c6f` 7/7 CI PASS, merge `c9162aedab64a92c291c9847a9ccce5677505944` door GitHub teruggelezen; post-merge Runner MCP validation 42307409919 SUCCESS en attribution 42307409995 SUCCESS. Oude foutieve nested-final analyse is gecorrigeerd en in Failure-context #341 bewaard.
- Volgende branch is een **alleen tests + bestaande roadmap/handover**-wijziging: private keyless GitHub-release import → final flat local-bundles → originele `FabricUpdateManager.local_readiness` (géén `start_local/apply`), met fictieve 5/33/160 assets en negatief opnieuw lezen na schijftampering. CI vóór merge nodig; versie 0.1.150 blijft.
- Geen operationele host/SQL/Claude/Qwen/Fabric wijziging of nieuwe updater. Ontbrekend: echte owner/CI/source/host policy, actieve originele wheel #669, zelfstandig rollback #341/A7 #943, off-target A6 #942 en oorspronkelijke client resultaat+ACK. Signing key optional later.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=e655bf301acae0664d053c633ae82c956678b613c08dfbe2f201fdf48281de17 bytes=1109 -->
## 2026-11-06 — F30 #341 #958 gerichte CI wees gemiste renameat2-promotie aan

- Mijn voorlopige hypothese "final custody nested" was FOUT. Exacte inspectie van `fabric_update._promote_inactive_bundle_noreplace` toont: input `.incoming-<uuid>/source/bundle` wordt als directory atomair gepromoveerd naar **vlak** `local-bundles/<SHA>`; leeg `.incoming/source` blijft staan. Eerste #958 HEAD `7233aefee2f444ba649900937d36920fbaf9f2df` CI 42306368102 faalde daardoor terecht 4 tests, 4694 PASS; niet merge of als groen behandelen.
- #958 is gecorrigeerd naar flat finale verificatie plus geen dubbele bytes in forensische tijdelijke boom, zonder uitvoerende codewijzigingen. Nieuwe exact-head CI eerst controleren. Dit levert slechts bewijs voor opslaglayout, NIET toegestane installatie/rollout/rollback.
- Originele host actieve wheel/procesherkomst #669, bestaande zelfstandige recovery #341/Fabric #943, off-target A6 #942, positieve oorspronkelijke client-result/ACK zijn nog niet gekwalificeerd. Nieuwe ED-sleutel pas na werkende automatische updates/Qwen/Claude; Qwen/Claude/SQL blijven onaangeroerd.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=63b1c05c9036ce47cb299a44329a4cb7757a09fc6f155b057e6b6306d3a0b5a4 bytes=901 -->
## 2026-11-06 — F30 #341 keyless release-import naar bestaande inactieve opslag, source only

- Vóór deze kandidaat is Runner-MCP PR #956 (v0.1.149) 7/7 exact-head CI SUCCESS en merged main 0ba0e39600de47f8686c14ba1712846bd019eab1: fixed GitHub Release/tag/asset bytes, manifest+WHEEL/RECORD in RAM, zonder ED key.
- Nieuwe 0.1.150 source-kandidaat hergebruikt EXACT dezelfde bytes en bestaande signed NOREPLACE local-bundles storage in private manager; signed en Q7 blijven onaangeroerd. Geen nieuwe public tool, launcher, host/service/rollback.
- **No live activation:** connected 0.1.88 does not prove original wheel/source/host and its read-only fabric_update_readiness returns actions_run_unavailable. Physical #669, A7/#341/943 independent offline revert, A6 #942, original-client terminal result/ACK remain hard WAIT. ED product key deferred until automatic updates, Qwen and Claude work.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=0f5f8dccbf9ed53c394f0d47bc17fced1f8d93c17c6582f951a0530101d1058a bytes=1423 -->
## 2026-11-06 — F30 #937 exacte bronacceptatie 0.1.140; eerst issuer en inactieve local-custody

- **SOURCE VOLTOOID 3 PR's:** #939 `a7833ee2d4316ce0d35dab603e5863a59a3c48a9` (0.1.138 signed generiek roster, CI 42209069315/42209069408/42209069415), #940 `c8cd8c2e49fb5e991729bae13e81a37a35a2eae6` (0.1.139 gedeelde manifest-byte-integriteit, CI 42210227804/42210227877/42210228010), #941 `fa08c76966ea526fb1bfa0d7384d6caa56001019` (0.1.140 gedeelde ZIP/METADATA/RECORD, CI 42211540637/42211540647/42211540826). Elke exacte-head CI volledig SUCCESS. Oude Q7 vaste 33 assets/29 wheels intact. Broncode ≠ procesinstallatie.
- **VOLGENDE #937 S2d/e:** Fabric #924/eigenaar moet generieke externe signer-pins/rooster daadwerkelijk verstrekken met bevoegdheid, dan bestaande assetbyte-verifier en huidige owner-private `local-bundles/<SHA>` exact bytes create-once in INACTIEVE stage testen. Hergebruik bestaande nofollow/flock/fsync/atomic-noreplace patronen, geen andere controller of updater. Q7 stage schrijft `bundle/`; `start_local` schakelt naar `apply`: beide NIET gebruiken voor inactieve voorbereiding.
- **LIVE WAIT:** verbonden 0.1.88 is niet host/geheel-wiel-attest, originele fysieke #669/#341/ Fabric #924/#942/#943 autonome recovery + oorspronkelijke requester ACK vereist vóór unattended updates. In deze sessie geen server, systemd, cron, token, relay, model, download, installatie of restart aangepast.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=1a5bc76e1d18d5bf5a833b33159592e3cfdd0ad55208c07a2dc688e2a911d3bf bytes=889 -->
## 2026-11-06 — #937 S2c: ZIP/RECORD hergebruik, geen tweede wheelinspecteur

- Nieuwe 0.1.140 bron kandidaat in bestaande `fabric_release_wheelhouse`: volledige signed generic release eerst via 0.1.138-0.1.139 gates, daarna dezelfde Q7 ZIP/METADATA/RECORD per file; 5..160 assets (1..156 wheels), bestaande totale uitpaklimiet. Q7 33-assets/29-wheel contract blijft ongewijzigd. Synthetische positieve en negatieve tests toevoegen; exacte head CI is vereist.
- Nog niet veilig voor echte downloads/install: werkelijke signer authority, exact target owner/process/wheel #669, gecontroleerde aparte inactieve custody, fysieke A6 #942, A7 #943, #341 en orig-client ACK ontbreekt. Geen server/service/credential gewijzigd. Volgende #937 fase uitsluitend veilige owner-private nofollow create-once stage in bestaande `local-bundles/<commit>`, niet `bundle/`, niet `start_local` of `apply`.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=b7f286585279be0bc1ed8ad5112d3e194ffdb6f739cbf8d889c0de7010b8119b bytes=1196 -->
## 2026-11-06 — #937 S2b geen dubbelsysteem: gedeelde manifest- en assetcontrole

- Na #939 source MERGED 0.1.138 is bron 0.1.139 kandidaat: binnen dezelfde `fabric_release_full_bundle.py` één gemeenschappelijke 5..160 in-memory byte-/SHA-/BUNDLE-/COMMIT-/SHA256SUMS-check, bestaande Q7 (33 assets) blijft eigen vaste signer/rooster en dezelfde API-respons. Nieuwe generieke `check_complete_signed_fabric_bundle` vereist de 0.1.138 ondertekende metadata-plus-Release vergelijking vooraf; geeft NO UPDATE/DOWNLOAD/INSTALL authority. Exacte head CI voor bronacceptatie eerst afwachten.
- Gebruik `stage_pinned_q7_bundle_once` NIET voor generieke inactieve stage: schrijft naar `bundle/`. Gebruik `start_local` NIET als stage: activeert proces. Bestaande generieke `local_readiness` kijkt uitsluitend naar `local-bundles/<sha>`. Volgende stap eerst complete ZIP/RECORD en dan eigenaar-geautoriseerde nofollow/atomic create-once root onder de bestaande manager.
- Trust producer/signer vanuit Fabric #924 nog niet werkelijk geleverd, origineel runner runtime 0.1.88 niet 0.1.139. Geen server, host, toolcatalogus, cron/systemd, auth, updater, model of release gemuteerd. A6/A7/ACK blijven WAIT.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=2715005310354b6dc19e492fb4d6c9339e43563e1a928029ce7ffa34d7ae59a3 bytes=1280 -->
## 2026-11-06 — #937 generiek read-only ondertekend rooster: bron kandidaat, generieke trust WAIT

- Werkstroom F30 S2 heeft bestaande Q7-only crypto en bestaande exacte GitHub Release-admission gecontroleerd; nieuwe `fabric_release_signed_roster.py` doet uitsluitend pure validatie voor `runner-fabric/signed-release-roster/v1`: Ed25519 over originele bytes, externe publiekesleutel-hash, vastgepinde SHA/release-ID, exacte Fabric repository/tag en dezelfde asset-regels als `inspect_exact_release`. Een vergelijking met echte metadata blijft expliciet `match_only`; geen proof of authority of download.
- SYNTHETISCHE securitytests omvatten geldige 5/33/160 assets, verkeerde handtekening/sleutel, valse ondertekende versie/commit/tag/repository, dubbele velden/namen/IDs, grootte/digest, veranderde GitHub-metadata. Dit is NIET de productie-Fabric-signer en mag de specifieke Q7-v1-contracten niet veranderen.
- Na exacte CI-verificatie van kandidaat 0.1.138: #937 volgende subtaak is Fabric-bevoegdheid voor onafhankelijke generieke trust anchor vastleggen en pas dan veilig inactief custody via de bestaande updater. Fysiek verbonden Runner-MCP laatst 0.1.88 en niet geverifieerde serving wheel/host, A6/A7 en ACK blijven geblokkeerd. Geen operationele update uitgevoerd.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=cf453bb9a4fbdf52baf501c129609c596d309f0c3e207d38c18c71e5a32b7ca9 bytes=1655 -->
## 2026-11-06 — F30 #934/#936 bronafwerking en #937 onafhankelijke importstap

- **MERGED:** #934 bron 0.1.136 GitHub Release-diagnostische fallback, #935 handover; [#936](https://github.com/Blacksp1d3r/runner-mcp/pull/936) bron 0.1.137, squash `df71f1ea6c15d271088929a5da280675ed5ceddd`, exact head `2a6e4e097f75dc791ab370ac42a3c48254f49f0a`. #936 heeft vaste foutcodes `release_not_published` (2×404), `release_provider_unavailable`, `release_digest_invalid` en bestaande unqualified, alle volledig fail-closed. Release is geen installatietoelating.
- **TESTSUCCESS finale head:** GitHub validation 42206013659, clean Ubuntu 42206013610, attribution 42206013606. Eerste CI faalde op nieuwe testfixture en oude digest-verwachting; finale volledige suite, reservering/build/demo, isolated systemd PASS. Nooit de falende eerste run als groen beschrijven.
- **VOLGENDE VEILIGE TAK:** [#937](https://github.com/Blacksp1d3r/runner-mcp/issues/937) expliciete vaste Release → bestaande inactieve local-custody met onafhankelijk ondertekende generieke roster. Huidige importer #739 is **Q7-only**, exact historische commit/release-ID en 33 assets, dus niet stilzwijgend hergebruiken als generieke update-autoriteit. Eerst pure signed pin-contracten; bij afwezige autoriteit WAIT, geen hostactie.
- **BEDRIJF/PRODUCTIE STILL BLOCKED:** origineel gekoppelde Runner-MCP runtime_status 0.1.88 zonder wheel/hostattest; GitHub main 0.1.137 is bron. A6 #942, A7 #943, #669 actieve identiteit, #341 updater, Fabric #924 lease/roostering en oorspronkelijke clientresultaat + ACK niet bewezen. Geen install, download, worker, serverwijziging of rollback uitgevoerd.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=889efe47df57bc1e30f208f8c7274df16952ca82e4abd7bc17302204875e1cc8 bytes=1761 -->
## 2026-11-06 — #934 release-metadata diagnostic merged; do not confuse source with installed runtime

- **SOURCE VOLTOOID:** Runner-MCP [#934](https://github.com/Blacksp1d3r/runner-mcp/pull/934) merged as `caeaa7aaabe826721cee964f5015ef7e3f49425a`, head `ceb864b987b20b7f4944c90c682c003ae9f46f7b`, version **0.1.136**. Reuses existing Release metadata inspection only for canonical Actions `actions_run_unavailable`; always maintains blocked Actions readiness and zero install/download authority. No need to reimplement, repeat the fallback, or add a parallel updater.
- **TESTSTATUS:** exact-head validation 42200803085, clean Ubuntu 42200803174 and commit attribution 42200803456 SUCCESS. Late post-merge PR event validation 42201446139 failed specifically on release-reservation `WAIT/FAIL (current PR branch, base or readiness changed)`; all its functional test/build/systemd/demo jobs succeeded. Treat as **separate CI-event discrepancy**; preserve the failing result and do not claim whole run green.
- **ACTUELE VERBONDEN INSTALLEERSTATUS:** one read-only `runtime_status` check returned connected instance **0.1.88** with no verified active artifact digest, `self_update_ready=false` and `reply_source_host_verified=false`. Cannot run the new #934 behavior on that process or infer original target deployment. No restart, update, download, import, host mutation or model dispatch performed.
- **VOLGENDE GATE:** exact original host + process/wheel provenance in #669; bounded update/recovery #341 and Fabric #924, physical off-target A6 #942, disconnected autonomous rollback A7 #943 and same-original-client durable ACK. Qualified Release metadata alone does not authorize installation. Check Fabric #2049 scheduled release publication separately.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=154a0437d6a2a79ce044703ad893052771339536b54dca50cb4091cfea67f096 bytes=857 -->
## 2026-10-29 — #381 pure launcherwisselplanning; A7 herstel blijft eigen werkstroom

- De eerste bronwijziging in de bestaande Runner-MCP user-systemd component maakt de eerdere in-memory oude→nieuwe→oude executable-substitutie een vaste, fail-closed testbare API. Alleen originele SHA-256, canonieke paden en ongewijzigd vast CLI-commando worden aanvaard, zonder bestands-/proces-/servermutatie. Bron kandidaat v0.1.134 en focusregressies; PR/CI-status vanuit GitHub controleren.
- Dezelfde host heeft nog **geen onafhankelijk opstartbaar herstel voor precies één kwalificatiedienst**, noch werkelijke 0.1.131-activatie, Q7 of client-ACK. B/#381 bezit alleen wrapper/plan; A/#341 en Fabric #943 bezitten echte begrensde onafhankelijke rollback, niet dupliceren. Geen handmatige SSH-/systemd-omschakeling voordat bewijs en bevoegdheid klaar zijn.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=b1d286cff96c41292d685d92ba690d25fdc2da65bbfbde9119fa824908ad5411 bytes=2813 -->
## 2026-10-29 — #713/#1617 isolated first-host offline wheelhouse via existing bootstrap (SOURCE 0.1.133 MERGED; target WAIT)

- [PR #923](https://github.com/Blacksp1d3r/runner-mcp/pull/923) **MERGED** `c304ff98e03e3bc074586929587cbb7ab402d24f` after exact source head `18a6dc5280c895110772280fff9d70f9455e7786`: existing validation run **40884502569**, clean Ubuntu proof **40884502588** and commit attribution **40884502713** all SUCCESS (Ruff/pytest, release reservation, real disposable systemd, build artifact, clean five-minute demo and missing-venv installer).
- Cause: an isolated A6 disposable guest could not reach the canonical GitHub source directly and has no known local checked-out source in the two bounded inspected locations; original physically-attended Windows-to-VM offline transfer was previously proven. Existing `scripts/managed_host_bootstrap.py` deliberately discarded ambient pip configuration; a source-only copy was insufficient because the original `install.sh` resolves Python dependencies. No network bypass, downloader, service or alternate updater created.
- SOURCE solution: the **same** read-only `plan` and separately explicitly confirmed `stage` accept optional `--wheelhouse` owner-private directory of regular wheel files. Bound names, sizes and SHA256 of bytes into plan digest, reject noncanonical/unsafe/oversized/empty/symlink sets and rehash before success receipt. The **same** existing install.sh executes under sanitized `PIP_NO_INDEX=1`, fixed validated `PIP_FIND_LINKS` and disabled ambient pip config; no external index, service activation, relay enrollment or original-client ACK. Legacy no-wheelhouse path unchanged. Synthetic positive/fail-closed regression tests PASS. Original machine 0600 manifest/source/installer pin and independent exact host/restore policy still mandatory.
- **SOURCE != INSTALLED:** PR CI does not prove a complete, Linux CPython 3.12-compatible or independently approved wheelhouse, or a clean offline pinned Git checkout, on the actual guest. A real one-shot stage must not run until the existing owner transfer route and complete wheel closure are verified; a failed stage is forensic and must not be retried. Physical A6 off-target journal/11-key Black target binding and independent target-loss readback remain WAIT, despite previously successful Hyper-V `Test-VHD` leaf/parent chain and existing checkpoint. Never apply/merge/delete checkpoint or transplant LAB issuer credentials.
- Next narrow owner read-only: verify available existing `git/scp/tar/python/py` commands on the authorized offline-transfer Windows host; then deliver exact approved Git source checkout and wheel set via existing SSH/SCP, qualify plan locally before stage. No new topology, controller, tunnel, auth, backup cycle or production modifications.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=24794bf63ed233176239bc75e8589aef60e77b75576c01a566af37aadc288963 bytes=2462 -->
## 2026-10-29 — #713/#1617 local non-serving first-host bootstrap admits VM assets (SOURCE 0.1.132 MERGED; A6 VM LIVE WAIT)

- [PR #922](https://github.com/Blacksp1d3r/runner-mcp/pull/922) **MERGED** `b1d8241ab67e079d168fce289958cdc993a3fa50` (exact tested head `2cb1801160b9c51a5c2e7bcdc003780d7087a4a5`). Existing version/reservation gate and metadata synchronize the next patch `0.1.132`. Exact-head validation `40826840315`, clean Ubuntu installation `40826840304` and commit attribution `40826840297` all SUCCESS: Ruff + pytest, release artifact, real disposable systemd user lifecycle, missing-venv install and clean five-minute demo.
- Root cause: the existing local `scripts/managed_host_bootstrap.py` private manifest only recognized `AF-HOST-xxxx`, while AIfordable already declares virtual-machine assets `AF-VM-xxxx` in its ONE canonical infrastructure registry. The original actual A6 disposable guest is a non-admitted VM candidate; rejecting the exact existing VM identity prevented even a read-only bootstrap plan. Corrected only the bounded regex to `AF-(?:HOST|VM)-xxxx` with affirmative HOST+VM plan/stage tests, malformed VM and other-kind fail-closed negatives, and documentation. No second installer, manager, enrollment agent, controller, relay, credential or auth.
- **SOURCE IS NOT INSTALLED ON THE GUEST:** earlier original guest read-only evidence showed no prior bootstrap stage, no user launcher, no Runner-MCP user service or :8000 listener; Git/Bash available and a separate Fabric-managed venv installed. No original-owner VM recovery snapshot/restore, approved pinned 0.1.132 source/installer SHA + private 0600 machine manifest, dependency wheel closure and legitimate target/controller identity attested yet. Do not retry old source, use system Python as evidence for managed Fabric, or activate service prematurely.
- Existing main A6 private 11-key repair is *still pinned to another subject* and must not be silently used for the disposable VM. Black physical off-target journal root/11 effective keys, independent target-loss journal readback and actual same-campaign ACK remain separate physical **WAIT** under [Fabric #1617](https://github.com/Blacksp1d3r/Runner-Fabric/issues/1617)/[#942](https://github.com/Blacksp1d3r/Runner-Fabric/issues/942). Original operator/user test data and hardware topology are only in the central AIfordable registry/issue receipts; no host mutation or re-run of already qualified tests.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=0022f2df236476b5869854b1100b5b08d9e0efbe3cdaf0aeaa8afe33b702f4ad bytes=3014 -->
## 2026-10-28 — #381 hergebruik bestaande LAB Q7-private stage zonder tokenkopie (SOURCE 0.1.131 MERGED; LIVE WAIT)

- [PR #920](https://github.com/Blacksp1d3r/runner-mcp/pull/920) **MERGED** `756143c8149b7ba45cb6a2374069019737e0c542`, exact final head `8932c1651f76701bc88a5065b5e0fb7fbed2614d`, Runner-MCP bron **0.1.131**. Volledige finale [validation #40753798946](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/40753798946), [clean Ubuntu #40753799425](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/40753799425) en [attributie #40753798928](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/40753798928) **SUCCESS** (Ruff, 4355 pytest, version/reservation, echte disposable systemd, artifact en vijfminutendemonstratie). Eerste CI gaf 1 test-fixturepadconflict, geen codefout; gecorrigeerd op de nieuwe HEAD zonder versoepeling van controles.
- **Reeds bestaande LAB stage** (Fabric #972 oorspronkelijke operatorontvangst): `aifordable-runner` heeft in de bestaande owner-private systemd user-unit directory `q7-private.env` met 7 Q7-velden + Q7-modus voorbereid; GEEN EnvironmentFile in actieve unit, GEEN tokenkopie naar Runner-MCP. De eerdere #916/#918 `fabric_agent_qualification.py` las alleen de 7 waarden uit eigen owner-private `runner-mcp.env`; voorbereid bestand ≠ effectief proces.
- **Nieuwe broncorrectie in dezelfde wrapper:** uitsluitend bij EXACT de bestaande standaard owner-private Runner-MCP `~/.config/runner-mcp` én expliciete `RUNNER_FABRIC_AGENT_QUALIFICATION_MODE=subscription-coding-q7-v1` daarin zonder zeven duplicaten, mag dezelfde effectieve UID het vaste bestaande `~/.config/systemd/user/runner-mcp-fabric-agent-qualification.service.d/q7-private.env` lezen. Controleer alle ouders op eigen UID, echte directory, niet group/world-writable; leaf exact regular UID/eigenaar, 0600, nlink=1, geen symlink. Exact 8 keys, volledige vaste 7-veld-validatie en juiste mode voor `execve`. Afwezig opt-in = stage NIET gelezen/NIET actief. Twee tokensources, custom config-dir, onveilige stage of invalid field → FAIL CLOSED. Geen tokenwaarden in fout/log en geen nieuwe configuratie-, autorisatie-, relay- of updaterdienst.
- **LIVE NIET GETEST:** een GitHub merge bewijst geen LAB wrapper-update. Laatste originele Fabric #972 bewijs: `aifordable-lab` `:9020` PID9265 in actieve release `2d4b7ae...`, Q7 procesbinding **0/7**; Claude PID1100 eerder actief op `:8030`. LAB Runner-MCP 0.1.131 serving, doeluser launcher/Wheel, werkelijke gelezen hoofdconfig, boot/hersteltransactie en Q7 mode/7/7 zijn NIET aangetoond. Gebruiker/owner moet eerst dezelfde originele LAB runtime/recovery en doelprincipal bewijzen; no live restart/model zonder lease/fence/issuer, onafhankelijke patch en oorspronkelijke-client resultaat/ACK. Fabric #972 bezit fysieke Claude/Q7; AIfordable #609 gedeelde issuer/ACK/topology; Runner-MCP #381 blijft OPEN. Canoniek registry `AF-SVC-0004` bevat nog historische 2026-10-16 momentopname en is NIET door deze werkstroom overschreven.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=61bab4f3703fb05fc098ecf9771f5296222118b31c56c3a1c7456b72fcfe0b30 bytes=1774 -->
## 2026-10-28 — #381 Q7 forwarding legacy-mode compatibility (SOURCE 0.1.130 MERGED; LAB WAIT)

- [PR #918](https://github.com/Blacksp1d3r/runner-mcp/pull/918) **MERGED** `22b73f454f3b3844cfb4ae7e85342f2ff6837f85`, exact head `9ff2654322433c1eb54d24edacfae6d4042590ae`; source **0.1.130**. Exact-head [validation #40748541909](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/40748541909), [Ubuntu #40748542079](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/40748542079) en [attribution #40748542125](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/40748542125) alle SUCCESS. Eén noodzakelijke follow-up op [#916](https://github.com/Blacksp1d3r/runner-mcp/pull/916) source 0.1.129: Fabric ondersteunt ook `synthetic-read-only-v1`; een niet-Q7 mode zonder Q7-velden mag niet door een nieuwe Q7-completenessgate worden afgewezen. De wrapper blijft zulke oudere mode-entries zoals voorheen negeren zonder ze door te sturen; volledige Q7 met onjuiste mode en expliciete Q7-mode zonder zeven waarden blijven FAIL-CLOSED. Positieve legacy/ongeldige/lege mode regressies PASS.
- **Correcte productgrens:** bronfix 0.1.130 is GitHub/CI bewijs, NIET een originele LAB-installatie. Actieve Fabric-kwalificatiedienst op `aifordable-lab` was laatst PID9265, slot `2d4b7ae...`, Q7 env 0/7; de reeds staged `q7-private.env` wordt niet automatisch uit de Runner-MCP main private env geladen. Eerst correct-host werkelijk draaiende Runner-MCP-wrapper-source/launcher/rollback plus effectieve Q7-private owner-binding onder apart bevoegd beheer, zonder tokens te kopiëren of uit te geven. Geen Q7-dispatch/Claude-model/lease-fence of original-issuer digest ACK getest. Runner-MCP #381 blijft OPEN; Fabric #972 en AIfordable #609 bezitten de werkelijke activering.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=ef43751375ded97711ae11934609a488439f3e4f8808a8ab6c2c50da36db91ef bytes=2422 -->
## 2026-10-28 — #381 correctie Q7 private configuratiedoorgifte (SOURCE 0.1.129 MERGED; LAB LIVE WAIT)

- [Runner-MCP PR #916](https://github.com/Blacksp1d3r/runner-mcp/pull/916) **MERGED** as `dab20b7248d59b456d31aba5eaba5f340006de20` (tested exact head `4fe45ecd7557a68ae39dd45f213c5a53e8812f46`; source v0.1.129). [Validation #40747041346](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/40747041346) SUCCESS (Ruff/pytest, reservation, actual disposable systemd, build artifact, five-minute demo), [clean Ubuntu #40747041302](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/40747041302) SUCCESS, [attribution #40747041624](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/40747041624) SUCCESS.
- **Oorzaak:** actueel `aifordable-lab` Fabric `:9020` PID9265/slot `2d4b7ae...` draait, maar de reeds bestaande Runner-MCP `fabric_agent_qualification.py` `execve` maakte een gesaneerde vaste procesomgeving zonder `RUNNER_FABRIC_CODING_Q7_*`, waardoor het draaiende Fabric-proces alle 7 bindingen miste; niet per se een ontbrekende Q7-module. Zie [Fabric #972](https://github.com/Blacksp1d3r/Runner-Fabric/issues/972).
- **Broncorrectie:** hergebruikt de bestaande owner-private Runner-MCP configuratie + reeds bestaande Fabric executable. Alle 7 Q7-velden worden alleen samen gevalideerd en doorgegeven (vast project/provider/repository/`127.0.0.1:8030/mcp`, absolute begrensde paden, geldig geheim). Onvolledig, leeg, onbekend of fout → generieke weigering vóór `execve`, zonder tokenlog; geen omgevingslekkage. Optionele Q7-modus vereist exact `subscription-coding-q7-v1`; 7 velden alleen activeren geen modus. Bestaande A6, worker- en issuerbindingen blijven ongewijzigd.
- **SOURCE != LIVE:** oorspronkelijke LAB staged `q7-private.env` is geen bewezen ingeladen Runner-MCP `runner-mcp.env`; geen nieuwe configuratie of token naar een andere gebruiker gekopieerd. Actieve LAB Runner-MCP-wrapperrevisie/import, beveiligde verbinding met de bestaande owner-private binding, beheerde herstart/rollback, issuer/lease/fence, echte Claude-patch + onafhankelijke acceptatie en dezelfde-oorspronkelijke-client terminal ACK zijn NIET GETEST en blijven **NO_DISPATCH/WAIT**. Eerst de daadwerkelijke correcte host-/dienstconfiguratie read-only kwalificeren volgens Fabric #972 / AIfordable #609; nooit vanuit de centrale github-runner-verbinding een LAB-resultaat afleiden. Runner-MCP #381 blijft OPEN.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=9a28c099c452af51bc6157c59d9efe16264df9cd123b03e53f0e073a9645bacb bytes=3495 -->
## 2026-10-28 — #669 geselecteerde werkelijk geladen code-objecten zichtbaar op bestaande MCP runtime_status (SOURCE 0.1.128 MERGED, ORIGINEEL LIVE WAIT)

- [PR #913](https://github.com/Blacksp1d3r/runner-mcp/pull/913) **MERGED** `a8b1aec7edcd310ad65654bc871edc986ecf0e18`, exact final head `be4d07a3b5e4c4e72979623f94a8e3a842c0ddaa`, source **0.1.127**. Exact-head validation [40744887726](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/40744887726), clean Ubuntu [40744889789](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/40744889789), attribution [40744887706](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/40744887706) all **SUCCESS**. Existing zero-argument `serving_process_observation_preflight` now measures bounded SHA-256 of *currently in-memory* function/method CodeType objects selected from `runner_mcp.server` and `runner_mcp.build_identity`. Recursive filename normalization; no source file reads, host paths, secrets, signer or OS mutation. Tests PASS: on-disk changed without reload → same in-memory digest; genuine loaded function code changed at same package version → different digest; real imported package in disposable test process → nonempty digest. **Only two selected modules, not all 131 .py, not wheel provenance.**
- [PR #914](https://github.com/Blacksp1d3r/runner-mcp/pull/914) **MERGED** `1c4c80e2b3e15329605ef4afed3b42e37f4c96c6`, exact final head `54799d69e7d4128c76bd45725a38925aa4579d3b`, source **0.1.128**. Exact-head validation [40745892238](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/40745892238), clean Ubuntu [40745892301](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/40745892301), attribution [40745892960](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/40745892960) all **SUCCESS**. Existing *authenticated* `runtime_status` (already in connected connector inventory) now returns same selected in-process code digest / code+module counts via pre-existing observer; existing real MCP HTTP wire test verifies measurement and **still** `active_build_provenance_verified=false`, source/artifact NULL, `self_update_ready=false`. No second tool/observer/relay/manager.
- **Next physical accepted proof is NOT done:** original AIfordable AF-HOST-0001 / AF-SVC-0001 `github-runner`, owner `gha-runner`, :8000 latest witnessed **0.1.88**, PID3217524/startticks107811168, release slot `2973f907...`. Earlier independent **131/131 .py on-disk** wheel/source match PASS reused, not repeated. Source 0.1.127/128 **NOT INSTALLED on original**. Live imported *complete* code generation, historical trusted on-host wheel file SHA, independent qualified signer/nonce original six-role process witness, Fabric #942 off-target target-loss A6 journal, #943 actual no-NIC boot-persistent autonomous rollback, and NEW same-campaign original-client terminal result+durable ACK remain **NOT TESTED / WAIT**. The new hash is unsigned/partial and not authorizing. `#341` physical update and `#662` automatic live promotion stay BLOCKED; no production changes or topology serving-version rewrite.
- **Coordination:** Runner-MCP A owns #669/#341/#662; Fabric independently owns #942/#943; B/#381/#747 and C/#844 untouched. #669, Fabric #942/#943, AIfordable #585 updated. Original connector's missing direct `serving_process_observation_preflight` action was handled by reusing existing `runtime_status` **in source**, without assuming old 0.1.88 connection currently serves 0.1.128. Fail closed at original host.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=82d16630eb44640a50f22bd9e1754342e2c2afb99e7ea2ab3ee07586d2a6ddd3 bytes=2071 -->
## 2026-10-28 — #341 bestaande updater: SHA-256 van provisional baseline wheel (SOURCE MERGED, LIVE WAIT)

- [PR #911](https://github.com/Blacksp1d3r/runner-mcp/pull/911) **MERGED** `489530681939c831ea5a31d7ce093867b302c9ea`, exact tested head `744cf7f95a845238180a124fc101cc2f0db307d6`, bronversie **0.1.126**. Exact-head [validation #40740612292](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/40740612292), [clean Ubuntu #40740612531](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/40740612531), [attribution #40740612308](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/40740612308) alle **SUCCESS** (inclusief bestaande Ruff/full pytest en disposable systemd, wheel-artifact, vijfminutendemonstratie).
- **Aantoonbare bronfunctie:** dezelfde `SelfUpdatePackageInstaller` bewaart bij nieuwe transacties een owner-lokale SHA-256-seal van het baseline-wheel en weigert bij afwijkende bytes vóór een attended `recover_installation`-pip-instal of onmiddellijke install-failure fallback. `provisional_baseline_wheel_sha256_matches` geeft apart true/false/NULL; oude vier-velden-transacties blijven leesbaar maar zonder ongefundeerde integriteitsclaim. Geen tweede updater, journal, controller of daemon. Default productie-opt-in voor provisional retention blijft UIT. Eerste PR-head CI detecteerde vier regressies door te vroege hashing vóór lint/contractvalidatie; verplaatst naar de bestaande transactiestart; volledige finale CI groen. Zie #341 en PR #911.
- **NIET GETEST / GEBLOKKEERD:** dit is een *lokale transactiehash*, geen onafhankelijk vertrouwde historische wheel-SHA, geen werkelijke in-memory import/zesrol-attributie op originele `github-runner`, geen onafhankelijke Fabric #942 off-target A6 of #943 boot-persistent no-NIC A7 herstel, geen nieuwe campagnegebonden original-client terminal result+durable ACK. Canonieke AIfordable-topology AF-SVC-0001 blijft originele actieve 0.1.88 beschrijven; geen hostinstallatie, service-/cronwijziging, rollback of productiepromotie. #662 automatische live promotie blijft fail-closed.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=dda2fe3a5970238342f0d7c92941483bcfcbdaba55459611a5223cfead54b746 bytes=1819 -->
## 2026-10-28 — #866 veilige symlink-voorouders bij systemd-installatie en -verwijdering (bron 0.1.125)

- [PR #908](https://github.com/Blacksp1d3r/runner-mcp/pull/908) **MERGED** `ec26bd1233579af792babdffe32b164b0cfa9bc7`; bronversie 0.1.124. Exact head `8af3aa413988d519f913fe7d473bdaa277540b24`; validation `40696118361`, Ubuntu `40696118347`, attributie `40696118374` SUCCESS. `remove_user_services` weigert symlink in doelpadvoorouders vóór systemctl/writes. Synthetische read-only preflight op een gesymlinkte bovenliggende directory test NO-WRITES. Eerste CI bracht verkeerde lokalisatie van de guard in `user_service_status` aan het licht; verplaatst naar de echte verwijderfunctie, exact-head groen.
- [PR #909](https://github.com/Blacksp1d3r/runner-mcp/pull/909) **MERGED** `106721d97e21b5d703b367a3dac8999447d62ed7`; bronversie 0.1.125. Exact head `f78f4de8f7988c6df55c65cdb95239ff69e86cd4`; validation `40697305229`, Ubuntu `40697304964`, attributie `40697305179` SUCCESS. Installer `_safe_unit_dir` weigert nu eveneens gesymlinkte doelpadvoorouders vóór het aanmaken van directories; negatieve test bevestigt nul bestandswijzigingen en alleen een al bestaande read-only user-manager preflight. Eerste CI-testverwachting gecorrigeerd om de bestaande read-only `show-environment` toe te laten, definitieve CI groen.
- GitHub **SOURCE 0.1.125 ≠ bewezen actieve oorspronkelijke processen of wheels**. Geen productiecron of systemd gewijzigd, geen originele server herstart. **M0/M3–M6 WAIT:** actuele fysieke Blacky externe cron-monitorconsumenten, originele zesrol-hostidentiteit/rollback/ACK, volledige hostreboot en originele cron↔systemd↔cron. [#866](https://github.com/Blacksp1d3r/runner-mcp/issues/866) blijft bestaande centrale taak; disposable M2-mijlpaal is bevestigd door #900–#907.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=bd149aba8cae37a7b4ad7a5dcfb20a2f986e8c1cec17ba39dea84af53a8d9ded bytes=2324 -->
## 2026-10-28 — #866 M2 echte wegwerpmanager, geladen rollback en exclusieve cron↔systemd-test PASS (0.1.121–0.1.123)

- [PR #904](https://github.com/Blacksp1d3r/runner-mcp/pull/904), GitHub-source 0.1.121, merged `29a11ec064ec6bf983a1daef058d0af716c0a551`, volledige CI `40691709518`, Ubuntu `40691709689`, attributie `40691709597` SUCCESS: test-eigen systemd user-unit blijft na werkelijke herstart van disposable `user@UID.service` enabled via dezelfde default.target.wants-link.
- [PR #905](https://github.com/Blacksp1d3r/runner-mcp/pull/905), source 0.1.122, merged `0a770642af7a3371e2dc8602e05bbb8148554268`, CI `40692319421`, Ubuntu `40692319455`, attributie `40692320267` SUCCESS: geladen `RestartUSec` wijzigt bij tijdelijke kandidaatunit, en keert aantoonbaar terug naar oorspronkelijke systemd-runtimewaarde na herstel van exact originele unitbytes en daemon-reload.
- [PR #906](https://github.com/Blacksp1d3r/runner-mcp/pull/906), source 0.1.123, merged `a58daa945c590b64a090f6231e7899099b542036`, exact head `4e99c8e82346d8a892be3afefe877803090bb2c7`; CI `40693450984`, Ubuntu `40693451057`, attributie `40693450931` SUCCESS. **Werkelijke geïsoleerde reversibele scheduler-run** op GitHub-hosted disposable Ubuntu 24.04: oorspronkelijke crontab voor testgebruiker moet ontbreken; onschadelijke cronregel `17 * * * * /usr/bin/true` geïnstalleerd; cron eerst verwijderd en afwezig vóór test-eigen user-unit actief wordt; geen gelijktijdige cron + systemd, daarna systemd uit vóór exact oorspronkelijke synthetische cron hersteld; cleanup. Logmarkers `M2_DISPOSABLE_CRON_TO_SYSTEMD_TO_CRON_ROUNDTRIP=PASS` en `M2_DISPOSABLE_ACTUAL_SYSTEMD_RESTART_AND_UNIT_ROLLBACK=PASS`.
- **Geen productieserver gewijzigd.** De disposable cronregel is GEEN originele Runner-MCP rol, geen gebruikersdata en geen extern bewaakte Blacky F35-reviewer. **NIET GETEST / GEBLOKKEERD:** fysieke volledige hostreboot/linger en recovery, echte zesrol-`github-runner` en Blacky cron→systemd→cron cutover, originele wheel/bron/procesattributie, eigen rollback/back-up en externe monitor-ACK. M3–M6 blijven WAIT totdat de bestaande hostauthority van Fabric/AIfordable operationeel geverifieerd is. GitHub-main-versie ≠ actief geïnstalleerde hostrevisie. Zie [#866](https://github.com/Blacksp1d3r/runner-mcp/issues/866).


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=f50598c04aa647c3209347ef8df94f2fff0f31994fd0fa8d245c46f3a25028a0 bytes=1406 -->
## 2026-10-28 — #866 echte disposable user-manager restart PASS, source 0.1.120

- [PR #902](https://github.com/Blacksp1d3r/runner-mcp/pull/902) **MERGED** `ce94d230fa61d9ba90646b4f3f52d3fc08b52a2f`, exact head `617139c17cdb4d76cb34799daad6904a6318d20d`; source **0.1.120**, niet automatisch op originele hosts geïnstalleerd. CI `40690170895` SUCCESS inclusief echte disposable systemd-user lifecycle, Ruff/pytest, build en vijfminutendemonstratie; Ubuntu `40690171192` en attributie `40690170730` SUCCESS.
- **Echte test:** tijdelijke GitHub-hosted Ubuntu 24.04 runner (geen original `github-runner`, Blacky of LAB) met systemd PID1, test-eigen non-root userunit gestart, eigen proces via SIGKILL automatisch herstart. Daarna `user@UID.service` van de **wegwerp-CI-host** herstart en zowel nieuwe user-manager PID als nieuwe actieve testunit-PID geverifieerd. Vervolgens oorspronkelijke unitconfiguratie teruggezet, unit uitgeschakeld/gestopt en opgeruimd. Geen originele services of cron aangeraakt.
- **Buiten scope en nog WAIT:** fysieke volledige hostreboot/linger, productiecron→systemd→cron migratie/rollback per rol, live actieve Runner-MCP wheel-/import-bronattestatie en originele Blacky externe monitorconsumenten. Alleen de disposable user-manager restart + eigen testunit recovery is bewezen; niet automatisch M3–M6. Zie [#866](https://github.com/Blacksp1d3r/runner-mcp/issues/866).


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=d023dda976cc8e7b1db7a53bcc97bb8a0ecf5389aaee19bbd0465c3ad2836512 bytes=1531 -->
## 2026-10-28 — #866 echte geïsoleerde systemd-user herstart en unitrollback: CI PASS (0.1.119)

- [PR #900](https://github.com/Blacksp1d3r/runner-mcp/pull/900) MERGED `c31552ae1fdce9209f9dfe65056e5473397fadc3` exact head `175f1d6a76d42c7e9e43a21bae15487c171d64be`, GitHub-source **0.1.119**. Volledige CI `40688569198`, clean Ubuntu-installatie `40688568938` en commit-attributie `40688568975` **SUCCESS**. Bestaande validatieworkflow gebruikt een **tijdelijke GitHub-hosted Ubuntu 24.04 runner** (niet `github-runner`, Blacky of `aifordable-lab`) met echte systemd PID1 en non-root user-manager.
- **Bewezen op disposable testhost:** één test-eigen unit daadwerkelijk `enable --now`/ACTIVE, eigen main PID `SIGKILL`, systemd `Restart=on-failure` start automatisch nieuwe actieve PID, tijdelijke kandidaatunit-configuratie gewijzigd en de oorspronkelijke bytes teruggezet/daemon-reload, daarna disable/stop/cleanup. CI-uitvoer `M2_DISPOSABLE_ACTUAL_SYSTEMD_RESTART_AND_UNIT_ROLLBACK=PASS`. Dit is geen syntactische simulatie en geen handeling op productieservers.
- **NIET GETEST:** herstart van de volledige host met blijvende user manager/linger, complete oorspronkelijke cron→systemd→cron rollback inclusief 6 Runner-MCP rollen, bron/wheel/procesattestatie op echte hosts, Blacky externe monitorklanten en oorspronkelijke result+ACK. M3–M6 oorspronkelijke hostcutover **WAIT**. Bestaande cron blijft actief; geen productieomgeving gewijzigd. Referentie [#866](https://github.com/Blacksp1d3r/runner-mcp/issues/866).


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=536e7d53a01604cd130b66184685468e677bfdab61480f8d17197db9f0f23615 bytes=1411 -->
## 2026-10-28 — #866 no-op removal does not create systemd tree; SOURCE 0.1.118 MERGED

- [PR #898](https://github.com/Blacksp1d3r/runner-mcp/pull/898) **MERGED** `ba06150880f17a7081d23fe83ac1a8a83a97a2c6`, exact head `6a17ebd9cdb6d7ee636f8e5dd06f218006154951`. Full CI `40672733681`, clean Ubuntu `40672733668`, attribution `40672733696` all SUCCESS. GitHub-source **0.1.118**, not proof of running host installation.
- **Root cause:** `remove_user_services` used installer helper `_safe_unit_dir` even when unit directory did not exist, creating a new directory during a no-op removal. Now absent exact owner user-unit tree returns empty without file writes or systemctl, and symlink/foreign unit paths fail closed. New negative test attests missing parent/target remains absent and zero systemctl calls.
- Earlier same-session [PR #896](https://github.com/Blacksp1d3r/runner-mcp/pull/896) v0.1.117 disabled check before unlink and docs [#897](https://github.com/Blacksp1d3r/runner-mcp/pull/897) were merged with exact CI; no live host/cron/unit touched.
- **BLOCKED/NOT TESTED:** #866 M0 real external Blacky cron monitors, M2 isolated actual rootless systemd-user manager boot/crash/automatic restart/rollback and all M3–M6 live cutovers. Do not infer active process/wheel from source; preserve cron till per-role acceptance. See canonical [#866](https://github.com/Blacksp1d3r/runner-mcp/issues/866).


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=c241a43ac3226e06430f4b4dfb830c2b575ad58f7407e80149ca07120c7e9fca bytes=1161 -->
## 2026-10-28 — #866 M2 verwijderen faalt veilig; source 0.1.117 MERGED

- [PR #896](https://github.com/Blacksp1d3r/runner-mcp/pull/896) **MERGED** `84e4c539bd64e790e88dc27567e35a91d50afb6d`; exact PR-head `bc9f29ddd2ad929a60308b18ee103d3b24ce4143`. CI `40671431022` SUCCESS, clean Ubuntu `40671431019` SUCCESS, attribution `40671431067` SUCCESS; GitHub-source **0.1.117**, niet noodzakelijk live geïnstalleerd.
- **Oorzaak/herstel:** `remove_user_services` negeerde eerder een mislukte `systemctl --user disable --now` via `check=False` en verwijderde toch het beheerde unitbestand. Nu blokkeert de disable-fout vóór unlink/daemon-reload. Negatieve test: oorspronkelijke unitbytes blijven behouden na synthetische managerfout. Geen echte productieherstart of systemd-manageracceptatie geclaimd.
- **Nog open:** echte aparte rootless user-manager boot/crash/automatic restart/rollback op bevoegde disposable omgeving; externe Blacky cronstatus-monitorconsumenten op hun oorspronkelijke hosts; live M3–M6 WAIT. Production cron/user systemd niet aangepast. Zie [#866](https://github.com/Blacksp1d3r/runner-mcp/issues/866) en eerder gemergede #889–#895.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=31451ccdd5fddc98be82f2be22ebc8d029f9b8ed9cf22fd8fd3dcfb7f6b10b6f bytes=1283 -->
## 2026-10-28 — #866 M0 cron-leesfout fail-closed; source 0.1.116 MERGED

- [PR #894](https://github.com/Blacksp1d3r/runner-mcp/pull/894) **MERGED** `7cae2b5d2d32bbe5e99ad6f35a98a2a51460c27b` uit exact head `e336e870c9be5dfec3b0ac068e7d7bf9511cdc88`. Full CI `40669228365`, clean Ubuntu `40669228357`, attribution `40669228101` SUCCESS; GitHub **SOURCE** 0.1.116, geen origineel runtimebewijs.
- **Oorzaak:** `read_crontab()` interpreteerde elke `crontab -l` exitcode 1 als geen crontab. Een lees-/spool-/toestemmingsfout kon daarom bestaande onafhankelijke cronjobs doen verdwijnen bij een latere `install_cron_services()`. Alleen een exacte afwezigheidsdiagnose met lege stdout wordt nu als leeg beschouwd; andere fouten blokkeren vóór enige write. Vier negatieve tests bewijzen geen crontab-overwrite. De eerste CI vond nog een fout bij gemengde diagnostiek; exact-match hersteld en volledige exact-head CI groen vóór merge.
- **Open poorten:** M0 onbekende feitelijke externe cron-consumenten op originele Blacky; M2 geïsoleerde echte rootless systemd-user-manager boot/uitval/herstart/rollback; M3–M6 live cutover WAIT. Geen productiecron of service gewijzigd. Referentie: [#866](https://github.com/Blacksp1d3r/runner-mcp/issues/866), reeds afgeronde PRs #889–#893.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=5aaee7ec061b899cc10b9ac3e1abbd114f1b0c835b056004f490e7ecec59c73f bytes=1815 -->
## 2026-10-28 — #866 C: bescherming cron/systemd en onafhankelijke F35-job (source-only)

- **VOLTOOID, source v0.1.114:** [PR #889](https://github.com/Blacksp1d3r/runner-mcp/pull/889) merged `3b7cc80ed4f53e8c44ac2a1eb9a3b7c913d8d1c4`. Een dangling systemd-user-unit symlink wordt in de cron-coexistentiecontrole niet meer als afwezig beschouwd. Exact-head release-/pytest-/Ubuntu-/attributiechecks PASS.
- **VOLTOOID, source v0.1.115:** [PR #890](https://github.com/Blacksp1d3r/runner-mcp/pull/890) merged `f0e0c0a7c6a3fa0c03e4e0c07c8441190e478ed0`. Een vreemde of dangling latere optional unit veroorzaakt niet meer een gedeeltelijke verwijdering van eerder gestopte systemd-units. Exact-head CI, Ubuntu en attributie PASS.
- **VOLTOOID, tests-only:** [PR #891](https://github.com/Blacksp1d3r/runner-mcp/pull/891) merged `090b9d1c5dfb0e90b5da1a59d4bf40691522396a`. Synthetische onafhankelijke `17 * * * *` reviewer-cron plus bestaande MAILTO blijft byte-for-byte behouden bij managed Runner-MCP cron install/remove. Validatie `40657367404` en attributie `40657367356` SUCCESS. Eerste testfixture gebruikte foutieve ge-escapete nieuwe regels; hersteld vóór merge. Geen releasebump voor tests-only PR.
- **NIET GETEST/GEBLOKKEERD:** echte rootless systemd-user-bus boot, crash/restart en rollback in geautoriseerde disposable Linux-omgeving; daadwerkelijke externe cronconsumenten van fysieke Blacky; actuele oorspronkelijke host/runtime/wheel/poort/eigenaar en end-to-end resultaat+ACK. M0/M2 blijven partieel, M3–M6 mogen niet live worden geactiveerd. Original Blacky F35 en github-runner cron onaangeroerd; Windows Task Scheduler buiten scope. Geen andere topology, scheduler of monitor maken. Zie bestaand [#866](https://github.com/Blacksp1d3r/runner-mcp/issues/866) voor eigenaar en acceptatiecriteria.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=d005e8565ca388c8a9e52eea60684eadb4e2f252034c2bae8ad0fbad746ad6b8 bytes=2156 -->
## 2026-10-28 — #616 tweede request-headcontrole vóór cursor-CAS; SOURCE 0.1.113 MERGED

- [Runner-MCP PR #887](https://github.com/Blacksp1d3r/runner-mcp/pull/887) **MERGED** `add69f716d3ffa196f8a4612ee339faedfc29ecc` uit exact head `601ccf9e01cd31e3b1f4b931cf6ee1d54d6ea80e`, GitHub-source **0.1.113**. [Attributie #40651538952](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/40651538952), [schone Ubuntu #40651539028](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/40651539028), [volledige validatie #40651538991](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/40651538991) **SUCCESS** (Ruff/pytest/releaseartefact/clean demo). Main-bron, versie en merge readback PASS.
- **Oorzaak:** `GitHubMailboxWatcher.run_cycle` las de request-head vóór verwerking, maar schoof de cursor na resultaatpersistente verwerking zonder tweede externe headcontrole door. De bestaande lokale CAS beperkte alleen concurrente lokale cursorwijziging. **Herstel:** herlees/valideer de externe request-head vóór de bestaande `advance(expected_sha=cursor, new_sha=current_head)`; gewijzigde, onbereikbare of malformeerde remote head → bestaande cursor behouden, begrensd `DEGRADED`, geen nieuw tool/queue/hostrecht. Synthetische tests: head verplaatst tijdens persist, nieuwe HEAD tijdelijk onbereikbaar of ongeldig, tweede cyclus hergebruikt duurzamer resultaat zonder executor-replay en schuift dan cursor gecontroleerd.
- **Grenzen:** dit is géén atomair remote GitHub-ref + lokaal cursor-CAS contract: een race ná de tweede headlezing is nog mogelijk. Geen #615 durable poison-custody/terminal receipt, geen #616 complete B/C-convergentie, geen #617 geautoriseerde replay, geen echte originele client-ACK. #616 blijft **OPEN**. Actieve oorspronkelijke `github-runner` installatie is niet opnieuw geattesteerd of geüpdatet naar 0.1.113; release/update-eigenaarschap blijft bij Runner-MCP A/Fabric. Oorzaak en exacte CI blijvend geregistreerd in [bestaand issue #616](https://github.com/Blacksp1d3r/runner-mcp/issues/616); de eerdere zelfstandige Failure Museum-create actie was geblokkeerd, niet via alternatieve beheersystemen omzeild.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=9ded9e4fb79cad516a67343269327070627b420dc0a2370ca4f396477e9e6082 bytes=1741 -->
## 2026-10-28 — #866 source 0.1.111, M2 parser en foreign-unit-preflight PASS; live ONGETEST

- Runner-MCP [PR #882](https://github.com/Blacksp1d3r/runner-mcp/pull/882) MERGED `c0cd0c2f24826235d3984cba2563378f56e889fa`, tests-only: de originele gegenereerde server+tunnel-unit heeft echte Linux `systemd-analyze verify` PASS en een foutieve `ExecStart` kreeg terecht FAIL, valide CI `40647970469`. Dit bewijst alleen syntax/dependencies, **geen serviceboot**.
- [PR #884](https://github.com/Blacksp1d3r/runner-mcp/pull/884) MERGED `d7330b58fd251b3720a7a89d10a8bc278e372703`, SOURCE 0.1.111, volledige CI `40648646566`, clean Ubuntu `40648646517`, attribution `40648646484` PASS. Oorzaak gedeeltelijke overschrijving in bestaande `install_user_services`: serverunit werd vervangen vóór de oude vreemde optional unit werd afgewezen. Nu vóór alle unitupdates acht bekende paden read-only controleren; geen nieuwe supervisor of backend. Failure Museum RMCP-F-0077 toegevoegd in BESTAANDE verzameling, zonder schijnbare live incidentclaim.
- **VOLGENDE UITVOERBARE WERKSTAP:** #866 M2 echte geïsoleerde rootless `systemd --user` user-bus/boot/failure/restart/rollback-kwalificatie op een reeds geautoriseerde disposable omgeving; geen nieuwe productieomgeving, geen Blacky-script als managed Runner-MCP cron behandelen. Pas na M0–M3 plus Fabric #924/#943, #669/#341 en bewezen ACK een exclusieve enkele cron→systemd live rolactivering. Huidige oorspronkelijke cron en bestaande systemd services niet wijzigen.
- **NIET BEWEZEN:** GitHub source 0.1.111 draait NIET aantoonbaar op `github-runner` (laatst werkelijk 0.1.88), Blacky of lab; geen live migratie, echte reboot, AI-reviewopdracht of originele result-ACK door deze code-PR's.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=684b1695bc594e0fc13339a004c41c8c536b8486bb7a2c04ebbb830e84701722 bytes=2650 -->
## 2026-10-28 — #269 lokale tests + bestaande Fabric-status in één read-only snapshot; SOURCE 0.1.110 MERGED

- [Runner-MCP PR #881](https://github.com/Blacksp1d3r/runner-mcp/pull/881) **MERGED** op `3e80a62fd28dc8a80010f9ca27bc15b77da25816`, exact head `8f3784f7ec66633e9531e2014e5bce1fd9c060b2`; GitHub-bron **0.1.110**. Canonieke CI: [attributie #40647727328](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/40647727328), [schone Ubuntu #40647727361](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/40647727361), [validatie #40647727455](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/40647727455) **SUCCESS**, inclusief Ruff/pytest, toolcatalogus, versie, releaseartefact en clean demo. Main-code, toolregistratie en versie readback PASS.
- **Echte aanleiding, originele client-read:** `queue_status` 0 lokale queued/claimed/running (2 beschikbare testworkers) terwijl reeds bestaande `fabric_operational_snapshot` `agent-bus.relay=unknown`, `degraded=true` teruggaf. Lege lokale testqueue is dus geen bewijs van end-to-end idle. Nieuwe **bestaande-bronnen-aggregator** `operational_snapshot` gebruikt enkel TestRunner-status en reeds gevalideerde Fabric-lagen, toont aantallen inclusief `waiting_for_ack`; ontbrekende/ongeldige/verouderde bron blijft expliciet onbekend. `observable_layers_idle` is begrensd; `end_to_end_idle_verified=false`, `client_session_observed=false`, `original_host_attested=false`. Geen uitvoerings- of netwerkuitbreiding, geen tweede relay/controller, geen token/hostpath/prompt.
- Synthetische tests: lokale queue leeg maar upstream ACK-pending=2 blijft **busy**; werkelijk observeerbare leegte, ontbrekende lokale of Fabric-observaties, onbekende relay, stale observatie, valse tellers, duplicaat en private veldinjecties fail-closed. Echte **originele client-aanroep van nieuwe tool** is nog **NIET GETEST**: bronmerge betekent niet dat oorspronkelijke `github-runner` v0.1.110 draait. Bestaande Runner-MCP A #669/#341/#662 beheert uitsluitend de bevoegde update. Fabric behoudt gezag over upstream status en resultaten; Claude/Qwen F18/ACK is apart.
- **Issue #269 blijft OPEN** voor correcte live uitrol, aantoonbare gecombineerde status op originele client en werkelijk duurzame relay→worker→resultaat→ACK-verificatie. CI-aanloopfouten met catalogus baseline, concurrent docs-only main en statisch getal 106 zijn hersteld zonder policies te versoepelen; zie [bestaand Failure Museum](https://github.com/Blacksp1d3r/runner-mcp/blob/main/docs/failure_museum/TOOL_CATALOGUE_COUNT_AND_RELEASE_RESERVATION_20261028.md) en [#269](https://github.com/Blacksp1d3r/runner-mcp/issues/269).


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=e565f032b26b845b23a60cdf4be3867f8eb936f538744cba54564ccfce218289 bytes=1550 -->
## 2026-10-28 — #866 v0.1.109 source plan, NO cron/systemd cutover

- Runner-MCP GitHub `main` nu **source 0.1.109** via [PR #879](https://github.com/Blacksp1d3r/runner-mcp/pull/879) MERGED `878c60acef136d16cadc42709a2705ac5161e9dc` na exact-head CI `40646176117` / `40646176124` / `40646176126` SUCCESS. Oorspronkelijke releaseprioriteit #876 (0.1.108) gerespecteerd; foutieve oude draft #877 gesloten, nooit gemerged.
- M1 pure planning plus bestaande CLI `autostart plan --expected-hostname HOST --expected-uid UID --expected-port PORT --component ROLE` test alleen exact huidig owner-cronblok, bronpad/poort, Linux UID/hostname en systemd-user status zonder writes. Veilig resultaat `WAIT` of `PLAN_ONLY`; **nooit** `cutover_authorized=yes`. Code-/fixturetests groen; geen echte Linux user-bus boot/timer overgang in deze sessie.
- **Verboden conclusie:** bronversie 0.1.109 is NIET automatisch origineel-host actief (laatst werkelijk verbonden primary 0.1.88). Blacky eigen F35-uurlijkse scriptcron niet gelijkstellen aan Runner-MCP managed cron, en de fysieke Windows RTX5080-worker houdt Windows Taakplanner. Geen originele cron/service/port/update- of topologywijzigingen uitgevoerd.
- **Herbegin bij bestaande roadmap-issue #866:** gericht M1/M2 echte Linux sandbox/identiteit/rollback bewijs vóór on-actieve service/timer stage; live pas na #669/#341, Fabric #924/#943 en geaccepteerde Claude/Qwen/originele ACK; overschakelen exclusief één host/rol, geen dubbele beheerder. Maak geen nieuwe roadmap, topology, relays of supervisor.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=633f5497f91fd30aa684d6118dbfc4bc9509da0e0351430c9048a3438da480e2 bytes=1651 -->
## 2026-10-28 — #616 watcher-cursorstatus echt alleen-lezen; SOURCE 0.1.108 MERGED, live herstel open

- **Functionele bronfix** [Runner-MCP PR #876](https://github.com/Blacksp1d3r/runner-mcp/pull/876) **MERGED** squash `6762f8681dcbf42916713bf67b43ec193195e594` uit exact head `e0f5a7aa22876c20d39aaa44b93331dcfd7eb095`; source 0.1.108. Bestaande `GitHubWatcherCursorStore.read()` opent cursors met O_RDONLY en maakt/chmodt niets meer. Afwezig blijft `None`/UNINITIALIZED; onveilige bestaande rechten en ongeldige encoding falen begrensd. Bestaande `initialize/advance` mutaties en verwachte-SHA-CAS blijven onveranderd.
- **Exact-head tests**: [attributie #40644954823](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/40644954823), [Ubuntu #40644954709](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/40644954709), [volledige CI #40644954710](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/40644954710) **SUCCESS**. Geen server, cron, bronpromotie, sleutel, model of client-ACK gewijzigd. Oorzaak en fixturecorrectie geregistreerd in bestaande [Failure Museum](https://github.com/Blacksp1d3r/runner-mcp/blob/main/docs/failure_museum/WATCHER_CURSOR_STATUS_READ_CREATED_FILE_20261028.md) en [issue #616](https://github.com/Blacksp1d3r/runner-mcp/issues/616).
- **Niet afgerond:** #616 blijft OPEN voor duurzame terminale poisonquarantaine, onafhankelijke head/CAS-veilige cursorprogressie, downstream #615/#617, originele hostacceptatie en echte opdracht/ACK. De bronmerge bewijst NIET dat de actieve originele 0.1.88 watcher geüpdatet is. Eerst bestaande eigenaar Runner-MCP A/Fabric gate voor uitrol, geen nieuwe updater.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=d4a062f5c2070c5387451252d8d8ee88a924ea03c00d9257951b296988e5ad46 bytes=1800 -->
## 2026-10-28 — #297 server-toolcatalogus zichtbaar via bestaande runtime_status; SOURCE 0.1.107, LIVE blijft OPEN

- [Runner-MCP PR #874](https://github.com/Blacksp1d3r/runner-mcp/pull/874) **MERGED** `4c2f9deb1d2a7ae61b81dae18078c95a3411e7e3` uit exact head `f8f12c1c1d3a4dcf8675bb8e59837e620a3f9c9c`, SOURCE versie **0.1.107**. Exact-head commit-attributie #40641659174, Ubuntu-installatie #40641659181 en volledige validatie #40641659262 **SUCCESS**. GitHub-main source+versie readback PASS; originele server **niet** bijgewerkt.
- Hergebruik bestaande `runner_mcp_interface_schema_digest` in `build_identity`: `runtime_status` projecteert dezelfde in-process `interface_schema_digest` of `null` bij ontbrekend identiteitsbewijs. `client_catalogue_alignment_verified=false` is altijd expliciet: deze server kan de door een bestaande ChatGPT-sessie gecachete toolnamen niet controleren. Nieuwe unit/integratie-MCP-HTTP-test bevestigt gelijkheid van beide bestaande read-only statuspaden. Geen nieuwe tool, tunnel, backend, modelopdracht of uitvoeringsbevoegdheid.
- Eerdere HEAD CI faalde enkel op ontbrekende `server.json`/`glama.json` releaseversie; herstel op **alle vier** bestaande metadata (`pyproject.toml`, `__init__.py`, `server.json`, `glama.json`) en finale CI PASS. Zie bestaand [#297](https://github.com/Blacksp1d3r/runner-mcp/issues/297) voor oorzaak en bewijs; geen tweede Failure Museum of roadmap.
- **#297 blijft OPEN / LIVE NIET GETEST:** oorspronkelijke verbonden Runner-MCP rapporteerde vóór deze bronmerge 0.1.88, zonder geattesteerde geladen bron/wheel/host. Werkelijke client vs server toolcatalogusvergelijking en een verse sessie blijven onbewezen. Runner-MCP A beheert updates; Runner-MCP B #381 en Fabric/AIfordable Claude/Qwen-ACK behoren aan andere werkstromen.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=587ef828a77a4a83210af0bf926661a3cb95046cc7607e5ca542bc99aae27afd bytes=1471 -->
## 2026-10-28 — #866 handoff: systemd bronvoorbereiding, GEEN omschakeling

- Nieuwe bron op Runner-MCP `main`: 0.1.106 na [PR #870](https://github.com/Blacksp1d3r/runner-mcp/pull/870) merge `02759252b881d59d2f41ae4f1bcbadb680296b82` en [PR #872](https://github.com/Blacksp1d3r/runner-mcp/pull/872) merge `de41d0b44b6316366285e28d1723bf62a701bb71`. Alle PR-head CI/release/build/demo/clean Ubuntu/attributie PASS. Eén statusfix voorkomt directory-aanmaak door `user_service_status`; tweede fix laat de twee bestaande directe autostart installers bij een aanwezige/onleesbare peer fail-closed zijn vóór writes.
- **Live bewijs NIET aanwezig:** bron 0.1.106 is niet op `github-runner`, fysieke Blacky of `aifordable-lab` geïnstalleerd. Laatste bewezen verbonden primary was v0.1.88; oude cronmanagers en reeds bestaande lab systemd-units ONGEWIJZIGD. Geen Windows-omzetting (Windows Taakplanner blijft).
- **Ga verder bij bestaande issue [#866](https://github.com/Blacksp1d3r/runner-mcp/issues/866) M1:** ontwerp/test alleen het veilige niet-mutatieve plan/dry-run met exacte host/UID/rol/revisie en beide managers. Niet vooruitlopen op de juiste oorspronkelijke host/#669/#341 of Fabric #924/#943; M2 geïsoleerde VM boots/rollback en M3–M6 live canary zijn niet geaccepteerd. Never parallel active cron + systemd; geen nieuwe updater, relay, scheduler of registry. Eerst code en positieve/negatieve tests, dan pas een beheerde exclusieve rol-switch met herstel.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=515e9a69c11fa168a1a884341db877a8fc8da6da56f4ad86ea9bf2413c1ab372 bytes=2237 -->
## 2026-10-28 — RUNNER-MCP A #669 completed source parser, retained real operator receipt; next only missing live evidence

- Source [#865](https://github.com/Blacksp1d3r/runner-mcp/pull/865) **MERGED** at `8d6365c921d4532ebe47495911c7cff842a22c54` (v0.1.104), PR-head three workflows + merged-main #40639794355 **SUCCESS**; offline parser accepts only original wheel source-bound, hashless generated CPython `.pyc` RECORD rows and rejects foreign/duplicate/malformed. Component Failure Museum RMCP-F-0080 and #669 child state retained by merged [docs PR #869](https://github.com/Blacksp1d3r/runner-mcp/pull/869).
- **REUSE, DO NOT RECHECK:** exact original `github-runner` / `gha-runner` 0.1.88 :8000 PID3217524 startticks107811168, venv launcher slot `2973f907...`. Owner read-only installed 131/131 hashed `.py` RECORD PASS with 131 unhashed generated `.pyc`; aggregate `5457900ab1e59b7b7343253219210b2102b1b69b6fa1583c119238b770205d02` equal independently downloaded v0.1.88 canonical source-wheel 131-source aggregate (wheel SHA `4cfafb747aab16f1a6b8285873f86910ea4ff836ee3da68921dcb5ac74b23567`, builder `ce327e5d...`). Original slot SHA `2973f907...` differs by docs only.
- **NOT ATTESTED:** physical on-host wheel file SHA and already-loaded process module/generation, signed trusted nonce/authority and original six-role imported identity; cannot claim `active_artifact_digest`/source, `self_update_ready` remains FALSE. Fabric #942 independent off-target journal while original target unavailable, #943 actual standalone boot persistent no-NIC six-role autonomous rollback and NEW campaign-specific original-client terminal result + durable ACK remain WAIT. #341 local update and #662 physical promotion remain WAIT. New v0.1.104 GitHub candidate artifact `12795137017` is byte verified but NOT a deployed version; no server restart, new updater, backup/cron or replay of consumed Black/LAB ACK. Q7/B and Blacky/C scopes remain other agents'.
- **NEXT**: use existing signed serving-witness implementation and owner-qualified live process evidence, never repeat original static 131-source hash, role alias roster, A7 historical archives or SQL ACK; avoid changes to AIfordable canonical registry while other writer active.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=9f6e86d5157dae572cbd894753a2f8f17b8bc1c54c238ad38b7c45a25bddca11 bytes=1966 -->
## 2026-10-28 — Runner-MCP-B #381 Q7 launcher-cycle defect merged; live Claude admission remains WAIT

- [PR #658](https://github.com/Blacksp1d3r/runner-mcp/pull/658) **MERGED** on main at `aa8dd92daef43af016969296f145ff234f09dbbc`; exact source head `d7554fa6731e628b1f5adfb7ce8124028e60e642` had original attribution/validation workflows **SUCCESS** (38172140751 / 38172140760). Main source and regression tests re-read after merge: `FabricCodingAvailabilityQualificationRunner._validated_launcher` now bounds `RuntimeError` from a cyclic launcher or managed slots symlink alongside `OSError`; preflight returns `WAIT/fabric_launcher_unqualified`, run fails closed, zero subprocess calls in tests. **Source-only fix**, no host/runtime/model/credential action; post-merge main CI not yet independently established.
- #747 remains **CLOSED, SOURCE complete** (latest workspace defect #860 already merged). #381 remains **OPEN**: rootless fixed actuator source #628 merged but not bound to a trusted Fabric issuer/verifier. Fabric lifecycle intent [draft #1422](https://github.com/Blacksp1d3r/Runner-Fabric/pull/1422) remains docs-only OPEN/DRAFT. Correct-host aifordable-lab UID1002 PID1100/0700 owner-root observation was already canonically retained by AIfordable #736, not an installed source/wheel/port/fence proof. Current connected Q7 preflight returns `wait/q7_private_configuration_incomplete`, `dispatch_authorized=false`.
- Owners unchanged: Fabric #972 owns real Q7 operator/lease/acceptance, Fabric #1579 Qwen guest, AIfordable #609 original operator route/result digest ACK. Source-only independently verified Claude/Qwen artifact acceptance merged via Fabric #1848/#1849/#1851, but actual installed runner, correct-host admission, one real model patch and **original initiating client durable ACK** remain **NOT TESTED / NO_DISPATCH**. No duplicate relay/controller/service, no copied secrets, no retry of previously accepted host/model/SQL checks.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=6500fbef48525cbd51526b75df992016eebc28d1ae3c37169d14f47ad8303b78 bytes=2089 -->
## 2026-10-27 — #669 v0.1.103 SOURCE MERGED; #662 exact wheel candidate bytes verified

- Runner-MCP [PR #862](https://github.com/Blacksp1d3r/runner-mcp/pull/862) **MERGED** `48496be520901ae018671be83e6c9c5df55ec2c6` from exact tested head `47d3f7389aa6f852e8e2329940fe9e688a0509ea`. PR-head validation **40585464130 SUCCESS** (release admission, Ruff/pytest, wheel and demo), clean Ubuntu **40585464069 SUCCESS**, attribution **40585464168 SUCCESS**. Existing `bounded_build_identity_payload` now catches additional `LookupError` / `AttributeError` raised by the trusted input provider or serializer; fixed public unavailable envelope, no raw private exception text. RMCP-F-0079 source regression PASS. A live `build_identity` tool failure was observed, but its exact **remote root cause is NOT proven**; a source fix cannot retroactively change live installed 0.1.88.
- Existing [main push #40586067405](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/40586067405) produced **SHA-bound GitHub Actions candidate artifact 12771541616**, 853898 bytes, archive SHA-256 `1d660d620ee8e5e0c779464b645dfeed763ae96ddb52d088b9d57eeed1aa6b1c`. Independent full ZIP download: exact SOURCE_COMMIT PASS, wheel SHA `942d1b536c1814394cfe163b8e8ea26ffb708bbe102cd3a48f48b31aa79627bd`, sdist SHA `09d7af324201c5e66858d2cb5bf75a299aac605ae63772ef8a000577790cd3e5`, both SHA256SUMS PASS, both metadata versions 0.1.103, built wheel tool catalogue 106 tools PASS. **This is GitHub candidate custody only**; not actual installed or loaded original wheel proof.
- Original connected `runtime_status` still reports serving/installed **0.1.88**, active wheel/source NULL, `self_update_ready=false`. #669 real correct-host owner import/wheel/six-role evidence, Fabric #942 off-target target-loss A6, #943 independent no-NIC boot-persistent six-role revert and a NEW same-campaign original requester terminal result+durable ACK all remain WAIT. Existing role/topology/A7 custody and consumed Black/LAB SQL ACK reused. No host install, cron restart, extra updater/relay, credential, new backup or replay.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=032430ea96bb91c2bdffcb846925e5e52f8d03ab52bc5afd7a0ccb0563574f2f bytes=1648 -->
## 2026-10-27 — #341 v0.1.101 SOURCE MERGED; #662 candidate bytes verified

- [PR #859](https://github.com/Blacksp1d3r/runner-mcp/pull/859) MERGED `e196089a95061a81bd1fa780d08e6cda842ed5f7`, tested head `0ab155a7ed46b02b7e726afbc0e2295955327f89`; validation **40581848178 SUCCESS**, clean Ubuntu **40581848174 SUCCESS**, attribution **40581848191 SUCCESS**. Existing updater reports **presence-only** `provisional_baseline_wheel_present` (null outside provisional window, false missing/unsafe wheel, true staged file/path present), separate from `provisional_activation_pending`. Missing wheel keeps transaction/recovery pending and new update denied. No real wheel integrity/rollback proof; production opt-in remains OFF.
- Existing #662 main push [40582436796](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/40582436796) generated artifact **12769253653**, SHA-bound source v0.1.101, 853199 bytes. Independently downloaded full ZIP: archive SHA-256 `0f15523ef3cb3a291802fe559bb8ef8e31c8ce59eaf1c70c30de9deee511ce20` matches GitHub; exact SOURCE_COMMIT, both wheel/sdist SHA256SUMS, wheel/sdist 0.1.101 versions and 106-tool built catalogue PASS. This is source candidate custody only.
- Original connected Runner-MCP last reported 0.1.88 source/wheel NULL; reuse existing host-role mapping, escrow and prior consumed fixed Black/LAB ACK. #669 correct-host imported wheel/six-role witness, Fabric #942 independent A6, #943 actual no-NIC boot-persistent six-role rollback, and NEW same-campaign original requester result+durable ACK remain WAIT. No live install or new daemon, relay, updater, archive, backup, credential or cron change.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=ab3c479ce8a6623477fae04f5a7d5e954a19c1140f818b021856ad53a822a79a bytes=1679 -->
## 2026-10-27 — #341 A7 application integration MERGED; #662 exact candidate delivered

- Runner-MCP [PR #853](https://github.com/Blacksp1d3r/runner-mcp/pull/853) **MERGED** source v0.1.98 as `bfd246929a1434e6a572344dd125cd53d43ad2ce` (exact tested PR head `33679d3bf2a57957e4788ddee8a232def863d64f`). Exact-head validation #40576773564, clean Ubuntu #40576773598, attribution #40576773573: all **SUCCESS**. The v0.1.96 retention option is now forwarded through existing `create_app` / `build_mcp` into the same manager. **Strict explicit opt-in, default OFF**; production CLI has no opt-in.
- The **main push** validation #40577388806 completed **SUCCESS** (Ruff/pytest, demo, wheel + sdist, SHA256SUMS and commit metadata). Existing #662 release conveyor uploaded non-expired SHA-bound artifact `runner-mcp-candidate-0.1.98-bfd246929a1434e6a572344dd125cd53d43ad2ce` (**id 12768785238**, 852237 bytes). This is **GitHub Actions custody only**, not an independent rehash, signed live wheel, local escrow or installation.
- Original first-party `build_identity` still reports **0.1.88**, `source_revision=null`, `artifact_digest=null`. Reuse pre-existing original role/slot and A7 content restore evidence without rescanning/repeating accepted Black/LAB SQL ACK. Before physical rollout, #669 independent same-host imported process/wheel/signed six-role identity, Fabric #942 separate A6 target-loss journal, #943 independent offline boot-persistent six-role revert, and **new campaign-specific original-client terminal result + durable ACK** all remain **WAIT**. No host change, cron change, activation, extra relay/updater/controller, extra archive, or production permission.

<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=1503202620d5212dc8071bc5dd635dca109898d45e3fdcc84d5919eb7d6f3f04 bytes=1922 -->
## 2026-10-27 — #341 source 0.1.96 provisional baseline retention MERGED / live qualification WAIT

- Runner-MCP [PR #849](https://github.com/Blacksp1d3r/runner-mcp/pull/849) **MERGED** squash `01ed6f7be61595ced45767abcccc10e261b19c9e`; tested PR head `d6a57eccd511185e9724acecb9346e03a6338300`. Exact-head **validation 40568498378 SUCCESS** (release reservation, Ruff/pytest, built wheel, clean demo), **Clean Ubuntu installer 40568498277 SUCCESS**, **Commit attribution 40568498358 SUCCESS**. Workstream B [#848](https://github.com/Blacksp1d3r/runner-mcp/pull/848) v0.1.95 was already merged and preserved in the v0.1.96 base. Candidate collision on initial shared 0.1.95 was correctly blocked, then resolved without bypass or edits to B.
- Existing self-update now accepts strictly opt-in `retain_activation_baseline=True` (default **False**). A recorded prior baseline is required; its existing private transaction + wheel survives successful install, restart and manager reconstruction. Read-only `provisional_activation_pending` distinguishes held rollback custody; a new update is denied while transaction remains and existing emergency-stop attended recovery can restore it. This is **source functionality only**, not an installed separate A7 watchdog, remote commit/disarm or actual bad-update autonomous recovery.
- Central original `github-runner` :8000 Runner-MCP still **last physically observed 0.1.88**, connected `build_identity` returns 0.1.88 source/digest NULL. New v0.1.96 GitHub ≠ target installed/active. Reuse five process-role/Fabric alternate slot mappings, previous AF-SB-0002 content restore + wheel custody and Black/LAB fixed SQL original durable ACKs without replays. First-node WAIT: original signed correct-host six-role loaded wheel/source #669, Fabric #942 off-target A6, #943 physical boot-persistent no-NIC six-role revert and new same-campaign real original requester result/ACK.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=bc7e5f48572c1bb40fa3680ae7fbdcd8bae50984cf3cde91c30522675eee2315 bytes=1353 -->
## 2026-10-27 — #669/#341 bounded status/Doctor classification SOURCE MERGED (0.1.94)

- Runner-MCP [PR #846](https://github.com/Blacksp1d3r/runner-mcp/pull/846) squash **`11b8c1e1bf4dd7af9c7140abd3ed16d3b400fd9e`** into main 0.1.94; exact final tested PR head `cbf35171fff3e3172962d247641225b07102ce64`. Workflow **40563382669** validation (Release reservation, Ruff, 4174 pytest, wheel, clean demo), **40563382666** Ubuntu clean installer and **40563382756** commit attribution: all SUCCESS. Earlier first-head pytest regression preserved the existing Fabric continuity failure code and was corrected before this final exact-head validation. Concurrent owner-B docs from #845 retained in current main.
- Existing `runtime_status` / `runtime_doctor` now bound unexpected read failures and malformed values to degraded/WARN via existing tools only. No new update plane/relay, no live install or credential/cron/server changes. Connected original process last directly proven physical v0.1.88 (`github-runner`, owner `gha-runner`, :8000 PID3217524), not source 0.1.94; `build_identity` remains installed-tool source/wheel NULL. Reuse previous five role/PID mappings and A7 archival/custody PASS; trusted original-host loaded wheel/six-role source witness, Fabric A6 off-target, autonomous A7 on-boot revert and same-campaign original ACK remain WAIT.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=76f9134acf8b6c54a6a23b20a28f9714f415e68a538bc9ea2f453ad1d2c422be bytes=3077 -->
## 2026-10-27 — Runner-MCP-B (#381/#747) reikwijdte en bewijs (SOURCE, niet LIVE-ACK)

- **#747 SOURCE VOLTOOID:** [PR #751](https://github.com/Blacksp1d3r/runner-mcp/pull/751) is al gemerged (`601afc953495fa0c2faa511d4601186ff269e034`), met exacte head `47da001a9bb73a1624fdeb9d00f33efd72b09902` en eerder geregistreerde groene bron-CI (#747-comment). `coding_workspace_preflight(worker_id)` en `coding_workspace_prepare(worker_id, work_unit_id)` bestaan in source `server.py` en `coding_workspace.py`; ze bedienen **alleen dezelfde lokale effectieve UID en filesystem** als de server. Geen nieuwe root, disk of modelsmoke vereist.
- **#381 SOURCE VOLTOOID / LIVE GEBLOKKEERD:** fixed rootless Claude-actuator [PR #628](https://github.com/Blacksp1d3r/runner-mcp/pull/628) is gemerged, maar wordt volgens zijn eigen contract bewust niet als publiek MCP-tool geregistreerd totdat de bestaande Fabric issuer/verifier/lease/fence en eigenaar-lokale binding gekwalificeerd zijn.
- **Actuele gescheiden hostbewijzen:** AIfordable [#609](https://github.com/Blacksp1d3r/AIfordable/issues/609) meldt originele `aifordable-lab` Claude user-unit onder `aifordable-coder` herstel/preflight 5/5 PASS, loopback :8030 PID9156 en enabled; op dezelfde labhost meldde Fabric [#972](https://github.com/Blacksp1d3r/Runner-Fabric/issues/972) effectief Q7-mode FALSE, **0/7** private bindings bij bestaande qualification-dienst. Dat is een **Q7-autoriteit/configuratiegat**, geen bewijs dat Claude ontbreekt. Qwen [#1579](https://github.com/Blacksp1d3r/Runner-Fabric/issues/1579) heeft al lokale patches en onafhankelijke tests; alleen echte leased QWEN-02B + oorspronkelijke ACK blijft open.
- **Eén gerichte first-party test huidige centrale connector:** verbonden Runner-MCP `runtime_status` geeft `0.1.88`, maar serving wheel/source identiteit ontbreekt; `fabric_bridge_preflight` geeft `ready` / `mutation_enabled=false`; Q7 preflight en operational snapshot gaven interne fouten. De huidige aangeboden connector-tools bevatten géén `coding_workspace_*`-actie. Deze **centrale** endpoint kan niet als correct-owner lab/guest-werkruimte of Claude-auth bewijs dienen; dus geen remote `prepare`, start of `fabric_run_work_unit` op die verkeerde route.
- **Eigenaars:** uitsluitend Runner-MCP #381/#747 lokale actuator/workspace interface hier. LAB Fabric Q7 mode/7 velden en :8030 exclusief Fabric #972; Qwen-guest en QWEN-02B exclusief Fabric #1579; gedeelde F18 issuer/lease/fence/result+ACK via AIfordable #609. Geen tweede controller, relay, gateway, service of geheime-tokenoverdracht. Oude Claude/Qwen-smokes en Black/LAB SQL-ACK blijven geconsumeerd en worden niet herhaald.
- **NEXT:** bevoegde bestaande **correct-host** owner-route voor lokale worker-alias preflight, exacte serving source/owner/rollback en Q7 issuer-admission; daarna één nieuw uniek Claude F18 work-unit en één Qwen F18 work-unit, elk externe patchacceptatie en bewezen oorspronkelijke client-resultaat/digest + duurzame ACK. **Geen live coding-dispatch of client-ACK bewezen in deze Runner-MCP-B sessie.**


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=909b762a20929ff03b14561f39bccafb4e63d6d4fbccb53a961fdc8f4125ed64 bytes=1387 -->
## 2026-10-27 — #669 unmanaged six-role cron conflict denial (v0.1.93 SOURCE / CI gate)

- Existing `_has_unmanaged_runner_mcp_entries` detected many direct `serve` and watcher commands but **missed an unmanaged `autostart cron-run server`**, allowing a stale second server cron outside the single managed block to survive a new install. This release adds exact `cron-run <canonical-role>` token recognition using the original `CRON_COMPONENTS` registry (all existing roles, no second inventory), rejecting such outside managed entries before a crontab write. The existing read-only `cron_status` now refuses to report a healthy uniquely managed role in the presence of an unmanaged Runner-MCP supervisor outside its block; commented history is ignored. No shell, new manager, new watcher or host operations.
- Regression cases cover all canonical role names with an old unmanaged command, duplicate server rows before/after the managed block, unchanged cron content/no lock creation on refusal, and legitimate commented history. **SOURCE ONLY:** last independent physical original `github-runner` `gha-runner` :8000 proof remains v0.1.88; GitHub source v0.1.93 is not installed or serving. Five other real cron role generations/source/wheels, an independent six-role witness, Black A7 real rollback and A6 original-client ACK remain WAIT. Prior A7 archival evidence is not repeated.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=f5afa21832bdecde054909ad16849e7b7fe496b978bc5c3564e33a02bf2c1adc bytes=1238 -->
## 2026-10-27 — #669 private cron lock writer inode safety (v0.1.92 SOURCE, PR #840)

- The existing cron read-only status path was hardened in 0.1.89/0.1.90, but the separate original `run_cron_component` **writer** still used O_CREAT then `fchmod` before checking its opened inode. Candidate 0.1.92 requires O_NOFOLLOW/O_NONBLOCK, and validates regular file, actual UID owner, exactly one hardlink and private permissions by `fstat` BEFORE changing rights or invoking an existing component. Symlink, hardlink, FIFO, directory and unsafe mode fail closed without unrelated file mutation. Existing correctly private locks and absent lock creation remain functional; no second supervisor or registry.
- PR #839 consumed and merged v0.1.91. This branch was safely reset with a guarded lease to that merged `main`, preserving PR #839's original fix/handovers and moving this independent source fix to next release v0.1.92. Exact final-head release CI is mandatory before merge. **SOURCE ONLY**, not installed: physical original `github-runner` :8000 last attested v0.1.88, other five cron role imported wheels/generation, A6/A7 full recovery and fresh authentic client ACK all still WAIT. No host, cron, updater, relay or backup changes.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=834b4c737460c5a691c504070029690ed136bbed65b04d88851d8530f7fac712 bytes=1348 -->
## 2026-10-27 — #590 external-target read failures retain bounded status (SOURCE ONLY)

- Root-cause inspection on the exact original primary host found Runner-MCP :8000 physically on 0.1.88 while the separately serving Fabric :9020 remains on old `2ff81b29...`. The old Fabric source rejects missing/unqualified external-target private configuration with `ValueError`. Existing Runner-MCP `fabric_external_target_preflight/inspect` converted the sanitized `FabricBridgeError` **back into a ValueError**, causing MCP callers to see only a generic internal failure rather than a safe state.
- Source-only adjustment to the existing two read methods returns a fixed non-secret `unavailable` envelope (phase + sanitized reason, `ready=false`, mutation/execution false). No second remote probe, no credentials, installer, port, host or service actions; physical installed 0.1.88 remains unchanged. Synthetic cases cover missing/invalid peer evidence and malicious exception text. This improves error attribution, not host health or release admission; old Fabric's relay `evidence-unavailable` comes independently from absent recent synthetic-probe evidence, and Q7 central-local preflight must NOT be used to move Claude's lab-only bearer onto the control server. Connected generic failures whose first failing edge was not observed remain UNKNOWN.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=2bd9ad59139d738fbfe376086b820fb993fc71d75e50152a9ea72390a399f30f bytes=1220 -->
## 2026-10-27 — #669 cron source-role observation bound to exact local release/config (0.1.90 SOURCE)

- The **existing** `cron_status` from merged v0.1.89 accepted structurally valid managed cron commands with a foreign `--config-dir` or prior release executable as `installed`. Candidate v0.1.90 now matches the exact resolved configured root and accepts an optional expected immutable CLI entrypoint; the normal CLI's status and tunnel readiness call sites supply their own current `runner-mcp` entrypoint. Older paths, mixed release entries and foreign configs are NOT silently current. No cron, lock or host mutation; regression checks expected command, stale release and foreign private config.
- **Scope remains configuration only:** even an exact managed launcher is NOT proof that its process ran, loaded a particular wheel, emitted a scheduled completion receipt or belongs to the authenticated target host. Original `github-runner` :8000 physical v0.1.88 proof still latest; GitHub v0.1.90 is SOURCE ONLY until original-host admission. Other five live roles, signed build/provenance, A6/A7 independent rollback and original-client ACK remain WAIT. No backups/restarts/services/tunnels/credentials created.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=29a630c45d2cd6eac02627468d09344bc987b95de3a1fa90f604d17b16566e46 bytes=1239 -->
## 2026-10-27 — #669 cron status no longer writes lock files (source v0.1.89, CI gate)

- New Runner-MCP v0.1.89 source candidate corrects the EXISTING `cron_autostart.component_active/cron_status` read-only path. It previously called `_open_component_lock`, which uses O_CREAT and chmod(0600), meaning a mere status inquiry could mutate existing private lock storage. The observer now only opens an already-existing same-owner private regular lock O_RDONLY | O_NONBLOCK | O_NOFOLLOW; missing file reports lock currently unheld without creating it; symlink/FIFO/hardlink/unsafe mode fails closed. Actual `run_cron_component` still exclusively owns creation/locking and launcher behavior. New tests prove no write/permission change and no fabricated scheduled-job liveness.
- **Correct scope:** missing/available lock is a CURRENT lock observation, NOT durable execution receipt or installed wheel/source/generation evidence. The physical original :8000 v0.1.88 witness is unchanged; code v0.1.89 on GitHub is NOT installed on `github-runner`. Five other cron role generations, authenticated six-role witness, A6/A7 autonomous original recovery and same-issuer client ACK remain WAIT. No new service/tunnel/updater/backups or host work.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=9cf356be2a463248c2df34a28ed001e6a9f3ee36cd76450185978c7c19d5d811 bytes=1830 -->
## 2026-10-26 — original github-runner primary Runner-MCP server: v0.1.88 LIVE, six cron rows switched

- **ORIGINAL PHYSICAL :8000 SERVER PASS (operator observation)**: on `github-runner`, under `gha-runner`, one-shot source-installed Runner-MCP v0.1.88 from pinned Git SHA `2973f9079ebfc806926ae5c0c56587a244d68071`: original installer verified package version and Python import smoke, CLI link switched; operator replaced exactly six existing `gha-runner` cron-run commands previously pinned to v0.1.38. Reported `NIEUWE_RELEASE=0.1.88 PASS`, `CRON_0.1.88=PASS`, `GEWIJZIGDE_REGELS=6`, `OUDE_PROCESSEN_GESTOPT=4`. New original 127.0.0.1:8000 listener PID `3217524` owner `gha-runner` was independently correlated via `/proc/PID/cmdline` to exact pinned v0.1.88 release, with `NIEUWE_RELEASE_ACTIEF=True`, `OUDE_RELEASE_ACTIEF=False`, `POORT_8000=ACTIEF`. The prior :8000 PID `520762` was using v0.1.38. Shared `/usr/bin/python3.12` `/proc/PID/exe` is not an identity check for an active venv; initial exe-only conclusion was false-negative. Existing AIfordable `config/infrastructure_registry.yml` AF-SVC-0001 original-host listener updated; full operator evidence at [Runner-MCP #669](https://github.com/Blacksp1d3r/runner-mcp/issues/669#issuecomment-6427575625). No new managers/tunnels/auth/backup.
- **LIMITS REMAIN**: only primary server serving identity was confirmed; no independent imported-wheel/six-serving-role signed witness (#669), no separate live proof for five other cron roles, no authenticated original ChatGPT result+ACK, no native self-update readiness, no A6/A7 cutover/rollback qualification. Previously protected v0.1.38 retained. Older entries claiming original :8000 still v0.1.38 were true at the historical dates but are superseded for the **primary :8000 server** by this current observed state.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=a5b409c5894ef109ab68cb7074ce6e4552459c9f5fb70ab36c91b7db381609a8 bytes=1323 -->
## 2026-10-25 — #669 v0.1.88 source hardening merged; active serving wheel still unverified

- [PR #834](https://github.com/Blacksp1d3r/runner-mcp/pull/834) merged `ce327e5db688fe6bae835a4c181824320f01f762`, all exact-head CI SUCCESS (validation `40228298337`, clean Ubuntu `40228298330`, attribution `40228298325`). The existing signed serving witness comparator and six-role independent process-pin gate now require exact built-in types on independent authority values, removing Python string subclass equality confusion; adversarial regression test added. Failure Museum `RMCP_F_0074` and child STATE document source-only result. No new trust issuer or tool/controller.
- Do NOT restart/reinstall based on merged 0.1.88. Original attached MCP remains actually serving v0.1.38 with `active_build_provenance_verified=false`, original source/digest null and `self_update_ready=false`; live original six-role imported process/wheel-generation witness #669 is outstanding. Historical wheel/RECORD/112 aggregate and original A7 independent custody are ALREADY PASS and should not be rerun. Fabric #943/#1650 needs independent real Black no-network six-running-role rollback and campaign good ACK, not a new wheel hash; #942 A6 off-target journal still separate. No physical host, config, PID, port, storage or auth change.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=bf9452be5a77dff10cbcca202ffa2053ee2c8755b86b82b6f4632353999cbb7c bytes=2372 -->
## 2026-10-24 — #587 original-host bounded protected archive BACKUP SOURCE merged 0.1.87; physical/live WAIT

- **New implementation in the EXISTING Runner-MCP (not second updater):** [PR #831](https://github.com/Blacksp1d3r/runner-mcp/pull/831) merged as `4ed797b400438c155ab88e24c592908d69238cfa`, version 0.1.87; ALL six CI checks green incl Ruff/pytest, tool catalogue 105 names, source/version reservation and metadata, build, clean demo, missing-venv install smoke. Source-only callable `fabric_release_archive_mirror_backup()` is zero-argument and gated by existing `ActionClass.BACKUP`/operator stop/retention + independent volume readiness. It takes EXACT active+previous protected revisions from trusted local Fabric transaction; reuses owner-installed Git-blob-checked first-party custody `f00f1f674a2d9ddbb8466b9b93cf5a425bb32508` and mirror `612448169e8a5e5fc5234858928c5e3f3bbb9b43`, performs immutable idempotent verify of BOTH, bounded receipt, no restore/update/prune/network credentials, and tests denial/corruption/transaction changes. [#587 source receipt](https://github.com/Blacksp1d3r/runner-mcp/issues/587#issuecomment-6388830747).
- **IMPORTANT: not a live host activation.** Original physical `github-runner` Runner-MCP process port8000 PID520762 still last operator-attested installed **0.1.38**, actually serving Fabric port9020 PID1784445 previous `2ff81b...` slot (not Fabric protected transaction-active `787037aa...`). Original private 3/3 mirror bindings on disk (0.1.38) PASS, but currently serving process has NOT reloaded them. Original 2/2 physical second-volume archive PASS (#587 storage slice), and real zero-network disposable both-direction Fabric rollback PASS ([#588](https://github.com/Blacksp1d3r/runner-mcp/issues/588)) already accepted. **Do not repeat.**
- **Next only:** qualified original-host six-role source/wheel provenance [#669](https://github.com/Blacksp1d3r/runner-mcp/issues/669) and A6/A7 [Fabric #943](https://github.com/Blacksp1d3r/Runner-Fabric/issues/943) recovery admission before source 0.1.87 physical install/cron reload. Then prove the LIVE original-client authenticated no-argument BACKUP action returns 2/2 idempotently with unchanged actual Fabric and MCP process/storage state. GitHub merge is not evidence of original install; no risky parent process restart or second manager/relay. #587 OPEN.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=ad40bc313429473a390cccf445b3f80dcc2522afd0a8ccdaf05a233ea35d10ef bytes=3457 -->
## 2026-10-24 — #588 ORIGINAL physical 2/2 OFFLINE Fabric recovery drill PASS (NOT live restore)

- **Actual physical `github-runner` operator receipt, not synthetic/source-only:** owner `gerard` transferred SHA256-pinned one-shot v2 test `cca886f29a48d7aa23702bc0141c03929515baffe135170fda87b396110b0493` and ran it as actual service UID `gha-runner` inside OS-isolated `unshare --mount --net` namespace with `setpriv` drop. Original PID520762 Runner-MCP 0.1.38 (8000), PID1784445 Fabric old `2ff81b...` (9020) executable/startticks guarded. Canonical AIfordable AF-VOL-0001 UUID / device identity PASS; existing mounted second-disk immutable archived active `787037aaabfd20164587a1247d8f5f124b1d806c` and rollback `2ff81b299e8d0b3f156d666ddc9719b97657664e` reverified with original first-party checksum/custody and exact archived BOOTSTRAP.py source. Production HOME and separate archive device were bind-remounted read-only *inside* temporary mount namespace; network namespace had only `lo`. No new relay/updater/service/credential.
- **Real end-to-end disposable result:** original installed `control_plane_archive_import.stage_archive` imported both second-medium archives into a separate private candidate HOME; real serving-generation `FabricUpdateManager.local_readiness` accepted both exact bundles **after** initial baseline offline install; existing Fabric BOOTSTRAP.py `validate_bundle/install_initial/apply_update/rollback_update` performed both directions: `OFFLINE_2ff81b29_TO_787037aa_ROLLBACK=PASS`, `OFFLINE_787037aa_TO_2ff81b29_ROLLBACK=PASS`. Operator also returned `TESTBESTAND=VERIFIED`, `PHYSICAL_VOLUME_UUID=PASS`, `ORIGINAL_HOST_AND_ARCHIVES=PASS`, `BOTH_PROTECTED_REVISIONS=PASS`, `DISPOSABLE_CLEANUP=PASS`, `LIVE_TRANSACTION_UNCHANGED=PASS`, `NETWORK_ISOLATION=PASS`, `NO_PRODUCTION_CHANGES=TRUE`. The actual serving Fabric `2ff81b...` and transaction-active pin `787037aa...` are distinct and were NOT switched on production. [Physical evidence/diagnosis on #588](https://github.com/Blacksp1d3r/runner-mcp/issues/588#issuecomment-6388598143).
- **Earlier false failure resolved:** v1 `SECONDARY_UUID_CHANGED` occurred because `findmnt -o UUID` inside readonly *bind mount* returned no UUID; it did NOT prove a physical disk change. v2 checked canonical block-device identity via `/dev/disk/by-uuid` plus mount `st_dev`, and pre-namespace physical UUID verification succeeded. Both first-party owner-installed `control_plane_bundle_custody.py` Git blob `f00f1f674a2d9ddbb8466b9b93cf5a425bb32508` and importer `3dfb55cff78c02c7e1ddfb4f4c4e4a0cc787fa6f` were previously already available under existing `~/.local/share/runner-fabric/offline-release-archive/tools`; earlier `NOT_INSTALLED` was a wrong guessed `~/.local/state` path, NOT missing software. No duplicate tools installed.
- **Status/scope:** #588 **physical two-revision same-host secondary-device offline disposable recovery acceptance PASS**; do not repeat validated tests. Still **NOT** live production restore, six-role automatic offline A7 rollback [Fabric #943](https://github.com/Blacksp1d3r/Runner-Fabric/issues/943), entire-host/offsite DR, or serving Runner-MCP mirror config reload/managed `ActionClass.BACKUP` endpoint [Runner-MCP #587](https://github.com/Blacksp1d3r/runner-mcp/issues/587). Keep these independent items OPEN. No change to canonical AIfordable physical topology necessary: AF-VOL-0001/AF-SB-0001 already registered and scoped-qualified.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=7e64bfe365c8411f27938aca02865750bb1d7bf769fb98d82fa8506c9725a5cb bytes=2226 -->
## 2026-10-24 — #588 real Runner-MCP local reader exercised in disposable CI; original-host offline restore WAIT

- **SOURCE+CI MERGED, NOT PHYSICAL RESTORE:** [Runner-MCP PR #828](https://github.com/Blacksp1d3r/runner-mcp/pull/828) tested exact head `840da502a1437d4c9ea69c81bdd5575b4c470717`, all five checks SUCCESS (Ruff+pytest, release reservation, artifact build, clean end-to-end demo and attribution), squash main `2b224210a1b2a436087800e1dc66499ae75cd6f2`. The actual `FabricUpdateManager.local_readiness` parser accepted two **synthetic** exact-revision local bundles strictly inside a separate disposable HOME/config, rejected damaged wheel/bootstrap/commit and symlink, and left an outside-production transaction sentinel byte-identical. The existing `ProtectedReleaseRestoreQualification` correctly rejected parser-only evidence as an incomplete restore.
- **Already accepted from the original physical host, DO NOT REPEAT:** both actual protected Fabric release archives `787037aaabfd20164587a1247d8f5f124b1d806c` and `2ff81b299e8d0b3f156d666ddc9719b97657664e` have real separately mounted second-physical-disk immutable custody, 2/2 checksums/365d/CUSTODY bytes PASS (Runner-MCP #587). The original managed Runner-MCP remains installed/serving 0.1.38 as last physically witnessed; owner-private 3/3 mirror storage settings are persisted ON DISK only, not reloaded into the running process. Do not infer original-host serving revision from the connected MCP endpoint.
- **Remaining #588 physical acceptance:** exact original `github-runner` same-host admission and qualified disposable OS/network isolation; import both actual SECOND-VOLUME archived bundles only to disposable local custody via the existing parameterized Fabric importer (never its CLI live-default path), run the *actual installed* Runner-MCP local reader and isolated bootstrap preflight/apply/rollback, prove cleanup and byte-identical live transaction/service state before/after. No release switch, operator cron restart, production restore, no new tunnel/updater/authority. #588 stays OPEN. Separately #587 managed zero-argument BACKUP path/live config reload remains OPEN; #924/#943 full six-role offline update/ACK remain unqualified.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=fcf6f5ac4b8de5831e72907d67267c80a251316ad443eecd80ddcc9a07e6b864 bytes=2536 -->
## 2026-10-24 — ORIGINAL physical #587 independent second-disk protected release archives 2/2 PASS; managed MCP path and #588 restore still pending

- **Verified real host outcome, NOT GitHub source or synthetic CI:** human operator on actual `github-runner` as original `gha-runner` owner used the already-installed and exact-source-pinned original first-party Fabric archive/mirror utilities. Original MCP 8000 PID520762 0.1.38 and Fabric 9020 PID1784445 old `2ff81b...` preserved (`NO_SERVICE_RESTART=TRUE`), independent canonical AF-VOL-0001/AF-SB-0001 mounted and ready. Original owner-private `runner-mcp.env` three storage bindings persisted atomically, original rollback config securely retained, source-loaded 0.1.38 in-memory readiness using saved values PASS; **currently serving MCP 8000 has not been reloaded** and last connector readiness was `storage-bindings-unconfigured`. `PERSISTENT_STORAGE_READINESS=PASS` is disk/config-only.
- Existing transaction exact protected active `787037aaabfd20164587a1247d8f5f124b1d806c` and rollback `2ff81b299e8d0b3f156d666ddc9719b97657664e` pins read-only PASS before/after copies. Source original 365d SHA256 custody PASS 33 files each; the **original first-party mirror copied BOTH to registered distinct physical disk**, `alreadyStored=false`, `separateDevice=true`, `status=PASS` for EACH. Active 11,006,889 bytes, rollback 10,998,819 bytes. Re-read both second-disk immutable copies with first-party verifier (exact revision, 33 files, SHA256, 365d PASS) and compared original/mirror `CUSTODY.json` byte-identically: `INDEPENDENT_PROTECTED_PAIR=PASS`. No auto prune/delete, reboot, service restart, rollback/update, mirror of other unrelated versions or offsite copy.
- **Scoped acceptance only:** actual physical second-volume 2/2 archive result completed. Runner-MCP [#587](https://github.com/Blacksp1d3r/runner-mcp/issues/587#issuecomment-6387576945) remains OPEN until original serving #586 readiness after governed no-role-loss reload and caller-zero-arguments `ActionClass.BACKUP` managed mirror route/negative tests are live attested; [#588](https://github.com/Blacksp1d3r/runner-mcp/issues/588#issuecomment-6387580133) can start disposable OFFLINE restore from real independent disk but is OPEN pending actual installed Runner-MCP reader + preflight/apply/rollback + cleanup evidence for BOTH protected releases. Same-machine second disk is disk-failure resilience, **not entire-host/offsite DR**. Do not duplicate inventory, updater, relay, storage namespace or auth.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=51cb0a5237d88d27ec8f401d9828c946d2c14149187e6857e4f45cdd49b20dd8 bytes=2232 -->
## 2026-10-24 — #587 original physical mirror TOOL installed, but live #586 private bindings not yet configured

- Actual `gerard@github-runner` original-host operator receipt: existing Runner-MCP 8000 PID520762 serving 0.1.38 and Fabric 9020 PID1784445 serving old 2ff slot, canonical mounted AF-VOL-0001 and fixed private child AF-SB-0001 all PASS; owner `gha-runner` 0700 tools parent and absent exact mirror file verified before install. Existing **first-party** Fabric release `7befab296aba4ff0b17c95d3c0610a1406a2539b` mirror source Git blob `612448169e8a5e5fc5234858928c5e3f3bbb9b43` installed as just one managed tool `control_plane_bundle_mirror.py` (owner `gha-runner`, mode 0600), post-install exact source hash match and owner-run `--help` import smoke PASS. `MIRROR_TOOL=INSTALLED_SOURCE_MATCH`, `NO_SERVICE_RESTART=TRUE`, `NO_MIRROR_COPY=TRUE`.
- Earlier same physical original host existing immutable **primary** protected transaction pair archives PASSED independently: active transaction revision `787037aaabfd20164587a1247d8f5f124b1d806c` (33 files / 11,006,889 bytes), rollback `2ff81b299e8d0b3f156d666ddc9719b97657664e` (33 files / 10,998,819 bytes), both SHA256/365d, `PRIMARY_PROTECTED_PAIR_ARCHIVED=PASS`; five primary releases retained, no prune. The currently serving Fabric process still runs the old 2ff slot; transaction active != serving process.
- Last **LIVE** connected Runner-MCP #586 `fabric_release_archive_mirror_readiness` still reports `configurationState=unconfigured`, `reasonCode=storage-bindings-unconfigured`, `ready=false`, `mutationEnabled=false`. One on-disk standalone mirror tool smoke-test is **NOT** serving process configuration, trusted guarded MCP copy authorization, physical 2/2 second-volume backup or offline restore. Next: safely verify the three owner-private paths via existing on-disk 0.1.38 read-only readiness as actual service UID, identify actual serving private configuration/management and recoverable restart plan, then qualify correct original bounded binding before mirror actions. No duplicate registry/updater/relay/approval/auth. [Physical #587 receipt](https://github.com/Blacksp1d3r/runner-mcp/issues/587#issuecomment-6387382994). #587/#588 remain OPEN.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=d7185c1928f90b8a303d49c5ae8c4f9c7873b2884b410b23e71b5f161af3f7bd bytes=2760 -->
## 2026-10-24 — #587 physical archive namespace accepted; LIVE Runner-MCP #586 configuration still UNCONFIGURED

- Real original physical `github-runner` Fabric #1397 accepted **one** fixed `release-archives` child on the registered independent ext4 AF-VOL-0001: owner-run fixed protected bootstrap returned `FIXED_ARCHIVE_ACCEPTANCE=created-verified`, independent owner/mode/mount readback `gha-runner:gha-runner 0700` + correct UUID and `ORIGINAL_HOST_ARCHIVE_VERIFIED=PASS` / `NO_SERVICE_RESTART=TRUE`. AIfordable canonical single machine-registry AF-SB-0001 `qualified:true` merged via #671 after CI PASS, while the **whole** data volume's other backup/restore/F34 roles remain `qualification-pending`. Fabric #1397 CLOSED (namespace only), not 2/2 release archive copies.
- **NEW LIVE READ-ONLY MCP evidence after physical bootstrap:** existing connected original Runner-MCP 0.1.38 still returns `fabric_release_archive_mirror_readiness` `configurationState=unconfigured`, `reasonCode=storage-bindings-unconfigured`, `ready=false`, source/mount/mirror readiness flags all false, `mutationEnabled=false`. `runtime_status` reports provenance `active_build_provenance_verified=false`, `self_update_ready=false`; existing Fabric bridge preflight reports serving original Fabric revision `2ff81b...` and no A6 binding yet. This is a **missing original serving process owner-private binding**, not evidence that the new namespace is missing/wrong.
- Reuse already-merged #586 `fabric_release_archive_mirror_readiness.py` and its three **PRIVATE** env roles (`RUNNER_MCP_FABRIC_RELEASE_CUSTODY_ROOT`, `RUNNER_MCP_FABRIC_RELEASE_MIRROR_MOUNT_ROOT`, `RUNNER_MCP_FABRIC_RELEASE_MIRROR_ROOT`); never hardcode/invent caller-supplied source/custody paths or duplicate AIfordable topology. Physical scope already verified; independently identify/check the trusted current protected primary archive custody root, exact original service manager and currently installed module/venv/source before any config change. Only existing authorized owner-private config persistence, approved process recovery and no other service roles lost. Source-only PR merge cannot change the current serving process environment; no blind production update/restart.
- #587 remains **OPEN** pending actual live `ready=true` and two independently SHA256/provenance-verified immutable protected release archives stored/read back on that exact second device. #588 remains OPEN pending real disposable offline restore. No new relay, updater, controller, privilege path, mount, secret leak, protected-set copy or restore happened in this chat. Original operational receipt: [Runner-MCP #587 issue comment 6386724250](https://github.com/Blacksp1d3r/runner-mcp/issues/587#issuecomment-6386724250).


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=9923d2b9b718ddd2d6a9be1df9433016b631e4f335abf834770c1e43d880d92e bytes=1400 -->
## 2026-10-24 — Fabric Release artifact discovery vs update capability; bounded metadata preflight SOURCE

- Newly published existing Fabric GitHub prerelease SHA `ccb2aa334983df07a096028da4024bbe52245f0b`, exact-head owner workflow #40068489705 SUCCESS, all 33 SHA-256 assets, offline install and synthetic rollback PASS. **NOT physically installed** on original primary.
- Existing Runner-MCP `fabric_update_readiness` reads Actions artifacts only, yielding `actions_run_unavailable` for GitHub Releases. The manager already implemented independent read-only `release_assets_readiness` (fixed GitHub repo/tag/ref and digest coverage). Small source-only tool wrapper `fabric_release_assets_readiness` exposes that existing metadata validator with explicit `source=github-release`, safe failures and audit. NEVER bridge its `state=ready` to `fabric_update` or claim staged/install authority.
- Original live Runner-MCP remains v0.1.38, previously attested active PID and wheel files unchanged, old Fabric slot lacks new archive bootstrap, same-host A6/A7 six-role offline recovery and authorized private namespace provider absent; AF-SB-0001 stale/unqualified. Safe next owner: original physical first-party exact-target recovery/provenance, existing local-custody/import route, then bounded privileged provider, namespace and independent archive restore. No server changes from this source task.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=aca749e0b83b1bfbb218414ce6605843b4395a47ee7ca32165cc3c7f952a18c5 bytes=3402 -->
## 2026-10-23 — #669 original v0.1.38 GitHub wheel ↔ physical installed Python bytes MATCH (NOT loaded generation)

- **NEW ORIGINAL-HOST VERIFIED RESULT — PASS, no host change:** On original physical `github-runner` as actual `gha-runner` with original Runner-MCP PID520762/startticks36045221 and Fabric PID1784445/startticks72680080 guards, an independent calculation from the **actually installed 112 `runner_mcp/**/*.py` module bytes** produced exact canonical path/NUL/SHA256/LF digest `d49f2420f76ab3154e827b56393b509275fd386531ab97b923e43a2ee6bd4999`, identical to the independently verified existing GitHub Actions historical 0.1.38 wheel candidate. Physical sanitized receipt: `HISTORICAL_0_1_38_MATCH=PASS`, `MODULES_COMPARED=112`, `LOADED_MODULES_VERIFIED=FALSE`, `RESTORE_TESTED=FALSE`, `NO_CHANGES=TRUE` ([#669 authoritative operator result](https://github.com/Blacksp1d3r/runner-mcp/issues/669#issuecomment-6374329377)). **DO NOT repeat** 112-to-112 RECORD or this artifact byte-match inspection. This supersedes the older recovery-candidate-only pending comparison below, but **does not** prove imported six-process code, exact original wheel archive used during historical installation, or original live source/wheel attestation.
- **Existing historical artifact provenance:** Successful exact-source GitHub Actions run `39062118181`, artifact `12111995907`, source commit `d2dce33c436794fb90ce78cb12d1a7f27b4243d3`, wheel SHA256 `316c90dd66f139623e5f12efb59b1f7a7a84876e68de477c218ff98c13115adf`, outer GitHub artifact SHA256 `651e1ca9d2eaef0e83214c5fc2aec3fdf0cccd3eb61dd03606ce82357c3dedf0`. An **isolated** Python 3.13 `pip --no-index --no-deps` installation and metadata smoke test of the candidate succeeded outside the physical production host; not a full dependency/cron/Fabric/Agent Bus recovery. GitHub verified artifact expiry `2026-11-16T19:22:59Z`; preserve ONLY using existing qualified private custody before it expires.
- **Storage still DENIED:** Original registered `AF-VOL-0001` independent volume mount/UUID/ample free space pass, current owner venv 86 MiB, but existing registered `AF-SB-0001` archive namespace is **MISSING**, parent is **NOT WRITABLE** to `gha-runner` and binding `qualified=false`; first-party readiness `storage-bindings-unconfigured`. Existing Fabric namespace admission is policy-only and cannot create folder/write/authorize user; no sudo mkdir, fallback to another project's directory, new mirror/updater or privileged host mutation. [#669 namespace receipt](https://github.com/Blacksp1d3r/runner-mcp/issues/669#issuecomment-6374278037).
- **Next genuinely missing physical gates (not another source version increment):** existing AIfordable/Fabric authority must admit the exact registered owner-private archive namespace/binding; independently preserve the matching historical wheel and exact original venv dependency+six cron role launch bindings; qualify a separate networkless full offline return including proper executables, dependencies, current Fabric peer and Agent Bus, then independent original target A6/A7 and controlled rollback. Source-only GitHub current v0.1.85 remains **not installed**; original first-party is 0.1.38 with active revision/digest NULL and `self_update_ready=false`. No live issuer activation, Black SQL request/terminal digest/original-client ACK or Claude/Qwen dispatch is proven; #669 OPEN.

---

<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=4bbad8352b273f59016fa15d55aae491684b0b0393346e3135698478d8620d50 bytes=3341 -->
## 2026-10-23 — #669 HISTORICAL 0.1.38 WHEEL CANDIDATE FOUND; SAME-HOST BYTE MATCH AND OFFLINE RESTORE STILL WAIT

- **NEW EXISTING historical artifact (qualified CANDIDATE ONLY):** Other parallel #669 work located an unexpired original [GitHub Actions success run 39062118181](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/39062118181), artifact ID `12111995907`, for pinned 0.1.38 source commit `d2dce33c436794fb90ce78cb12d1a7f27b4243d3`. The artifact was downloaded and checked **outside the original host**: archive SHA256 `651e1ca9d2eaef0e83214c5fc2aec3fdf0cccd3eb61dd03606ce82357c3dedf0`; inner original wheel SHA256 `316c90dd66f139623e5f12efb59b1f7a7a84876e68de477c218ff98c13115adf`, 112 Python member paths with complete internal RECORD checks and 0.1.38 metadata. The expected canonical sorted `relative-name/NUL/sha256-hex/LF` digest for these **112 Python files** is `d49f2420f76ab3154e827b56393b509275fd386531ab97b923e43a2ee6bd4999` (see [#669 artifact investigation](https://github.com/Blacksp1d3r/runner-mcp/issues/669#issuecomment-6374237217)). This validates that archived **candidate**, NOT which bytes the original server loaded or whether the exact installed distribution matches; GitHub retention may expire.
- **Original physical snapshot-size/volume READ-ONLY PASS:** Separate correct-host owner inspection measured original running parent venv: `VENV_FILES=3556`, `VENV_SIZE_MIB=86`, `VENV_UNREADABLE=0`. Existing registered separate archive volume `AF-VOL-0001` mounted with UUID identity and distinct device PASS, available ~6931 GiB; **`RELEASE_ARCHIVE_NAMESPACE=NOT_VERIFIED`**, no snapshot taken, no storage write authority (see [#669 physical observation](https://github.com/Blacksp1d3r/runner-mcp/issues/669#issuecomment-6374215878)). The first-party archive readiness remains unconfigured; preserve AIfordable registered volume/service/namespace ownership and never write to an unqualified volume namespace or other projects.
- **One NEW bounded read-only acceptance, not redo of RECORD:** Have the authorized SAME ORIGINAL `github-runner`/`gha-runner` owner, with unchanged six process generations/venv guard, calculate the **canonical aggregate of installed 112 Python modules** using the artifact's exact sorted filename + `NUL` + lowercase content-SHA256 + `LF` convention and compare to the fixed digest above, without copying wheel to original host or revalidating already-PASS installed RECORD against itself. MATCH proves installed Python files correspond to historical candidate; does NOT prove in-memory loaded modules or preserved rollback. MISMATCH/unknown STOP and record discrepancy.
- **After a MATCH:** preserve the existing unexpired wheel in the **already-authorized protected release custody** through existing Fabric #924/#943 authority only when the exact private archive namespace and independent restore route have been qualified; replay a network-disabled disposable offline restore of the original runtime and six startup bindings, with old and target generations protected. Runtime #669 may assert active revision/wheel only after independent in-memory import/process witness AND original-client same-generation confirmation. No self-update, pip, cron restart, issuer activation, new relay/updater, unapproved archive namespace modification, or false live acceptance.

---

<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=beaf62c4f545908358e5199e4e6a9abe5f8c5cffac0ee5f016575a8b7027aaef bytes=4089 -->
## 2026-10-23 — #669 original 0.1.38 rollback wheel custody NEGATIVE (bounded original-host scope), recovery still WAIT

- **NEW PHYSICAL READ-ONLY OPERATOR EVIDENCE (NO HOST CHANGE):** On verified original physical `github-runner` as `gha-runner`, after preserving all six already-attributed active cron/Fabric process generations, existing `self-update-install-artifacts` locations returned `BASELINE_WHEELS=0`, `BASELINE_VERSION_0_1_38=0`, `TARGET_WHEELS=0`, `TARGET_VERSION_0_1_38=0`, `UNVERIFIED_ENTRIES=0`, `INSTALLATION_CHANGED=FALSE`, `NO_CHANGES=TRUE`. An earlier 112-Python-RECORD comparison proved installed parent distribution v0.1.38 internally consistent. Absence in these **two scoped locations** is NOT proof no qualified backup exists anywhere. Do not repeat either completed scan; exact receipts in [Runner-MCP #669](https://github.com/Blacksp1d3r/runner-mcp/issues/669#issuecomment-6374115324) and [Fabric #924](https://github.com/Blacksp1d3r/Runner-Fabric/issues/924#issuecomment-6374117938).
- **SOURCE VERDICT / no false recovery claim:** Existing `src/runner_mcp/self_update.py:_run_job` stages rollback baseline wheel from a Git clean-head that must match recorded baseline commit; original runtime Doctor still FAILS `source_baseline_drift` + `active_revision_unavailable`, `self_update_ready=false`. Existing `src/runner_mcp/self_update_install.py:install_recovery_state` returning `clear` and public `install_recovery_pending=false` mean **no outstanding install transaction**, NOT the presence of restorable old wheel. Its `verify_runtime()` runs a NEW subprocess import, not attestation of in-memory imports of the six already-serving processes. The actual first-party current loaded+installed is v0.1.38, active source revision/digest NULL, verified false; GitHub v0.1.85 PR #818 is SOURCE ONLY, NOT installed.
- **Separate independent recovery deficiencies:** First-party `fabric_release_archive_mirror_readiness` remains `unconfigured/storage-bindings-unconfigured`, primary/mirror distinct device not proven. It is an archive-storage gate, not proof of any retained original Runner-MCP 0.1.38 wheel. `fabric_continuity_status=unavailable`, external submission disabled. Physical off-target Fabric #1617/#942 A6 original journal/target-outage readback, #943 networkless A7 six-role rollback and #924 original-host installed wheel/source/recovery receipt remain WAIT. Existing original machine issuer authenticates fixed GET but Black SQL POST→claim→terminal digest→same-original issuer ACK still NOT TESTED.
- **SHORT NEXT ACTION, existing owners:** Fabric #924/#943 must inspect only explicitly approved existing independent recovery custody (do not broad-search secrets). If no trusted original exact 0.1.38 immutable wheel remains, first qualify an owner-private byte-verified snapshot of the **exact currently installed original runtime environment(s)**, interpreter/dependency closure and six previously verified launch bindings using the EXISTING update/recovery custody. A copied venv alone is NOT rollback evidence: independently rehearse offline restore to real expected executable/venv/startup layout in an isolated authorized non-serving copy, reject altered module/permissions/absolute-shebang assumptions, and preserve previous good original without touching active services. A6/A7 real recovery, monitored promotion and original-client receipt are separate subsequent physical gates. Do NOT create a second updater/relay, synthesize an old wheel SHA from Git history, treat a fresh Python import as already-serving proof, relocate credentials, run pip/install, restart cron roles or enable missing services.
- **Ownership and status:** Runner-MCP #669 remains **OPEN** (software provenance/loaded generation unverified), Fabric #924/#943 own release/rollback, AIfordable #585 existing private issuer. Source audit recorded [#669](https://github.com/Blacksp1d3r/runner-mcp/issues/669#issuecomment-6374211387) and [Fabric #924](https://github.com/Blacksp1d3r/Runner-Fabric/issues/924#issuecomment-6374212668). No production change.

---

<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=a045ae924e4ccb1a7fcb8241c0c670a18f78f91e3c86fa239ac3ad03e60f9437 bytes=3010 -->
## 2026-10-23 — #669 original Agent Bus command PID PROVEN; six declared cron roles now attributable, imported code WAIT

- **NEW PHYSICAL ORIGINAL-HOST PASS / NO CHANGES:** Original `github-runner` as service owner `gha-runner`, guarded original Runner-MCP PID520762/startticks36045221, original Fabric Agent PID1784445/startticks72680080 (child of 520762), and original Agent Bus cron-lock-holder PID340238/startticks6855214. Exact operator sanitized output: `ORIGINAL_GENERATIONS=VERIFIED`, `AGENT_BUS_COMMAND=MATCH`, `AGENT_BUS_MANAGER=CRON`, `EXECUTABLE_IMAGE_SAME_AS_SERVER=False`, `LOADED_MODULES_VERIFIED=FALSE`, `NO_CHANGES=TRUE`. PID340238 executes actual existing Fabric CLI `agent-bus-run`. Existing Runner-MCP source `src/runner_mcp/agent_bus_worker.py` delegates to Fabric CLI, so different executable inode from Runner-MCP server is **not** evidence of a failure or wrong server; it is **not** trusted executable/wheel provenance either.
- **SIX DECLARED CRON ROLES NOW PROCESS-ATTRIBUTABLE, NOT SAME BUILD:** server PID520762, topology heartbeat PID520763, GitHub watcher PID520758, completion watcher PID520760, Agent Bus PID340238 (Fabric CLI, older process generation), Fabric qualification agent PID1784445 (actual `agent-serve-qualification` and verified owner of original loopback port 9020). The Fabric process is proven serving despite not holding the optional Fabric cron-exclusive lock; do not start duplicate agent. Tunnel/live overview are not configured in this cron block and are NOT part of this six-role acceptance. All six have role/process evidence; this is NOT proof their Python modules, exact executable release, source revision or wheel hashes agree. Re-running original cron/lock census, 112 parent Runner-MCP RECORD, 407 prior Fabric RECORD, prior old doctor, original credential GET or PID340238 `agent-bus-run` command check would duplicate already completed work.
- **#669 STILL OPEN / exact remaining acceptance:** original-client connected v0.1.38, `active_build_provenance_verified=false`, trusted active source and artifact digest NULL, `self_update_ready=false`; installed on-disk distribution RECORD matched prior but current in-memory imports for each role remain UNVERIFIED, original immutable wheel/build receipt and protected previous-good release for all roles unproven. Separately preserve A6 `0/11`, physical A6/A7 rollback/recovery and original Black SQL terminal result/ACK as independent gates, not interchangeable with process census. Next owner-correct-host **bounded read-only** six-role runtime executable/interpreter/installed slot and imported-generation attestation, followed by independent wheel archive/receipt custody checks and Fabric #924 recovery; no CLI restart/update, token relocation, second relay or fabricated digest. See [#669 exact process proof](https://github.com/Blacksp1d3r/runner-mcp/issues/669#issuecomment-6373441403), [Fabric #924](https://github.com/Blacksp1d3r/Runner-Fabric/issues/924#issuecomment-6373442745).

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=7094551925b9d08d9d14368ef0ce210541b44a9dacecb685a58e00869bc7d00a bytes=4121 -->
## 2026-10-23 — #669 original github-runner cron roster PARTIALLY VERIFIED; loaded generation WAIT

- **Read-only physical observed owner/correct host:** original `github-runner` / `gha-runner` verified Fabric listener. Actual operator output `ORIGINAL_PROCESS=VERIFIED`, `MANAGER_CRON=MANAGED_BLOCK`, `NO_CHANGES=TRUE`. Existing cron block declares six: `server`, `topology-heartbeat`, `github-watcher`, `completion-watcher`, `agent-bus-worker`, `fabric-agent-qualification`. `tunnel` and `fabric-live-overview` are **not listed** in this cron block, not demonstrated stopped or supposed to be installed under a different manager. Eight optional `systemctl --user` units were previously NOT_LOADED: they are not evidence of absence of the existing cron-owned execution.
- **Four directly matched original cron processes:** server PID `520762` startticks `36045221`; topology-heartbeat PID `520763` ticks `36045221`; github-watcher PID `520758` ticks `36045220`; completion-watcher PID `520760` ticks `36045221`. They matched the inspected private config root; `OTHER_CONFIG_ROLE_PROCESSES=0`, `UNKNOWN_CONFIG_ROLE_PROCESSES=0` within the **bounded argv-signature filter only**. Role signatures for agent-bus-worker and Fabric qualification showed `PROCESSES=0` under that limited matcher, **not** authoritative proof either service stopped.
- **Independent cross-lane role indications already physically proven:** existing owner-private `agent-bus-worker` cron flock held by same-owner PID `340238`, startticks `6855214` (Runner-MCP #669/#341 issue evidence); this is the previously missed Agent Bus process. Original Fabric peer PID `1784445`, startticks `72680080`, parent server PID `520762`, has been independently physically verified, though `fabric-agent-qualification` cron flock not observed. Do not restart or create a second Fabric agent because its cron lock was not held. The Agent Bus holder started earlier than the four matched original Runner-MCP cron processes: **homogeneous active generation cannot be presumed**.
- **Crucial unproven criteria for #669:** exact executable/imported-module/installed-wheel+source revision witness for **each** of the six real serving roles, historic immutable wheel/archive SHA with independent build/source trust, retained previous-good generation, off-target A6, networkless A7 and original requester→Black terminal digest→durable ACK. Existing original Runner-MCP parent installed `0.1.38` and its **112** Python files match installed RECORD (PASS); previous Fabric slot **407** RECORD files and old CLI doctor PASS. Do NOT repeat those checks as proxy for loaded modules. Current first-party build_identity revision/digest NULL, runtime doctor two FAIL and `self_update_ready=false`. GitHub source PR #818 0.1.85 is merged but **NOT** installed.
- **Next exact narrow original-host read-only gate:** under an unchanged physical original PID/UID/starttick guard, attribute **already known** agent-bus holder PID `340238` and Fabric listener PID `1784445` (plus four prior process PIDs) through `/proc` owner, process start, parent/cgroup, safe executable classification and **boolean** role markers. Never output argv/env/private paths/secrets; never invoke `cron_status()`, which can `O_CREAT` locks, or any operation that restarts/edits cron/services. If changed, STOP/reconcile, no mutation. Independent physical runtime import generation will remain UNATTESTED until trusted verification and supervised update.
- **Coordination:** Runner-MCP #669 physical build-identity; Runner-MCP #341 fixed client; Runner-Fabric #924 current-host release/recovery; AIfordable #585 existing original issuer. Maintain original physical `github-runner` distinct from `aifordable-lab`, Black and Blacky. See [#669 physical cron report](https://github.com/Blacksp1d3r/runner-mcp/issues/669#issuecomment-6373235047), [#669 same-owner lock](https://github.com/Blacksp1d3r/runner-mcp/issues/669#issuecomment-6373202580), [#341 owner-auth evidence](https://github.com/Blacksp1d3r/runner-mcp/issues/341). #669 OPEN, no host mutation, no SQL POST/ACK and no model dispatch.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=56c8b1bd5801ffc2524ab855e3e527109c3a8d4d43b8f6715f5575d2151195a6 bytes=2785 -->
## 2026-10-23 — #341 exact original publisher config-root mismatch, guarded sibling source correction

- **PHYSICAL ORIGINAL-HOST NEW READ-ONLY EVIDENCE:** On original physical `github-runner` as `gha-runner`, using original Fabric PID `1784445` / parent `520762` / startticks `72680080` guard, operator returned `PUBLISHER_PROCESS=VERIFIED`, `PARENT_CONFIG_SOURCE=CLI`, `PARENT_CONFIG_KIND=RUNNER_MCP`, `PARENT_CONFIG_PRIVATE=PASS`, `ISSUER_IN_PARENT_CONFIG=MISSING`, `NO_CHANGES=TRUE`. Previously independently owner-proven original machine issuer credential exists in its separate **Runner-Fabric owner-private sibling namespace** and really authenticated as the already registered original SQL `runner:control` with `AUTHENTICATED_NO_COMMAND` over fixed HTTPS GET. These are observations from the same original host, not `aifordable-lab`, Black or Blacky.
- **Root cause confined:** prior source-only #813 optional loader looked only in the original Runner-MCP CLI-selected config directory, whereas the REAL qualified original issuer file is already held separately in the local Runner-Fabric namespace. No token copy, symlink, alternate machine identity, new config registry or issuer rotation is permitted. Serving original Runner-MCP is still `0.1.38`, unverified artifact and self-update OFF: **this source correction is NOT installed/active**.
- **Bounded source-only repair (proposed on this branch):** extend the EXISTING `fabric_agent_qualification.py` optional machine-issuer loader to accept exactly one 0600 owner-held file in EITHER the existing Runner-MCP config directory OR the owner-private Runner-Fabric sibling directory, **only** when the Runner-MCP directory is the owner's standard `~/.config/runner-mcp`. Reject ambiguous dual files, directory or file symlinks, unsafe modes/UIDs/hard-links, non-machine issuer role, wrong canonical TLS origin and invalid credentials; no arbitrary path overrides or silent copied tokens. Preserve the existing optional absence/no-publisher default and existing fixed Fabric worker/issuer tools. Synthetic tests cover forwarding without copying, collision, unsafe custody and custom-config exclusion.
- **Operational gate unchanged:** this source-only patch and GitHub CI are NOT proof of active Fabric issuer opt-in or a usable rollback/update. Existing previous-slot 407 RECORD and old CLI doctor were already operator-PASS and must not be repeated. Fabric #924 owns same-host current manager/launcher/source/rollback admission; Runner-MCP #341/#669 owns safe installed provenance; AIfordable #585 owns canonical credential authority. No SQL Black POST/claim/result/digest/original ACK yet and no automated Claude/Qwen invocation. Do not restart six services or deploy from GitHub without physically qualified recovery.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=c53818bab0108be0f4999f270bb66e03bf22ceb34f3cd931fdc8fb7c17f6c77a bytes=3589 -->
## 2026-10-23 — #341 exact original-parent issuer-location mismatch VERIFIED (read-only, not fixed)

- **ORIGINAL PHYSICAL READ-ONLY PASS, exact host/owner:** On original `github-runner` as `gha-runner`, the operator verified the same serving Fabric process generation and its actual Runner-MCP parent role. Sanitized evidence: `ORIGINAL_PROCESS=VERIFIED`, `PARENT_ROLE=RUNNER_MCP`, `CONFIG_SELECTION=EXPLICIT`, `CONFIG_ROOT=OWNER_PRIVATE`, `PARENT_ISSUER_FILE=ABSENT_IN_PARENT_CONFIG`, `LIVE_ISSUER_ACTIVATION=NOT_PROVEN`, `NO_CHANGES=TRUE`. The original parent uses an explicitly selected private Runner-MCP config root; **the exact optional `af585-control-issuer.env` is absent there**. Do not expose its root path or parent argv/env in Git.
- **Distinguish CREDENTIAL AUTH PASS from RUNTIME BINDING WAIT:** A separately held, owner-private credential file on the *same original physical host* was previously validated and produced `RELAY_ISSUER_GET=AUTHENTICATED_NO_COMMAND` to the existing AIfordable SQL relay as registered original machine publisher `runner:control`. Its successful authenticated GET does not place that file in the parent process's separate config directory or register the optional Fabric tools. The earlier missing-file observation and the authenticated existing file concern two distinct private locations, **not two servers**. Do not mint, rotate, duplicate, copy, move, symlink or retest the credential to bridge this gap without existing private authority and a qualified approved action.
- **IMPLEMENTATION already present in source, but NOT INSTALLED:** Runner-MCP PR #813 (v0.1.84) reads the exact `<private active config_dir>/af585-control-issuer.env`, validates private owner/0600/single-link, fixed three-key mode/HTTPS origin and forwards only that optional credential to the existing Fabric Agent. The original live connected central Runner-MCP still reports version `0.1.38`, source/wheel unknown, `self_update_ready=false`, A6 `0/11`. Original Fabric 2ff... source already has the fixed Black three-tool surface but the active process's issuer settings/methods remain unarmed. Fabric PR #1730 fixes its rollback failure path in GitHub SOURCE only, not the physical original installation. Prior original Fabric previous-slot receipt/407 RECORD and doctor PASS: do not repeat; they are not physical rollback proof.
- **OWNERS and NEXT:** AIfordable #585 reconciles the *existing* original-host machine-secret custody and expected private parent root in its existing Infrastructure/Credential Authority. Fabric #924 validates the same physical server's exact existing launcher/service/PID/installed wheel and prior-good recovery, and coordinates any explicitly admitted existing managed activation. Runner-MCP #669 still lacks six-role active source/wheel attestation and offline A6/A7; do not blind-update the six primary roles. Only after proven issuer methods and rollback admit one fixed original `qual:black:runtime:v1` read-only SQL POST to `runner:black`, capture claim/worker generation/terminal payload+SHA256/same original machine-issuer durable ACK and reread. No SQL POST/claim/result/ACK or Claude/Qwen original-client dispatch yet; #341/#669 remain OPEN. No new updater, relay, controller, login, MFA/OIDC.
- Cross-project issue evidence: [Runner-MCP #341](https://github.com/Blacksp1d3r/runner-mcp/issues/341#issuecomment-6372069337), [Fabric #924](https://github.com/Blacksp1d3r/Runner-Fabric/issues/924#issuecomment-6372070341), [AIfordable #585](https://github.com/Blacksp1d3r/AIfordable/issues/585#issuecomment-6372071427).

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=8eefa4fe1c6ecabd81077cc8cae20341288a07b2e9463e75df3c767ac6b00387 bytes=3652 -->
## 2026-10-23 — #341 ORIGINAL machine issuer AUTH GET PASS; Fabric rollback fix SOURCE MERGED, not installed

- **PHYSICAL ORIGINAL-HOST AUTH PASS (new, no mutation):** The operator on verified physical `github-runner` as service owner `gha-runner` guarded the original serving Fabric process generation and used its *existing independently custodied* machine-issuer file over TLS, with no proxy/redirect, against the single fixed original SQL-relay GET. The returned `RELAY_ISSUER_GET=AUTHENTICATED_NO_COMMAND`, `NO_CHANGES=TRUE` is an authentication-accepted HTTP 404 for absent SQL command, **not** an unauthorized 401/403. The existing relay enforces original principal `runner:control` ahead of row lookup. Authenticated machine issuer credential custody and real acceptance at the **original** host are therefore proven. AIfordable #585 already carries private custody metadata in existing CRED-013 through merged #653/#654; do not copy its secret or repeat file/shape/GET validation. A separately custodied lab file is a different deployment.
- **FABRIC rollback SOURCE repaired, not physically present:** Fabric [PR #1730](https://github.com/Blacksp1d3r/Runner-Fabric/pull/1730) merged source at `d111ba8d5a8c6145fb1cf4e2927daa941eb827bc`, exact-head Foundation and attribution CI PASS. Existing `rollback_update` now retains the pre-switch launcher and reverts it when prior CLI doctor or post-switch rollback fails. Previous original physical Fabric slot/receipt and 407 installed RECORD hashes PASS, followed by independent prior-slot doctor PASS; **no actual service rollback or new rollback code installation occurred**. Fabric #924 still owns guarded current/previous launcher, imported wheel/RECORD, recovery and qualified managed deployment. This corrects the *older* note immediately below saying source rollback fix remained blocked; that note is historical.
- **REMAINING actual issuer bridge blocker:** Original *serving* Fabric Agent previous readout has machine-issuer mode/origin/credential OFF, therefore fixed `control_center_black_submit/status/ack` methods are not live; Runner-MCP connected installed v0.1.38 cannot load merged source-only optional private-file forwarding PR #813/v0.1.84. A proven confidential file and a successfully authenticated manual GET **do not mean the live process consumes that file**. Next is only *read-only exact original-host* parent Runner-MCP config-dir/launcher/active PID and release-slot/import mapping, with no sensitive argv/secret, before any protected six-role live upgrade. Follow existing Infrastructure Authority and Fabric #924; no blind restart or credential relocation.
- **No Black work yet:** Original `qual:black:runtime:v1` POST → SQL row → positive physical `runner:black` worker claim/generation → terminal payload+SHA256 → same-original-issuer durable ACK + readback is NOT TESTED. Existing bridge says READY but mutation and execution disabled; original connected Runner-MCP 0.1.38 active provenance unverified, self-update disabled, A6 0/11. After an independently qualified existing activation, do ONE bounded fixed Black status probe, then separately Claude and Qwen. No MFA/login/OIDC, extra issuer, updater, scheduler, tunnel or relay.
- **Ownership / evidence:** [Runner-MCP #341](https://github.com/Blacksp1d3r/runner-mcp/issues/341), [#669](https://github.com/Blacksp1d3r/runner-mcp/issues/669), [Fabric #924](https://github.com/Blacksp1d3r/Runner-Fabric/issues/924), [AIfordable #585](https://github.com/Blacksp1d3r/AIfordable/issues/585). Keep existing topology, role registry, decision log and Failure Museum; no duplicate resource registry.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=67fdf9ad6a05572a70d813800c584950a850aa31d7953bb6154729a46a78b98d bytes=2618 -->
## 2026-10-23 — #341 original-control-host previous-slot doctor PASS (READ-ONLY ONLY)

- **PHYSICAL PASS / no mutation:** On the independently verified *original control host* and original service account, the operator ran the existing bounded previous-slot doctor with process-generation and managed-slot guards. Actual output: `ORIGINAL_PROCESS=VERIFIED`, `PREVIOUS_SLOT=BOUNDED`, `PREVIOUS_DOCTOR=PASS`, `NO_CHANGES=TRUE`. Existing separate same-host previous-slot receipt and installed RECORD (407 Python files) were already verified; **do not repeat** either check. Full private host/PID/slot details belong only to existing Infrastructure Authority and canonical cross-project issue evidence.
- **NOT a rollback/activation proof:** The prior CLI can perform `doctor`, but service relaunch, tunnel-independent A7 auto-revert and active launcher recovery were NOT exercised. Fabric #924 documents an unresolved existing `rollback_update` failure path (launcher switched before doctor; unsuccessful doctor does not restore the formerly active link); an attempted source fix was safety-blocked. Do not claim the bug fixed, invoke physical rollback or install/update protected roles.
- **Existing publisher still WAIT:** `runner:control` exists in the original SQL relay registry, but independently qualified secret custody on the *original* publisher host and its active Fabric machine-issuer opt-in are not established. A credential on the separate lab host is not authorization to copy it. AIfordable #585 owns private issuer custody and relay; Fabric #924 owns correct-host rollback and issuer activation.
- **Runtime distinction:** Original authenticated central Runner-MCP still serves 0.1.38 with source/wheel provenance UNVERIFIED and `self_update_ready=false`; Fabric bridge is read-only READY, Agent Bus relay UNKNOWN/execution disabled. A6 live 0/11. Runner-MCP v0.1.84 (#813) is SOURCE MERGED ONLY; original `qual:black:runtime:v1` requester→worker claim→terminal result/digest→same-issuer durable ACK is **NOT TESTED**. #341/#669 remain OPEN; Claude and Qwen dispatch NOT YET ACCEPTED.
- **Next safe steps:** Resolve Fabric #924's existing rollback failure-path source repair without bypassing prior platform safety denial; independently establish original-host credential custody through AIfordable #585 private authority; then only after exact host+source/launcher/wheel/rollback admission issue ONE existing fixed read-only Black status command with durable ACK. Preserve original six-role control plane and recovery. No new relay, updater, credential, MFA/OIDC or other infrastructure.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=e914dc7db4a2ed5affbdcec90b0b87e7f0c4f091c08efd5cdba959fa71d1e243 bytes=5053 -->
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


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=8a9c1311e3ebb5791186f815bcc970725d76d2d302ef53c5c5165af9fe86f64c bytes=3344 -->
## 2026-10-22 — #341 v0.1.83 ACK readback MERGED; physical machine chain still WAIT

- **Source DONE:** Runner-MCP [PR #810](https://github.com/Blacksp1d3r/runner-mcp/pull/810) v0.1.83 **MERGED** as `6ed9ad1a4edc124b2e39d1e82b086cde78bca243` after exact-head release reservation, Ruff/pytest, built wheel, clean Ubuntu installation, demo and commit attribution SUCCESS. This is the existing fixed Black ACK verifier, not another control or updater: the separate original-requester post-ACK SQL readback now must retain the exact terminal `result_payload` as well as original actor/auth strength, fixed request/target, fingerprint, version, positive worker generation, result code/digest and persisted ACK. Regression rejects changed payload with unchanged reported digest. Source merge **does not** deploy central runtime.
- **Physical AIfordable relay DONE:** existing original canonical relay/backend and existing TLS Nginx were safely activated by AIfordable #585; independent real physical Black HTTPS GET of the one fixed machine-issuer route now returns **401 application/json** without credential instead of historical 404 HTML. This establishes true route availability/authentication rejection, **not** successful command dispatch. Original physical Black worker `runner:black` already did one genuine local `runtime_status` using the existing Fabric Agent Bus worker→local MCP, `result_code=ok`, version 0.1.30. Do not reinstall Black.
- **Physical Fabric Agent source DONE:** first-party `fabric_bridge_preflight` now reads `state=ready` and **serving** Fabric source `2ff81b299e8d0b3f156d666ddc9719b97657664e`, after its already existing managed local update and safe agent restart. This is not the same as `mutation_enabled=true`; downstream fixed machine issuer tools still depend on private qualified opt-in issuer credentials.
- **Still BLOCKED:** canonical private relay identity inventory includes the Black worker and existing primary identities but **`runner:control` is absent**. The actually connected central Runner-MCP **still serves 0.1.38** with `active_build_provenance_verified=false`, `self_update_ready=false`; Fabric Agent Bus relay remains `UNKNOWN`, execution disabled, A6 original 0/11. Runner-MCP v0.1.83 is **GitHub source only**. No original-authorized `qual:black:runtime:v1` SQL insert, physical claim, terminal digest or separately authenticated original-requester durable ACK has yet been demonstrated. Neither a real backend HTTP 401 nor local Black `ok` is full chain acceptance.
- **Exactly next:** AIfordable #585 confirms privately and registers only the distinct existing-provider `runner:control` **original issuer** on the original host (never reuse worker credential); Fabric #924 qualifies the already-installed machine issuer opt-in; Runner-MCP #341/#669 coordinates a qualified serving version through the one existing proven and rollback-capable updater, **not** blind six-role replacement. Issue exactly one prebound read-only `runtime_status` to `runner:black` using the existing SQL relay; observe real positive claim/generation, terminal result/fingerprint/SHA digest, same original issuer ACK and retained readback. Only then Claude, then Qwen real lab tasks. Human login/MFA/OIDC remains deferred; no new relay, tunnel, general shell, host choice, updater, or security subsystem.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=47b74acfa9b9211add6951a5707f0aa7051746a5b3ef51741c6afd527f0817e0 bytes=934 -->
## 2026-10-22 — Runner-MCP #341 v0.1.82 source: fixed Black MACHINE issuer evidence

- Owner priority: machine-native Black real status/ACK, then one real Claude and Qwen task; human login/MFA/OIDC later. New v0.1.82 extends the **existing** Black status/ACK validator to accept true `machine` requester `runner:control` ONLY when original `qual:black:runtime:v1` is present, preserving old `mfa` mode and same original actor/claim/fingerprint/result digest/ACK.
- AIfordable #636 already source merged/staging; overlapping #637 + Fabric #1714 source must be reconciled into one active SQL publisher route, with independent owner-approved issuer identity. No two relay queues, no new tunnel/updater or arbitrary host/operation. Existing central 0.1.38 remains serving, physical original Black claim/result/durable ACK is unverified; A6/A7 original-host tests and six-role cutover remain WAIT. No live mutation from this source PR.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=a6695e71b09062238a05c2457309c6d7c5321314a72aa20c0226a2ffa9001753 bytes=2170 -->
## 2026-10-22 — #341 Black Control Center v0.1.81 SOURCE MERGED; isolated physical ACK WAIT

- Runner-MCP [PR #806](https://github.com/Blacksp1d3r/runner-mcp/pull/806) **SOURCE MERGED** `2fd8dcacc4c357663457d6651a93d572c31fe36a`, exact tested head `f5f63fdc60fa7abd19a0e47064bdb7bd68969510`. Runner MCP validation [#39756255817](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/39756255817), clean Ubuntu [#39756255754](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/39756255754), commit attribution [#39756257158](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/39756257158): all SUCCESS. Guard rejects unclaimed terminal worker generation; requires unchanged original issuer/request/target/fingerprint/worker claim/result through post-ACK readback. RMCP-F-0073 includes regression and early CI test-text correction.
- Cross-project source now aligns: Runner-MCP #804/#806; Fabric #1706/#1708/#1710/#1711; AIfordable #632 SOURCE MERGED `a9bf1519ded257fdc73850fafad831b95a6e08b5`. Existing Control Relay and genuine original MFA bearer must be reused. This is NOT a statement that active installations have been updated.
- Same original connected Runner-MCP `runtime_status` still 0.1.38 with unverified wheel/source and `self_update_ready=false`; read-only `fabric_operational_snapshot` reports `execution_enabled=false`, `mutation_enabled=false`, `unknown_layers=["agent-bus.relay"]`. Physical isolated Black v0.1.30 earlier confirmed 3 native services healthy and worker auth-only PASS, **not** an original requester result/ACK. No production six-role update, Black reinstallation, relay/credential/tunnel changes, or live dispatch.
- Operational NEXT: AIfordable #585 privately verifies actual original CONTROL_RUNNERS MFA issuer and currently served API revision; Fabric #924/#1556/#1563 qualifies the existing isolated first-party route and sends ONE prebound `runtime_status` to `runner:black`, records positive worker generation/claim/result digest and separately authenticated same-original-client durable ACK. Any missing authority remains WAIT. #341 and #669 remain OPEN for physical acceptance and separate six-role/A6/A7 provenance.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=4f6432f3d331a47e137fd9f01cfe7acc01ae05c299fc0a24d504b17a54e06b68 bytes=2149 -->
## 2026-10-22 — #341 Black original issuer: Fabric source connected, physical ACK WAIT; v0.1.81 guard candidate

- Fabric original issuer bridge **SOURCE MERGED** [#1706](https://github.com/Blacksp1d3r/Runner-Fabric/pull/1706), duplicate adapter removed [#1708](https://github.com/Blacksp1d3r/Runner-Fabric/pull/1708), bounded Agent MCP methods **SOURCE MERGED** [#1710](https://github.com/Blacksp1d3r/Runner-Fabric/pull/1710), docs [#1711](https://github.com/Blacksp1d3r/Runner-Fabric/pull/1711). Previous handover below incorrectly says Fabric Agent MCP methods were absent: **now superseded at source level only**. Exact fixed methods `control_center_black_submit/status/ack` match merged Runner-MCP #804 source.
- AIfordable #585 [PR #632](https://github.com/Blacksp1d3r/AIfordable/pull/632) SOURCE MERGED as `a9bf1519ded257fdc73850fafad831b95a6e08b5` (active deployment and MFA issuer still unverified): existing `/control-relay/commands` MFA-operator API adds canonical digest and explicit durable ACK; no deployed real issuer bearer independently observed. Existing connected central Runner-MCP remains **0.1.38**, bridge handshake READY but has no new exposed #804 methods, source/wheel unverified; physical `runner:black` original issuer result+digest+ACK **WAIT**. Do not install/upgrade/restart protected central six roles.
- Runner-MCP source-only v0.1.81 candidate strengthens #804's result verification: no terminal data without positively claimed worker generation, post-ACK original worker generation/requester/fingerprint must remain unchanged. Failure Museum **RMCP-F-0073**, synthetic regression tests and exact-head CI required, no relay/client duplication or runtime mutation.
- Operational sequence after upstream merge: AIfordable authenticates existing original CONTROL_RUNNERS MFA issuer and existing relay, Fabric deploys only approved isolated adapter/tool path, then one original authenticated `runtime_status` with fresh request ID to exact `runner:black` -> target claim -> retained result/digest -> same-issuer explicit ACK and verified readback. Heartbeat, source CI or HTTP 200 never substitute for this receipt.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=e706e6ced792c8fa5284f516a43a3ac26003b71a62b30abb7fb0b84a94754ce2 bytes=1657 -->
## 2026-10-22 — #341 Control Center Black fixed issuer proxy SOURCE MERGED; live ACK WAIT

- PR [#804](https://github.com/Blacksp1d3r/runner-mcp/pull/804) SOURCE MERGED commit `ea641e691796556cd9f612b01946d7ab45951d5e` from exact tested head `202b0141c0f28e03cd9a4f2ce0479f17008c7483`; Runner MCP validation [#39747583227](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/39747583227), clean Ubuntu [#39747583162](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/39747583162), commit attribution [#39747583241](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/39747583241) all SUCCESS. Source version 0.1.80 only, NOT deployed or live-verified.
- Bounded optional tool delegation `control_center_black_submit/status/ack` operates only via original authenticated Fabric bridge to fixed `runner:black`/`runtime_status`. Three matching Fabric Agent MCP issuer tools remain **ABSENT** in existing Fabric source/runtime. AIfordable operator API PR [#632](https://github.com/Blacksp1d3r/AIfordable/pull/632) remains upstream dependency for REST result digest and explicit original-client ACK; Fabric must reuse #1701 existing receipt-bound commandclient and genuine original `CONTROL_RUNNERS` MFA bearer, not legacy internal worker route or credentials.
- Earlier CI discovered required tool catalogue baseline count drift (100→103) and noncanonical import order; both fixed before tested merge. Failure Museum RMCP-F-0072 updated. Actual Black result/digest/ACK still UNKNOWN/WAIT. The protected central 0.1.38 six roles, original wheel, A6 0/11 and isolated Black 0.1.30 remain untouched. #341 and #669 stay OPEN for true physical proof.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=a36a4bd4129ba98e23c3ae7907c9b73c7f12c5e91db7123bf49cd3b928127340 bytes=1567 -->
## 2026-10-22 — #341 fixed Black Control Center issuer proxy SOURCE CANDIDATE (live ACK WAIT)

- Runner-MCP candidate v0.1.80 adds optional `control_center_black_submit/status/ack` tools for ONLY `runner:black`/`runtime_status`, using existing authenticated `FabricBridgeClient` and no direct relay, arbitrary endpoint, host, operation, shell or second updater. Strict typed validator binds returned request ID, fixed target, fingerprint, MFA original requester, version, terminal digest and explicit post-ACK readback; wrong target/replay/foreign identity fail closed.
- **Missing upstream capabilities:** Fabric Agent MCP does not yet publish these three bounded methods backed by its EXISTING `ControlRelayCommandClient`. Its client historically uses incompatible internal relay issuer route; AIfordable #585 PR #632 proposes adding digest/ACK to EXISTING MFA operator REST `/control-relay/commands`; Fabric must adapt real operator bearer/HTTP201/schemas. Fabric PR #1701 receipt-bound status is already MERGED and must be reused.
- Work is source-only pending exact-head CI; cannot send a real Black request with central serving v0.1.38. Physical original-client result/durable ACK remains WAIT, as does #669 correct-host provenance. Three Black services and six protected central roles remain untouched. Root cause RMCP-F-0072; child `roadmap/children/341-control-center-black-runtime/`. Do not close #341 or claim live until AIfordable, Fabric and one actual original-client MFA command -> Black result -> verified explicit ACK are independently qualified.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=6a103de20380963e7f21e309208cfd7e1dc328a25601caf9600b7a9a47829786 bytes=2861 -->
## 2026-10-22 — #669 correct-host dependency update: isolated node LOCAL_STABLE_PASS, original-client ACK WAIT

- Independently recorded physical evidence from [Fabric #1563](https://github.com/Blacksp1d3r/Runner-Fabric/issues/1563) / [#924](https://github.com/Blacksp1d3r/Runner-Fabric/issues/924): isolated test node with pre-existing v0.1.30 package has exactly three approved native services installed, enabled and running; independent owner-local status and health checks PASS without restarts. AIfordable [#585](https://github.com/Blacksp1d3r/AIfordable/issues/585) already records unique relay identity and auth-only admission PASS. **Do not repeat setup, credentials, relay provisioning, autostart install, or local health checks.** This is a DIFFERENT physical host/process generation from central v0.1.38. Its three services are NOT the protected central six real process roles. No original-client result/digest ACK yet.
- Original authenticated central read-only check: loaded/installed 0.1.38; wheel SHA and active source null; `active_build_provenance_verified=false`, `self_update_ready=false`, Doctor provenance FAIL x2, A6 safely absent 0/11. `fabric_operational_snapshot` reports `agent-bus.relay` UNKNOWN/evidence-unavailable, `execution_enabled=false`, `mutation_enabled=false`; `fabric_continuity_status` unavailable/reconciliation required; bounded external target preflight/inspect error (UNKNOWN, not a proven remote host failure). The original connected client cannot yet attest or dispatch to the isolated node.
- NEXT external execution belongs to Fabric #1556/#1563 with AIfordable #585 existing authenticated issuer/relay: ONE harmless predefined read-only target-bound request with original request ID, exact target generation/lease, claim, persisted result/digest and ACK received by the SAME original initiating client. With `execution_enabled=false`, do not forge a probe, use unmanaged shell/Actions, or create a second issuer/relay. After positive proof, wrong-target/replay/lost-ACK negatives. Heartbeat and local HTTP 200 do not count as command completion.
- After original-client ACK, #669 separately requires PRIMARY pre-existing v0.1.38 original wheel bytes/installed RECORD plus actual loaded six-role launcher/process witness and independently retained earlier generation; Fabric #1617/#942 physical off-target A6 target-loss journal, #943 disconnected six-role A7. GitHub source v0.1.79/#802 only corrected offline candidate receipt durability; it is not installed/current build identity.
- Read-only canonical GitHub Releases query currently returned only v0.1.0, v0.1.2, v0.1.3. Source v0.1.79, rebuilt GitHub wheel, historical release asset or matching package version is NOT proof of the original physically loaded v0.1.38 wheel. Correct-host protected custody must supply independent evidence or stay UNKNOWN.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=830269d9b906dae2fe78d3b79f663ec19cb09de802aa03985303e8691edef820 bytes=1396 -->
## 2026-10-22 — #669 v0.1.79 receipt publication safety SOURCE MERGED, live evidence WAIT

- [PR #802](https://github.com/Blacksp1d3r/runner-mcp/pull/802) SOURCE MERGED `32633535c2806b4011c425c74d36f10d84c723f6` from exact tested head `6a7eb52eec91636f66d6bfa3bc846c5b39775691`; validation [#39721158312](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/39721158312), clean Ubuntu [#39721158304](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/39721158304), attribution [#39721158317](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/39721158317) all SUCCESS. RMCP-F-0071 source corrected: post-byte-validation directory fsync failure preserves the original create-once receipt as publication uncertain; prevalidation write failure still cleans its own receipt.
- Post-source-merge live original client still `0.1.38`; source revision and wheel SHA NULL, active provenance FALSE, self_update_ready FALSE. Independent release archive mirror still UNCONFIGURED (`storage-bindings-unconfigured`, no cross-device proof). No host install, restart, private A6 binding, storage, relay, tunnel or update attempted. #669 remains OPEN; Fabric #924 correct-host six-process original wheel/RECORD identity, #1617/#942 physically independent journal, #943 offline rollback and #1556/#1563 original-client result+ACK still WAIT. Treat GitHub source 0.1.79 as SOURCE ONLY, not the server.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=76dbd880769752cc941b8b56301262b647bbe300fd628fb2ae64ef17a83689d2 bytes=635 -->
## 2026-10-22 — #669 receipt publication durability candidate v0.1.79

- Candidate follows merged #800/#801 on latest main. Fix RMCP-F-0071 post-validation parent-fsync failure: preserve 0600 receipt + classify `WheelReceiptPublicationUncertain`, no blind retry; early incomplete file sync still cleans. Exact-head tests/CI before any source merge. No physical host, A6/A7, installed runtime, original-client ACK, self-update or six-role change.
- After this bounded source fix, prioritize actual correct-host serving 0.1.38 wheel/loaded-process inventory from Fabric #924 rather than manufacturing more source versions. #669 OPEN.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=d22e54bbb28acc592762b79a95d2f474ea7ad46cca6039c943960ad6c6e42200 bytes=2823 -->
## 2026-10-22 — #669 v0.1.78 SOURCE MERGED; independent live wheel/route still WAIT

- **Source reconciled**: PR [#800](https://github.com/Blacksp1d3r/runner-mcp/pull/800) merged 2026-10-21T20:34:26Z as `0daa8e7fd2c6edcb53c17d7f024efbb1e3d9e7c4`; exact PR HEAD `acf9e5e7b480e422ff1b6f2d64b27f4515a41732`, validation + clean Ubuntu installer + attribution SUCCESS. Source `pyproject.toml=0.1.78`. Earlier #794, #796, #797 and docs #798 are merged and MUST NOT be repeated. Supersedes the earlier “v0.1.78 candidate/pending” language below.
- **What exists**: `artifact_receipt_capture.py` can write one private 0600 candidate receipt of retained original wheel SHA-256 + installed `runner_mcp` Python-module checksums, requiring offline byte agreement. It does **not** independently authenticate the claimed source commit, attest process-imported wheel, protect an earlier generation, bind six real process roles, or yield A6/A7/update admission. #800 intentionally has not connected an installer hook or changed live services.
- **Fresh original-client primary** on 2026-10-22: loaded=installed `0.1.38`; `build_identity.source_revision=null`, `artifact_digest=null`, `active_build_provenance_verified=false`, `self_update_ready=false`; Runtime Doctor two provenance FAIL (`source_baseline_drift`, `active_revision_unavailable`), A6 `pass/not_configured_0_of_11` (safe absence, not qualified); Fabric bridge `ready` but `a6_prepare_available=false`, `synthetic_probe_status_available=false`, `mutation_enabled=false`. Reading local `host:local` inspection does not independently attest another host or wheel. Fabric #1697 pure fleet read projection is source merged, not a physical host scan.
- **Next executable dependencies (do not add another updater/relay)**: (1) Fabric #924 via authorized correct-host route independently inventories the *actual six launchers/process instances* and previously serving 0.1.38 original wheel bytes, installed RECORD and current loaded module evidence, retaining independently validated previous-good wheel; UNKNOWN remains WAIT. (2) Connect the existing #800 receipt emitter only within the already-authorized installer/generation custody (no generic path API); qualify its independent trusted source/bytes witness and original-client epoch. (3) Fabric #1617/#942 physical independent A6 journal, #943 disconnected A7 six-role rollback, #1556/#1563 terminal original-client result+ACK before #924 one-target staged update. None is complete merely because source CI passed.
- **Operational boundary**: no production install, six-role restart, A6 binding creation, storage formatting, Agent Bus dispatch, tunnel, secrets, OIDC/MFA or forced self-update in this session. #509 remains closed SOURCE-ONLY; #669 stays OPEN. Live baseline must not be relabeled as current GitHub main.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=9b8b9474f7a276e4fb3ccbb04b664766593de9ee313a8724984917b6cf4c063f bytes=1549 -->
## 2026-10-21 — #669 v0.1.77 source MERGED; active 0.1.38 still UNVERIFIED

- Merged #794 v0.1.75 already forces locally scoped status and unverified active wheel; merged #796 v0.1.76 adds a process epoch to the two existing read-only tools. **Source-merged #797** fixes a remaining false origin-correlation path: the three legacy status-manager dictionaries can overwrite the epoch or mark it authenticated after the current process initially reports it. The final runtime normalizer now receives the current in-memory `build_mcp` epoch separately and overrides all manager claims. Extra negative tests cover stale/foreign/untyped epochs and invented authentication flags; no new tool or host mutation.
- Latest **original authenticated live primary remains 0.1.38** with no independently trusted currently loaded wheel/hash/source; A6 0/11, Doctor two provenance failures and `self_update_ready=false`. Source version 0.1.77 is not installed or cleared for primary production promotion. Real wheel+loaded six process identities, physical Fabric #1617/#942 journal, #943 offline return, #1556/#1563 original-client ACK and #924 one-host sequencing remain WAIT.
- GitHub PR [#797](https://github.com/Blacksp1d3r/runner-mcp/pull/797) MERGED `697f0b1efdb7b600c59fd7e6a15a1e35dfd4e703`; exact tested head `16f878af44bc4989dc773024477e116bde8cc8b4`, full CI validation #39668526638, clean Ubuntu #39668526305, attribution #39668526195 all SUCCESS. No central service mutation. No second updater/relay, tunnel, credential or arbitrary folder manager.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=bb79d5b86f9383924a8f9af99a283c150be2909422d2416cafca0648ede64222 bytes=1281 -->
## 2026-10-21 — v0.1.72 source PR #791 also closes first-host zipapp handoff artifact gap

- Runner-MCP existing `validation.yml` main-push candidate job (not a new release system) now builds the audited fixed Q7 source-only zipapp after the green exact-source release candidate. It uploads a **separate**, explicitly UNSIGNED KEYLESS LAB-ONLY 7-day GitHub Actions artifact containing `fabric-q7-first-host-import.pyz`, SHA256SUMS, SOURCE_COMMIT, and `NOT_FOR_PRODUCTION`. The normal verified wheel artifact remains separately held; no production install authorization is implied. The owner can move exactly those checked bytes onto physical Black without installing/updating the old 0.1.30/0.1.38 Runner-MCP roles.
- Intended physical test sequence: inspect exact artifact/source SHA; offline private root `prepare-root`; keyless metadata `lab-probe-release`; `lab-import` with a private one-time read token; `lab-readback` with token/network absent after a process restart. This validates only Q7 package local persistence, not Fabric A6 cross-host append-only journal. Fabric worker install requires separately admitted existing bootstrap. Physical activation still WAIT because the central connected first-party tool targets the wrong host and cannot mutate Black remotely.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=889f33da4841c5c7ded50431999b97089bcf9db01048c3ea50349a7078d2053f bytes=1545 -->
## 2026-10-21 — #739 keyless Q7 lab retained bytes: offline post-import readback source candidate

- Previous SOURCE MERGED: #789 v0.1.70 explicit keyless lab API import and #790 v0.1.71 separate `lab-unsigned-bundle` fixed custody; exact-head full CI green. Signed original importer and `bundle` unchanged.
- v0.1.72 branch `feat/739-q7-lab-offline-readback-20261021`: adds local-only `lab-readback` command to the SAME standalone Black zipapp (never a generic filesystem tool). `lab-import` now saves a 0600 bounded unsigned receipt INSIDE its fsynced 0700 stage, atomically promoted with all 33 bytes. Separate process can reopen no-follow fixed existing leaf, hash-verify exact 33 files with strict count/size/owner/permission/hardlink policy, no token, network, folder creation, install, rollback or model call. CI synthetic subprocess and corruption negatives required before merge.
- This proves only local process-restart retention / accidental corruption detection of an **UNSIGNED LAB** release import after physical execution. Receipt and stored files live on the same host, so no independently authenticated publisher key, no A6 control-host vs target failure domain, no target-outage journal proof, and no original-client result/ACK are claimed. Actual first-party serving central remains old 0.1.38 unverified; A6 config 0/11, Black worker not installed/activated. Physical A6 #1617/#942 and real Claude/Qwen #972/#1579 stay OPEN; continue relevant independent lanes without putting issuer Ed25519 key back as lab prerequisite.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=4e217fed72b177a0b55d0a66b974590534030e0a6f16065f329b6b14f479f018 bytes=1142 -->
## 2026-10-21 — keyless Black lab cannot contaminate signed release custody (v0.1.71)

- Security review of already SOURCE-MERGED #789 v0.1.70 identified an unsafe storage coupling: test-only unsigned GitHub-digest-verified bundle would occupy the same fixed `bundle` leaf as production signed release custody. No physical import had occurred, so this was caught before any live lab action.
- The ORIGINAL no-overwrite/fsync/nofollow verification is reused, but `lab-import` now targets a distinct `lab-unsigned-bundle` leaf, with a different fixed in-flight leaf. Signed `bundle` and its original receipt schema are untouched. Negative tests prove lab partial write and replay fail closed while retaining signed bundle bytes, and both fixed leaves can coexist. This is NOT independent signer identity or install approval.
- A6 physical journal/outage witness, private bindings 0/11, central 0.1.38, Black original-client ACK and A7 physical original-six return remain WAIT. DO NOT install current #739 code onto the six central serving roles. Next: exact-head full CI/merge of this correction before any Black keyless importer execution.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=e3689669c56b65655fa8962cd6068d3ae030076654f7b4c4e149a8e4dc8bcb4e bytes=1570 -->
## 2026-10-21 — owner chooses KEYLESS DISPOSABLE LAB first; Q7 signed publisher key deferred

- Owner explicitly deferred independent Ed25519 publisher-key custody until after functional lab tests. Source branch `feat/739-q7-keyless-disposable-lab-20261021` v0.1.70 adds **opt-in** `lab-preflight`, `lab-probe-release`, `lab-import` to the SAME fixed Black standalone Q7 importer (not a parallel updater). Existing signed Ed25519 route is retained and unchanged for later production security.
- Only hardcoded private GitHub repository, fixed release ID/tag/revision, 33 strict wheel/manifest asset entries and on-byte SHA-256 + existing bundle/wheelhouse verification and no-overwrite private storage permitted; the metadata SHA values from GitHub are **not independently signed**. Thus resulting custody is labeled **UNSIGNED LAB ONLY** and may not authorize production rollout, original six-role overwrite, or provider/agent dispatch.
- Original central Runner-MCP v0.1.38 is still unverified with A6 0/11, Fabric bridge read-only; physical Black owner-local root/import not executed, Black Fabric worker and original-client request-result-ACK absent. Independent off-target A6 physical readback and A7 offline rollback remain WAIT. Next after green exact-head CI: verify new zipapp build SHA and fixed Black private ownership, use existing owner-held short-lived read-only GitHub token for local `lab-preflight` then `lab-probe-release` and `lab-import`; separate authorized Fabric bootstrap before any worker. No signing-key prerequisite for these lab commands.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=e910f154d17fa8da030519ad4fa9d2bc85a51fda04fdaca9d449f1dd2c55a9dc bytes=829 -->
## 2026-10-21 — F30 #739 source metadata/readiness decoupled from import

- Main Runner-MCP v0.1.68 source already green/merged PR #786. New branch v0.1.69 adds to existing first-host Q7 zipapp an explicit `probe-release` that requires the existing exact owner-approved signed 33-asset key/roster and calls only original bounded GitHub Q7 metadata/tag admission. A private interactive API token never enters argv or output. Source returns separate metadata-only receipt with all custody/install/ACK flags false. If unknown signer authority / private Black root, remain WAIT without another source-only releaser being mistaken for live progress. Source CI exact head then merge. Physical next: independent issuer trust enrollment/real 33-asset custody and fixed Black bootstrapping, not an update of central six serving roles.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=0bf1f11063394162bdf436212ef548e66e6f283b5d487ca3b5f6ebf7ac18ecb3 bytes=785 -->
## 2026-10-21 — first-host zipapp safe fixed private-root admission

- CI-green merged #785 v0.1.67 standalone Q7 source zipapp enables operator-local owner-held Black v0.1.30 Python to execute verified source-only `preflight` or `import` (no package/server upgrade). Next exact-head CI candidate v0.1.68 adds a **single hardcoded** `prepare-root` for `~/.local/state/runner-fabric/control-plane-update` under existing 0700 owner-private anchor; no general directory management or A6 log creation. Must not run on operator host until independently checked zipapp source hash and publisher signer authorization, with physical high-level trust. Black local HTTPS authentication PASS but original issuer→result→ACK still WAIT; original central unverified 0.1.38/A6 0/11 untouched.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=5c8855adf636293f1247a4a1b3215f6cf05628df7d8b184e9ac6585be044c02b bytes=1015 -->
## 2026-10-21 — F30 owner-Black #739 no-install private Release source milestones

- Black owner-observed `BLACK_AUTH=PASS` with existing original relay, not client ACK. Runner-MCP #782 v0.1.64 wheel RECORD validator merged; #783 v0.1.65 one-shot safe custody merged; #784 v0.1.66 signed owner-key Q7 release + 33/33 API/byte downloader merged CI-green as `0e56ec4897e0a6947cc28707750e22a1a87360de`; #739 remains OPEN. Next v0.1.67 source candidate standalone bounded Python zipapp packs these modules, no installed new Black Runner-MCP version required but signed publisher key authority and real Black owner-local bundle transfer NOT PROVEN. Owner must not execute untrusted source artifact or transfer keys via chat. `preflight` no network/mutation; `import` no install/worker.
- Original serving central 0.1.38 source/wheel unknown, self_update_ready=false, A6 0/11, Fabric #942/#943 protected rollback and #1563 original requester terminal ACK pending. Never substitute release code/CI for live host proof.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=5f5fcdd0d201d883f5ff894d0e921547d5cb036b991eff0588ee1eb0b0971297 bytes=2208 -->
## 2026-10-20 — #669 independently pinned six-role offline source proof MERGED, #509 closed SOURCE / live A6 WAIT

- [PR #781](https://github.com/Blacksp1d3r/runner-mcp/pull/781) v0.1.63 MERGED `8d0405490c73bc324a522e66e5e596649d169371` (exact tested head `a9b9df31aa8e79e29cf85183e75e6ba25dca1215`). Existing Ed25519 signed offline statement check now has a strictly six-role process-identity-pin wrapper; each role must match a **separately supplied independent** unique process-instance SHA-256 pin; 5-role/swapped/substituted/duplicate/stale-wheel/host/nonce all refuse. ALWAYS `active_build_provenance_verified=false`, source/digest NULL and no update authority.
- CI exact-head validation/Ruff/pytest/demo/artifact [#39479195410](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/39479195410), clean Ubuntu [#39479195458](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/39479195458), attribution [#39479195285](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/39479195285) ALL SUCCESS. First negative test used `None` as both omitted and invalid data; corrected via sentinel, RMCP-F-0067/0068 SOURCE_MERGED.
- **LIVE original first-party** stays v0.1.38 loaded + dist, wheel SHA/source revision NULL, two provenance Doctor failures, A6 `0/11` safe unconfigured, self_update_ready=false. Six *managed projects* are NOT an attested six-process role roster. `#509` CLOSED **source only**; v0.1.63 contains its existing fixed 11-key conditional restore but old live 0.1.38 does not prove it is loaded. Never restart Fabric qualification agent or modify those private bindings before correct-host owner/Fabric #1617/#942 physically independent A6 state has been qualified.
- [#669/#509 evidence gates](https://github.com/Blacksp1d3r/runner-mcp/blob/main/handover/ISSUES_669_509_OPERATOR_GATES_20261020.md): independent actual serving old-wheel SHA/source+installed RECORD and all six loaded process/launcher maps + independently protected previous-good wheel missing; Fabric #943 offline six-role revert, #1556/#1563 original-client result+durable ACK and #924 one guarded cutover WAIT. No live install, restart, A6 changes, second updater/relay/tunnel/folder manager or OIDC/MFA.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=611250540aa7ea62f0072205cb2baf6265bd6f340a887df5ddf26c366cc08063 bytes=1721 -->
## 2026-10-20 20:30 Europe/Brussels — #669 live identity WAIT / #509 CLOSED source but live A6 0/11

- Original authenticated serving Runner-MCP `0.1.38` and installed dist `0.1.38`, source revision NULL, **wheel SHA NULL**, independently verified provenance FALSE, self_update_ready FALSE, Doctor source_baseline_drift + active_revision_unavailable FAIL. Historical 2026-10-07 self-update commit != loaded wheel; `projects=6` is NOT six serving roles.
- #509 issue CLOSED for source 2026-10-20 17:20:58Z, existing fixed 11-key conditional repair remains in GitHub main `0.1.62` (not currently installed or proven loaded). Original client's A6 `pass/not_configured_0_of_11` = safe absence, NOT A6 qualification; bridge read-only READY, prepare/probe FALSE, mutation FALSE, Agent Bus UNKNOWN and archive mirror unconfigured. Do not restart agent on the strength of closed issue.
- #669 remains OPEN: independent owner-controlled correct-host current old wheel bytes+trusted SHA/RECORD, exact six-role loaded process/launcher map, fresh signed nonce and protected prior-gen escrow are missing; current old v0.1.38 MCP tools cannot attest them. GitHub wheel SHA or `importlib.metadata` alone does not establish active digest.
- Physical off-target A6 Fabric #1617/#942, #943 real disconnected six-role A7, Fabric #1556/#1563 original result/durable ACK and #924 one-target promotion still WAIT. No service/host/storage/credential/tunnel/relay mutation in this check.
- **Canonical original-client evidence**: [#669/#509 independent correct-host gates](https://github.com/Blacksp1d3r/runner-mcp/blob/main/handover/ISSUES_669_509_OPERATOR_GATES_20261020.md); issue #669 and closed #509 updated; Fabric #1617 notified.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=7fbce51c07362ef4d501aa572e990c63d9782e3d86c0d2e1e39a561836fb3796 bytes=1482 -->
## 2026-10-20 — #615 atomic quarantine existing PR #618 MERGED; production still WAIT

- Original draft [PR #618](https://github.com/Blacksp1d3r/runner-mcp/pull/618) was preserved and reconciled with main #531 safe noncreating inspection using a lease-guarded two-parent integration; exact tested head `bcf57059aa7a345f4966f043ff7a5f4c607071e6` merged squash `6cbd6880aaacef020747c5350fcb885d1047c67b`, source version **0.1.62**.
- Existing stable owner-private lock inode, atomic temporary file+fsync+replace+directory fsync, concurrency and restart tests retained; read-only inspection never creates lock or data and refuses orphaned/untrusted hardlinks. First CI negative legacy UTF-8 test fixture repaired without loosening lock invariants; RMCP-F-0064/#0065 SOURCE_MERGED.
- Exact-head validation [#39473776219](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/39473776219), clean Ubuntu [#39473776085](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/39473776085) and attribution [#39473776100](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/39473776100) all SUCCESS. This is a source-only state guard, not power-loss qualification or authorization to advance watcher cursor.
- #531/#615 remain OPEN for actual operator evidence; #616 quarantined cursor and #617 separately authorized replay are not active. Central six-role original serving v0.1.38 remains unchanged; #669/#509 correct-host physical A6 and Fabric #1617/#942/#943/#924 still WAIT.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=6dae9cee1519b86943914cccc56872f8cda0862f6c1a7c9cefbfd098141624ad bytes=856 -->
## 2026-10-20 — #531 source v0.1.61 MERGED, operational watcher WAIT

- [PR #780](https://github.com/Blacksp1d3r/runner-mcp/pull/780) v0.1.61 SOURCE MERGED `07ff88dfa34586fbfcc515b666b5482e43594fb5`; exact-head validation #39470630553, clean Ubuntu #39470630582 and attribution #39470630605 ALL SUCCESS. Missing quarantine inspection now reads noncreating (O_RDONLY, private path checks); writer/actual watcher unchanged, Failure Museum RMCP-F-0063.
- Parent #531 OPEN: draft crash-atomic #615 / PR #618 exists but remains unmerged/stale and must be reconciled, followed by #616 safe cursor and #617 authorized replay. Source main 0.1.61 != original serving 0.1.38; six roles/A6/A7 and original-client ACK gates unchanged.
- [Canonical #531 handover](https://github.com/Blacksp1d3r/runner-mcp/blob/main/handover/RECOVERY_531_READONLY_20261020.md).

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=dfa4b1bf6b8f46c8a892e0883eedfb791249e0bb28e9d5255e6bf9ba31c5aae1 bytes=956 -->
## 2026-10-20 — #664/#665 SOURCE MERGED 0.1.60, original central 0.1.38 unchanged

- #664 PR #778 v0.1.59 merged `55c26eaef2d7f08a1f84c1c79df03898fd413842`, strict read-only metadata old tools/list schema check; validation #39468368681, Ubuntu #39468368736, attribution #39468368707 SUCCESS; RMCP-F-0061.
- #665 PR #779 v0.1.60 merged `2188fd3f89d05ae6c50d0fbe5a3216de0dc5a740`, recovery-aware mismatch alert dedupe; validation #39469163886, Ubuntu #39469163938, attribution #39469163766 SUCCESS; RMCP-F-0062.
- Parents #664/#665 remain OPEN for historical wheel compatibility and independent authenticated live notifications/dispatch; original Runner-MCP v0.1.38 six serving roles, A6 0/11, #669/#509 and Fabric #1617/#942/#943/#924 physical gates unchanged. No host/relay/credential/worker/storage mutation.
- Detail: [canonical #664/#665 handover](https://github.com/Blacksp1d3r/runner-mcp/blob/main/handover/COMPATIBILITY_664_665_20261020.md).

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=2133315b178a53e5c9d22ad049ed885b23f2886ed0a99584443dd1cbfa73721e bytes=2812 -->
## 2026-10-20 — #509 v0.1.58 source MERGED / #669 six-role live attestation WAIT

- Runner-MCP [PR #776](https://github.com/Blacksp1d3r/runner-mcp/pull/776) source MERGED as `22b3efc6a35375c9033f5aa71a8f9930fcf64843`, version **0.1.58**. Existing fixed 11-key A6 private repair and diagnostic now reject multiply linked private `runner-mcp.env`; two synthetic no-write hardlink negative cases. Exact PR head `efaa513dc7424eaff74f851ec3be22e6326c3a19`: release reservation, Ruff/pytest, full validation + demo + built artifact [39464803945](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/39464803945), clean Ubuntu [39464803996](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/39464803996), attribution [39464804237](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/39464804237) ALL SUCCESS. Failure Museum RMCP-F-0060 source mitigated; NOT a live rollout.
- #669 provenance source guards from earlier merges remain fail-closed. Independent read-only original-client check: live six-role central MCP remains `0.1.38` installed and serving, `active_build_provenance_verified=false`, source revision + wheel digest NULL, `self_update_ready=false`; Doctor FAIL 2 (`source_baseline_drift`, `active_revision_unavailable`). Existing Fabric bridge READY read-only revision `51c37f1eac65951e15a5122b89f368aa6e18c1f5`; A6 prepare/probe false, local fixed A6 keys 0/11. Release mirror state `storage-bindings-unconfigured`; does NOT prove off-target A6.
- [#739](https://github.com/Blacksp1d3r/runner-mcp/issues/739) source PR #746 0.1.56 (`6cf550b4f1087a2996d8c810c375a8636412f4ec`) and PR #748 0.1.57 (`53e6c1af05b58624cb5ccb5a5f3a43f770af4899`) **MERGED**, exact-head CI green; source-only in-memory 33/33 independently pinned roster and complete Q7 bundle checks. No trusted signer or host import; parent still OPEN. RMCP-F-0059 release reservation race recovered without force.
- Fabric #1617 (source PR #1637 merged), #942 and #943 must still establish **actual independent** A6 journal storage with surviving target-loss readback and autonomous disconnected six-role A7 revert. Runner-MCP #669 needs an independently signed, correct-host serving six-role loaded wheel/source witness and protected *old* generation before any cutover; #509 existing private 11-key repair can run only after both physical owner-private roots qualify. Fabric #1556/#1563 require original-client terminal result+durable ACK, AIfordable #585 relay continuity. Only Fabric #924 may authorize ONE guarded update. Do not create a new relay/updater, use OIDC/MFA, execute an unsafe restart or mutate the six active services.
- Exact owner/gate checklist: [handover/ISSUES_669_509_OPERATOR_GATES_20261020.md](https://github.com/Blacksp1d3r/runner-mcp/blob/main/handover/ISSUES_669_509_OPERATOR_GATES_20261020.md).

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=be0e656984ee195eb86455d0ecd887597a770ee94b4391926deb0f2ecade78e6 bytes=1223 -->
## 2026-10-20 — continuation checkpoint: #744 safely merged, runtime admission WAIT

Existing PR #744 (not a duplicate branch) was rebased semantically onto v0.1.55 `main` by a lease-protected non-forced merge commit, CI validation #39455822522 and attribution #39455821986 both SUCCESS; squash source merge `67ebbff96dd6708fff927663c01bf0563258550b`. Synthetic long stateless `ghs_APPID_JWT` tokens are now additionally tested in wrappers/truncation, no real credentials or live server changes. #725 cross-project review remains a separate item.

Read-only original-client live central 0.1.38: serving provenance NULL, `self_update_ready=false`, A6 0/11, two Doctor FAIL, Fabric bridge ready/read-only, Agent Bus relay UNKNOWN and execution OFF, release mirror private bindings unconfigured; Q7 private configuration incomplete. Continue the independent source/test backlog without claiming live success. Core upgrade gate remains Runner-MCP #669 + Fabric #1617/#942/#943/#924 + Fabric #1556 live original-client ACK, #1563 Black target acceptance and AIfordable #585 relay continuity (AIfordable #609 concerns Claude/Qwen workspaces only). No self_update, replacement of six roles, second relay or OIDC/MFA work.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=9ab52ef9b6533bbb2bf74727c4e3a3dd8ff41738a5e34a27b2f34135008afb42 bytes=1973 -->
## 2026-10-20 — source 0.1.55 MERGED; original central 0.1.38 still WAIT

Runner-MCP [#770](https://github.com/Blacksp1d3r/runner-mcp/pull/770) SOURCE MERGED 0.1.54 (`247c3803ac8050c41c96eea93197fab0f3951129`): existing authenticated Fabric bridge fixed zero-input A6 local storage read. This only reads existing A6 journal and never proves physical independence or update authority.

Runner-MCP [#773](https://github.com/Blacksp1d3r/runner-mcp/pull/773) SOURCE MERGED 0.1.55 (`701f507ac00754c6e869448ed3158dcfb4eac539`, tested PR head `fe00e88e771d2d2876b9f1829972438f1e106435`): zero-arg `serving_process_observation_preflight` observes only three already-imported Python modules on the serving MCP process and its loaded-vs-installed-version comparison. 100 registered tools in the exact lock file; release admission, full Ruff/pytest, built wheel, clean Ubuntu proof #39451435006, five-minute demo #39451433529 and attribution #39451434036 ALL SUCCESS. Never emits paths, PIDs, tokens, source SHA or wheel digest; `activeBuildProvenanceVerified=false`, update/dispatch false for all results. Failure Museum RMCP-F-0058 SOURCE_MERGED_LIVE_UNVERIFIED.

**Critical bootstrap dependency:** live first-party central remains 0.1.38 with no actual imported wheel/source attestation, A6 0/11, `self_update_ready=false` and existing six roles. New 0.1.54/0.1.55 tools are SOURCE, not callable from old 0.1.38, and cannot be prerequisites that only self-certify a future upgrade. Correct-host independent owner-controlled pre-admission witness for the old installed/loaded baseline and immutable previous release escrow must be established through existing authorized Fabric/host operator authority under #669/#924; absent that stay WAIT. Fabric #1617/#942 independently off-target physical A6, #943 disconnected actual A7 rollback, original-client result + durable ACK #609 remain separate blockers. No second relay/updater, unsafe backdoor or OIDC/MFA reintroduction.

---



<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=ad52121ddb9202d156eeb8a581e697e9e76ff8eee21c302bbadda210ad5aa0ef bytes=2589 -->
## 2026-10-20 — #669 source v0.1.53 MERGED; live correct-host attestation WAIT

Runner-MCP [PR #769](https://github.com/Blacksp1d3r/runner-mcp/pull/769) SOURCE MERGED v0.1.52 squash `6a227aa3af380e99878d3083a1ae9eb1fe0bd76d`: manager-supplied stale `self_update_ready=true` can no longer survive fail-closed projection when loaded wheel/source remain unverified. Exact-head validation #39400157473, Ubuntu #39400157458, attribution #39400157524 ALL SUCCESS; RMCP-F-0056. Official pushed artifact #12254268229 rehashed OFF-HOST (wheel SHA256 `0873f5bee3d813fadcbe62259538c96cba98863f4ed684746f973e3568be6ec0`, sdist SHA256 `8eb20b97a00472df1525b1a3086a69fa69e1a71e8481c1d0bdcb237a6f5915a9`, 123/123 RECORD, 117/117 wheel/sdist Python modules). Does NOT attest a loaded process.

Runner-MCP [PR #771](https://github.com/Blacksp1d3r/runner-mcp/pull/771) SOURCE MERGED v0.1.53 squash `6b352d89c196790e5b6bfdb73f05e786934aa4a5`: standalone receipt preflight refuses symlinked ancestors, relative and lexical `..` aliases for receipt, wheel, installed package. Nine negative tests, exact-head validation #39401119807, clean Ubuntu #39401119744, attribution #39401119762 ALL SUCCESS; RMCP-F-0057. No host mutation.

Fabric source progress independently verified: PRs #1625 (`2575d497` fixed no-follow A6 root chain), #1626 (`54f10654` existing LOCAL journal hash-chain readback), #1627 (`7ceff5ac` existing A7 baseline wheel/receipt opened-inode custody), and #1628 (`77d1054c` canonical handover) MERGED. These are **source progress, NOT physically proven independent storage or exercised disconnected rollback**. Do not duplicate Fabric's code.

Live original-client central last verified 0.1.38, installed version 0.1.38, source/wheel NULL, `self_update_ready=false`, Doctor two FAIL and A6 0/11 (legacy Doctor `pass/not_configured_0_of_11` is absence), Fabric read-only, Agent Bus relay layer UNKNOWN, dispatch/mutation disabled. No six-role replacement, tunnel, credential or disk changes.

Next real #669 deliverable: correct-host loaded interpreter/imported module to independently trusted pinned wheel/source binding for all six roles plus immutable previous-generation escrow and a one-use signed host-specific witness, consumed by the same original authenticated client. Fabric #1617/#942 must prove physically separate A6 journal and #943 independently exercised offline rollback before Fabric #924 one-node cutover, with original result/durable ACK #609. A signed OFFLINE candidate statement is not authority; don't enable self_update or OIDC/MFA from this source checkpoint.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=b259aafa4308b65c88ee195f509f072872c5034225016d52e514f309ec6918ac bytes=954 -->
## 2026-10-20 — #669 v0.1.53 standalone receipt path guard (SOURCE ONLY)

Following source-merged #769 v0.1.52 (unverified active generation always `self_update_ready=false`), the standalone offline receipt comparator still had a linked-grandparent acceptance gap even after the #767 evidence-chain guard. This new source candidate applies the same safe lexical-path constraints independently to receipt, wheel and installed-package inputs; nine regression cases cover linked ancestors, relative paths and `..` traversal. Failure Museum RMCP-F-0057, exact-head CI required. Unlike a production signer/observer, these are offline byte-check helpers only: original-client central live remains 0.1.38, source/wheel not verified, A6 0/11, self-update not ready. Fabric #1617/#942 off-target A6, #943 A7 and #924 one-target lease plus #609 original-client ACK remain separately WAIT. Six serving roles, storage, credentials and tunnels are untouched.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=c71993e1d38749956122968c11af0d68074dbe2d469735f4a37b3b54892d6886 bytes=1218 -->
## 2026-10-20 — #669 false-green self-update readiness guard, v0.1.52 SOURCE ONLY

Fresh source main 0.1.51 and original first-party central runtime 0.1.38 remain separate. Source audit found `fail_closed_runtime_provenance()` suppressed stale active revision and wheel digest but could still inherit `self_update_ready=True` from historical self-update status, even though `active_build_provenance_verified=False`. v0.1.52 candidate explicitly refuses that conflicting release authority, including malformed manager readiness, before exposing `runtime_status`. It preserves transaction history without making it active identity and tests in-memory loaded-version vs newer dist-info; Failure Museum RMCP-F-0056. No host restart, source promotion, disk/credential alteration, paid model call or OIDC/MFA work. Exact-head CI required before source merge.

Missing original-client physical proof still under Runner-MCP #669: operator-trusted correct-host loaded process/wheel and complete six-role escrow; Fabric #1617/#942 independently off-target A6, #943 A7 offline rollback and AIfordable #609 original requester ACK; Fabric #924 owns one-target rollout. A source fix alone does not install onto live 0.1.38.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=f1d5406e33ac0484414ff626a8d3392d9100ec007fbc5d45ed4f2d2ed53d5218 bytes=1775 -->
## 2026-10-20 — #669 offline source v0.1.51 MERGED / correct-host LIVE WAIT

- [PR #766](https://github.com/Blacksp1d3r/runner-mcp/pull/766) SOURCE MERGED v0.1.50, squash `b1300b57b114c0970deb35c565b3fb5fe16ef5cd`, exact head `2bd545b8ef88db1f10df95d7b7526bf15ca0c520`, CI validation #39390108398, Ubuntu #39390108426 and attribution #39390108361 ALL PASS. Installed-RECORD offline comparator only permits known pip CLI/metadata extras, refuses unapproved/duplicate/malformed exterior records; RMCP-F-0054.
- [PR #767](https://github.com/Blacksp1d3r/runner-mcp/pull/767) SOURCE MERGED v0.1.51, squash `8104f244085adc68b8b705e9f7ec7a38dd69b2be`, exact head `bc11541c4eb2870f9203dbf5f23651c941d64b6d`, CI validation #39390980634, Ubuntu #39390980640 and attribution #39390980656 ALL PASS. Offline evidence chain refuses lexical `..`, relative inputs and symlinked lexical ancestors on all five files; RMCP-F-0055.
- Original authenticated central Runner-MCP remains **0.1.38** installed and loaded with source/wheel NULL, active provenance false, `self_update_ready=false`, Doctor two FAIL; A6 0/11 is safe absence (historical 0.1.38 Doctor PASS != A6 qualified). Fabric bridge READY read-only, A6 prepare false, mutation/execution false, Agent Bus relay evidence UNKNOWN. No serving host/roles, relay, credentials, storage or worker changes in these source merges.
- Remaining actual proof: operator-trusted correct-host six-role loaded module + wheel / source + rollback escrow witness #669; Fabric independently off-target journal #1617/#942, offline independent A7 #943, exact same-original-client terminal ACK #609. Fabric #924 guards first node. No direct self_update and no OIDC/MFA deflection. Source CI/offline hash evidence is NOT the loaded server identity.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=09c182b1927ee269f110955dbbac1d98233774d6e59a3fd422d1ab169fe94f1a bytes=861 -->
## 2026-10-20 — #669 v0.1.51 offline evidence canonical input guard (SOURCE ONLY)

Following SOURCE MERGED v0.1.50 #766, a separate bounded source child tightens the offline evidence chain's path semantics: all five candidate paths must be absolute, free of lexical `..` and have no symlinked lexical ancestors. A path alias cannot be construed as independently observed installed generation. Negative regressions exercise each of five linked-grandparent inputs, relative paths and inside-generation parent traversal. Failure Museum RMCP-F-0055. The result remains OFFLINE ONLY even for an exact match, with active source/wheel intentionally NULL. Correct-host loaded/process signer proof #669, Fabric off-target A6 #1617/#942, independent A7 #943 and original-client ACK #609 remain operationally WAIT. The central six roles on 0.1.38 are not changed.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=5ba5f55a2a3877a67c713aaed7f6a07b5ca63623c5fd6cf87d9fa9f017c074ab bytes=883 -->
## 2026-10-20 — #669 v0.1.50 offline RECORD extra-entry hardening (SOURCE ONLY)

Main v0.1.49, central original-client serving 0.1.38 with active source/wheel unknown and `self_update_ready=false`. Candidate source v0.1.50 tightens a narrow `offline_installed_record_preflight` consistency gap: previously any outside-package installed RECORD addition was ignored; bounded policy permits only known pip CLI/script and standard metadata extras, refuses foreign/traversal/duplicate entries and malformed optional hashes. A wheel/installed-RECORD match remains OFFLINE ONLY; no current-process/loaded-module attestation, host signer, original client ACK or A6/A7 recovery authority. Regression tests, Failure Museum RMCP-F-0054, exact-head CI and clean Ubuntu installer required. This does not authorize changing the six active services or creating another tunnel/update plane.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=8b76fa85503c3f8f75aa06e1eb31053f70bdc143da658e499b6c829dbe48cdf0 bytes=1158 -->
## 2026-10-20 — A6 source 0.1.49 MERGED / live WAIT

Runner-MCP #763 SOURCE MERGED v0.1.48, squash c5f88102f3d36ad0ffb968215594d9daf19f5328; PR exact-head validation 39380236274, clean Ubuntu 39380236331 and attribution 39380236370 ALL SUCCESS. Private A6 state/config paths reject linked ancestors and lexical traversal; RMCP-F-0052.

Runner-MCP #764 SOURCE MERGED v0.1.49, squash 585890997c6ec11147ef3b7d28101e0072f8d238; PR exact-head validation 39381025511, clean Ubuntu 39381025486 and attribution 39381025450 ALL SUCCESS. Full 11/11 A6 binding count with wrong fixed values no longer yields a PASS; RMCP-F-0053. Correct private configuration is not independent physical off-target A6 admission.

Original connected central Runner-MCP still 0.1.38, serving source/wheel null, self_update_ready=false, Doctor two FAIL, A6 0/11 and Agent Bus relay UNKNOWN. Six roles, hosts, worker processes, relay, credentials and disks unchanged. Missing correct-host signer/loaded wheel #669, Fabric independent off-target A6 #1617/#942, offline A7 #943 and same-client durable ACK #609; Fabric #924 alone guards first node. No OIDC/MFA or second update plane.

---

<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=374572a2e0f8e2bda46a878bdcc4b1cd06b1c0f8e11eb9bb536c1e75d672d305 bytes=1259 -->
## 2026-10-20 — #509 A6 all-eleven binding value consistency (0.1.49 SOURCE ONLY)

Follow-up after SOURCE MERGED v0.1.48 linked-ancestor guard. Candidate v0.1.49 closes a second source-level false-green: previously `binding_count==11` and ready A6 roots were enough for Doctor `pass/ready_11_of_11`, including stale Fabric revisions or foreign fixed journal/probe values. New bounded private inspection checks exact sanctioned endpoint/roots/storage domains, probe ID/target/interval, matching 40-hex Fabric revisions and valid private bearer format. Full count with incorrect values or missing private evidence directory now returns NOT COMPLETE and `warn/unavailable`. No raw secret output, no credential edit or new runtime tool. Synthetic tests cover all eleven wrong fixed values, missing root and valid repaired config. Failure Museum RMCP-F-0053.

This is only SOURCE-LEVEL CONFIG CONSISTENCY, not independent physically off-target journal or live operation. Connected central runtime still 0.1.38 with A6 0/11 and `self_update_ready=false`. Fabric #1617/#942, #943, Runner-MCP #669 and same original-client ACK #609 must qualify independently before Fabric #924 can authorize one-node cutover. No host mutation and no OIDC/MFA reintroduction.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=d05bfccf77b14055ec38e6969bb5088906f2639c4ab1a8f0b556c4550903ae91 bytes=1227 -->
## 2026-10-20 — #509/#669 ancestor symlink private A6 qualification guard (0.1.48 SOURCE ONLY)

Source review found a previously uncovered synthetic redirection case: the fixed A6 state root and fixed private config directory were each resolved after verifying only their final lexical path was not a symlink. A symlink in a *parent* could still redirect private reads/updates to another tree. This is a SOURCE-OBSERVED security boundary, not evidence of a live exploit. Candidate source v0.1.48 rejects linked ancestors, relative paths and lexical ".." before resolving both paths and exercising existing fixed A6 key repair; tests verify no private config or environment writes under redirects. Failure Museum RMCP-F-0052, with distinct issue owner #509 and serving-trust dependency #669.

Physical acceptance remains unchanged: original central runtime v0.1.38, wheel/process current trust unverified, A6 0/11, self_update_ready=false, Fabric independent journal (#1617/#942), A7 offline rollback (#943) and exact original-client ACK (#609) are still WAIT. This code must pass exact-head CI and is NOT installed on the central host. No OIDC/MFA, second relay/update system, arbitrary filesystem tool or host action.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=bf31ae13b16eb82ead93bc62dd968505587f85b0ff38be18b23964c5f3f7daf1 bytes=2127 -->
## 2026-10-20 — A6 source 0.1.47 and six-role witness tests MERGED / live WAIT

Runner-MCP PR [#760](https://github.com/Blacksp1d3r/runner-mcp/pull/760) SOURCE MERGED squash `0f3fa078e97458c8ae3982ec71251422b2e10151`, v0.1.47, exact tested head `11cf153ad19325113c947e0b3115fa2920172556`; validation #39371276604, clean Ubuntu #39371276607 and attribution #39371276627 ALL SUCCESS. `runtime_doctor.fabric_a6_binding_state` now reports `warn/not_configured_0_of_11` for both private roots and all keys intentionally absent, instead of prior misleading PASS. Structural binding READY is NOT off-target A6 journal readiness. No live install, restart, folder or token mutation.

Runner-MCP PR [#761](https://github.com/Blacksp1d3r/runner-mcp/pull/761) TEST-ONLY MERGED squash `f7c37c53197f6c06207c646db3af41e0b0454858`, exact tested head `abe615d89b997641859bc83f3a3a0898f0b9c615`; validation #39371812361 and attribution #39371812310 SUCCESS. Synthetic six-role signed witness parity and eleven wrong/missing/duplicated/stale role, host, nonce and expiry negative regressions remain `active_build_provenance_verified=false`. No operational worker role names asserted, no runtime tool change or shipping-version bump.

The v0.1.47 pushed source artifact is independently checked OFF-HOST only: GitHub Actions #39371598373 candidate SHA wheel `d0dd841c9da39d9d85c26221c207c488fe091aaf22dd459caedaa0767fb9bef6`, sdist `258e2cc5c99cecb9616f0e3a1d6b6275473882fed4db8f7f34a6b336f2ff3c69`, 123/123 RECORD file checks, 117/117 package module equality; no loaded-process/signer/restore proof. Current original first-party LIVE central Runner-MCP remains 0.1.38, source/wheel NULL, `self_update_ready=false`, A6 0/11 live historical PASS/no readiness, Fabric Agent Bus relay UNKNOWN; six roles untouched. Next real accepted operator proofs: #669 correct-host generation+witness, Fabric #1617/#942 independently off-target A6 and #943 A7 offline rollback, AIfordable #609 exact same-original-client terminal ACK. Fabric #924 alone may later admit one guarded target. GitHub required admission branch policy #757 remains independent.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=ed55b90b3c2a66e017997b0dd01daa5fad15bc35d1a0a874d54789dd4b3e8a7f bytes=966 -->
## 2026-10-20 — #669 six-role signed witness negative regression (TEST ONLY)

Following Runner-MCP [#760](https://github.com/Blacksp1d3r/runner-mcp/pull/760) SOURCE MERGED v0.1.47, an independent bounded test-only child now checks a deliberately SYNTHETIC six-role Ed25519 offline serving-statement comparator: all six consistent roles STILL return `active_build_provenance_verified=false` with source/wheel null, and eleven missing/foreign/stale/duplicated role, signer-host/nonce/expiry and expected-list mismatches refuse without promoting a live identity. No real host role names are asserted and no worker/service is contacted; this reuses existing pure comparator, makes NO executable release or version bump, and requires exact-head CI before merge. Correct-host actual loaded process, trusted issuer/revocation, original-client ACK, Fabric #1617/#942 A6 and #943 A7 remain WAIT. Existing connected central v0.1.38 is not changed by this test branch.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=093ee66626f3debdba2873ce68232aedb14cf09e029aa6c1bee5d1d5038f3195 bytes=938 -->
## 2026-10-20 — #509/A6 Doctor false-green classification source candidate v0.1.47

The connected central live v0.1.38 Doctor reports `pass/not_configured_0_of_11` for safely absent private A6 roots and fixed keys. This conflates safe absence with update-readiness in green-status aggregators; no evidence of a real unsafe update. Bounded SOURCE-ONLY candidate v0.1.47 changes this row to `warn/not_configured_0_of_11`, retains structurally `ready_11_of_11` private binding PASS (NOT off-target A6 qualification), and denies malformed/bool/unknown fields as `warn/unavailable`. Fixed private 11-key repair code, host services, credential custody, actual installed 0.1.38 and all six active roles remain UNCHANGED. Full exact-head CI and independent Fabric A6 #1617/#942, A7 #943, host source/wheel witness #669 and same-original-client ACK #609 are still required. Failure Museum RMCP-F-0048. This is not installation permission.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=f1587ba9852771ecace438bf546d5401ad5cbc32c355863206be27f16be9b823 bytes=1039 -->
## 2026-10-20 — first-node blocking gate reconciled, no service mutation

GitHub `main` source v0.1.46 (PR #756 merged; docs PR #758 merged); original connected central runtime v0.1.38, loaded source/wheel NULL and `self_update_ready=false`. Doctor 2 FAIL, A6 `pass/not_configured_0_of_11`: PASS means deliberately absent private state/config, NOT A6 readiness. Fabric bridge READY read-only but A6 prepare/probe false, relay layer UNKNOWN and execution/mutation disabled. Existing immutable baseline and independent A6/A7 recovery/original-requester ACK still unqualified. New [F30 first-node evidence gates](../docs/operations/F30_FIRST_NODE_ADMISSION_GATES.md) (linked from repository root) states the non-mutating prerequisites and narrow ownership. No host/relay/service/credential/disk/worker modification. #509 / #669 / Fabric #924/#942/#943 / AIfordable #609 remain the real operational owners. Subsequent source development may continue without pretending a source merge is installed or current host identity is attested.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=477e79ef65d531f6142109e2c60aff790c90ee6348227474862d10d90b07fbac bytes=2229 -->
## 2026-10-19 — F30 fixed Claude/Qwen worker process source read route merged / live WAIT

Runner-MCP [#756](https://github.com/Blacksp1d3r/runner-mcp/pull/756) source **v0.1.46 MERGED** `d15d5007a5e880fd4ad55f46cd0a0f1913479792` (from exact tested head `d4b31adfd991bec47ee6552f21909066931a730e`). Checks: Runner MCP validation #39319130336 SUCCESS (98 tool-name canonical baseline, unique next-release reservation, Ruff/pytest, built exact wheel, full clean demo), Clean Ubuntu #39319130367 SUCCESS, attribution #39319130494 SUCCESS. Fabric existing loopback agent [#1614](https://github.com/Blacksp1d3r/Runner-Fabric/pull/1614) earlier source merged `20c8cc44cda8a1bfe7916b85a0dde65201606e4e` with Foundation #39317011482 + attribution #39317011467 SUCCESS. These source merges must NEVER be read as current worker process or authenticated client result ACK.

New conditional authenticated read-only `fabric_worker_process_inspect(worker)` uses existing `FabricBridgeClient`, fixed Claude/Qwen only, no arbitrary host/PID/path/cmd/URL/credential, no second server or relay/tunnel. Only optional correct-host privately pinned process start ticks/UID permits a **non-authorizing** observation. Correct result `observed_unverified` is not imported wheel RECORD, source/wheel signer, per-subject issuer, original requester durable ACK or deployment permission; wrong host/missing observer/old Fabric peer gives WAIT. Existing github-runner relay transport (PID 1103700, /healthz 200, public GET 405) already physically observed PASS, do not repeat/rebuild.

**Operational state:** original connected central Runner-MCP v0.1.38 still installed and lacks trustworthy active source_revision/artifact_digest; Fabric Agent Bus status UNKNOWN/evidence-unavailable, A6 0/11, execution/mutation OFF. Distinct Claude AF-SVC-0011/aifordable-coder on AF-VM-0001 and Qwen AF-SVC-0019/qwenagent on AF-VM-0003 require existing authenticated correct-host route and separately protected A6/A7 independent recovery. Only Fabric #924 controls one host activation after Runner-MCP #669 current wheel/import trust and AIfordable #428/#585/#609 issuer/ACK evidence. No host install, model, credential, service or tunnel action in source task.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=8c002e1ef5bb455c10b16d0e73c7352e68ea5c67dd6dd5c9d7811c2317e32b76 bytes=1904 -->
## 2026-10-19 — RELEASE ADMISSION MERGED, main 0.1.45; live operation remains WAIT

Runner-MCP source [PR #753](https://github.com/Blacksp1d3r/runner-mcp/pull/753) squash **MERGED** `8dbbd1263f32c868df259ad2c77b7306faf683c1`; verified `main` package v0.1.45. Exact final PR head `5fe81a7fb4ae503b9b911b7ce57d65eddaa2d9a5` with validation #39316596943 (release-admission, Ruff/pytest, built artifact, clean demo), Ubuntu #39316597003 and attribution #39316597250 **ALL PASS**. #743/#745/#750 previously merged unique source v0.1.42/43/44. A source-only GitHub next-patch/competing-ready-PR gate now exists and passed for this actual READY PR. **Actual required branch protection is NOT ATTESTED:** branch protection GET returned 403 to the integration; rulesets listing [] does not prove enforcement; merge_group qualification and automatic deployment are still missing. Stacked source PR #746/#748 carry stale version reservations and remain owned by their separate authors.

Live original-client connected central Runner-MCP is a separate earlier installation **0.1.38**, active wheel/source digest NULL, Doctor `source_baseline_drift` + `active_revision_unavailable` FAIL, `self_update_ready=false`. Fabric bridge readable but mutation/execution false, Agent Bus relay evidence UNKNOWN despite independently observed relay transport, Q7 central WAIT and no correct-worker task/result/same-client ACK. No worker, relay, host, production installer, credential, backup, restore or disk mutation occurred in the source merge. Next ordered gates: GitHub admin required check and freshness/serialized steward → correct-host active identity #669 → Fabric guarded A6/A7 recovery/one-target activation #924 → original requester durable ACK AIfordable #609 → actual worker-local bounded workspace preflight/prepare #747. Avoid repeating already completed operator relay or workspace preparation.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=321da1546c7af0e07a3fc6a03ec11828d8fa8ad51d8b5a30ded3de00b75412eb bytes=1564 -->
## 2026-10-19 — #662 release collision READY-admission receipt; enforcement and live rollout separate

Source #662 PR #753 v0.1.45, exact branch head `fc87cf46d55a1c4b37310682530c56bf6b3959f4` on current main `908f09fafad0ed1f9c8edeea5318f689e92cc483` v0.1.44: switched READY after #743/#745/#750 merged. First real READY `Release reservation admission` job #118276865364 PASS on workflow #39315811193. Exact-head prior draft validation/Ubuntu/attribution succeeded; fresh READY workflow is still subject to terminal full validation and any later docs-only head retest. Actual branch-protection API read 403 and ruleset listing []; REQUIRED status and up-to-date settings CANNOT be attested. The gate is advisory until independently configured; no merge queue/merge_group acceptance. The current central serving Runner-MCP is independently 0.1.38 with active source/wheel NULL, Doctor 2 FAIL, self_update_ready=false; Fabric relay-layer UNKNOWN, original requester ACK and physical A6/A7 blocked. NO live install/dispatch/backup/cloud secret.

Independent next gates: (1) exact-head terminal PR CI plus 12-hour review policy/actual branch rules; (2) repository administrator must enforce Release reservation admission + current-main revalidation / serialized release steward, and only separately qualify merge_group if queue enabled; (3) correct-host wheel/process/source identity #669, A6/A7 and same-original-client task/result/ACK; (4) only then guarded first-node activation. Documents-only changes do not reserve 0.1.46 or prove production readiness.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=c8f3a363f492bc4d559cc059da14316cd31d3b096e891b1b219f18c1e00920d0 bytes=853 -->
## 2026-10-19 — #669 signed serving statement source after distinct 0.1.42/0.1.43 releases

User-authorized single release sequence has merged pinned metadata PR #743 (0.1.42) and bounded release bytes PR #745 (0.1.43); draft PR #750 now reconciles this source with actual main as the next unique 0.1.44. Independently pinned offline Ed25519 signed statement comparator checks exact host, challenge, source, loaded version, wheel, generation and process role set, but returns current source/digest NULL and active_build_provenance_verified=false regardless of signed consistency. No trusted correct-host observer, nonce issuance, original requester ACK, host installation or Fabric A6/A7 recovery is gained from this source. Review exact new CI head before merge; keep historical self-update state and existing running central 0.1.38 unchanged.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=e181309642576f348dec5aae56768e551afe423c8fb83370fa9806b9a8c6ba26 bytes=941 -->
## 2026-10-19 — #739 follow-on fixed asset bytes source 0.1.43 after #743 merge

Following user-authorized #743 takeover and merge (main `02970477d35b37c38fe67a4a645f2ad5c0ea7a11`, v0.1.42), this session reconciled stacked PR #745 to main as v0.1.43. It adds ONLY an inert fixed-ID release byte integrity helper, negative tests and runbook; no executable tool, client token, real download, owner-only directory, installer, scheduler or host operation. The embedded source helper requires separately trusted size/digest, never treats Github API as a signature authority, and denies unapproved redirects or forwarding Authorization. Real 33/33 importer, independent published signature, rootless custody, rollback and original-client Agent Bus ACK remain blocked. After qualified source-only merge, #750 draft v0.1.44 and #753 draft v0.1.45 follow with independent exact-head CI. No active central 0.1.38 update from this source work.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=faddfc524c85f719d68a019183ead98a7cf452786ec085218e81550ecc01debc bytes=892 -->
## 2026-10-19 — User-authorized takeover of Runner-MCP #743; source 0.1.42

This session is now accountable for #739 fixed, operator-interactive GitHub Release metadata read-only source PR #743 (previously handled by another account). Reconciled onto current merged main 0.1.41 preserving Claude/Qwen owner-local workspace #751, cross-project flow #752 and handover #754. Unique 0.1.42 candidate has bounded offline tests and explicit no-proxy/no-redirect, no asset download or credential storage. Exact new head CI/attribution/Ubuntu proof must pass before merge. After this source commit, stacked #745 is separately reconciled to 0.1.43; independent drafts #750 0.1.44 and #753 0.1.45 remain later. Live connected central 0.1.38 has unresolved current wheel/source provenance and original-client ACK; no host, token, relay, installer, download or deployment authorized by PR merge.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=4e03691383b75cca51e7c52c4f796dad5c7adf2a7bbe6fe2d5109cc2ca4605a6 bytes=694 -->
## 2026-10-19 — Last release sequencing source checkpoint

Shared Fabric #924/AIfordable #609/Runner-MCP #662/#669 flow is the canonical owner split. Source main 0.1.41; earlier #743 0.1.41 duplicate needs owner reconcile; stacked #745 0.1.42; independent #750 source branch now reconciled to main and candidate 0.1.44 DRAFT; #753 ready-gate source 0.1.45 DRAFT, prior head 6a2c880... CI 3/3 SUCCESS. Branch protection read 403; new admission not required/atomic, no merge queue support. Need #743/#745 unique version merges then exact-head rechecks on #750/#753. Central server 0.1.38 unverified. No installed runtime or private host mutation has occurred in this doc-only checkpoint.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=c7603b9c4753841dadafbd806a0db0991607d080060b6ee3cc8582ef388ce14f bytes=1094 -->
## 2026-10-19 — #669 release collision and host/ACK authority split

Docs-only branch updates roadmap and [Runner-MCP local single-flow contract](https://github.com/Blacksp1d3r/runner-mcp/blob/main/docs/coordination/CONTROL_PLANE_SINGLE_FLOW.md) linked to canonical Fabric #924. Runtime/MCP control source release owner Runner-MCP; sole target mutation/campaign owner Fabric #924/A6/A7; host/relay/credential+original requester ACK owner AIfordable #428/#585; one-worker acceptance AIfordable #609. Source main 0.1.41 merged #751, collides with open #743 0.1.41 and stacked #745 0.1.42 plus draft #750 0.1.43. Coordinate branch owners rather than edit foreign PRs. A new deterministic release reservation CI child is still REQUIRED/NOT IMPLEMENTED. First-party central runtime still 0.1.38, serving provenance unverified, self_update_ready=false; no live host mutation authorized. Reuse earlier physical controlled update rollback evidence. Distinguish SOURCE_MERGED from installed/serving/ACK; after actual read-only host inventory follow only guarded Fabric single-target activation.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=e212b5b37d34076c19b4095e4b3755daac684be0c8cd3d6aedad25888c39599b bytes=874 -->
## 2026-10-19 — PR #742 current source reconciliation

Added offline installed-wheel/RECORD comparison, composed the existing detached signature / offline evidence chain with it, tested tampering and no live-verification claims. Tightened `server.py` revision provider to require both source revision and artifact digest matching the loaded build version (still source-only, no trust issuance). Correct-host live witness/provider remains absent. CI exact prior head: version gate, 95 tools, Ruff, 3386 pytest, MCP metadata all PASS; whitespace failure at five documentation lines (this commit removes them). Rerun on current source head before merge. Fabric A6/A7 existing operator receipts are real partial acceptance, not to be repeated; their final remaining gaps are Fabric-owned. Keep historic self-update state intact, no tunnel/cron/install/deploy operation.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=b08720d04951762242235dd8a414e890c6bba9dedde6d2bfaac7d2c6adfdd82e bytes=781 -->
## 2026-10-19 — Complete source safety scope for PR #742, do not infer live reconciliation

Source code changes include (1) defensive active revision metadata provider `LookupError`/`AttributeError` handling (RMCP-F-0045), and (2) exact `clean_head` shape/clean/40-character lowercase commit validation and bounded ValueError (RMCP-F-0046). Their tests reject self-update readiness/job queue on missing proof; no branch code claims a trusted serving generation. Source version now 0.1.40 aligned in four registries. GitHub Actions exact-head validation is not yet terminal; keep PR draft. Remaining correct-host independently protected signer/wheel/RECORD/imported-generation and original-client proof is operator-only; historical transaction untouched and A6/A7 external.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=eb0dfc610fb64a2646d9d8cb566e55ffe81adb1f6b11d8a83a83b4b3065cc45c bytes=985 -->
## 2026-10-19 — Release version guard corrected / exact-head CI pending

2026-10-19 checkpoint: resumed PR #742 at existing branch; found independent deterministic source release-gate failure: changed src/runner_mcp/self_update.py while source candidate stayed 0.1.39. Bumped version to 0.1.40 across four metadata files and CHANGELOG (commit 4f40dd2115cd14c02ab42f08bdb58e09a8979ea2). Static parity checked in repo contents; exact-head automated CI pending, do not claim full validation or merge. GitHub-hosted jobs queued with no runner assigned, billable time zero at inspected run; outage/quota conclusion UNKNOWN. Self-update active process provenance remains unavailable from first-party version 0.1.38. Existing offline signed evidence and receipt primitives do not prove loaded serving process. Never rewrite old self-update state; do not add another updater or use shell/SSH. Source PR remains draft, separately blocked live admission #669/#341/#590 and Fabric A6/A7.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=08986a3dc4ce5aabdbec0aed72d3d2748b584e0f29935c427bd1091ac3159276 bytes=1194 -->
## 2026-10-19 — #669 PR #742 exact-head qualification and physical boundary

Resumed existing PR rather than opening another. Read AGENTS, roadmap/dependencies, current handovers, diagnostics topology, #669/#341/#590, Fabric #924/#942/#943 and existing offline provenance code. Live read-only version 0.1.38; both Doctor FAILs are safety refusals; historical transaction stays untouched. Same branch now includes synthetic provider exception containment (RMCP-F-0045: `LookupError`/`AttributeError` fail to unknown), negative source tests, separated design for independently attested serving generation and reconciled diagnostic roadmap/decision/failure records. Do NOT assume CI green: runs on older exact head `068e96ac` queued; new exact-head required. No live install/restart/tunnel/credential/secret or new updater. Once CI green, inspect branch rules and real review requirements before ready/merge; if still queued keep draft and record CI as blocked, then resume another independent safe source issue. Actual Doctor green depends on a separately authorized correct-host serving-generation witness and separate manual-baseline receipt, plus original-client ACK and Fabric A6/A7.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=b3f6ddbbf48ddb6bfa40b9da9ba876d572f6c57d568bdc9a665388f9bd6a002a bytes=1615 -->
## 2026-10-17 — #735 source merged, Black Agent Bus admission remains WAIT

Runner-MCP [PR #737](https://github.com/Blacksp1d3r/runner-mcp/pull/737) SOURCE MERGED `d2dce33c436794fb90ce78cb12d1a7f27b4243d3`, exact source head `c620db7c6417ae7a306862c8fd9292f7dc6e0f0b`, validation/Ruff/3326 pytest/artifact/demo #39061856248, clean Ubuntu #39061856254, attribution #39061856279 all SUCCESS. v0.1.38 is UNPUBLISHED/NOT INSTALLED; central active 0.1.27, new Black still non-serving staged 0.1.30. Read-only `agent-bus status` distinguishes missing owner-private base as `base_config_not_initialized` and gives local setup guidance; symlinks, bad owner/mode and partial private files deny safely. Valid base without relay remains `not configured`. No bearer generated, runtime installed, port opened or website deployed. Failure Museum RMCP-F-0044 source fixed after observed CI failure; no confirmed real credential exposure.

Physical Black stage `stage_complete=true` was already done by operator (Runner-MCP #723/Fabric #1562 CLOSED), but `service_activation=false`, `relay_enrollment=false`, `original_client_ack=false`. Owner-private real project selection/base setup, AIfordable #585 unique CAS-fenced issuer credential and Fabric #1563 target-specific durable result→original-client ACK remain WAIT; A6/A7 and all external services stay blocked. Runner-MCP #735 remains OPEN for approved stage-closeout UX/receipt compatibility plus physical setup proof; do NOT silently add a field to signed stage v1 marker, repeat original stage, copy another host's token, or confuse central heartbeat with Black.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=53e413b573c324405211065741b0a1f524eb8d963beea0d598b39f263c9744ff bytes=1929 -->
## 2026-10-17 — Source recovery PR #734 refreshed; live non-serving Black stage now COMPLETE

Previous #732 PR #734 was conflicted with independently merged v0.1.36 GitHub token masking; re-integrated **same PR**, retaining source fix and regression, reconciling main to `22c48ee78957e1da50c4da935dff90c5a79c6659` with unpublished 0.1.37 version metadata. Branch `fix/732-recovery-no-bytecode-on-current-main-20261017`, current recorded head `3f09078d6b0f5299b861d903e714aa242fafdcd3` (recheck live). Added fail-visible operator Git status guard and RMCP-F-0043 Failure Museum; three exact-head CI jobs completed SUCCESS; squash merge confirmed, PR link https://github.com/Blacksp1d3r/runner-mcp/pull/734. No source code staged/deployed to a host in this session.

**Reconciled physical operator facts (not newly performed by this agent):** on *new Black*, one-time recovery finalize against pre-approved private digest produced verified **non-serving** stage `stage_complete=true` and all activation/enrollment/ACK false. Runner-MCP #723/#716 and Fabric #1562 closed. Owner-local read-only status on Black proved default base config/env/projects all absent; `agent-bus status` generic error was setup prerequisite, not reason to redo stage. UX issue #735 open. Actual owner-private base setup, dedicated relay subject/credential, Fabric #1563 original-client command/result/ACK, A6/A7 rollback and public site are all NOT DONE. Existing central MCP serving 0.1.27 remains unqualified for foreign-host status/mutation; no credential/DNS/disk/Claude action.

**Next safe action:** #734 already CI GREEN and SOURCE MERGED `4ac5d0c85674f91ed882588cb1b323deefc73e11`; move to separately scoped #735 source-only safe NOT_INITIALIZED status and coordinate Fabric #1563 private owner-local prerequisites. No CI or source merge grants live host authority. Avoid old failed-stage operator steps and stale upstream handover below.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=34184c50149753523ae84d4fd4d178546c97a263339da827b08c9a5fe0b17741 bytes=4014 -->
## 2026-10-17 — Fabric release metadata admission merged, GitHub token suffix guard pending

**First verified child COMPLETE / NO LIVE DEPLOYMENT:** GitHub Release publisher for Fabric Q7 was already successful and digest-qualified in Fabric; existing Runner-MCP remote updater previously only knew Actions artifacts and local custody. Read-only source child [Runner-MCP PR #729](https://github.com/Blacksp1d3r/runner-mcp/pull/729) merged squash `de7a0d7b5d51a27949cb6868125a4636411178e5`, exact PR head `75004ae076e3d3c77779a7c0a0bef3e16c5d4c02`; commit attribution workflow #39059117322, clean Ubuntu #39059117379 and validation #39059117347 (Ruff/pytest, built artifact, clean demo) ALL SUCCESS. New *source-only, unpublished* `0.1.35` `fabric_release_assets.inspect_exact_release` checks the exact fixed-repository tag and tag ref, prerelease, SHA, bounded unique file IDs/names/sha256 digests (required bootstrap/manifests and one project wheel); `FabricUpdateManager.release_assets_readiness` reads only two fixed GitHub API metadata endpoints, **does not download files, change the existing update consumer, touch private storage, upgrade Fabric/Claude or grant mutation**. Runbook: `docs/operations/FABRIC_RELEASE_ASSET_ADMISSION.md`.

**Second independent safety child COMPLETE / SOURCE_ONLY:** Synthetic inspection exposed that `gh[pousr]_` alphanumeric-only bounded log redactor could fail to hide suffixes separated by `_`/`-`, a possible token data leak (no actual incident proven). Canonical issue [#730](https://github.com/Blacksp1d3r/runner-mcp/issues/730), fix PR [#731](https://github.com/Blacksp1d3r/runner-mcp/pull/731), tested candidate `0.1.36`, head `4414524ce926ea7cea5949c29f8e663432a13531`, main base `de7a0d7b5d51a27949cb6868125a4636411178e5`. New tests cover synthetic long GitHub App stateless tokens with separators and log truncation, without real secrets. **All exact-head CI passed:** validation #39059688875 (Ruff/pytest, built artifact, five-minute demo), Clean Ubuntu #39059688876 and attribution #39059688921 SUCCESS. PR #731 squash merged to main commit `022b9e24e15e116c639aef8e6227f74e531aae4b`; GitHub main and merged PR independently verified. Issue #730 closed. This fixes source-only prospective partial log masking, not a proven leaked authentic credential nor an installed runtime; source candidate 0.1.36 is still not a public release.

**Remaining blockers**: release-asset metadata is not a trusted 33-file download + immutable manifest/SHA256 verified **owner-only local custody importer**. That next child requires a fixed source and exact GitHub Release asset ID API path, strict official redirects (never forward bearer), per-file bounds/corruption tests, atomic unique target and existing `FabricUpdateManager.start_local` under current original-host authority. Independent archive mirror remains unconfigured, so GitHub Releases isn't an independently restorable backup. The previously observed lab Fabric slot lacked Q7 inspector and the older coder worker on 8030 was not changed. Exact target first-party Agent Bus identity/rollback, source checkout and 3 real provider-free Fabric Q7 original-client ACK cases remain WAIT. **Never** use the central connected Runner-MCP's own localhost as proof of a different worker host, copy coder tokens to central, overwrite shared project storage or repeat already-passed Q7 ASGI tests.

**Next safe action**: #729 and #731 are both source-complete, exact-head CI green and merged; the next unclaimed child is the **actual fixed-repo exact release asset bytes importer** into immutable user-private local custody, with negative wrong-asset-ID/domain, token-stripping, sha256 manifest, replay and rollback tests. This must not silently install, dispatch work, or touch the current lab Fabric/Claude listeners. Keep the earlier Actions artifact consumer as-is until the new one is independently qualified. Review Runner-MCP issue #381 and Fabric #972 for first-party target identity before any physical stage.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=8765c9e9c8d92708967a4b83bf4bac14ff2970105b116f0653b17dd551f71dbc bytes=1382 -->
## 2026-10-17 — #719 merged, Black physical pip failure remains OPEN

Runner-MCP #718 read-only old failed-stage diagnosis SOURCE_COMPLETE in PR #719, merged `e336735f1f249971a93e3666ee46387953cc377e`; exact tested source head `1b49e3052919efda1c61c857a52de2b94261ebdd`. Workflow `39045168201` validation (Ruff/pytest/artifact/demo), `39045168205` clean Ubuntu, `39045168175` attribution all SUCCESS. No outstanding review threads. Canonical child `roadmap/children/718-failed-stage-diagnosis/{TASK,STATE}.md` marks source complete. Source-only version candidate 0.1.30 NOT released, not on Black, central runtime 0.1.27.

Open physical RMCP-F-0030 [#716](https://github.com/Blacksp1d3r/runner-mcp/issues/716): original Black stage script at earlier revision `a2d34dc80550ef744acf0ff927344b000a832dcc` ran once then stopped `existing_installer_failed` with pip RC1 and no marker/CLI. Preserve evidence, no auto retry, cleanup, new site, relay credential or format. Need operator-local read-only OS package inventory to confirm the ROOT CAUSE, then separately authorized venv prerequisite correction and new checked/plan-confirmed stage generation. New `diagnose` can inspect original private manifest/old stage from a separate trusted new checkout WITHOUT executing anything in old venv; cannot repair or attest. Fabric #1562 physical stage and #1563 Agent Bus ACK blocked.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=52bb2023e843636aada3e2af8504f7e03fcb4172b6c3abea9ae744cf10d20dc5 bytes=1042 -->
## 2026-10-17 — #718 failed Black stage readonly diagnosis, physical recovery BLOCKED

Physical operator's FIRST Black `stage` attempt, pinned to Runner-MCP source merge `a2d34dc80550ef744acf0ff927344b000a832dcc`, failed: `existing_installer_failed`, initial failed prefix/venv remains; read-only pip RC1, ensurepip RC1, missing runner executable and stage marker. No automatic replay, re-run, cleanup or Python/OS install authorized. Root cause UNKNOWN until separate owner-local read-only package checks. Failure Museum #716 / RMCP-F-0030, source child #718. This branch adds read-only `diagnose --manifest` for fixed old-stage metadata from a new checkout. Existing `plan`/`stage` behavior preserved; output always marks release/ACK unverified and no source-runtime privilege. Candidate source version 0.1.30 (unpublished), exact HEAD/CI not yet qualified. Fabric #1562 and #1563 BLOCKED. After CI: guarded source PR merge, evidence/handover update; next physical operator check remains mandatory; NO Black site/Claude/relay work.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=041eb3d05f1f174ec6eee032895855e1205cda8a5311993e4ea69f3cb1744d24 bytes=1212 -->
## 2026-10-17 — #713/#714 source merge receipt; physical target still WAIT

Merge: PR #714 head `68e569d7964fe92abd8516a9cd5a6144f5f8fb97` → main squash `a2d34dc80550ef744acf0ff927344b000a832dcc`. Exact-head validation #39036840912, Clean Ubuntu #39036840935, attribution #39036840862 all SUCCESS; no unresolved review threads. Local first-host stage source, regression tests and operator docs complete. This updated record supersedes all earlier mentions of PR #714 pending CI; do not redo changes or version bumps.

Stage has NOT run physically on Black. All live first-party site operations still WAIT: connected original Runner-MCP 0.1.27 has read-only Fabric bridge and Q7 not configured, relay unknown; wrong-host status must not masquerade as `host:black` delivery. Next one-time owner/local terminal step is source review and private 0600 manifest → `identity` → `plan` → explicit `stage` (no root). Then separate owner-private Runner-MCP/Agent Bus enrollment, independently verified original-client request/result/ACK, reversible managed activation and websites. No SSH/DC fallback; no HDD formatting; no public DNS change. Failure Museum RMCP-F-0029 explains CI script import surprise.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=9d4a69a0f8e9f67e77f67662888e906db4ad0a519235daa27982524bd8360a50 bytes=1736 -->
## 2026-10-17 — First-host bootstrap source #713/#714, never remote-activate

User decision: build the ONE-TIME operator-local first-host bootstrap because connected central Runner-MCP/Fabric lacks qualified Black target capability; NO broad remote shell/SSH/Desktop Commander fallback. Branch `feat/713-managed-host-first-stage-20261017`, PR #714 OPEN. New `scripts/managed_host_bootstrap.py` is physically operator-run, strict private asset/host pin → read-only plan SHA → explicit stage via original `install.sh` in entirely separate non-serving private root → pip/CLI smoke → private marker `service_activation=false, relay_enrollment=false, original_client_ack=false`. No actual Black machine touched. Failed or reattempt stage never auto-deletes or restarts. Test file `tests/test_managed_host_bootstrap.py`; runbook `docs/LOCAL_HOST_BOOTSTRAP.md`.

First PR-head validation #39034626468 FAILURE on *expected* version gate `shipping tools/code changed without a new version` before tests; attribution #39034626490 SUCCESS. Four canonical version files now updated 0.1.28→0.1.29, CHANGELOG/README updated, and additional manifest TOCTOU regression included. Current final HEAD pending CI; never reuse failed earlier result for merge. Source 0.1.29 is an UNRELEASED candidate, not live Runtime 0.1.27 and not an approved package release. Next action: exact-head CI full validation, clean Ubuntu, attribution; fix real defects, guarded source merge, record merge/CI on #713 and cross-project #1554. Then separately operator-attended private Black checkout and stage, owner-issued identity/secret enrollment, Agent Bus original-client ACK, reversible activation. Not a second management agent or website deployment.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=abe6dfab3a2057c61ae0df417de65205b73505acd6281851c5a78980cd2d8b51 bytes=2075 -->
## 2026-10-17 — First physical Runner-MCP upgrade ACTIVE 0.1.27, rollback timer canceled

**Actual host cutover is DONE and retained.** Do not repeat v0.1.9->0.1.27 install, rerun updater, recut cron or recreate the now-canceled 15-minute revert timer. Already-connected original ChatGPT MCP client AFTER the operator stopped the transient rollback timer reports serving and installed v0.1.27, Fabric handshake ready and 2/2 workers available; operator's six managed cron roles all `installed=yes/enabled=yes/active=yes`, loopback listener reallocated to new process. User separately demonstrated `systemctl is-active <ephemeral revert timer>` -> `inactive`. Old executable/cron escrow retained. No code PR/version bump.

**Caveats:** currently running 0.1.27 is an isolated staging-path virtualenv made active by controlled cutover, so the operator MUST NOT delete or relocate it just because its directory name says stage; cron pinned executable and active launcher currently depend on this specific path. Loaded artifact SHA/source revision not independently attested; `self_update_ready=false`, doctor source_baseline_drift/active_revision_unavailable, A6/probe unavailable, Fabric mutation false. Timer inactive means no automatic local revert armed; ability to manually reinstall old release from retained escrow is distinct from an A7 independently demonstrated failback. No false healthy/green fleet claim.

**NEXT independent narrowly-scoped work:** maintain this confirmed live 0.1.27 stable, keep old release and cron backup, inspect release custody/serving python + wheel metadata read-only if authorized; create independently authenticated wheel/source receipt before any further control-plane mutation; reconcile self-update historical baseline only via supported verified operator procedure rather than manual JSON rewrite; then A6/A7 staged recovery/original-client ACK qualification. Do not launch additional update or Fabric mutation while unqualified. See #341/#669 and Fabric #924/#942/#943. All older notes that call 0.1.9 active are superseded.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=0db2b264323e898d9adbc51b6edf12af95ab07c6104c5b758ec2a795541fdfb7 bytes=2371 -->
## 2026-10-17 — Fresh original-client A6/F30 read-only verification (NO host mutation)

Connected Runner-MCP still reports installed distribution `0.1.9`, `source_revision=null`, `artifact_digest=null`, `active_build_provenance_verified=false`, `self_update_ready=false`; no active update, pending restart or install recovery. `runtime_doctor` now reports two failures: `source_baseline_drift` and `active_revision_unavailable`. Its `fabric_a6_binding_state=pass/not_configured_0_of_11` is an optional diagnostic classification, **not** evidence that A6 is configured. Fabric bridge preflight is read-only READY, but `a6_prepare_available=false`, `synthetic_probe_status_available=false`, `mutation_enabled=false`; Fabric operational snapshot is degraded, relay evidence unknown and execution/mutation disabled. Both canonical Fabric remote/local update-readiness calls returned unstructured connector errors: classify as UNKNOWN, never APPROVED or a safe update path.

Immutable GitHub `main` package metadata remains `0.1.27`, adding required runtime `cryptography>=44,<51` compared with running 0.1.9 provenance-associated source. Existing `--no-deps --no-index` self-update cannot resolve this changed dependency contract regardless of repairing the revision-attestation gate. **Do not call self_update, A6 prepare/finalize or alternative update controls on the shared serving node.** Reuse the existing authorized attended dependency-resolving **isolated-prefix** installation flow (both separate install root and separate BIN_DIR), while preserving the actual old launcher/wheel and independent recovery. Only qualify a one-node controlled activation after real process/launcher/build provenance, independent restore and original-client result+ACK are proven. No new code release/version/updater PR is authorized in this lane until that actual upgrade is complete.

One read-only host sample showed elevated CPU load (1-minute 32.13 on 12 logical cores, CPU PSI some avg10 72.94%); this is transient telemetry, not proof of a process/root cause. No expensive host tests were run. A6 #942, A7 #943, Fleet #924, MCP #341/#669 and AIfordable #428 remain open and no physical A6 journal, rollback, activation or original-client ACK was claimed. This checkpoint is documentation/evidence only and respects the operator's freeze on further updater code/version churn.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=00d4029a1fd4f94c0d8388143ff17e5b6b3f0f92ae3c9e21833fe16bf82f2189 bytes=3005 -->
## 2026-10-16 — Real-update-only operator handoff / immutable dependency mismatch

Directive: STOP version-development, tool/code PRs and alternative updaters; pursue actual controlled on-host installation of existing main. Existing topology known. Last observed original-client v0.1.9, source/digest NULL, `self_update_ready=false`, restart/recovery not pending, self-update job historical completed. Current source v0.1.27 CI green but NOT installed.

Static proof made in this session: source `pyproject.toml` at v0.1.9 installed-associated commit `e7cb9162d686b5992b3862a4b61f85980cbdfbd4` versus v0.1.27 `main` adds required runtime `cryptography>=44,<51`. Established `docs/SELF_UPDATE_COMPATIBILITY.md` gates exact dependency mismatch and `--no-deps` self-update; direct self_update remains ineligible even if active revision guard were repaired. Normal attended dependency-resolving isolated-prefix install is the existing safe path; do NOT ship new updater code or alter historical self-update-state to bypass. Exact staged source candidate can pin source merge `265dc1fc0866e35df07b05f6bcf3addee4f8dafa`; candidate CI artifact is explicitly unapproved, not a release approval.

Connected read-only evidence: runner_mcp_control runtime_status/doctor/build_identity/safety/bridge; Fabric host read-only inspection and snapshot (peer degraded/relay evidence unknown, mutation false); optional known_project_preflight and list_releases gave unstructured errors (UNKNOWN, not approval or absence). Host-side process/launcher/baseline independently attested? NO. Host connected via authorized controller? NO. Operator absent. A6 off-target 0 of 11, A7 actual physical revert and original-client ACK UNQUALIFIED. No update or service restart attempted. GitHub #341 and Fabric #924 source-of-truth comments include detailed safe handoff.

Next EXACT gate: when operator has access to already-known private host, run non-secret READ-ONLY exact listener PID/launcher/venv and managed-autostart ownership checks, identify old intact recoverable wheel and supervisor. Source-reviewed install.sh ALWAYS finishes with a BIN_DIR launcher symlink; separate staging MUST override BOTH RUNNER_MCP_INSTALL_ROOT and RUNNER_MCP_BIN_DIR to fresh non-serving private directories. Its internal pip install resolves the new dependency, then import/CLI stress checks are bounded. NEVER invoke installer with default BIN_DIR on serving host during stage (would overwrite current launcher). Independently build/install exact candidate with dependencies to a NEW non-live prefix using existing install.sh, verify pip check, hashes, import+CLI and isolated MCP client; do not switch active symlink until a separately documented rollback/recovery and post-switch original-client ACK are ready. Never use a CI artifact prefixed unapproved as approved custody; do not force-activate through blocked self_update API. No new version bump; if blocked, record the real permission/host constraint and stop rather than guess.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=97cdd9e4705981bfbb58391dd94aa5ab56269420990fdf6fff2805d1c4ff9fc1 bytes=2018 -->
## 2026-10-16 — F30 Runner-MCP update-chain continuation; exact source and original-client boundaries

Completed source merges: #706 v0.1.25 sanitized optional Fabric guest read status `262fd4e25a9a0ad63a02c5ad825f288998775656` (full validation/Ubuntu/attribution GREEN); #707 v0.1.26 sanitized read-only GitHub/local update preflight `000903bde5d6f81d9507fca95c0302f7364294e6` (all GREEN); #708 authenticated in-process MCP wire regression `6e3e8e9dcffb9a6fe7b6fb4b7436612f1ad2fa1a` (validation #38933713969 and attribution #38933714024 SUCCESS; TESTS ONLY, source still 0.1.26). These ensure a missing optional guest or nonready artifact does not become a generic opaque error / implied authorization; neither deploy nor attest runtime.

PR #709 v0.1.27 A6 security restack of historic #655 squash MERGED `265dc1fc0866e35df07b05f6bcf3addee4f8dafa` from exact head `6f75e21b78badea7d0345c1125070809a5a17f83`. Terminal validation #38934210559 (Ruff/pytest/build/demo), Ubuntu #38934210595 and attribution #38934210533 all SUCCESS. Old #655 closed unmerged as superseded, no competing code path. Child STATE under `roadmap/children/509-a6-symlink-guard-restack/` COMPLETE_SOURCE_ONLY, canonical Failure Museum RMCP-F-0026 SOURCE_FIXED_LIVE_UNQUALIFIED. No host activation or real A6 journal proof.

Active connector still Runner-MCP 0.1.9, source/digest unknown, `self_update_ready=false`. Fabric handshake READY but A6 unavailable and mutation disabled. Desktop/host access not currently available through authorized controller. No server install, service restart, private storage mutation, credentials, automatic rollback timer or actual canary performed. True blocker for live rollout is independent correct-host/process wheel provenance (#669 / AIfordable #428), same-original-client ACK and separately recoverable canary (Fabric #924/#942/#943). GitHub source merge is not host acceptance. Preserve user preference to keep source development moving while rollback timer is deferred until customer rollout.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=b2cbef63674beba3d4e46ecbc484e771e7cc1b65cc60caa4d0dd5bcb217fcc34 bytes=2057 -->
## 2026-10-15 — Live Runner-MCP 0.1.8 preserved; 0.1.9 stage gate BLOCKED_EXTERNAL

- Current source `main` includes Runner-MCP 0.1.9 PR #683, merged `e7cb9162d686b5992b3862a4b61f85980cbdfbd4`. Exact-head PR run `38630452366` and independent clean Ubuntu installer `38630452355` + attribution `38630452496` all SUCCESS. Source fix binds the Fabric peer to exact component identity and only mandatory core tools on reconnect. The *live original ChatGPT connector* is still 0.1.8, not the merged 0.1.9.
- Current original-client baseline: Fabric handshake ready at `51c37f1eac65951e15a5122b89f368aa6e18c1f5`, queue idle with 2 test workers, but host-inspect gives bounded unavailable and operational-snapshot still fails. Live #681 remains OPEN; no successful post-update probe exists.
- Doctor: one active-revision attestation failure + three warnings, stock self-update unready (`self_update_ready=false`), active wheel provenance #669 open, A6/A7 #942/#943 independently unqualified. Do not invoke self-update or treat unapproved CI PR artifact as authorized release.
- Private owner-only stage helper prepared and Python syntax-checked in originating conversation, not committed or executed; no staging receipt yet. Independent systemd persistent rollback activator prepared offline and syntax-checked but NOT run. Do not use the employer-managed workstation for these files or SSH. Operator must first run stage-only helper from authorized private computer, inspect printed source/wheel/cron receipts, then explicitly enter the supervised activation window while original-client checks are available.
- Relevant GitHub issue #681 and merged documentation PR #684 (squash `eb396cc10d6bbe17eb0691197c45012c0a4f0d76`). Public-safe canonical details are already at `handover/CURRENT_STATE.md` and `docs/diagnostics/topology/SYSTEM_TOPOLOGY.md`; do not duplicate private host paths or tokens. Current status `BLOCKED_EXTERNAL`, exact next step: operator stages 0.1.9 WITHOUT touching active cron/tunnel; review receipt BEFORE rollback arming or activation.

<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=95d714ed34f8db4d621433449b2b1b8a4be09f50b08f6e2f5ff4352a9938a29a bytes=1134 -->
## 2026-10-10 late reconciliatie — issue #540 extern CLOSED, live #590 blijft OPEN

Na volledige broncode-merge van #651 en handover heeft een afzonderlijke actor/werklijn issue [#540](https://github.com/Blacksp1d3r/runner-mcp/issues/540) om 2026-10-10 21:10:33 UTC met `state_reason=completed` gesloten; issue-evenementen bevestigen de sluiting, maar de hier beschikbare first-party connected probes bewijzen nog **niet** dat de live geïnstalleerde MCP-server, clientcatalogus en antwoordaflevering overeenkomen. De Runner-MCP-communicatiechat **heropent of overschrijft #540 niet**. Eerder genoteerde #540 OPEN is nu historisch/verouderd; behandel #540 als CLOSED (source/other-owner decision), niet als operationeel bewijs voor #590.

Runner-MCP [#590](https://github.com/Blacksp1d3r/runner-mcp/issues/590) blijft OPEN: eerst een geautoriseerde private exacte actieve build/catalogus en één bekende geslaagde + één falende verzoek-ID door ingress/dispatcher/serveraudit/response-delivery/oorspronkelijke client; voor vervanging blijven Fabric A6 #942 en A7 #943 aparte live uitrolgates. Geen productie- of tunnelwijziging.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=4a9e3ad8c01d87f1f43d8c4722cf1dce87d4064b397fb8c341bde91afded8252 bytes=1917 -->
## 2026-10-10 evening — Runner-MCP #590 loopback bearer egress source fix PR #651 merged

[PR #651](https://github.com/Blacksp1d3r/runner-mcp/pull/651) MERGED squash `68093ab85bee293a8cc7616340d2893d5e4c24a0`, reviewed exact head `d588c72619fc277d8423b680f473c8d62e3c992a`. Commit attribution `38086367280` SUCCESS; full validation `38086367281` SUCCESS (Ruff, **2813 pytest**, built release artifact, clean demo). Fixed `LocalMCPClient._post` standard `urllib.request.urlopen` proxy/HTTP 30x bearer egress risk by using a fixed `ProxyHandler({})` + `_NoLocalMCPRedirects` opener through a single testable `_open_local_mcp_request` seam. Unit negatives cover hostile HTTP(S)/ALL_PROXY environment, redirects 301/302/303/307/308 to off-host and same-host destinations, single-call/no-redirect behavior, sensitive error redaction. Historical bridge tests now inject the bounded seam. Preserves #650 stale-session unknown-effect no-replay and exact build/schema requalification on subsequent separate explicit caller request.

Child `roadmap/children/590-local-mcp-transport-egress/{TASK,STATE}.md` COMPLETE_SOURCE_ONLY; Failure Museum RMCP-F-0024 SOURCE_FIXED_LIVE_UNQUALIFIED. **No real bearer exfiltration/compromise has been observed.** **No live host/tunnel/service/credential deployment was performed.**

Next actual #590/#540/#381 live acceptance remains **BLOCKED_EXTERNAL**: privately qualify active installed process build + registered client catalog + original one-good/one-failing opaque MCP request through admission/dispatcher/server audit/response-delivery/client; Fabric A6 #942 off-target journal and A7 #943 independent rollback/ACK required before any controlled fleet release. Fabric #1398/#1400 issuer/leases owned by Fabric chat; AIfordable #370 real dedicated service and Fabric #972 real Q7 also pending. NO_DISPATCH Claude/EnerCue #89. Avoid speculative restarts, tunnel changes and replays.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=0b6c02518e3bbed807a397836a8b9adcbb623837fec45444adab67eed1e9fb89 bytes=3056 -->
## 2026-10-10 late — #540 fixed unsafe stale MCP tool replay (PR #650 MERGED); live #590 still blocked

**Real Runner-MCP source security defect corrected:** [PR #650](https://github.com/Blacksp1d3r/runner-mcp/pull/650), exact reviewed head `154b9444a1ea67023588ce75fdc86628687e60ff`, attribution `38085233372` and review `38085481144` SUCCESS, full validation `38085233326` SUCCESS (Ruff + **2781 pytest** + release artifact + clean demo), squash MERGED `8608ddde46f228d045d64189f12e7464a1919fb9`. Source `LocalMCPClient._call_tool` had automatically resent the *same* old tools/call after a stale MCP HTTP 404 (including potentially mutating calls). HTTP 404 from an intermediary cannot prove the prior work had no effect. New code NEVER transparently replays: fixed `MCP_SESSION_STALE_EFFECT_UNKNOWN_RECONNECT_REQUIRED` exception; discards session/peer metadata, requires exact `tools/list` + `build_identity` requalification on the next **separate** explicit caller request (even if preflight was initially optional); failed reconnect preflight clears partially accepted session; mismatch blocks before any tool action. Source tests cover 6 tool types including writes, mismatched build and verified fresh explicit request. Child `roadmap/children/540-stale-session-no-replay/{TASK,STATE}.md` COMPLETE_SOURCE_ONLY; Failure Museum RMCP-F-0023.

**Fresh connected runtime read-only probe this session:** one `list_projects` returned six safe staging projects, but `project_status(runner-mcp)` returned the generic internal connector error; joined two-call script also failed generically without request lineage. That proves partial access, not first failing edge or active version. Old 12-check `runtime_doctor`, opaque `runtime_status`, and missing source Q7 preflight were previously observed; this current installed runtime/catalog/route STILL UNQUALIFIED. #590/#540 and Claude #381 remain OPEN. No live process/tunnel, service, credential or provider mutation; full A6/#942 off-target journal and A7/#943 disconnected rollback plus live exact process/catalog fingerprints and correlated request->delivery proof still required before protected rollout. Fabric #1398/#1400 owned by Fabric chat, AIfordable #370 and Fabric #972 own physical real Q7 proof. NO_DISPATCH/EnerCue #89.

**Next independent source security child identified (not yet implemented):** `roadmap/children/590-local-mcp-transport-egress/{TASK,STATE}.md`. Current `LocalMCPClient._post` uses default urllib `urlopen`, which may honor environment HTTP proxies or HTTP 3xx redirects after bearer authorization despite loopback-only configured endpoint. Fabric source [#1446](https://github.com/Blacksp1d3r/Runner-Fabric/pull/1446) already uses no-proxy/no-redirect opener for analogous Q7. The Runner-MCP child is UNCLAIMED pending post-#650 fresh base/owner scope and its own synthetic CI; this is a SOURCE risk, **not** a proven live bearer disclosure. Avoid modifying the same file until reconciling #650 merge. No automatic retries, proxy bypass, generic shell or live actions.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=b48bb3e154f4ba87e2a69e1dad28ae1e7b5c80498ead098f0c4f68634e97b89c bytes=2495 -->
## 2026-10-10 late evening — #590/#540 in-process MCP transport and catalogue proofs DONE; production unknown

Runner-MCP [PR #648](https://github.com/Blacksp1d3r/runner-mcp/pull/648), exact head `403eedf2429fda7d4b84839aa70790a3a6e71ae5`, attribution `38075662830` SUCCESS, full `38075662792` SUCCESS (Ruff/2773 pytest/artifact/demo), squash MERGED `16f3dc9f118f7a02747a3050fe7409bc7fe3c32e`: real isolated authenticated MCP HTTP same-session good `list_projects` + synthetic degraded `runtime_status`, distinct X-Request-IDs and W3C child spans, JSON-RPC results and exactly matching non-secret audit record. Child `roadmap/children/590-mcp-response-audit-lineage/{TASK,STATE}.md` COMPLETE_SOURCE_ONLY. First red CI head failed only because test assumed the MCP list was nested under one JSON array; fixed before exact-green CI; Failure Museum RMCP-F-0022.

Runner-MCP [PR #649](https://github.com/Blacksp1d3r/runner-mcp/pull/649), exact head `8c0ad02ac315e28b7f09e69e09fe0846053f26ea`, attribution `38076184097` SUCCESS, full `38076184096` SUCCESS (Ruff/2774 pytest/artifact/demo), squash MERGED `2a8ca54272fe6cf1cc12a2f2aa7919caf8481359`: same authenticated isolated MCP session `tools/list` *actual advertised* names+inputSchema+outputSchema independently produce exact `build_identity.interface_schema_digest` hash. Child `roadmap/children/540-advertised-schema-digest/{TASK,STATE}.md` COMPLETE_SOURCE_ONLY.

**Live #590/#540 remain OPEN:** installed process/source SHA, client cached tool generation, true route, ingress/audit and response-delivery ACK unqualified. Earlier connected client: `list_projects` success six staging projects; `runtime_doctor` old 12-check WARN; `runtime_status` generic internal error; source-merged Q7 preflight not advertised. #648/#649 only exclude source inconsistency on synthetic in-process tests, not stale installed host/client or reply mismatch. Next requires operator-approved *private read-only* exact running-process build/tool schema plus one-good/one-failing opaque request correlated client→dispatcher→installed MCP audit→delivery→originating client; no guessed remote host/tunnel. Fabric #942 A6 off-target journal + #943 A7 independent rollback remain OPEN and block fleet live release. #642 host admission separately owned; Fabric #1398/#1400 externally owned, AIfordable #370 and Fabric #972 real Claude Q7 pending. #381 stays OPEN; Claude/EnerCue NO_DISPATCH. No host/tunnel/service, credential, or paid API mutation this turn.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=dcd3e653bb16a787f98003c873ff1ec0b6160a85e9f96f7e9ecb99541bf94a32 bytes=1999 -->
## 2026-10-10 evening — #590 exact-request response/audit SOURCE proof #648 MERGED, live tunnel still OPEN

[PR #648](https://github.com/Blacksp1d3r/runner-mcp/pull/648), reviewed head `403eedf2429fda7d4b84839aa70790a3a6e71ae5`; attribution run `38075662830` SUCCESS, full validation `38075662792` SUCCESS (Ruff, 2773 pytest, built release artifact, clean demo), squash `16f3dc9f118f7a02747a3050fe7409bc7fe3c32e`. Source-only child `roadmap/children/590-mcp-response-audit-lineage/{TASK,STATE}.md` COMPLETE_SOURCE_ONLY. One authenticated in-process MCP session proves success `list_projects` and synthetic degraded `runtime_status` each yield distinct `X-Request-ID` and unique W3C spans, exact matching JSON-RPC answer class + audit entry, without leaking private-looking manager errors. Initial red test only misread the MCP project list item framing, fixed at exact-green HEAD; Failure Museum RMCP-F-0022 records it. No deployed host/service/tunnel/code rollout from this test.

**Remaining operational #590:** actual ChatGPT-connected release/host/client catalogue/return-route identity remains unqualified: previously observed `list_projects` structured success, older 12-check `runtime_doctor`, `runtime_status` opaque failure, source-merged #643 Q7 preflight absent from connected advertised tool set. Need owner-approved FIRST PARTY private read-only exact process build/catalogue/schema fingerprint and one known-good/one failing opaque-ID request mapped through authenticated client admission → dispatcher → installed server/audit → response-delivery ACK → client. No assumption that local TestClient proof equals live tunnel. Release A6 #942 and independent rollback A7 #943 remain OPEN; no unapproved deployment or guessed restart. Runner-MCP #540 session generation and #642 host permission must not be bypassed. Fabric #1398/#1400 delegated Fabric chat, AIfordable #370 physical worker and Fabric #972 real Q7 owner are external. #381/#590 OPEN; Claude/EnerCue NO_DISPATCH.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=831cb08ee32b485b4d033979098c28b228210abcbbe8e1a17707ba6c42501ba0 bytes=2138 -->
## 2026-10-10 late — Runner-MCP Q7 communication source repairs FINISHED; live rollout BLOCKED

Operator confirmed Fabric chat owns #1398/#1400; Runner-MCP chat owns Q7 communication side. [PR #646](https://github.com/Blacksp1d3r/runner-mcp/pull/646) source MERGED `a8833190b62e1ace6d88617951116cca541cf8ba` (exact head `e196f38208abf1704dd7c2d815679c03a656170c`, attribution + full `38073594605` SUCCESS, Ruff, 2768 pytest, artifact, demo): known first-party Q7 failures now return fixed safe `runner-mcp/coding-availability-qualification-unavailable/v1` with separately classified confirmed `not_started` vs uncertain `unknown` execution effect. Both result/dispatch/retry unverified/disallowed; previous handler threw one generic ValueError. [PR #647](https://github.com/Blacksp1d3r/runner-mcp/pull/647) source MERGED `d078781d28f98398359e4db163dd8c248a77264d` (exact head `ea6e27bb1b3dcfe256b561ff8955bf31c0cdd768`, attribution `38073911858`/`38074186402` SUCCESS, full `38073911864` SUCCESS, Ruff, 2772 pytest, artifact, demo): Q7 positive response requires `assignment_requests` to be exact integer 1, denies JSON true/1.0/string "1" numeric spoofing. New independent child TASK+STATE complete source only, diagnostics RMCP-F-0020 and RMCP-F-0021 tracked.

**Live communication still unqualified:** one connected read-only trio showed structured `list_projects` (six staging), older 12-check `runtime_doctor` WARN, opaque `runtime_status` error; source-merged #643 Q7 preflight absent from connected advertised catalogue. This indicates unresolved installed-version/catalogue/response-path identity; does not prove which host/client route is wrong. #590/#540/#642 need approved private exact installed build/tool-schema/per-request ingress↔response-delivery proof, safe Fabric A6/#942 and A7/#943 rollout, no broad remote shell or speculative restart. Fabric #1398/#1400 trusted issuer/lease/fence, AIfordable #370 right-host rootless worker, Fabric #972 actual authenticated Q7/Agent Bus ACK remain separate owner gates. #381 operational OPEN, Claude/EnerCue #89 NO_DISPATCH, no host/service/tunnel/credential/paid API calls.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=7e6b3d1f5cd663b9f5500ea8980fb72330714c7c944a3dc1e74f5c30caf8c929 bytes=2583 -->
## 2026-10-10 evening — Q7 communication fixes (#381); Fabric lease/fencing stays with other chat

User explicitly assigned Fabric #1400/#1398 to Fabric chat; Runner-MCP chat resolves independent Q7/MCP communication defects without changing shared host or Fabric authority. New [PR #646](https://github.com/Blacksp1d3r/runner-mcp/pull/646) MERGED as `a8833190b62e1ace6d88617951116cca541cf8ba`, exact HEAD `e196f38208abf1704dd7c2d815679c03a656170c`, attribution `38073594611`+review `38073697157` SUCCESS and full `38073594605` SUCCESS (Ruff, **2768 pytest**, release artifact, clean five-minute demo). Fix: Q7 known handler errors are now fixed sanitized typed results with `qualification_effect=not_started|unknown`, `result_verified=false`, `dispatch_authorized=false`, `retry_authorized=false`. Application-level failures no longer collapse to generic ValueError, while uncertain post-launch side-effects are NOT blindly retried. `roadmap/children/381-q7-communication-errors/STATE.md` COMPLETE_SOURCE_ONLY. Failure Museum RMCP-F-0020 records the source-only correction.

Separate [PR #647](https://github.com/Blacksp1d3r/runner-mcp/pull/647) exact HEAD `ea6e27bb1b3dcfe256b561ff8955bf31c0cdd768` adds stricter integer-type check for Q7 `assignment_requests`: Python `True == 1` and `1.0 == 1` could falsely count as exactly one worker assignment. Unit regressions now reject bool, float and string. Attribution `38073911858` SUCCESS; Ruff and **2772 pytest** PASS; artifact/demo in progress at this checkpoint; no merge until all exact-head green. Distinct child `roadmap/children/381-q7-assignment-count/{TASK,STATE}.md`, source only.

Live connected read-only MCP still returned structured six-project `list_projects`, legacy 12-check `runtime_doctor` WARN and opaque failing `runtime_status`. New source-merged `fabric_coding_availability_preflight` (#643) is absent in the connected tool catalogue. Thus installed process/catalogue/response route has **NOT** been qualified (#590/#540/#642). New #646 code cannot repair a failure before handler invocation or become live by source merge. Fabric A6/A7 protected fleet exact release + separate private per-request ingress→response-delivery proof is needed, without speculative tunnel/host restart. Fabric #1400/#1398 trusted durable issuer/lease/fence; AIfordable #370 actual right-host Claude user-service; Fabric #972 authenticated real Q7 return remain OPEN. Runner-MCP #381 stays operationally OPEN and Claude/EnerCue #89 NO_DISPATCH. No host/tunnel/services/credentials, paid provider or protected storage mutation.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=c5feff31866af62386a30d7270e508ef45d3044e9f7604bc35b72cb67e7974f0 bytes=2848 -->
## 2026-10-10 evening — Claude #381 fixed listener provenance PR #645 MERGED; trusted Fabric authority still blocks operational closure
Operator asked to actually finish [Runner-MCP #381](https://github.com/Blacksp1d3r/runner-mcp/issues/381). Source-only security slice [PR #645](https://github.com/Blacksp1d3r/runner-mcp/pull/645) implemented exact fixed rootless `systemd --user` MainPID-to-socket-inode corroboration: unknown/foreign/reuse-port/PID drift fails closed without successful service observation. Branch exact HEAD `446a1edc8129a51421a6ef1b6516f2a84e1ab93f`; exact-head attribution `38071120207` and review `38071261321` SUCCESS; full validation `38071120259` SUCCESS (Ruff, **2752 pytest PASS**, built release artifact, clean demo); squash MERGED `e29105cf6ed5baed42849dcdc8d706df97b182bc`. Original red first-head pytest was caused by double-escaped synthetic fixture newlines only (2744 other tests passed); fixed on exact green head. New independent `roadmap/children/381-fixed-service-listener-owner/{TASK,STATE}.md` SOURCE_COMPLETE. Failure Museum RMCP-F-0019 indexed with strict limits.

**External dependencies as of this review:** Runner-Fabric #1400 and #1398 OPEN — no trusted shared durable cross-host lease/fence and signed or authenticated lifecycle issuer/JIT executor; #1172 OPEN and #1422 design DRAFT. Fabric #1433/1446/1447/1448 source MERGED, but #1448's real HTTP is to isolated synthetic MCP peer only, NOT real installed AIfordable service. AIfordable #370 OPEN — packaged right-host rootless service start/status/stop/disabled/listener-gone receipt unverified. Fabric #972 OPEN — real same-route authenticated Q7/Agent Bus return path not proven. Runner-MCP #643 source-merged read-only Q7 preflight unavailable in current connected client's tool schema; live `build_identity` gave generic internal failure while `fabric_operational_snapshot` returned degraded=true, agent-bus relay evidence unavailable, `execution_enabled=false`, `mutation_enabled=false`. No installed host/catalogue/version proof.

**DO NOT CLOSE #381 or start Claude/EnerCue #89.** This PR does not create trust authority, live PID/host qualification or network endpoint. Local MainPID check remains non-atomic and may fail closed if worker delegates listener to another process; do not bypass by interpreting numeric port alone. Next required sequence: Fabric #1400/#1398 trustworthy, durable enrolled issuer+lease/fence with JIT checked right-host mapping -> operator-authorized AIfordable #370 correct-account fixed unit qualification and process/listener receipts -> Fabric #972 real authenticated Q7 synthetic return -> separately approved bounded Claude worker dispatch. No shell/host/service/tunnel/credential/protected storage/provider API change from this lane. #630/#634 belongs to other chat; never clobber its source.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=94c1bdbacdce3d0f715b07377ba083d6cca79f42ba8b7b2c4014e695fdc618fb bytes=1875 -->
## 2026-10-10 afternoon — #638 real JSON Schema proposal regression LANDED; physical authority unchanged

Independent BPA-02-T source-test [PR #638](https://github.com/Blacksp1d3r/runner-mcp/pull/638), exact reviewed head `3c02f04167075e59f6d872359ce1b404b02c90cc`: attribution `38052880661` SUCCESS, validation `38052880714` Ruff/pytest + built artifact + clean five-minute demo all SUCCESS, Clean Ubuntu installer `38052880727` SUCCESS; squash MERGED `5231c6814d8bc80d9ddc7eba7a2e5fb44212e708`. `roadmap/children/bpa-02-schema-validation/{TASK,STATE}.md` and child index now mark COMPLETE_SOURCE_ONLY. Existing `tests/unit/test_repository_manifest_candidate.py` had self-tested with a bespoke miniature interpreter; now uses dev-only OSS `jsonschema>=4.23,<5` and real `Draft202012Validator.check_schema/validate` with synthetic fail-closed negative cases. No changes to proposal YAML/JSON schema or executable runtime configuration; Failure Museum RMCP-F-0018.

**Live authority remains BLOCKED.** #630/#634 still OPEN: no proven Git primary/single writer, physical isolated restore, independent storage receipt, correct Fabric lease/fence or operator approval; root `project.yml` remains absent. #590 installed build/tunnel request↔response lineage still unverified; #587/#588 physical backup/restore still unproven, preserve GitHub artifacts. #381 is exclusively under another active chat (that chat's #637 source changed main before this task; do not duplicate). Fabric #1428 and PR #618 remain separate owner/review lanes. No production host/tunnel/service/mount/credential/deletion/Claude action took place.

Next: #634 owner-approved private read-only Git/storage evidence and isolated restore in its own lane; #590 approved installed build/catalog plus opaque request↔response correlation. A docs/source CI pass never grants deployment or storage authority.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=7f801e737a3e423e83bf6f5265b9930de49aa3b2a5baa397f67b78b29c002413 bytes=2474 -->
## 2026-10-10 — #381 operator-priority Claude source security PR #637 MERGED; live trust chain still BLOCKED
Runner-MCP #381 remains operationally OPEN and actively owned by this Claude lifecycle chat, distinct from the other chat's blueprint #630/#634 lane. After source baseline PR #628, independently implemented fixed lifecycle pre-action consistency: [PR #637](https://github.com/Blacksp1d3r/runner-mcp/pull/637), exact HEAD `e8e696d880729705c1e88a2055d60828fc66558a`, attribution `38052268180` SUCCESS, complete `38052268203` SUCCESS (Ruff, 2701 pytest passed, built artifact, clean demo), squash MERGED `16230a35698abf43d274cae27150ad0eeecce3b9`. New `roadmap/children/381-preaction-snapshot/{TASK,STATE}.md`: SOURCE COMPLETE, LIVE BLOCKED. Before action, START needs fixed service INACTIVE+listener ABSENT; STOP/RESTART needs ACTIVE+LOOPBACK_ONLY. Wrong/occupied port, duplicate action, transitional or failed service blocks before command. No new MCP endpoint/sudo/host install; no real PID ownership attestation, lease approval or production status from CI. Failure index RMCP-F-0017 and component failure register updated.

Cross-owner CURRENT: Fabric #1432 source-only typed exact intent preflight merged `2b108339aa0726ed6e541cf39114fd80952a2191`, always mutation_authorized=false. Fabric #1433 receipt correlation draft head `dd51a436fdf0d90b06d9599338801611bb28194a`, never execution-authorizing. AIfordable #555 rootless lifecycle evidence runbook merged `41326016bdddcdaf5cb05241de0774bebb12c4c7`. **Real** Fabric trusted issuer/lease/fence/JIT external #1172/#1400/#1398 remains open; canonical lifecycle design #1422 is still DRAFT; AIfordable #370 real fixed right-host rootless start/stop receipt remains open; Fabric #972 exact authenticated same-route availability and return proof remains open. Claude/EnerCue #89 NO_DISPATCH and no paid provider API fallback. Do not treat source CI or fixed listener presence as actual safe live worker readiness. No host/service/tunnel/storage/credential actions performed.

Next #381 owner-safe action once Fabric single-plane durable signed verifier available: bind only its exact enrolled target to fixed dedicated-host actuator, independently prove service/PID ownership + loopback and STOP gone with AIfordable owner, then Fabric #972 correlation/lease/fence synthetic admission. No generic cross-user systemctl or duplicated Fabric scheduler. Other independent #630/#634 and #587/#588 lanes not modified.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=d76dcc39745f40e33d75d838cbfa7773c6d078ff3d3eff18987b0ad85410ce17 bytes=2389 -->
## 2026-10-10 afternoon — #590 mixed-result connected probe evidence MERGED (no #381 work)

[PR #636](https://github.com/Blacksp1d3r/runner-mcp/pull/636) exact head `e35513459760107e0e555f66313360b5f5884fbc`, attribution `38052251708` SUCCESS and full validation `38052251712` Ruff/pytest, built artifact, clean demo all SUCCESS; reviewed, squash MERGED `74faab4c1a5f1b9111cf0c847e2e931af91d2619`. New `docs/diagnostics/CONNECTOR_PROBE_MATRIX_2026-10-10.md` and canonical triage/Failure Museum updates record one connected session's bounded facts.

Structured responses: `list_projects` includes runner-mcp in six staging projects; `project_capabilities` generic adapter/project root available; `queue_status` zero queued/claimed/running and two available workers; `safety_status` operator stop inactive; `runtime_doctor` WARN with only 12 checks, 0 failures and 3 warnings. Generic tool errors for `build_identity`, `project_status`, `worker_status`, file metadata, project preflight and Fabric mirror/bridge/host readiness; some private Fabric preflights surfaced only generic nested `INVALID_ARGUMENT`. Same source `cfg.public_summary` supports list/status projection, so classification is **mixed-success unlocated ingress/dispatch/serialization/return-lineage**, NOT a proven bad Git project, total tunnel outage, correct installed generation or qualified physical storage.

#590 is **OPEN** for approved operator-private installed build/schema/client catalog fingerprint and single known-good vs failing request with opaque ingress/dispatch/delivery correlation; do not restart/update/rotate keys or invent host identity. #634 / #630 remain **OPEN/BLOCKED_EXTERNAL_AUTHORITY** for actual local Git primary, one-writer fencing and isolated restore. `project_root_available=true` does not qualify primary or independent archive. #587/#588 remain physically unproved; preserve provider artifacts. #381 work exclusively belongs to the separate active chat; no competing branch/runner/Claude tasks touched. No production mutation or private topology exposure.

Next safe external operator step: perform the authorized read-only first-divergent-edge correlation for #590 or approved private source authority admission for #634; independently assigned reviewers handle PR #618 and Fabric #1428. Avoid a new source-only code fix until the installed generation and failing edge are known.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=fcd45d5363097663f9b59309a43d32ae44098b68bc520d543912c13d78634d6a bytes=805 -->
## 2026-10-10 — Final #630 issue closure reconciliation
After docs-only PR #635 merged, GitHub read-only checks unexpectedly found parent #630 `CLOSED` while #634 remained `OPEN`. The closure trigger/actor is not independently proven; it must not be interpreted as acceptance. Explicitly REOPENED #630 via GitHub, with `state_reason=reopened`, and kept operator gate #634 OPEN. Failure Museum `RMCP-F-0016` records this recurrence. #381 still belongs to other active chat, not this lane. All three blueprint PRs #632/#633/#635 are merged with exact full CI green; no approved root project.yml, physical Git authority, independent restore, Fabric lease, service/tunnel/host change or archive deletion. Next owner action is read-only #634 authority qualification, not rerunning completed source changes.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=4d18be6649d45175f4246d2dcaa9c551801e378341cee1b5e28c5fde465ef6d6 bytes=2415 -->
## 2026-10-10 — #630 blueprint source children LANDED; #634 operational Git authority BLOCKED (final checkpoint)
This chat did **not** touch #381 (separate active Claude owner/chat).

BPA-03 [PR #632](https://github.com/Blacksp1d3r/runner-mcp/pull/632), exact head `a3614c5172a06879ac672c34033a9fb462aa8223`, attribution `38046631374` and validation `38046631455` ALL SUCCESS; merge `a59875b943441b19ba864ae6643ef9458541020c`. Legacy task index and future TASK/STATE convention merged; `bpa-03/STATE.md` COMPLETE. Historical #381 child never modified.
BPA-02 draft-only symbolic YAML and JSON Schema [PR #633](https://github.com/Blacksp1d3r/runner-mcp/pull/633), exact head `bcf90a3c7525c46956bb2a11a3d7a426d7455817`, attribution `38046821035` and validation `38046821043` ALL SUCCESS, merge `261aed632fd2539af33896ba6574ff4d6b05d536`. Synthetic invalid authority/private-field tests added; early Ruff I001 corrected, Failure Museum RMCP-F-0014. `bpa-02/STATE.md` COMPLETE means *design source only*, no qualified root manifest.
Remaining host/source authority [issue #634](https://github.com/Blacksp1d3r/runner-mcp/issues/634) has blocked `bpa-02b/{TASK,STATE}.md` from docs [PR #635](https://github.com/Blacksp1d3r/runner-mcp/pull/635), exact head `014445d226b6da6f03b77ab87bad3d02433e43fe`, attribution `38047164866` + full CI `38047164865` ALL SUCCESS, reviewed and MERGED `5e364a0224afce8ce7004bd4fd65ad326e0e9c6b`. `bpa-02b/STATE.md` remains BLOCKED explicitly; #630 and #634 must remain OPEN.

There is **no root `project.yml`**, no verified local Git primary, delegated independent storage/fenced mirror/restore evidence or true Fabric lease/approval. The proposed `project_manifest_candidate.yml` is documentation outside root, `BLOCKED_AUTHORITY` and `UNKNOWN`, not an authorized runtime input. No GitHub artifact deletion, live backup copies, restore, host/tunnel/service/restart/credential/mount/storage changes. #587/#588 still waiting for independent physical custody, #590 installed version/response lineage unqualified, Fabric #1397 owned separately.

Next safe operator-owned step: #634 BPA-02B.1 **approved private read-only** canonical Git/source authority admission; then isolated restore/fencing and separate strict promoted manifest/approval. Do not resume issue #381 from this lane or bypass AIfordable/Fabric authority. No further safe independent code mutation is implied by these docs.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=f50ec00e7dd9e1d7670eda14b22ffda599fc8942e1ca0e5d85b4eeb9fc72f109 bytes=2589 -->
## 2026-10-10 — This Runner-MCP lane excludes #381; blueprint #630 source children reconciled
User explicitly assigned operational Claude #381 to a **different active chat**. Do not claim, branch on, restart, deploy or duplicate that work; issue #381 remains operationally OPEN there.

Independent #630 outcomes:
- BPA-03 legacy/new-child mapping [PR #632](https://github.com/Blacksp1d3r/runner-mcp/pull/632), exact HEAD `a3614c5172a06879ac672c34033a9fb462aa8223`, attribution `38046631374` + full validation `38046631455` ALL SUCCESS, reviewed, squash MERGED `a59875b943441b19ba864ae6643ef9458541020c`. `roadmap/children/bpa-03/STATE.md` COMPLETE. Historical #381 and diagnostic components indexed **without edits**.
- BPA-02 symbolic manifest **proposal only** [PR #633](https://github.com/Blacksp1d3r/runner-mcp/pull/633), exact final HEAD `bcf90a3c7525c46956bb2a11a3d7a426d7455817`, attribution `38046821035` + full validation `38046821043` ALL SUCCESS; reviewed, squash MERGED `261aed632fd2539af33896ba6574ff4d6b05d536`. Strict proposal-only `project_manifest_candidate.yml` + JSON Schema and adversarial synthetic unit tests. Earlier CI `38046762677` failed a Ruff I001 blank-import separator only, corrected on final head. No root `project.yml`, no proven local Git primary, storage namespace, independent restore or Fabric lease; `BPA-02/STATE.md` COMPLETE applies **only to source design**.
- Remaining real authority is [#634](https://github.com/Blacksp1d3r/runner-mcp/issues/634) / BPA-02B. Docs-only [draft PR #635](https://github.com/Blacksp1d3r/runner-mcp/pull/635) proposed the blocked child contract and index; HEAD `014445d226b6da6f03b77ab87bad3d02433e43fe`, attribution `38047164866` and validation `38047164865` **PENDING** at checkpoint. Keep #630/#634 OPEN for verified owner-authorized physical authority, single-writer fenced Git, isolated restore and approved future operational schema/manifest. No source-only PR can grant machine authority.
- AIfordable #537 / Fabric #1397/#1428 remain separate operators; #587/#588 independent release custody and restoration remain OPEN without physical receipts; #590 current connector/source generation still unqualified. No production services, tunnel, credentials, host storage, GitHub artifacts or #381 workers touched.

Next safe step here: check PR #635 exact-head all CI and review; if source-docs green merge while keeping #634 BLOCKED; then reconcile GitHub/current handover and stop only if remaining tasks need real independent operator authority. Never infer successful restore or runner health from source CI.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=829b83faa7e10495ca0960c5fd436e633418fb414a6a6e49bbdf4625265a24bf bytes=2844 -->
## 2026-10-10 12:52 CEST — user-requested #381 recheck; authoritative issue scope corrected
Runner-MCP [#381](https://github.com/Blacksp1d3r/runner-mcp/issues/381) confirmed **OPEN** and deliberately NOT operationally finished. Issue body now reconciled with accepted one-Fabric-control-plane ADR; original `list_services(aifordable)`/same-user ServiceManager wording was unsafe for the separate `aifordable-coder` rootless account and is now explicitly historical. Source-only #628 merged `4981fa648aa127e5d2e0538b9eefec170f816466`, exact-head CI `38045484328` and `38045484330` SUCCESS (2,659 pytest). No actual host-local helper installed/bound; no live lifecycle action or Claude task.

New cross-repo progress: Fabric [PR #1430](https://github.com/Blacksp1d3r/Runner-Fabric/pull/1430), exact head `7b79664381602efd57869377c0a0ed8fac190745`, Foundation `38046362894` SUCCESS + attribution `38046362913` SUCCESS, squash MERGED as `2c3b3e0f6c3bbb5b6ff896811d900ead400f655c`. This provides a **pure synthetic readiness evaluator**, NOT a signed intent issuer or dispatched worker: even complete evidence yields `READY_FOR_REVIEW` and `dispatch_authorized=false`. Fabric [#1172](https://github.com/Blacksp1d3r/Runner-Fabric/issues/1172) and draft [#1422](https://github.com/Blacksp1d3r/Runner-Fabric/pull/1422) still lack trusted finalized lease/generation/fence/correlation issuer+verifier. AIfordable [#370](https://github.com/Blacksp1d3r/AIfordable/issues/370) lacks real packaged right-host rootless service lifecycle acceptance. Fabric [#972](https://github.com/Blacksp1d3r/Runner-Fabric/issues/972) authenticated loopback/return-path qualification OPEN. Division of owners confirmed by Fabric chat: Runner-MCP owns #381, AIfordable owns #370, Fabric owns #972/#1172. Do not duplicate their active work.

Fresh read-only client `fabric_operational_snapshot` returned generic internal tool failure; `list_services(aifordable)` returned an execution error. Failure alone provides **no evidence** of which host/version answered, whether worker service exists or whether system health is good. Do not retry-loop, restart or silently use an unrestricted shell, sudo, cross-host service alias or billed Anthropic API fallback. Claude/EnerCue #89 remains NO_DISPATCH.

**Next #381-safe action:** agree on exact first-party trusted verifier/attested local target binding with Fabric #1172 owner; then review the fixed helper under the right dedicated identity, package/operator-private lifecycle qualification, and actual Fabric #972 loopback+fence/correlation proof. No new host mutation or public lifecycle endpoint without that completed authority. `roadmap/children/381-claude-worker-lifecycle.md` contains current TASK+STATE and the per-owner gating sequence. Other independent work (#630 blueprint, #587/#588 physical backup) unaffected.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=6d297b39e2bfa843c51c40b4fc1ef3d29e5055b5567ace87aea94fc30a3e2016 bytes=1550 -->
## 2026-10-10 — Shared repository blueprint BPA-01 landed; BPA-02/BPA-03 still gated
[Runner-MCP #630](https://github.com/Blacksp1d3r/runner-mcp/issues/630) is OPEN. BPA-01 docs-only [PR #631](https://github.com/Blacksp1d3r/runner-mcp/pull/631), exact HEAD `f23c12079b2a2cdbb15b6ce2a2fa24c9b68c66f9`, attribution `38045941135` SUCCESS, full validation `38045941103` Ruff/pytest + artifact + clean demo all SUCCESS, reviewed and MERGED `20c19970d14b9402ce6a2393477f3056602498bd`. Final `roadmap/children/bpa-01/STATE.md` marked COMPLETE. `AGENTS.md` now references Library master v1.2 and repository blueprint v1.0; `docs/standards/REPOSITORY_BLUEPRINT_COMPATIBILITY.md` explicitly maps legacy structure and gaps. No mass rename, manifest/authority fabrication or runtime change.

Next #630 BPA-02: independently qualify symbolic project manifest schema and canonical local Git/storage authority before asserting local-first or creating `project.yml`; status BLOCKED/REVIEW_REQUIRED where not proven. BPA-03: map old issue/roadmap children while requiring TASK+STATE on new children, without duplicating canonical truth or clobbering active claims. Separate Fabric-owned automatic scaffolding remains unimplemented, not authorized here. Claude #381 source PR #628 landed but operational issue OPEN pending Fabric/AIfordable trusted lifecycle; #590 source #627/#629 merged but installed catalog/return-route unqualified; #587/#588 still no real 2/2 independent mirror or offline recovery, retain provider artifacts. Other AI owners' work untouched.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=9a83938257953ce6affecf4699b04d783923b0a10326b53c7dcbd3395b96c227 bytes=3266 -->
## 2026-10-10 — Claude priority #381: fixed host-local rootless source slice #628 MERGED; live worker STILL BLOCKED
User explicitly prioritized Runner-MCP #381 to enable Claude on multiple projects. After issue #381 and Fabric/AIfordable dependencies review, [PR #628](https://github.com/Blacksp1d3r/runner-mcp/pull/628) source-only fixed rootless Claude actuator was merged: branch `feat/381-fixed-rootless-coder-actuator`, exact reviewed HEAD `e88e880c1c8db307d94c558250d12ee119c35e48`, attribution `38045484328` SUCCESS and full validation `38045484330` SUCCESS (Ruff, **2,659 pytest PASS**, built artifact, clean five-minute demo). Squash commit `4981fa648aa127e5d2e0538b9eefec170f816466` on main. Tests cover denied unsupported fields/UID/actions/versions, expired/invalid fence and lease syntax, central verifier unavailable/denied, fixed `systemctl --user` only, loopback port and unsafe listener checks, rootless wrong identity and attempted-but-unverified lifecycle action.

The source module `src/runner_mcp/fixed_coding_worker_actuator.py` is NOT a registered MCP tool/CLI/network endpoint, installed daemon, worker control plane or active scheduler. It hardcodes `aifordable-coder` and the exact coding-worker unit, accepts no user/unit/path/command/environment selectors, refuses actions without separately installed trusted Fabric authorizer, performs no sudo/cross-user switch, observes loopback-only port 8030 with bounded status and partial-mutation evidence. See `docs/architecture/FIXED_CODING_WORKER_ACTUATOR.md` and [child roadmap](https://github.com/Blacksp1d3r/runner-mcp/blob/main/roadmap/children/381-claude-worker-lifecycle.md).

**GitHub automatically CLOSED issue #381 on merge**, even though this was source-only; it was explicitly **REOPENED** immediately, because issue acceptance is operational, not simply code-present. Avoid auto-close issue keywords even in negated PR prose. Issue #381 comment #6096664381 records exact state. Physical acceptance still unmet: Fabric #1172/#1422 authenticated typed lifecycle issuer/verifier with durable lease/fence/expiry/idempotency/authorization and ONE scheduler; right-host fixed endpoint and managed installation under the dedicated rootless identity (AIfordable #370); actual packaged preflight/status/start/stop, disabled by default and loopback listener-gone proof; Fabric #972 authenticated availability/response correlation/fenced synthetic work claim; only then EnerCue #89 or other Claude project tasks. Fabric #1172 and AIfordable #370 owners received coordination comments, no competing edits. The github-runner ChatGPT-connected instance does NOT have AIfordable alias and cannot control another host user manager by registry guesswork. **#381 OPEN, Claude dispatch BLOCKED**, no live services or paid API calls.

Next safe action for Runner-MCP/AIfordable/Fabric owners: finish trusted first-party Fabric authority to local rootless actuator across correct host, prove only the fixed unit and dedicated account, then real rootless lifecycle and Fabric end-to-end availability/correlation. Keep existing #587/#588 storage work independent; no archive deletion/host mutation from this code merge. Current priority #381 until end-to-end readiness, then resume remaining roadmap.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=f65da42dfa94dc41c7c486cd7d06ba2c73e1bcfbfce37cd59b6ac6f2684c400a bytes=1749 -->
## 2026-10-10 — #629 build identity fail-closed source MERGED; #590 LIVE UNQUALIFIED
Runner-MCP [PR #629](https://github.com/Blacksp1d3r/runner-mcp/pull/629) exact head `53614092bafac8e528b4905fc962da72ffde4621`: attribution `38045401691` SUCCESS; full CI `38045401730` SUCCESS, all Ruff/pytest, built artifact and clean demo; reviewed then squash MERGED `7deb63cd8d623a74389c9f582d6e2d1ec688b2eb`. Now valid `build_identity` remains seven-field, invalid/unavailable identity returns fixed `runner-mcp/build-identity-unavailable/v1` / `identityEvidenceComplete=false` without private text or fabricated build evidence. Source-only; do not claim installed runtime fixed. Issue #590 was independently checked still OPEN; original doctor read returned 12 older checks and `runtime_status` failed, first live divergence unknown. No new live probe, restart or provider artifact deletion permitted without approved private evidence.

Parallel #381 Claude work now occupies [draft PR #628](https://github.com/Blacksp1d3r/runner-mcp/pull/628), latest observed head `e88e880c1c8db307d94c558250d12ee119c35e48`; do not duplicate or modify its branch. Fabric #1428 likewise remains independent active owner. Backup #587/#588 remain OPEN for physically independent 2/2 mirror plus offline restore after qualified AIfordable/Fabric volume delegation. Current source success does not grant physical custody.

Next safe #590 operator step: approved read-only installed source/build/interface + client catalog and ingress↔response lineage on an authorized fresh session, then verify new bounded identity/status tools once. In parallel, safely review independent roadmap children only after claim/PR check. No tunnel/host/mount/service changes, no shell bypass.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=4bb238f15b20ab5cfa1e0c8b5a2ab0c05dc088589d54431ed408697951063ff5 bytes=1195 -->
## 2026-10-10 — #381 source PR #628 exact-head CI checkpoint (supersedes previous)
#381 remains highest-priority user request: Claude project acceleration. Source draft [#628](https://github.com/Blacksp1d3r/runner-mcp/pull/628) branch `feat/381-fixed-rootless-coder-actuator`, exact HEAD `e88e880c1c8db307d94c558250d12ee119c35e48`. Current attribution run `38045484328` SUCCESS; validation `38045484330` Ruff/pytest SUCCESS (after fixing duplicate `action` test-helper invocation; previous run had 2 fixture-only errors, 2,657 passes), built artifact SUCCESS, clean five-minute demo IN_PROGRESS as last confirmed. No merge until all terminal SUCCESS and exact head/mergeability reconfirmed. Original Ruff UP022 corrected on earlier branch revision. Source-only fixed rootless actuator, trusted Fabric verifier absent by default, no live service activation/Claude dispatch. Coordinated source readiness with Fabric #1172 (issue comment #6096633905), Fabric typed proposal #1422 still draft. Operator host and Fabric lease/fencing/return path remain blockers. Keep #381 OPEN after source-only merge until AIfordable #370 and Fabric #972 live proof plus safe capability projection are complete.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=361bd3b6367d27b0d0c718ed22bf48130a2470775f846b0fde7953b63eecc09f bytes=2053 -->
## 2026-10-10 — #590 second source-only identity diagnostic PR #629 (draft, exact CI pending)
Reconciled both Library standards (master v1.2; repository blueprint v1.0), main HEAD `efac9975390da699da4373e34c0dbe774bebdc8f` at branch point, AGENTS, roadmap, dependencies, handover and current GitHub owners. The connected `runtime_doctor` independently again returned the old **12 checks**, WARN with 0 failed/3 warnings; `runtime_status` returned generic internal tool failure. Installed source, client catalog generation and exact return route remain UNKNOWN. Do not infer an outage or assume PR #627 code is live.

Runner-MCP #590 new isolated source-only [draft PR #629](https://github.com/Blacksp1d3r/runner-mcp/pull/629), exact head `53614092bafac8e528b4905fc962da72ffde4621`, adds fixed `runner-mcp/build-identity-unavailable/v1` with `identityEvidenceComplete=false` for missing/invalid/failed provider while preserving valid seven-field identity payload. Unit and authenticated MCP HTTP negative regressions cover fail-closed private error paths. Attribution CI `38045401691` SUCCESS; full validation `38045401730` IN_PROGRESS at this checkpoint. No runtime rollout or bridge repair claimed. Keep #590 OPEN for approved private source/catalog/ingress→response matching, even after source merge.

Independent Fabric #1397 remains owned by Fabric draft #1428; no parallel changes in that branch. AIfordable #553 already merged but storage binding is not live qualified; #587/#588 remain OPEN without two independent protected copies or genuine offline restore. No mount/copy/tunnel/restart/credential/artifact cleanup authorized. #618 remains separate green-CI review, no duplicate intervention.

Next safe action: inspect #629 exact-head Ruff/pytest, build, clean demo and attribution; resolve only confirmed failures, obtain review before merge, record updated head and preserve #590 live verification blocker. In parallel review other conflict-free source children only after claims/CI reconciliation; preserve Fabric and recovery owners.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=cb5dd9aa104359a8c854ffc66c3e0ee7d0383910004f8eedc9561eccfb8555e6 bytes=3532 -->
## 2026-10-10 — User priority changed to #381 Claude worker bridge; source implementation PR #628
User explicitly prioritized [Runner-MCP #381](https://github.com/Blacksp1d3r/runner-mcp/issues/381) over unrelated roadmap work to unblock Claude multi-project assistance. Reconciled existing issue, cross-owner comments, Fabric draft [#1422](https://github.com/Blacksp1d3r/Runner-Fabric/pull/1422), Fabric #1172/#240/#972, AIfordable #370 and existing same-user ServiceManager. No competing #381 branch/PR existed. **ONE Runner-Fabric control plane** owns scheduling, worker eligibility, lease/fence, authorization, idempotency, audit and return correlation. Runner-MCP is only a fixed host-local mechanism; dedicated Claude user manager must never be accessed via sudo or arbitrary cross-account systemctl.

New source-only [PR #628](https://github.com/Blacksp1d3r/runner-mcp/pull/628), branch `feat/381-fixed-rootless-coder-actuator`, exact head at this checkpoint `e7b0c4866fcbf1767e9ea73ad048c8ec89d7ae48`, DRAFT/OPEN, CI `38045392637` attribution QUEUED and `38045392668` validation QUEUED. Earlier CI head `af1838bd097e40e231fcca06b1752dfec7155bbe` FAILED Ruff UP022 (stdout+stderr PIPE) before pytest; corrected on latest head to `capture_output=True`, must check new exact-head CI. No merge before Ruff/pytest, clean demo, built artifact and attribution all SUCCESS.

Implemented isolated `src/runner_mcp/fixed_coding_worker_actuator.py`: fixed symbolic Claude coding capability and typed Fabric intent fields, strict no-extra-field/no arbitrary UID/unit/path/argv/env, short expiry and positive lease/fence/revision syntax. Absent Fabric authority verifier = BLOCKED; no runtime tool/CLI/endpoint registered. Dedicated identity `aifordable-coder`, exact rootless user service `aifordable-subscription-coding-worker.service`, fixed user-manager owner/private bus check and hardcoded fixed `systemctl --user` selectors; local port 8030 loopback-only observation with no raw output. Result always bounded with attempted-mutation flag (cannot misrepresent partial failed start as no mutation). Added synthetic negative tests and independent architecture and child-roadmap docs `docs/architecture/FIXED_CODING_WORKER_ACTUATOR.md` / `roadmap/children/381-claude-worker-lifecycle.md`.

**NOT YET #381 operational acceptance:** uninstalled/unregistered local helper, no trusted Fabric lease/fencing verifier bound, no authorized service endpoint, no `list_services(aifordable)` projection, no cross-identity execution, no live AIfordable #370 packaged service start/status/stop, no Fabric #972 loopback+return qualification, no actual Claude task dispatched. `aifordable` intentionally absent in current github-runner instance; do not spoof it. Keep #381 OPEN even after PR merge until real right-host first-party qualification under one Fabric controller. EnerCue #89 NO_DISPATCH; existing Claude subscription worker itself previously qualified, do NOT reinstall or switch to paid API. No live host, credential, service, tunnel, disk, runner or provider billing changes.

Safe next action: confirm #628 exact HEAD and all CI jobs; focused fix for concrete CI failures; merge source-only only after complete green CI and review while keeping #381 OPEN. Then operator/Fabric coordination for trusted intent verifier, dedicated-user rootless helper installation, post-start loopback and post-stop absence under AIfordable #370, Fabric #972 end-to-end correlation/fence, and first synthetic claim before permitting real Claude work.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=8b013de2ed1ef8991fd35fd1af4245389f5861ce73d80bd38ac15d26eb963f96 bytes=926 -->
## 2026-10-10 — Fabric #1397 owner has active #1428; exact lint blocker localized
Fabric #1397 is actively continuing in a separate owner lane via [draft PR #1428](https://github.com/Blacksp1d3r/Runner-Fabric/pull/1428), exact HEAD `e3521f49ba996b378fdc132b8a922cc04b2bebcf`. CI attribution `38042060760` SUCCESS. Foundation `38042060585` FAILED strictly `foundation.lint` Ruff `C408` in `tests/test_storage_binding_evidence_gate.py:9` (`dict()` to literal). `foundation.tests` and `foundation.doctor` are SUCCESS. Read-only diagnosis passed to its owner as PR comment #6096292386; no competing Fabric branch or workflow rerun. After owner correction require fresh exact-head Foundation+attribution CI. #1428 is read-only fail-closed AF-SB evidence work, NOT live service/physical namespace delegation; its ongoing work must not be duplicated by Runner-MCP. Issue #1397 OPEN; #587/#588 physical acceptance remains blocked.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=13140ae5938a06180670d18b34401d5b6cce3374ef065955108eafb85cc722c7 bytes=1872 -->
## 2026-10-10 — Read-only connector split evidence and #618 CI reclassified
#590 further same-session read-only evidence: `fabric_operational_snapshot` returned structured `runner.fabric/operational-snapshot/v1`, `degraded=true`, `agent-bus.relay` unknown with `reason_code=evidence-unavailable`, `execution_enabled=false`, `mutation_enabled=false`, capacity unknown. `list_projects` failed with generic internal tool error. Alongside `runtime_doctor` WARN (older 12-check vocabulary) and generic failures from `runtime_status` / `build_identity`, these prove **mixed tool outcomes**, not confirmed shared installed/runtime identity or healthy worker queue. Issue #590 comment #6096271084. No tool retry loops, host changes, tunnel resets, credential rotation or live deployment.

Independent #618 read-only review (ownership preserved): draft/open exact head `eb7e9fdc8699cd461e39176ff52f89d71669428a` is currently mergeable/clean but left OPEN. Attribution `37963241193` SUCCESS, latest validation `37963241191` all 3 jobs SUCCESS (Ruff/pytest, built artifact, clean five-minute demo). The former external MCP Registry timeout no longer blocks the current CI; source-only quarantine ledger still needs missing-vs-ever-initialized semantics and power-loss/rearm/cursor convergence review under #615/#616/#617 before merge/activation. Owner informed in PR comment #6096268341; publisher check must not be bypassed. No code changes to #618.

Source #590 PR #627 is ALREADY MERGED at `e06fe5b7f44c92ae22d4fa291a142b6b67803db3` with full exact CI green, but installed connector version/return lineage remains unknown. Physical protected archive custody still BLOCKED by AIfordable #537 `qualified:false` and Fabric #1397 unbootstrapped dedicated namespace; Runner-MCP #587/#588 remain OPEN, no 2/2 off-primary copies and no offline restore proof. Retain GitHub artifacts.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=a204d9c66a49e55c54deb971c8acf24c12db393613253c05a5a4782def9c6bac bytes=3046 -->
## 2026-10-10 — #627 bounded status source security MERGED; connected runtime still unqualified
Runner-MCP independent #590 source-only [PR #627](https://github.com/Blacksp1d3r/runner-mcp/pull/627): exact head `e70e11702504c3fe161900ced4afceff8c7df084`, attribution `38042225385` SUCCESS, full validation `38042225393` all 3 jobs SUCCESS (Ruff/pytest, built artifact, clean demo), squash MERGED `e06fe5b7f44c92ae22d4fa291a142b6b67803db3`. Source `runtime_status` now returns fixed `runner-mcp/runtime-status-degraded/v1` / `state=degraded` / bounded per-manager reason code / `runtimeEvidenceComplete=false` on first-party manager read/error/non-object; keeps normal success unchanged. Four authenticated HTTP regressions prove no private exception or partial manager evidence leak. First CI heads failed Ruff I001 third-party import grouping only and were corrected on exact merged head. Issue #590 **OPEN** for actual client/installed source/catalog/return-route qualification; no active server/runner/tunnel deployment/credential/storage change.

Additional #590 read-only observation: connected `runtime_doctor` returned 12-check WARN (0 failures, 3 warnings) omitting `self_update_source_baseline`, `self_update_runtime_activation`, and `fabric_a6_binding_state` checks that current main source necessarily emits. Connected `runtime_status` and `build_identity` returned generic internal errors. This supports SOURCE-RUNTIME/CATALOGUE GENERATION MISMATCH possibility but cannot prove responding instance. Issue comments #6096224333 and #6096255810; bounded operator-private diagnostic required before claiming tool response correlation and installed version. Don't retry old tunnel restarts or reuse stale doctor evidence.

Cross-project back-up chain: AIfordable issue #537 first source slice PR #553 exact head `dedbc8296313ec8a455a98cae85499dcd28ad9e2`, CI `38038298136` SUCCESS, squash MERGED `486896fe0feac1ffbda51a8b8c3ca002f1161eb5`. Private registry binding still `qualified:false`; this does NOT authorize mirror writes. Fabric #1397 owner notified in issue comment #6096212348, remains OPEN for admitted live first-party same-host release namespace/bootstrap. Runner-MCP #587/#588 remain OPEN with **0 verified physically independent 2/2 copies / 0 genuine offline restore receipts**. Next authorized order: qualify machine runtime/volume/binding -> Fabric #1397 host-owned namespace -> fresh #586 read-only readiness -> #587 protected pair immutable mirror+verification -> #588 offline isolated real reader/bootstrap restore+cleanup -> only then evaluate GitHub artifact deletion. Existing provider artifacts retained.

Next safe independent Runner-MCP task after #627: source-only review of bounded build identity *unavailable* semantics, but do not fabricate healthy identity or change production runtime. Priority live gap #590 requires fresh approved read-only installed build/route evidence by operator; source merge alone is not live repair. No unapproved host, tunnel, mount, archive, self-update or credential changes.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=3305fce31207863518a834e2e19f0f45434241c6f37d09c6f386559c10492be1 bytes=3184 -->
## 2026-10-10 — #590 bounded runtime-status diagnostics; AIfordable #553 source dependency MERGED
GitHub first reconciled after #626: Runner-MCP #587/#588 **OPEN** without any actual 2/2 independent physical mirror or offline recovery receipts. AIfordable [#553](https://github.com/Blacksp1d3r/AIfordable/pull/553) exact head `dedbc8296313ec8a455a98cae85499dcd28ad9e2`, exact CI `38038298136` verify SUCCESS, squash `486896fe0feac1ffbda51a8b8c3ca002f1161eb5`; however private release-archive custody binding remains `qualified:false`. Fabric #1397 still OPEN for separately admitted live host-owned fixed namespace/bootstrap; dependency update posted in Fabric #1397 issue comment. No storage mutation or artifact pruning permitted.

#590 independent source-only security child: [draft PR #627](https://github.com/Blacksp1d3r/runner-mcp/pull/627), branch `safety/590-bounded-runtime-status-degradation`, exact HEAD `e70e11702504c3fe161900ced4afceff8c7df084`. `runtime_status` no longer propagates private manager `str(exc)` in `ValueError`; when self-update/bootstrap/update status is unavailable/malformed it returns a categorical fixed-schema `degraded`, `runtimeEvidenceComplete=false` and no partial/secret-bearing manager status. Four authenticated MCP HTTP regression cases cover each failing manager and malformed nonobject evidence, check sanitized audit. CI attribution run `38042225385` SUCCESS; full validation `38042225393` Ruff/pytest SUCCESS and built artifact SUCCESS; clean five-minute demo IN_PROGRESS at last observation. Two earlier heads failed Ruff import-group I001 only, corrected at exact current HEAD; do not merge unless clean demo also terminal SUCCESS and exact PR HEAD unchanged. No runtime deployment, connector/tunnel/server restart or workspace permissions changed.

New read-only evidence #590 (issue comment #6096224333): connected `runtime_doctor` returned a structured 12-check WARN (0 failed, 3 warnings); current `main` server doctor unconditionally includes `self_update_source_baseline`, `self_update_runtime_activation` and `fabric_a6_binding_state` names but none returned via live connector. `runtime_status` and `build_identity` returned generic internal failures. This proves doctor-result vocabulary does not match current source's expected complete checks, consistent with installed version/catalog/route drift, without proving which edge or runtime answered. #627 improves error handling only and does not prove live connector recovery. Do not equate client tool listing or doctor return with exact current source; require approved safe private installed-build + interface/route identity evidence and fresh session, no speculative host or transport changes.

Next safe steps: check #627 exact HEAD attribution + ALL 3 full-validation jobs; after exact green perform independent review, mark ready, merge with explicit head lease (title must avoid issue auto-close), confirm #590 stays OPEN; update canonical handover and Failure Index. Otherwise classify concrete CI failure and fix only focused source/tests. Then continue bounded #590 diagnosis or await separately authorized Fabric #1397 / #586 volume and release archive proofs.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=4753f791bf17e2a807359e1ebe8fcdef188085b1fe4423bf698f40a4f30de272 bytes=2135 -->
## 2026-10-10 — Final mirror re-verification #626 MERGED, #587/#588 remain physically BLOCKED
Runner-MCP source-only PR [#626](https://github.com/Blacksp1d3r/runner-mcp/pull/626), branch `fix/587-final-mirror-reverification`, exact head `abd2c4eb05348b86b87e09f65acd5cf149d98972`, attribution `38038139765` SUCCESS and validation `38038139723` SUCCESS (Ruff/pytest, clean demo, built artifact), merged squash `5aba8423594290a7837208e53721234dfe0df778`. Final mirror reporting now revalidates operator BACKUP permission, pinned release pair, full #586 independent-volume readiness, both secondary archives after the second copy, then pins again. Four added regressions confirm late unmount, first archive corruption, operator stop and pin promotion all BLOCK overall success. PR title changed from auto-close keyword before merge; **GitHub #587 and #588 independently rechecked OPEN**. No actual physical mirror or restore was performed.

#590 code/transport diagnosis documented in [issue comment](https://github.com/Blacksp1d3r/runner-mcp/issues/590#issuecomment-6095722626): `runtime_doctor` returns structured WARN, whereas `runtime_status` and `build_identity` fail internally. In server source, doctor handles `SelfUpdateError` as WARN whereas runtime_status merges runtime managers then raises a `ValueError(str(exc))` on certain errors; hypothesis only pending authorized runtime traces, and raw exception text should be sanitized in a separately tested source fix. No tunnel/host restart, credential changes or mounted volume actions.

External gate remains AIfordable #537 / PR #553 draft red test-date regression (CI `38035068769`: 9 test failures, 1352 pass; stale test clock versus 2026-10-10 authority; owner notified) then Fabric #1397 fixed release-archive namespace and owner-private host bootstrapping. Only then fresh #586 readiness -> actual 2/2 #587 independent immutable copies -> real offline #588 restore and cleanup -> artifact deletion review. Existing provider archives retained. Canonical source, roadmap and agent files reconciled in main; do not resume at stale in-progress #625/#626 checkpoints below.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=64ba2a233afd3998b967812dfa3f6ef2cc3f6345eedb0d7558479a2770273d86 bytes=3933 -->
## 2026-10-10 — Reconciled after chat rollback; #626 final mirror safety PR OPEN
Repository: `Blacksp1d3r/runner-mcp`; base: `main`. Canonical master: v1.2. Do not replay already merged PRs #621–#625 after an older UI/chat view. #624 merged `8460283b1fe34ffd2fe4be9426682ff3d1cf6f83`, #625 merged `2e274c5b4ed9bf14842803a832689f79cbb805c9`; #625 exact-head attribution `38030008919` and validation `38030008996` all four jobs SUCCESS. Handover/agent exchange had an outdated in-progress #625 entry; this checkpoint supersedes it.

New source-only PR [#626](https://github.com/Blacksp1d3r/runner-mcp/pull/626), branch `fix/587-final-mirror-reverification`, exact HEAD `abd2c4eb05348b86b87e09f65acd5cf149d98972`, status `PR_OPEN / WAITING_CI` (draft). It guards the window between the second copy and final "verified": reasserts BACKUP operator safety, exact protected pair, full #586 independent-volume readiness, both secondary checksums/custody verifications and pins again after final checks. Adds 4 regression tests for late mount loss, first-copy corruption during second copy, late operator stop and last-moment pin promotion. Attribution run `38038139765` SUCCESS; full validation run `38038139723` IN_PROGRESS at checkpoint. Reinspect exact HEAD, full Ruff/pytest, built artifact, clean demo and attribution before marking ready/merging. Do not close #587 on merge: this is not a physical backup.

External blocker: AIfordable issue #537 / [draft #553](https://github.com/Blacksp1d3r/AIfordable/pull/553), head `fea120cb18ab87d8ece7627b539ff27a981bd5a7`, CI `38035068769` FAILED in Test API (9 failed / 1352 passed). The registry `last_reviewed=2026-10-10` is newer than the hard-coded 2026-10-08 test clock in topology-guard tests, so the fail-closed guard rightly yields `TOPOLOGY_FUTURE_DATED/REVIEW_REQUIRED`. Exact issue diagnosed and commented on #553; owner should update fixture time without weakening runtime future-date rejection, then run full CI and separately qualify binding (currently false). Avoid duplicating concurrent AIfordable owner changes.

Fabric #1397 source-only PRs #1426/#1427 MERGED but trusted live provider/bootstrap is OPEN. Runner-MCP #587/#588 OPEN: **zero demonstrated physical 2/2 independent mirrors and zero real offline recovery proofs**. Fixed first-party same-host namespace/bootstrap and fresh private authority are prerequisites; no GitHub release/provider artifact deletions, archive pruning, generic shell/privilege escalation or live host changes. Dependency sequence: #537 qualified private machine storage registry -> Fabric #1397 host-owned namespace admission/bootstrap -> #586 live fresh readiness -> fixed protected 2/2 mirror #587 -> actual isolated no-network local-reader/bootstrap restore #588 -> only then artifact-retirement review.

Partial connector progress #590: `runtime_doctor` returned structured `warn` (0 failures, 3 warnings: continuity config, worker qualification, migration storage), while `runtime_status` and `build_identity` still returned generic transport failure; F34 mirror activation readiness returned unconfigured/storage-binding-unavailable. This is not full transport/runbook acceptance; do not restart tunnel blindly. PR #618 remains draft OPEN at `eb7e9fdc8699cd461e39176ff52f89d71669428a`; the queried validation run `37963241191` has Ruff/pytest + release artifact + demo SUCCESS and attribution `37963241193` SUCCESS, but external registry acceptance/merge remains a separate exact-head review. No production deployments, mounts, archive copy, cleanup, or credential changes in this chat.

Next safe actions: (1) reconcile PR #626 exact HEAD/CI; (2) fix failing test assumptions only in the AIfordable owning lane, not concurrently here; (3) continue source-only #590 connector diagnostic or other independent roadmap work without claiming live backup; (4) refresh canonical handover and dependencies after each material transition.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=f25c43574a47ff9696b2f6af3dcac6e3211537cd64ba9a245aeaa4034f7bef29 bytes=1230 -->
## 2026-10-10 — Mirror and restore protected pin drift guards MERGED

Source-only PR #624 head `b962dcaff11a78b2ae244fe14f59399555c41837`, attribution `38029722100` SUCCESS, validation `38029722174` SUCCESS, squash `8460283b1fe34ffd2fe4be9426682ff3d1cf6f83`. Denies MIRROR before each copy/final success if protected active/rollback pair changed.

Source-only PR #625 restacked on latest main head `ea88bb010cfc866bdf0ee8e1de7299be8c4fd8e9`, attribution `38030008919` SUCCESS, validation `38030008996` SUCCESS, squash `2e274c5b4ed9bf14842803a832689f79cbb805c9`. Denies RESTORE qualification before each disposable proof/final success if protected active/rollback pair changed. Exact-head CI includes Ruff/pytest, release artifact and clean demo.

Fabric namespace admission source #1426 and read-only authority gate source #1427 merged, but AIfordable #537 authoritative private fresh host-runtime-storage mapping and Fabric #1397 qualified live namespace/bootstrap still OPEN. No 2/2 physical second-device copy receipts, no installed reader offline recovery, no deletion authority. Keep #587 and #588 OPEN regardless source PR merge, preserve provider artifacts. No runtime host, storage, service, runner or tunnel mutation.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=e8df9f9b7fc883ac3f7c951a9297d0b368368bba23691cf7b2a8f44af4dea4a4 bytes=1404 -->
## 2026-10-10 — Protected pair drift hardening while physical backup gated

#587 accidental closure corrected: issue explicitly REOPENED. Fabric #1426 first policy-only admission MERGED, but #1397 fixed live namespace bootstrap and AIfordable #537 private fresh host/runtime/physical volume authority OPEN; no 2/2 second-volume archive receipts exist. Source-only PR #624 exact head `b962dcaff11a78b2ae244fe14f59399555c41837`, attribution `38029722100` SUCCESS, full validation `38029722174` SUCCESS; squash merged `8460283b1fe34ffd2fe4be9426682ff3d1cf6f83`. It compares the trusted active+rollback pin pair before every copy and final success, refusing a mid-copy release promotion; tests cover change after first and after both copies. No physical copy happened.

#588 restore source-only drift safeguard PR #625 at head `f3428d75dc0e84ed448e1da7efbc5a37ab84c2ac`, attribution `38029868858` SUCCESS, full validation `38029868889` Ruff/pytest+build SUCCESS, clean demo IN_PROGRESS at last observation. Protects against active+rollback change between disposable restore receipts or before final qualification. DO NOT MERGE before exact-head complete CI and reconciling base with newly merged #624. #588 stays OPEN; no real offline independent-volume reader/bootstrap proof. Preserve existing provider artifacts and protected release archives, no deletion, live mounts, service or tunnel modification.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=c9f7b5204db4abcc177b6eeae123c51d92d9c43ac105f4c4603c2dcef3468495 bytes=1380 -->
## 2026-10-10 — #587 live storage still blocked; drift safety child underway

Verified at latest GitHub read: Fabric #1426 first source-only topology admission slice MERGED, but Fabric #1397 parent remains OPEN and its #1427 private authority bridge is still only source work; AIfordable #537 authoritative host/runtime/physical volume binding OPEN. There is no evidence of two actually copied immutable releases on an independent physical volume; #587 had accidentally CLOSED and was explicitly REOPENED; #588 remains OPEN without disposable off-volume recovery proof. Preserve old provider archives, no deleting to unblock other chats.

New PR #624 `fix/587-pin-snapshot-drift-gate`, exact head `b962dcaff11a78b2ae244fe14f59399555c41837`: recheck the trusted protected active+rollback pair before each copy and before final verified result, fail closed if promotion occurs. Two synthetic regressions for mid-run and finalization drift. Attribution workflow `38029722100` and validation `38029722174` started; pytest still running at last check. DO NOT merge without full exact-head green. No live storage, mounts, privilege, service, runner or tunnel touched. Next required real admission: #537 -> #1397 -> #586 live full readiness -> first-party exact pair mirroring 2/2 -> #588 isolated offline reader/bootstrap restore with cleanup; all on authorized storage-owning host.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=8748e5239f86831102028a657e2878ef2ca05f8e5ed1ddb03b07d7ed7d307ea3 bytes=802 -->
## 2026-10-10 — #623 full storage re-admission MERGED (supersedes prior WAITING_CI)

Draft #623 head `80058882e30487d251ff347c5e34af3ecbb30c40`: attribution `38029219757` SUCCESS and full validation `38029219729` SUCCESS, including Ruff/pytest, release artifact, clean demo; squash merged `d755cce23a18130189335d8ad6775f80f19d8525`. Pre-copy admission in the source-only protected mirror orchestrator now rechecks full versioned #586 readiness before EVERY copy, not just `ready=True`; regression tests cover device/mount degradation after first copy and schema drift before first. Real independent storage remains NOT connected: AIfordable #537 and Fabric #1397 open, #587 and #588 live physical acceptance open. No backup copy, archive pruning, server/tunnel/runner mutation or restore performed.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=f7bc73198a5c6c96c476e0d7270369e88906f63f984a0781b6512b347eabc35f bytes=1156 -->
## 2026-10-10 — #587 full pre-copy revalidation CI gate

2026-10-10 targeted source hardening for #587: existing merged mirror orchestrator rechecked full #586 readiness only during preflight but then merely `.get('ready')` before each copy. Draft PR #623 head `80058882e30487d251ff347c5e34af3ecbb30c40` replaces per-copy check with exact full versioned schema (mounted, distinct device, mirror root, no mutation enabled, etc.), tests device identity loss after first copy and schema downgrade before first copy. Attribution `38029219757` SUCCESS; validation `38029219729` Ruff/pytest SUCCESS and release artifact SUCCESS; clean five-minute demo job `114146556625` remains IN_PROGRESS at latest check and running-job log unavailable (provider 404). **DO NOT MERGE without exact-head full terminal CI**, do not blind rerun shared CI. AIfordable #537 and Fabric #1397 still OPEN; no real mirror/restore or private storage activation. #587/#588 remain OPEN; no deletion/prune. Next: review CI state, merge #623 only when full green, then integrate fixed first-party adapter only after authoritative physical machine-volume and archive namespace admission.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=68c916b90bb019ea85da91f55c46f7c963357bd0943347605c2f6feb4973d2f6 bytes=544 -->
## 2026-10-10 — #588 auto-closure corrected

After source-only PR #622 merged, GitHub auto-closed #588 as `completed` even though the independent second-volume recovery lifecycle has NOT happened. Reopened #588 explicitly on 2026-10-10; acceptance remains blocked by actual 2/2 physical protected-mirror receipts (#587), AIfordable #537 topology and Fabric #1397 namespace authority, and real disposable no-network reader/bootstrap preflight/apply/rollback+cleanup. Never treat source-only CI as recovery proof. Both #587 and #588 now OPEN.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=61fbcfffd14f4347da57bb15c25838a13ea2ed9af2f3b8efc0e36d4a076dd638 bytes=3122 -->
## 2026-10-10 — HIGH PRIORITY backup safety gates integrated; PHYSICAL BACKUP STILL BLOCKED

User explicitly prioritized #587 (real independently mirrored protected releases) then #588 (actual restore proof) to unblock other projects. Both issues MUST remain OPEN until on-host authoritative physical evidence. Existing #586 zero-arg read-only separate-volume readiness already merged via #610; its live status was not available in this conversation (runtime/safety connector generic internal failure). Do not mistake source tests or device-number difference for genuine independent physical disk readiness.

#587 child PR #621 exact head `832cf4ea4157cfa32797038df297fd37831cf7f1`: attribution `38026327476` SUCCESS; validation `38026327510` SUCCESS (Ruff, pytest, release build, clean demo); squash merged `823b11160f7c0b671ae6d0b250ac1f24aae2015e`. Source-only `ProtectedReleaseMirror` orchestrator: backup action+stop/retention gate, exact two trusted distinct protected SHAs, complete exact #586 readiness schema, independent-device admission, verify primary custody before each copy, fixed-adapter exact mirror receipt, verify secondary each, success only both; partial copy cannot yield success; negative tests included. No MCP mutation endpoint or concrete private adapter/pins bound; **0 verified live copies**, source-only.

#588 child PR #622 exact head `d7d2eed1d97a4637769efd717a6c7b350652e62b`: attribution `38026689570` SUCCESS; validation `38026689559` SUCCESS (Ruff/pytest, release artifact, clean demo); squash merged `b62efbda768c7cf2f56eea22ec3764f18788e94c`. Source-only `ProtectedReleaseRestoreQualification` proof gate: requires two exact protected SHA-bound secondary archive receipts, real installed local-custody reader, offline disposable bootstrap preflight/apply/rollback, cleanup receipt, transaction unchanged and no live changes; synthetic negative tests. NOT wired to actual isolated first-party import/reader/bootstrap lifecycle; **0 independent-volume restore proofs**. Do not close #588.

Owner dependencies before ANY physical action: AIfordable #537 private machine-readable primary runtime -> independent physical storage volume + freshness authority; Runner-Fabric #1397 fixed release-archive namespace admission/bootstrap distinct from F34 repository mirror namespace. Cross-project owner priority comments posted. Only then do #586 live readiness under correct managed identity, bind real trusted protected active+rollback pins, invoke first-party `control_plane_bundle_mirror.py` immutable copy semantics with full verification for both and no overwrite/delete, then #588 via `control_plane_archive_import.py`, installed `FabricUpdateManager._validated_bootstrap`, and isolated no-network preflight/apply/rollback against disposable owner-private state with cleanup+no live transaction change. No generic shell/Desktop Commander/sudo/mount bypass; zero private paths/devices/credentials in public docs; do not delete provider archives. Keep #585/#587/#588 open. No host, tunnel, runner, credential, service, rollout, deletion or production update was changed in this session.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=e2fe31c6aca044c38984aeebfa2086e20ea82ef016c4e219fa3c6975df3d4bc6 bytes=3189 -->
## 2026-10-10 — PRIORITY SHIFT: independent release custody #587/#588 ahead of other work

User prioritizes safe file preservation across project chats. #586 read-only independent-volume readiness was already merged via #610, but **no live physical-volume admission has been evidenced** through this conversation (read-only connector returned generic internal error). Fabric #1397 namespace qualification/bootstrap and private AIfordable #537 runtime-to-physical-volume authority are HARD prerequisites, and service runtime must be on qualified storage-owner host; never infer paths or devices from memory, and never reuse F34 repository mirror namespace. No generic shell/Desktop Commander/mount/sudo workaround or GitHub provider artifact deletion.

#587 source-only protected two-revision mirror orchestration PR #621 exact head `832cf4ea4157cfa32797038df297fd37831cf7f1`, attribution `38026327476` SUCCESS, full validation `38026327510` SUCCESS, squash merge `823b11160f7c0b671ae6d0b250ac1f24aae2015e`. It enforces ActionClass.BACKUP, retention/operator stop, exact two trusted distinct pinned commits, complete versioned #586 readiness, recheck readiness+primary custody before each revision, fixed first-party mirror adapter evidence and independent secondary verification. Unit tests cover copied/already/mixed, source/target failures, idempotency and denial. This is an UNBOUND gate only: no real protected pin source or mirror adapter configured, no live MCP action and zero archives copied. #587 REMAINS OPEN for private authority bindings + actual first-party Runner-Fabric separate-volume mirror and BOTH real mirror receipts.

#588 source-only restore proof gate in draft PR #622 branch `feature/588-independent-restore-proof-gate`, restacked on #621 merge/current main, latest head `d7d2eed1d97a4637769efd717a6c7b350652e62b`, CI pending exact-head. Requires both verified independent archives, real local reader, isolated no-network preflight/apply/rollback, verified disposable cleanup and unchanged live transaction per pinned revision, with receipt SHA equal to the protected pin. Tests synthetic ONLY; no actual independent volume restore or offline bootstrap performed. #588 REMAINS OPEN. Real adapter must invoke Runner-Fabric `control_plane_archive_import.stage_archive`, installed `FabricUpdateManager._validated_bootstrap` and isolated bootstrap lifecycle; cannot claim acceptance from mocked receipts.

First-party Fabric sources confirmed: `scripts/control_plane_bundle_mirror.py` enforces immutable source/target checksums, physical mount and distinct st_dev, exclusive atomic filesystem writes+fsync; `scripts/control_plane_archive_import.py` maps archive to consumer-only local bundle files; actual installed Runner-MCP parser previously accepted two primary-custody fixtures but does NOT prove independent-volume recovery. Fabric #1397 draft #1426 and AIfordable #537 are active elsewhere; avoid duplicating their branches. Next: finish exact CI #622, integrate only source-safe gate, then wait for private topology/namespace qualified admission before fixed first-party storage mutation and real #588 proof. No deletion or offsite disaster recovery claim.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=c0f44172f51a70877dfd1db14bd2ec6a3a5dd18dccfd8000eeed5f19937cd52b bytes=2318 -->
## 2026-10-09 — Final landing: A6 doctor #518 and F36 read-only relay #412 exact green MERGED

- Existing #519 source-baseline drift PR CLOSED WITHOUT MERGE because current main already has stronger, tested source/installed drift and unavailability checks, active runtime revision evidence and sanitized `runtime_doctor` source status. Never overwrite current main with stale #519. Separate queued-to-activation TOCTOU review remains open.
- A6 sanitized diagnostic PR #518 exact head `8c9683a16dcbccece78a0d08a6722fa19dee5cf2`: attribution `37984556255` SUCCESS, full validation `37984556225` SUCCESS (Ruff/pytest, artifact, clean demo), squash merge `62c6832338370190e9b9dcee69478fa288031c61`. Adds fixed A6 state-root classification / binding count to existing `runtime_doctor` with no private values; A6 root expression was checked identical to existing restart resolver; deferred onboarding env import avoids module startup circular dependency. No live self-update, agent restart or A6 campaign. #509 live acceptance remains separate.
- Existing F36 continuity relay PR #412 was selectively restacked in place to retain already merged MCP tool/managed Runner-Fabric operation. Adds only fixed no-argument `fabric_continuity_status` over existing Agent Bus bridge, explicit loopback MCP executor dispatch and adversarial field validation. Exact head `2c5e7c0233613ac8da76b4b734f2163efb8e1e2e`: attribution `37985552722` SUCCESS, full validation `37985552667` SUCCESS (Ruff/pytest, artifact, clean demo), squash merge `7ccb65a6ad5d734614e2384a309c126c5607d47b`. Issue #410 CLOSED as SOURCE completed, not proof of deployed Agent Bus route.
- Separate dormant self-update supervisor PR #438 reviewed: `ServerActivationProofMiddleware` may consume restart marker before downstream ASGI handler returns success; potential premature activation proof. Review posted on existing PR, no merge/host mutation.
- External ChatGPT connector/tunnel return-generation identity #590 STILL OPEN and unproven. No active tunnel/service, customer production, CI runner, credentials or runtime deployment changed. Next safe task: reconcile existing #438/#618 and other owned PRs with current main; do NOT activate supervisor without successful-readiness marker regression tests; runtime A6/F36 acceptance remains separately gated.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=bc19f8ee1c294fbc033ba326507e7ffc2a865b84eca7ee1b20289c9615b576eb bytes=1906 -->
## 2026-10-09 — Continuation: source drift duplicate closed, A6 doctor landed, F36 relay CI

- Existing #519 self-update source-baseline drift PR CLOSED WITHOUT MERGE: current main already has stronger installed/source alignment, active runtime revision, sanitized `runtime_doctor` source baseline and fail-closed pre-queue checks; security tests cover aligned/drift/unavailable and private error containment. Do not resurrect outdated large-file changes. Queue-to-activation TOCTOU acceptance remains a separate review.
- Existing #518 A6 `runtime_doctor` binding-state inspection was selectively restacked in-place on current main. Fixed Ruff imports and an onboarding/server circular-import hazard by deferring env-file loader import to invocation time. Exact head `8c9683a16dcbccece78a0d08a6722fa19dee5cf2`, attribution `37984556255` SUCCESS, full validation `37984556225` SUCCESS, squash merge `62c6832338370190e9b9dcee69478fa288031c61`. No A6 agent restart, private runtime query, self-update or campaign activation. Its state-root resolver was verified identical to existing restart resolver; layout qualification beyond that remains separate.
- Existing #412 F36 read-only continuity Agent Bus bridge was selectively restacked, retaining already existing MCP continuity-status tool and Fabric wrapper on main. Branch `f36-continuity-status-bridge`, current head `2c5e7c0233613ac8da76b4b734f2163efb8e1e2e`; exact-head attribution `37985552722` and validation `37985552667` IN_PROGRESS. Fixed complete adversarial action-matrix fixture and zero-argument `bridge_tool_call` mapping following pytest failures on previous heads. No merge until full exact-head green. No production connector/tunnel/Agent Bus mutation or new privilege.
- #590 intermittent external ChatGPT connector reply return/generation remains OPEN and unqualified. No live deployment, reboot, runner mutation or secret exposure.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=ce01bdc1deefd430415625e402ebf68b54734a078d98e24f86303634d7e5846f bytes=1285 -->
## 2026-10-09 — Self-update source alignment and A6 dependency reconciliation

Existing PR #519 was CLOSED UNMERGED after explicit live-main proof that its requested source baseline protection is already implemented with stronger current `source_commit`, `source_baseline_aligned`, active runtime revision and `runtime_doctor` evidence. Main `SelfUpdateManager.start` rejects source drift and unavailability before queuing; current security tests cover aligned, drift, unavailable and nonleaking error outcomes. Prior #519 branch is stale; do not reopen or override current source. Queue-to-activation TOCTOU remains independently reviewable and not proven solved by queue-time checking alone.

Open PR #518 still adds a distinct, sanitized A6 binding diagnostic, NOT yet on main. Review identified possible unverified derivation of its state root from projects-config folder nesting; owner must prove it matches the same private canonical A6 root as restart on nondefault configurations or fail closed. No A6 prepare, agent restart or live update until exact proof. Reviewed on original PR, no duplicate branch created.

External #590 intermittent ChatGPT tunnel response route still OPEN. No live host, tunnel, credentials, CI runner, server service or customer workload touched.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=02d881dadf6da60c55d83f202e4568291cbada81e8a5da51741bd6daa4f7e3e8 bytes=2162 -->
## 2026-10-09 — Final autonomous checkpoint: #620/#526 merged, #511 superseded

- Exact-green PR #620 explicit ServiceBackend injection test: head `82a918902636376b2bc26b5a3f22475295d279b8`, attribution `37981372498` SUCCESS, Runner MCP validation `37981372754` SUCCESS, squash merged `4f7a7d8e16ac9fe23760800bed8a313c37eb8a4e`. Test-only. No Windows SCM adapter/service activation.
- Existing PR #526 bounded Fabric local-custody failures was selectively restacked on current main without losing unrelated changes; head `e44bd321c0551db68560ac99bc99e36368dc6e32`, attribution `37982010408` SUCCESS, validation `37982010409` SUCCESS, squash merged `cfd7101c9f370728d0aa0b5117d2ef0a40244700`. Known exact failure classes return bounded `blocked/reasonCode`, untrusted details are never emitted. No live Fabric staging/host/runtime mutation. #525 auto-closed and independently checked.
- PR #537 independent review noted `/proc/stat` busy CPU delta may be host-wide under Incus containers, so it cannot automatically be labelled OCR process CPU/page. Require verified VM/cgroup-process scope or treat CPU metric unknown; do not infer actual OCR speed gain. No OCR runtime change.
- PR #511 OLD disposable-target reason projection was investigated. Main already implements a STRICTER single-line prefix + allowlisted reason parser (`_bounded_failure_reason`) and returns structured `state=invalid` directly from the runner; main server generically blocks exceptions. Old #511 would reintroduce direct `str(exc)` MCP exposure and duplicate already merged functionality. Despite experimental branch-only hardening commits, PR #511 was CLOSED UNMERGED as SUPERSEDED after verified current-main comparison; do not resurrect/rebase or duplicate it. No main/deployed mutation from #511.
- External ChatGPT tunnel response-return issue #590 remains OPEN and unproven; current tunnel untouched. Next safe work: reconcile other stale PRs to main without overwriting stronger existing features; document first failing edge when qualified private response-delivery/dispatcher counters are available. No Desktop Commander, reboot, credentials, release or runner activation.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=14a3cfc26804e793f8c3d34dd4beaac5ac74c559cfcdb5b60660247550c74f9a bytes=1456 -->
## 2026-10-09 — Latest continuation: #620 and #526 exact green MERGED

PR #620 test-only explicit service backend injection, exact head `82a918902636376b2bc26b5a3f22475295d279b8`: attribution `37981372498` SUCCESS, full validation `37981372754` SUCCESS, squash merge `4f7a7d8e16ac9fe23760800bed8a313c37eb8a4e`. Tests injected backend remains selected on Linux, Windows, unknown host families. No SCM implementation or live runtime mutation.

Existing Fabric custody PR #526 requalified in-place by selective source patch onto current main (four files, current content preserved), exact head `e44bd321c0551db68560ac99bc99e36368dc6e32`: attribution `37982010408` SUCCESS, full validation `37982010409` SUCCESS (Ruff/pytest, artifact, clean demo), squash merge `cfd7101c9f370728d0aa0b5117d2ef0a40244700`. Known allowlisted local-custody `FabricUpdateError` values return bounded `blocked/reasonCode`, unknown categories generic. This is a source-only diagnostic improvement; no live Fabric staging, server update or credentials changed. #525 may be auto-closed by merge; verify before manual state change.

Independent review on existing Bewind OCR PR #537 notes CPU time from `/proc/stat` may include host-wide load under Incus containers and must not be interpreted as OCR-only CPU/page without VM/cgroup qualification. No OCR job performed. External connector response path #590 remains unproven. No Desktop Commander, no production host/tunnel change.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=678b8de97d4fa8c3905921af46677010e6643b993d7d4762e30bf7d0fa436ca7 bytes=1354 -->
## 2026-10-09 — Autonomous continuation: Windows adapter-injection test merged; Fabric custody #526 requalified

Test-only #620 (explicit injected ServiceBackend preserved across detected Linux/Windows/unsupported families) exact head `82a918902636376b2bc26b5a3f22475295d279b8`, commit attribution `37981372498` SUCCESS, full validation `37981372754` SUCCESS, squash merge `4f7a7d8e16ac9fe23760800bed8a313c37eb8a4e`. No production mutation, Windows SCM implementation, service action or runtime deployment.

Existing PR #526 `fix/525-local-custody-reasons` was selectively restacked in-place against that exact main without replacing unrelated current content, preserving its bounded allowlist and JSON/HTTP tests across four changed files. Latest exact head `e44bd321c0551db68560ac99bc99e36368dc6e32`; attribution `37982010408` SUCCESS, validation `37982010409` Ruff/pytest SUCCESS, built artifact and clean demo pending at last check. State WAITING_CI; do not merge before full terminal exact-head green. Purpose: return only allowlisted semantic Fabric local-custody failure reasons; never leak raw exception/path/secret. Does not authorize live Fabric staging/restart or change deployed runtime.

Separate #590 intermittent external connector response-return path remains unqualified; no tunnel action. Other owned open branches remain untouched.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=a92447f81dd30a08046c7b62882f858b02e0a5d08de8f5d807e5c8f1314e1e28 bytes=1168 -->
## 2026-10-09 — Follow-up #489 explicit backend selection regression (WAITING_CI)

Existing source #490/#619 are already merged and preserve Linux behavior while refusing automatic systemd backend selection on Windows. Fresh tiny test-only PR #620 `test/489-explicit-backend-platform-qualification`, head `82a918902636376b2bc26b5a3f22475295d279b8`, ensures an explicitly injected `ServiceBackend` is not replaced by automatic systemd selection regardless of detected Linux, Windows or unsupported family. Exact-head attribution `37981372498` SUCCESS, validation `37981372754` Ruff/pytest SUCCESS, release/demo IN_PROGRESS as of the last observation. No production code or runtime changes in #620. Do not merge until both full validation and attribution are terminal green; broad Windows SCM adapter remains unimplemented (#489).

PR #526 read-only review: its bounded Fabric custody reason-code allowlist changes shared server/fabric files and is stale/nonmergeable against current main. Do not restack by blindly overwriting large shared files; reconcile owner and changes before progressing. The live tunnel return-path issue #590 is still separate and unproven.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=cbd7d4f8a24145745121fc23da934798067101b77f83cc99d2561db554dbd8e9 bytes=1403 -->
## 2026-10-09 — #619 exact-head GREEN and MERGED (supersedes WAITING_CI)

New bounded source-only PR #619 (`fix/windows-service-backend-admission-20261009`) exact head `b426692798092edf263d0182a205ae7ba9a6dc2b`, attribution run `37975695602` SUCCESS, full validation run `37975695551` SUCCESS (Ruff/pytest, built release artifact, clean demo), squash merge `bac86a97f1493ff943ef5f3d01228814e3ed61c0`. `ServiceManager._backend()` refuses default Linux SystemdUserBackend on Windows/unsupported host before instantiation; existing Linux and explicitly injected backends unchanged. Three regression cases passed. This does NOT implement Windows SCM, change actual Windows startup, grant remote authority, or activate any server. Broader #489 remains open for least-privilege SCM adapter and isolated Windows CI.

This session's other exact-green source merges: Faster shadow #460 `6a9ed29197ee7b58c8c6a672c313dfc4edccc160`, first platform contract #490 `816c7e5abd5ddbf91d0e580e6a7102bb0308faf0`. All are GitHub source changes only; no runtime/self-update/tunnel, CI enrollment, credentials, production/worker mutation. #590 remains OPEN, external response return route unqualified. Prior temporary WAITING_CI paragraphs below are superseded. Safe next independent work is review/reconcile existing owned open PRs (#526, #519, #518 etc.), not duplicate or merge without fresh head and ownership checks.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=b99706929fe4eb25027816c1ffd741e3e13848677217f1875659d4454efbdedd bytes=1923 -->
## 2026-10-09 — Windows host admission and Faster-13 integration checkpoint

Existing Faster-13 PR #460 head `26580dbead954e19e1732db0770ca66a51841eaa`: exact attribution `37974721744` SUCCESS and full validation `37974721750` SUCCESS, squash merge `6a9ed29197ee7b58c8c6a672c313dfc4edccc160`. Shadow-only memfd/eventfd includes bounded response wait, fail-closed worker timeout cleanup, and positive/negative tests. No live runtime change or OCR speedup claim. Broader #383 remains open.

Existing #490 host family recognition PR head `a82f7d90bd8eb400aed329a0e9b414d6ff0f7771`: attribution `37975249864` SUCCESS and validation `37975249793` SUCCESS, squash merge `816c7e5abd5ddbf91d0e580e6a7102bb0308faf0`. Explicit `serviceAdapterImplemented` distinguishes Windows recognized family (true) from unimplemented Windows SCM backend (false), preserving Linux source behavior. First CI failure (Windows constructor missing field) corrected; full rerun green.

New bounded source-only child #619 branch `fix/windows-service-backend-admission-20261009`, head `b426692798092edf263d0182a205ae7ba9a6dc2b`, adds fail-closed default backend selection: Windows/unsupported host must not instantiate Linux SystemdUserBackend; injected test backend and Linux path unchanged. Attribution run `37975695602` SUCCESS, full validation `37975695551` IN_PROGRESS at last check. State WAITING_CI; do not merge before exact-head full green. This does not implement Windows SCM or authorize Windows service operations. Issue #489 remains open for later real Windows backend CI/qualification. No live servers, tunnels, credentials or workers changed.

#590 external connector return-path intermittence remains unqualified. Do not infer a live fix from server-side source tests or tunnel readiness alone. Existing #519 separate self-update source baseline PR received review warning about queue-time vs activation-time TOCTOU; no code mutation.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=afb31f7ddef0cc0c2a700ecc9fcbd3354f60b8d1ded9a66f1697f118ceba9096 bytes=1495 -->
## 2026-10-09 — Faster-13 #460 merged; Windows source contract #490 pending exact CI

#460 existing shadow memfd/eventfd benchmark: head `26580dbead954e19e1732db0770ca66a51841eaa`, attribution `37974721744` SUCCESS, full Runner MCP validation `37974721750` SUCCESS, squash `6a9ed29197ee7b58c8c6a672c313dfc4edccc160`. Fixed a potential infinite `eventfd_read` wait via bounded select and guaranteed worker cleanup; added positive and timeout tests. Entirely synthetic: no live transport switch, host workload or OCR speed claim. #383 overall remains open.

#490 existing branch `feature/489-host-platform-contract` source-only Linux/Windows contract was reviewed and restacked on live main. Added explicit `serviceAdapterImplemented` flag (Linux true, Windows false, unsupported false) so Windows recognition cannot imply working SCM adapter; no production behavior changed. First new CI run `37975043315` Ruff GREEN but pytest found missing Windows constructor field (2 failures, 2539 pass); fixed in new head `a82f7d90bd8eb400aed329a0e9b414d6ff0f7771`. Validation `37975249793` IN_PROGRESS at last check; DO NOT MERGE until terminal exact-head success. #489 source-only next adapter sequence remains controlled; no Windows service activation or local host mutation.

#590 external connector response association still unqualified; prior local reply-ID gate #613 was merged. No changes to working tunnel, runner enrollment, or credentials. Source freshness #599 previously merged and closed.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=52d6780deb079bd26442d4e8ea96dfe796799ff59e97ca460cec26e69aa96b9f bytes=834 -->
## 2026-10-09 — ARCHITECTURE DECISION: ONE FABRIC CONTROL PLANE (operator accepted)
Canonical local copy: [ADR-2026-10-09-ONE-FABRIC-CONTROL-PLANE](../docs/architecture/ADR-2026-10-09-ONE-FABRIC-CONTROL-PLANE.md). **Runner Fabric alone** owns worker admission/registration/scheduling, capability/evidence, lifecycle intent, leases/fencing, recovery, audit and Cockpit control. Runner-MCP/Agent Bus provides bounded communications and host-local execution only; AIfordable Claude worker runs under dedicated coder identity with fixed actuator; EnerCue consumes qualified Fabric work units. No second control plane, no generic cross-user shell/sudo, no live activation from this decision. Cross-repo coordination: Fabric #1172/#240; runner-mcp #381/#590; AIfordable #370; EnerCue #88/#89 (dispatch BLOCKED pending end-to-end READY).


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=d34c0c756cd0a151803799360753a616c9d3f41787c17fd6d4199fbef2edf575 bytes=1153 -->
## 2026-10-09 — Final landing: #456 fully GREEN and MERGED

Supersedes earlier #456 WAITING_CI: PR #456 exact head `c2ff700ed4e87cd0a6dd400975a5c47c4016c2a8`, attribution `37962833940` SUCCESS, validation `37962833262` SUCCESS (Ruff/pytest, release artifact, clean demo), squash merge `fc034b094c633b51889e2a13cc86727e2b1941fe`. Together with exact-green merges #465 `365a7a1f32f82e01da75004b800ed2948516fa9e`, #467 `4bba36e877d96246c93eb8064d6bf0d4af72de05` and #613 `ae2eac3f4e38574d4405460e14f7b8cad122e4d4`, all four code PRs are integrated; no live server, CI selector, tunnel, credential or production transport mutation. New next-safe CI-aware action in following session: reconcile existing stacked PR #460 against merged #456 and newest main (do NOT duplicate PR), inspect CI and rebase only using exact branch name. #458 is a temporary hosted benchmark lab and explicitly DO NOT MERGE. #590 external connector response delivery still OPEN despite local JSON-RPC ID guard; remote health dispatcher/response-delivery snapshots remain unproven. #599 source-level auth freshness is closed. No OCR throughput claims from synthetic measurements.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=253f6d859ae923691c9f5296bf1088c6b6feb076b12ac3e0139fc38973b30a4e bytes=1159 -->
## 2026-10-09 — Faster-13 shadow merges #467 and #465; #456 awaiting clean demo

Exact-head attribution and full validation SUCCESS: existing PR #467 Unix-envelope E2E head `f918a91c9824f747c1a3ad429cf28d9f8960dc91`, attribution `37962618491`, validation `37962618480`, squash merge `4bba36e877d96246c93eb8064d6bf0d4af72de05`; existing PR #465 compact-envelope head `9d1344beaef929acc9bac236a6c8d692dd48b988`, attribution `37962706609`, validation `37962706712`, squash merge `365a7a1f32f82e01da75004b800ed2948516fa9e`. #456 same-Linux-host Unix IPC head `c2ff700ed4e87cd0a6dd400975a5c47c4016c2a8`, attribution `37962833940` SUCCESS, validation `37962833262`: Ruff/pytest and built artifact SUCCESS, clean demo IN_PROGRESS at last check, state `WAITING_CI`. #460 is STACKED on #456 and must not merge first. #458 hosted synthetic lab DO NOT MERGE. These are measurements only: no actual OCR speedup, live worker load, runtime transport change, service or tunnel mutation. Prior #467 GraphQL diagnostic retracted: incorrect branch name caused failure; exact branch solved it. #590 external connector still OPEN despite #613 local bridge reply-ID hardening.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=050472fcce6c98965548faae1e1e14e678471eff2bd74c9933b71d1a9fb3390c bytes=1513 -->
## 2026-10-09 — Faster-13 restored existing PRs (CI pending)

After exact-green merge #613 (`ae2eac3f4e38574d4405460e14f7b8cad122e4d4`) and source-level #599 closure, existing measurement PRs were reconciled instead of duplicated:
- #467 original head branch `perf/faster13-unix-envelope-e2e`, expected old head `78fa2f7832edcb85c6ec18d079900e62b8a836a5` -> restack head `f918a91c9824f747c1a3ad429cf28d9f8960dc91`; attribution `37962618491` SUCCESS, full validation `37962618480` IN_PROGRESS. Earlier GraphQL ref errors were caused by a **wrong guessed branch name**, not proven GitHub outage; correct original comment via later #467 reply. No duplicate PR.
- #465 original branch `perf/faster13-envelope-shadow` -> head `9d1344beaef929acc9bac236a6c8d692dd48b988`; attribution `37962706609` SUCCESS, validation `37962706712` IN_PROGRESS.
- #456 existing stacked PR (base old #514 feature branch) corrected to base `main` while retaining only the new Unix IPC benchmark file; exact branch `perf/faster13-unix-ipc-shadow` new head `c2ff700ed4e87cd0a6dd400975a5c47c4016c2a8`; attribution `37962833940` SUCCESS (superseding cancelled older attribution attempts), validation `37962833262` IN_PROGRESS.
All are synthetic shadow-only, no live runner, OCR, tunnel, port, service or transport switching. DO NOT merge before full latest-head green. #460 stays stacked on #456 and must not be merged ahead of it. Temporary hosted measurement PR #458 explicitly says DO NOT MERGE. Status: `WAITING_CI` for #467/#465/#456.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=9f14dc9ca85c6a84e99af163366ee021419f0cc86026fd8f94b564dae19e26d0 bytes=1003 -->
## 2026-10-09 — #613 exact-green MERGED; supersedes WAITING_CI below

PR #613 response-ID guard exact head `6b5dc2c2c646aba0fdc45a0ae9a08a6af83a8f97`, attribution `37962077429` SUCCESS, validation `37962077446` SUCCESS (Ruff/pytest, release, clean demo), squash merged `ae2eac3f4e38574d4405460e14f7b8cad122e4d4`. Nine tests include JSON and SSE normal/mismatched ID; missing/type-confused IDs fail closed. First Ruff and synthetic SSE fixture failures were investigated and fixed (not service faults). No live tunnel or runtime deployment. #590 remains OPEN: external ChatGPT connector responses intermittently generic internal error and actual tunnel delivery correlation unproven. Official upstream `openai/tunnel-client/docs/health.md` confirms local-only dispatcher vs response-delivery counters; see issue #590 and `docs/diagnostics/CONNECTOR_READONLY_TRIAGE.md`. #599 previously merged/closed; do not repeat. Existing #467 ref move was blocked by GitHub GraphQL; reconcile before continuation.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=041aa98757a8dd9881010a55fe1c0aeb75d4dfc76d1cb9be9763a09b85391cbe bytes=1926 -->
## 2026-10-09 — Current continuation: #599 closed; #613 source hardening awaiting CI

GitHub truth supersedes earlier handoff: #599 was already merged via PR #609 `ee29a791bb8dab96275ae3efc9987c6548a57bdd`; exact-head full validation `37957581774` SUCCESS, attribution `37958136637` SUCCESS. Current source enforces RFC3339 freshness (90-second max age, 5-second future skew; documented 30-second poll + 5-second guard). Issue #599 has now been closed as source COMPLETE. This does NOT prove live external tunnel routing; #590 remains open.

#590 internal LocalMCPClient gap discovered: requests had JSON-RPC ids but _post did not enforce reply id. Draft PR #613 branch `fix/590-local-mcp-jsonrpc-response-id-20261009` adds exact numeric reply matching, rejecting missing/mismatched/type-confused IDs, including SSE fixture regression tests. Last recorded head `6b5dc2c2c646aba0fdc45a0ae9a08a6af83a8f97`; attribution `37962077429` SUCCESS, full validation `37962077446` IN_PROGRESS; first attempts fixed Ruff and incorrect synthetic SSE line separators. State `WAITING_CI`; DO NOT merge before exact-head full green. This is LOCAL bridge hardening, not external client/tunnel proof. No deployed bridge/host/tunnel/credential modification.

Existing #467 shadow benchmark in-place restack blocked by two guarded GitHub update_ref GraphQL errors. Candidate detached Git commit `057de0267542ae5296d7c2e66891d6d0ff75d47e`; original PR #467 head remained `78fa2f7832edcb85c6ec18d079900e62b8a836a5`. No duplicate branch, rerun or merge. Temporary lab PR #458 explicitly DO NOT MERGE. #490 Windows contract reviewed: recognized host family should not be mistaken for operational Windows adapter readiness; note posted on original PR. No live environment changes. Next safe actions: await #613 exact-head CI, repair proof if needed, merge when fully green, update #590 and handover; then only resume safe independent roadmap work.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=0e0b42c67f2bba161d350ed2f3704bce33f3502eaaa15dcd60c47aa7cae420fb bytes=1080 -->
## 2026-10-09 — Next autonomous session: existing Faster-13 PR reconciliation

Latest GitHub open-PR review: #514 was already merged and removed from open set; temporary benchmark runner PR #458 explicitly states DO NOT MERGE. Existing #467 Unix-envelope E2E benchmark contains a single shadow script, not a runtime transport change. A clean tree/commit candidate `057de0267542ae5296d7c2e66891d6d0ff75d47e` was created against observed main `f9ac09a52b11f55c5b0ee9612b7dc63130d55db6`, but guarded update_ref failed twice with GitHub GraphQL internal errors. Original PR #467 head remains `78fa2f7832edcb85c6ec18d079900e62b8a836a5`; **NOT UPDATED, NOT MERGED, NO NEW CI**. Issue comment on #467 records blocking evidence. Do not blindly repeat branch rewrite or create duplicate PR; reconcile platform health and fresh main/head before any future change. #460 remains stacked on #456; cannot bypass dependency. #599 remains open pending poll producer cadence; no guessed TTL. #590 remains open for live client/tunnel response correlation. No live runner/tunnel/product changes.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=b1a92a885589cabaa064542e059c152a220a24f0afeaaf2f5d9279dc171d0c95 bytes=3148 -->
## 2026-10-09 — Multi-lane exact-green landing: CI runner, tunnel freshness, release archive

Canonical handoff: `MASTER_AI_ENGINEERING_SESSION_HANDOFF_PROTOCOL.md` v1.2 in the Library. This entry supersedes earlier `WAITING_CI`/open-source-PR statuses for the items below. Main verified after latest merge: `3077381bc5d82856e6f815033dc19e833cb227bb`.

- #388 bounded runner registration CLI: exact head `ffc7f6961cacacb017047bb4d3eeb30ea190fb4c`; attribution #37955004451 SUCCESS, validation #37955004467 SUCCESS (Ruff/pytest, demo, release artifact), squash merged `13a60429cacb3f8561c1342c092dca62fb34b4d9`. Admin token separate and unequal to mailbox token, operator checklist. This is SOURCE capability only; no local registration, no host/credential mutation.
- #387 isolated qualification workflow: exact head `cd16081fd1e96d1e1c5192b44e24a842573b0921`; attribution #37956932210 SUCCESS, validation #37956932189 SUCCESS, squash merged `08bd1f9683d57df6d25ae68f66f21afc73b7eb0b`. Manual main-only dispatch; removes persisted wheelhouse/tool cache reuse, fresh no-cache dependency install and per-run SHA-verified publisher. Not an actual self-hosted job qualification.
- #609 (issue #599) bounded tunnel control-plane authentication freshness: head `04d0f493db9ba0ea00c4aa10e403e3823785e30b`, attribution #37957581720 SUCCESS and full validation #37957581774 SUCCESS (Ruff, 2470 pytest cases, registry, artifact, demo), merged `ee29a791bb8dab96275ae3efc9987c6548a57bdd`. RFC3339 `last_success` age <=90s, future skew <=5s with injected clock, conservative default based on official tunnel-client 30s long poll and 5s guard; customized longer polling/backpressure may yield unproven, NOT a diagnosis of outage. Issue #599 closed; external #590 remains unresolved.
- #610 (issue #586) previously parked immutable release-archive independent-volume read-only readiness: head `28cd7f638225c7743c9b8843d6816e185f02b298`, attribution #37958021693 and #37958297809 SUCCESS, validation #37958021764 SUCCESS (full Python/MCP integration, artifact, demo), merged `3077381bc5d82856e6f815033dc19e833cb227bb`. Issue #586 closed for SOURCE. No archive mirror/restore/copy/mount/delete/volume config occurred.

**Still blocked on live authority/evidence:** #584 disposable runner admission (do not migrate public free hosted PR checks to production/staging runner); #590 external ChatGPT connector invocation / tunnel return path; #585/#587/#588 real physical second-copy and restore (AIfordable #537 storage topology and Runner-Fabric #1397 fixed private archive namespace remain OPEN). `st_dev` mismatch proves distinct filesystem devices only, NOT a physically independent disk by itself. No production deploy, role/permission broadening, paid CI minute purchase, host changes or backup deletion.

Next safe work: qualified operator-only read-only runtime/volume evidence to locate the first failing edge, then actual separate-volume operator admission before any mirror, always preserving protected active + rollback archive custody. New code PRs must derive from current main and avoid duplicating other agents' Faster-13, #590 or Fabric ownership.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=72106b9e23797588af4ed32894eee3e99094acb8036dd1d9b5c1594b03cd46c8 bytes=866 -->
## 2026-10-09 — Faster-13 #514 exact-green MERGED (supersedes WAITING_CI above)

PR #514 existing branch `perf/faster13-local-mcp-benchmark` exact head `1f329ff57e1ef5b8262f813b4a72100aa410820a`: attribution run `37957744577` SUCCESS, full validation `37957744262` SUCCESS (Ruff/pytest, build artifact, clean demo), squash merged `46f9a8b86dc00586cfa24a2368e146f234345d2f`. Includes synthetic bounded loopback MCP benchmark + seven CLI fail-closed checks. #383 stays OPEN for later measurements and polling/event path; synthetic benchmark does not demonstrate OCR throughput or authorize production transport migration. No live benchmark/worker/server/tunnel deployment. PR #607 and #608 already merged as below; #590 external response return path and #599 poll freshness remain open. State COMPLETE #514 code merge; no further immediate dependency-safe rollout.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=58677b030d4078bbd171e346a67af7cc5c03400659d808bac6b292a14d0c1df5 bytes=1059 -->
## 2026-10-09 — Faster-13 #514 existing-PR restack and CI checkpoint

Existing Faster-13 benchmark PR #514 was not duplicated; its original single-file benchmark was preserved and restacked onto current main via a Git object tree with an exact expected-head lease. Extra negative CLI input tests were added. First test head `080417e41941c07378265a0b93db70ebe774304d` failed **Ruff-only** import-block spacing in run `37957558080` (not an infrastructure or benchmark logic error). Corrected current head `1f329ff57e1ef5b8262f813b4a72100aa410820a`; attribution `37957744577` SUCCESS; validation `37957744262` IN_PROGRESS at last check. State `WAITING_CI`, no merge until exact-head full success. Historic synthetic benchmark results do not prove real OCR throughput. No live runner/tunnel/credential/server action. Existing #383 is tracking. Next action: inspect exact-head validation, repair any actual code failure; merge only after terminal success; then update issue/roadmap. Keep #590 external tunnel lineage unqualified and #599 freshness independent.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=43659115f90ddb48a101bab41c4e1873118a360dbf4040fd665feca0af9bcfef bytes=1350 -->
## 2026-10-09 — Connector response tracing qualification merged

Canonical Library master v1.2 re-read and followed. Live GitHub: PR #608 head `43176d1894250dd7dc7ac71c1754df038d633984`, attribution run `37956025846` SUCCESS, full Runner MCP validation run `37956026036` SUCCESS (Ruff/pytest, release, clean demo), squash merge `e0250205ee33cd39f5ffc501ff8fa86861679d30`. Tests cover existing HTTP RequestIdMiddleware 8-way concurrency, per-response IDs, parent span isolation and malformed inbound trace. Local endpoint test only; **does not prove remote tunnel response-route lineage**. Sanitized operational documentation PR #607 was fully green and merged `6dc5160c93815b223214302ffb50cebbb304e49d`, superseding closed unmerged #603. #590 stays OPEN pending authorized live first-failing-edge correlation. Operator observed tunnel active/enabled, local ready 200, no restarts; reboot not tested. No production/tunnel/worker/credential changes. Issue #388 now CLOSED (prior handoff showed OPEN); do not duplicate enrollment work. #599 remains OPEN: freshness of control-plane poll last_success; actual poll cadence must be sourced before picking threshold. Next safe action: reconcile #599 writer timing/spec and build deterministic clock-bounded guard; keep live tunnel unchanged. State: COMPLETE for #608/#607, BLOCKED external lineage #590.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=343f91f19ac855f0277430ba4b20848bfd5cf8bc708c9f3e128ef0272153e41c bytes=2875 -->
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


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=de0a9a957bd3a885632e2ca83a8cf6e6ab16b73fd19b964981ce28b3513cd61a bytes=3133 -->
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



<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=ae9be3b9b01e6c78fb7d98ef783b26f59b419308bb9c8700fc019d02ce8d0096 bytes=3826 -->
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


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=363c75e85e378df0805929d43cbfaf86951b4fbbca08ec66e98f10cb53c66c66 bytes=2545 -->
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



<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=24905d224d5164ebb58f650140eaaec0307f0cfbcf54bc97fc6c6c0b2627892c bytes=3692 -->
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



<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=529e126d10e15ff76261930e94afdf24a8e55f8f144a10b90bbf59de7c75c6c1 bytes=3437 -->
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



<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=9cc7c336ff463f32a6b805acc1e57c2f533d9bf8a2fcb098961c7029887aedab bytes=3344 -->
## 2026-10-09 — Runner-MCP scope-correct continuation (CI admission / connector / Faster)

This session belongs exclusively to Runner-MCP; the Runner-Fabric active implementation lane remains owned by its other project chat. Read GitHub current state before edits; no production or shared infrastructure mutation has been performed.

**#584 self-hosted CI migration:** still BLOCKED on proof of a dedicated disposable isolated runner, not missing policy text. Existing docs-only draft PR #589 owns admission and selector-change plan; separate pre-existing #387 and #388 own qualification/enrollment CLI. Do not duplicate any of them or retarget untrusted PR jobs to privileged/shared runners.

**Completed in this session:** PR #591 (branch `fix/590-ci-handoff-reap-bounds`) exact head `e365787148f456ed49eb7cf4d3859d56ae4f07df` passed attribution run 37922815224 and validation run 37922815197, then squash-merged `ea519720454b54c326ebadc2fed51e8b384fe18f`. It caps private CI registration-secret handoff root scanning to 4097 candidate entries; if >4096, refuse with NO deletion, protecting against unbounded `list(root.iterdir())` memory cost. Exact-bound and over-bound tests are present. This does NOT enroll or qualify any runner. Failure record RMCP-CI-0001 linked in component 09.

**Actual connector blocker #590:** `runtime_status`, `runtime_doctor`, `list_projects`, `worker_status` all fail in this ChatGPT session with generic `The tool failed internally.` No structured payload is available, so actual runtime/worker/isolation health cannot be determined. The first failing network/catalogue/application edge has NOT been established; do not restart servers or replay arbitrary shell actions. Failure RMCP-MCP-0005 logged under component 14. Next owner-safe diagnostics: fresh client/catalogue + bounded connector/session check, then private read-only transport/health proof, then single runtime status/doctor verification.

**Faster/OCR optimization:** core OCR qualification has already been completed; only acceleration/measurement remains interesting. Existing Runner-MCP PRs #514 baseline (green last known exact head), #458 hosted shadow lab, #467 Unix envelope E2E, #537 measurement hardening are OPEN/owned and must not be duplicated/merged blindly. Read-only evidence from hosted CI #458 run 37522524389 job 112471504336: urllib loopback p50 0.7799 ms, persistent HTTP p50 40.9038 ms (worse in this setup); Unix-envelope synthetic p50 52.288 µs versus reference 132.698 µs, stated 2.538x p50 speedup. These are TRANSPORT synthetic measurements, not OCR runtime performance. Note added to #514. Next performance step: isolate staging/transfer/worker startup/OCR/page/post-process costs before optimizing transport; no real OCR work rerun without need.

Updated main docs: component 09 ROADMAP/FAILURES, component 14 FAILURES, this handover; issue #584 has an independent progress note; #590 is the generic connector error tracker. Do not publish private host paths, addresses, credentials, tunnel configuration or keys in public repo.

Next safe work: review #590 authorized connector diagnostics and #584 runner-admission evidence when tools recover; investigate other unrelated CI admission fail-safe bugs only in new bounded children after checking active projects. Preserve exact-head validation before merging.



<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=ef4327f95393604a2cb842c3b4087bb1d23607a4148fa8b0b0772b4b6ef13482 bytes=908 -->
## 2026-10-08 — Diagnostic-topology handoff

Runner-MCP #569 is a docs-only cross-project diagnostic rollout. Use `docs/diagnostics/README.md` + `component_registry.yml` for troubleshooting after this change lands. The structure deliberately does not alter or claim completion of active Fleet A6, Bewind OCR, update, qualification or runtime work.

The four migrated reusable failure classes are:
- RMCP-F-0001: local queue idle does not prove end-to-end idle;
- RMCP-F-0002: healthy Fabric agent process does not prove peer tools/private qualification binding;
- RMCP-F-0003: source authorization/reachability is independent of runtime health;
- RMCP-F-0004: live server capability does not imply an already-open client refreshed its tool catalogue.

Future fixes should register the earliest failing lineage edge and link the regression test rather than adding another ad-hoc handover-only explanation.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=1dd1a618bc3bc9f6f10e261ac9e2705326f66635583e4f87ae854777a8801cec bytes=3098 -->
## 2026-10-08 — Bewind OCR qualification staging + execution live; client schema refresh next

Runner-MCP #529 / PR #532 merged as `7f53f92a721dbc6ab9493030bb264e0bab50a277`: fixed zero-argument content-addressed staging for the canonical Bewind German OCR sentinel. Runner-MCP #528 / PR #533 merged as `b6a50eedad8b7448f73e3d13dc9c8be08c1a0668`: fixed zero-argument one-shot Bewind OCR qualification execution using the canonical `pre1997-ocrmypdf-sidecar-0.2.0` contract with exact `nld+fra+deu`, bounded hash/timing/load/failure evidence, final disposable-target destruction and staged-input cleanup. Both keep normal activation false and do not touch active Bewind v3.

Exact-head #528 validation is fully green: attribution, compile, Ruff, pytest, MCP Registry metadata, whitespace, built release artifact and clean demo. Initial CI had only five Ruff authoring diagnostics (three SIM102 cleanup conditions and two overly broad test exception catches); these were corrected on the same branch and are not treated as a reusable operational Failure Museum class.

Live Runner-MCP self-update job `5e8b7494552a436792f3f44ca236399d` completed successfully to exact `b6a50eedad8b7448f73e3d13dc9c8be08c1a0668`. Runtime status then proved installed/source/active runtime revisions all exactly aligned with no restart or install-recovery pending.

Immediately after update, the Fabric loopback bridge was unavailable. The fixed zero-argument `fabric_worker_qualification_policy_configure` restored the trusted Bewind worker policy (generation 1, policy valid, source target ready, normal activation false), after which bounded `fabric_agent_restart` returned restarted/pid_changed/healthy. Final live proof:
- Fabric bridge preflight: ready;
- Fabric source revision: `3bd24f96844341e418618ea44adcbd625cc7bb60`;
- worker: `aifordable-lab`;
- capability: `bewind-ocr-qualification-v1`;
- generation: 1;
- capabilityAllowed/policyValid/activationReady: true;
- normalActivationEnabled: false;
- Runner-MCP doctor: 0 failed checks.

Current blocker is client schema only: this already-open ChatGPT runner-mcp-control tool catalog was loaded before #528/#529 became live, so `bewind_ocr_qualification_stage` and `bewind_ocr_qualification_run` are not callable in this session. Do not use shell/Desktop Commander as a bypass.

Next exact action in a fresh first-party client/chat after connector tool refresh:
1. confirm both new zero-argument tools are visible;
2. call `bewind_ocr_qualification_stage` exactly once;
3. require ready state, canonical source id `2026/02/03_1.pdf`, content hash/size evidence, singleUse=true and normalActivationEnabled=false;
4. call `bewind_ocr_qualification_run` exactly once;
5. require `state=qualified`, exact `nld+fra+deu`, pipeline `pre1997-ocrmypdf-sidecar-0.2.0`, German sentinel verified, page/output hashes, cleanupReceipt.targetDestroyed=true, cleanupReceipt.stagedInputRemoved=true, normalActivationEnabled=false;
6. return bounded result to Runner-Fabric #1114/#1110 for canonical-route equivalence comparison before any multi-host/production activation.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=903608304caa050ae4f0cc214cd04bb5c01380b0f7715e7b6c36d58401d8d539 bytes=750 -->
## 2026-10-06 — A6 live proof candidate after provenance repair

Runner-MCP #454/#455 is merged and live. `build_identity.source_revision` now derives from the canonical private self-update state and exactly matches `runtime_status.last_installed_commit` after restart convergence.

The A6 private journal/evidence bindings are configured on `aifordable-lab`; the Fabric qualification agent is healthy. This documentation-only revision is intentionally the next candidate for the canonical live A6 proof so no unrelated runtime behavior is mixed into the campaign.

Required order remains: A6 prepare -> existing bounded self_update -> restart convergence -> fresh A3 probe -> A6 finalize. Do not update to this candidate before prepare succeeds.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=a903f834a175b48782059a0c1700e451362738ef45509aae624556bc86db9ceb bytes=725 -->
## 2026-10-06 — resume #451 Bewind-only source token

#445 is complete/live at `1d4957ff...`.

Active #451 branch: `source/451-bewind-dedicated-token`.
It introduces only fixed private env `RUNNER_MCP_BEWIND_GITHUB_TOKEN` plus an internal project-id credential selector. Bewind uses the dedicated token when present; all other known projects and mailbox remain on the global token. No MCP credential input/output exists.

After merge/live update, owner only needs to place the already-created Bewind read token into the private env. Then run `known_project_source_preflight(bewind)` -> `prepare_known_project(bewind)` -> `register_known_project(bewind)`. Do not replace the global token and do not touch active Bewind v3.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=bc650b84b636659f3445196eedde93ab0a28fcec10fb42de0990f989506b8c6e bytes=742 -->
## 2026-10-06 — resume #445 worker qualification provisioning

Active branch: `fabric/445-worker-qualification-provision-v2`, based on main `10df2c8b...`.

Implemented: strict `fabric_worker_qualification_provision`; host-owned private template; exact fingerprint/expiry/generation/Fabric-slot checks; fixed owner-only qualification config; durable runtime binding; immediate handoff to existing `fabric_disposable_target_qualify`; normal activation false; no OCR or Bewind v3 mutation.

Next: exact-head CI/merge, live Runner-MCP update, then Fabric #1130 -> #1113 -> #1114 -> #1115. Runner-MCP #451 separately owns the least-privilege Bewind-only source token needed to close Fabric #1112 without replacing the global GitHub credential.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=5fc656e506fe61bce2c4060f4caf7162c60ea643daba2535c7fc099f1d2249b1 bytes=849 -->
## 2026-10-06 — A6 live candidate after Fabric lifecycle binding fix

Runner-MCP #446/#447 is live on `0d7d281a5382d822b5cfd0fb7af263145ae51743`. The fixed qualification-agent launch and bounded restart now preserve only the exact all-or-nothing A6 private binding keys required by Runner-Fabric #1049. Live `fabric_agent_restart` after installation returned restarted/pid_changed/healthy.

Runner-Fabric is managed on exact `7ebe95ca853e45734463d3dd605474ff5e70d178`, and Runner-Fabric source plus Actions-read are healthy after least-privilege token repair.

This documentation-only revision is the next exact-main Runner-MCP candidate for the canonical A6 proof:
`prepare -> self_update -> restart convergence -> fresh A3 probe -> finalize`.

Do not count the #447 installation as A6 evidence because it occurred before this prepare boundary.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=745a46587886f9e21e6cbafe5af9690e69d9fd17a649954e4caa3d760ca691c3 bytes=1312 -->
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


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=ffeab03997ded0711ada593dd734495c76d0d869d65e06cf8201a9c3f1a695d9 bytes=816 -->
## 2026-10-06 — A6 live qualification candidate after bounded Fabric-agent recovery

Runner-MCP #427/#428 restored bounded recovery of the fixed qualification-only Runner Fabric Agent MCP after genuine process loss. Live recovery on `86708c18fe075993590caa28b32f1d73221e40ef` returned `state=restarted`, `pid_changed=true`, `healthy=true`.

The earlier A6 candidate `7493a2500411614b91fad6d298210acc74baa211` was not mutated because prepare failed before journal evidence existed. This documentation-only revision is the next exact-main candidate for the canonical A6 sequence:
`prepare -> self_update -> restart convergence -> fresh A3 probe -> finalize`.

Do not claim A6 complete or start A7 unless finalization returns qualified/off-target evidence with successful update, reconnect and probe reconstruction.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=4dd4ae931362fc028e36656cd6722b20ea4ff76529698cf71658053d2873eda7 bytes=749 -->
## 2026-10-06 — A6 live qualification candidate marker

The runner-mcp-control client schema now exposes both bounded A6 qualification proxies. A concurrent bounded self-update advanced the live runtime cleanly to `877f80423724cc197e3ccd39d0869f8a5611faec` before A6 prepare could start, so that update is not claimed as A6 evidence.

This documentation-only revision intentionally creates the next exact-main candidate without changing runtime behavior. Once merged, use that exact merge commit for the canonical A6 sequence only:
`prepare -> self_update -> restart convergence -> fresh A3 probe -> finalize`.

Do not start A7 unless finalization returns qualified/off-target evidence with successful update, reconnect and probe reconstruction.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=ed7cefd4567e73db28a9e6d6d2a7599bd4a5d3edf675a0f4b979d2b68c3429ec bytes=706 -->
## 2026-10-06 — Fleet A6 resume gate and separate #417 access issue

A6/#942 remains gated by ChatGPT client tool-schema refresh. The two bounded A6 proxy tools already exist server-side and must not be duplicated.

Separate Runner-MCP issue #417 tracks private Runner-Fabric source and Actions read access. Keep it independent from A6 qualification.

After the A6 proxy tools become visible: reconcile exact Runner-MCP main, prepare that newer exact commit, self-update to the same commit, wait for restart convergence, require a fresh post-completion A3 probe, finalize, and require qualified/off_target with succeeded update/reconnect/probe before closing Fabric #942. Start A7/#943 only afterwards.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=2aede266e4aec501fab52640d684c893c8938382f7774db04bf0c78bb80c7a7a bytes=378 -->
## 2026-10-06 — customer update safety counterpart #414

Do not start with mutation. Wait for/consume Runner Fabric #1063 contracts, then add only the smallest read-only local projection needed. Keep cohort/canary/soak/freeze policy in Fabric and customer semantics in AIfordable #401. Explicitly fail closed on insufficient RAM/storage and unknown required health evidence.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=fe00de14d122ac524200c3f66bca0eba777c123266bd36b34168a9fdeabe1e83 bytes=625 -->
## 2026-10-06 — next action: use newly live A6 proxies after connector refresh

Do not redo #411. Runner-MCP is already live on `e88e76ba...`.

After runner-mcp-control tools are refreshed in ChatGPT:
1. call `fabric_a6_update_qualification_prepare` for a newer exact Runner-MCP main commit;
2. call existing `self_update` for that same commit;
3. wait for terminal success/restart convergence;
4. require a fresh post-update A3 probe;
5. call `fabric_a6_update_qualification_finalize` with the returned correlation id and self-update job id.

If finalization is qualified, Fabric #942 may close. Only then start A7/#943.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=091a5b5e2c77b4ceb999de3be27508d340a221efd4da31e402aa55c853365fbf bytes=1699 -->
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

<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=33fd8536647ff8c1c334820ebccd109e3bbf57726a0646c836ce5c83043ea5db bytes=2180 -->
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


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=2604325dbd1530bc1802422d0058262809c3853c292d6081f5312bc970f42427 bytes=845 -->
## 2026-10-05 — resume Fleet Update after Runner-MCP #355

Main checkpoint: `98bd8ca0de5ecdb2c16b70bbe3ff620b882e432c`.

Do not redo #346, #348, #349 or #355.

Runner-MCP now provides aligned full BuildIdentity fields on every durable audit row, including request_id-bearing tool events. Unknown source revision/artifact digest/protocol/interface facts are explicit null by design.

Next cross-repo dependency is Fabric #938 request/connection identity stamping. Only add Runner-MCP code if Fabric needs a bounded fact that Runner-MCP uniquely owns:
- installed source revision/artifact digest from trustworthy active-runtime provenance;
- supported protocol range;
- interface/tool-schema digest.

Do not add paid observability/update software. Do not broaden shell/path/endpoint authority. Claude review remains UNCLAIMED and non-blocking.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=542eef59e087012c477a9b0d82e6a049e4455023f4a28b775ba2d5ef1cf38e86 bytes=927 -->
## 2026-10-05 — resume Fleet Update work with historical-failure reproduction

Fabric umbrella #924 and reviewed v2 define the sequence. Runner-MCP should begin with A1-compatible test work: reproduce an incompatible/stale control-path peer in a lab/integration test and classify where it fails. Do not start supervisor implementation until the reproduction/observability steps are understood.

Later Runner-MCP responsibilities: build identity/log stamping, trace propagation hooks, handshake/interface digest, N/N-1 compatibility CI, bounded evidence, and #341/#943 supervisor support.

Current self-update fact: baseline wheel rollback exists for install/verification failure; durable previous-release retention plus an external commit-confirmed revert timer after activation does not yet exist.

Software budget is EUR 0 until revenue. Prefer existing/free/open-source software; paid services/tools remain out of scope.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=7ea9a5b70da4ccdb3fef611d014fcd00a42c635bcc7bd24c0956fc581273bf89 bytes=691 -->
## 2026-10-04 — bounded operational snapshot proxy in validation

Issue #269 now has PR #286 on branch `ops/269-operational-snapshot-proxy`, head `d43e472bb265a7314e59bb3109bcdddbab650e18`. It adds zero-argument `fabric_operational_snapshot`, calls only Fabric's fixed `operational_snapshot` tool, validates exact `runner.fabric/operational-snapshot/v1` shape, count relationships, capacities, ages and read-only flags, and reuses bounded/private-detail validation. Runner MCP does not reconstruct relay/Fabric truth. Commit attribution is green and Runner MCP validation is still in progress. Do not merge before Runner-Fabric #876 is green/merged and #286 validation is terminal green.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=e035950b654233b3d1d097a5b2bcec1b3954b4943aaa2972bf83660565221eaa bytes=1485 -->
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


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=96033e3f0ed30c19b2ed76d28e25ef7f19c37c3eb4cd59ce8dbdd920b85bba87 bytes=1622 -->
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


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=2fdaa21be4313b801ea713fe99d3b627969ba29953a568b141a0960ca89f087d bytes=974 -->
## 2026-10-04 — first fully automatic managed Fabric update target ready

Runner Fabric #800 merged as exact target `ada2d6a691214959f88809f049c6dfa8f5db3c2a`. Its canonical control-plane bundle workflow now triggers automatically on every trusted `main` push, while keeping manual dispatch only as fallback.

Runner-MCP live code remains `cb7804bf0dbd10e9e343520aefb7b5df0f45ccc4` with self-update/restart state clear and bounded managed Fabric update code active.

Current-chat limitation:
This chat loaded the Runner-MCP connector schema before `fabric_update`, `fabric_update_status` and `fabric_update_rollback` were added, so those tools are not callable here even though the server runtime contains them.

Next:
Start a fresh first-party client session and invoke `fabric_update` for exact Fabric commit `ada2d6a691214959f88809f049c6dfa8f5db3c2a`; monitor with `fabric_update_status`. Do not use Desktop Commander/local shell merely to bypass stale client schema.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=1d67cd8d57163a5ae8b1177cf60ffe43a70ce69ead8179d57e28da4e19be37be bytes=1337 -->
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


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=0bdcf0528a510a93a441c91aef24ba4b13e03e55f68221152db858bc766abe25 bytes=2198 -->
## 2026-10-03 — First-party client path replaces routine broad remote control

Canonical code base before this slice: `1196630299387d2f254629941790ee9b9cd70dca`.

Current direction:
- the canonical `aifordable-runner` service-user Agent Bus restart/replay acceptance is complete;
- Runner Fabric #479 is closed; GitHub-denied bounded work-unit execution, durable replay/fencing and convergence evidence no longer block the Runner MCP bridge;
- Agent Bus is the primary runtime control path; GitHub mailbox/direct GitHub choreography are fallback/bootstrap paths;
- broad remote-host tooling such as Desktop Commander is break-glass only and must not be the normal development path;
- Runner MCP already exposes exactly three configured coarse Fabric tools: `fabric_run_work_unit`, `fabric_get_work_unit`, and `fabric_cancel_work_unit`; do not add another bridge or a generic remote shell.

Issue #240 / PR #241 add the missing first-party client packaging layer:
- local ChatGPT/Codex plugin packages reuse the existing Runner MCP MCP server;
- registered-app mode stores only a validated technical app identifier;
- HTTP/self-hosted mode stores only a validated MCP URL plus bearer-token environment-variable name, never the token value;
- generated packages are private by default and contain a bounded skill that directs agents to coarse Fabric work-units and treats broad host tooling as break-glass.

Remaining #110 acceptance is now narrow: prove one real first-party client invocation through
`client -> Runner MCP fabric_run_work_unit -> private Fabric MCP -> work-unit service`, then record bounded get/cancel/operator-safety evidence and the coarse-call reduction. No new execution authority is justified.

Next:
1. land #241 only after exact-head attribution and full Runner MCP validation are green;
2. connect/register the private Runner MCP MCP server in an eligible first-party ChatGPT/Codex environment without weakening local-first/private connectivity;
3. start a fresh client session so plugin tools reload, run one bounded Fabric work-unit, and reconcile #110;
4. resume #108 recovery proof on the now-qualified replacement host after the first-party control path is usable.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=bbf6a7e7a8f05f3cf08211b4f52a07346e78605f1f7dc46a63b9e9511816b874 bytes=2267 -->
## 2026-10-03 — Self-update succeeded; watcher restart activation is the only immediate Runner MCP gate

Live replacement-host facts supplied from the completed bounded self-update:
- installed runtime-code commit is `9dc9d2bfa09b25deff7a5186b9f12252c84cdd52`;
- successful self-update job: `c6602347fe0646ffa9e20a0f638a2967`;
- runtime status is operational; emergency stop inactive; install recovery clear;
- doctor reports 0 failures / 0 warnings;
- Agent Bus convergence is `clear` with 0 pending results;
- `last_installed_commit` is the exact target and `install_recovery_pending=false`;
- only restart activation remains: `restart_pending=true`, `pending_restart_count=2`;
- exact remaining markers are `github-watcher=9dc9d2bf...` and `completion-watcher=9dc9d2bf...`; server marker is already clear.

Source-supported restart path was re-verified on current main:
- long-running GitHub watcher calls `run_restart_if_requested(config_dir, "github-watcher", ...)` after each cycle;
- long-running completion watcher calls the same bounded helper for `completion-watcher` after each notification cycle;
- the helper validates the marker, removes it, and re-execs the fixed Runner MCP component; if re-exec fails it restores the exact marker instead of silently consuming it;
- therefore do not manually delete restart marker files and do not repeat the completed self-update proof.

Immediate live sequence:
1. start/resume the dedicated service-user `github-watcher run` and `completion-watcher run` paths long enough for each to reach its normal restart check;
2. verify only that `restart_pending=false` and `pending_restart_count=0`;
3. proceed directly to Runner Fabric #590 isolated Agent Bus qualification with GitHub/source-control credentials absent and fixed GitHub HTTPS probes denied;
4. prove one real worker restart, durable result replay without duplicate execution, and convergence back to clear;
5. only then qualify the separate GitHub fallback identity/pool, independent drain/disable, and persistent activation.

Current external limitation of this coordination session: the replacement host is not reachable from the available remote-management device, so no live marker mutation/restart was attempted from an untrusted or guessed path.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=50c5b95f4d32c1211e0c06a0f173f3b7303905f2fb010bb40ad3df445715b239 bytes=2092 -->
## 2026-10-02 — Live update paths proven; remaining gates narrowed

- Current reviewed Runner MCP main checkpoint: `61da54c38b150ac1c04bd4b78da47833cf72260c`.
- Runner MCP was updated on the controlled host through the existing bounded mailbox `self_update` action to exact main `61da54c…`. The job completed successfully and the installed runtime now reports 0.1.3 with install recovery clear.
- Re-submitting the exact same commit completed as a safe no-op with `restart_required=false`; this closes that live acceptance item in #108.
- The new local `autostart preflight` is available and fails closed as `runtime_smoke_failed`. Persistent autostart/Agent-Bus activation remains blocked by #198; no force/repair/reinstall loop was used.
- The remaining destructive #108 activation/package-interruption recovery drill is deliberately deferred to a stable replacement host so product recovery evidence is not mixed with the known unstable hardware/runtime substrate.
- Runner Fabric was updated through its reviewed exact-wheel side-by-side slot path to exact Fabric main `a8cb6835d33269bfb96ea3d8e40bc505f91b107b`. Live apply, explicit rollback to the prior runtime and re-apply all succeeded while `runner-fabric doctor` remained foundation OK with mutation capabilities disabled.
- The live Fabric CLI now exposes `agent-serve-qualification`, and the existing private Runner MCP Agent Bus config was migrated with the fixed loopback Agent-MCP bridge binding without exposing/replacing the relay credential.
- Fabric #545/#549 are complete. The old “live Fabric runtime too old” blocker is gone.
- #110/#125/Fabric #479 are now blocked only on a legitimate authenticated AIfordable Control Center submission of the fixed synthetic `fabric_run_work_unit`, followed by one-shot replay/fencing proof. Do not write relay queue/storage directly and do not reconstruct a control credential on the runner.
- No additional prerequisite-safe Runner-MCP code lane is justified. Continue only with bounded operator/live proof, replacement-host qualification, or optional external discovery.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=17a6776469e9f131138afc21b31a140b944227950a3ac419a3b085b34ec12cbd bytes=1661 -->
## 2026-10-02 — Live runner readiness narrowed to controlled runtime update

- Current reviewed Runner MCP main checkpoint before this coordination update: `2732308ee0d6e74ba7bc63f9df8ee287f2787eac`.
- The bounded live runner is reachable again; the previous remote-connector quota is no longer the blocker.
- Local Runner MCP status reports operational mode, emergency stop inactive and self-update install recovery clear; `doctor` reports no failures and no warnings.
- Agent Bus configuration is present, but the installed Runner MCP runtime still reports 0.1.2. The newer read-only `autostart preflight` command is therefore not yet available on that installed runtime; no autostart activation was attempted.
- The deployed Runner Fabric CLI does not yet expose merged `agent-serve-qualification` from Fabric #482/#483. Normal `agent-serve` remains RESERVED and was not started.
- Fabric's security foundation already includes terminal replay without re-execution (#403), identity rotation/revocation (#418), split-brain fencing (#420) and primary operation with fallback disabled (#445).
- The remaining #110/#125 live gate is therefore operational: update the live Runner MCP/Fabric runtimes through their existing bounded control paths, then run Fabric #479's synthetic GitHub-denied work-unit/replay/fencing drill.
- #108 likewise remains open because this chat does not expose the bounded self-update dispatch action. Do not substitute manual pip/curl/package/source mutation for that missing control-plane action.
- Secondary discovery work under #101 remains optional and external; PR #222 made this independence rule mandatory in bootstrap/docs.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=fb56a2af04ed3fbb1f7f0486b8d7a2e8f850ff348e955d53153891b9e5e8e807 bytes=1270 -->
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


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=80eec86597a80dde531d6a08937e613fc0f77616ed8a8da636a081cefc1d5d15 bytes=1107 -->
## 2026-10-02 — Fabric live-cutover dependency reconciled

- Runner Fabric was reconciled against current main after the 0.1.3 release.
- The former #256/#264 checkpoint is obsolete: coarse work-unit service/MCP, reserved loopback runtime and durable journal substrate are integrated through Fabric #258/#266/#355/#357, with Agent-Bus work-unit bridging also present.
- Fabric issue #479 now owns the remaining live bounded work-unit qualification with GitHub credentials/network denied, including exactly-once replay/restart/fencing evidence.
- Current Fabric `AgentWorkUnitService` still keeps active request/result ownership in its in-memory `_records` map and does not consume `FilesystemWorkUnitJournal`; do not infer service-level restart durability merely because the journal substrate exists.
- Fabric #486 adds concrete source-write adapters but explicitly does not activate live work-unit execution.
- Runner MCP #110 has been updated to this checkpoint. Task 58 remains blocked on the private-host qualification plus the live Fabric proof; no duplicate Runner-MCP implementation is justified.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=076452ebdf8f3b651ec9d1d9772c1266ae9f8c78ef51052cbc8fa490d29758c2 bytes=863 -->
## 2026-10-02 — Runner MCP 0.1.3 published

- Task 68 is COMPLETE.
- Protected workflow run `36962568072` ran against exact main `0aa013c279128e22fbd53be32c35bced3ae26834`.
- Final version-metadata verification, full release check, wheel/sdist build and immutable workflow artifact all passed before publication.
- PyPI publication via OIDC passed and the workflow confirmed exact version `0.1.3` became visible before continuing.
- Official MCP Registry publication passed using the pinned publisher and GitHub OIDC.
- GitHub pre-release `v0.1.3` was created with wheel and sdist assets; the tag resolves exactly to `0aa013c279128e22fbd53be32c35bced3ae26834`, matching current main at release time.
- Do not rerun publication or move `v0.1.3`. Subsequent work starts from post-release hardening/live-proof lanes (#198, #108, #110/#125) or a new bounded task.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=cbf5cb2ed08d2e0560490c33eefd4a5524f96cba7034ff6376647cede0c4aaf0 bytes=1197 -->
## 2026-10-01 — Runner MCP 0.1.3 release candidate integrated

- Current reviewed main checkpoint: `ee6ab95bec9be4d8d2f7b75854e1b2a17503da76`.
- Task 67 is COMPLETE via PR #208.
- Candidate version metadata is synchronized at `0.1.3` across `pyproject.toml`, `server.json`, `src/runner_mcp/__init__.py`, `glama.json` and the publish-workflow default.
- CHANGELOG now separates already-published 0.1.1/0.1.2 history from the current unreleased 0.1.3 delta.
- `docs/RELEASE_NOTES_0.1.3.md` records security-relevant changes, unchanged dependency contract, upgrade notes and known activation limits.
- Exact candidate head `6e5f7ddb28c8d9dfe1a1cabe5a7f1153a854c5f9`: attribution #265 green; Runner MCP validation #772 green; built release artifact green; Clean Ubuntu installer proof #5 green.
- The first clean-demo attempt hit an external `files.pythonhosted.org` pip read timeout. The failed job was rerun on the exact same candidate SHA and passed; no product-code workaround was introduced.
- No tag, PyPI upload, MCP Registry publication or GitHub release has been performed.
- Publication is a separate release action and must use the exact green main revision after a final release check.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=5c6a9d7282b6675c4f306d8ac0e43a9edd8adb2fd2f1beb265edd9735b64d526 bytes=1420 -->
## 2026-10-01 — Task 64 integrated; Fabric activation blocker narrowed

- Runner MCP current reviewed main checkpoint: `f666876ac3096fdd6663b368b2f1fe4ecbbed279`.
- Task 64 is COMPLETE via PR #202. The shared local autostart gate now requires emergency-stop/recovery/restart clear state, fresh fixed runtime smoke and `host_integrity_clear` before systemd or cron mutation.
- Direct systemd/cron installer entry points independently reject a missing/non-clear activation permit before touching unit files, systemctl or crontab.
- Exact-head PR #202 attribution #253 and validation #761 are green, including Ruff/pytest, built release artifact and clean five-minute demo.
- Stale overlapping PRs #199 and #201 are closed as superseded.
- Runner Fabric reconciliation: #357 durable journal, #355 loopback agent runtime and #383 Agent-Bus work-unit bridge are merged. However `AgentWorkUnitService` on current Fabric main still keeps work-unit ownership/result state only in its in-memory `_records` map and does not consume the durable `FilesystemWorkUnitJournal`.
- Therefore Runner MCP issue #110 remains blocked on upstream Fabric durable service/resume integration plus private-host qualification (#198); do not activate the coarse bridge yet.
- No new Runner-MCP code lane should duplicate Fabric durability work. Continue with public/documentation or live/operator work only when its prerequisites are available.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=c600302b5012cd6d98f4d54775db41b1eb6057e9f869d7040852d5e664d1cc56 bytes=1418 -->
## 2026-09-30 — Tasks 50–52 reconciled

- Current reviewed main checkpoint: `0bade0af6ee574b09de42bb493f5ecffa41657d5`.
- Task 50 is COMPLETE via PR #149 / `469138077066b7b924ba867456ad44dc6372c85d`; issue #143 closed.
- Issue #151 is COMPLETE via PR #152 / `0bade0af6ee574b09de42bb493f5ecffa41657d5`; exact-head #669/#157 and post-merge #671/#159 are green; issue closed.
- Task 51 review is COMPLETE: keep service-journal output local-only. Generic redaction cannot prove arbitrary application/customer/personal data safe for remote disclosure. No remote log action is authorized.
- Task 52 review is COMPLETE: PR #150 provides a bounded Fabric bootstrap foundation, but #144 remains open because three explicit guards are still missing.
- Task 53 must add: self-update/restart/recovery exclusion; fixed installed-runtime preflight; different-installed-commit first-install conflict before subprocess.
- PR #153 refreshes unique PR #127 relay-core work; do not duplicate it. Task 54 owns integration/closure.
- PR #129 remains unique primary watcher work; Task 55 owns reconciliation after Task 54.

Immediate resume order:
1. integrate this review/coordination PR after exact-head CI;
2. implement Task 53 and close #144 only after exact-head + post-merge proof;
3. reconcile #153 and close #127 only after #153 is integrated;
4. then reconcile #129 against the new main;
5. keep remote service logs deferred.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=840db4f35ab0305e5cee7deac2ee34a2595a21fa15fb0f63d1870b3d091b9e1e bytes=2523 -->
## 2026-09-29 — Tasks 47 and 49 integrated; bounded queue refilled

- Runner MCP `main` checkpoint: `67954dea2117cce3a1819132f6d3c7480dd34c82`.
- Task 47 is COMPLETE via PR #145 / merge `67954dea2117cce3a1819132f6d3c7480dd34c82`.
  - local/private only: `runner-mcp service-log PROJECT ALIAS --lines N`;
  - per-service `allow_log_read: false` opt-in;
  - fixed no-symlink `journalctl`, fixed argv/env, 1–100 entries, <=10s, <=32 KiB retained stdout;
  - Task-41 redaction receives known local runtime secrets/private paths plus private unit/health URL;
  - disabled/unknown service fails before subprocess;
  - read remains available during emergency stop;
  - no MCP, bridge, mailbox or Agent-Bus log action exists.
  - exact-head validation #654 + attribution #140 and post-merge validation #655 + attribution #142 are green.
- Task 49 is COMPLETE via PR #124 / merge `da367081f88d6d2342cf938a9b67ec59d9d10de0`.
  - explicit additive async migration start/status exists;
  - `migration_async` approval is distinct from synchronous `migration`;
  - synchronous `apply_migrations` and deployment-triggered migrations remain unchanged;
  - exact-head validation #622 and post-merge validation #623 are green.
- Task 50 is the next small CODE lane: close the remaining issue #143 gap by preflighting installed-runtime `pip` + `setuptools.build_meta` before wheel-stage mutation.
- Task 51 is review-only: decide whether any remote service-journal disclosure is justified after Task 47; do not add remote log authority during the review.
- Task 52 is review-only: define the first-install Runner Fabric bootstrap safety boundary for issue #144 before any bootstrap mutation/tool is implemented.
- PR #127 and PR #129 remain open and contain unique Agent-Bus work. Do not duplicate or close them merely because #131/#132/#134 later merged; reconcile/rebase those PRs separately.
- Issue #130 remains open because its live activation proof is broader than the merged lifecycle code.
- Issue #143 remains open until Task 50 production preflight is integrated.
- Issue #144 remains open and high risk; Task 52 review comes first.

Immediate resume order:
1. integrate this coordination update after exact-head CI;
2. implement Task 50 as the next bounded CODE lane;
3. Task 51 and Task 52 can proceed as independent reviews if code work blocks;
4. do not duplicate PR #127/#129 Agent-Bus work;
5. keep remote service logs, generic package install, arbitrary VCS/package/shell authority and production mutation out of scope.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=326bcef736d8ead55e19d2df5834afb8ae319963496ac2d7d8776507afb34a46 bytes=2859 -->
## 2026-09-28 — Task 44 integrated; Task 45 async migration boundary decided

- Runner MCP `main` checkpoint before this review branch: `6053b7c3d5aef757055c453d2fd5b7f581248e53`.
- Task 44 is COMPLETE via PR #118 / merge `6053b7c3d5aef757055c453d2fd5b7f581248e53`.
- Task 44 evidence is fully green: exact-head validation #607 + attribution #91 and post-merge validation #609 + attribution #94; full pytest, Registry/whitespace, release artifact and clean demo are green.
- The durable migration substrate is additive only: private strict migration-job storage, queued/running/terminal state, restart -> interrupted without replay, canonical plan revalidation, bounded public status and read-only `MIGRATION_JOB` completion delivery. Existing synchronous `apply_migrations`, direct `migration_status`, bridge `APPLY_MIGRATIONS` and deployment-triggered migrations remain unchanged.
- Task 45 review is COMPLETE in `claude_feedback/TASK45_ASYNC_MIGRATION_INTEGRATION_REVIEW.md`.
- Task 45 decision: do not version or silently change synchronous `apply_migrations`. If async remote execution is integrated, add explicit `start_migration_job` + `migration_job_status` tools / bridge actions.
- Async execution must use a separate human approval operation `migration_async`, with a fixed async execution discriminator in the approval binding, so sync and async approvals are not interchangeable.
- Required start ordering: require configured runner -> recompute canonical migration state -> consume async approval -> durable queued persistence -> worker start. A consumed approval with no job is safer than durable execution intent without consumed approval.
- Bridge persistence/finalize ambiguity after a job starts must never replay/enqueue a second job. Immediate start result means durable acceptance/queueing, not migration completion.
- Task 49 is the bounded CODE follow-up. It must not add cancellation, automatic retry/resume, arbitrary SQL/executable/cwd, production mutation, automatic restore, generic async execution, job listing or change the current synchronous path.
- Task 47 local bounded service-journal reader remains independently prerequisite-safe.
- PR #120 package-version identity fix is separate from this review; it is being revalidated against the Task-44 main before merge.
- Issues #108/#110/#101 retain their existing external/upstream gates.

Immediate resume order:
1. integrate this Task-45 review after exact-head CI;
2. Task 49 may implement only the explicit additive async migration start/status contract;
3. Task 47 remains a separate safe local-only lane and may proceed independently;
4. preserve synchronous `apply_migrations` until/unless Task 49 is separately green and integrated;
5. do not infer completion from bridge/audit records; terminal migration completion comes only from durable migration-job metadata.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=9bb710f2ba4888afadb2a8f0f05cb4b9436e68b4fb3b850ccebe55fd1c2e44de bytes=2348 -->
## 2026-09-28 — Tasks 48 and 43 complete; migration-job substrate next

- Runner MCP `main` is `a95e75739bb71bcbaf653244e0ebf9c9bee7b0ee`.
- Task 48 is COMPLETE via PR #115 / merge `02475b4c5aa1f103b55f9e4ca6a71e0d09892c7c`: deploy/rollback now share one fixed private release-root `fcntl.flock` boundary in addition to the existing in-process thread lock. Exact-head and post-merge validation are green.
- Task 43 is COMPLETE via PR #116 / merge `a95e75739bb71bcbaf653244e0ebf9c9bee7b0ee`: local-only `retention prune-plan` / `retention prune-release` can remove exactly one freshly eligible staging orphan release per short-lived single-use plan after fresh current/metadata/policy revalidation under the shared release lock.
- Task 43 preserves the retained rollback/reference closure and migration boundaries, never deletes backups, never adds automatic pruning, and adds no MCP/mailbox/bridge deletion authority.
- Quarantine/transaction state is private and durable; post-quarantine failure is reported as manual-attention state rather than guessed success or replay.
- Exact-head Task 43 validation #592, attribution #76, build artifact and clean demo are green; post-merge validation #593 and attribution #77 are green.
- Task 44 durable migration-job substrate is now the preferred next independent CODE lane. Its scope remains additive: persisted migration jobs + read-only completion source only; existing synchronous MCP/bridge `apply_migrations` and deployment-triggered migrations remain unchanged.
- Task 47 local bounded service-journal reader remains independently prerequisite-safe.
- Issue #108 remains externally blocked by the authorized private-host connector quota. Issue #110 remains gated on upstream Fabric durable gateway/startup readiness. Issue #101 remains externally gated for actual secondary-directory submissions/claims.

Immediate resume order:
1. integrate this coordination-only status update after exact-head CI;
2. implement Task 44 from its Task 42 review with a separate private migration-jobs root and strict restart-no-replay semantics;
3. after Task 44 integration, perform Task 45 review before any remote async migration contract change;
4. Task 47 may proceed independently if Task 44 blocks;
5. keep backup pruning, automatic pruning, restore execution and all remote deletion authority deferred.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=1904ae7e0bcfe679ca5923613ac56a985e4ba990c56e3cd109f25d9973fe93df bytes=2188 -->
## 2026-09-27 — Task 46 reconciled; Task 48 release-lock prerequisite queued

- Live Runner MCP `main` before this coordination branch: `37c78fd0d2a0e2f620dc225f81e72843413ef3c3`; PR #113 discovery hardening is merged and post-merge validation #582 / attribution #66 are green.
- The previously unintegrated Task 46 review was reconciled against current `DeploymentManager`. Its core finding still holds: deploy/rollback use only per-process `threading.Lock` instances, so a future local CLI pruning process cannot safely share that mutation boundary.
- Task 46 is therefore COMPLETE as a review and its canonical deliverable is `claude_feedback/TASK46_CROSS_PROCESS_RELEASE_LOCK_REVIEW.md`.
- Task 48 is the separate prerequisite-safe CODE follow-up: add one private release-root `fcntl.flock` primitive and integrate it into deploy/rollback while preserving the existing thread lock and release -> database lock ordering.
- Task 43 local one-release pruning remains BLOCKED until Task 48 is integrated and proven. Do not implement pruning inside Task 48.
- Task 44 durable migration-job substrate and Task 47 local bounded service-journal reader remain independent prerequisite-safe CODE lanes.
- Issue #108 private-host recovery proof remains externally blocked by the authorized remote-management connector quota; do not bypass it with broader authority.
- Issue #110 Fabric bridge activation remains upstream-blocked. Latest checkpoint: Fabric #258 and #266 are merged/green; #256 and #264 remain open on failing/non-mergeable heads; #268 remains open.
- Issue #101 secondary discovery remains externally gated for actual directory submissions/claims; canonical discovery metadata is now hardened on main and the official MCP Registry publicly indexes v0.1.2.

Immediate resume order:
1. integrate this coordination-only Task 46 review after exact-head CI;
2. implement Task 48 as its own bounded code PR with multi-process/adversarial lock tests;
3. only after Task 48, reconsider Task 43 pruning;
4. Task 44 or Task 47 may proceed independently if Task 48 becomes blocked;
5. keep #108/#110/#101 external gates honest; do not convert preparation into claimed proof/publication.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=1fd51158b0fbbb3647609df1291a3f72cffd9d5e41bafd31d178c841c134983e bytes=2650 -->
## 2026-09-27 — Runner Fabric coarse bridge transport merged

- Runner MCP transport integration is merged on `main` as `3ebd39981c358c307fa66afa32ad2f5fc32731cf` via PR #111; issue #109 closed automatically as completed.
- Exact PR head `872798831403515bc6944b62efaac5992897b253` passed Runner MCP validation run #571 and commit-attribution run #54 with zero review threads.
- The PR validation checked GitHub's synthetic merge `cd60179b8d8f7c5d8895beef6164a7cb932937fe`, combining #111 with then-current `main` `776b5d0fd3499ca6ed6674806b2075167fc59f9e`; current-main compatibility was therefore validated before merge.
- Post-merge commit-attribution run #55 and Runner MCP validation run #572 are both terminal green on exact merged `main` `3ebd39981c358c307fa66afa32ad2f5fc32731cf`.
- The bridge remains optional and fail-closed: without private loopback Fabric configuration, no Fabric tools are registered and normal Runner MCP behavior is unchanged.
- When configured, the only Fabric-facing tools are `fabric_run_work_unit`, `fabric_get_work_unit` and `fabric_cancel_work_unit`; no generic GitHub, Git, shell, filesystem, provider or status-polling proxy was added.
- Additional hardening on #111 gives each calling thread an independent local MCP session and fails closed on mismatched expected revision, mismatched work-unit identity, or inconsistent status/result pairs.
- Runner Fabric remains the orchestration/control-plane owner. Runner MCP only authenticates, bounds, audits and transports the coarse request/result.
- Issue #110 remains the live activation/end-to-end follow-up. Do not duplicate the merged transport work from #109/#111.
- At this checkpoint Runner Fabric prerequisites are not ready for live activation: #258 and #266 still have failing Foundation CI, #266 is not mergeable, and #268 remains open. Reconcile upstream live state before acting.

Immediate resume order:
1. confirm post-merge Runner MCP validation #572 is terminal green;
2. keep #110 blocked until the required Runner Fabric work-unit service/MCP/startup lanes are green, integrated and privately deployable;
3. once upstream is ready, configure only the private loopback bridge and prove one bounded end-to-end coarse work-unit without exposing infrastructure details;
4. benchmark the coarse handoff against the former many-call GitHub workflow without weakening existing Runner MCP approval, operator-stop or fault-containment boundaries;
5. independent open lanes remain #108 (private-host self-update recovery proof) and #101 (external discovery/authenticated submissions); do not use either to bypass their human/private-environment gates.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=0ee6e39681a5f07e738cca4364f3333cb94b202be5ae15d2d11645486427f1f0 bytes=839 -->
## 2026-09-27 — v0.1.2 published; discovery phase active

- Canonical release is now `v0.1.2` on exact commit `83175f439c60346f92b5759a90993c3b8f5352f8`.
- Publish run #2 succeeded end-to-end: PyPI `aifordable-runner-mcp==0.1.2` -> official MCP Registry `io.github.Blacksp1d3r/runner-mcp` 0.1.2 -> GitHub pre-release v0.1.2.
- The failed 0.1.1 Registry attempt was recovered by PR #103; do not reopen the lowercase Registry identity or attempt to mutate immutable PyPI 0.1.1.
- Current focus is discoverability/distribution with no runtime-authority changes: first-party links/metadata, then Glama, Smithery, mcp.so and selected developer directories.
- External directory writes that require a separate account/OAuth/browser remain human-controlled. Do not replace them with paid submission shortcuts or spammy bulk-directory tooling.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=cb802d878aeb8fcce37e96eaf3aca23fee9957b6c518568b46afdb5ca0416be4 bytes=647 -->
## 2026-09-26 — v0.1.1 ready for human publication gate

- PR #102 is merged; exact merge commit `d948945034e07616d673945467e9b2e44748fa10` passed post-merge validation and attribution.
- Final package identity: `aifordable-runner-mcp`; normal command remains `runner-mcp`; the package-name alias exists for `uvx`/MCP Registry launch.
- PyPI Trusted Publisher and GitHub `pypi` environment are configured with exact environment binding and no API token.
- Do not create another distribution-fix branch. The next action is the explicit human workflow dispatch/approval for 0.1.1, followed by public verification of all three publication stages.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=96bc4275d315afe12061196f15d07dc2ce0a55d0a4a21861cca8a7aaeeb8ae13 bytes=833 -->
## 2026-09-26 — PyPI pending publisher ready; package-name fix active

- Pending Trusted Publisher is configured for `aifordable-runner-mcp` with GitHub owner `Blacksp1d3r`, repository `runner-mcp`, workflow `publish.yml`, environment `pypi`.
- `runner-mcp` was rejected by PyPI as too similar to an existing project; do not retry or bypass that protection.
- Active fix branch: `release/v0.1.1-aifordable-pypi`.
- Product/CLI remain Runner MCP / `runner-mcp`; only the PyPI distribution identifier changes to `aifordable-runner-mcp`.
- The previous umbrella brand is retired from current project materials; AIfordable is the current umbrella identity.
- Next gate: exact-head CI and review on this branch -> merge -> exact-main green -> manually dispatch `Publish Runner MCP` 0.1.1 and approve the `pypi` environment deployment.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=0547f0b95649b3926bee4756f2de6270cec74434130e07cbe8b3d707a5e56d38 bytes=967 -->
## 2026-09-26 — distribution/discovery handoff

- Runner MCP remains released at public `v0.1.0`; `v0.1.1` is being prepared on `release/v0.1.1-discovery`.
- The slice adds PyPI/MCP Registry metadata, tokenless OIDC publishing automation, metadata consistency tests and stronger first-screen/launch copy.
- Runtime/security authority is unchanged: authenticated Streamable HTTP, local private setup and deny-by-default capability boundaries remain intact.
- Do not publish 0.1.1 until branch CI is exact-head green, the change is integrated to `main`, and the one-time PyPI Trusted Publisher + GitHub `pypi` environment setup is complete.
- After those gates, run the human-triggered `Publish Runner MCP` workflow with version `0.1.1`; it publishes PyPI first, then the official MCP Registry, then creates the GitHub pre-release.
- After Registry publication is verified, proceed to secondary MCP directories and community launch posts using `docs/LAUNCH_COPY.md`.

<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=e5d6145cab89110472a0ab3f9f4491617d19f344acffc9ee297391829ea0287f bytes=871 -->
## 2026-09-24 — v0.1.0 published; next session starts post-release

- Runner-MCP `v0.1.0` is now a published GitHub pre-release from exact validated commit `f00ac3fd03df234cb186a4dfcd804136501c0cf7`.
- PR #98 reconciled README, CHANGELOG and launch-readiness after publication and merged as `5647aa8839af90451189d2d943ce393edfacfe78`; exact-head run #514 and merged-main run #515 are fully green.
- Do not retag or move `v0.1.0`. Post-release `main` being ahead of the release tag is expected.
- First next actions: reconcile live GitHub; confirm no new blockers; verify a clean-host install from the published tag; set the prepared repository description/topics if still missing.
- Keep Task 10 private-host self-update/recovery proof as an explicit alpha limitation until actually proven.
- Runner Fabric stays separate and must not be pulled into Runner-MCP scope.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=6ff12f95f11fdab76e9395304e3b0c095448006878fffed62a6bff27a916f7f7 bytes=1272 -->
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


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=72bedcd2f0e3551af6a84bf4e6e1df9b06bffd60c9c58c56d3cbcdbd83087c02 bytes=906 -->
## Latest checkpoint — Task 34 PR #92

- PR #91 merged to main as `11b9a4d4e508ac93cd436037563c09d08cfa43ab`; Tasks 33, 35 and 38 are complete and must not be duplicated.
- Task 34 is COMPLETE on PR #92 pending final exact-head CI/integration.
- Task 34 adds only local read-only `runner-mcp retention preview PROJECT`; no pruning/deletion, approval, MCP or mailbox authority was added.
- Retention preview is fail-closed on unsafe release/backup storage and reports advisory categories only. Manual backups remain non-eligible without a dedicated retention policy.
- Actual pruning remains deferred.
- Task 37 review is independently active on PR #93; Task 39 adapter refactor is now prerequisite-safe.
- Task 10 private-host self-update/recovery proof remains externally BLOCKED; no tag/release/publication is authorized.
- Reconcile live GitHub before any next claim; exact-head CI is authoritative.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=33aaff5111fe4d7afa94261516aeef365e4273f394a70d021ccc6b246ec146d8 bytes=2211 -->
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


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=c0e00c71bc5059bee2aa7c44417fe7d6de688d2b33f44ccdd0cdacc957f42916 bytes=226 -->
## Purpose
Runner MCP is a small, auditable, deny-by-default operations interface. GitHub is the code/collaboration surface; Runner MCP is the local execution and safety boundary. It must never become a generic remote shell.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=930930a2949831a6fc512c6ecbea386706c735c49856284deaae691fdfb25d9e bytes=499 -->
## Architecture
- public project-agnostic core in this repository;
- private configuration holds real host/repository/ref/credential values;
- strict GitHub mailbox protocol for bounded remote operations;
- replay protection, safe result envelopes and restart-safe watcher coordination;
- predefined test profiles and bounded workers/queues;
- explicit operator emergency stop;
- commit-pinned self-update with staged wheels, transaction markers, activation markers and rollback/recovery controls.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=6d317c10c972c89685aa99fea70515a2c7d67c4f19aa8a106f06ee623def4118 bytes=1398 -->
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


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=8d8b565d1780ba7d3eb578b01129358b1e51ef171f9127b1223596c3853cb991 bytes=443 -->
## Important decisions
- no arbitrary shell/executable/path/environment/process/package-manager input through MCP/mailbox;
- production restore/PITR and generic transaction reset remain outside the mailbox;
- self-update targets exact lowercase commits reachable from canonical `origin/main`;
- install recovery is local operator-only and requires the emergency stop;
- GitHub live PR/issue/CI state is authoritative over stale handoff text.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=d96633ed4821aa13decbed4648b8f068c152addda548457d0638a7929113ad1d bytes=172 -->
## Open PRs / issues
- No open Runner-MCP pull requests at this checkpoint.
- No open Runner-MCP issues were re-established as blockers during this GitHub reconciliation.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=e36964cbf3b1eb1dab87fb752dcdfd0b594c6a6871b16accf08a15907251323f bytes=388 -->
## Blockers
- private watcher/recovery health still needs a fresh bounded probe before mailbox-driven self-update proof; the previous degraded observation is not assumed current;
- private host still needs bootstrap/proof of the newest recovery-capable self-update baseline;
- Desktop Commander is unavailable due monthly limit; prefer GitHub + bounded Runner-MCP bridge when available.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=d16ba7d23b95a47992a7aac38a6bfaa36b4881f02abc7779c1a48add93360430 bytes=421 -->
## Current assignment
1. keep Task 6 and Task 7 as normal-chat analysis/review work, not Claude Code work;
2. use ChatGPT for Task 8 implementation unless explicitly reassigned;
3. before live self-update proof, obtain a fresh bounded private-runtime watcher/recovery status;
4. bootstrap and live-prove the current recovery-capable self-update baseline only after watcher/recovery state is clean enough for safe proof.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=dbe071c35d2fdfd4d9f52475d802418fe9f50278c10ceab731d36a697b01ae77 bytes=430 -->
## Next safe steps
- Task 6: documentation/CLI contract drift audit as a CHAT REVIEW; return findings only, no code.
- Task 7: dependency-set / `--no-deps` compatibility analysis as a CHAT REVIEW.
- Task 8: local release-check convenience as ChatGPT CODE work.
- independently, re-probe private watcher/recovery state before relying on mailbox-driven self-update proof;
- never reset replay/cursor/transaction state generically.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=47c6ea7baa2d20da9539d39ac6c9656667b6ad097890356a59eaf4f5cb2e9f62 bytes=211 -->
## Definition of done for a work batch
Tests/evidence must be terminal, blockers must be recorded or resolved, and this file plus `CURRENT_STATE.md` / `AGENT_EXCHANGE.md` must make the next safe action obvious.

<!-- /doc-memory-backup -->
