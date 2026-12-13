# Permanent doc-memory backup (append-only)

<!-- doc-memory-backup/v1 sha256=8352c99caf8bba92a2a5626e396a022c58d3a7fe0520d783b803063507e409c0 bytes=2795 -->
## 2026-12-03 — IIT #431 fysieke SSD-proef AANVAARD, cold-boot expliciet UITGESTELD

**Werkelijk fysiek bewezen op de afzonderlijke SSD:** de bestaande Runner-Fabric-mirrormotor synchroniseerde exact één AIfordable-bron (1/1); de bare Git-spiegel doorstond `git fsck` en 1.755 referenties. Een echte Git-bundle is in een afzonderlijke tijdelijke locatie teruggezet met identieke refs en Git-integriteit. Foutinjectie behield de laatst geldige spiegel en een normale retry slaagde. De bundle op dezelfde SSD is **geen** onafhankelijk I4-herstelmedium. F34 blijft stopgezet. [Oorspronkelijk fysieke bewijs](https://github.com/Blacksp1d3r/runner-mcp/issues/431#issuecomment-7359299280).

**Herstartvrije continuïteitsconfiguratie PASS:** de bestaande Hyper-V-gast gebruikt al de oorspronkelijke automatische startinstelling; Linux heeft nu precies één optionele UUID-gebonden `nofail` fstab-mount, een bewaarde root-only preimage en een actieve door systemd gegenereerde mount. Onafhankelijke readback van de gemounte SSD-mirror bleef goed. **Reële host- en gast-herstart NIET GETEST**, op expliciet gebruikersbesluit uitgesteld wegens andere actieve virtuele machines en diensten. Geen schijf offline zetten terwijl de VM de VHDX gebruikt. Een nieuwe, exact-doelgebonden Windows-SSD/Hyper-V- en Linux-mount/Git-readback is pas nodig na gecontroleerd onderhoud. [Fstab/systemd-bewijs](https://github.com/Blacksp1d3r/runner-mcp/issues/431#issuecomment-7365869467).

**Operationele grens:** dit is een **eenmalige, geslaagde fysieke pilot**, geen automatisch geplande of centraal via Runner-MCP/Agent Bus geauthenticeerde spiegelservice. De op deze beurt bereikbare Runner-MCP-client rapporteert alleen over zichzelf: serving/installed `0.1.232`, actuele volledige host-/wheelprovenance onbekend, `self_update_ready=false`, Fabric-continuïteit `unavailable` en F10 `runtime.version` `UNKNOWN`. Dat staat los van de fysieke IIT-proef; gebruik de stopgezette F34-activatie nooit als omweg. Runner-MCP [#341](https://github.com/Blacksp1d3r/runner-mcp/issues/341) en Runner-Fabric [#924](https://github.com/Blacksp1d3r/Runner-Fabric/issues/924) blijven eigenaren van release/fleet, AIfordable #428 van de canonieke topology en Fabric I4 #1534 van fysiek onafhankelijk back-upbewijs.

**Bron- en documentatiestatus:** de bestaande IIT-roadmap, handover en het relevante Failure Museum zijn bijgewerkt via [PR #1133](https://github.com/Blacksp1d3r/runner-mcp/pull/1133), main merge `7c43c8a00cb522e3c333879ecadc9bb86ec875ac`. De exacte PR-CI inclusief doc-memory, tests, demo, systemd-test en attributie is geslaagd. Werkelijke herstartacceptatie blijft een afzonderlijke onderhoudstaak; #431 OPEN voor die resterende grens. Geen host-/gast-/bronspiegelmutatie in deze documentatiereconciliatie.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=f2a8a608321539f7e525ef2176d49edb022eb84ecb72ede217ac78b1e95708e0 bytes=2196 -->
## 2026-11-24 — IIT #952 0.1.200 local positive TCP LISTEN inode source MERGED, original host unchanged

**Current source:** [Runner-MCP PR #1074](https://github.com/Blacksp1d3r/runner-mcp/pull/1074) merged on `main` as `cb553c7089fe3706f1b24058096ca7addfa8d035`, package metadata **0.1.200**. Reuses declared ProjectRegistry service and existing systemd-user MainPID = own process admission from 0.1.199, then reads ONLY own `/proc/self/fd` socket-inode symlinks and `/proc/self/net/tcp{,6}` kernel LISTEN entries in the own network namespace. Both bounded socket/FD snapshots and registered own process generation/netns must remain identical; missing/empty/changed/denied facts => UNKNOWN, not evidence of absence. Returns only local protocol-family/port tuples from socket-inode intersection, not bind address, external reachability, container publishing, child ownership, signed wheel or remote identity. No arbitrary PID, path, host, socket scan or new MCP tool.

**Source acceptance:** final exact PR head `1ca18c688e49c26ba65949c433ab50d9234c6f95` 3/3 official workflows COMPLETED/SUCCESS: Ruff, pytest including real Linux read-only procfs FD regression, release reservation, clean Ubuntu installer, disposable user-systemd, clean demo, built artifact, attribution. Two initial Ruff-style errors were corrected on branch; `/proc/self/fd` transient directory-descriptor race fixed with scoped `os.scandir` while reading links. The separate `main` postmerge CI run `45426924394` must be qualified by terminal readback; at document creation it was RUNNING and **cannot be called PASS**. Source GitHub PR acceptance is distinct from physical installed/process proof.

**Live boundary:** original four Runner-MCP user-systemd roles last independently owner-attested at **0.1.196**; source 0.1.200 NOT DEPLOYED, no host install/restart or other service mutation. Independent original correct-host listener, running artifact source, actual Agent Bus original ACK and VFS-V1 host→shared F10 cache→two real AI readers remain NOT ATTESTED, existing Fabric #2084 and M6 #866 owners. Source/CI receipt: [IIT #952](https://github.com/Blacksp1d3r/runner-mcp/issues/952#issuecomment-7136243235).


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=a75a3649e741022bcdbd75bbe6fff4f1e5b2739b3ea9a43d765a22bc3ec7398d bytes=1755 -->
## 2026-11-24 — IIT #952 registered user-systemd self-process generation 0.1.199 SOURCE MERGED

**GitHub source:** Runner-MCP [PR #1072](https://github.com/Blacksp1d3r/runner-mcp/pull/1072) merged as `243794d1533d49ac6c798e38ba0361622929dd06`, release source **0.1.199**. Existing service registry/ServiceManager and fixed systemd-user status reader now include an optional MainPID and an internal `observe_registered_self_process`: compares **only own serving PID** with allowlisted registered service MainPID, twice around two existing procfs boot/PID/startticks/netns samples. Stable observed data is strictly local; missing/mismatch/transition => UNKNOWN or UNSUPPORTED, never a fabricated other service-owner or listening port.

**Tests:** exact source PR-head `1b5bc89a6e70516eff839669df7bb22afc2520ef` passed all three official workflow groups including Ruff, pytest, release/admission, isolated systemd-user lifecycle, full demo, built artifact, clean Ubuntu installer proof and commit attribution. Original code main merge confirmed, main postmerge CI originally IN_PROGRESS and must be checked separately before terminal acceptance; do not equate GitHub source with installed/running binary. [IIT #952 evidence](https://github.com/Blacksp1d3r/runner-mcp/issues/952#issuecomment-7123623220).

**Host:** original Runner-MCP four roles were previously owner-attested at **0.1.196**, not automatically at 0.1.199. This session performed no host update/restart, source 0.1.199 is NOT DEPLOYED. Actual registered process socket inode ownership, fixed listener bind and independent host/loaded wheel identity remain NOT_ATTESTED. Fabric #2084 / M6 #866 own real Agent Bus result/ACK and F10 one-host-fact/two-real-reader end-to-end; no duplication.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=48801e26d207d407f429ecf9f594eda3ebfd9409015ed67c7364116f5e0666bc bytes=1896 -->
## 2026-11-24 — IIT #952 registered service presence SOURCE MERGED, 0.1.198 not deployed

**Main source:** Runner-MCP [PR #1070](https://github.com/Blacksp1d3r/runner-mcp/pull/1070) merged as `c160b74b9cdfb53e1ecaf42b8425d02013966042`, package source **0.1.198**. The already-approved `ServiceManager` now has a private read-only `observe_registered_service(project, alias)` using its existing registry allowlist and `ServiceBackend.status` (systemd-user when available), normalizing observed/unknown/unsupported plus present/active tri-state. It does not make a health HTTP request, issue a service action, scan processes/listeners, infer an asset ID or publish a canonical F10 fact. Disallowed aliases fail before backend access; missing systemd reports unsupported; contradictory states remain unknown.

**PR qualification:** final exact-head `c2dd1664baddb3a52a04491f70d5f418b88f98b1`; 3 official head CI workflows terminal success: Ruff/pytest + release gate + reservation + isolated systemd + demo + artifact, attribution, clean Ubuntu installer. GitHub merge confirmed; last post-main source-merge CI was still RUNNING at original handover time; inspect terminal result before claiming. Initial Ruff test import-order error corrected within same PR without any disabled gate. [#952 receipt](https://github.com/Blacksp1d3r/runner-mcp/issues/952#issuecomment-7123314412).

**Deployment separation:** original four Runner-MCP roles remain on independently owner-attested **0.1.196**; this IIT change is **SOURCE ONLY**, no host action, no 0.1.198 live installation. Independently authenticated original unit MainPID/startticks, namespace-bound actual listener ownership and in-memory signed wheel remain not attested. Agent Bus/F10 actual one-host-fact-to-two-AI-cache-reads still OPEN in existing Fabric #2084 and M6/#866 owner lanes. No second topology, service manager, relay or agent.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=527ff7f7c7409145a05a1b48011035b6eb1a80cfb09e998aacf711fe5f204809 bytes=1873 -->
## 2026-11-23 — IIT #952 Linux netns-identity SOURCE MERGED, fysieke 0.1.197 niet uitgerold

**GitHub-bewijs:** [Runner-MCP PR #1068](https://github.com/Blacksp1d3r/runner-mcp/pull/1068) MERGED in `main` als `2458b945c933f37a74beeb67f53d6a5e144c5a01`, pakketbron **0.1.197**. Bestaande `local_process_facts.py` leest als nieuwe optionele observatie uitsluitend de netwerknamespace-label van het huidige Linux-proces (fout/geen toegang → UNKNOWN), met procesgeneratie-check vóór/na. Zelfde bestaande /proc adapter, geen listener-, host- of service-selector en geen agent-/relaywijziging.

**Acceptatie:** exact PR-head `96854a31ee47b763b51088069c8f7a92a436e644` 17/17 modulefixturetests lokaal PASS; officiële source-PR CI: Ruff/pytest, release-reservation, clean Ubuntu install, isolated systemd-user lifecycle, clean demo, built artifact en commitattributie allemaal PASS. `main` postmerge-validatie was bij eerste controle nog IN_PROGRESS; resultaat pas kwalificeren met onafhankelijke workflow-readback. De eerdere versie-reserveringsfout op 0.1.196 is hersteld door de verplichte vier gelijklopende pakketmetadatavelden naar 0.1.197 te zetten, zonder CI-gates uit te schakelen.

**Hostgrens:** oorspronkelijke Runner-MCP-vierrolleninstallatie blijft **0.1.196**, eerdere officiële installed wheel/RECORD145/145 op schijf en processelectors bewezen; 0.1.197 **SOURCE ONLY / NIET INSTALLED**. F10 host→Agent Bus→één gedeelde cache→twee echte AI-readers via Fabric [#2084](https://github.com/Blacksp1d3r/Runner-Fabric/issues/2084) blijft OPEN met eigen SQL/M6-/Fabric-eigenaars; niets daarvan door IIT gewijzigd. IIT #952 overige systemd/socket/executable/loaded-source-bewijzen zijn OPEN; nieuwe namespace is een hulpmiddel, **geen listener- of trustbewijs**. [#952 receipt](https://github.com/Blacksp1d3r/runner-mcp/issues/952#issuecomment-7114087744).


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=a31bee01c053f163337c6a8e04d8e6e8e2c546b1923622b704bb64d747a61ab0 bytes=1305 -->
## 2026-11-21 — #520 oorspronkelijke MCP-client naar rootactor 0.1.193: ECHTE NO-OP END-TO-END PASS

**Nieuwe actuele operatorreceipt:** één geautoriseerde verse geauthenticeerde originele MCP-call zonder parameters op oorspronkelijke LAB-service 0.1.188 kreeg already_restored. Preflight/auth PASS; MCP audit PASS; exacte Incus-basis-ACL PASS; afzonderlijke negatieve toegangsproef voor servicegebruiker PASS; root-ledger duurzaam PASS; rootjournal DURABLE_AND_SEND PASS; volledige originele keten RMCP520_ORIGINAL_MCP_NOOP_CHAIN=PASS; andere gastacties NONE. Eerdere runtime stage=root_context op oude 0.1.189-rootactor is voor dit pad opgelost door de eerder werkelijk geïnstalleerde 0.1.193-code. Beide oude actorbackupversies bleven volgens voorafgaand bewijs bewaard. Geen verdere installatie, herstart, ACL-mutatie of herhaling van de geaccepteerde transactie.

**Afbakening:** originele functionele no-op-acceptatie, geen synthetische proef of alleen HTTP-health. Een echte tijdelijke grant/revoke is NIET geautoriseerd en NIET uitgevoerd. Optionele extra hardening later; laat de geslaagde nonce ongemoeid. [#520 echte operatorreceipt](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7068085619). **NO-OP ACCEPTANCE PASS; eventuele echte revoke-proef afzonderlijk open.**


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=57b5f51249fd4610ab069e93cd47f6b4c8c9e7858c03737483ca0e67dcceab1e bytes=1432 -->
## 2026-11-21 — #520 rootactor 0.1.193 werkelijk geïnstalleerd; originele client ACK nog OPEN

**Live eigenaarsbewijs:** originele AF-SVC-0003 rootactor 0.1.189→0.1.193 is via bestaande checksum-gebonden attended rootprocedure `PASS_CODE_ONLY` op werkelijk doel uitgevoerd, met rollbackcopy van 0.1.189 en nog aanwezige oude 0.1.188-backup. Runner-MCP user-service bleef 0.1.188; originele systemd-socket en Incus-ACL niet gewijzigd. GitHub bronfix [#1056](https://github.com/Blacksp1d3r/runner-mcp/pull/1056) merkte exact nieuwe rootactorblob `d96bb0722653940b8171167b3ea164aa78ad0b4c`; hostbyte-pin via installer bewezen, maar onafhankelijk remote root-only-bestand niet leesbaar zonder sudo.

**Postupgrade onafhankelijke readback:** originele gerichte SSH via bestaande alias heeft server/user en onveranderde MCP-proces-PID bevestigd, root-owned actor 0500, beide back-ups aanwezig, socket ACTIVE, exact drie basis-ACL regels en localhost MCP HTTP401 zonder bearer. HTTP401 toont authenticatiegrens, geen originele tool-ACK. **Geen geauthenticeerde post-0.1.193 MCP-toolcall**, geen ledger/helpermutatie of Incus grant/revoke door dit werk. Voor een nieuwe éénmalige acceptatieproef afzonderlijke expliciete eigenaarstoestemming en actuele ACL+ledgeradmission nodig, daarna nooit automatisch retry. Zie [originele ontvangst](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7067488635). **#520 OPEN.**


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=c74aa0803c806ae2f2308ac24591a5c170896c1c67e45a06dcef6437ba3848d8 bytes=1184 -->
## 2026-11-21 — #520 rootactor 0.1.189 LIVE, bronfix 0.1.193 MERGED, ACK OPEN

**Originele fysieke toestand:** AF-SVC-0003 Runner-MCP user-service 0.1.188 volgens vorige eigenaarreceipt; root-executor 0.1.189 code-only live, oude 0.1.188 actor behouden voor rollback. De Incus-socket-ACL was exact basis vóór de nieuwste ene geauthenticeerde clientproef: preflight/auth PASS, client NOT_ALREADY_RESTORED, geen retry. Het rootjournal meldde DENIED reason=runtime stage=root_context, dus vóór policy/ledger/helper. Geen already_restored-ACK of geattesteerde Incus-mutatie.

**Bronfix, geen installatie:** PR #1056 (https://github.com/Blacksp1d3r/runner-mcp/pull/1056) release 0.1.193 is MERGED als f1c6570803177a6baa5008b0741f352ba8ca6d20, zeven officiële checks SUCCESS. De namespacecheck gebruikt voortaan de gereserveerde Linux initial-userns-inode in plaats van de PID1-namespace te derefereren. De bestaande autorisatie-, helper-, ledger-, socket- en herstelgrenzen blijven gelijk. Originele rootexecutor blijft 0.1.189 tot afzonderlijk bewezen fysieke code-only-upgrade. Nieuwe clientcall alleen na nieuwe eigenaarstoestemming. Zie #520/comment 7065709588. **#520 OPEN.**


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=9f7ed83d9e49ef2b260cb1bb4d81abf73858b92ac8dc72efa23f76572e48aaa8 bytes=3653 -->
## 2026-11-21 — #866 M6 fysieke 3/6 en topology-autorisatieroute 0.1.190 BRON MERGED

**Bewezen origineel:** fysieke eigennaarreadback na een eenmalige, SHA-gebonden `fabric-agent-qualification` cutover: `M6_QUAL_CUTOVER=PASS_SYSTEMD_MANAGER_TRANSITION`, `M6_QUAL_NEW_PROCESS_AND_FLOCK=PASS`, twee eerdere user-systemd-generaties onveranderd, nog drie cronrollen. Systemd-user: `github-watcher`, `completion-watcher`, `fabric-agent-qualification`; cron: `topology-heartbeat`, `agent-bus-worker`, `server`. Eigenaar-private rollback behouden, functionele nieuwe ACK en reboot-/rollbackproef NIET BEWEZEN. Huidige drie-cronprestate SHA256 `0bdca80d508f7b0486b58f807d2216def8ecac96e81767fccc8f92923f934972` op laatst gemeten moment; altijd opnieuw vergelijken vóór fysieke wijziging.

**Bron:** [PR #1047](https://github.com/Blacksp1d3r/runner-mcp/pull/1047) merged als `abd4c7e74859f930112e990e4d552c6c97d881ff`, v0.1.190. Alle officiële exacte-head jobs, install, disposable systemd, demo en attribuering geslaagd. Eén optionele privéconfigvlag `RUNNER_MCP_TOPOLOGY_AUTHORITY_LOCAL=1` stuurt alleen topology-refresh naar het bestaande vaste loopback AIfordable Control API; agent-bus SQL-relay blijft ongewijzigd. Geen nieuwe server/poort/controller/credential; geen caller-provided URL of auth-bypass. De nieuwe bron is **NIET** geïnstalleerd op de originele host. Postmain CI apart controleren.

**Geblokkeerd:** bestaande system-tunnel health hersteld en authentiek, maar topology-heartbeat POST naar huidige SQL-relay geeft HTTP 403, GET op `/openapi.json` en topologyroute 404, geen unieke-primaire attestatie. Afzonderlijke AIfordable #227 API-Python-release reeds offline geïnstalleerd maar private :8010-service nog niet actief: eerste start faalde met webhooksecret validatie tijdens onvoorwaardelijke default `main.app=create_app()` bij import vóór de private factory; geïsoleerde broncallchain in [AF227 issue](https://github.com/Blacksp1d3r/AIfordable/issues/227#issuecomment-7062054532). AF227 eigenaar regelt bronfix, auth en echte PID; AF402 externe autoriteit verstrekt een echte primary binding/ACK. Daarna originele Runner-MCP update via bestaande A7-custody, eigenaar-private opt-in, geverifieerde actuele rollback en vierde rol. Agent Bus eigen lease/claimhold/ACK, server **laatste** en separate primary recovery. Geen algemene mixed-mode install/reconcile/remove.

[Canoniek live+source bewijs #866](https://github.com/Blacksp1d3r/runner-mcp/issues/866#issuecomment-7062070239). **Fysiek 3/6, #866 OPEN.**

**Aanvulling laatste primaire rol — SOURCE MERGED:** [PR #1051](https://github.com/Blacksp1d3r/runner-mcp/pull/1051) is met zeven officiële groen afgeronde controles gemerged als `4ebf0dae5addc1850633e285dcb7b20d9f7213f8`, pakketversie 0.1.191. De nieuwe in-memory `plan_final_server_systemd_migration` hergebruikt de bestaande `runner-mcp.service`-renderer en `cron-run server`-flock, bewaart de onmiddellijke laatste één-server-cronrollback-SHA en weigert ongeldige/ontbrekende eerdere peers. `cutover_authorized=False`; dit is GEEN originele hostinstallatie. Aanvullend is [PR #1053](https://github.com/Blacksp1d3r/runner-mcp/pull/1053) bronversie **0.1.192** gemerged als `cb8845caf4c5409f62cce67dbcca7d8f5e047e05` na zeven officiële exact-head CI-checks SUCCESS. Deze hardening hergebruikt de reeds bestaande onbeheerde-cronconflictdetector voor een tweede directe `serve`/legacy `ensure-running` en behoudt vreemde cronregels. De eerdere 0.1.190 topology-release blijft afzonderlijk als A7-bron kandidaat voor rol 4; geen 0.1.192 redeploy eisen om AF227/AF402 te herstellen. Fysiek blijft exact 3/6.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=7f87db737a3ffaf731e42c3372d6fb7444c00d700f27cdd9dfda2740c466b232 bytes=1388 -->
## 2026-11-21 — #520 rootruntime fasecorrelatie bron release 0.1.189 MERGED, live acceptance NIET

**Source:** Runner-MCP PR #1046 gemerged als `41ca48c9a4e4aa5893821d4c86c4ef053b8ae875`, voorstel 0.1.189. Exact-head checks #44897591496 (met release-reservering), #44897591452, #44897591502 SUCCESS; bronrootactor exact Git blob `f11d97062474e508e1eda2421d25c62bb42d3506`. Alleen vaste, secretvrije pre-ledger runtimefase; bestaande helper, root-denials, ACL-policy en ACK/ledgersemantiek niet versoepeld.

**Original LAB proof:** dezelfde originele Runner-MCP 0.1.188-service was bij laatste eigenaar-readback gezond, root socket actief, hostproces/namespace/hardening en kernel ACL basis PASS. Exact één originele authenticated client-call leverde `unavailable` en rootjournal `runtime`, *zonder ledger/PENDING/durable/SEND*; rootactor 0.1.189 dus **niet geïnstalleerd of geactiveerd**, en werkelijke oorzaak nog niet bewezen. NO_RETRY. Privé one-shot bounded actor update + gereserveerde 0.1.188 rollback zijn louter lokaal voorbereid, niet op de host uitgevoerd. Volgende stap: actuele originele target-, rollback- en rootactor-source preflight; geen andere dienst, reboot of Incus wijziging. Aparte tweede eigenaarstoestemming nodig voor echte tijdelijke ACL grant/revoke. [#520 bewijs](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7061732213). **OPEN.**


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=89c39c62f4ffb419cdb08e41920dd31e49731b610c4c707538aa38fdc4870fe9 bytes=1531 -->
## 2026-11-21 — #520 originele no-op CALL afgewezen vóór ledger; gerichte bronfasefix #1046 DRAFT

Na de reeds geslaagde 0.1.188 same-unit cutover en socketinstallatie: eerste en ENIGE originele geauthenticeerde nulargumenten `incus_qualification_acl_revoke` leverde `unavailable`. Eigenaar read-only: oorspronkelijke serviceversie/hardening en socket behouden, Incus ACL exact basis, root-ledger ABSENT, root-journal `RMCP520_ROOT=DENIED reason=runtime`, geen root DURABLE/SEND, MCP-journal `stage=socket_unavailable`, audit `unavailable`. Tweede fysieke read-only boundary-inspectie bevestigt exact gepinde bron/unit, policy/helper, cgroup, userns-maps, status/stat/comm en ledgermap correct in **host root-context**; inspectie binnen de kortlevende systemd-sandbox **NIET bewezen**. De generieke `runtime` is daarom niet gelijk aan een bewezen oorzaak/syscall; geen herhaling van dezelfde MCP-aanroep, installaties of ACL-proef.

Gerichte [bron-DRAFT PR #1046](https://github.com/Blacksp1d3r/runner-mcp/pull/1046): minimale, enumerated pre-ledger fasecodes in oorspronkelijke root-executor, zonder exceptiontekst/geheime paden of veiligheidsversoepeling. Versievoorstel 0.1.189 onder bestaande release-reservering, geen root-service-update of live oproep. Exact-head CI/independent review en precieze host-root actor update/hersteladmission vóór enige deploy. Echte Incus-grant/revoke vereist aparte toestemming. [#520 hostbewijs](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7061028795). #520 OPEN.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=14c2fbbfa76dc20ec54711ad662ba0815225829a0889993eb7894eeb316a07af bytes=1244 -->
## 2026-11-21 — #520 fysiek Runner-MCP 0.1.188 SERVING; oorspronkelijke client nog niet aangeroepen

**Originele owner-operatorbewijs:** `RMCP520_0188_STAGE=PASS_INACTIVE`, `RMCP520_ACTIVE_ORIGINAL_0186=UNCHANGED` (tijdens stage), `RMCP520_ROOT_SOCKET=RETAINED`, `RMCP520_0188_CUTOVER=PASS`, `RMCP520_0188_NEW_PID=NEW_SERVING_GENERATION`, `RMCP520_0188_NNP_AND_CAPS=PASS`, `RMCP520_0186_DROPIN_ROLLBACK=RETAINED`, `RMCP520_0185_RECOVERY=RETAINED`, `RMCP520_EXISTING_INCUS_ACL=UNCHANGED`, `RMCP520_ORIGINAL_CLIENT_ACK=NOT_ATTEMPTED`. Nieuwe code 0.1.188 en host root socket zijn **fysiek geïnstalleerd**, niet nogmaals installeren of reeds geldige activatiecontroles herhalen. De laatste serving PID is NEW_SERVING_GENERATION zolang fysiek opnieuw gebonden aan dezelfde generatie. Echte originele authenticated no-op, ledger/journald en private MCP-audit zijn nog OPEN. Een privé one-shot acceptatiebestand is **alleen lokaal samengesteld/syntactisch gecontroleerd**, nooit op origineel uitgevoerd; dit is geen hostrecovery/ACK-bewijs. Geen echte ACL grant/revoke zonder tweede toestemming; Q7/A7/six guests onaangeroerd volgens operator. [Canoniek](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7060697238). #520 OPEN.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=e25375c0c2bea2aa2c5c193c973a8853c9aacd253de47703e12937c2008f0241 bytes=2826 -->
## 2026-11-21 — #520 fysiek beperkte root-socket geinstalleerd, service-update nog niet

De originele eigenaar rapporteert `RMCP520_ROOT_INSTALL=PASS_SOCKET_ONLY` na correcte host-/proces-/rollback-/helper-/ACL-preflight op de werkelijke doelservice. Een vaste root-owned systemd-socket en eenmalige executor zijn geinstalleerd; originele Runner-MCP-service bleef op eerder bewezen 0.1.186, bestaande Incus-helper/ACL en overige gasten zijn niet gewijzigd. De public main-bron 0.1.188 is gemerged op `b987b22ea071ac969330edf95568d4b14409ad06` na officiële exacte CI. *Nog niet fysiek geactiveerd of door originele client geattesteerd*: 0.1.188 same-unit cutover, geauthenticeerde `already_restored`, root-ledger/ACK, DENY/replay en rollback/reboot. De eerdere 0.1.185 herstelkandidaat blijft behouden (rollback niet geoefend). Operator heeft een eenmalig PRIVÉ-bestand voor hergebruik officiële install.sh en bestaande kandidaat/drop-in; geen tweede updater of auth. Tijdelijke ACL grant/revoke vereist afzonderlijke tweede toestemming. #520 OPEN. [Actuele issue-evidentie](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7060609513).

**#520 — 21 november 2026:** eigenaar heeft de nieuwe beperkte root-owned systemd-socket/executor-installatie op AF-SVC-0003 **voorwaardelijk goedgekeurd**, uitsluitend na geldige proces-/bron-/herstelbinding en hostcanary. Dit is GEEN toestemming voor tijdelijke Incus-ACL-grant of een generieke root-/sudo-omweg. Eerder aangetoond 0.1.186-executable- en bronbewijs voor originele PID106731 wordt hergebruikt zolang dezelfde procesgeneratie geldig blijft; de laatste doelreadback heeft PID106731/startticks 75515291. PR #1040 is met upstream #866 geïntegreerd (merge-clean) en official Python3.12 5082/5082 + Ruff zijn op de vorige head geslaagd, maar exacte volledige CI faalde op uitsluitend een lege EOF-regel in een nieuwe synthetische test; deze commit verwijdert die regel. Root-installatie, originele MCP-ACK en rollback NIET UITGEVOERD. Nieuwe CI op deze head vereist; #520 OPEN.

**#866 aanvulling 2026-11-20:** bron-regressie PR #1041 MERGED, zes exacte PR-CI-checks PASS; rollback van derde rol herstelt *huidige* vierrollen-cronprestate, niet de originele zesrollenback-up. Originele agent-bus-run heeft eigenaar/private-state binding PASS en lokale receipts/outbox=0 op meetmoment. Maar start kiest steeds een nieuwe `consumer_id` en de bestaande consumer-lease kan opvolger tot bestaande expiry (configureerbaar 1–3600 s) weigeren; relay claim-/controlstatus + veilige quiesce/fence NIET geattesteerd. Verbonden andere Runner-MCP-status (v0.1.88, relay unknown) is geen origineel bewijs. Derde live cutover NIET GEAUTORISEERD; 2/6 fysiek ongewijzigd. [Canoniek #866](https://github.com/Blacksp1d3r/runner-mcp/issues/866#issuecomment-7045564087).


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
<!-- doc-memory-backup/v1 sha256=5227873a3cad78a9c0f4a35b1c1e3e6de2ffe77555f00e08d6001e47228c39c7 bytes=1271 -->
## #520 — 2026-11-20: root-side Incus-revoke socketkandidaat, uitsluitend bron

- Originele AF-SVC-0003: 0.1.186/NNP=1 met hostroot ongemapt in service-userns; vaste root-only Incus-helper en basis-ACL blijven ongemoeid. De afzonderlijke A7-rootactor heeft geen bewezen Incus-aanroepgrens. **Bestaande geschikte executor NOT_ATTESTED.**
- [Draft PR #1040](https://github.com/Blacksp1d3r/runner-mcp/pull/1040): kandidaat 0.1.188 vervangt in-service sudo/root-stat door één parameterloze AF_UNIX-aanroep. Niet-geïnstalleerde systemd-socket/root-executor-template, SO_PEERCRED + vaste user-unitcgroup, verzegelde bestaande helper, fsync PENDING/PASS replay-ledger, begrensde journald-/MCP-ACK-correlatie en synthetische regressies. **SOURCE ONLY; CI en review nog kwalificeren.**
- **STOP privilegegrens:** geen nieuwe root-installatie, unit/socket/ledger, sudoersaanpassing, service-cutover of tijdelijke Incus-ACL zonder afzonderlijk eigenaarsbesluit. Volgende stap: gerichte exact-head tests en review, dan onafhankelijk installatiereview/toestemming, hostcanary, originele authenticated MCP no-op en apart geautoriseerde grant/revoke + rollback. #520 blijft OPEN; [canonieke opdracht](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7044318943).


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=97beff9ce77f453f855ac4f6a18a11602b4e315b28cad5b6e4be959f739a5e5d bytes=1062 -->
## 2026-11-20 — #866 M6 status: source 0.1.187 MERGED; live 2/6 ongewijzigd

[PR #1037](https://github.com/Blacksp1d3r/runner-mcp/pull/1037) is na zeven geslaagde CI-checks gemerged op `main 277f7cfdcea3e31477c9350f15b0c357f2304283`. Pure read-only mixed-modebeoordeling ondersteunt nu expliciet herkende eerdere systemd-peerrollen en wijst dubbele cron/systemd-claims, onbekende peerwaarden en inactieve voorgangers af; nooit actuation/reconcile-authority. **Niet live gedeployed**; originele rolverdeling blijft twee user-systemd en vier cron volgens vorige onafhankelijke hostreadback. Agent Bus heeft duurzame receipts/outbox, maar een onderbroken in-flight claim kan `RECOVERY_REQUIRED` opleveren: voor een derde rol is idle claim/lease en terminale ACK vooraf vereist, met Q7/A7-eigenaarscoördinatie. Topology heartbeat blijft WAIT op bestaande tunnel-healthbinding. Nog NIET GETEST: nieuwe notificatie-ACK, fysiek reboot en uitgevoerde rollback. [Fysieke M5 en M6-bewijs](https://github.com/Blacksp1d3r/runner-mcp/issues/866#issuecomment-7043920738).


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=c7ac2758f7bf3423e90fc1d909219977793f7ea358a7ca87900ed5c65969f34c bytes=1506 -->
## 2026-11-20 — #520 original live Runner-MCP 0.1.186, manual cutover PASS

- Exact merged candidate `9d393c06599d57093d8d02035ecd973052abbf9b` was independently installed in a distinct inactive 0.1.186 slot, then operator activated the **same** original LAB Runner-MCP user-systemd service with original listener and NoNewPrivileges preserved. The physical receipt reports `RMCP186_CUTOVER_PREFLIGHT=PASS`, `RMCP186_ROLLBACK_COPY=PASS`, `RMCP186_ACTIVE_VERSION=0.1.186`, `RMCP186_NEW_PID=106731`, `RMCP186_SERVICE_AND_PORT=PASS`, `RMCP186_NNP_PRESERVED=PASS`, `RMCP186_OLD_RELEASE_RETAINED=PASS`, `RMCP186_ROLLBACK_READY=PASS`, `RMCP186_CUTOVER=PASS`, `RMCP186_MCP_CALL_EXECUTED=FALSE`, `RMCP186_HELPER_CALLED=FALSE`. Prior 0.1.185 slot and byte-identical unit rollback copy retained; rollback NOT exercised. Canonical AIfordable AF-SVC-0003 topology update source PR AIfordable #924. [Physical owner proof](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7031772104).
- **Next:** at most one original-client authenticated `incus_qualification_acl_revoke` no-op on the serving 0.1.186 process, only after confirming existing three-row base ACL and owner negative access. Correlate one fixed `stage=admission detail=...` service journal record, preserving identical caller result. No rereun of standalone owner-user lstat PASS, no new sudo privilege path or systemd relaxation. The transport is still `unavailable` unless physical outcome proves otherwise; no VM/ACL mutation claimed.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=fe0dc9cd6d75caec66b7b9fd04c1efb5617350466c04bc4f010b6725e6e51f7c bytes=1291 -->
## 2026-11-20 — #866 M5 operationeel afgerond: systemd 2 rollen, cron 4 rollen

**VOLTOOID op originele host:** na de eerste `github-watcher` is ook de bestaande `completion-watcher` door de eigenaar als exclusieve systemd-user-rol geactiveerd, met hergebruik van de oorspronkelijke lock; 265 notificatieledgerregels onveranderd en beschermde vijfrollenrollback bewaard. De operator rapporteert `M5_CUTOVER=PASS_MANAGER_TRANSITION`, `M5_NEW_ROLE_ACTIVE_WITH_LOCK=PASS`, `M5_NEW_ROLE_BOOT_ENABLED=PASS`, `M5_PREVIOUS_WATCHER_UNCHANGED=PASS`. Een onafhankelijke read-only cgroup/procesmeting bevestigt één proces onder elk van beide systemd-user-rollen. Resterende 4 cronrollen: server, topology-heartbeat, agent-bus-worker en fabric-agent-qualification. De twee laatste exec-en naar Runner-Fabric en hebben elk één proces (aanvankelijke nulmeting met verkeerde argv was vals). Topology-attestatie blijft afwezig wegens aparte legacy-tunnel zonder healthbinding. **NIET GETEST:** nieuwe notificatie-ACK, daadwerkelijke rollback, host-reboot. Niet al de vier overige rollen migreren zonder eigen functionele basis/werkgrens. Bestaande #866 bevat volledige fysieke ontvangst en Foutmuseumcorrectie. [Receipt](https://github.com/Blacksp1d3r/runner-mcp/issues/866#issuecomment-7031767899).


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
<!-- doc-memory-backup/v1 sha256=f08c076e0db3295e6c9f5e9a6bd574538c39b0da32b6578ebc9b4632dd14011c bytes=1841 -->
## 2026-11-19 — #520 ORIGINAL LAB same-service Runner-MCP 0.1.184 CUTOVER PASS; OS managed-helper authority WAIT

**Physical original-target, operator-attended receipt:** the existing Runner-MCP service `AF-SVC-0003` was first bound to its genuine 0.1.38 installed source and original process generation; 0.1.184 was staged separately from exact merged commit `0c252eb8202f35c70d51aba155fb959d33c5b10b`. Independent owner checks confirmed successful installer, clean dependency check, staged 0.1.184 and unchanged earlier service. The existing same-unit user-systemd drop-in was switched once, with byte-identical 0.1.38 rollback configuration and old candidate retained. **Physical operator receipt:** `RMCP520_CUTOVER_PREFLIGHT=PASS`, `RMCP520_ROLLBACK_COPY=PASS`, `RMCP520_ACTIVE_VERSION=0.1.184`, `RMCP520_SERVICE_AND_PORT=PASS`, `RMCP520_CUTOVER=PASS`, `RMCP520_OLD_RELEASE_RETAINED=PASS`. Original PID changed and original listener was preserved. See [#520 real-owner receipt](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7017588782). **Do not repeat staging/installer/cutover or #999.** No independent signed in-memory provenance or exercised rollback claimed.

**Remaining #520 gate:** the pre-existing exact root-only 0.1.183 helper and private policy stay installed; **exact-command OS sudoers admission is NOT YET installed/attested** and 0.1.184's new authenticated `incus_qualification_acl_revoke` managed original-client tool no-op, negative access evidence and durable requester result/ACK are NOT ATTESTED. Next owner-attended action: only the fixed exact sudo policy with independent visudo, original service-owner and rollback checks, then an authentic original-client same-service call. Preserve unrelated A7/Q7/Agent Bus and Incus instances; never create a new privilege gateway. #520 stays OPEN.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=b014cf426aa8453eaf9c3f18d6d2338b0037e7896d569b3d0b706cbba070e617 bytes=1977 -->
## 2026-11-19 — #520 original root helper INSTALLED/no-op PASS; managed tool SOURCE MERGED 0.1.184

**Real original LAB operator receipt:** SHA-pinned root-only fixed helper and root-private host-bound policy now independently `INSTALLED=PASS`, `BOUND=PASS`; actual fixed no-op `PASS:already_restored`, socket unchanged, ordinary service account access DENIED and the serving Runner-MCP generation UNCHANGED. Exact ACL remains ordinary base only; no Incus guest or privileged grant created. Full bounded [#520 operator receipt](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7015845039). One-off operator invocation is NOT a working remote managed call and does NOT attest real grant revocation, crash/power-loss recovery or machine-A7 deployment.

**Next merged source slice:** [PR #1027](https://github.com/Blacksp1d3r/runner-mcp/pull/1027) release `0.1.184`, `0c252eb8202f35c70d51aba155fb959d33c5b10b`: existing authenticated MCP server gains one strictly parameterless, audit-logged revoke-only route to the fixed installed helper using existing OS `sudo -n` with immutable argv, explicit unavailable when exact OS authority is missing. Verified official HEAD [Runner-MCP validation #44572682228](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/44572682228) SUCCESS (5,016 tests/Ruff/tool catalogue 108/disposable Linux/demo/wheel), [Clean Ubuntu #44572682481](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/44572682481) SUCCESS, [attribution #44572682396](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/44572682396) SUCCESS; main source/metadata readback PASS. **Not live:** original serving MCP unchanged and exact-command OS permission not attested/activated. #520 remains OPEN for qualified same-host runtime update under existing owner/A7 process, exact restricted OS permission, real original-client no-op/negative result and recoverable rollback. No alternate relay/auth/controller, Q7/A7 takeover or RF999 guest re-run.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=1d8f071d86e9986576d1016d45dd0e5ba73523d07e56aee38984f21c39b29f09 bytes=1145 -->
## 2026-11-19 — #520 source correction 0.1.183 merged; original LAB ACL EXACT_BASE

Existing [PR #1025](https://github.com/Blacksp1d3r/runner-mcp/pull/1025) is **MERGED** as `0.1.183`, `b8a87c5fb896fb986c6c75e657cfdc646ec7b949`; exact-head official validation, clean Ubuntu and attribution all **SUCCESS**. The root-only standalone helper now validates precisely the same three base-ACL entries independent of line order, still rejecting any mask, duplicate or named user/group; tests cover false-stop and true incomplete-revoke. Original target owner read-only `RMCP520_ACL_CLASS=EXACT_BASE`, user/group count zero, mask absent, owner-write denied; initial order-sensitive `DIFF_STOP` does **not prove ACL mutation**. The root helper and policy remain **NOT INSTALLED**; the active service, Incus and six protected instances were not changed. [Canonical #520 receipt](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7015245739). Next: independent target-only root path, fixed installed source, rollback/negative readback and first-party managed integration; no new controller, privilege surface or further RF999 lifecycle.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=ae45ef660842131b45a5124b4753681e146bd2a110ff442b1c72bc21358dd1f7 bytes=2704 -->
## 2026-11-19 — #520 ACL-cleanup SOURCE MERGED 0.1.182; physical helper WAIT

**Source result:** [Runner-MCP PR #1023](https://github.com/Blacksp1d3r/runner-mcp/pull/1023) merged at `65f9dd9ced24c334e9ada06c830447862af0812a`, release metadata `0.1.182`, standalone standard-library revoke-only root-owned helper and synthetic negative tests. Exact-head [validation #44472071082](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/44472071082) SUCCESS (4,990 pytest, Ruff, disposable Linux, demo, artifact), [clean Ubuntu #44472070913](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/44472070913) SUCCESS, [attribution #44472070910](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/44472070910) SUCCESS. Root policy binds host/service/socket and installed SHA; no worker-venv imports, generic sudo, additional auth, ACL grant or general shell tool.

**Not operational:** no verified installed root-owned executable/policy, no sudoers/MCP integration or real-hardware runtime test, no permission/host/Q7/A7 update. [#520](https://github.com/Blacksp1d3r/runner-mcp/issues/520#issuecomment-7013680678) remains **OPEN**. The independent [RF999](https://github.com/Blacksp1d3r/Runner-Fabric/issues/999#issuecomment-6991707034) physical one-off exact socket-ACL restoration is already PASS and need not be repeated. Next only first-party bounded **installed helper** / current target identity + rollback qualification; no automatic or normal activation inferred from source CI.

**#866 actuele toestand — 2026-11-19:** [PR #1003](https://github.com/Blacksp1d3r/runner-mcp/pull/1003) is **MERGED** als bronversie `0.1.181` op `main aca5ba6059320da3c9dc5f96cca465b14eb232b7`; echte geïsoleerde Linux cron/systemd- en rollbacktesten plus 4.955 pytest PASS, [postmerge validation #44395827050](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/44395827050) SUCCESS. **M1/M2 VOLTOOID; fysieke M3–M6 GEBLOKKEERD/NIET GETEST.** De bestaande Fabric A7 `WholeCrontabState`/`FixedWholeCrontabStateRestore` en zesrollen-herstelcode zijn **SOURCE ONLY**; originele service-owner-restorer, byte-exacte volledige crontab, vorige werkelijk geladen wheel/launcher en onafhankelijke herstel-readback **NIET GEATTESTEERD**. Bestaande [#669](https://github.com/Blacksp1d3r/runner-mcp/issues/669)-eigenaar moet `M3_RESTORER_INSTALL_AND_READBACK` bewijzen, daarna actuele proces-/writer-/monitorbinding en echte taakreceipt + duurzame ACK; zonder dit `M3_RECOVERY=WAIT`. Eigenaars-[#1004](https://github.com/Blacksp1d3r/runner-mcp/pull/1004) blijft DRAFT op oude versie; originele zes cronrollen, systemd, A7, productie niet gewijzigd. Zie [#866](https://github.com/Blacksp1d3r/runner-mcp/issues/866).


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
<!-- doc-memory-backup/v1 sha256=7898a3ed3fab012dbfa67840e99159bc8ddf15666f02637f539529d29877a5fd bytes=2781 -->
## 2026-11-09 — #341 v0.1.157 jobgebonden hersteltransactie, eigen kernel-lock: SOURCE/CI MERGED

- **BEWEZEN SOURCE:** [PR #967](https://github.com/Blacksp1d3r/runner-mcp/pull/967) exact head `e970216b4259c43d55527d8de071ad93e2513f9e`; exact 3 officiële headworkflows **SUCCESS**: [validation 42660259230](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/42660259230) (Ruff, 4.734 pytest PASS, systemd-isolatie, release-reservering, volledige vijfminutendemo en pas daarna PR-kandidaatartifact), [clean Ubuntu 42660259218](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/42660259218) en [attributie 42660259310](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/42660259310). Squash **MERGED** `b024cb565954f652ccd23c47a9f3a422210c2526`; originele `main`, 0.1.157 en de exacte `clear_transaction(job_id=job_id)`-bron onafhankelijk herlezen. Main-push validation `42660934680` was IN PROGRESS op laatste controle, attribution `42660934681` SUCCESS. Geen actieve hostinstallatie afgeleid uit GitHub.
- **OORZAAK/FIX:** eerdere v0.1.155 `begin_transaction` beschermde tegen writer→writer-overschrijven, maar oude `clear_transaction()` kon na een stale-check de *nieuwe* jobtransactie wissen. Bestaande ene recoveryfile blijft eigenaar; BEGIN en CLEAR delen nu dezelfde permanente private Linux `flock`, met 0600/eigenaar/inode/no-follow/geen hardlink, fail-closed bij lockconflict/ontbrekende ondersteuning. CLEAR eist de oorspronkelijke 32-hex `job_id`; drie bestaande managercallers aangepast. Geen tweede updater, journal, timer of privilegepad. Negatieve concurrerende- en procesexit-tests PASS. [Bestaand Failure Museum](../docs/failure_museum/RMCP_SELF_UPDATE_TRANSACTION_REPLACE_RACE_20261107.md).
- **OORSPRONKELIJKE FYSIEKE RUNTIME OPEN:** `github-runner` serving Runner-MCP is historisch 0.1.88; #669 live wheel en hostherkomst nog niet volledig bewezen en **0.1.157 niet fysiek geïnstalleerd/geactiveerd**. A6 #942 onafhankelijk off-target journal/targetverlies, A7 #943 echte offline eenheidscampagne/herstel, en dezelfde campagne originele-client digest+ACK blijven eigen toelatingspoorten. Geen Claude/Qwen/SQL/Nginx/Black/VM-serviceactie in dit spoor.
- **PARALLEL AFGEROND, HERGEBRUIKEN:** AIfordable main `a77e6c331522c3b2c27cf878059d95c6502238df` CI `42657812447` SUCCESS activeerde bestaande staging workflow `42658567746` **SUCCESS** op `github-runner`, aparte 18120 A6-anonieme route-denials PASS. Dit was **geen** live SQL 8020- of Nginx-A6-activatie. Originele Nginx owner read-only PASS met actuele A6-routes nog afwezig; static historische SQL PID-pin in stagingcontrole gaf `RELEASE_READINESS=WAIT`, geen werkelijke servicestoring. [AF-585 bewijs](https://github.com/Blacksp1d3r/AIfordable/issues/585#issuecomment-6746146742).

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=7ab45c7a6dca1f8c2aa052958ac5f632751d1026a6632ccf901bfbb23abd8b52 bytes=2645 -->
## 2026-11-07 — #341 hersteltransactie kan andere updater niet meer overschrijven: v0.1.155 SOURCE/CI MERGED

- **ACTUELE HOOFDBRANCH SOURCE**: [PR #964](https://github.com/Blacksp1d3r/runner-mcp/pull/964) exact PR-head `3aac20c8b8425c5fbde2e51fe57335ed2a92b8f3`, guarded squash MERGED `ecb5a52d3b6517c0787cbf2eafa924ca6ffcc2df`; zelfde SHA + versie `0.1.155` en gewijzigde `SelfUpdatePackageInstaller.begin_transaction` op originele GitHub `main` onafhankelijk herlezen. [Validatie 42358658671](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/42358658671) all 5 applicable jobs SUCCESS: Ruff/full pytest, echte disposable systemd, releaseversie-reservering, volledige vijfminutendemo, pas daarna immutable PR kandidaat-artifact ID 13568961752; [clean Ubuntu 42358658676](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/42358658676) SUCCESS, [commit-attributie 42358658624](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/42358658624) SUCCESS. 7/7 CI-controles SUCCESS. Main push validatie [42358919769](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/42358919769) **IN PROGRESS** op laatst gecontroleerd moment; geen terminal claim.
- **OORZAAK/OPLOSSING**: bestaande `begin_transaction` controleerde vooraf op afwezigheid maar gebruikte vervolgens `os.replace`; een tweede updater die tussen die twee stappen zijn herstelinformatie publiceerde, kon overschreven worden. De bestaandezelfde-map-transactie wordt nu atomair met `os.link(..., follow_symlinks=False)` gepubliceerd. `os.link` conflict/ongeschiktheid = FAIL CLOSED zonder `os.replace` fallback. Alleen de eigen .tmp wordt verwijderd; bestaande bestands-`fsync` en oudermap-`fsync` en 0600 blijven behouden. Twee nieuwe negatieve regressies: volledig geldig concurrerend record blijft byte-identiek en een niet-ondersteunde atomic-link faalt zonder nieuwe transactie. Geen tweede updater of scheduler.
- **FYSIEK NIET GEACTIVEERD**: actuele originele host `github-runner` Runner-MCP is volgens laatste onafhankelijk fysieke meting 0.1.88, dus nieuwe source-versie 0.1.155 is niet daarop geïnstalleerd. #669 originele ingeladen wheel/source/herkomst, #341 onafhankelijke rollback, Fabric A6 #942, fysiek autonome Black A7 zesrollen-herstel #943/#1650 en echte campagnegebonden oorspronkelijke-client terminal result + durable ACK blijven open. Black bestaande gast UUID, `ephemeral=false`, RUNNING is read-only PASS; dat bewijst géén zesrollenactivering. Claude/Qwen/SQL/producerende diensten en hostprocessen niet gewijzigd. Ed25519 blijft uitgesteld. Issuebewijs [#341](https://github.com/Blacksp1d3r/runner-mcp/issues/341#issuecomment-6704952029).


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=10582f16ea927dd242f359d419fa712970220a74f5731c4cd40725cec71b21c1 bytes=1362 -->
## 2026-11-07 — #662 v0.1.154 exact-head CI PASS, MERGED; original host-update blijft STOP

- [PR #963](https://github.com/Blacksp1d3r/runner-mcp/pull/963) head `47c437242e3f8074b7987f21a3804f1a174b7c6f` exact **7/7 CI SUCCESS**; squash MERGED `d58a4c685dd2468338ea3efc41d96c78261a7d54` (main en `.github/workflows/validation.yml` onafhankelijk teruggelezen). Originele `release-artifact` heeft nu `needs: [validate, demo-smoke, disposable-systemd-user]`; geen extra workflow/updater. Main postmerge validation `42353688456` was **IN PROGRESS** bij observatie, dus nog niet terminal bewezen.
- Connected `runtime_status` blijft `0.1.88`, `self_update_ready=false`, geen originele-host/active-loaded-wheel-bewijs #669. Bestaand fysiek geïsoleerd 0.1.88 herstel/import #943/#1650 PASS blijft herbruikbaar, maar fysieke zelfstandig geïnstalleerde/boot-persistente zesrollen-A7 op Black guest ontbreekt, A6 #942 onafhankelijke journal/hostuitval onbewezen en originele-client result+ACK niet uitgevoerd. `fabric_external_target_inspect` gaf alleen `INVALID_ARGUMENT`, geen aanvullende hostautoriteit; geen update, Qwen/Claude/SQL/service mutatie. Zie [#341](https://github.com/Blacksp1d3r/runner-mcp/issues/341#issuecomment-6704253024) en [Fabric #924](https://github.com/Blacksp1d3r/Runner-Fabric/issues/924#issuecomment-6704253364). ED key blijft uitgesteld.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=d374f6a161c54f6020965f86343d995a2d852f2f8d8b22203287418411bfc481 bytes=1142 -->
## 2026-11-07 — #662 v0.1.154 kandidaat: artifactjob afhankelijk van bestaande demo en systemd

- Bewezen #962 v0.1.153: exact-head 7/7 PASS; source main `f79f07e27b5af1d97c7019f298e42c5275af85f9` validation `42351865566` **SUCCESS** nadat docs main push `ffdf4fc9321e078341a6324f01caad77dacd9508` gestart was; kandidaat `runner-mcp-candidate-0.1.153-f79f...` artifact ID `13566306042` aanwezig, niet verlopen. Actieve main-runs worden niet meer geannuleerd.
- Werkpunt: `release-artifact.needs: validate` kon nog een kandidaat uploaden voordat demo/systemd gedaan waren, zoals eerdere CANCELLED main run 0.1.152. Branch `fix/662-gate-candidate-on-complete-smoke-20261107` wijzigt uitsluitend `needs` voor bestaande `release-artifact` naar `[validate, demo-smoke, disposable-systemd-user]`; versie 0.1.154 vier manifesten, nieuwe statische regressietest. **PR-head CI/merge NIET bewezen.**
- Separaat: owner-autoriteit #669, rollback #341, Fabric A6 #942/A7 #943 en echte oorspronkelijke-client result+ACK ontbreken. Verbonden 0.1.88 blijft zonder actieve wheel/host bewezen; géén install, rollback, ED key of Qwen/Claude/SQL-wijziging.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=8e53068f5406c8aa4c5ecb02cc205fa684546c4d26f26ffd18a44af04c4bc4ee bytes=1163 -->
## 2026-11-07 — #662 v0.1.153 CI-cancellation-fix MERGED; fysieke 0.1.88 onveranderd

- PR #962 exact head `aa39aa72e65abc9e8be27d9672d5ce8c9e15e530`, **7/7 GitHub CI SUCCESS**: validation `42351656313` Ruff+4708 pytest PASS/artifact/systemd/demo/reservering, Ubuntu `42351656367` en attribution `42351656262` PASS. Merge `f79f07e27b5af1d97c7019f298e42c5275af85f9` en main readback PASS. V0.1.153 vier release/discoverybestanden gelijk.
- Bestaande `.github/workflows/validation.yml` en `commit-attribution-policy.yml` beperken automatische cancel nu tot pull requests. Dit voorkomt de op GitHub bewezen v0.1.152 source-run CANCELED-after-artifact door docs commit. **Nog geen onafhankelijk live bewijs** van nieuw source-run-retentie-eindresultaat op main; docs-opvolgcommit dient hiervoor als concrete check. GitHub kan nog wachtende runs vervangen, dus dit is geen per-commit totaalgarantie.
- Connected v0.1.88 `self_update_ready=false`, originele actieve wheel #669, owner CI/source/host pins, A6 #942, echte offline A7 #943, oude startbare rollback #341 en oorspronkelijke-client durable ACK nog HARD WAIT. Geen installatie of Qwen/Claude/SQL-wijziging.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=1dc14ad18b99ae9306c6b4d44801542c297710f31998793443c41b8f82b18f20 bytes=1391 -->
## 2026-11-07 — #662 source 0.1.153: cancel-in-progress op main veroorzaakte incomplete source push

- **Geverifieerde GitHub-registratie:** v0.1.152 code merge `4155e7f7219139603a167dbaa72abb84694c749b`, main validation `42351052147` = CANCELLED (Ruff/pytest en artifact job SUCCESS; vijfminutendemo CANCELLED), main artifact `runner-mcp-candidate-0.1.152-4155e7f7219139603a167dbaa72abb84694c749b` ID `13565557686` EXISTEERT/NOT EXPIRED. Volgende louter documentatiecommit `5220b3e7097b1ebb480a6d0c7e31461944df874d` main validation `42351240774` SUCCESS. Vóór correctie konden nieuwe main pushes oudere source main-CI annuleren; artifact bewaard is GEEN volledig main-run bewijs.
- Op eigen branch `fix/662-preserve-main-release-ci-20261107`: reeds bestaande `.github/workflows/validation.yml` en `commit-attribution-policy.yml` hebben `cancel-in-progress: ${{ github.event_name == 'pull_request' }}`; PRs behouden latest-only, main-pushes worden niet voortijdig afgebroken. Test inspecteert beide bestaande groepen; bronversie kandidaat 0.1.153 alle vier metadata. **Nog geen exacte PR-head CI/merge.**
- Live target `github-runner` 0.1.88 geen geattesteerde actieve wheel #669; autonome update/on-site rollback blijft STOP totdat A6 #942, A7 #943, owner CI/hostpins, vorige baseline en authentieke oorspronkelijke-client result+ACK bewezen zijn. Qwen/Claude/SQL ongemoeid, ED later.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=b432d3d8393583d07a9ba2fad8217a4b755d4a77cf568b0b3697646eb715916c bytes=1182 -->
## 2026-11-07 — F30 #341 0.1.152 MERGED, full CI PASS; fysieke originele host blijft NIET GETEST

- [PR #961](https://github.com/Blacksp1d3r/runner-mcp/pull/961) definitief gemerged `4155e7f7219139603a167dbaa72abb84694c749b` vanaf exact geteste head `ef54623fb6062f18b000345eb0ea68750cb4f10e`; **7/7 GitHub CI SUCCESS**, `42350814697` Ruff + **4707 pytest PASS** + release-reservation + disposable systemd + artifact + demo; `42350814668` clean Ubuntu, `42350814756` attribution SUCCESS. Alle vier versie/discovery-bestanden 0.1.152.
- Drie `stage_local_bundle`-checks gebruiken dezelfde bestaande ZIP/METADATA/RECORD-validator als `local_readiness`; synthetische invalid wheel + repinned SHA256SUMS bestaande en nieuwe stage weigeren. Geen nieuwe updater/installer, geen productieactie.
- Verbonden oude 0.1.88 bevestigt `reply_source_host_verified=false`, `active_artifact_digest=null`, `self_update_ready=false`; dit is GEEN originele `github-runner` live wheel attestation #669. Owner-approved bron/CI/hosttrust, A6 #942, A7 boot/no-network #943 en bestaande startbare baseline #341 plus authentieke original-client ACK nog GEBLOKKEERD. Geen Qwen/Claude/SQL/server-mutaties.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=1cb946256dc9e6f7f244901ffc0f62b5a4130971e3eb516e8d1fc7cffddccfcd bytes=1325 -->
## 2026-11-07 — F30 #341 stage_local_bundle/readiness integriteitsverschil in BRONKANDIDAAT 0.1.152 aangepakt

- Bronbasis `47b83a134b515e78acb72ed93715ff5ae6cc51ea` (0.1.151 met final push CI `42311759743` validation **SUCCESS** en `42311759784` attribution **SUCCESS**). Nieuwe branch `fix/f30-341-stage-local-record-consistency-20261107` bevat de drie nog ontbrekende `verify_wheel_records=True`-aanroepen in bestaande `FabricUpdateManager.stage_local_bundle`: bij eerder opgeslagen target, na builder vóór NOREPLACE en na promotie. Zo kan de bestaande stage-status niet `bundleReady=True` melden over een rehashed corrupte wheel wanneer `local_readiness` die al zou weigeren.
- Negatieve pytest fixtures: bestaande bundle eerst geldig, dan wheel+SHA256SUMS herpinnen; valide oude SHA-check, fout `fabric_bundle_integrity_failed` zonder netwerk of stage-mutation. Tweede builder-fail-closed op herpinde corrupte wheel. Alle vier source/discoverybestanden naar 0.1.152. **CI/merge nog NIET GETEST.**
- Externe originele 0.1.88 runtime en doelhost #669 niet onafhankelijk geattesteerd voor geladen wheel; echte A6 #942, A7 #943 autonomoom offline restore, owner/CI-policy, oude startbare baseline #341 en echte originale-client ACK blijven fysiek GEBLOKKEERD. Geen service, SQL, Qwen, Claude, Fabric, ED key veranderd.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=de320d85bf0e58649dc33e971446af0ac223ebb917dc39b93be0e98d25bc73e1 bytes=1487 -->
## 2026-11-07 — F30 #341 PR #960 v0.1.151 SOURCE/CI VOLTOOID; originele uitrol nog WAIT

- **MERGED** [PR #960](https://github.com/Blacksp1d3r/runner-mcp/pull/960) als `22624dbf42c63f6b57d2161eaf88f6050128a6bd`, exacte PR-head `920dcf884b0d00c8149464371f867ca5d19a122e`, 7/7 CI SUCCESS: `42310895233` Ruff+4705 pytest PASS, release-reservering, gebouwde distributie, echte disposable systemd en vijfminutendemo; `42310895135` Clean Ubuntu SUCCESS; `42310895172` Attribution SUCCESS. 0.1.151 in pyproject, server.json, glama.json en `__version__`.
- Bestaande lokale Fabric bundle-admissie herleest nu dezelfde reeds aanwezige ZIP/METADATA/RECORD-parser na eerdere complete NOREPLACE custody en vóór lokale preflight; veranderde ZIP plus herberekende SHA256SUMS wordt niet geaccepteerd. Geen codewijziging externe GitHub Actions updater of rollback; geen nieuwe tool, controller of ED-key.
- CI-eerste fouten: ongesynchroniseerde `glama.json` (run `42310389215`), Ruff importvolgorde (`42310508247`), vijf oude ongeldige fake-wheel fixtures (`42310613857`: 4700 pass, 5 fail). Oorzaken opgelost, negatieve resultaten bewaard; Failure Museum vastgelegd.
- **LIVE NIET GETEST/TOEGESTAAN:** Verbonden 0.1.88 bewijst niet de originele `github-runner` loaded wheel/serving generatie #669. Onafhankelijke owner/CI/hostbevoegdheid, startbare vorige release #341, off-target A6 #942, no-network A7 #943 en echte originele-client result+ACK ontbreken. Qwen/Claude/SQL/servers niet gewijzigd.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=867b3bbee39435505386cfa3e07785468a3ec17135ccdac183f734551b78a4a6 bytes=1338 -->
## 2026-11-06 — F30 #341 #959 werkelijke local-readiness keten SOURCE/CI VOLTOOID

- [PR #959](https://github.com/Blacksp1d3r/runner-mcp/pull/959) exacte geteste head `c23f3113b66bd29a5c3646ee2d4eab35530a654f` 7/7 CI SUCCESS: `42308123075` Ruff/4704 pytest PASS + release-reservering, gebouwd artifact, clean demo en disposable systemd; `42308123046` attribution PASS. MERGED als `d49940b8e7116b89d1b139b010c5ed72cb50a8e8` op `main` teruggelezen. Post-merge push validation `42308536584` was bij de laatste observatie nog IN PROGRESS, attribution `42308536537` SUCCESS.
- Bestaande private keyless GitHub Release bytes (synthetisch 5/33/160 assetcases) worden in de bestaande vlakke `local-bundles/<SHA>` via NOREPLACE inactief bewaard; de originele `FabricUpdateManager.local_readiness` verifieert daarop zonder subprocess/installatie. Schijftampering aan BOOTSTRAP, wheel of manifest wordt geweigerd. Geen extra updater/tool/controleplane, geen ED-signing of nieuwe softwareversie: blijft 0.1.150.
- **GEEN LIVE ACCEPTATIE:** originale AF-HOST-0001/AF-SVC-0001 `github-runner` is historisch 0.1.88; geen volledig actief wheel/imported-PID-identiteitsbewijs #669, eigenaar-/CI-/host-policy, werkelijk zelfstandig offline A7 #943/#341 en off-target A6 #942 plus client result/ACK. Geen server/SQL/Qwen/Claude/Fabric-service gewijzigd.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=04e8f35f2629d34bbde887eb70c192d013e5ee75e5dab3f2bb8bb9128779782c bytes=945 -->
## 2026-11-06 — F30 #341 ketentest read-only lokale releaseadmissie gestart

- Gecontroleerd Runner-MCP `main=c9162aedab64a92c291c9847a9ccce5677505944`. #958 is definitief MERGED, PR 7/7 exact-head groen en ook post-merge Validation 42307409919 + Attribution 42307409995 afgerond SUCCESS; geen nieuwe packageversie of serverinstallatie.
- Nieuwe geïsoleerde test op eigen branch hergebruikt uitsluitend `_stage_github_release_inactive_once`, bestaande `FabricUpdateManager.local_readiness` en bestaande wheel/manifest/BOOTSTRAP-validatie. Fictieve 5/33/160 GitHub assets; na opslag gewijzigde BOOTSTRAP/wheel/manifest moet fail-closed; nooit installer/service/rollback. Exact-head CI en PR/merge nog niet bewezen.
- Live verbonden 0.1.88 blijft zonder bewezen originele host en actieve wheel/source. Productie-/fleet-activatie NO; #669/#341/Fabric #942/#943 en echte originele-client ACK blijven hard WAIT. ED productsleutel nog uitgesteld.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=348085fdb633d4ec9ba5c197214a58bee01414437d651430a8bc6e61b6831e9a bytes=1240 -->
## 2026-11-06 — F30 #341 broncode/CI-mislezing opgelost: tijdelijke versus finale opslag

- Exacte GitHub-v0.1.150-code bouwt de kandidaat TIJDELIJK onder `local-bundles/.incoming-<uuid>/source/bundle/<asset>`. De bestaande `_promote_inactive_bundle_noreplace` roept `renameat2(RENAME_NOREPLACE)` aan met **bron `.incoming-<uuid>/source/bundle`** en **doel `local-bundles/<SHA>`**. De FINALE kandidaat heeft daarom terecht VLAKKE assets. De originele 4698 groene tests waren op dit punt correct.
- Mijn eerste PR #958-testwijziging vergat deze exacte promotie en faalde terecht op 4 pytestgevallen (CI 42306368102: 4694 PASS / 4 FAIL). Correctie: originele vlakke layout + extra tests dat de achterblijvende `.incoming-...` geen tweede assetkopie bevat en dat de bestaande `_validate_local_bundle_source` de flat bundel structureel accepteert. De echte `local_readiness`/activatie geeft hierdoor NOOIT zelfstandig productiebevoegdheid.
- Geen nieuw tool, updater, installer of hostwijziging. Wacht op volledige exacte-head CI voor de herstelde PR. Productie staat nog op onvolledig bewezen 0.1.88; #669/#341, Fabric A6 #942/A7 #943 en originele result/ACK blijven harde eisen. ED owner key optioneel pas na auto-updates, Qwen en Claude.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=74932df3fe9ee68f0b1891fa2124253c312b0c2419dbb7a1937c2cc6e0b22f5d bytes=1191 -->
## 2026-11-06 — F30/#341 keyless GitHub-release INACTIEVE storage (v0.1.150 bronkandidaat)

- SOURCE-ONLY: _stage_github_release_inactive_once op dezelfde FabricUpdateManager bezit dezelfde bestaande fixed repo release/tag GETs + individuele asset-ID transport + manifest/ZIP/RECORD, gevolgd door hergebruik van bestaande private _store_verified_inactive_bytes_once (0700/0600 fsync/readback/NOREPLACE). Nieuwe 0.1.150 is geen geïnstalleerde serverrelease. Signed route en Q7 bewaard.
- Geen ED-productiesleutel vereist voor GitHub-providerintegriteit; onafhankelijk eigenaarbewijs/CI-attest/hostbeheerbewijs niet geleverd. manager return download_performed true uitsluitend na volledige bron- en filesystem-commit, maar install_authorized=false, owner_authority_proven=false, rollback_verified=false, original_client_ack=false.
- Brontests 5/33/160, verkeerde commit/release-ID, corrupt asset/wheel/manifest, symlink/permissions/conflict; exacte CI en merge pas na readback. Originele Runner-MCP verbonden 0.1.88 active wheel/host onverified, actions_run_unavailable, dus GEEN productieactie. #669/#341/Fabric #942/#943/ACK blijven hard WAIT. Geen invloed Qwen, Claude, SQL of servers.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=84afb297bd0ab0fd617fd7475b0cb03e7cb0431cdabdeb80043df37436af3ae1 bytes=1055 -->
## 2026-11-06 — F30/#341 Runner-MCP 0.1.149 GitHub SHA full-byte source route; NO ED key

- Verified actual Fabric release on GitHub: workflow-run 42274587598 admit+publish SUCCESS; release 436869142 with 33 assets, exact source/tag SHA 2b62cd5c1305433b04f0c5eaca16c86a20ec18e0. Publication ONLY.
- This Runner-MCP source candidate reuses the existing fixed GitHub two-endpoint release/tag admission, existing pinned asset ID downloader and common full bundle / ZIP METADATA RECORD parser. No signing-key requirement for this provider-integrity route, but NO evidence of independent owner signature, green CI provenance, original host authority, local custody, installation, rollback or ACK. New manager method private only; tested offline synthetic bytes, no real download, no server change.
- Post-review and CI merge still required. Production original host proof #669, Runner-MCP #341, Fabric #942/#943 independent local recovery and same original client ACK remain WAIT. Connected runtime 0.1.88 unproven serving wheel. Qwen/Claude/SQL untouched.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=fff90a49f583e84cd81c6756cdff1fc0adabe2aa4f431fbd3abca3397a9b2437 bytes=1292 -->
## 2026-11-06 — F30 #937 Runner-MCP 0.1.148 bron: verified signed release → INACTIEVE owner-private NOREPLACE stage

- Private managerkandidaat bundelt de vorige `ReleaseAdmission`, geldige eigenaar-gepinde Ed25519 signed-document/signature/key en ALLE volledig gevalideerde assetbytes na exact twee bestaande GitHub metadata-GETs. Bestaande bytes-only-API blijft ongewijzigd; nieuwe interne stage benut ALLEEN de al aanwezige owner-private 0700 `local_bundles_root` en Q7 atomic NOREPLACE. Geen installatie, activatie, systemd of extra downloader.
- Tests gebruiken uitsluitend fictieve Releases, lokale tijdelijke 0700 mappen en 5/33 synthetische wheel-archieven. Onderbreking, ontbrekende body, foutieve signerkey, symlink-root, concurrerend bestaand target fail-closed. Bestaande actieve bundle blijft intact en result-velden install/owner/recovery/ACK staan FALSE. Er is niet echt gedownload van GitHub of op een originele host geschreven.
- **HARD WAIT:** werkelijk onafhankelijk beheerde eigenaarssigner, owner-key/source/release-ID-trustpolicy en automatisch ondertekende Fabric-releasepublicatie ontbreken nog, evenals oorspronkelijke host/wheel #669, herstel #341, fysieke A6 #942/A7 #943 en echte issuer result/ACK. Claude, Qwen, Fabric-runtime, SQL en services niet geraakt.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=89e55971bc7866cc1b36293334797eaa708deab758d5858b202e7053ae08f718 bytes=1206 -->
## 2026-11-06 — F30 #937 Runner-MCP 0.1.147 bron: complete private Release-body → bytebatch zonder tweede GET

- Nieuwe interne `_read_exact_release_snapshot` brengt de bestaande vaste GitHub Release + tag-ref samen als één getypeerd `ReleaseAdmission` plus ONBETROUWBARE description; publieke `release_assets_readiness` retourneert nog exact dezelfde status. Private `_read_verified_signed_release_description_bytes` controleert het signed-roster/v1 exact tegen onafhankelijke eigenaarspins en hergebruikt de reeds aanwezige signed/pinned byte-downloader en volledige WHEEL/RECORD gate.
- Alleen offline gesimuleerde GitHub responses (5/33/160 echte synthetische wheels), foutieve signing/releasepin/GitHub-metadata/onderbroken bytebatch; geen tweede GET, geen providercredentials naar nieuw systeem, geen eigenaar-/hostbevoegdheid, geen echte installer of rollback, geen fysieke data-aanpassing.
- HARD WAIT: echte eigenaarssleutel + onafhankelijk vertrouwde key/source/release-ID, daadwerkelijke Fabric #924 ondertekende publicatie, oorspronkelijke Runner-MCP host #669, #341 recovery, fysieke Fabric A6 #942 en A7 #943 + oorspronkelijke client result/ACK. Fabric/Claude/Qwen/SQL niet gewijzigd.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=e70e299cf3ce1d9d5694a138dfd0affc771f170b275ad278118d760a1781fcda bytes=942 -->
## 2026-11-06 — F30 #937 0.1.146 generieke signed Release-description CONSUMER BRONKANDIDAAT

- Private read-only `src/runner_mcp/fabric_release_body_envelope.py` accepteert uitsluitend een exact Base64 document/signature/public_key-blok achteraan een onbetrouwbare bestaande Release-beschrijving. Bounded 100 KiB body, 64 KiB signed document en 8 KiB notities; strikte canonical Base64/markers. Daarna de bestaande generieke Ed25519 + extern vertrouwde SHA-256 van public key, commit, Release-ID en typed `ReleaseAdmission` voor controle van 5..160 bestaande bestand-ID/groottes/SHA.
- Fabric PR #2061 is de afzonderlijke bronformatter; automatische publicatieworkflow en echte onafhankelijke uitgeverssleutel zijn niet geconfigureerd. Geen tweede downloader, gh-token pad, MCP-tool, inactieve fysieke import of live host-/Claude-/Qwen-/SQL-wijziging. De originele host en rollbackbewijzen #669/#341 + Fabric #942/#943 blijven blokkades.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=390f5d4554d70bebfc86e9e86d9b97e86da1f44a670f7edbadc8754606384e16 bytes=898 -->
## 2026-11-06 — F30 #937 0.1.145 bronkandidaat: signed bytes → inactieve NOREPLACE custody

- BRONKANDIDAAT (CI nog niet bewezen): private _stage_signed_release_inactive_once hergebruikt generieke signed/full-bundle controles en Q7 private root-FD + manager NOREPLACE promotie. Synthetische 5/33 testmappen uitsluitend, geen echte host, activa, Fabric/Claude/Qwen/SQL of tokens geraakt.
- 0700 root/tijdelijke mappen, 0600 bestanden via O_EXCL/O_NOFOLLOW, fsync/teruglees-SHA, bestaande target altijd behouden. Onvolledige .incoming blijft ongewijzigd voor onderzoek. Public install_authorized en owner_authority_proven blijven false; geen nieuwe MCP-exposure.
- HARD WAIT: daadwerkelijk onafhankelijke Fabric #924 signer/key/source/release-ID policy, originele host/wheel #669, recovery #341, A6 #942/A7 #943, originele issuer-result/ACK. Niet verbonden aan manager live tool of start_local.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=e72031bfbd9a822cb296d9dbbca8c3bc08a467a09a73e1608caae676c39563a6 bytes=1708 -->
## 2026-11-06 — F30 #937 bron 0.1.144 exact signed metadata→byteketen MERGED, echte signer/host WAIT

- **VOLTOOID OP BRON/CI:** [PR #946](https://github.com/Blacksp1d3r/runner-mcp/pull/946) v0.1.144 squash `86e63ad461e687c7d9f9176bd4cb10c96eef0fc3` (exact geteste head `b7b8347eb864f823d83d9b0738379e2b9a3f18f4`). GitHub Actions Validation `42240506433`, Clean Ubuntu `42240506547`, Commit Attribution `42240506486` alle **SUCCESS**. Interne, niet als MCP-tool registreerde `_read_verified_signed_release_bytes` verbindt bestaande Ed25519 exact signed roster precheck vóór metadata-GET, dezelfde vaste Release/tag-admission en de bestaande in-memory volledige pinned asset-/manifest-/ZIP-/RECORD-gates. Fictieve Ed25519/5/33 wheeltests en fail-closed signature/meta/partialbytes succesvol. Niets op echte server uitgevoerd.
- **HARD WAIT S2d:** gecontroleerde Runner-Fabric main `fe838d3d85154839d64c01908d969ac146345486`, publisherworkflow bevat nog geen beheerd Ed25519 generiek `runner-fabric/signed-release-roster/v1` + onafhankelijke owner/source/release-ID-pins. Zelfondertekende inputs of GitHub SHA zijn geen productieautoriteit. Geen nieuwe signer, updater of nieuwe credentials aangemaakt.
- **NIET GETEST/GEBLOKKEERD S2e/S3:** nog geen echte GitHub releasebytes via origineel hostaccount, geen eigenaar-private echte signed inactieve custody, actieve source/wheel #669, autonome #341 recovery, fysieke Fabric A6 #942/A7 #943 of originele client result+ACK. `start_local`/`apply` niet ingezet. Geen Claude, Qwen V3, Agent Bus, SQL, systemd/cron, Fabric-runtime of server geraakt door deze chat. [Issue #937](https://github.com/Blacksp1d3r/runner-mcp/issues/937) bevat bewijs en overdracht.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=7b0e70ea410ca774ead7464b21b3c801e4152d09321ff1dfda1759cb3f0255ac bytes=1425 -->
## 2026-11-06 — F30 #937 0.1.144 kandidaat: bestaande exacte metadata en signed bytebatch in één intern codepad

- **BRON IN UITVOERING / exacte CI vereist:** uitsluitend interne methode `FabricUpdateManager._read_verified_signed_release_bytes` preflight eerst de ondertekende generieke Ed25519-roster/pins, roept dan dezelfde bestaande `_read_exact_release_admission` (twee vaste GitHub endpoints) en bestaande 0.1.142 complete pinned-bytebatch/manifest/wheelgate aan; geeft uitsluitend bij alles groen de complete bytes in geheugen terug. NIET aangesloten op publieke MCP tool, bestaande stage, `start_local`, `apply`, rollback of fysieke deployment.
- **SYNTHETISCHE ACCEPTATIE:** bestaande ownerloze testmanager en fake API/asset reader, 5/33 fictieve echte wheel ZIP's en handtekeningen, fail-closed vóór metadata voor foutieve signeer/source/releasepin, fail-closed vóór asset-GET voor gewijzigde metadata, partiële byte-fout zonder resultaat. Nieuwe interne code bewijst niet de onafhankelijke echte eigenaarssigner.
- **HARD WAIT:** Fabric #924/uitgever beheert nog geen geattesteerde generieke `runner-fabric/signed-release-roster/v1` signer plus owner key/source/release-ID. Echte assetdownloading en INACTIEVE ownerprivate custody op werkelijke originele host #669/#341, A6 #942/A7 #943, originele actor result+ACK blijven NIET GETEST. Qwen V3/Claude/Fabric-serverdiensten niet gewijzigd door dit spoor.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=c01a516805d552ef499b6e8f8501bd741b1a1bee76216359916945cf4411ca87 bytes=2103 -->
## 2026-11-06 — F30 #937 source milestones 0.1.142 / 0.1.143 GEMERGED, echte signer en fysiek deploy WAIT

- **SOURCE VOLTOOID 0.1.142:** [PR #944](https://github.com/Blacksp1d3r/runner-mcp/pull/944) MERGED `6b0a3f1a2dca6facec5ae76bbf06f7ae2dfd99f3` (CI geteste head `90a334befff2fcd6910e7dafd4be6b2d6518cc66`), validation `42227959733`, Clean Ubuntu `42227960058`, attribution `42227959888` SUCCESS. Bestaande vaste GitHub `fetch_pinned_asset_bytes` nu in één signed 5..160-asset in-memory batch met extern vereiste key/commit/release-ID, Release metadata match, SHA/size en volledige BUNDLE/SHA256SUMS/ZIP/RECORD-bundlechecks; geen partial return, geen werkelijke download in tests, Q7 onveranderd.
- **SOURCE VOLTOOID 0.1.143:** [PR #945](https://github.com/Blacksp1d3r/runner-mcp/pull/945) MERGED `09a356cde7c94153de7071e0a57b12502c670c0c`, geteste head `4c7ddff07277b4fe0a40b62d7ada42a3565208c6`, validation `42229739315`, Clean Ubuntu `42229739319`, attribution `42229739237` SUCCESS. Bestaande `FabricUpdateManager.release_assets_readiness` houdt exact publiek antwoord en foutcategorieën maar biedt intern hetzelfde twee-endpoint exact typed `ReleaseAdmission` voor hergebruik door toekomstig signed-release-transport. Geen nieuwe API, controller of bevoegdheid.
- **EERSTVOLGENDE HARDE BLOKKADE:** Fabric #924 heeft op gecontroleerde publisherworkflow nog geen onafhankelijk beheerde generieke release-ondertekening `runner-fabric/signed-release-roster/v1`, eigen trust key/source/release-ID. Zelf gekozen signer of GitHub digest is géén authority. S2e echte geautoriseerde download/inactieve stage en S3 fysiek #669/#341/A6 #942/A7 #943/original actor result+ACK blijven GEBLOKKEERD/NIET GETEST. De code is niet op originele host geïnstalleerd. Qwen V3 en Claude volledig onaangeroerd.
- **SESSIEOVERDRACHT:** issue [#937](https://github.com/Blacksp1d3r/runner-mcp/issues/937) heeft exacte merges/tests; de vroegere platformmatige `SESSION_HANDOFF.md` schrijfblokkering uit PR #942 is niet omzeild. Gebruik deze actuele bestaande `CURRENT_STATE` als bron voor het huidige checkpoint.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=ae241f8c0621c63b08c925214db1d690d9a98a01d253b3d1382608bec09a8d6d bytes=1149 -->
## 2026-11-06 — F30 #937 0.1.143 kandidaat: bestaande getypeerde exact Release-admission delen

- **SOURCE IN UITVOERING, CI NOG OPEN:** `FabricUpdateManager.release_assets_readiness` hergebruikt nu `_read_exact_release_admission`, die bij exact dezelfde bestaande fixed-repository GitHub Release- en tag-ref-aanroepen het getypeerde `ReleaseAdmission` retour geeft. Het oorspronkelijke publieke antwoord is exact `admission.public_dict()`; foutcategorieën/twee-endpoint 404-classificatie blijven hetzelfde. Daardoor is straks dezelfde originele assetmetadata bruikbaar voor de al gemergde source-only signed bytebatch v0.1.142 zonder dubbel transport.
- **TESTS:** bestaande metadata-testroute, nieuwe typed ID/files/SHA-assertions, identieke publieke status en geen Downloads/Stage/Apply in een disposable mock-manager; normale full CI nodig voor source-acceptatie.
- **HARD WAIT:** generieke signer-uitgever en operator-pins ontbreken bij Fabric #924. Geen echte release-import/stage/install, serving-host/wheel #669, lokale #341 restore, off-target A6 #942/A7 #943 of original-client ACK bewezen. Qwen V3/Claude/Fabric runtime onaangeraakt.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=3b06a603082d1c98126e89e40f2d1f2b38e20f82354b85c3909ef584a7faf083 bytes=1381 -->
## 2026-11-06 — F30 #937 bron kandidaat 0.1.142: generieke signed assetbatch, volledig gescheiden van Claude/Qwen

- **SOURCE IN UITVOERING, CI nog vereist:** `fabric_release_asset_bytes.fetch_exact_signed_fabric_bundle_bytes` verbindt de reeds gemergede signed roster (#939) + complete bundle (#940) + wheelhouse (#941) met de bestaande individuele vaste-repository downloader. Exact signer/source/metadata verplicht vóór enige asset-GET; alle geretourneerde bytes ook opnieuw op size+SHA256 gecontroleerd; manifest/COMMIT/SHA256SUMS/ZIP/RECORD volledig PASS vóór in-memory resultaat. Geen alternatieve transport-API, credentialbron, stage, `start_local`, filewrite of worker-aanroep.
- **ONLY synthetic:** tijdelijke Ed25519-sleutels, mock asset_reader, 5/33/160 realistische ZIP-wheelbeveiliging, partial read/tamper/identity corruptions. Bronversie 0.1.142 ≠ draaiende/uitgerolde versie. Geen echte bytes, signer, servers, Qwen/Claude, Fabric- of SQL-services gewijzigd.
- **NOG GEBLOKKEERD:** bewijs van onafhankelijke publisher/owner-signer en externe bron/release-policy vanuit Fabric #924; fysieke goedgekeurde originele host- en user-custody #937 S2e, serving-wheel #669, lokale herstelketen #341, off-target A6 #942, offline A7 #943 en originele terminal result+ACK. Bestaande local-bundles NOREPLACE 0.1.141 is bron-groen, maar geen signed Release-installatie.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=e440db9f4ad37a7e5a1837b5f4c1b3dc1a56bcfa84cf23d532b1806b7188896e bytes=1969 -->
## 2026-11-06 — F30 #937 S2e bestaande inactieve stage NOREPLACE BRON VOLTOOID 0.1.141

- **VOLTOOID op bron en exact-head CI:** [Runner-MCP PR #942](https://github.com/Blacksp1d3r/runner-mcp/pull/942) v0.1.141 gemerged als `ebe687b75c1ed7a2979966a43e0fb7e3a97c032f` (geteste head `d57e12c480dcc5edf83677268ec1ca95e3edc4df`). Validation `42221040779`, Clean Ubuntu `42221041071` en attribution `42221041052` **SUCCESS**: Ruff, pytest, version reservation, built artifact, disposable systemd en einddemo. Bestaande Q7, Runner-Fabric-update en historische bundle/slots/transaction blijven intact.
- **Probleem en correctie:** `stage_local_bundle` bouwde al onder de canonieke inactieve `local-bundles`-root, maar gebruikte niet-atomaire `target.exists` gevolgd door `os.replace`. Bron 0.1.141 hergebruikt de bestaande Q7 `renameat2(RENAME_NOREPLACE)` met private root/incoming (0700), nofollow bron/werkmap, owner en verboden schrijfpermissies, en voorkomt zo gelijktijdig overschrijven. Bestaande normale Git-0755-source mode blijft ondersteund; één eerste CI-regressie is gecorrigeerd, definitieve suite groen. Zie bestaand Failure Museum `docs/failure_museum/F30_LOCAL_BUNDLES_NOREPLACE_RACE_20261106.md`.
- **LIVE GEBLOKKEERD/NIET GETEST:** Dit herstelt een bestaande *canonical-source stage*-functie, geen automatisch geautoriseerde generieke GitHub Release-import. Echte onafhankelijke `runner-fabric/signed-release-roster/v1` signer/owner-pin en byteimport #937 S2d/e ontbreken. Exact host/serving-wheel #669/#341, Fabric #924/A6 #942/A7 #943 en originele client-ACK blijven harde fysieke gates. Geen werkzaamheden aan Qwen V3/Claude, active services/servers/tokens/systemd/cron door deze chat.
- **Toolblokkering:** handover/SESSION_HANDOFF-update tijdens oorspronkelijke PR-werkstroom platformmatig geweigerd, niet omzeild; exacte melding en eenmalige readback staan in PR #942. Gebruik deze actuele CURRENT_STATE en issue #937 voor de veilige vervolgstap.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=58dbd4731b982f0437b4c26f17f3056bf592b5f05d3fa1ef9d0e5e7312efaddb bytes=1434 -->
## 2026-11-06 — F30 #937 bestaande inactieve custody-race: bron kandidaat 0.1.141, Claude/Qwen onaangeraakt

- **SOURCE IN UITVOERING (CI/merge nog te kwalificeren):** bestaande `FabricUpdateManager.stage_local_bundle` had een TOCTOU tussen doelmap-`exists` en `os.replace(bundle,target)`, waardoor gelijktijdige makers een nadien aangemaakte lege `local-bundles/<commit>`-directory konden vervangen. Het beperkte herstel hergebruikt de al aanwezige Q7 `renameat2(RENAME_NOREPLACE)` onder root-FD en controleert de private `.incoming-<uuid>`-map op owner/0700 en de onderliggende Git `source/bundle`-mappen afzonderlijk met O_NOFOLLOW, dezelfde eigenaar en zonder groeps-/wereldschrijfrechten (Git mag 0755 gebruiken). Geen nieuwe updater/daemon, tokenroute of tweede stage; bij race faalt alleen deze voorbereiding.
- **TESTS:** synthetische Linux tmp_path-race, lege bestemming, symlink, directory modes, onvolledige stage, bestaande `bundle`/`slots`/`transaction` behoud; volledige CI en bestaande Q7/custody/rollback-regressies moeten nog slagen vóór bronacceptatie. [#937](https://github.com/Blacksp1d3r/runner-mcp/issues/937) blijft OPEN.
- **LIVE GEEN WIJZIGING:** geen Qwen V3, Claude, Fabric-serviceruntime, runner, originele server, tokens, releasebytes of systemd/cron geraakt. De upstream generieke signing authority en fysiek target #669/#341/A6 #942/A7 #943/ACK blijven WAIT; branch 0.1.141 is niet geïnstalleerd.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=7bc46c45dcac5fbc90e5b175a819c82efa3f8ba831625634194af24dd7cd1ccd bytes=1954 -->
## 2026-11-06 — F30 #937 S2a/S2b/S2c SOURCE MERGED 0.1.140, echte inactieve custody en A6/A7 WAIT

- **VOLTOOID / exact-head CI groen:** [#939](https://github.com/Blacksp1d3r/runner-mcp/pull/939) 0.1.138 pure Ed25519 exacte signed roster, merge `a7833ee2d4316ce0d35dab603e5863a59a3c48a9`, validation 42209069315 / Ubuntu 42209069408 / attribution 42209069415 SUCCESS; [#940](https://github.com/Blacksp1d3r/runner-mcp/pull/940) 0.1.139 gedeelde Q7/generic BUNDLE/COMMIT/SHA256SUMS/assetbyte-check, merge `c8cd8c2e49fb5e991729bae13e81a37a35a2eae6`, validation 42210227804 / Ubuntu 42210227877 / attribution 42210228010 SUCCESS; [#941](https://github.com/Blacksp1d3r/runner-mcp/pull/941) 0.1.140 gedeelde ZIP/METADATA/RECORD-wheelcontrole, merge `fa08c76966ea526fb1bfa0d7384d6caa56001019`, validation 42211540637 / Ubuntu 42211540647 / attribution 42211540826 SUCCESS. Bestaande Q7-casus/testen blijven behouden; geen tweede updater.
- **S2d/E NIEUW FYSIEK GATE:** generieke Fabric-uitgever/publicatie heeft nog geen onafhankelijk geattesteerde eigenaarssigner/Ed25519-roster `runner-fabric/signed-release-roster/v1`; GitHub SHA-metadata is geen onafhankelijke trust. Geen echte release-byteimport of create-once `local-bundles/<sha>` stage. Q7 `stage_pinned_q7_bundle_once` schrijft oude `bundle/`, `FabricUpdateManager.start_local` voert `apply` uit: geen van beide mag voor inactieve stage gebruikt worden.
- **GEEN LIVE UPDATE:** verbonden Runner-MCP runtime eerder 0.1.88, `active_build_provenance_verified=false`, `self_update_ready=false`, `reply_source_host_verified=false`; dit is niet de originele machine-attest. Bron 0.1.140 is niet fysiek geïnstalleerd of op een echte server gestart. Originele host/wheel #669, zelfstandige recovery #341, Fabric #924/A6 #942/A7 #943 en duurzame actor result+ACK blijven GEBLOKKEERD/NIET GETEST. [#937](https://github.com/Blacksp1d3r/runner-mcp/issues/937) open met exacte milestones/volgende voorwaarden.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=53f3a4e76fc75830a722837f457e8b54c06411d2d093f634bd6feed6634b3842 bytes=957 -->
## 2026-11-06 — #937 S2c generieke ZIP/RECORD bron kandidaat 0.1.140

- **IN UITVOERING — bron-CI:** `verify_signed_fabric_wheelhouse` gebruikt de bestaande Q7 `_wheel_record_check` na de al gemergede exacte signed-roster en complete-bundelgate. Dynamisch 1..156 wheels, maximaal 384MiB uitgepakte ZIP-inhoud en bestaande individuele ZIP / METADATA / RECORD-limieten; Q7 oude 29/29-aanroep onveranderd. Nieuwe tests nemen 5/33/160 assets, interne ZIP-corrupties, verkeerde signed source of gewijzigde downloadbytes op. Pas na exacte head CI bron-voltooid verklaren.
- **LIVE NIET GETEST:** geheel in geheugen met synthetische sleutels en ZIPs. Geen echte producent van `runner-fabric/signed-release-roster/v1` met eigenaars-pin, geen GitHub byteimport, geen owner-private `local-bundles/<sha>`, geen actieve source/wheel/host-identiteit, fysieke A6/A7 rollback of originele ACK. Oud `start_local` voert apply uit; nooit gebruiken voor inactieve stage.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=c3038bf78dc6aaf02ba649c8bc8484d4553d5401131bc5fe3f8b3f65ce83e7c1 bytes=1455 -->
## 2026-11-06 — #937 S2b offline volledige bundelcontrole kandidaat 0.1.139

- **BRON IN UITVOERING / CI vereist:** De bestaande Q7-bundelvalidator heeft nu één gemeenschappelijk fail-closed in-memory manifest/SHA/asset-checkpad, zonder het historische 33/33 Q7-contract of antwoord te wijzigen. Een nieuwe generieke functie valideert `verify_signed_fabric_roster`-pins eerst tegen onafhankelijke Release-metadata en daarna alle 5..160 exact gepinde assetbytes, `BUNDLE.json`, `COMMIT_SHA`, `BOOTSTRAP.py` en `SHA256SUMS`. Uitkomst blijft `bundle_consistency_only` zonder autorisatie. Negatieve synthetische regressies en bestaande Q7 tests bijgevoegd.
- **NIET GETEST op fysieke host:** Geen generieke publisher die echt `runner-fabric/signed-release-roster/v1` onder beheerste sleutel uitgeeft; geen daadwerkelijke assetdownloads, wheel ZIP/RECORD, user-private create-once `local-bundles/<sha>`, activatie of fysieke A6/A7/ACK. De oude Q7 `stage_pinned_q7_bundle_once` gebruikt `bundle/`, NIET de inactieve local-bundles-root. `FabricUpdateManager.start_local` voert onmiddellijk `apply` uit en mag NIET als stage worden misbruikt. #669, #341, Fabric #924/#942/#943 blijven productieblokkades.
- Volgende veilige bronwerk: bestaande ZIP/RECORD-wheelcontrole voor generieke exacte releasebegrenzing hergebruiken vóór enige private inactieve stage; hiervoor eigen synthetische input, geen host/credentialmutatie. GitHub-merge is geen installatie.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=4b9848569957940a3c8aa81a51cb932bbd9462a60e2fe5d9157699116734d1bd bytes=1472 -->
## 2026-11-06 — #937 offline signed Fabric Release-roster source 0.1.138 KANDIDAAT

- **SOURCE IN UITVOERING:** aparte pure `fabric_release_signed_roster.py` verifieert een generieke exacte `fabric-update-bundle-<commit>` onder Ed25519, een vooraf *extern* vertrouwde sleutel-SHA256, vooraf geselecteerde exacte SHA/release-ID en de bestaande `fabric_release_assets.inspect_exact_release` validatie. Bij mismatch gesloten; verifieert ook een echte metadata-`ReleaseAdmission` tegen ondertekende naam/ID/bytes/SHA. Alleen `match_only`, geen install/host/signing authority. Het ondertekende schema `runner-fabric/signed-release-roster/v1` is nog niet door de Fabric-publisher geproduceerd of door eigenaarbeleid aan een sleutel gekoppeld.
- **AFBAKENING:** historische #739 Q7-specifieke signed importer blijft byte-identiek qua contract. Nieuwe offline testmatrix met synthetische sleutel en gemanipuleerde metadatarijen. Exact-head CI en merge bepalen bronacceptatie; deze kandidaat is NIET geïnstalleerd.
- **VOLGENDE STAP #937:** Fabric #924 moet broncommit, release-ID en echte onafhankelijke beheerde issuer-sleutel autoriseren. Pas daarna via de bestaande asset-verifier en bestaande inactieve `local-bundles/<commit>` terugvalveilige create-once stage verbinden; niet dezelfde primaire `bundle` overschrijven. Origineel runtime/wheel, A6 #942, A7 #943 en client-ACK blijven STOP/WAIT. Geen server, netwerk, update, credential, cron, Fabric of workers gewijzigd.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=ac443aceb3032117e37845f658a0dc2044cfc3a0ab6707edb167a636ae85fccd bytes=2487 -->
## 2026-11-06 — #936 releaseverificatie met exacte foutcodes SOURCE 0.1.137 MERGED

- **VOLTOOID op GitHub, geen serverwijziging:** [PR #936](https://github.com/Blacksp1d3r/runner-mcp/pull/936) is gemerged als `df71f1ea6c15d271088929a5da280675ed5ceddd`, exacte geteste head `2a6e4e097f75dc791ab370ac42a3c48254f49f0a`, versie 0.1.137. De bestaande vaste Fabric GitHub Release/tag-ref metadata-lezing onderscheidt tweemaal HTTP 404 (`release_not_published`), éénzijdige ontbrekende metadata (`fabric_release_assets_unqualified`), provider-/transportstoring (`release_provider_unavailable`) en ongeldig SHA-256-assetveld (`release_digest_invalid`); afwijkende tag/ref/roster blijft generiek geweigerd. De #934 Actions-fallback blijft uitsluitend diagnostisch; geen download/stage/update/rollback-autoriteit.
- **GETEST exacte head:** [Runner-MCP validatie 42206013659](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/42206013659), [clean Ubuntu 42206013610](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/42206013610), [commit attributie 42206013606](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/42206013606) volledig SUCCESS. Eerste head 217c8497 gaf twee echte testfixture/verwachtingsproblemen (constructorloos ontbrekende `_opener` + bestaande generieke digestverwachting); beide gefikst zonder verzwakking van functionele veiligheid. Finale Ruff, 4k+ pytest, reservering, wheel/build, echte disposable systemd en demo PASS.
- **VOLGENDE S2 kindtaak:** [#937](https://github.com/Blacksp1d3r/runner-mcp/issues/937) onderzoekt de bestaande signed/independent asset-pin- en private-custodycode voor een exacte Fabric Release → INACTIEVE bestaande `local-bundles` stage, geen `apply`. De al beschikbare onafhankelijke signer/roster in `fabric_release_signed_import.py` is bewust Q7-commit/release-ID/33 assets vastgezet; zonder apart bewezen generieke Fabric issuer-pin is automatisch importeren **WAIT**. Geen tweede updater, relay, metadataregister of taakplanner.
- **NIET GETEST / GEBLOKKEERD op originele hosts:** verbonden `runtime_status` uit dezelfde sessie meldt 0.1.88 en `self_update_ready=false`, `active_build_provenance_verified=false`, `reply_source_host_verified=false`. #669 fysieke host/wheel/actieve processen, #341 begrensde installatierecovery, Fabric #924 rollout/lease, #942 onafhankelijke A6, #943 autonome A7 zonder netwerk en duurzame original-client ACK blijven open. Source 0.1.137 is **niet** live geïnstalleerd of geactiveerd.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=337e9c43828b304851a381e79d9fcaef60ac813ba53ece426eca0d6231687454 bytes=2275 -->
## 2026-11-06 — F30 PR #934 SOURCE MERGED (0.1.136); connected runtime remains older

- **VOLTOOID — GitHub source:** [PR #934](https://github.com/Blacksp1d3r/runner-mcp/pull/934) merged at 2026-11-06 10:16:54 UTC, head `ceb864b987b20b7f4944c90c682c003ae9f46f7b`, squash `caeaa7aaabe826721cee964f5015ef7e3f49425a`. Existing `fabric_update_readiness(commit)` probes the already present fixed-repository Release metadata **only** on the exact `actions_run_unavailable` error. Qualified result is diagnostic `alternative_release_metadata.state=metadata_observed_unverified`; original Actions state remains `blocked`, `artifact_ready=false`; both `install_authorized` and `download_performed` stay false. No alternate updater, download, stage or server action.
- **GETEST — source CI:** exact PR head [validation run 42200803085](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/42200803085) succeeded (Ruff, pytest, tool catalogue, built release artifact, real isolated systemd lifecycle, demo). [Clean Ubuntu 42200803174](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/42200803174) and [attribution 42200803456](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/42200803456) succeeded. A later PR-event run [42201446139](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/42201446139) failed **only** its release-reservation gate with `WAIT/FAIL (current PR branch, base or readiness changed)` after merge; Ruff/pytest/build/demo/systemd jobs succeeded there too. Do not misreport that late run as all green, nor infer an implementation failure from it without more evidence.
- **NIET GETEST — original serving host:** current authenticated connected `runtime_status` reports **0.1.88**, `self_update_ready=false`, `active_build_provenance_verified=false`, null active revision/digest and `reply_source_host_verified=false`. This is only the connected instance's result, **not** exact original-target identity; no new 0.1.136 install, host activation, physical A6/A7 recovery or original-client ACK has been proven. Fleet update remains fail-closed. Continue bounded original-host proof under Runner-MCP #669/#341 and Fabric #924/#942/#943. Fabric #2049 release publication is independent; first scheduled publication was not evidenced by #934.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=4901eadeaded66b1e398c12ac5434f1e231a02d809619b517bca6e4b87fbc212 bytes=983 -->
## 2026-10-29 — #381 begrensde één-unit overrideplanner, SOURCE ONLY

- Nieuwe bronfunctie in bestaande `autostart.py` beperkt de ooit handmatig geteste kwalificatie-wrapperwissel tot precies één uitvoerbaar pad, vastgelegd originele SHA-256, exact gelijkblijvende systemd-argumenten en byte-identieke omkeerbaarheid. Fail-closed regressies toegevoegd. Zonder bestandsschrijf-/systemctl-acties of nieuwe infrastructuur. Source v0.1.134 kandidaat; PR en CI bepalen codeacceptatie, NIET de status van een fysiek systeem.
- Een positief planningsresultaat is nooit live activerings- of rollbackbewijs: de bestaande Fabic A7 #943-strikte zesrollenwachter is niet zomaar een eenheidherstelprocedure, historische cron/Fabric-timers zijn onvoldoende, en Runner-MCP #341 heeft nog geen zelfstandig op de doelhost bewezen één-unit restore-autoriteit. `activation_authorized=False`, `rollback_verified=False`. AIfordable/Fabric oorspronkelijke-client-ACK en Q7 dispatch blijven WAIT.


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
<!-- doc-memory-backup/v1 sha256=94dd98252bba6133d9c8501aac0cb3e06b026e628bc913fc32ac57534aac5dd9 bytes=2079 -->
## 2026-10-28 — #866 systemd M2 gedeeltelijk: parser/geïsoleerde preflight PASS, SOURCE 0.1.111

- [PR #882](https://github.com/Blacksp1d3r/runner-mcp/pull/882) **MERGED** `c0cd0c2f24826235d3984cba2563378f56e889fa` (test-only); exact-head validation `40647970469` SUCCESS, attribution `40647970446` SUCCESS. Echte `systemd-analyze verify` op tijdelijke Ubuntu CI-bestanden accepteerde de bestaande server- en afhankelijke tunnelunit; kapotte `ExecStart` werd geweigerd. Alleen unitparser/dependency-check bewezen, GEEN systemd-user daemon of reboot.
- [PR #884](https://github.com/Blacksp1d3r/runner-mcp/pull/884) **MERGED** `d7330b58fd251b3720a7a89d10a8bc278e372703`, GitHub source **0.1.111**, exact-head validation `40648646566`, clean Ubuntu `40648646517`, attribution `40648646484` **SUCCESS**. Eerder ontdekte mogelijkheid tot een gedeeltelijke unitrewrite bij vreemde obsolete unit verholpen met een volledige read-only preflight van de bestaande acht unitpaden vóór alle schrijftoegang. Negatieve tests: oude serverbytes en vreemd bestand/dangling symlink blijven intact, uitsluitend read-only `show-environment` uitgevoerd. Oorzaak en beperking gedocumenteerd in bestaand Failure Museum `RMCP_F_0077_SYSTEMD_UNIT_FOREIGN_OPTIONAL_PARTIAL_REWRITE_20261028.md`.
- **NIET LIVE:** geïsoleerde syntax + unitpreflight zijn niet gelijk aan een geattesteerde `systemd --user` start, crash-herstart, reboot, rollback, Fabric result/ACK of echte cron→systemd-managerwissel. Originele `github-runner` is laatst werkelijk op 0.1.88 geobserveerd; GitHub source 0.1.111 is géén actieve wheel/process claim. Blacky originele quick cron, github-runner cronrollen, LAB user-units en Windows Taakplanner onaangeroerd.
- **Vervolg #866 M2:** alleen op werkelijk geïsoleerde testhost de user-bus, rootless start/exit/herstart, herstart na boot en rollback van een exclusieve supervisor aantonen met originele herstelroute. M3–M6 live cutover blijven OPEN achter #669/#341 en Fabric #924/#943, plus werkende Claude/Qwen en originele ACK. Geen nieuwe beheerder/tunnel/registry.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=684b1695bc594e0fc13339a004c41c8c536b8486bb7a2c04ebbb830e84701722 bytes=2650 -->
## 2026-10-28 — #269 lokale tests + bestaande Fabric-status in één read-only snapshot; SOURCE 0.1.110 MERGED

- [Runner-MCP PR #881](https://github.com/Blacksp1d3r/runner-mcp/pull/881) **MERGED** op `3e80a62fd28dc8a80010f9ca27bc15b77da25816`, exact head `8f3784f7ec66633e9531e2014e5bce1fd9c060b2`; GitHub-bron **0.1.110**. Canonieke CI: [attributie #40647727328](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/40647727328), [schone Ubuntu #40647727361](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/40647727361), [validatie #40647727455](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/40647727455) **SUCCESS**, inclusief Ruff/pytest, toolcatalogus, versie, releaseartefact en clean demo. Main-code, toolregistratie en versie readback PASS.
- **Echte aanleiding, originele client-read:** `queue_status` 0 lokale queued/claimed/running (2 beschikbare testworkers) terwijl reeds bestaande `fabric_operational_snapshot` `agent-bus.relay=unknown`, `degraded=true` teruggaf. Lege lokale testqueue is dus geen bewijs van end-to-end idle. Nieuwe **bestaande-bronnen-aggregator** `operational_snapshot` gebruikt enkel TestRunner-status en reeds gevalideerde Fabric-lagen, toont aantallen inclusief `waiting_for_ack`; ontbrekende/ongeldige/verouderde bron blijft expliciet onbekend. `observable_layers_idle` is begrensd; `end_to_end_idle_verified=false`, `client_session_observed=false`, `original_host_attested=false`. Geen uitvoerings- of netwerkuitbreiding, geen tweede relay/controller, geen token/hostpath/prompt.
- Synthetische tests: lokale queue leeg maar upstream ACK-pending=2 blijft **busy**; werkelijk observeerbare leegte, ontbrekende lokale of Fabric-observaties, onbekende relay, stale observatie, valse tellers, duplicaat en private veldinjecties fail-closed. Echte **originele client-aanroep van nieuwe tool** is nog **NIET GETEST**: bronmerge betekent niet dat oorspronkelijke `github-runner` v0.1.110 draait. Bestaande Runner-MCP A #669/#341/#662 beheert uitsluitend de bevoegde update. Fabric behoudt gezag over upstream status en resultaten; Claude/Qwen F18/ACK is apart.
- **Issue #269 blijft OPEN** voor correcte live uitrol, aantoonbare gecombineerde status op originele client en werkelijk duurzame relay→worker→resultaat→ACK-verificatie. CI-aanloopfouten met catalogus baseline, concurrent docs-only main en statisch getal 106 zijn hersteld zonder policies te versoepelen; zie [bestaand Failure Museum](https://github.com/Blacksp1d3r/runner-mcp/blob/main/docs/failure_museum/TOOL_CATALOGUE_COUNT_AND_RELEASE_RESERVATION_20261028.md) en [#269](https://github.com/Blacksp1d3r/runner-mcp/issues/269).


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=a7c88892cfcfb2b8d5a9dd0748ad700fa44b39f1db1cfbf05a7df955c7aabf91 bytes=1801 -->
## 2026-10-28 — #866 M1 read-only migratieplan MERGED; SOURCE 0.1.109, geen hostcutover

- [PR #879](https://github.com/Blacksp1d3r/runner-mcp/pull/879) **MERGED** `878c60acef136d16cadc42709a2705ac5161e9dc` vanaf exact source head `2eaeacd6f2eed3a172f65c89109b97db4d546efa`; Runner-MCP GitHub SOURCE 0.1.109. CI attribution `40646176117`, clean Ubuntu `40646176124`, full validation `40646176126` SUCCESS. Eerst geplande 0.1.108 wijkt terecht voor eerder geclaimde en gemergde PR #876; oude concept-PR #877 CLOSED UNMERGED, alle 10 feature/test/versiebestanden opnieuw op recente `main` gestapeld. Geen parallelle releaseversie.
- Nieuwe **`autostart plan`** hergebruikt bestaande correct-host/UID, fixed cron component/bronpad/poort, bestaande rootless systemd-user status en fail-closed vreemde/duplicate units; resultaat `WAIT` of `PLAN_ONLY`, maar **altijd `cutover_authorized=no`**. Tests omvatten host/UID-mismatch, geen exact cronbewijs, andere poort, ontbrekende manager, aanwezige systemd-unit, symlink en CLI zonder mutaties.
- **NIET LIVE:** oorspronkelijke `github-runner` bleef laatst werkelijk geobserveerd op 0.1.88; 0.1.109 is een GitHub-bronrelease, niet de geïmporteerde module/wheel of procesgeneratie van de machine. Bestaande cron op github-runner en Blacky, LAB systemd-user en Windows Taakplanner niet gewijzigd. De F35 Blacky-scriptcron is geen Runner-MCP-managed cronblok en valt niet onder de huidige per-role CLI planner.
- **Volgende veilige stap:** #866 M1 echte planresultaat op gekwalificeerde oorspronkelijke host na correcte Wheel/host/bus-identiteit, en M2 sandbox boot/user-bus/timer/rollback. M3–M6 echte omschakeling blijft WAIT achter Claude/Qwen/Agent Bus-basisketen, #669/#341 en Fabric #924/#943. Geen tweede unitcontroller, registry, relay of watchdog.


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
<!-- doc-memory-backup/v1 sha256=b278eca4b1f89ed8061ba3639071969c9eaf40b184260f8b2897d013f426055c bytes=1869 -->
## 2026-10-28 — #866 systemd code-first: M1 twee bronfixes MERGED; fysieke cron blijft live

- [PR #870](https://github.com/Blacksp1d3r/runner-mcp/pull/870) MERGED `02759252b881d59d2f41ae4f1bcbadb680296b82` (0.1.105): bestaande `user_service_status()` is nu écht alleen-lezen als de systemd-user-unitmap ontbreekt; weigert symlink/vreemd bestand zonder schrijfacties. Exact-head tests, Ruff, release/build, clean Ubuntu, demo en attributie SUCCESS.
- [PR #872](https://github.com/Blacksp1d3r/runner-mcp/pull/872) MERGED `de41d0b44b6316366285e28d1723bf62a701bb71` (0.1.106): bestaande directe `install_user_services()` en `install_cron_services()` controleren elkaars beheerder vóór een enkele hostmutatie; aanwezige of onleesbare peerstatus weigert de tweede installatie. Testresultaten exact-head `78cee45ee066e172a028f03a6655e71af169caf6`: CI `40640876326`, clean Ubuntu `40640876299`, attribution `40640876440`, alle SUCCESS.
- Alleen **GitHub-bron en CI** zijn bewezen. Originele actieve `github-runner` Runner-MCP werd laatst als v0.1.88 geobserveerd; deze source-update bewijst geen nieuw wheel/proces, geen gewijzigde cron- of systemd-manager en geen functionele cross-host ACK. Op fysieke Blacky blijft de laatst geaccepteerde onbeheerde quick-review via bestaande cron; op `aifordable-lab` blijven bestaande user-units; Windows blijft Windows Taakplanner.
- **M1 slechts gedeeltelijk:** een nonmutating, correct-host/rol/UID gebonden migratieplan is nog niet gebouwd. **M2–M6 nog OPEN / live niet getest.** Operatorbesluit: cron blijft actief tijdens ontwikkeling, alleen na geïsoleerde tests + A6/A7/ #669 + exacte herstelmogelijkheid exclusieve wissel `cron uit → systemd aan` per enkele host/rol. De enige canonieke taak is [#866](https://github.com/Blacksp1d3r/runner-mcp/issues/866) en de bestaande roadmap; Fabric #924 eigenaar fleetvolgorde.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=cb35511768e9e2ed2fb77f34df8e5dc701e731309c81c718ef07ac2958cebf2e bytes=2647 -->
## 2026-10-28 — RUNNER-MCP A #669 v0.1.104 SOURCE MERGED; original 0.1.88 source equality PASS / imported serving bytes WAIT

- [PR #865](https://github.com/Blacksp1d3r/runner-mcp/pull/865) source v0.1.104 **MERGED** `8d6365c921d4532ebe47495911c7cff842a22c54`; exact PR-head release reservation, Ruff/pytest, built wheel, clean five-minute demo [#40639388844](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/40639388844), clean Ubuntu [#40639388915](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/40639388915), attribution [#40639388895](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/40639388895), merged-main validation [#40639794355](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/40639794355) **ALL SUCCESS**. Fix existing offline installed wheel/RECORD comparator for only legitimate hashless `__pycache__` CPython cache tied to a declared original wheel source; rejection tests protect foreign/duplicate/malformed entries. [PR #869](https://github.com/Blacksp1d3r/runner-mcp/pull/869) docs MERGED `e1ff0cb06cd57aef38dac3a4bd5748096eb43486` preserving RMCP-F-0080 and #669 child.
- **Original physical** `github-runner` owner `gha-runner` :8000 PID3217524/startticks107811168, launcher v0.1.88 slot `2973f907...`, **NOT UPDATED**. Installed 131 `.py` files SHA/size match their RECORD; 131 generated .pyc allowed hashless. Independent original exact source wheel SHA `4cfafb747aab16f1a6b8285873f86910ea4ff836ee3da68921dcb5ac74b23567` yields same `5457900ab1e59b7b7343253219210b2102b1b69b6fa1583c119238b770205d02` on-disk .py aggregate. This is **NOT** actual live imported module bytes or wheel-file custody. Source builder `ce327e5d...` vs slot ref `2973f907...` differs only docs.
- **Parallelle bronwijziging:** andere werkstroom [PR #870](https://github.com/Blacksp1d3r/runner-mcp/pull/870) heeft inmiddels `main` naar 0.1.105 gebracht; 0.1.104 hierboven is de specifiek geteste/afgeronde #669-fix, **niet** de huidige head-versie en **niet** de geïnstalleerde originele runtime.
- [#662](https://github.com/Blacksp1d3r/runner-mcp/issues/662) candidate `12795137017` v0.1.104 GitHub ZIP/source/wheel/sdist independently hashed PASS, **not installed**. #669 signed original-host imported-process six-role attestation WAIT; Fabric #942 genuine off-target A6 target-loss readback WAIT; #943 boot-persistent NIC-down rollback and NEW same-campaign original-client terminal result/durable ACK WAIT. #341/#662 actual promotion not authorized; self-update stays OFF. Historical cron/A7 custody/SQL ACK reused. Separate Q7/B workstream and C review, no shared-file overwrites or original server/backup changes.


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
<!-- doc-memory-backup/v1 sha256=3110b67dddcf037a2a879a25b363ccb376f3c2643f653195e0a34a83ef1acfa1 bytes=1577 -->
## 2026-10-26 — ORIGINAL github-runner Runner-MCP :8000 v0.1.88 LIVE (operator-performed activation)

- Original physical `github-runner`, service owner `gha-runner`: operator installed pinned source SHA `2973f9079ebfc806926ae5c0c56587a244d68071` to existing v0.1.88 release, got `INSTALLATIE=PASS`, `VERSIE=0.1.88`, switched one CLI symlink; modified exactly six existing managed cron entries from protected v0.1.38 path to v0.1.88, and sent SIGTERM to four verified matching old processes. `CRON_0.1.88=PASS`, `GEWIJZIGDE_REGELS=6`. New original loopback :8000 process PID **3217524** (`gha-runner`) confirmed via `/proc/PID/cmdline` using new exact release path, `NIEUWE_RELEASE_ACTIEF=True`, `OUDE_RELEASE_ACTIEF=False`, `POORT_8000=ACTIEF`. Former :8000 PID 520762 was v0.1.38. Note `/proc/PID/exe` resolves `/usr/bin/python3.12`, so exe alone is NOT evidence of venv version. [Original-host evidence #669](https://github.com/Blacksp1d3r/runner-mcp/issues/669#issuecomment-6427575625); canonical AIfordable topology AF-SVC-0001 updated.
- **Scope: main server only.** Other five cron-managed roles not separately proven serving v0.1.88. Active loaded wheel/build digest, six-role signed witness #669, native self-update readiness, original-client E2E result+ACK, and A6/A7 recovery still unqualified. This was a manual service-owner installation/switch, not a completed self-update job. Earlier `original 0.1.38` text below is historical and superseded for original :8000 server only. Preserved v0.1.38 rollback release; no new relay, tunnel, updater, login or backup.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=8fa0158e76cbfaa9936d491e329bfa1884ba8b968bd9ed4cf5790dd007c9a387 bytes=1726 -->
## 2026-10-25 — #669 signed serving witness source v0.1.88 merged; active wheel provenance WAIT

- **SOURCE+CI SUCCESS**: [Runner-MCP PR #834](https://github.com/Blacksp1d3r/runner-mcp/pull/834) squash main `ce327e5db688fe6bae835a4c181824320f01f762` with release version **0.1.88** consistently updated across pyproject/runtime/server/glama. Exact-head Runner MCP validation `40228298337`, clean Ubuntu installer `40228298330` and attribution `40228298325` all SUCCESS. Existing `signed_serving_witness_preflight` refuses adversarial subclassed independent identity pins; six-role pin check retains exact role binding. The underlying comparator continues to return OFFLINE consistency only, never live build provenance. Failure Museum `RMCP_F_0074_SIGNED_WITNESS_AUTHORITY_INPUT_EQUALITY_20261025.md` and existing child `roadmap/children/669-signed-serving-witness/STATE.md` have the test boundary.
- **Physical original NOT updated:** same connected original Runner-MCP 0.1.38 still returns `source_revision=null`, `artifact_digest=null`, `active_build_provenance_verified=false`, `self_update_ready=false`; source 0.1.88 is NOT the installed on-host build. Historical original 0.1.38 wheel 117/117 RECORD + 112 installed-module aggregate and independent A7 wheel escrow ALREADY PASS; DO NOT repeat. Missing #669 is independent correct-original-host *loaded* six-role process/generation witness, NOT historic wheel. A7 #943/#1650 separately requires real Black isolated guest six serving clone roles, independent fixed persistent offline actuator/reboot and bad-candidate revert / good-candidate same-campaign ACK. A6 #942 remains unqualified. No server changes, service restart, fresh backup, extra relay or credentials.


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
<!-- doc-memory-backup/v1 sha256=89b2c718e3331936596089acebda46f4ac794f528b245ff902cb403a74a8f2ef bytes=1617 -->
## 2026-10-24 — GitHub Release metadata recognition surfaced via existing Fabric manager; live install WAIT

- **SOURCE-ONLY** Runner-MCP adds `fabric_release_assets_readiness` as a narrow audited, bounded, non-mutating wrapper over the already existing `FabricUpdateManager.release_assets_readiness`. This distinguishes immutable fixed GitHub Releases metadata proof (`mutation_authorized=false`, `download_performed=false`) from the existing GitHub Actions-only `fabric_update_readiness` and local-custody staging/update. No fallback to a release for an Actions-based installer, no new command-execution/updater/auth/tunnel/server, no live host change.
- Fabric owner canonical release workflow #40068489705 SUCCESS on exact source `ccb2aa334983df07a096028da4024bbe52245f0b`; published prerelease has 33 SHA-256 assets, including project wheel digest `bde5f6f6670e15afe9371e357b5134209c48e838492d41ad05775df6957b2e8b`. This is source release PACKAGED only. Original physically installed Fabric eight slots lack `release_archive_fixed_bootstrap.py`. Original Runner-MCP 0.1.38 retains PASS PID/port/executable/112 installed wheel bytes/mtime evidence, but loaded module revision and six-role A6/A7 rollback unproven. Existing archive AF-SB-0001 still missing/unqualified and private topology source freshness stale.
- Next: exact original target authenticated recovery/first-party custodian/provider and approved existing update route before any stage/activation or fixed namespace mutation. Source merge is not deployment; do not update `qualified` or private host timestamps without observed physical evidence.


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
<!-- doc-memory-backup/v1 sha256=1731c8655592c7feed800c5e760ae1c5fb4478e9e3d94fc2f0f1352f7f7f01ae bytes=4136 -->
## 2026-10-23 — RESUME FIRST: #341 correct original control-plane target vs Black ACK

**Evidence cut-off: 2026-10-23 (operator-local reports and current authenticated read-only MCP). Supersedes stale 2026-10-22 claims that the existing relay lacks `runner:control`.**

- **PASS, existing SQL identity only:** the separately authorized `runner:control` is already registered in the original relay identity provider with valid hash/generation/expiry. Its real authenticated fixed-request read-only GET returned expected JSON 404 (no queued request). Do **not** enroll a duplicate, reuse a worker token, rotate a credential speculatively or treat a relay identity record as proof that Fabric has the plaintext.
- **PASS, exact original Fabric *process mapping* by owner-local read-only check:** listener/owner/parent/managed slot matched the connected Fabric peer's source revision `2ff81b299e8d0b3f156d666ddc9719b97657664e`; owner-protected runtime-slot receipt schema `runner.fabric/control-plane-runtime-slot/v2`, receipt-field set, source match, `projectWheelSha256` and `bundleSumsSha256` SHA-256 *shape* passed. The earlier `WHEEL_DIGEST_PRESENT=False` came from probing a nonexistent `wheelSha256` key; it was a diagnostic false negative, **not** missing receipt digest. This does **not** independently rehash wheel/bundle bytes, attest imported Python modules/RECORD, validate the rollback launcher, or grant mutation authority.
- **BLOCKED, issuer custody/activation:** the existing right-host optional `af585-control-issuer.env` file was absent in the single qualified parent Runner-MCP config location; active Fabric issuer mode/origin/credential are absent. This does **not** prove absence from every independently authorized custodian. Source fix Runner-MCP [#813](https://github.com/Blacksp1d3r/runner-mcp/pull/813) (v0.1.84 optional secure-file forwarding) is merged **source only**; connected live Runner-MCP still serves `0.1.38`, `active_build_provenance_verified=false`, `active_artifact_revision/digest=null`, `self_update_ready=false`. A distinct older lab serving Fabric slot must never be equated to this original listener.
- **PASS, limited Black boundary only:** Black's original worker local `runtime_status` returned `ok`; fixed external issuer route rejected anonymous with JSON 401 and worker-role credential with JSON 403. **NOT TESTED:** original machine publisher POST for `qual:black:runtime:v1` → SQL persistence → target `runner:black` positive claim/worker generation → terminal original payload + SHA-256 digest → same authenticated issuer durable ACK and post-ACK readback. Fabric `fabric_bridge_preflight=ready` is not dispatch; `agent-bus.relay=UNKNOWN` and execution is disabled.
- **Next gated work:** via the existing AIfordable private Infrastructure/Credential Authority and Fabric #924, verify **on the exact original target** private credential custody, live launcher/RECORD/module vs receipt and independently viable previous release/rollback; continue only with a qualified existing bounded activation path. If any gate fails, read-only WAIT. When real existing issuer mode and correct serving proxy tools are demonstrated, issue **one** predefined read-only Black status request and preserve durable same-original-actor ACK. Follow with real Claude, then Qwen work. Human login/MFA/OIDC is deferred. No new relay, updater, tunnel, generic host/shell route, duplicate registry or blind central six-role restart.

Canonical owners: [Runner-MCP #341](https://github.com/Blacksp1d3r/runner-mcp/issues/341) (bounded publisher proxy/receipt), [#669](https://github.com/Blacksp1d3r/runner-mcp/issues/669) (serving provenance), [Fabric #924](https://github.com/Blacksp1d3r/Runner-Fabric/issues/924) (correct-host activation, dispatch/ACK), [AIfordable #585](https://github.com/Blacksp1d3r/AIfordable/issues/585) (private issuer custody and existing relay). Real host coordinates, PID/ports, environment secrets, credential bytes and private custody pointers belong only in the existing authorized private infrastructure authority and owner evidence, **not** this public Git tree.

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
<!-- doc-memory-backup/v1 sha256=e53dbc83d5902bd22730edbd58f89b63afde7e99686463c10b40d5bac95a09ea bytes=1472 -->
## 2026-10-22 — #341 machine issuer ACK guard v0.1.82 SOURCE candidate

- The latest owner decision explicitly defers human login/MFA until after Black/Claude/Qwen real machine tasks. AIfordable #636 added a fixed `runner:control` machine-issued Black SQL endpoint and installed isolated staging release; parallel AIfordable #637 proposes the distinct legacy Fabric `X-AIfordable-Control-Credential` adapter with exact same fixed request, matched by Fabric #1714 SOURCE OPEN. These source routes overlap and require consolidation before real activation; do not install both as independent publishers.
- Runner-MCP v0.1.82 SOURCE PR extends **existing** #804/#806 fixed Black receipt/ACK validators to recognize authenticated `machine` original subject `runner:control` exclusively for exact `qual:black:runtime:v1`, reject worker or unrelated request, preserve machine-vs-MFA source audit strength through post-ACK readback. Reuses existing Fabric tools, no new relay/tunnel/key/updater and no operation/host choice.
- **Live** connected serving Runner-MCP 0.1.38 with provenance unavailable and execution=false. Black original request/claim/digest/durable ACK and physically isolated A6/A7 offline six-role rollback NOT yet proven. No six production role changes; source CI alone is no deployment. NEXT cross-project canonical API consolidation, then qualified serving issuer/credential activation and one fixed real Black status/ACK, then Claude/Qwen real lab tasks.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=cc87c4baacb9468f70c2e2df7017bee727ab4c5c3580f66ac7461426f2e54051 bytes=1633 -->
## 2026-10-22 — OPERATORBESLUIT: basis vóór menselijke MFA/login (uitgesteld)

**Prioriteit 1–4:** bestaande Runner-MCP/Fabric/AIfordable machineverbinding herstellen; één bestaande strikt vaste `runner:black`/`runtime_status` echte opdracht → worker-claim → resultaat → originele ACK; daarna één echte Claude-taak en één echte Qwen-taak via de juiste labworkers. **Pas na werkende basis:** menselijke login, Control Center-accounts, MFA/OIDC en aanvullende toegangsbeheerprojecten uitvoeren als apart *later* roadmaponderdeel. Niemand hoeft zich nu in een nog niet bestaand inlogscherm aan te melden.

De #804/#806 drie vaste tools en Fabric #1710 gebruiken in broncode de huidige MFA-operator-route; de betrokken projecten moeten de **bestaande** machine-to-machine autorisatie in de bestaande relay/bridge gebruiken voor de beperkte labtest, zonder publieke anonieme uitgeversroute of promotie van een worker-credential naar controllerrechten. Ontbrekende machine-uitgeversaansluiting is een concreet basisfunctioneel gat, geen verplichting om nu menselijke login/MFA te ontwikkelen. Geen extra relay, updater, algemene host/URL/shell-machtiging, nieuwe service of ongebruikte beveiligingsfunctionaliteit. Behoud originele opdracht/resultaat/ACK-correlatie, bevoegdheidsscheiding en veilige updatebarrières; raak de zes bestaande productieprocessen niet blind aan.

Dit besluit vervangt in de huidige werkplanning verouderde regels 'eerst MFA-issuer instellen' en 'eerst security klaar' als ontwikkelstop; het beweert **niet** dat de live centrale 0.1.38 is geüpgraded of Black/Claude/Qwen operationeel zijn.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=a6695e71b09062238a05c2457309c6d7c5321314a72aa20c0226a2ffa9001753 bytes=2170 -->
## 2026-10-22 — #341 Black Control Center v0.1.81 SOURCE MERGED; isolated physical ACK WAIT

- Runner-MCP [PR #806](https://github.com/Blacksp1d3r/runner-mcp/pull/806) **SOURCE MERGED** `2fd8dcacc4c357663457d6651a93d572c31fe36a`, exact tested head `f5f63fdc60fa7abd19a0e47064bdb7bd68969510`. Runner MCP validation [#39756255817](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/39756255817), clean Ubuntu [#39756255754](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/39756255754), commit attribution [#39756257158](https://github.com/Blacksp1d3r/runner-mcp/actions/runs/39756257158): all SUCCESS. Guard rejects unclaimed terminal worker generation; requires unchanged original issuer/request/target/fingerprint/worker claim/result through post-ACK readback. RMCP-F-0073 includes regression and early CI test-text correction.
- Cross-project source now aligns: Runner-MCP #804/#806; Fabric #1706/#1708/#1710/#1711; AIfordable #632 SOURCE MERGED `a9bf1519ded257fdc73850fafad831b95a6e08b5`. Existing Control Relay and genuine original MFA bearer must be reused. This is NOT a statement that active installations have been updated.
- Same original connected Runner-MCP `runtime_status` still 0.1.38 with unverified wheel/source and `self_update_ready=false`; read-only `fabric_operational_snapshot` reports `execution_enabled=false`, `mutation_enabled=false`, `unknown_layers=["agent-bus.relay"]`. Physical isolated Black v0.1.30 earlier confirmed 3 native services healthy and worker auth-only PASS, **not** an original requester result/ACK. No production six-role update, Black reinstallation, relay/credential/tunnel changes, or live dispatch.
- Operational NEXT: AIfordable #585 privately verifies actual original CONTROL_RUNNERS MFA issuer and currently served API revision; Fabric #924/#1556/#1563 qualifies the existing isolated first-party route and sends ONE prebound `runtime_status` to `runner:black`, records positive worker generation/claim/result digest and separately authenticated same-original-client durable ACK. Any missing authority remains WAIT. #341 and #669 remain OPEN for physical acceptance and separate six-role/A6/A7 provenance.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=2b7f81bdf4daf49f6037ec51440cb7ee0bbda96679561c69416f784bb9edc486 bytes=2121 -->
## 2026-10-22 — #341 Black original issuer: Fabric source connected, physical ACK WAIT; v0.1.81 guard candidate

- Fabric original issuer bridge **SOURCE MERGED** [#1706](https://github.com/Blacksp1d3r/Runner-Fabric/pull/1706), duplicate adapter removed [#1708](https://github.com/Blacksp1d3r/Runner-Fabric/pull/1708), bounded Agent MCP methods **SOURCE MERGED** [#1710](https://github.com/Blacksp1d3r/Runner-Fabric/pull/1710), docs [#1711](https://github.com/Blacksp1d3r/Runner-Fabric/pull/1711). Previous handover below incorrectly says Fabric Agent MCP methods were absent: **now superseded at source level only**. Exact fixed methods `control_center_black_submit/status/ack` match merged Runner-MCP #804 source.
- AIfordable #585 [PR #632](https://github.com/Blacksp1d3r/AIfordable/pull/632) SOURCE MERGED as `a9bf1519ded257fdc73850fafad831b95a6e08b5` (not deployed/verified): existing `/control-relay/commands` MFA-operator API adds canonical digest and explicit durable ACK; no deployed real issuer bearer independently observed. Existing connected central Runner-MCP remains **0.1.38**, bridge handshake READY but has no new exposed #804 methods, source/wheel unverified; physical `runner:black` original issuer result+digest+ACK **WAIT**. Do not install/upgrade/restart protected central six roles.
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
<!-- doc-memory-backup/v1 sha256=fda1528f02765c9127e60ccdd0d168553560e6d421be93125b0f7874bb8588e2 bytes=841 -->
## 2026-10-22 — #669 original-wheel receipt fsync boundary v0.1.79 SOURCE CANDIDATE

- Following v0.1.78 PR #800 and docs PR #801, found synthetic durability edge RMCP-F-0071: an error fsyncing the parent directory after byte validation could unlink a potentially durable create-once receipt. Narrow v0.1.79 candidate retains and classifies such a receipt as publication uncertain, while failure before validation still removes its own partial receipt. Injected negative tests included; exact-head CI and source merge required.
- No host access, installer call, A6 binding, source-to-wheel signer/RECORD/loaded-process trust, actual previous wheel escrow, update authority or live 0.1.38 mutation. Fabric #924/#1617/#942/#943 and #1556/#1563 remain the actual physical dependencies. Do not conflate source fix with operational readiness.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=d22e54bbb28acc592762b79a95d2f474ea7ad46cca6039c943960ad6c6e42200 bytes=2823 -->
## 2026-10-22 — #669 v0.1.78 SOURCE MERGED; independent live wheel/route still WAIT

- **Source reconciled**: PR [#800](https://github.com/Blacksp1d3r/runner-mcp/pull/800) merged 2026-10-21T20:34:26Z as `0daa8e7fd2c6edcb53c17d7f024efbb1e3d9e7c4`; exact PR HEAD `acf9e5e7b480e422ff1b6f2d64b27f4515a41732`, validation + clean Ubuntu installer + attribution SUCCESS. Source `pyproject.toml=0.1.78`. Earlier #794, #796, #797 and docs #798 are merged and MUST NOT be repeated. Supersedes the earlier “v0.1.78 candidate/pending” language below.
- **What exists**: `artifact_receipt_capture.py` can write one private 0600 candidate receipt of retained original wheel SHA-256 + installed `runner_mcp` Python-module checksums, requiring offline byte agreement. It does **not** independently authenticate the claimed source commit, attest process-imported wheel, protect an earlier generation, bind six real process roles, or yield A6/A7/update admission. #800 intentionally has not connected an installer hook or changed live services.
- **Fresh original-client primary** on 2026-10-22: loaded=installed `0.1.38`; `build_identity.source_revision=null`, `artifact_digest=null`, `active_build_provenance_verified=false`, `self_update_ready=false`; Runtime Doctor two provenance FAIL (`source_baseline_drift`, `active_revision_unavailable`), A6 `pass/not_configured_0_of_11` (safe absence, not qualified); Fabric bridge `ready` but `a6_prepare_available=false`, `synthetic_probe_status_available=false`, `mutation_enabled=false`. Reading local `host:local` inspection does not independently attest another host or wheel. Fabric #1697 pure fleet read projection is source merged, not a physical host scan.
- **Next executable dependencies (do not add another updater/relay)**: (1) Fabric #924 via authorized correct-host route independently inventories the *actual six launchers/process instances* and previously serving 0.1.38 original wheel bytes, installed RECORD and current loaded module evidence, retaining independently validated previous-good wheel; UNKNOWN remains WAIT. (2) Connect the existing #800 receipt emitter only within the already-authorized installer/generation custody (no generic path API); qualify its independent trusted source/bytes witness and original-client epoch. (3) Fabric #1617/#942 physical independent A6 journal, #943 disconnected A7 six-role rollback, #1556/#1563 terminal original-client result+ACK before #924 one-target staged update. None is complete merely because source CI passed.
- **Operational boundary**: no production install, six-role restart, A6 binding creation, storage formatting, Agent Bus dispatch, tunnel, secrets, OIDC/MFA or forced self-update in this session. #509 remains closed SOURCE-ONLY; #669 stays OPEN. Live baseline must not be relabeled as current GitHub main.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=f7a9afc3a677a6f637f47d7b2da8eb372eaf417029183433ee5c6139e93bc5ad bytes=1536 -->
## 2026-10-21 — Runner-MCP #669 next bounded original-wheel receipt stage in v0.1.78 candidate

- Do NOT repeat completed source increments 0.1.76 (serving process epoch) and 0.1.77 (prevent manager from overriding epoch). Current connected primary/lab both actively serve 0.1.38 from distinct hosts; their CLI sources may differ. Fabric PR #1697 has merged the original-client-scoped, separate current/install/previous-generation **source-only** fleet read model. Direct target host authenticated Agent Bus and immutable serving-wheel attestation are still WAIT.
- v0.1.78 adds candidate **retention** of exact original wheel SHA-256 plus installed package module digest manifest with the already existing offline artifact receipt validator. Caller-provided source revision is an unverified claim until independently bound to CI/build manifest, current-process epoch and the original-client result. This does NOT retrofit missing v0.1.38 original wheel bytes, determine process identity retroactively, guarantee offline A7 rollback or grant update authority.
- Only qualified initial installer may run the local emitter later: no new token, signer prerequisite for lab, scheduler, generic remote filesystem interface, host systemd operation or protected release cutover. Next code dependency: connect bounded writer to existing installer and hold an independently validated earlier generation, then original-client process identity for #669 and correct-host A6/A7 control gates. Never report source-only tests as a live fleet scan.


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
<!-- doc-memory-backup/v1 sha256=6c321d63f0a351d79da1df5d7aa274e02b7c9f169d30964391a75b4753a9304c bytes=1121 -->
## 2026-10-21 — signed Q7 private metadata probe v0.1.69 source candidate

- Runner-MCP main v0.1.68 from #786 after six green exact-head CI checks; original ChatGPT-connected serving runtime freshly checked v0.1.38, `source_revision=null`, `artifact_digest=null`, `self_update_ready=false`, bridge READY but A6 prepare/probe false and mutation disabled. Owner-reported physically separate Black v0.1.30 remains configured and HTTPS authenticated `BLACK_AUTH=PASS` only, not running Fabric worker or original-client result/ACK.
- v0.1.69 PR candidate adds `probe-release` to the already-completed standalone first-host Q7 zipapp: signer/key + exact immutable 33 asset metadata comparison using only 2 approved GitHub REST GETs, **zero binary download, disk change, installation or Agent Bus mutation**. Synthetic tests required. Next external owner operation once artifact independently trusted: sign/pin Q7 roster via a verified publisher authority and place signed 0600 files on Black; owner interactive read token; only then staged actual import and separate BOOTSTRAP.py preflight/install. #739/#1563 remain open.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=1b35eb1b58fbf3365b6ff7b060100f5360b19cc0ccad57b6adf913bbbc644b6f bytes=749 -->
## 2026-10-21 — #739 no-installed-updater zipapp source and root gap

- v0.1.67 first-host Q7 signed importer zipapp PR #785 MERGED exact-head full CI green, source-only, no Black command performed. The zipapp requires a preexisting correct-owner 0700 `~/.local/state/runner-fabric/control-plane-update` root, plus independent publisher Ed25519 signer authority/trusted key+signed 33-roster file, all absent/unproven physically. v0.1.68 source candidate adds **only** fixed-root owner-local create/adopt `prepare-root` subcommand, no arbitrary filesystem privilege and no relation to independent off-target A6 WDC HDD journal. Physical asset import / original-client terminal ACK / Fabric install still WAIT, central Runner-MCP 0.1.38 unchanged.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=da13666c37654972d1ff1ccc32e17945355439bbb1288eb68c26b001ee815c06 bytes=737 -->
## 2026-10-21 — F30 Black signed Q7 bundle import source stage (no host installer)

- Operator-proven Black stage 0.1.30+existing unique HTTPS relay auth `BLACK_AUTH=PASS`; AIfordable relay reused with original primary and lab subjects, no terminal ACK. #739 source versions 0.1.64/0.1.65/0.1.66 merged via #782/#783/#784 with exact-head full CI. Candidate v0.1.67 standalone zipapp without newer installed Runner-MCP source, only fixed private Black signed roster key+sha 0600; physical signer authority and same-host release asset custody remain NOT PROVEN. Original runtime central 0.1.38/unknown source+wheel/self_update_ready=false unchanged, A6 0/11, no production install. #739/ #1563 owner-private qualification gates remain.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=9fe48777a7e1fcddf6f27c54c5d719165d1688135689ab87a6babbd0a41cdd22 bytes=1156 -->
## 2026-10-21 — Black #739 signed importer source candidate, production held

- Actual Black rootless Runner-MCP 0.1.30 owner-observed private Agent Bus config+HTTPS relay authentication `BLACK_AUTH=PASS` against canonical original github-runner relay; original requester terminal result ACK **NOT TESTED**. Existing two other relay identities preserved.
- #739 source PR #782 v0.1.64 merged for 29 Python wheel ZIP/METADATA/RECORD. PR #783 v0.1.65 merged for one-time nofollow owner-private 33-asset custody with atomic no-replace. Candidate v0.1.66 composes already-existing signed pins + fixed-release API + safe 33/33 asset byte fetch and safe custody, but remains SOURCE ONLY until exact-head green CI and merge. Actual independent operator publisher trust root, standalone Black installation-free entrypoint, physical asset custody and Fabric installed launcher still WAIT.
- Original central first-party Runner-MCP still 0.1.38 with null source/wheel, self_update_ready=false and A6 0/11. Do not mistake new GitHub source for any serving generation; A6 off-target, A7 rollback, one guarded installer and original client result ACK all mandatory.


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
<!-- doc-memory-backup/v1 sha256=cd0f35b2d2709f5fd8ef79796c0fc892cd6e688547bb4afc5420e800e6c8dd74 bytes=885 -->
## 2026-10-20 — owner-confirmed three-product responsibility contract (docs-only)

AIfordable is the overarching **business cockpit** and owns customer/product registrations and infrastructure metadata/desired state. Runner-Fabric owns the **technical F10/F17 Cockpit and sole orchestration**, including workers, project work units, leases and results. Runner-MCP remains bounded authenticated MCP/host execution and optional fixed Fabric bridge; existing AIfordable Agent Bus relay is transport, not a competing technical coordinator. Link: https://github.com/Blacksp1d3r/AIfordable/blob/main/docs/CROSS_PRODUCT_ROLE_BOUNDARIES.md. Documentation-only: existing central 0.1.38 still not update-ready; original-client relay result/ACK, A6/A7 physical qualification, #669/#509 and Fabric #924 remain pending. No additional relay, updater, OIDC/MFA deployment or worker dispatch.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=ab7b38fa7ff79da139141c7aec257d80d059f591350d8063cac64cf5bc1a9dec bytes=1525 -->
## 2026-10-20 — #725 520+ stateless-token regressions SOURCE MERGED; live remains WAIT

Runner-MCP PR [#744](https://github.com/Blacksp1d3r/runner-mcp/pull/744) merged as `67ebbff96dd6708fff927663c01bf0563258550b` after exact-head validation #39455822522 (Ruff/pytest, built artifact and clean demo SUCCESS) and attribution #39455821986 SUCCESS. The previous draft was reconciled without force-push against v0.1.55 `main`; this tests-only change includes synthetic 520+ character JWT-shaped GitHub App token wrappers, truncation and benign-text cases, with NO actual tokens, product interface change, source version bump or host operation. #725 remains available for external-consumer coordination.

Independent original-client READ-ONLY recheck: central active 0.1.38, current source/wheel NULL, update readiness false, Doctor two FAIL (`source_baseline_drift`, `active_revision_unavailable`); A6 remains unconfigured 0/11; Fabric bridge read-only, Agent Bus relay UNKNOWN/evidence-unavailable, dispatch disabled, Q7 private preflight WAIT. Mirror readiness: `storage-bindings-unconfigured`. No source merge is installation authorization. Fabric #1617/#942/#943/#924 and Fabric #1556 original-client result/ACK and #1563 Black target acceptance (AIfordable #585 relay continuity; #609 separately owns Claude/Qwen workspace integration) still gate correct-host update; #669 needs independently witnessed serving generation and previous-release escrow. Do NOT create another updater/relay or resume deferred OIDC/MFA.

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
<!-- doc-memory-backup/v1 sha256=543e33a97bad5aa1c0a6e34e997614043d5f3ffd2943978f99669b5d3b52d793 bytes=1364 -->
## 2026-10-19 — Source release conflict and new draft source gates (operator handover)

Runner-MCP source `main` is 0.1.41 at `575c565fb319f4b3a40b294765941e4452ceb05c`. #743 still open with duplicate 0.1.41; #745 stacked with 0.1.42. The approved provisional release sequence is unique #743→0.1.42; #745→0.1.43; #750→0.1.44; #753→0.1.45, dynamically recalculated on main changes. PR #750 draft **source branch** now merges main including #751/#752 and uses 0.1.44. PR #753 draft 0.1.45 implements no-proxy/no-redirect, twice sampled current GitHub own/competing PR evidence, deterministic priority and extensive negative CI tests; at its last exact tested head all three workflows were SUCCESS, while admission is deliberately SKIPPED as draft. GitHub branch-protection GET returned 403, so this is *not yet required or atomic* in real merges. A proper required status+up-to-date protected branch remains admin-owned; do not assume `merge_group` covered. Failure Museum entry RMCP-F-0047 is on the #753 source branch only. Live connected central Runner-MCP is independently still 0.1.38 with source/digest null and self_update_ready=false. Do not override historical self-update metadata, replay Fabric A6/A7 already proven subsets or launch any host worker activation from GitHub source alone. This handover records source state, not deployment.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=c7603b9c4753841dadafbd806a0db0991607d080060b6ee3cc8582ef388ce14f bytes=1094 -->
## 2026-10-19 — #669 release collision and host/ACK authority split

Docs-only branch updates roadmap and [Runner-MCP local single-flow contract](https://github.com/Blacksp1d3r/runner-mcp/blob/main/docs/coordination/CONTROL_PLANE_SINGLE_FLOW.md) linked to canonical Fabric #924. Runtime/MCP control source release owner Runner-MCP; sole target mutation/campaign owner Fabric #924/A6/A7; host/relay/credential+original requester ACK owner AIfordable #428/#585; one-worker acceptance AIfordable #609. Source main 0.1.41 merged #751, collides with open #743 0.1.41 and stacked #745 0.1.42 plus draft #750 0.1.43. Coordinate branch owners rather than edit foreign PRs. A new deterministic release reservation CI child is still REQUIRED/NOT IMPLEMENTED. First-party central runtime still 0.1.38, serving provenance unverified, self_update_ready=false; no live host mutation authorized. Reuse earlier physical controlled update rollback evidence. Distinguish SOURCE_MERGED from installed/serving/ACK; after actual read-only host inventory follow only guarded Fabric single-target activation.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=a688163c19c40b5d6babffaf33dae1325d2dbe1eb0784667afb14d96b11c48d2 bytes=1005 -->
## 2026-10-19 — Runner-MCP PR #742 CI evidence and isolated wheel-record source path

Source candidate 0.1.40 is not deployed. On pre-cleanup exact-head run 39288993782, release version gate 0.1.40 PASS, tool catalogue 95 PASS, Ruff PASS, 3386 pytest PASS (8 warnings), registry PASS; CI ended FAIL only because five existing handover/roadmap lines had trailing spaces. This cleanup commit addresses whitespace, but requires NEW exact-head green checks before merge. New #669 source path checks offline signed manifest + existing receipt and generation layout + strict wheel/installed RECORD; negative tampering cases keep active identity NULL/unverified. Server adapter now additionally refuses a revision without paired wheel digest and loaded matching version; this structural check does not authenticate signer/process. Live central 0.1.38 still unverified, no host action. A6/A7 prior physical subset proofs are acknowledged from Fabric #942/#943, their final acceptance remains with Fabric.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=1bf78218bc87e664bab1ee790019fa3951096b353e3a412c247608088df7a932 bytes=761 -->
## 2026-10-19 — RMCP-F-0046 checkout baseline read-only safety fix

PR #742 source-only 0.1.40 now also validates `clean_head` returns a clean mapping with canonical lowercase commit; malformed/corrupted provider results return unknown and do not enable self-update. Added 11 synthetic cases. This is a distinct static code failure family (RMCP-F-0046); no assertion of a live checkout provider defect. Preserve the running 0.1.38 last-self-update history and two Doctor FAIL results until a separate qualified active wheel/process generation and protected operator baseline exist. New exact-head GitHub Actions must be terminal green; currently hosted jobs have remained queued without runner allocation, cause unknown. No server or credential action.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=5ff7859b62e7103b79aaabb7c38300df4f006ea19637d0535901a7e0cf76f6d1 bytes=960 -->
## 2026-10-19 — Release version guard corrected / exact-head CI pending

2026-10-19 release-gate fix: PR #742 now carries unpublished source candidate 0.1.40 in pyproject/server/glama/__init__ (all four identities checked equal), plus CHANGELOG; prior shipping code on 0.1.39 would have failed scripts/check_release_version.py. The narrow RMCP-F-0045 revision-provider containment and negative regressions remain. Exact-head CI uses GitHub-hosted ubuntu-24.04; workflow jobs reported QUEUED with runner_id=null, not green or red. GitHub queue cause unverified; no proven October 19 global outage or quota fact. PR stays draft. First-party original client still serves 0.1.38 with historical checkout drift, unavailable active wheel/source revision, self_update_ready=false. Do not modify self-update history, activate or install any new source without qualified trusted correct-host provenance, operator approval, original-client ACK and Fabric A6/A7.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=15cb41c5a7593cf914d5110aa5dd342d9ea28e51d7237c9cdbedb5de57892890 bytes=1072 -->
## 2026-10-19 — PR #742 current provenance Doctor lane; SOURCE CI PENDING

Current first-party read-only `runtime_status` and `runtime_doctor`: connected serving Runner MCP 0.1.38, source/history drift and active revision unavailable, `self_update_ready=false`; `build_identity` returns source/digest null. The two FAILs are correct and must not be hidden. GitHub PR #742 is open/draft on `fix/runtime-doctor-provenance-20261019`. Existing regression and child/task are preserved; new narrow `self_update.py` provider lookup/attribute exception containment and six synthetic negative tests were committed (e46da3e, e9d17f8). RMCP-F-0045 source-only bug; no proven live incident. Added independent signer/installed-byte/serving-generation attestation design; historical `self-update-state.json` stays unchanged. Previous head CI remained queued, new head CI terminal success NOT YET CONFIRMED; do not merge or deploy. Live host/source/receipt/role/ACK/A6/A7 admission is a separate operator/Fabric blocker. Never use generic remote shell to bypass missing witness.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=b3f6ddbbf48ddb6bfa40b9da9ba876d572f6c57d568bdc9a665388f9bd6a002a bytes=1615 -->
## 2026-10-17 — #735 source merged, Black Agent Bus admission remains WAIT

Runner-MCP [PR #737](https://github.com/Blacksp1d3r/runner-mcp/pull/737) SOURCE MERGED `d2dce33c436794fb90ce78cb12d1a7f27b4243d3`, exact source head `c620db7c6417ae7a306862c8fd9292f7dc6e0f0b`, validation/Ruff/3326 pytest/artifact/demo #39061856248, clean Ubuntu #39061856254, attribution #39061856279 all SUCCESS. v0.1.38 is UNPUBLISHED/NOT INSTALLED; central active 0.1.27, new Black still non-serving staged 0.1.30. Read-only `agent-bus status` distinguishes missing owner-private base as `base_config_not_initialized` and gives local setup guidance; symlinks, bad owner/mode and partial private files deny safely. Valid base without relay remains `not configured`. No bearer generated, runtime installed, port opened or website deployed. Failure Museum RMCP-F-0044 source fixed after observed CI failure; no confirmed real credential exposure.

Physical Black stage `stage_complete=true` was already done by operator (Runner-MCP #723/Fabric #1562 CLOSED), but `service_activation=false`, `relay_enrollment=false`, `original_client_ack=false`. Owner-private real project selection/base setup, AIfordable #585 unique CAS-fenced issuer credential and Fabric #1563 target-specific durable result→original-client ACK remain WAIT; A6/A7 and all external services stay blocked. Runner-MCP #735 remains OPEN for approved stage-closeout UX/receipt compatibility plus physical setup proof; do NOT silently add a field to signed stage v1 marker, repeat original stage, copy another host's token, or confuse central heartbeat with Black.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=9b03ed90c42bb07ba906689bfd2c1fa55763a8bfd9b05a4b8ca1c28f927ab0f2 bytes=1752 -->
## 2026-10-17 — LIVE RECONCILIATION: Black stage COMPLETE (non-serving); A2 enrollment WAIT

GitHub issue/state now supersedes older blocked entries below: Runner-MCP #716 and physical recovery #723 CLOSED, Runner-Fabric #1562 CLOSED after owner-attended one-time stage finalize. New owner-controlled target (asset/subject binding remains under private Infrastructure Authority), original source pin `f4f5e4fe2898e0eb9ae79ebed7a7ae844059df2a`; original operator output `stage_complete=true`, `service_activation=false`, `relay_enrollment=false`, `original_client_ack=false`. These source/host-local receipts do not independently prove live first-party Black runtime. No auto stage replay or generic shell.

New first-host diagnostic: its staged `runner-mcp agent-bus status` fails because owner-confirmed private base config dir, env and projects files are ALL ABSENT; bootstrap deliberately only stages. UX gap #735; separate owner-attended setup needs real repo/checkout and private authority. Fabric #1563 and AIfordable #585 remain WAIT for unique target credential, authenticated result/ACK/replay and reversible activation. Connected central MCP 0.1.27 (different physical host) has no proven active source/digest, self_update_ready=false, Fabric execution/mutation disabled.

Source prevention #732 PR #734 SOURCE MERGED `4ac5d0c85674f91ed882588cb1b323deefc73e11` from exact head `3f09078d6b0f5299b861d903e714aa242fafdcd3`, after 3/3 GREEN workflows; source 0.1.37 candidate still UNPUBLISHED/NOT INSTALLED. Failure Museum RMCP-F-0043 and visible dirty guard integrated. Do not repeat #733. Next safe source issue #735 may proceed separately now without version collision. No HDD format, site, production, credential or Claude mutation.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=f6e692e4aa9a8d2084b2ba042469ccfa41579277aa9ce1f74133e35aec0a7268 bytes=1850 -->
## 2026-10-17 — RMCP-F-0030 safe failed-stage diagnosis SOURCE MERGED; Black PHYSICAL STILL BLOCKED

Physical first new-Black operator-local bootstrap pinned to `a2d34dc80550ef744acf0ff927344b000a832dcc` failed `existing_installer_failed`; original stage prefix left intact. Python 3.12.3; venv help 0, system ensurepip 1 and staged pip 1, runner CLI/complete marker absent. Root cause remains **UNKNOWN** until operator-owned read-only Ubuntu package inventory; do not infer absent python3.12-venv solely from system ensurepip RC1. Canonical Failure Museum RMCP-F-0030 detailed issue [#716](https://github.com/Blacksp1d3r/runner-mcp/issues/716) remains OPEN.

Source #718/#719 **COMPLETED_SOURCE_ONLY**: new rootless `diagnose --manifest` is private-manifest/local-machine-bound pure `lstat` status of the originally pinned partial stage; no stage execution, auto retry/delete, credentials, SSH/tunnel, disk or service mutation. Tested exact source head `1b49e3052919efda1c61c857a52de2b94261ebdd`, PR #719 squash merged `e336735f1f249971a93e3666ee46387953cc377e`, Runner MCP validation #39045168201, Clean Ubuntu installer #39045168205 and attribution #39045168175 all SUCCESS. Candidate 0.1.30 is UNRELEASED/NOT INSTALLED. Central connected runtime 0.1.27 unaffected; Fabric mutation disabled, Agent Bus exact-Black receiver/ACK UNKNOWN, Claude Q7 not qualified. Physical stage [Fabric #1562](https://github.com/Blacksp1d3r/Runner-Fabric/issues/1562) BLOCKED and dependent [#1563](https://github.com/Blacksp1d3r/Runner-Fabric/issues/1563) BLOCKED. HDD reportedly ext4-mounted already, never reformat.

Next: operator on Black only checks installed distro venv packages read-only, then independent approval for bounded repair, newly pinned source and fresh stage identity; no repeat on original prefix and no false website/Claude readiness.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=d8c8ea237e8366bbb9a493ee57cacd0cbfb8ea170eb4bf2d479f20b6b3ce60d0 bytes=1528 -->
## 2026-10-17 — Real Black first-stage failure / RMCP-F-0030 / source diagnosis #718

New Black operator-reported single approved physical stage at prior source merge `a2d34dc80550ef744acf0ff927344b000a832dcc` returned **BLOCKED `existing_installer_failed`**. Local read-only report: Python 3.12.3; system venv help RC0 but ensurepip RC1; partial venv/bin Python symlink, venv pip RC1, runner CLI and stage completion marker ABSENT. This proves no completed stage; package root cause remains UNKNOWN (missing python3.12-venv is hypothesis, not confirmation). The original failed private stage MUST remain intact, never re-run automatically. No Agent Bus, site, disk or production action done. Root Failure Museum [#716](https://github.com/Blacksp1d3r/runner-mcp/issues/716) RMCP-F-0030. Fabric #1562 physical stage and #1563 original-client ACK remain blocked.

Bounded source child #718 adds only a read-only same-host, private-manifest-bound `diagnose` subcommand for fixed metadata and safe classifying incomplete stage layout without executing the partial venv, disclosing private fingerprint/paths, granting control, creating directories or performing recovery. Source candidate `0.1.30` unpublished/not deployed (connected control runtime 0.1.27). Exact branch PR/CI must be verified before source merge. Next physical safe step: independent operator read-only Ubuntu package checks, then explicitly approved new immutable generation and original first-party transport/ACK; do not alter already-reported ext4 HDD.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=ef8190591b83eae90a1ab9000165cbec91cb0c48d4083b5af06ca9eeffcf054c bytes=1654 -->
## 2026-10-17 — Black physical first-host source bootstrap #713 DONE, operator-local stage NEXT

Runner-MCP PR #714 **SOURCE MERGED** as `a2d34dc80550ef744acf0ff927344b000a832dcc`, tested source head `68e569d7964fe92abd8516a9cd5a6144f5f8fb97`, validation #39036840912 PASS, clean Ubuntu #39036840935 PASS, attribution #39036840862 PASS, zero outstanding review threads. The local, unprivileged `identity/plan/stage` program reuses the existing upstream installer in an isolated non-serving prefix and records `service_activation=false`, `relay_enrollment=false`, `original_client_ack=false`. Version metadata `0.1.29` is an **unpublished source candidate**, NOT deployed on the control host or on Black. CI/source completion is not host enrollment. The existing connected primary Runner-MCP still reports 0.1.27, unknown wheel provenance, `self_update_ready=false` and Fabric bridge mutation disabled; an intermittent snapshot `unavailable` recovered on bounded repeat but Agent Bus relay still UNKNOWN. Claude Q7 readiness WAIT.

Black remains only the owner-declared unverified AIfordable `AF-HOST` candidate and a separate unknown Fabric website-host candidate. An actual one-time *local attended* stage and private host-specific Agent Bus identity/credentials are required; then exact host service identity, command→result→original-client ACK and reversible activation must be shown through first-party Runner-MCP/Fabric. The reported ext4 HDD must not be wiped or reformatted. No live Black server/DNS/site/Claude mutation occurred in this session. Related issues: Runner-MCP #713, Fabric #1554/#1556/#924 and AIfordable #428/#584/#585.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=9878b405203a2f71bbff115bc370e1f59fa6cec0a1741aa6102dd3218f7d19fa bytes=2431 -->
## 2026-10-17 — New Black first-party bootstrap: LOCAL NON-SERVING STAGE PR #714

Operator explicitly requires routine host installs and website delivery via the first-party Runner-MCP → Runner Fabric route, no Desktop Commander/direct SSH shortcut. New Black declared as UNVERIFIED `AF-HOST-xxxx` in merged AIfordable #588 (main `0438726ca88249227e5fc8f2bcc1e480e2f486c8`) and candidate existing F17 topology in Runner-Fabric #1559. **No authenticated remote Black receiver exists yet.** Original connected central Runner-MCP 0.1.27 bridge handshakes READY but Fabric mutation/execution is disabled, relay layer unknown; no claimed real host enrollment, original-client command/result/ACK, running Claude dispatch or website deployment. Black large HDD was previously observed ext4-mounted outside first-party route; NEVER format it again.

Issue #713 / PR #714 builds the first REAL source child: operator-local `scripts/managed_host_bootstrap.py` with `identity`, read-only `plan`, and strictly confirmed `stage` that reuses existing `install.sh` in a separate non-serving private prefix; private manifest pins owner-approved host asset/runner subject, machine identity hash, immutable source commit and installer SHA256. Root, symlinks, mutable/dirty/wrong Git origin, wrong machine, reused stage and stale confirmation fail closed; after existing-installer stress check and pip/CLI smoke, a private marker explicitly records service/relay/ACK as FALSE. Tests include wrong-host/source, dirty checkout, bad manifest/custody, confirmation, failed/partial stage, manifest swap during stage. No new process/API/relay service/capability, no disk or production site changes. `docs/LOCAL_HOST_BOOTSTRAP.md` documents one-time local physical operator sequence.

First CI on early PR head failed expected release-version gate because `scripts/` executable changed without version change. Source candidate metadata updated consistently from 0.1.28 to **0.1.29** (not tagged, published, deployed or activated). Exact current PR head and CI must be rechecked before merge; no source green implies live. Remaining separate work after locally run stage: owner-configured existing Runner-MCP setup/Agent Bus private identity and Fabric release, independently verify receiver command→result→original-client ACK and rollback, only then website deployment and Claude qualifications. Do not re-upgrade current central live 0.1.27.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=06cdce78fe2b7cc14e8fd4482a0cca2124bedea5dce982b928cb4a7ad03014e8 bytes=2693 -->
## 2026-10-17 — First physical Runner-MCP upgrade ACTIVE 0.1.27, rollback timer canceled

- ATTENDED one-node activation completed with existing isolated dependency-resolving installer (no new release/version or PR). Operator's original host console confirmed successful v0.1.27 stage with pip dependency check and active old launcher initially untouched; a fixed local cutover migrated ALL SIX managed cron component executable pins and launched new loopback MCP listener under a new process. Original 0.1.9 release and pre-cutover crontab escrow were retained. A temporary independent rollback timer was armed before cutover; operator explicitly STOPPED it after real connected-client verification and confirmed systemd timer state `inactive`.
- Operator's on-host `autostart status`: backend `cron`; server, topology-heartbeat, github-watcher, completion-watcher, agent-bus-worker, fabric-agent-qualification all installed/enabled/active=yes. Tunnel and fabric-live-overview absent/not managed, matching former topology. Loopback port 8000 listener present under NEW process ID. Report only role/status metadata in public docs; private machine paths remain off-repo.
- AFTER timer cancellation, the ORIGINAL already-connected ChatGPT MCP client independently returned `runtime_status.version=0.1.27` AND `installed_distribution_version=0.1.27`, `build_identity.build_version=0.1.27`, Fabric handshake `state=ready`, worker pool available 2/2, no active install/restart/update. This is first actual serving-client upgrade success, not merely CI/source and not a fleet rollout.
- Outstanding: independent *loaded* revision/digest/provenance is still unknown; `self_update_ready=false`; doctor FAILS `self_update_source_baseline=source_baseline_drift` and `self_update_runtime_activation=active_revision_unavailable`. Do not falsify self-update history, disable guard or interpret version string alone as signed wheel proof. Fabric A6 preparation/synthetic probe unavailable and mutation disabled; A7 independent physical restore and original-client durable result+ACK campaign not qualified. The temporary timer is inactive by explicit operator action: **no autonomous revert is currently armed**; preserve old release, cron escrow AND running new staging prefix (do not move/prune).
- Next: qualify stable active-release custody without moving currently serving executable, independent source/wheel receipt and honest self-update baseline repair, A6 journal and A7 physical recovery/ack before any multi-node fleet rollout. Full details/checkpoints: Runner-MCP #341, #669; Runner-Fabric #924/#942/#943. Older `live v0.1.9` text below is superseded by this dated verified checkpoint.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=0db2b264323e898d9adbc51b6edf12af95ab07c6104c5b758ec2a795541fdfb7 bytes=2371 -->
## 2026-10-17 — Fresh original-client A6/F30 read-only verification (NO host mutation)

Connected Runner-MCP still reports installed distribution `0.1.9`, `source_revision=null`, `artifact_digest=null`, `active_build_provenance_verified=false`, `self_update_ready=false`; no active update, pending restart or install recovery. `runtime_doctor` now reports two failures: `source_baseline_drift` and `active_revision_unavailable`. Its `fabric_a6_binding_state=pass/not_configured_0_of_11` is an optional diagnostic classification, **not** evidence that A6 is configured. Fabric bridge preflight is read-only READY, but `a6_prepare_available=false`, `synthetic_probe_status_available=false`, `mutation_enabled=false`; Fabric operational snapshot is degraded, relay evidence unknown and execution/mutation disabled. Both canonical Fabric remote/local update-readiness calls returned unstructured connector errors: classify as UNKNOWN, never APPROVED or a safe update path.

Immutable GitHub `main` package metadata remains `0.1.27`, adding required runtime `cryptography>=44,<51` compared with running 0.1.9 provenance-associated source. Existing `--no-deps --no-index` self-update cannot resolve this changed dependency contract regardless of repairing the revision-attestation gate. **Do not call self_update, A6 prepare/finalize or alternative update controls on the shared serving node.** Reuse the existing authorized attended dependency-resolving **isolated-prefix** installation flow (both separate install root and separate BIN_DIR), while preserving the actual old launcher/wheel and independent recovery. Only qualify a one-node controlled activation after real process/launcher/build provenance, independent restore and original-client result+ACK are proven. No new code release/version/updater PR is authorized in this lane until that actual upgrade is complete.

One read-only host sample showed elevated CPU load (1-minute 32.13 on 12 logical cores, CPU PSI some avg10 72.94%); this is transient telemetry, not proof of a process/root cause. No expensive host tests were run. A6 #942, A7 #943, Fleet #924, MCP #341/#669 and AIfordable #428 remain open and no physical A6 journal, rollback, activation or original-client ACK was claimed. This checkpoint is documentation/evidence only and respects the operator's freeze on further updater code/version churn.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=ad096115101e57172012de564920a74d372fb1f4c808367411ed90cb2c471424 bytes=2916 -->
## 2026-10-16 — OPERATOR PRIORITY: real Fleet upgrade; source-version development frozen

- Owner explicitly paused new version bumps, shipping code PRs and parallel updaters. Only the existing real installation/update lane is in scope until an attended actual first-node upgrade is safely qualified. The canonical topology is already known; do not restart host discovery.
- Original connected live Runner-MCP confirmed 0.1.9, active source revision and wheel SHA unavailable, `self_update_ready=false`, no pending recovery or restart. Historical self-update state says completed but is NOT actual wheel attestation. Exact deployed-source code at `e7cb9162d686b5992b3862a4b61f85980cbdfbd4` returns unavailable for current source in `installed_source_revision()`, making the activation-alignment check false while a prior install marker exists. Do not rewrite self-update history or bypass this guard.
- **Additional independently proven blocker:** immutable `pyproject.toml` on 0.1.9 versus proposed source 0.1.27 includes a NEW required runtime dependency `cryptography>=44,<51`; old runtime requirements had no cryptography. The existing self-update installs with `--no-deps --no-index` and exact dependency-contract preflight; by `docs/SELF_UPDATE_COMPATIBILITY.md` a changed runtime requirement mandates `bootstrap_required` / attended normal dependency-resolving installation. Merely making activation evidence available cannot make that in-place updater an eligible direct path.
- Exact candidate source (not deployed): merged source commit `265dc1fc0866e35df07b05f6bcf3addee4f8dafa`, v0.1.27, source green CI/clean Ubuntu; PR #709 GH artifact is explicitly prefixed `unapproved-` and must not be treated as independently signed release. Current source branch moving must not cause target SHA drift.
- Existing Fabric peer handshake READY read-only but A6/probe absent and mutation disabled; independent active process/launcher, preserved 0.1.9 package and rollback execution, and same-original-client response+ACK still require trusted private host evidence. Operator is away; all host-bound deployment actions WAIT. No broad remote control, worker billing, private paths, credentials, backups or services were touched. Original historic self-update job was reread without mutation and confirmed completed, `restart_required=true` historical but `restart_pending=false` now.
- Immediate next attended action: narrow READ-ONLY actual serving process/managed launcher and old generation escrow check; separately stage exact pinned target in a new isolated install prefix with normal dependency resolution; validate pip check, package/RECORD hashes, listener in isolation, original-client route and offline rollback; only afterward one bounded activation with independently confirmed client ACK. Keep #341/#669 and Fabric #924/#942/#943 OPEN as `BLOCKED_HOST_OPERATOR_DEPENDENCY_BOOTSTRAP_AND_RECOVERY`.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=e39cab289f81b3088fb9a85f522c6b4bc766b27ac979371a80a49d3b597d6cd1 bytes=2609 -->
## 2026-10-16 — Fleet read-only diagnostics verified through actual MCP protocol; A6 symlink security restack running

- [PR #706](https://github.com/Blacksp1d3r/runner-mcp/pull/706) v0.1.25 optional CI guest status fallback SOURCE merged `262fd4e25a9a0ad63a02c5ad825f288998775656`; exact head `f40b8421dca8188a0467a1c2c195f20889ee01fe`, validation #38927006209, Ubuntu #38927006272, attribution #38927006246 all SUCCESS. Unknown guest remains explicitly unknown and cannot authorize work.
- [PR #707](https://github.com/Blacksp1d3r/runner-mcp/pull/707) v0.1.26 read-only Fabric GitHub/local update readiness bounded refusals SOURCE merged `000903bde5d6f81d9507fca95c0302f7364294e6`; exact head `bb407cc1b425b4b1929d0c43ba6b577ee2a6e5bf`, validation #38927767319, Ubuntu #38927767309, attribution #38927767311 all SUCCESS. Never interprets an error as a ready artifact.
- [PR #708](https://github.com/Blacksp1d3r/runner-mcp/pull/708) tests-only actual authenticated MCP initialize/tools/call integration merged `6e3e8e9dcffb9a6fe7b6fb4b7436612f1ad2fa1a`; exact head `54f682ddd584dd4ede1b9c05e72b62b9793fc7c6`, validation #38933713969 (Ruff/pytest, built artifact and demo all SUCCESS), attribution #38933714024 SUCCESS. No product version bump (still SOURCE v0.1.26); synthetic client test is NOT a live host/connection/provenance ACK.
- [PR #709](https://github.com/Blacksp1d3r/runner-mcp/pull/709) current-main A6 dangling-symlink fail-closed patch, source 0.1.27, squash MERGED `265dc1fc0866e35df07b05f6bcf3addee4f8dafa`, exact head `6f75e21b78badea7d0345c1125070809a5a17f83`. Validation #38934210559 Ruff/pytest/build/demo, Ubuntu #38934210595 and attribution #38934210533 all SUCCESS; old #655 CLOSED UNMERGED as superseded. Failure Museum RMCP-F-0026 now in the canonical diagnostic index with SOURCE_FIXED_LIVE_UNQUALIFIED; child state COMPLETE_SOURCE_ONLY.
- **Live truth unchanged:** original connected runtime 0.1.9, active source revision and wheel digest NULL, `self_update_ready=false`, runtime doctor `active_revision_unavailable`. Fabric bridge handshake ready but `mutation_enabled=false`, A6/probe unavailable. No 0.1.26 / 0.1.27 production installation, hosted timer deployment, physical restore, tunnel or server mutation. Next true gate is qualified host and loaded-wheel attestation (#669 / AIfordable #428) plus real single isolated canary with A6 #942 and A7 #943 original-client confirmed recovery. Operator explicitly deferred independent rollback-timer work to customer rollout; do not block useful pre-customer source development, and never bypass real installation safety.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=2bea7930c8558bbafae396700e1aa1b39c851f81346239a9c6e91d5739bdcdad bytes=2424 -->
## 2026-10-16 — #664 complete source-name baseline and #333 optional tunnel doctor both integrated

- [#702](https://github.com/Blacksp1d3r/runner-mcp/pull/702) tests-only guard of 14 presently registered tool callable signatures merged `aa1a80656a04c3b1d278228e20ea129988e622d0`, exact CI validation 38902202349 final rerun successful and attribution 38902202402 successful. RMCP-F-0040 targeted AST regression fix; RMCP-F-0041 one unconfirmed pre-existing fair scheduler test timing failure on an earlier CI attempt, then passed identical HEAD rerun (no scheduler change).
- [#703](https://github.com/Blacksp1d3r/runner-mcp/pull/703) source v0.1.24 opt-in bounded expected-tunnel evidence in actual `runtime_doctor` merged `d3929bbcdcf0d7fd547740ed80a2e4195b89dd36`; CI validation 38903795857, clean Ubuntu 38903796065, attribution 38903795921 all SUCCESS. Legacy default unchanged, no private evidence collector deployed, no secret/path/token probe, no host restart. Parent #333 OPEN for approved private observer and reboot-safe tunnel operation.
- #664 95-name source inventory guard originally PR #704 had exact-head tests green but merge conflict due to concurrent main handover edit; PR #704 closed unmerged. [#705](https://github.com/Blacksp1d3r/runner-mcp/pull/705) replayed fixture/tests onto clean main and merged `67770dd641c342c561e7631fe20f39057d2a019a` from exact tested head `7a9ac04f2efe107ee34006c1d471e9ecf6d9e36e`, validation 38905411566 Ruff/pytest/build/demo and attribution 38905411379 all SUCCESS. No Ubuntu run observed for tests-only PR. Failure Museum RMCP-F-0042 records shared markdown conflict; child COMPLETE_TEST_GUARD_ONLY.
- This pins 95 currently source-registered names, including conditional registrations, but does not prove historic v0.1.9 wheel input/output JSON schema or customer-permitted tool list, and never authorizes MCP dispatch. Parent #664 OPEN pending real released artifacts, authenticated serving inventory, legacy client versions and commercial support window.
- Latest SOURCE remains v0.1.24; original client last observed v0.1.9 and source/digest null. Rollbacktimer remains deferred until customer rollout. No live server, network tunnels, cron, credentials, paid workers or deployments modified.
- After all merges, update shared handover once on main; do not concurrently push same leading markdown sections to main while a PR modifies them (RMCP-F-0042).

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=9f8be69c4d87fb884c52e970c8f73eef0491acf9f74a3a12d63e4f6c975024fc bytes=1678 -->
## 2026-10-16 — #333 opt-in tunnel doctor source merged; #664 full tool-name guard CI

- [PR #703](https://github.com/Blacksp1d3r/runner-mcp/pull/703) source 0.1.24 merged `d3929bbcdcf0d7fd547740ed80a2e4195b89dd36` from exact CI-green head `dbb1143f7f9eff82bf676b9eaa94929f1ff2766c`; validation `38903795857`, independent Ubuntu `38903796065`, attribution `38903795921` SUCCESS. `runtime_doctor` can now receive an EXPLICIT opt-in expected-tunnel flag and separately authorized read-only typed evidence provider, reporting only fixed sanitized reason codes; legacy default unchanged. No private sensor/wrapper/health probe/tunnel secret or actual live installation. Child STATE COMPLETE_SOURCE_ONLY, #333 OPEN.
- #664 historical compatibility guard PR #702 source tests-only merged `aa1a80656a04c3b1d278228e20ea129988e622d0` and followed by separate draft tests-only PR #704 [full 95-name current source inventory](https://github.com/Blacksp1d3r/runner-mcp/pull/704), source 0.1.24 without bump. Latest source head `3dcfd21c907abd2e58b272f6987267fd000b199b`, validation `38904723679` Ruff/pytest and release artifact passed but five-minute demo still running, attribution `38904723800` successful; DO NOT MERGE until exact-head full validation green. These are current SOURCE AST contract/name baselines, not released historic wheel v0.1.9 or actual per-host tools/list output.
- Parent #664 still OPEN for full historical released wheel schemas, output/permission semantics, legacy client compatibility and operator LTS support decision. Rollback timer deferred to customers; live source 0.1.9 with null active SHA/digest unchanged. No host/credentials/tunnel changes.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=4d5b35abb214673d9a44f370a36b3381d9c72e2431fbb2e38df9e534c01bf6df bytes=1187 -->
## 2026-10-16 — #333 actual runtime_doctor tunnel evidence opt-in source child

- #664 tests-only PR #702 v0.1.23 sampled callable signature guard source merged `aa1a80656a04c3b1d278228e20ea129988e622d0`, final exact head `92d0e9ce8a423f87b61fb579d4545429c1288f59`, CI validation rerun 38902202349 SUCCESS including Ruff/pytest/demo/artifact and attribution 38902202402 SUCCESS. RMCP-F-0040 AST mutation fixed; unrelated fair-scheduler flaky assertion occurred once then passed rerun (RMCP-F-0041). Historic released wheel v0.1.9 is not proven compatible by source AST fixture.
- Independent #333 source-only candidate v0.1.24 on `chatgpt/333-explicit-tunnel-doctor-evidence-v0124`: actual runtime_doctor conditionally adds `connector_tunnel_readiness` via explicitly expected boolean and separately trusted read-only collector; defaults unchanged, fail-closed sanitized reason only. No tunnel state actually queried on existing live 0.1.9, no restart/credential access.
- Tests, TASK/STATE ready; exact-head CI and PR merge pending. Next parent #333 real private collector and managed restart operator action, not automatically authorized. Rollback timer deferred to customers.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=1825b29b219b04c500f8570ac3d0c01cfb83e2cc5cb277297655be3d06a4ec5b bytes=1776 -->
## 2026-10-16 — #664 sampled existing MCP signatures safeguarded by CI, tests-only

- [PR #702](https://github.com/Blacksp1d3r/runner-mcp/pull/702) source test-only MERGED squash `aa1a80656a04c3b1d278228e20ea129988e622d0` from exact head `92d0e9ce8a423f87b61fb579d4545429c1288f59`. Validation `38902202349` FINAL attempt: Ruff/pytest 3160 passed, built release and clean five-minute demo SUCCESS; attribution `38902202402` SUCCESS. No Ubuntu installer PR workflow was observed for this tests-only change. Source distribution remains v0.1.23 (correct: no shipping runtime tool changes).
- A selected 14-tool AST baseline pinned existing registered MCP tool names, parameters/defaults and return annotations from source 0.1.23. CI detects drift. **This is not a v0.1.9 customer released wheel contract snapshot or generated runtime JSON schemas**, and does not establish full historical compatibility. Parent #664 remains open for real released artifacts, legacy N/N-1 client tests, output/error/permission semantics and commercial support policy.
- Failure Museum: RMCP-F-0040 bad broad textual mutation test corrected by targeted named-tool AST mutation; RMCP-F-0041 one unconfirmed pre-existing concurrent scheduler fairness timing failure in CI first attempt, same exact commit rerun passed without changing the scheduler. Do not claim a proven scheduler root cause or suppress security checks.
- No production, tunnel, user-host, keys, cron, rollback timer or service mutation. Active original-client Runner-MCP last observed 0.1.9 with null verified source/digest. Operator defers independent rollbacktimer to customer phase.
- Follow-up independent roadmap may proceed (e.g. operational tunnel readiness #333) without waiting for actual customer version rollout.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=089799c2c53ef1ed3a77c7bd9f9be5100093edd847d8cce168dcf0f65e4f8bd9 bytes=881 -->
## 2026-10-16 — #664 legacy callable signature CI regression guard, source-only

- Following merged #665 source-only 0.1.23 classifiers/inventory and alert digest, started independent #664 tests-only branch `chatgpt/664-legacy-signature-regression-v0124`, base `53a002df136d010ebe460643a37ddcf86af58c6e`.
- Pinned sampled v0.1.23 server tool registration/callable AST signatures in `tests/fixtures/legacy_tool_callable_signatures_v0123.json`; guard checks current source names, required/default arguments and return annotations. No product code/version bump, no runtime activation.
- Scope caveat: not an actual historical 0.1.9 wheel schema/semantic compatibility test; parent #664 remains open for released train source/JSON schema and customer support/upgrade decisions. Tests/CI and PR pending.
- Rollback timer still deferred to customers, active MCP 0.1.9 unchanged.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=8c339b15f28b79366b6273e969b5ec0625b08fd65f4ec41fcfdbd21092eb26c6 bytes=2295 -->
## 2026-10-16 — #665 three source-only children through v0.1.23 merged; operational fleet proof still open

- [#699](https://github.com/Blacksp1d3r/runner-mcp/pull/699) 0.1.21 bounded tool-contract identity classification merged squash `70201f6ac138ce1fd1dfd3e91ed4f1f7c4b6fd08`. Exact head validation `38897275967`, Ubuntu `38897275912`, attribution `38897275777` all SUCCESS. Failure Museum RMCP-F-0038/RMCP-F-0039 fixed and complete (strict actual bool trust flags).
- [#700](https://github.com/Blacksp1d3r/runner-mcp/pull/700) 0.1.22 bounded tool inventory duplicate-ID/name/schema/revision preflight merged squash `26c135952b2786e498871c68b37dcdb1900a26ea`; exact HEAD CI validation `38898006036`, Ubuntu `38898006091`, attribution `38898006047` all SUCCESS.
- [#701](https://github.com/Blacksp1d3r/runner-mcp/pull/701) 0.1.23 typed alert digest/cooldown source merged squash `10501c1d28ef050ecfc61f7b341487e7ead47d2b`, exact head `88b8c81d15a664998b988ef02201f74875593090`, validation `38898938032` (Ruff/pytest, build, demo), Ubuntu `38898937966`, attribution `38898937757` all SUCCESS. Child TASK/STATE COMPLETE_SOURCE_ONLY. Pure local per-scope/tool/reason synthetic event aggregation, no clocks, external alerting, durable state or side effects.
- Operational gate: neither registry flag input nor SHA token / namespace / tool id is authenticating by itself. No dispatcher authorization, signed live process inventory, trusted customer host/tenant policy, Fabric customer inventory/notification delivery or ACK exists. READY classification or sanitized summary is not an operation permission. Parent #665 remains OPEN; legacy customer contract #664 remains separate.
- Actual original connected Runner-MCP still last verified **0.1.9** with null active source/digest; GitHub **0.1.23 is source only**. Fabric/A6 live rollout still unqualified. No host, tunnel, keys, cron, service update, paid worker or rollback timer changed. Operator explicitly deferred timer work to customer rollout.
- Next independent work: customer-compatible old tool contract fixtures #664 or authenticated inventory/alert transport with Fabric (requires qualified authority); do not add standalone synthetic validation layers without a real use path. Keep CI exact-head and public topology redacted.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=b94d41646e0f284a1dcc6a117add97135e22683c74968c07e0a9b3935e8b52a6 bytes=917 -->
## 2026-10-16 — #665 typed alert digest source candidate 0.1.23

- #699 / #700 bounded identity classifier/inventory collision source children have both merged and CI-green, main source 0.1.22. Latest squash #700 `26c135952b2786e498871c68b37dcdb1900a26ea`. No actual tool permission granted.
- New independent source child `chatgpt/665-typed-alert-dedupe-v0123` groups sanitized typed mismatch events by caller-provided opaque SHA256 scope, tool ID and reason with cooldown, no free-text/private details, no notification, persistence or network. The source timestamps/scope/claimed reason are **untrusted unless separately attested**.
- Tests/TASK/STATE created, CI/PR merge pending. Parent #665 still requires Fabric trusted inventory and customer alert delivery/ACK. Running original connected MCP remains 0.1.9 with null active revision/digest. Rollback timer postponed until customers. No host mutations.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=823ec8ba20f4ddcbb18d5187e6e5b2a29315f87e53e1262df84afd56eb6606bc bytes=1837 -->
## 2026-10-16 — #665 source children through 0.1.22 merged; actual live identity remains unqualified

- PR #699 source-only bounded tool metadata classifier merged squash `70201f6ac138ce1fd1dfd3e91ed4f1f7c4b6fd08` from exact tested head `7d14aa23dddfd8557c20e12471a0e8041ff171a2`. Full CI validation `38897275967`, clean Ubuntu `38897275912`, attribution `38897275777` all SUCCESS. Failure Museum RMCP-F-0038 Ruff test fixture and RMCP-F-0039 nonboolean truthy trust flag fixed / source-complete.
- PR #700 source-only bounded inventory collision guard merged squash `26c135952b2786e498871c68b37dcdb1900a26ea` from exact tested head `b7457faaf6e38307af2c749954764a2991278a3c`. Full CI validation `38898006036` Ruff/pytest/build/demo, clean Ubuntu `38898006091`, attribution `38898006047` all SUCCESS. New source v0.1.22, child state marked COMPLETE_SOURCE_ONLY.
- **Important:** typed comparison READY, unique tool metadata and consistent tool inventories are not authorization or real trust. Registry/operator custody and authenticated actually loaded serving process, caller+tenant/host policies, enabled tool admission and persistent alert deduplication/delivery are still absent. #665 OPEN; legacy #664 contracts separate. Never use these source helpers alone to promote a deployment or dispatch a tool.
- Original client still last observed 0.1.9, source_revision=null, artifact_digest=null. Source 0.1.22 not installed. No host, tunnel, secret, cron, model/worker activation or rollback-timer mutation. Rollback timer intentionally postponed until customer phase.
- Follow-up source lane candidates are pure schema contract compatibility tests / bounded duplicate alert classification while the external authenticated inventory/custody and A6/A7 remain separately gated. Avoid duplicating merged source children #699/#700.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=62c2e6cb4b9e8730e426d0fe68f12cdd3a7489760e2a852c997638a96e7e4187 bytes=1169 -->
## 2026-10-16 — #665 stable identity first child source merged, inventory collision child underway

- [PR #699](https://github.com/Blacksp1d3r/runner-mcp/pull/699) v0.1.21 source MERGED `70201f6ac138ce1fd1dfd3e91ed4f1f7c4b6fd08` from exact head `7d14aa23dddfd8557c20e12471a0e8041ff171a2`. CI validation `38897275967` Ruff/pytest/release/demo, clean Ubuntu `38897275912`, attribution `38897275777` all SUCCESS. RMCP-F-0038/0039 Failure Museum source-qualified.
- Independent new child `chatgpt/665-tool-registry-collision-preflight-v0122` source 0.1.22: compare bounded expected/observed tool inventories for duplicate stable IDs/names, invalid schema/revision, mismatched inventory. No authenticated process inventory/registry enrollment, and READY is never dispatch authority.
- Tests + TASK/STATE present. Exact HEAD PR/CI still needed; #665 remains OPEN for actual attestation, policy-bound dispatch and alerting; #664 customer legacy compatibility separately scoped.
- Original connected MCP remains 0.1.9, with null source/artifact digest, no installation change. Rollback timer postponed until customer deployment. No host/tunnel/key/paid worker actions.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=3d6582b04ec68cc3589b961bc1a22235e0e1e7be8c37884ed8deb2f545bb7040 bytes=951 -->
## 2026-10-16 — #665 tool identity comparator source child started

- Confirmed source main at `7e3fba64a28b4ecd10786c253a5111affa45fda4` (0.1.20, after merged FASTER-13 #698). No duplicate #383 baseline work.
- New source-only child `chatgpt/665-tool-identity-classifier-v0121`: pure tool contract comparison against supplied independently trusted registry/authenticated inventory flags. Typed mismatch reasons and synthetic negative tests, no dispatch/side effects. Version candidate 0.1.21. Exact-head CI and PR merge pending.
- Critical trust caveat: boolean flags and namespace/ID/hash from a caller are NEVER a cryptographic trust anchor. Production identity still v0.1.9/null source/digest; no live alert or authenticated handshake.
- Follow-on issue #665 requires independently authenticated serving inventory/host policy, alerts and distinct customer legacy contracts #664. Rollback timer deferred to customer phase; no host actions.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=cbf3a8c0caf4d76b96839d6ac51efdc2a90975aee459b4ae62cc0dd643295a68 bytes=1898 -->
## 2026-10-16 — functional source #681 and FASTER-13 #383 phase 1a landed

- PR #697 on #681 host read failure no hidden extra Fabric preflight merged source-only 0.1.19 `1bbb46ce9061e7f453532e5000fb2a0995ee7140`, exact source head `fb37db2084946f618904318f7fcbf7dcea0d497d`; validation `38886451977`, clean Ubuntu `38886451953`, attribution `38886452030` all SUCCESS. Failure Museum RMCP-F-0036 COMPLETE_SOURCE_ONLY. PRs #695 and #696 preceding likewise merged. Parent #681 still OPEN for live client evidence.
- Independent FASTER-13 parent #383 phase 1a PR #698 synthetic local JSON framing/polling baseline merged source 0.1.20 at `844062bec7602df5131f7157f1a8ff074a41653f`, exact checked source `79633aabd751a761d9b4b27ab45b7cde03f668a4`; validation `38891328157` Ruff+pytest/release/demo SUCCESS, independent Ubuntu `38891327629` SUCCESS, attribution `38891327767` SUCCESS. Benchmark emits p50/p95/p99 JSON encode/decode and deterministic 500ms polling-delay model with explicit synthetic-only label. CI real Ruff B023 loop closure fixed as RMCP-F-0037, now COMPLETE_SOURCE_ONLY. Child TASK/STATE completed.
- NO real TCP/MCP latency measurement, event push benchmark, end-to-end speedup claim, host changes or privileged worker dispatch. Next FASTER-13 Phase 1b needs isolated authorized local loopback fixture with session/auth and trace ID; the current protected 24/7 host is not an approved benchmark target.
- Original-client MCP remains version 0.1.9, no proven serving source SHA or artifact digest. The 0.1.20 SOURCE merge is not a live installation. Operator deferred independent rollback timer to customer phase. No tunnels/keys/cron/processes touched.
- Public GitHub handover and separate parent issues #681 and #383 are canonical. Other roadmap items may proceed without waiting for a source-only review queue or rollback timer. Production update still separately gated.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=e53d0ce60a6c58bbb2c00c20ada69ff201a4da37664b4a1e168b0653f40d6cc7 bytes=1218 -->
## 2026-10-16 — functional #681 source complete; FASTER-13 #383 benchmark child underway

- PR #697 (no hidden Fabric preflight after failed host read) merged at `1bbb46ce9061e7f453532e5000fb2a0995ee7140` from exact tested head `fb37db2084946f618904318f7fcbf7dcea0d497d`. CI Runner validation `38886451977`, independent Ubuntu `38886451953`, commit attribution `38886452030` all SUCCESS. Failure Museum RMCP-F-0036 now COMPLETE_SOURCE_ONLY.
- Three narrow #681 source remedies are merged: continuity unavailable 0.1.17, snapshot unavailable 0.1.18, host error first-edge/no hidden preflight 0.1.19. Original connected MCP remains 0.1.9 until separately authorized versioned rollout. #681 stays open for live peer/relay proof.
- New bounded FASTER-13 / #383 source-only candidate 0.1.20 `chatgpt/383-mcp-local-fastpath-synthetic-baseline`: synthetic local JSON serialization baseline and deterministic polling calculation. No claims of live MCP RTT, no actual host traffic or API execution. Child TASK/STATE and CLI+tests present. Exact-head CI pending.
- Operator defers independent rollback timer until customers and has private host access later if needed; no privileged host/secret/tunnel/cron changes now.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=f61920d5df055c00b229a727e4098be68033eeaede4cdcef5987bc6ca5ae4e96 bytes=859 -->
## 2026-10-16 — functional #681 no-followup host-inspection child

- #695 (source 0.1.17) and #696 (source 0.1.18) both merged with full exact-head green CI; #696 source squash `2ac39378f69262a5e3e75934d186629ed223d271` from `f5ee909c119c1ce77966b941e9c63efac760841e`, validation 38885682444, independent Ubuntu 38885682419, attribution 38885682491.
- New source-only branch `chatgpt/681-host-inspect-no-followup-preflight-v0119`: after a failed host read, no hidden additional preflight network traffic. Failure is explicitly bounded/unavailable; success unchanged. Candidate 0.1.19. Tests, child TASK/STATE, exact CI pending.
- Running original client last verified 0.1.9; remaining Fabric peer intermittent/relay unknown. No production, paid worker, secrets, tunnel, cron or rollback timer changes; operator defers timer work until customer phase.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=9c4bc5595a03db8e1c2781a7341f248b8a48b956064a78e8dca2f9c2dfa17add bytes=1038 -->
## 2026-10-16 — functional #681 source progress through snapshot failure classification

- PR #695 v0.1.17 merged to main at `804be37993da563cdd6ed45872e50573a22b2a48` from exact CI green head `785204aea44be7c0f87a59c8641fd31bf1b55f85` (validation 38884916215, clean Ubuntu 38884916569, attribution 38884916186 all SUCCESS). Source-only bounded `fabric_continuity_status` unavailable now returns sanitized deny-by-default state; original client v0.1.9 unchanged.
- Distinct child branch `chatgpt/681-snapshot-bounded-unavailable-v0118` candidate v0.1.18 addresses other observed generic failure: Fabric operational snapshot bridge exceptions map to explicit bounded degraded/unavailable result without retry, secrets or extra preflight.
- Tests, TASK/STATE, source version manifests updated, newest exact-head CI still to be qualified. Parent #681 intermittent host-inspection/relay behavior and #590 runtime bridge evidence remain separate. Rollbacktimer intentionally deferred to customer phase; no host/credential/tunnel work.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=de0d0c0329d2f8faac98cc9d2bad8e136e86e9bbe5246c6fe844f2314295d29f bytes=950 -->
## 2026-10-16 — functional roadmap resumed: #681 continuity failure observability

- Operator reprioritized away from rollback-timer implementation (customer phase). Read-only original client 0.1.9 showed Fabric host-inspect fresh and snapshot v1 degraded with unknown agent-bus.relay; `fabric_continuity_status` still generic internal error, while `runtime_doctor` explicitly indicated missing private continuity configuration. No server repair required today.
- New source-only bounded child on `chatgpt/681-continuity-bounded-unavailable-v0117` candidate 0.1.17 returns explicit sanitized deny-by-default unavailable state for controlled continuity errors in existing MCP tool, keeping successful payload and audit semantics. No retry/fallback/process change.
- Parent #681/#590 remain open for live verification after eventual authorized update. Child TASK/STATE + tests and exact HEAD CI needed. No private host/tunnel/cron/key changes.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=4fa9f3f2991de33faa0e5fa625c3a1afb16c0a590ad9a2d456246f4ef2926ded bytes=1060 -->
## 2026-10-16 — OPERATOR CORRECTION: rollback timer deferred until customers

- Operator explicitly decides that independent rollback-timer work is NOT an immediate pre-customer priority; schedule it for customer rollout. Earlier handover references that suggest a mandatory timer gate before continued development are superseded **for priority and scope**, not an authorization to perform risky production changes.
- Operator can access privately owned servers when home and assist later with narrowly scoped local repair if a real operational blocker remains. Do not demand host access now, nor halt unrelated source/functional roadmap tasks for timer proof.
- Current live read-only MCP is 0.1.9 with unverified installed source/digest; source code is 0.1.16. Keep truthful version boundary; production promotion/activation still separately requires fit-for-purpose checks and explicit authority.
- Relevant issue updates: #669 (operator priority correction), #681 (deferral). No secrets, physical paths or host configuration copied to public repo.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=d24be70ffe836a786719d3fdaf5832b0888ef5de1f7c71ca2c23e7b5b6c8125e bytes=2182 -->
## 2026-10-16 — #669 offline signed provenance source children through v0.1.16 merged; LIVE UNQUALIFIED

- PR #693 v0.1.15 source-only detached Ed25519 builder-manifest signature preflight merged `e85b15924790d22a90b9a54cef1b55d10379d785`, exact PR HEAD `eedc369f695cabbc4ef837a822d22cc33de3d44b`. CI attribution `38871536337`, validation `38871536393`, Ubuntu `38871536397` SUCCESS. RMCP-F-0034/RMCP-F-0035 source CI/security fixes resolved and recorded.
- PR #694 v0.1.16 source-only *signed offline candidate evidence chain* merged `ee019e491c53d1d2b239cc07faa15b9f4fcaed51`, exact tested head `95e2019f62df7ecc6766d78f3cba1ac1c1755959`. Validation `38872162974`, clean Ubuntu `38872162972`, attribution `38872163036` all SUCCESS. Bounded source child STATE marked COMPLETE_SOURCE_ONLY.
- Offline proof comprises Ed25519 detached signature with independently pinned public-key SHA256, externally pinned manifest digest, wheel/module candidate SHA256 and generation path checks. This is **not** operator enrollment/revocation/expiry or process attestation; a claimant controlling both signer key and pin has NO trusted origin.
- Original connected Runner-MCP remains **0.1.9**, `source_revision=null`, `artifact_digest=null`; runtime_status active_build_provenance_verified=false, self_update_ready=false. Fabric bridge preflight has `mutation_enabled=false` and `a6_prepare_available=false`; operational snapshot still generic error in this session and separately tracked #681. No host/tunnel/key/cron/deployment mutation.
- Next technical boundary remains protected root/trusted signer enrolment (source of out-of-band expected public-key pin, expiry/rotation/revocation and release purpose), sealed installer generation and loaded active executable/module witness, independently armed A6/A7 rollback and original-client same-route ACK. These require qualified private/operator authority and MUST NOT be bypassed or simulated by public GitHub source. Umbrella issue #669 stays OPEN/BLOCKED_EXTERNAL.
- Verified main source squash #694; later documentation commits do not imply post-merge CI status. Live evidence and protected custody win over old self-update history.

---



<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=667aab916387454d5582ccebb7a29b515b7e366ceeb43e70463d776e4b10b2fc bytes=887 -->
## 2026-10-16 — signed evidence chain source child 0.1.16 in progress

- #693 offline Ed25519 manifest-signature verifier source merged `e85b15924790d22a90b9a54cef1b55d10379d785`, CI exact head `eedc369f695cabbc4ef837a822d22cc33de3d44b` attribution 38871536337, validation 38871536393, clean Ubuntu 38871536397 all SUCCESS. No trusted signer enrolled.
- New bounded child branch `chatgpt/669-signed-evidence-chain-v0116` composes signature with offline candidate receipt/manifest/generation checks. Candidate 0.1.16; CI and merge not yet qualified. Live original MCP remains 0.1.9 with source and artifact digest null.
- Actual #669 acceptance still BLOCKED_EXTERNAL on protected key issuer/rotation/revocation, immutable installed generation, actual process import/executable witness and independent A6/A7 rollback + same-route client ACK. No privileged host or tunnel mutation.

---

<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=d83319465a2fe2a388c070f18553af1c64ba862717d8288d9d50a89ff1f325da bytes=802 -->
## 2026-10-16 — #669 detached signer preflight source qualification, PR #693

- Source-only 0.1.15 Ed25519 detached verifier on branch `chatgpt/669-detached-signature-source-v0115` requires a public key whose SHA256 is independently pinned. It also validates exact builder-manifest v1 schema and duplicate-key rejection; signature over arbitrary JSON is not an accepted builder proof (RMCP-F-0035).
- Initial CI 38870971649 had a real Ruff RUF059 unused test variable; repaired and logged RMCP-F-0034. New exact-head CI must be fully green before source merge.
- There is NO actual operator-trusted signer enrolment/revocation, root/issuer policy, immutable installer or serving-generation witness. Running connected MCP still 0.1.9 with null source/digest. No host/tunnel/credential actions.

---



<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=777a66c6302d3c2a2cfa07583e007dfb149952042be57f90c906adbe73b29014 bytes=844 -->
## 2026-10-16 — #669 detached Ed25519 builder proof source child

- Main at start: `ce1a4846ce28a13569baf45a3f7fe4abd77a0c0f`, source-only 0.1.14. All previous source children #689–#692 merged, tested and marked source-only complete.
- New source-only candidate v0.1.15 on `chatgpt/669-detached-signature-source-v0115` checks Ed25519 detached raw manifest signature against a public key fingerprint supplied independently. No operator key is enrolled, no trusted signer exists, no runtime process is attested by this code.
- `cryptography` declared explicitly. Exact-head CI and PR merge pending, no production activation. Original client still 0.1.9, null source/digest. Next real #669 operational gate is trusted key custody, key revocation/freshness, immutable installation, serving process proof, rollback and original client ACK.

---

<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=bcba661b9b7389954e55746dec04017fc29976b1dea02cdb8380bec685fc5e76 bytes=1836 -->
## 2026-10-16 — #669 offline source children #689/#690/#691/#692 merged; live 0.1.9 remains UNATTESTED

- Offline source versions 0.1.11 through **0.1.14** integrated as bounded sequential children; latest source squash is PR #692 `a7e3bb30d008d655ae5b8c5fdc15813303f84935`, accepted from exact tested head `8e77d9796744a19c7ebcd6a2dfa759ed7248a3f5`. GitHub validation `38864199810`, clean Ubuntu `38864199752`, attribution `38864199758` all SUCCESS before merge.
- Candidate-only chain verifies external digest-pinned builder manifest, wheel, private receipt/Python module bytes, source/wheel identity consistency and generation directory structural containment. Fixed disconnected or symlinked/group-writable package evidence (RMCP-F-0032) and group-writable wheel/module candidate evidence (RMCP-F-0033). Child TASK/STATE files updated to `COMPLETE_SOURCE_ONLY`.
- **The installed/serving runner is still 0.1.9**, confirmed by original connector build_identity with `source_revision=null` and `artifact_digest=null`. This is correct fail-closed behavior, not evidence of a production upgrade. No private host/role/tunnel/key/deploy action performed.
- Next #669 phase is genuinely gated: independently protected builder manifest hash trust custody, installed generation sealing or equivalent protected install evidence, actually loaded executable/module lineage, A6/A7 independent rollback custody, and authenticated original-client ACK. A mutable local JSON receipt or a caller-selected hash must NEVER be promoted to active provenance. Operator/qualified private host authority is a prerequisite before any live mutation.
- Post-merge `main` CI beyond exact tested PR head remains separately unverified; check in next session without mistaking absent PR workflow on main for source test failure. Umbrella #669 stays OPEN.

---



<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=d0e75b66d9f4a05af124930d663a70ccae81004aeedf0b4fdff80abacdd96571 bytes=810 -->
## 2026-10-16 — #669 offline evidence consistency chain, source-only

- PR #691 offline versioned generation layout source merged at `c1407cc59be940451d4024b680ffa2c257ed1518` from exact-head `06437f5b91e2ce00108630a91bdb821e408963ad`, GitHub validation/Ubuntu/attribution all SUCCESS. The original connected server remains 0.1.9 with null active digest/revision.
- New distinct child branch `chatgpt/669-offline-evidence-chain-v0114` candidate 0.1.14 composes manifest, wheel, receipt/modules and generation layout as **offline checks only**. No independent trust root, signed receipt or active serving process proof; no production mutation.
- Source child needs exact-head CI, PR and handover. Umbrella #669 OPEN for trusted pin custody, installer/immutable generation and original-client ACK/A6/A7.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=9697a3cd044806a7386abff9824434a930f8d4273d6456280dd625d6a118b934 bytes=867 -->
## 2026-10-16 — #669 source progress through generation layout PR #691

- Source-only PR #690 offline pinned builder-manifest preflight merged into main at `215218cd06786838ca3e7ea86ae770b07eec4a84` after exact-head CI success (validation 38861301736, Ubuntu 38861301729, attribution 38861301743). No trusted signer or active runtime claim.
- New independent PR #691, branch `chatgpt/669-immutable-generation-preflight-v0113`, candidate 0.1.13: structural generation directory name/source/wheel identity and path/permission checks; does not attest immutable bytes or serving process. CI requires exact head green before merge.
- Original connected MCP still 0.1.9 with source/digest null. Production/tunnels/keys untouched. #669 remains open for trusted builder source, installed byte proof, live serving process generation and A6/A7 rollback/original client.

---

<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=831985b951ffc0f7e0f525b70f021491e52118a56b1e29cbdf2e6a0ac2489ad4 bytes=998 -->
## 2026-10-16 — #669 builder-manifest source child in progress (PR #690)

- PR #689 source-only candidate receipt stage was merged to main at `4a7a03fb9f0785a5d8fe20e4a3ba2176b2ff508a`. Current main before next child was `f563cb49e2f3fa8db81f3239c1f118e0922ddc44`.
- New dedicated #669 source child PR #690 on `chatgpt/669-pinned-builder-manifest-v0112` (candidate 0.1.12). Performs offline validation of a SHA-256 manifest pin obtained **externally under independent trust** and wheel bytes. It never marks an active process verified and is NOT an installer or signing authority.
- The manifest comparator now hashes and parses exactly the same read bytes, fails closed on duplicate keys/deep nesting. RMCP-F-0031; tests and exact-head GitHub CI still need terminal reconciliation.
- Connected server still 0.1.9, no trusted source SHA/digest. No approved immutable venv activation, A6/A7 journal/rollback or authenticated same-route ACK. Source changes do not qualify production rollout.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=82f49d4464928697d810ee7ea7437092a8cfa928ebbfade1d5f5da053bebdde9 bytes=1318 -->
## 2026-10-16 — #669 offline receipt source child merged; serving runtime NOT attested

- Bounded child PR #689 merged via GitHub squash at `4a7a03fb9f0785a5d8fe20e4a3ba2176b2ff508a` from exact checked source head `b2f0b0138849195cc5eba94df4c8dcef80547148`. Validation 38860034267, independent clean Ubuntu 38860034274, attribution 38860034268 and 38860276351 all SUCCESS before merge. This is **0.1.11 SOURCE ONLY**, no published release/host activation.
- Child `roadmap/children/669-artifact-receipt/STATE.md` is now COMPLETE_SOURCE_ONLY. New file candidates compare offline wheel/module hashes and atomically create PRIVATE candidate receipt; they are NOT a trusted independent build-witness and never expose active provenance as verified.
- Original connected MCP still reports version 0.1.9 with null live source/digest; Fabric A6/A7 and independent serving-generation receipt remain unqualified. Do not equate main merge or 0.1.11 version declaration to an active upgrade.
- RMCP-F-0029 and RMCP-F-0030 record the path/competition defense and actual Ruff import-sort failure/fix. #669 remains open. Next qualified lane: independent trust-root/builder manifest, immutable environment and actual serving process witness, then safe release/rollback/ACK. Post-merge `main` CI must be separately reconciled.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=565a77e991ffc5e8a584f72c9339d210ac27bb62073c7ef7916aa61ffdecb83b bytes=1762 -->
## 2026-10-16 — #669 offline receipts, 0.1.11 source-only DRAFT PR #689

- Operator-approved source lane is `chatgpt/669-offline-artifact-receipt-preflight`, PR #689; `main` remains 0.1.10 (`ff165118...`); connected serving runtime last verified 0.1.9. No host/keys/tunnel mutation.
- Offline verifier compares wheel SHA-256 and complete Python-module manifest, rejects symlinks/unlisted native modules/malformed and nonprivate receipt, and ALWAYS returns `active_build_provenance_verified=false`, null active source/digest. Candidate receipt writer creates 0600 owner-only, create-once atomic file and distinguishes uncertain effects after publish. Neither component is wired into trusted installer/serving runtime.
- Previous validated source head `93b91686d9ed0f862a6021f02e41e2e1a3b88117` had CI validation, Ubuntu install and attribution SUCCESS. Subsequent source fixes add explicit absolute-path enforcement, `..` rejection, linked-ancestor rejection, real concurrent create-once race test, and associated regressions, recorded RMCP-F-0029. Latest code/test head `1a53ddc81f53e1755bfe845441ebb02df605a7af`; its CI still requires exact-HEAD qualification.
- Blockers: trusted independent build manifest/verification, immutable release environment, installer-generated evidence bound to wheel/modules and executable generation, actual serving-process verification and original ChatGPT same-route ACK. A6/A7 rollback authority separately qualified. Keep #669 open / PR #689 DRAFT, no production deployment.
- Next bounded action: reconcile exact PR head and its CI; fix genuine failing test if present. Then prototype verified builder receipt issuance under independent trust root; do NOT promote a self-declared receipt into runtime build identity.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=2e7d1ec8d97529792df3f96b01eca6019b90ab149b7ee42f07f690e2ead3b826 bytes=1812 -->
## 2026-10-15 — live 0.1.9 confirmed; tunnel runtime identity remains unqualified

- Original connected client now reports loaded Runner-MCP **0.1.9** and its installed distribution 0.1.9. `fabric_bridge_preflight` returns `ready` with Fabric source `51c37f1eac65951e15a5122b89f368aa6e18c1f5`; `fabric_host_inspect` and `fabric_operational_snapshot` now return bounded results. Fabric relay status remains honestly `degraded=true` with `agent-bus.relay` unknown. This supplies live follow-up evidence for regression #681, but does not prove original-client ACK after a controlled version rollout.
- `runtime_doctor` returns 1 FAIL (`self_update_runtime_activation:active_revision_unavailable`) + 3 warnings. This is **intentional fail-closed #669 behavior**: `build_identity.source_revision` and `artifact_digest` are null because installed/loaded wheel provenance is not independently attested. Do not substitute historical `self-update-state.json` commit for the active process.
- `tunnel_topology_refresh` returned `blocked/runtime_identity_unavailable` on the same connected client. Source fix in progress on this child branch for v0.1.10: classify missing `tunnel-health.url`, unreadable local health endpoint, invalid JSON/schema, absent/invalid process instance ID **using exactly the existing loopback GET**, before any credential-bearing topology heartbeat. Do not assume missing local health means another host owns the tunnel. No tunnel, server or key mutation here.
- Fabric A6 binding remains `not_configured_0_of_11`, self-update is not qualified, and Q7 Claude host/listener is not admitted. Live host routes, independent rollback and installed artifact digest must be verified before new update. No mandatory external code reviews; exact HEAD CI and protected operational gates continue.

---


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=86ca6ebd5e029ebff8e4f598bd059a952ea362c3332f38fd1f06e4f6ae9eca01 bytes=2654 -->
## 2026-10-15 — 0.1.9 code merged, active 0.1.8 unchanged; manual stage BLOCKED_EXTERNAL

- Original ChatGPT connector verified active Runner-MCP 0.1.8, healthy `fabric_bridge_preflight` with fixed Fabric revision `51c37f1eac65951e15a5122b89f368aa6e18c1f5`, two available test workers and an idle test queue. `fabric_host_inspect` still responds `fabric_inspection_unavailable`; `fabric_operational_snapshot` still fails via the original connector. The Fabric agent's direct local read-only functions succeeded in the earlier physical test, with the honest snapshot `degraded=true` (relay unknown). **The live regression #681 remains OPEN.**
- Source-only fix for absent optional peer tools and wrong component ID is merged as [Runner-MCP PR #683](https://github.com/Blacksp1d3r/runner-mcp/pull/683), squash `e7cb9162d686b5992b3862a4b61f85980cbdfbd4`, version **0.1.9**. Exact PR HEAD `b7e58d67a8e7164a38e1dbd1294c82f331e6ece5`; validation `38630452366`, independent clean Ubuntu install `38630452355` and attribution `38630452496` all SUCCESS. Four version registry files were independently checked against merged main.
- Runtime `self_update_ready=false`, active artifact digest/source attestation unavailable (#669), doctor 1 fail (active revision unavailable) + 3 warnings. Therefore **no stock self-update**. The unapproved source PR CI artifact is not an approved production release. Fabric A6/A7 #942/#943 are separate unqualified fleet gates.
- An operator-local **stage-only** Python helper is prepared outside GitHub and syntax-checked. It pins exact merged main commit 0.1.9, builds a wheel beside active 0.1.8, validates version, installed code checksums and six-role candidate cron bytes; it explicitly does not change the launcher, cron or tunnel. A separate offline root activator prototype is also syntax-checked to arm a persistent independent rollback timer before any six-role switch. **Neither helper was run on the private host; wheel receipt/physical timer do not yet exist.** Script source/artifact remains in the current private ChatGPT conversation, NOT the public repo.
- **BLOCKED_EXTERNAL next:** owner uses an authorized private computer and runs stage-only helper on designated host; compare receipt, exact active executable and signed source identity. Only then prepare operator-approved maintenance window, inspect persistent supervisor/rollback under root, activate six roles once, prove original-client host/snapshot, and disarm rollback after independent checks. If acceptance fails, allow independent rollback and do not close #681. No remote broad-shell replacement, token disclosure or paid model call authorized.

<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=db15143722074c72718866cd8bc9e23ef81ae71782ba8d7a7c1858805c6c7885 bytes=1835 -->
## 2026-10-14 — Runner-MCP 0.1.8 cutover plus Fabric bridge regression

- Operator completed controlled pinned Runner-MCP `0.1.8` standalone release activation with independent rollback timer, six autostart role-lock/executable checks (four direct Python CLIs, two Fabric children), and original connected client version/health verification. One systemd-owned tunnel retained; duplicate cron tunnel disabled. Rollback timer disabled after confirmed checks. No claim of physical rollback fault-injection.
- Managed local-custody Fabric update to `51c37f1eac65951e15a5122b89f368aa6e18c1f5` completed and both Fabric cron children restarted into new slot. Original Runner-MCP connector sees Fabric handshake `ready` at exact revision, with no active/queued test jobs and two configured test workers.
- Regression after Fabric restart: original connector host-inspect `fabric_inspection_unavailable` and operational-snapshot tool error, although same Fabric slot local host inspection succeeds and its snapshot returns `degraded=true`, relay UNKNOWN. See new bounded diagnostic #681, topology and RMCP-F-0028. Source analysis: full bridge's reconnect path may mistakenly demand optional A6/synthetic tools despite preflight allowing absence; exact live root cause requires isolated session/catalog evidence. Keep no replay after stale unknown-effect failure.
- Active Runner-MCP wheel revision/digest unverified by design (#669); doctor 1 fail + 3 warn. Fabric A6/A7 host-level independent rollback/notifier not verified (#942/#943). No bridge authorization weakening, unbounded shell, host mutation or new tunnel.
- Documentation branch `docs/topology-live-update-20261014`; GitHub merge/CI remains to qualify separately. Next: safe #681 bounded source test and original path acceptance; topology documentation alone is not the repair.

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
<!-- doc-memory-backup/v1 sha256=7e91ab604fafeb37cd91186bb8e1e51595aac656027bfbc090ca2b0bb1310648 bytes=1145 -->
## 2026-10-10 end-of-session egress source audit — RMCP-F-0024 OPEN

Independent offline Python stdlib inspection verified that default `urllib.request.HTTPRedirectHandler.redirect_request` on 301/302/303 POST forwards the original `Authorization` header on the resulting GET (only content-length/content-type omitted). Default `urllib.request.build_opener` includes ProxyHandler plus HTTPRedirectHandler. Runner-MCP `LocalMCPClient._post` currently uses `urllib.request.urlopen` with the local Bearer attached; original loopback endpoint validation cannot alone prevent an inherited proxy or redirect egress. Central Failure Museum **RMCP-F-0024** recorded as `OPEN_SOURCE_RISK_NO_LIVE_LEAK_PROOF`; GitHub #590 comment filed. No network request, raw token, actual redirect, leak or process compromise observed. Next source child `roadmap/children/590-local-mcp-transport-egress/{TASK,STATE}.md` UNCLAIMED, model safe fixed no-proxy/no-redirect opener after Fabric source #1446, with synthetic hostile env/redirect regressions. This is *separate* from fully merged PR #650 no-replay fix and still requires A6/A7 before any installed rollout.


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
<!-- doc-memory-backup/v1 sha256=534733232a104364a8548a0ce8c4e70519ced6f9c152bd1545dbb2c0126148a5 bytes=3855 -->
## 2026-10-10 evening — Claude Q7 diagnostics source landed; execution still NO_DISPATCH

User priority: use the ALREADY installed Claude Pro subscription-backed worker, ideally for EnerCue P6A.1 #89. Do not install a second Claude or create a second scheduler; no Anthropic API/pay-as-you-go fallback, generic shell/host/admin, identity rewriting or automatic PR merge.

Actual connected read-only evidence from this chat on the github-runner Runner-MCP route:
- `build_identity`: `0.1.3`, source revision `a0fd964c4a6fe7e0a1506a513e9b2b4059c5453a`, fixed interface schema digest `711f96eb3d9cc5dcd2c6476f87ab70f34b69dc87c394b33d0d5b4ae8f308045f`; cannot conclude other distinct lab instance has the same code.
- One `fabric_coding_availability_qualify(subscription-auth-required, bfc5c3313a2d3fe2552ff95ea19f1415e4c1f5a9)` failed with opaque MCP error. This is **not proof Claude subscription OAuth failed** or a real Q7 round-trip, and its expected revision was a previously recorded AIfordable qualification revision, not independently verified current running source.
- `runtime_doctor` succeeded: `warn`, zero failed checks, three warnings: `fabric_continuity_status_configuration_unavailable`, `fabric_worker_qualification_readiness unavailable`, `migration_job_storage not_configured`. Explicit continuity warning is about fixed local source/CI continuity configuration (four required env binding keys), **not proven causal for Agent Bus worker routing**.
- Read-only `fabric_operational_snapshot` intermittently errors but then succeeded with `degraded=true`, `unknown_layers=[agent-bus.relay]`, `reason_code=evidence-unavailable`, `execution_enabled=false`, `mutation_enabled=false`; still NO_DISPATCH. `worker_status` test-worker capacity does NOT prove coding-worker readiness.
- AIfordable #370 evidence previously proved dedicated aifordable-coder subscription-only synthetic edit→proposal→Fabric registration (one changed path, safe retry, no paid API). Qualification listener deliberately stopped afterward; this is NOT persistent rootless worker admission. Runner-MCP #381 dedicated fixed actuator and Fabric #972 authenticated live loopback/lease/fence/return path remain open.

Delivered and **MERGED** source-only Runner-MCP PR [#643](https://github.com/Blacksp1d3r/runner-mcp/pull/643), squash `edbe8a78f82019635aff5b5795d6d126ceee99a6`, exact-head CI commit attribution `38066933996` SUCCESS and validation `38066934022` SUCCESS (Ruff, pytest, build/install, five-minute demo). Adds `fabric_coding_availability_preflight()`, zero-arg READ-ONLY safe local Q7 launch/config/operator-stop classification: `blocked/operator_stop_active`, `blocked/operator_safety_unqualified`, `wait/fabric_launcher_unqualified`, `wait/q7_private_configuration_incomplete`, or `ready-for-qualification/bounded_q7_preflight_passed`. Response always `qualification_executed=false`, `provider_session_checked=false`, `dispatch_authorized=false`. New tool does not exist on old active host until independently approved *same secure generation* fleet update; do not equate source merge with deployment.

Fabric [#1446](https://github.com/Blacksp1d3r/Runner-Fabric/pull/1446) squash `6b3081560968ccc41471815ef344450bc48b5fb6` merged exact-head Foundation/attribution SUCCESS, rejects HTTP redirects and environment proxies for bearer-authenticated worker loopback. No live host/tunnel was changed.

Next: independently qualify correct host dedicated account/service lifecycle #370/#381, real authenticated Q7 availability #972 and shared durable Fabric issuer/lease/fence #1398/#1400. Preserve A6 #942/A7 #943 independent safe fleet update gate and uniform Runner-MCP security code #1439. EnerCue #88/#89 stays unclaimed/no model task started until actual qualified same-route admission. Cross-project AGENT_EXCHANGE and diagnostics updated separately.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=0402237194297e9d69427516100897adb367889f7ed9f8f4878952bf728c7ef1 bytes=2730 -->
## 2026-10-10 — F30 common security code / host tool admission (SOURCE ONLY; live fleet still divergent)

Operator binding: every enrolled Runner-MCP installation must converge to ONE exact promoted source/artifact/tool-schema release. Host-specific permissions remain explicit local denials, not missing tool names; no separate code generations for small workers. Observed two intentionally distinct installed MCP instances 123 source commits apart and 63 vs 68 source tool declarations; present development main has 69. PyPI version remains 0.1.3 on both. Primary installed source was modified after process start, so loaded process identity remains UNVERIFIED. Connected `runtime_status` errors have unlocated failure edge (#590); do not claim that divergent sources caused them or invent a second tunnel.

Merged source-only PR [#641](https://github.com/Blacksp1d3r/runner-mcp/pull/641), squash `4e32a260d46bb28bbcfafbf3556e4ced80a486a7`: `host_tool_admission.py` evaluates fixed `HOST_TOOL_NOT_PERMITTED` unless exact registered tool names, active process release SHA/schema digest, expiring separately qualified host policy and explicit per-tool grant all agree. Tests prove same catalogue with denied primary OCR and potentially permitted lab OCR; stale runtime/unknown/expired/mismatched catalogue or shared high-risk tool is denied. Exact-head commit attribution `38065390605` and Runner MCP validation `38065390596` (Ruff, pytest, wheel build/install, five-minute clean demo) SUCCESS before merge.

**NOT YET ENABLED:** PR #641 is a pure admission decision, not wired into MCP dispatch. New child [#642](https://github.com/Blacksp1d3r/runner-mcp/issues/642) tracks trusted host binding, actual active process build/catalog identity, fixed audited tool-denial responses, negative/positive first-party live test and correct response-return lineage. Previous docs policy PR #640 remains OPEN after tool safety blocked merge; do not pretend it landed or bypass tool safety. No service, token, tunnel or host changes took place.

Fabric A7 #943 was re-opened after premature completed marking. Merged Fabric source-only #1443 offline fsynced idempotent watchdog, #1444 independent prior-wheel escrow with exact receipt binding, #1445 isolated end-to-end disconnected synthetic rollback. Real separate on-host watchdog, source/wheel/service restore actuator and physical A6 #942 off-target journal/ACK/rollback tests remain OPEN. Runner-MCP #341 owns fixed host execution; Fabric alone schedules fleet updates. Operational central database/verified backups and tenant/lease authority are not proven. Do NOT automatically roll live protected hosts until A6/A7 recovered-control-path proof and qualified canary are complete.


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
<!-- doc-memory-backup/v1 sha256=a30ab9f046cc18009d34661d1ff870363b20fa33041379241a3094a926dff719 bytes=1234 -->
## 2026-10-10 — Runner-MCP main after PR #626
#626 safety(#587): final independent archive mirror verification is **MERGED** via `5aba8423594290a7837208e53721234dfe0df778` (exact reviewed PR head `abd2c4eb05348b86b87e09f65acd5cf149d98972`). GitHub Actions attribution run `38038139765` and full validation `38038139723` all SUCCESS. #587 and #588 remain OPEN, 0 live independently mirrored release archives and 0 recovery proof. No deletion/cleanup/mount/service/production mutation.

#590 status split: doctor structured 0 fail / 3 warns, but status and identity generic tool error. Source currently re-raises raw manager exception text from `runtime_status`; diagnosed as plausible error-handling/sanitization gap, not yet proven root cause, recorded in issue #590. F34 repository mirror activation distinct and remains unconfigured.

AIfordable draft #553 CI red due 9 legacy test clocks (2026-10-08) versus storage authority registry review (2026-10-10); issue documented in PR comment. Fabric #1397 operator-qualified namespace/bootstrap pending. Physical path remains #537 -> #1397 -> #586 -> #587 two immutable copy receipts -> #588 genuine no-network reader/bootstrap recoveries -> provider artifact disposition only then.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=7106d08cfc03986655b9fe22ccd8ddf35cb011d5880f748d29bb622269a0abb7 bytes=1733 -->
## 2026-10-10 — Actual current Runner-MCP state after chat rollback
Prior #621/#622/#623/#624/#625 **already MERGED**; #625 exact-head `ea88bb010cfc866bdf0ee8e1de7299be8c4fd8e9`, attribution `38030008919` SUCCESS and full validation `38030008996` SUCCESS including clean demo; merge `2e274c5b4ed9bf14842803a832689f79cbb805c9`. Do not restore old pending-CI status as current.

Current source child of #587: draft [PR #626](https://github.com/Blacksp1d3r/runner-mcp/pull/626) `fix/587-final-mirror-reverification`, HEAD `abd2c4eb05348b86b87e09f65acd5cf149d98972`; attribution `38038139765` SUCCESS; validation `38038139723` IN_PROGRESS (check again before merge). Post-second-copy finalization revalidates safety, pinned pair, volume admission, secondary integrity of **both** protected archives and pins again. Four bounded tests; no live binding or copy.

Cross-project storage gate: AIfordable #553/`#537` draft red CI `38035068769`, failure = 9 stale 2026-10-08 topology test clocks versus canonical 2026-10-10 registry (1,352 passed). Root cause sent to owning PR comment. Fabric #1397 policy/read gates merged (#1426/#1427), live namespace/bootstrap still OPEN. Runner-MCP #587 and #588 OPEN, 0 actual second-disk protected copies or offline recovery proof. Never prune provider archives merely to free GitHub quota.

Read-only connector probe #590 partially works: doctor=warn 0 failed/3 warning, runtime_status and build_identity generic internal error, F34 mirror activation unconfigured. No host, service, tunnel, mounted media, job, credential, deployment or physical backup actions performed. Next = #626 full exact-head CI then dependent live authority/storage admission chain, or independent bounded diagnostic work.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=3d60a0cf3bcdec1d0cd262c6451edcf050caf5a59ea2e1048742bd60b75f0515 bytes=1217 -->
## 2026-10-10 — latest protected-storage prerequisites and CI

Runner-Fabric #1426 (policy-only namespace admission) and #1427 (source-only trusted authority inspection) are now merged, but NO operator-qualified live provider or private dedicated namespace bootstrap exists. AIfordable #537 canonical fresh host/runtime/independent-volume machine authority remains OPEN. Thus Runner-MCP #587 and #588 remain OPEN: zero verified physically independent active+rollback mirror receipts, zero real offline restore proofs.

PR #624 protected set drift before copies and final verification exact head `b962dcaff11a78b2ae244fe14f59399555c41837`, attribution `38029722100` and validation `38029722174` both SUCCESS; squash merged `8460283b1fe34ffd2fe4be9426682ff3d1cf6f83`. PR #625 independent restore-qualification protected set drift guard was restacked on subsequent main (including #624) to head `ea88bb010cfc866bdf0ee8e1de7299be8c4fd8e9`; attribution `38030008919` SUCCESS, validation `38030008996` Ruff/pytest and artifact SUCCESS, clean demo IN_PROGRESS at last check. No merge until exact-head full green. No infrastructure changes, file copies, deletes, mounted-volume actions or test receipts presented as real.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=8748e5239f86831102028a657e2878ef2ca05f8e5ed1ddb03b07d7ed7d307ea3 bytes=802 -->
## 2026-10-10 — #623 full storage re-admission MERGED (supersedes prior WAITING_CI)

Draft #623 head `80058882e30487d251ff347c5e34af3ecbb30c40`: attribution `38029219757` SUCCESS and full validation `38029219729` SUCCESS, including Ruff/pytest, release artifact, clean demo; squash merged `d755cce23a18130189335d8ad6775f80f19d8525`. Pre-copy admission in the source-only protected mirror orchestrator now rechecks full versioned #586 readiness before EVERY copy, not just `ready=True`; regression tests cover device/mount degradation after first copy and schema drift before first. Real independent storage remains NOT connected: AIfordable #537 and Fabric #1397 open, #587 and #588 live physical acceptance open. No backup copy, archive pruning, server/tunnel/runner mutation or restore performed.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=61fbcfffd14f4347da57bb15c25838a13ea2ed9af2f3b8efc0e36d4a076dd638 bytes=3122 -->
## 2026-10-10 — HIGH PRIORITY backup safety gates integrated; PHYSICAL BACKUP STILL BLOCKED

User explicitly prioritized #587 (real independently mirrored protected releases) then #588 (actual restore proof) to unblock other projects. Both issues MUST remain OPEN until on-host authoritative physical evidence. Existing #586 zero-arg read-only separate-volume readiness already merged via #610; its live status was not available in this conversation (runtime/safety connector generic internal failure). Do not mistake source tests or device-number difference for genuine independent physical disk readiness.

#587 child PR #621 exact head `832cf4ea4157cfa32797038df297fd37831cf7f1`: attribution `38026327476` SUCCESS; validation `38026327510` SUCCESS (Ruff, pytest, release build, clean demo); squash merged `823b11160f7c0b671ae6d0b250ac1f24aae2015e`. Source-only `ProtectedReleaseMirror` orchestrator: backup action+stop/retention gate, exact two trusted distinct protected SHAs, complete exact #586 readiness schema, independent-device admission, verify primary custody before each copy, fixed-adapter exact mirror receipt, verify secondary each, success only both; partial copy cannot yield success; negative tests included. No MCP mutation endpoint or concrete private adapter/pins bound; **0 verified live copies**, source-only.

#588 child PR #622 exact head `d7d2eed1d97a4637769efd717a6c7b350652e62b`: attribution `38026689570` SUCCESS; validation `38026689559` SUCCESS (Ruff/pytest, release artifact, clean demo); squash merged `b62efbda768c7cf2f56eea22ec3764f18788e94c`. Source-only `ProtectedReleaseRestoreQualification` proof gate: requires two exact protected SHA-bound secondary archive receipts, real installed local-custody reader, offline disposable bootstrap preflight/apply/rollback, cleanup receipt, transaction unchanged and no live changes; synthetic negative tests. NOT wired to actual isolated first-party import/reader/bootstrap lifecycle; **0 independent-volume restore proofs**. Do not close #588.

Owner dependencies before ANY physical action: AIfordable #537 private machine-readable primary runtime -> independent physical storage volume + freshness authority; Runner-Fabric #1397 fixed release-archive namespace admission/bootstrap distinct from F34 repository mirror namespace. Cross-project owner priority comments posted. Only then do #586 live readiness under correct managed identity, bind real trusted protected active+rollback pins, invoke first-party `control_plane_bundle_mirror.py` immutable copy semantics with full verification for both and no overwrite/delete, then #588 via `control_plane_archive_import.py`, installed `FabricUpdateManager._validated_bootstrap`, and isolated no-network preflight/apply/rollback against disposable owner-private state with cleanup+no live transaction change. No generic shell/Desktop Commander/sudo/mount bypass; zero private paths/devices/credentials in public docs; do not delete provider archives. Keep #585/#587/#588 open. No host, tunnel, runner, credential, service, rollout, deletion or production update was changed in this session.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=c0f44172f51a70877dfd1db14bd2ec6a3a5dd18dccfd8000eeed5f19937cd52b bytes=2318 -->
## 2026-10-09 — Final landing: A6 doctor #518 and F36 read-only relay #412 exact green MERGED

- Existing #519 source-baseline drift PR CLOSED WITHOUT MERGE because current main already has stronger, tested source/installed drift and unavailability checks, active runtime revision evidence and sanitized `runtime_doctor` source status. Never overwrite current main with stale #519. Separate queued-to-activation TOCTOU review remains open.
- A6 sanitized diagnostic PR #518 exact head `8c9683a16dcbccece78a0d08a6722fa19dee5cf2`: attribution `37984556255` SUCCESS, full validation `37984556225` SUCCESS (Ruff/pytest, artifact, clean demo), squash merge `62c6832338370190e9b9dcee69478fa288031c61`. Adds fixed A6 state-root classification / binding count to existing `runtime_doctor` with no private values; A6 root expression was checked identical to existing restart resolver; deferred onboarding env import avoids module startup circular dependency. No live self-update, agent restart or A6 campaign. #509 live acceptance remains separate.
- Existing F36 continuity relay PR #412 was selectively restacked in place to retain already merged MCP tool/managed Runner-Fabric operation. Adds only fixed no-argument `fabric_continuity_status` over existing Agent Bus bridge, explicit loopback MCP executor dispatch and adversarial field validation. Exact head `2c5e7c0233613ac8da76b4b734f2163efb8e1e2e`: attribution `37985552722` SUCCESS, full validation `37985552667` SUCCESS (Ruff/pytest, artifact, clean demo), squash merge `7ccb65a6ad5d734614e2384a309c126c5607d47b`. Issue #410 CLOSED as SOURCE completed, not proof of deployed Agent Bus route.
- Separate dormant self-update supervisor PR #438 reviewed: `ServerActivationProofMiddleware` may consume restart marker before downstream ASGI handler returns success; potential premature activation proof. Review posted on existing PR, no merge/host mutation.
- External ChatGPT connector/tunnel return-generation identity #590 STILL OPEN and unproven. No active tunnel/service, customer production, CI runner, credentials or runtime deployment changed. Next safe task: reconcile existing #438/#618 and other owned PRs with current main; do NOT activate supervisor without successful-readiness marker regression tests; runtime A6/F36 acceptance remains separately gated.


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
<!-- doc-memory-backup/v1 sha256=cbd7d4f8a24145745121fc23da934798067101b77f83cc99d2561db554dbd8e9 bytes=1403 -->
## 2026-10-09 — #619 exact-head GREEN and MERGED (supersedes WAITING_CI)

New bounded source-only PR #619 (`fix/windows-service-backend-admission-20261009`) exact head `b426692798092edf263d0182a205ae7ba9a6dc2b`, attribution run `37975695602` SUCCESS, full validation run `37975695551` SUCCESS (Ruff/pytest, built release artifact, clean demo), squash merge `bac86a97f1493ff943ef5f3d01228814e3ed61c0`. `ServiceManager._backend()` refuses default Linux SystemdUserBackend on Windows/unsupported host before instantiation; existing Linux and explicitly injected backends unchanged. Three regression cases passed. This does NOT implement Windows SCM, change actual Windows startup, grant remote authority, or activate any server. Broader #489 remains open for least-privilege SCM adapter and isolated Windows CI.

This session's other exact-green source merges: Faster shadow #460 `6a9ed29197ee7b58c8c6a672c313dfc4edccc160`, first platform contract #490 `816c7e5abd5ddbf91d0e580e6a7102bb0308faf0`. All are GitHub source changes only; no runtime/self-update/tunnel, CI enrollment, credentials, production/worker mutation. #590 remains OPEN, external response return route unqualified. Prior temporary WAITING_CI paragraphs below are superseded. Safe next independent work is review/reconcile existing owned open PRs (#526, #519, #518 etc.), not duplicate or merge without fresh head and ownership checks.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=549946551c3f65dbeb49ee46fd756df041f67547fb7d69b082456139c0d88425 bytes=1412 -->
## 2026-10-09 — Faster-13 eventfd shadow + Windows host contract

#460 (shadow-only shared-memory/eventfd benchmark) exact-head attribution `37974721744` and full validation `37974721750` GREEN; squash merged `6a9ed29197ee7b58c8c6a672c313dfc4edccc160`. Added 5s response deadline and guaranteed worker cleanup on failure with positive and negative tests. Not a production transport or OCR throughput improvement.

#490 (host-platform capability contract) exact-head attribution `37975249864` and validation `37975249793` GREEN; squash merged `816c7e5abd5ddbf91d0e580e6a7102bb0308faf0`. Platform family `supported` is not Windows backend readiness: explicit `serviceAdapterImplemented` false for Windows, true for Linux implementation, false unsupported. Runtime Windows SCM not installed or qualified.

#619 implements a narrow further fail-closed guard on default service-manager backend selection for non-Linux. Latest head `b426692798092edf263d0182a205ae7ba9a6dc2b`, attribution `37975695602` GREEN, full validation `37975695551` IN_PROGRESS. No merge until exact-head green. Linux normal/injected test backends remain unchanged. Subsequent Windows SCM implementation requires separate least-privilege, isolated Windows CI and deployment approval. #489 remains broader owner.

#590 external tunnel return-path identity remains OPEN; #599 source freshness guard already closed. No live host/tunnel changes.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=d34c0c756cd0a151803799360753a616c9d3f41787c17fd6d4199fbef2edf575 bytes=1153 -->
## 2026-10-09 — Final landing: #456 fully GREEN and MERGED

Supersedes earlier #456 WAITING_CI: PR #456 exact head `c2ff700ed4e87cd0a6dd400975a5c47c4016c2a8`, attribution `37962833940` SUCCESS, validation `37962833262` SUCCESS (Ruff/pytest, release artifact, clean demo), squash merge `fc034b094c633b51889e2a13cc86727e2b1941fe`. Together with exact-green merges #465 `365a7a1f32f82e01da75004b800ed2948516fa9e`, #467 `4bba36e877d96246c93eb8064d6bf0d4af72de05` and #613 `ae2eac3f4e38574d4405460e14f7b8cad122e4d4`, all four code PRs are integrated; no live server, CI selector, tunnel, credential or production transport mutation. New next-safe CI-aware action in following session: reconcile existing stacked PR #460 against merged #456 and newest main (do NOT duplicate PR), inspect CI and rebase only using exact branch name. #458 is a temporary hosted benchmark lab and explicitly DO NOT MERGE. #590 external connector response delivery still OPEN despite local JSON-RPC ID guard; remote health dispatcher/response-delivery snapshots remain unproven. #599 source-level auth freshness is closed. No OCR throughput claims from synthetic measurements.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=253f6d859ae923691c9f5296bf1088c6b6feb076b12ac3e0139fc38973b30a4e bytes=1159 -->
## 2026-10-09 — Faster-13 shadow merges #467 and #465; #456 awaiting clean demo

Exact-head attribution and full validation SUCCESS: existing PR #467 Unix-envelope E2E head `f918a91c9824f747c1a3ad429cf28d9f8960dc91`, attribution `37962618491`, validation `37962618480`, squash merge `4bba36e877d96246c93eb8064d6bf0d4af72de05`; existing PR #465 compact-envelope head `9d1344beaef929acc9bac236a6c8d692dd48b988`, attribution `37962706609`, validation `37962706712`, squash merge `365a7a1f32f82e01da75004b800ed2948516fa9e`. #456 same-Linux-host Unix IPC head `c2ff700ed4e87cd0a6dd400975a5c47c4016c2a8`, attribution `37962833940` SUCCESS, validation `37962833262`: Ruff/pytest and built artifact SUCCESS, clean demo IN_PROGRESS at last check, state `WAITING_CI`. #460 is STACKED on #456 and must not merge first. #458 hosted synthetic lab DO NOT MERGE. These are measurements only: no actual OCR speedup, live worker load, runtime transport change, service or tunnel mutation. Prior #467 GraphQL diagnostic retracted: incorrect branch name caused failure; exact branch solved it. #590 external connector still OPEN despite #613 local bridge reply-ID hardening.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=91355463691d9923c584a49d7a075dc115c468021c4622abbf5589c50d5b8d4c bytes=1216 -->
## 2026-10-09 — Local MCP reply-ID guard merged; three Faster shadow PRs in validation

PR #613 exact head `6b5dc2c2c646aba0fdc45a0ae9a08a6af83a8f97` passed attribution `37962077429` and full validation `37962077446`, merged `ae2eac3f4e38574d4405460e14f7b8cad122e4d4`; internal JSON/SSE replies without exact numeric JSON-RPC id are rejected. Externally intermittent connector/route issue #590 remains OPEN. Issue #599 source freshness was already merged via #609 and closed on reconciliation. Official upstream tunnel-client diagnostics define loopback-only dispatcher and response-delivery counters, documented in triage.

Existing shadow-only Faster PRs (no deployment) restacked to main, original PRs preserved: #467 head `f918a91c9824f747c1a3ad429cf28d9f8960dc91`, CI `37962618480`; #465 head `9d1344beaef929acc9bac236a6c8d692dd48b988`, CI `37962706712`; #456 head `c2ff700ed4e87cd0a6dd400975a5c47c4016c2a8`, CI `37962833262`. Attribution green for all; Ruff/pytest green for all, full demo pending at last check. `WAITING_CI`, no merge claim. #460 remains stacked behind #456; #458 temporary benchmark lab is DO NOT MERGE. No live service, worker, CI selector, tunnel, credentials or customer data touched.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=6e0a88fdea431c8a1d0a9ed4d752129b69bc79517e51a37c32eae5f35b46b177 bytes=617 -->
## 2026-10-09 — Faster-13 synthetic benchmark integrated

PR #514 exact head `1f329ff57e1ef5b8262f813b4a72100aa410820a` passed attribution `37957744577` and full validation `37957744262`, then squash merged `46f9a8b86dc00586cfa24a2368e146f234345d2f`. Includes existing bounded shadow benchmark and seven CLI input rejection tests. No real OCR acceleration claim, local runtime/deploy or workload change. #383 broader Faster-13 remains open. The earlier WAITING_CI note below is superseded. Connector response tracing PR #608 and sanitized playbook PR #607 also merged; #590 external return-path still unqualified.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=0361d47be00c63bf3892d73a43596f4aeaca99d8588533523b6f491faa73ef3d bytes=1178 -->
## 2026-10-09 — MCP connector response identity and Faster-13 benchmark

**Completed:** PR #607 sanitized operator playbook fully green merged `6dc5160c93815b223214302ffb50cebbb304e49d`. PR #608 existing HTTP middleware trace/request-ID negative and concurrent tests fully green merged `e0250205ee33cd39f5ffc501ff8fa86861679d30`. Tests prove local response identity, not external tunnel return path. User/operator observed enabled/active tunnel, readiness 200, zero service restarts; boot drill pending. #590 remains open for live first failing response edge, #540 generation fencing open, #333 reboot readiness open; no live reconfiguration.

**Active:** Existing Faster-13 #514 was cleanly restacked in-place onto current main, with seven fail-closed CLI argument tests. Latest head `1f329ff57e1ef5b8262f813b4a72100aa410820a`; exact-head attribution `37957744577` SUCCESS, Runner MCP validation `37957744262` Ruff/pytest and built artifact SUCCESS, clean demo IN_PROGRESS at last check; `WAITING_CI` overall. Earlier Ruff formatting failure `37957558080` repaired; no production benchmark was run. #383 remains open; no OCR throughput claim or production transport switch.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=981c8d5eae70b61c5b8e931fc99535bf9eddf31048f70ee86422590c66667f0d bytes=702 -->
## 2026-10-08 — Diagnostic topology adoption in review

Tracking: #569.

A documentation-only diagnostic architecture is being added under `docs/diagnostics/` following the merged AIfordable cross-project standard. It maps 14 Runner-MCP components, their sources, state lineage, physical store classes, public tool/result lineage, tests and reusable failures. It does not change runtime behavior, MCP schemas, private configuration, services or the active Fleet/Bewind work.

Reusable failures already indexed include local-idle versus end-to-end-busy, source authorization independent of runtime health, healthy Fabric process versus missing peer capability, and stale client tool-catalogue state.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=be6edf47d37966d90d2af5649bb638c2e8e3a0a44972632fe1e5bff416259b35 bytes=2609 -->
## 2026-10-08 — Bewind OCR source custody + scalable artifact cache merged; client refresh remains

Runner-MCP #541 / PR #542 merged as `9b0560d3b07bbd7cca548ce72d790ea5fe3f50bd`: workload-neutral private content-addressed worker artifact custody keyed by exact SHA-256 + size, with owner-only atomic storage, cache hit/miss semantics and fail-closed re-verification. No generic MCP/file-transfer/path/URL authority was added.

Runner-MCP #538 / PR #543 merged as `3af622efa95c694946814a7bc33b54e7870bff7f`: zero-argument canonical Bewind OCR source provisioner. It fetches only the fixed public eJustice sentinel `2026/02/03_1.pdf`, pins HTTPS authority, verifies exact SHA-256 `80a0fc4a561f26527aa7fb6dcc89209310f5af73a96e4e030f213faf76defa46` and size `2811759`, publishes it into content-addressed local custody, and writes a private file-backed source binding consumed by the existing staging tool. Exact cache hits avoid redownload. Normal/multi-host activation remains disabled.

Exact-head #538 validation was fully green before merge: attribution, compile, Ruff, 2323+ pytest suite, MCP Registry metadata, whitespace, built release artifact and clean demo.

Live self-update job `f1c924bb4680409caf2012da4970f6ce` completed to exact `3af622efa95c694946814a7bc33b54e7870bff7f`. Runtime status proves installed/source/active runtime revision aligned and no install recovery pending. One restart marker remains pending in the currently connected MCP process/session; the current ChatGPT tool catalog was loaded before the new zero-argument `bewind_ocr_qualification_source_provision` tool existed and does not expose it yet.

Scalability follow-up is Runner-Fabric #1249 (child of #986): content-addressed artifact publish/worker-cache replication with authorization manifests, one-publish/many-reference, backpressure, resumable replication, retention/leases and corruption refetch. #538 is the first consumer, not a Bewind-only transfer architecture.

Next exact action after connector/tool-catalog refresh:
1. confirm `bewind_ocr_qualification_source_provision`, `bewind_ocr_qualification_stage` and `bewind_ocr_qualification_run` are visible;
2. call source provision exactly once and require ready + canonical SHA/size + bindingReady=true + normalActivationEnabled=false;
3. call stage exactly once and require ready + same SHA/size + singleUse=true;
4. call run exactly once;
5. validate the bounded result through Bewind #101 and compare hashes/timing/CPU/load against the canonical route;
6. keep production/multi-host activation disabled until Runner-Fabric #1110 qualification is accepted.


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
<!-- doc-memory-backup/v1 sha256=b4e4c3358a3ec7063682ae2cf76c22557c11d73510d57415211070beb5921615 bytes=316 -->
## 2026-10-06 — Cross-project authority binding

Runner-MCP is bound to the AIfordable Infrastructure + Credential Authority. Do not maintain a separate full server/token map here. Resolve scoped current context before infrastructure mutation or credential repair; unknown/stale/conflicting context fails closed.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=64b64e18c01d78600e94cb85c3c96f5966d497368f761e3c7fac9f2edf92bb6a bytes=533 -->
## 2026-10-06 — Mandatory topology preflight

Before connection or infrastructure troubleshooting, consult the canonical AIfordable infrastructure authority at `Blacksp1d3r/AIfordable/docs/INFRASTRUCTURE_AUTHORITY.md` and Runner Fabric's topology directory. Confirm the actual host, runtime and service identity before changing configuration. Unknown or conflicting topology fails closed. Historical correction: `github-runner` was the first Runner-MCP host; `aifordable-lab` was the first Runner-MCP + Runner Fabric combination.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=4f630e053d828e29c5fccab749a729129aef9dbb8ceaac7045c2bb6478f0d5e8 bytes=981 -->
## 2026-10-06 — #451 dedicated Bewind source credential in validation

Tracking: #451; unblocks Runner-Fabric #1112/#1110.

Runner-MCP #445 is merged via #452 as `1d4957ff0787e91378dc1a46215469623fc76947` and live on aifordable-lab with restart/recovery clear.

#451 adds one fixed private credential selector for the built-in `bewind` project. When `RUNNER_MCP_BEWIND_GITHUB_TOKEN` is present, only Bewind known-project preflight/source-preflight/prepare may use it. Other projects and mailbox remain on the existing global token. Missing dedicated credential explicitly preserves current global fallback; malformed dedicated credential fails closed. MCP callers still provide only project_id and no credential value is returned/audited.

Next: exact-head CI/merge/live update. Then the owner stores the already-created fine-grained Bewind read token in the dedicated private env binding; run bounded preflight -> prepare -> register to close Fabric #1112 without touching v3.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=fad6e5a0c477aa0d786462f274f122b7f89de556c07671e4fe924d65dd4a65c8 bytes=1359 -->
## 2026-10-06 — #445 fixed worker-qualification provisioner in validation

Tracking: #445; Fabric chain #1130 -> #1113 -> #1110. Active branch: `fabric/445-worker-qualification-provision-v2`.

Implemented:
- fixed MCP tool `fabric_worker_qualification_provision`;
- exact accepted capability `bewind-ocr-qualification-v1`;
- request fingerprint recomputed locally from worker/capability/generation/plan digest/expiry/Fabric revision;
- local private worker identity/capability/generation authority;
- active managed Runner-Fabric launcher must resolve inside the exact requested control-plane update slot;
- owner-only fixed qualification config is written under Runner-MCP private config and persisted into `runner-mcp.env`;
- the same in-memory private environment is shared with existing `fabric_disposable_target_qualify`, so provision -> qualify needs no runtime restart;
- sanitized result proves managed launcher + qualification state ready and keeps normal activation false;
- no OCR execution and no active Bewind v3 interaction.

Original PR #449 was restacked once because concurrent A6 work advanced main; v2 is based on current main `10df2c8b...`.

Next: exact-head CI/review/merge. Then update the live Runner-MCP runtime, configure only the host-owned private qualification template, execute Fabric #1130 bounded binding and continue #1113.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=070ee507f92f5d29a3a4f8578cd94d19ce016539dce46c851532870c86e5c759 bytes=1128 -->
## 2026-10-06 — Known projects can materialize from trusted local source

Tracking: #401.

Runner-MCP can now consume an optional host-owned private known-project local-source map before falling back to GitHub. The MCP caller still supplies only project_id.

The local binding is schema-bound to:
- fixed catalog project identity;
- expected canonical repository identity;
- private owner-only local source directory;
- exact expected commit revision.

When present and valid, preparation clones locally with network disabled, checks out the exact revision, verifies a clean HEAD, normalizes the resulting origin to the canonical GitHub repository identity, atomically renames the temporary checkout into the existing trusted sibling destination and cleans partial state on failure.

Invalid or unsafe configured local authority fails closed rather than silently falling back to GitHub. Without a local binding, the prior GitHub preparation path is unchanged. The private binding is retained across config overwrite.

Live branch qualification included lint + unit PASS and a real bare local Git source materialization test.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=a9abeef058d192b89e363a5afd39dc48bcf0e60bf5be8a8e8c97f68597ce6a40 bytes=1097 -->
## 2026-10-06 — Local Fabric update custody is self-staging

Tracking: #442, follows local-custody update source #404.

Runner-MCP now has a bounded exact-commit staging path for Runner Fabric control-plane update bundles. The caller supplies only the full commit revision. Runner-MCP owns the canonical Runner Fabric repository, fixed builder, private temporary checkout and existing local-bundles custody root.

The staging path:
- clones/fetches only the canonical Runner Fabric source using the existing private GitHub credential;
- verifies exact clean HEAD before build;
- invokes only scripts/build_control_plane_update_bundle.py;
- reuses FabricUpdateManager local bundle and bootstrap integrity validation;
- atomically publishes only a fully validated bundle to local custody;
- is idempotent for an already-valid exact bundle;
- cleans temporary source/credential state on failure;
- exposes no repository/path/token/argv authority to the caller.

This closes the gap between provider-neutral bundle creation and the existing fabric_local_update_readiness/fabric_local_update route.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=7fae77bf6844f1eb923111d60792ce5b3f75c9329bf2fafbb2e8001e4507ea42 bytes=928 -->
## 2026-10-06 — F34 bounded mirror activation

Tracking: #431. Depends on Runner Fabric #1121 for one-time delegation of the fixed 8TB namespace.

Runner-MCP now has a zero-argument activation path that, after the fixed storage namespace is writable by the managed service identity:
- verifies the fixed inventory/mirror roots are private and writable;
- writes the canonical 11-repository desired-state snapshot into owner-only Runner-MCP private config;
- binds the existing GitHub credential into an owner-only Git configuration without exposing it in output/audit;
- persists the four F34 private runtime bindings atomically into runner-mcp.env;
- updates the same in-memory mirror environment used by readiness/preflight, so activate -> preflight works without an extra restart;
- never runs mirror reconcile/network work as part of activation.

Reconcile remains separately gated on repository-mirrors-preflight READY.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=f723c9dada196a4f9777953c6976ea32d2789d1e1fb7d606258a18ac0817e6dc bytes=1669 -->
## 2026-10-06 — A6 now blocked by stale Fabric runtime plus private Runner-Fabric authorization

The ChatGPT runner-mcp-control schema now exposes both A6 qualification proxies. Runner-MCP #427/#428 also restored bounded recovery of the fixed qualification-only Fabric Agent MCP after genuine process loss; the live restart returned `state=restarted`, `pid_changed=true`, `healthy=true`.

A full Runner-MCP restart on `55fa3d1ba46d6d6bb41b2e43d3d94e97376cf309` ruled out cached downstream MCP session state. Fabric bridge calls still fail, including A6 prepare and older read-only Fabric operations.

Bounded source evidence for built-in `runner-fabric`:
- credential_configured=true;
- source_reachable=false;
- main_ref_available=false;
- reason_code=source-unreachable-or-unauthorized;
- runtime doctor still reports Runner-Fabric Actions read unavailable/unauthorized.

The managed Fabric slot is older than A6 (#1046/#1049). Local-custody readiness was checked for current Fabric main `7af6cbf887a214f70354726c99abe9d19712b32f`, A6 baseline `5b5e71ad9ed66a9f7cec35ddb48eb7535edf3d99`, prior managed-update baseline `a8cb6835d33269bfb96ea3d8e40bc505f91b107b`, and older live-qualified `a7492aeb2bc738a4de4d19d6e515d29b1482a1a0`; none is locally staged.

Do not create an untrusted bundle ingress, another updater, or a shell/Desktop Commander bypass. Immediate unblock is either least-privilege Runner-Fabric repository/Actions read for the existing private Runner-MCP credential or a separately trusted pre-staged local-custody bundle. After Fabric is updated to an A6-capable exact revision, resume only `prepare -> self_update -> fresh A3 probe -> finalize`.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=179aceb7e9e58353f3e33072ef740e3abcfe19e3092224607b0dd0ccf76624af bytes=587 -->
## 2026-10-06 — Fleet A6 blocked only on client schema; access warning split to #417

Fresh reconciliation confirms the active runner-mcp-control catalog still lacks the two existing A6 qualification proxies. Live Runner-MCP remains operational on the previously qualified installed commit with no pending restart or install recovery. Do not rebuild the proxy or updater.

Runner-MCP #417 separately tracks the private Runner-Fabric source/Actions read warning. This is not A6 implementation work and must not weaken the fixed-repository, fixed-workflow, fail-closed update boundary.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=d25557079557a07977d03c628a60c034f63f445d626cb5cb24c57819bb49c5b8 bytes=474 -->
## 2026-10-06 — customer update readiness counterpart planned

Tracking: #414; Runner Fabric #1063; AIfordable #401.

Runner-MCP is execution-only for the new customer-update safety lane. Planned first scope is read-only semantic readiness for disk capacity/margins, RAM/available memory/memory pressure/swap/OOM, CPU/thermal/storage/power/network/restart/build/schema/recovery and returning-node trust generation. No live customer mutation or fleet policy is activated.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=afb52414cb5b523d8571b6f67643d19a128fab2fffed379fd8c385dbd37540d6 bytes=1003 -->
## 2026-10-06 — A6 qualification proxy merged and live

Runner-MCP main/live: `e88e76badad428995c026cf5ac9988607fd52069`.

PR #411 added exactly two strict Runner-MCP -> Fabric A6 qualification proxies:
- `fabric_a6_update_qualification_prepare(candidate_commit)`
- `fabric_a6_update_qualification_finalize(correlation_id, job_id)`

Exact-head validation #1138 and attribution #655 were green before merge. Live self-update job `3d3339dcad1d44838eb99825286eca8a` completed successfully; runtime_status confirms exact installed commit, operational mode, no restart pending and no recovery pending.

The remaining blocker is ChatGPT connector schema refresh: this current session still exposes the older runner-mcp-control tool catalog and therefore cannot invoke the two newly added proxy tools even though the server runtime has them.

Do not add another proxy/updater. After tool schema refresh, execute the existing A6 prepare -> self_update -> finalize path and hand evidence back to Fabric #942.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=a4ea4fc963a75837f58823adc4b489da19ba950c087501fd556adde2cbc066c7 bytes=1601 -->
## 2026-10-05 — Tunnel readiness proven through control-plane authentication; end-to-end gate remains

Canonical Runner-MCP main: 9a4f9d7a2916625617aa2ef144fc40679e549129.

Issue #333 remains open. Completed and green: #370 managed tunnel autostart, #371 managed process evidence, #372 fixed local MCP health evidence, and #373 fixed local control-plane successful-poll evidence.

Current bounded progression: COMPLETE config -> managed process active -> local MCP proven -> control-plane authenticated -> end_to_end_not_routable. Do not claim READY from config, process, local MCP health, or successful control-plane polling alone.

Upstream tunnel-client review confirms each process sends an opaque X-Tunnel-Client-Instance-Id, but the local runtime has no authoritative inventory of every other active instance using the same tunnel ID. Tunnel service uses a shared queue per tunnel; redundant clients are safe only for equivalent/stateless or session-aware shared backends. Runner-MCP targets localhost per host, so keep one active tunnel client per tunnel ID unless topology proves equivalent shared-backend behavior.

Remaining #333 gate: do not invent local uniqueness evidence or a second probe engine. Wait for Fabric A3/#939's existing qualification/synthetic-work-unit path to expose continuous durable end-to-end evidence. Consume only a bounded first-party result if/when available, and require topology/duplicate-runtime reconciliation before end_to_end_routable=true / READY.

No live autostart, tunnel restart, deployment, migration or runtime update was performed in these slices.

<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=0c6d48df8f227043e2783b0aeb721c63bf3f86dbb95adabf239f62f78f7cb380 bytes=2267 -->
## 2026-10-05 — Tunnel readiness runtime boundary merged; managed autostart next

Canonical Runner-MCP main: `2a27fb0d8236e6c06f2fd0da3b04dfced558d471`.

Issue #333 remains open. Completed this session:
- #364 / `4aae2a21...`: maps secret-free tunnel restart-config evidence into the bounded readiness state machine;
- #366 / `69b958aa...`: complete private config no longer makes `doctor` claim PASS; without separate process evidence it stays WARN / `process_not_running`;
- #367 / `7e157688...`: local read-only `tunnel-status` exposes only restart_config/state/reason;
- #368 / `2a27fb0d...`: hidden fixed `tunnel-run` executes only installed `tunnel-client run` against Runner-MCP loopback, explicitly exports the existing private tunnel ID/runtime key, requests an ephemeral loopback health listener and writes the resolved health URL to the fixed private config path.
- #363 also merged in parallel as `7b2782f2...` for A3 bound traceparent propagation; the transient duplicate restack #365 was closed after reconciliation.

Security boundary:
- no generic process scan, shell, arbitrary executable, arbitrary endpoint/argv, credential output or paid dependency was added;
- tunnel-client profile management is not reimplemented; current upstream supports env-backed tunnel ID/runtime key, a fixed MCP server URL and private health URL-file evidence;
- no live runtime update, deployment, migration or tunnel restart was performed in this session.

Next safe #333 slice:
1. admit `tunnel` as one fixed optional Runner-MCP autostart component for systemd-user and managed-cron only when `inspect_tunnel_restart_config(...) == COMPLETE`;
2. invoke only the existing hidden `tunnel-run --port <bounded-port>` path;
3. expose managed active/inactive evidence through existing autostart status, then feed that bounded process evidence into tunnel readiness;
4. only after process evidence is proven, consume the fixed private tunnel health URL for local `readyz` evidence; control-plane authenticated and end-to-end routable remain separate later evidence;
5. keep duplicate-tunnel/fencing protection explicit before any READY/routable claim.

Runner-Fabric A3/#939 is active in parallel; do not duplicate its Fabric-side trace/result/ACK/failure-taxonomy work.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=f1e59f5842a18c31253241a9e15f990bd5baa8a5fb3d44fcffa3f9c6c7bb63ac bytes=1184 -->
## 2026-10-05 — Fleet Update A2 Runner-MCP audit identity hardening merged

Canonical Runner-MCP main: `98bd8ca0de5ecdb2c16b70bbe3ff620b882e432c`.

A1 remains complete via #346 / `c37f60dc...`.

A2 progress:
- #348 / `c73298e6...` added component/version stamping and runtime-start to the existing durable audit log.
- #355 / `98bd8ca0...` replaced the partial shape with the full bounded BuildIdentity field set on every audit row: component_id, build_version, source_revision, artifact_digest, protocol_min/max and interface_schema_digest.
- Existing request_id/tool/project/actor/result/timestamp evidence remains intact; unproven provenance/protocol/interface fields remain explicit null.
- exact-head #355 validation: Runner MCP validation #1033 success; attribution #543 success; Ruff/pytest, release artifact and clean demo all green.

Do not claim #938 complete from Runner-MCP alone. Remaining cross-repo work belongs primarily in Fabric: request/connection stamping across first-party hops plus trustworthy installed provenance/protocol/interface evidence. Runner-MCP may need a later bounded slice to expose those facts, but must not invent checkout-derived provenance.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=bf9c143fe2b5ea4fbde64148229764f27f118b7223add23078b8baafb8daf464 bytes=521 -->
## 2026-10-05 — Fleet Update A2 Runner-MCP build identity merged

PR #348 merged as `c73298e601081bc85d7f850583356b9c1ee741b4`. Runner-MCP now reuses its existing durable audit log to stamp every record with `component_id=runner-mcp` and the installed package version, and emits a safe runtime-start event. No new logging service/dependency was introduced. Fabric #938 remains open because Agent Bus/Fabric and other first-party hops still need equivalent identity evidence with backward-compatible persisted schemas.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=6cc613f12a5ff2844ad611491720aa6ac0cd109ed34c1cffc8ca44201e12fa4d bytes=503 -->
## 2026-10-05 — Fleet Update A1 characterization merged

PR #346 merged as `c37f60dc6001be5f269f88506a92934bc09bf7cb`. The integration regression reproduces the observed stale-client tool-catalog failure class: MCP protocol negotiation remains green while the cached peer lacks a newly available Fabric tool, so the failure layer is `interface_schema`, not transport/protocol. No production code or runtime authority changed. Track A may proceed to A2 only after post-merge validation remains green.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=a7b0fca9188e84ac2b69029bb2e06b0d7d0f7a13d90ca917f5bd442e2a265c5a bytes=596 -->
## 2026-10-05 — Fleet Update Track A added; A1 first

Runner-Fabric v2 review narrows Runner-MCP work to concrete control-path protection. #341 is the execution counterpart; Fabric #937–#943 define Track A. First implementation is the historical incompatibility reproduction only; no production mutation.

Code inspection confirms existing self-update already has baseline-wheel/install-time recovery but not an independent post-activation commit-confirmed supervisor. Reuse the installer; do not build another updater.

Zero-cost rule: no paid software dependencies before project revenue.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=091a67a1b08bd05493b0a75a723b13652df059ccdb3f3b8e62ddc28c1348ece5 bytes=743 -->
## 2026-10-04 — bounded Fabric operational snapshot proxy merged

PR #286 merged as `e6330820a2ee58a2ec5068830c2d9a1267f2297b` after Runner MCP validation and attribution were green. Runner MCP now allow-lists Fabric's zero-argument `operational_snapshot` and exposes `fabric_operational_snapshot`, validating exact schema, pending-count relationships, capacity/age bounds, read-only flags and private-detail restrictions. Runner MCP does not reconstruct relay/Fabric truth. Fabric #876 is merged as `98baf4e2532e591d534ba893a147773aa31f644f`; live usefulness still depends on Fabric providing an explicit canonical provider. Keep #269 open until provider wiring and live proof show upstream pending work while local test workers are idle.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=605b7b337215160a37d6aa50f41e4787dbb65400f02d9977a96c1df6f6a56881 bytes=759 -->
## 2026-10-04 — operational snapshot proxy implementation in validation

Issue #269 is now implemented as a strict Runner-Fabric projection rather than a local reconstruction. PR #286 head `d43e472bb265a7314e59bb3109bcdddbab650e18` adds zero-argument `fabric_operational_snapshot`, allow-lists only Fabric's fixed `operational_snapshot` call, validates exact `runner.fabric/operational-snapshot/v1` fields/count relationships/capacity bounds/ages/read-only flags and reuses private-detail rejection. This preserves Fabric as orchestration truth. Commit attribution is green; Runner MCP validation is in progress. Dependency: Runner-Fabric #876 must first land the optional Agent-MCP source contract. Do not merge #286 before both sides are terminal green.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=55b54a74154b6965e0fcc5cd2462bb7dd96317ac2b89e42f508f09b765f2116a bytes=840 -->
## 2026-10-04 — operational snapshot gap promoted to maintenance priority

Live operator evidence showed `queue_status` and `worker_status` at 0 queued / 0 claimed / 0 running with both test workers available while first-party client sessions still reported systems as busy. Restart state later converged clear, so local test-queue idleness is not sufficient end-to-end evidence. Issue #269 now tracks one bounded read-only `operational_snapshot`; Runner Fabric #867 owns the canonical cross-layer projection. Required attribution spans control relay, Agent Bus, Runner MCP, Fabric/Conductor/work-unit, worker capacity, durable result/outbox/replay and ACK state. Unknown/unobservable layers must remain unknown rather than false green. This is a correctness/operator need allowed under maintenance mode, not speculative feature growth.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=404cb8a66118002cfdae432626f3007c134ade5ac697859686ae2c7990f60491 bytes=1585 -->
## 2026-10-04 — alpha core complete; maintenance mode

Runner MCP is now in maintenance mode after completion of the technical alpha/MVP core and live recovery acceptance.

Current live evidence:
- runtime is operational with emergency stop inactive;
- self-update is ready, with no active update, restart marker or install-recovery transaction;
- #108 recovery qualification is complete: interrupted install state was detected, overlap failed closed, local emergency-stop-gated recovery restored the exact prior baseline, and a normal bounded self-update returned the runtime to exact main;
- first-party bounded Runner Fabric work-unit control is proven; Runner Fabric remains the orchestration/control-plane owner;
- canonical public release is v0.1.3 on PyPI, the official MCP Registry and GitHub Releases;
- Glama and AllMCPs discovery/ownership are established without introducing hosted runtime dependencies;
- #101 remains open only for a deliberately deferred technical launch post after `aifordable.com` is ready;
- #263 remains open only for third-party directory metadata corrections, including upstream MCP Find issue #26.

Maintenance policy:
- no speculative Runner MCP feature work;
- accept security fixes, correctness bugs, compatibility fixes and concrete operational needs;
- preserve the deny-by-default bounded authority model and local-only recovery boundaries;
- keep broad orchestration, scheduling, provider logic and higher-level automation in Runner Fabric;
- external discovery/marketing work is non-blocking and must not drive runtime/package changes.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=ad583529aec2fcf71544c530dbaae559753c3a4bb1ec8ce6246dd740298c0407 bytes=1684 -->
## 2026-10-04 — local self-update recovery qualification harness live-ready

Canonical Runner MCP runtime/code checkpoint before the live recovery drill: `ba35f70eb9e3e489fc6936d2bc2f0fc425710c81`.

Completed:
- #110 is closed after first-party coarse Fabric run/get plus fail-closed cancel/operator-safety acceptance;
- issue #261 / PR #262 add a local-only `self-update-recovery-qualify <commit>` path for #108;
- the qualifier uses normal exact-main validation/staging/install, then deterministically interrupts after target wheel installation and before verification/finalization, preserving the existing recovery transaction and staged baseline;
- the qualification path is not exposed through MCP, mailbox or Agent Bus and adds no generic command/path/package/process authority;
- exact-head #262 validation, release artifact, clean demo and attribution are green;
- managed Runner MCP self-update to `ba35f70e...` completed and restart convergence is clear;
- Fabric runtime update remains idle; do not confuse Runner MCP #260 automatic-bundle acceptance with an active Fabric update.

Next:
1. use the next exact current-main documentation commit as the forward target for the live #108 drill;
2. locally run `self-update-recovery-qualify <exact-current-main>` under the qualified service-user runtime;
3. prove remote/normal self-update refuses overlap while recovery is pending;
4. locally activate the operator emergency stop and run `self-update-recovery` with its exact confirmation;
5. verify baseline restoration, clear recovery state and then perform a normal bounded self-update back to exact current main;
6. close #108 only after that live evidence is recorded.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=e4ba31efea6b94e8173a565322b80a7910aca320fdb4c98207e9284d7a4c5ec5 bytes=1898 -->
## 2026-10-04 — exact-main self-update guard is live

Canonical Runner MCP live code checkpoint: `82e4b0f133bae3a709bb29a89a9be2d98122aef9`.

Completed:
- PR #258 / issue #257 now require normal self-update to target the exact fetched `origin/main` tip; a stale normal target fails closed instead of becoming an implicit downgrade;
- recovery keeps its dedicated older-baseline path and no generic ref/branch selector was introduced;
- the six affected recovery/install test doubles were adapted to the new main-tip sync path; exact-head and post-merge validation, release artifact, attribution and clean demo are green;
- live self-update to `82e4b0f1...` completed through Runner MCP itself; after controlled restart: `self_update_ready=true`, `restart_pending=false`, `pending_restart_count=0`, `install_recovery_pending=false`;
- issue #246 is closed after live proof that configured restart consumers converge without orphan optional markers;
- current already-open client session still exposes the older cached MCP tool catalog, so newly landed `fabric_update` / `fabric_host_inspect` schemas require a fresh first-party client session; do not bypass this with broad remote shell/Desktop Commander.

Next:
1. open a fresh first-party client session and verify the newly landed Runner MCP Fabric tools are visible;
2. re-reconcile Runner Fabric current `main` at that moment and choose only the exact current commit with a successful canonical `control-plane-update-bundle` artifact; do not reuse a formerly-current Fabric SHA merely because it was recorded in an older handoff;
3. perform the first bounded managed Fabric update through `fabric_update`, prove status and rollback readiness, then use `fabric_host_inspect` / coarse work-units for routine control;
4. keep #110 as the remaining first-party work-unit proof and #108 as the separate deliberate recovery/fault-injection proof.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=190714728d6ccb0e6fd5ec65c6343b40661558cb8a5990519b4f1d3f2d141a69 bytes=1981 -->
## 2026-10-04 — managed Fabric update path landed and Runner MCP live runtime converged

Canonical Runner MCP main/live commit: `cb7804bf0dbd10e9e343520aefb7b5df0f45ccc4`.

Completed:
- PR #252 / issue #250 fixed stale optional self-update restart markers with explicit bounded reconciliation and fail-closed optional-component configuration;
- PR #255 / issue #253 bound server self-update restart to the actual local loopback serve host/port instead of inferring restart authority from the public/tunnel resource URL;
- live self-update to `cb7804bf...` completed through Runner MCP itself;
- server and configured GitHub-watcher restart markers both self-consumed; live status is `self_update_ready=true`, `restart_pending=false`, `pending_restart_count=0`, and no install recovery is pending;
- PR #256 / issue #251 added bounded managed Runner Fabric exact-commit update/status/rollback tools;
- Fabric updates accept only a full lowercase commit, require a successful canonical `control-plane-update-bundle` workflow from `main`, verify exact manifest/commit/file-set/SHA256 integrity before execution, strip GitHub authorization before artifact redirects, reject local/private redirect hosts, require an already-managed Fabric slot launcher, and invoke only fixed `BOOTSTRAP.py preflight|apply|rollback` actions;
- rollback is bound to the currently active managed commit only; no repository, URL, path, command, environment, package, artifact ID or executable authority is caller-supplied.

Next:
1. make sure the desired Runner Fabric `main` commit has a canonical control-plane update artifact without reintroducing a manual operator dependency;
2. start a fresh first-party client session so newly added MCP tool schemas reload;
3. use `fabric_update` for the first exact managed Fabric upgrade and prove bounded status/rollback readiness;
4. then use the already-landed `fabric_host_inspect`/work-unit route to continue retiring Desktop Commander from routine work.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=6849d14bf4c9e70296cd746019eee31a816ac83a28363aae127716876b4240f5 bytes=1256 -->
## 2026-10-04 — bounded Runner Fabric host inspection bridge

Tracking: #247. Cross-repo dependency: Runner Fabric #760 / I5 #751.

Runner MCP now proxies one new fixed zero-argument Runner Fabric capability:
- `fabric_host_inspect()` -> loopback Fabric `host_inspect`;
- strict bridge allow-list now includes exactly `host_inspect` beside the existing work-unit tools;
- result must be `runner.fabric/host-inspection/v1` with `mutation_enabled=false`;
- top-level, host and browser shapes are validated fail-closed;
- nested output is size/node bounded and rejects keys that could expose paths, credentials, endpoints, argv, command or executable authority;
- the public plugin takes no arguments, so callers cannot select a path, command, executable, service, URL or environment;
- audit records only `fabric_host_inspect`, semantic `host:local` and outcome;
- Fabric work-unit behavior and authority are unchanged.

Next:
1. exact-head Runner MCP validation;
2. merge after Runner Fabric #760 is green/merged;
3. self-update the managed Runner MCP runtime;
4. update the managed Runner Fabric runtime;
5. prove `fabric_host_inspect` through the existing remote connector and use that proof instead of Desktop Commander for browser/runtime readiness.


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
<!-- doc-memory-backup/v1 sha256=8d7d15b48888c7ae9a55f41a49010ba83b36527beee4b4f93de491b865aba195 bytes=1853 -->
## 2026-10-03 — Canonical service-user Agent Bus restart/replay acceptance completed

The dedicated `aifordable-runner` runtime on `runner:aifordable-lab` has now completed the live bounded Agent Bus acceptance that remained open in #125.

Evidence:
- Runner Fabric was activated through its managed slot/update path at exact qualification revision `a7492aeb2bc738a4de4d19d6e515d29b1482a1a0`;
- q591 executed through the AIfordable SQL relay while GitHub fallback was unavailable;
- the successful terminal relay acknowledgement was deliberately dropped only by the qualification-only Fabric path after durable commit;
- Runner MCP convergence observed `state=pending pending_results=1`;
- the ordinary Agent Bus worker was restarted;
- after restart the durable result replayed before new claims and convergence returned `state=clear pending_results=0`;
- the relay still returned q591 as the same completed/ok/reported terminal result;
- reused q591 identity with changed content failed closed and did not alter the original terminal record;
- prior live evidence already covers relay restart durability, stale-generation fencing, read-only GitHub-denied status/doctor and primary/fallback state.

Do not repeat:
- the old watcher-marker activation proof;
- stale-generation fault injection;
- relay-restart proof;
- manual outbox/relay-store edits;
- credential reconstruction.

Runner MCP itself required no new runtime authority for this proof; the existing wrapper/private-env boundary and convergence surface were sufficient.

Next:
1. reconcile/close #125 from the accumulated acceptance evidence;
2. keep Agent Bus as primary runtime control and GitHub mailbox as fallback/bootstrap only;
3. proceed with managed persistent worker lifecycle and higher-level Fabric live overview/operations rather than adding generic remote-shell authority.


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
<!-- doc-memory-backup/v1 sha256=86f3f4fbdfada26bfc5e6b2a3fef4cbb8693806792576fc2d316bcadc0840d67 bytes=3344 -->
## 2026-10-03 — Replacement-host Runner MCP live qualification checkpoint

Canonical runtime-code self-update target: `9dc9d2bfa09b25deff7a5186b9f12252c84cdd52` (reachable from `origin/main`; later documentation-only handover commits need not move this target).
Installed/source rollback baseline on `aifordable-lab`: `a71f68b3c6375c22d9a10a7cfea9e28c9692cc0d`.

Live facts proven on the dedicated `aifordable-runner` service user:
- `runner-mcp 0.1.3`; doctor previously reported 0 failures / 0 warnings.
- Local MCP server starts cleanly on `127.0.0.1:8000`; `/healthz` returns `{"status":"ok"}`.
- Direct MCP bridge `runtime_status` succeeds and reports `self_update_ready=true`, no active update, no restart pending and no install recovery pending.
- Bounded local `lint` and `unit` profiles both pass through the MCP bridge.
- GitHub mailbox -> watcher -> local MCP bridge -> bounded test runner is proven end-to-end by request `lint-55f906d7faec4d15`, job `dc43ca86f38244588b09ced284b70e34`, terminal `passed`, exit code 0.
- Self-update request `self-update-b3864011660143cb` was accepted end-to-end and created job `48a3cb362da249f0925b5cee18fdfe86` for exact target `fa2bedc3d9e9f8181fe2c27043a6d75c3dfe81fe`.
- That self-update job reached the target checkout, passed target `lint`, then failed target `unit` collection with exit code 2. v0.1.3 automatically restored the source checkout to baseline afterward, so a baseline HEAD after failure did not mean sync had never occurred.
- Runtime packaging preflight is healthy: pip is available and `setuptools.build_meta` imports successfully.
- A manual no-install/no-sync wheel build of the baseline project succeeds. Therefore do not re-investigate missing pytest/ruff, mailbox transport, MCP endpoint/auth, baseline registration, pip availability or build backend availability unless new evidence contradicts these facts.
- The MCP server is not yet installed as persistent autostart; for qualification it must currently stay alive in a foreground terminal.

Resolved root cause and correction:
- target lint job `bf7e0872202a4b4d91d15e3f9762e4df` passed;
- target unit job `eb64112264214b5cb88291ac4a04e540` failed during collection because pytest imported the previously installed baseline package from `.venv/site-packages` instead of the newly checked-out `src/` tree;
- PR #233 fixed validation with `pythonpath = ["src"]` in pytest configuration so self-update tests the active checkout;
- #233 merged to `main` as `9dc9d2bfa09b25deff7a5186b9f12252c84cdd52` after commit-attribution, Runner MCP validation, Clean Ubuntu installer proof, Ruff/pytest, demo smoke and release-artifact validation were green;
- current live host source remains safely restored to baseline `a71f68b3c6375c22d9a10a7cfea9e28c9692cc0d`; next runtime-code target is `9dc9d2bfa09b25deff7a5186b9f12252c84cdd52`.

Do not regress:
- Agent Bus remains the intended primary runtime control path; GitHub mailbox is qualification/fallback, not long-term authority.
- Do not install persistent autostart until the bounded live qualification path is understood and green.
- Do not manually replace the installed package or move the source checkout to the target to bypass self-update safety.
- Keep rollback baseline `a71f68b3c6375c22d9a10a7cfea9e28c9692cc0d` intact until the failed self-update is diagnosed.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=f6ebd2deaf4b21d6dc2e990f970853cf82d152c401804c7552dc8f238d3a2ca3 bytes=3702 -->
## 2026-10-02 — Agent Bus live proof + replacement-host reconciliation

Canonical Runner MCP main at this checkpoint:
`c2ef4a348a126867f07777b162d913efa3a97edd`.

Important correction to older handoff sections below:
- live `runtime_status` and `runtime_doctor` over the AIfordable Agent Bus have completed successfully;
- one real bounded Runner Fabric work-unit completed over Agent Bus on `runner:aifordable-lab`;
- the work-unit reached terminal execution before a real HTTP 413 blocked completion delivery; the result remained durable in the local outbox and replayed successfully after the scoped AIfordable/nginx 64 KiB relay-body fix without work-unit re-execution;
- relay restart durability and stale-generation fencing are already proven;
- Runner Fabric repository tests prove a restarted worker/coordinator replays a pending terminal result after lost acknowledgement while executor call count remains exactly one, then converges the outbox to empty.

Runner MCP state now landed:
- #226 fixed runtime-smoke behavior for the service-user virtualenv symlink layout.
- #227 -> `70609a216e5b279a7a191a83f78eb0f876a15ae0`: deterministic dedicated service-user qualification guidance; do not weaken private home/config permissions or qualify an operator-account substitute.
- #229 -> `c2ef4a348a126867f07777b162d913efa3a97edd`: read-only `runner-mcp agent-bus convergence` status. It exposes only `not_initialized|clear|pending|invalid` plus pending-result count and performs no acknowledgement/deletion/mutation.
- Live service-user verification after the runtime-smoke fix reported doctor 0 failures / 0 warnings and autostart preflight ready.

Runner Fabric dependency now landed:
- Fabric #590 -> `98ea725a965ce4fbc94474df63738b2be296e3b0`: `agent-bus-qualify-isolated-work-unit`.
- The qualifier proves GitHub/source-control credential environment absent and fixed GitHub HTTPS probes blocked before using relay configuration, then submits only the synthetic qualification work-unit contract.
- It exposes no generic project/work-item/change-plan/provider/path/command authority and does not activate production Agent MCP.

Remaining #110/#125/#198-adjacent work is live-host specific:
1. regain local reachability to the `aifordable-lab` VM;
2. run `runner-mcp status`, `runner-mcp doctor`, `runner-mcp agent-bus status`, and `runner-mcp agent-bus convergence` in the dedicated service-user runtime;
3. require convergence to become `clear` before/after the next proof;
4. run Fabric #590's bounded work-unit while GitHub credentials are absent and GitHub network access is explicitly blocked;
5. perform one real Agent Bus worker-process restart/replay confirmation;
6. only after the Agent Bus primary path is green, register/qualify the separate GitHub runner fallback identity/pool and prove it can be disabled independently;
7. persistent activation remains gated until these proofs complete.

Do not regress:
- Agent Bus is primary runtime control; GitHub is fallback/CI/source integration only.
- Do not reconstruct a control credential on the runner.
- Do not inspect/delete private outbox files to manufacture convergence.
- Do not replace the qualification-only Agent MCP with production `agent-serve`.
- Do not add another Runner MCP bridge/recovery path for behavior already owned and proven by Runner Fabric.

Immediate resume:
1. use the AIfordable AF-22.6 live runbook/checkpoint;
2. resume at host reachability and service-user runtime checks;
3. use `runner-mcp agent-bus convergence` instead of manual private-state inspection;
4. complete the live isolated work-unit + worker restart proof;
5. only then proceed to fallback registration/drain/persistent activation.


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
<!-- doc-memory-backup/v1 sha256=8a0ebb0accbb3dcd4f0b181608bc34da1fa674e729d9f3c3949a150a7d9aa79a bytes=792 -->
## 2026-10-02 — Secondary-directory independence policy

- External MCP directories/marketplaces are explicitly optional discovery surfaces, not Runner MCP dependencies or launch gates.
- Canonical authority remains GitHub `Blacksp1d3r/runner-mcp`, PyPI `aifordable-runner-mcp` and MCP Registry `io.github.Blacksp1d3r/runner-mcp`.
- Glama hosting/gateway, Smithery-specific hosting/bundling, alternate package identities and provider-specific deployment modes must not be introduced merely to obtain a listing.
- If a directory changes requirements or cannot represent the self-hosted project unchanged, skip/drop that listing instead of redesigning Runner MCP.
- This rule is duplicated deliberately in `AGENTS.md` so every future AI/agent session receives it during mandatory bootstrap.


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
<!-- doc-memory-backup/v1 sha256=fe004bc6f63ff792ca5b644ec03196934aff9115dda7bbc0cd22dbb5947d43b0 bytes=1097 -->
## 2026-09-27 — AI fault-containment regression proof merged

- PR #106 merged to `main` as `affc2c054b3072f480822675718baefedc2db619` after exact-head Runner MCP validation and commit-attribution policy both passed, with zero review-thread blockers.
- Cross-boundary security tests now prove that client/AI intent cannot select an unlisted executor capability, mutate an already approved plan, reuse approval across action classes, self-assert production mutation authority or override the external operator emergency stop.
- Read-only work remains available during the operator stop, preserving the proportional-security rule instead of turning every safety state into a blanket development block.
- No new runtime authority was introduced; this slice locks existing executor, approval and operator-safety boundaries with regression coverage.
- Open follow-up #101 tracks secondary discovery; #108 now tracks the remaining private-host proof for recovery-capable self-update. Canonical v0.1.2 publication is already complete, and neither lane should duplicate completed release/runtime work.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=066cdfc4b5907824918f3e2888d0bed5305748fc71f33f84e3dd986b26ba8f47 bytes=562 -->
## 2026-09-27 — AI fault containment roadmap rule prepared

- Runner MCP now documents AI/client requests as intent rather than execution authority.
- Security gates are proportional to blast radius: contained read/test work stays automatic,
  controlled staging/mutation paths use deterministic policy/freshness/fencing, and protected
  production/credential/destructive actions require independent authority.
- Prompt-injected content cannot create capabilities, weaken policy or satisfy approval.
- This documentation change adds no new runtime authority.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=f444eab51788a5c76e1240580306fae560a99aa6f8d6891d81b69f69c9514c9b bytes=1250 -->
## 2026-09-27 — v0.1.2 canonical distribution published

- Human-approved Publish Runner MCP run #2 completed successfully from exact main `83175f439c60346f92b5759a90993c3b8f5352f8`.
- PyPI published `aifordable-runner-mcp==0.1.2` successfully and the workflow verified that exact version became publicly visible.
- Official MCP Registry validation, GitHub OIDC authentication and publication all succeeded for `io.github.Blacksp1d3r/runner-mcp` version `0.1.2`.
- GitHub pre-release `v0.1.2` was created with wheel and sdist assets; tag `v0.1.2` points exactly to `83175f439c60346f92b5759a90993c3b8f5352f8`.
- Repository description and discovery topics are already live; README/distribution follow-up is moving canonical PyPI/Registry links and one consistent directory-submission packet into the first-party docs.
- Secondary discovery: Glama, Smithery, mcp.so and optional AllMCPs are the next channels. The current GitHub App cannot write to the external `chatmcp/mcpso` submission thread, so that submission needs a user-authenticated browser/CLI path rather than an integration bypass.
- Do not republish or overwrite PyPI 0.1.1. It remains historical evidence of the first PyPI-only attempt; 0.1.2 is the canonical cross-registry release.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=4cb06610678ab6962288e07b2eb648718b6621303199a92c078e13bad92c6f9a bytes=1091 -->
## 2026-09-26 — v0.1.1 AIfordable PyPI identity integrated

- PR #102 merged to `main` as `d948945034e07616d673945467e9b2e44748fa10` after exact-head validation and commit-attribution checks were green with zero review threads.
- Post-merge `main` validation and attribution were green on the merge commit.
- Python distribution identity is now `aifordable-runner-mcp`; product/primary CLI remain Runner MCP / `runner-mcp`; `aifordable-runner-mcp` is also exposed as a launcher alias for uvx/Registry compatibility.
- Pending PyPI Trusted Publisher is configured for `aifordable-runner-mcp`, `Blacksp1d3r/runner-mcp`, `publish.yml`, environment `pypi`; GitHub `pypi` is main-only with required human review and no stored PyPI token.
- The previous umbrella brand is retired from current project materials; AIfordable is the current umbrella identity.
- Remaining release action is human-controlled: dispatch `Publish Runner MCP` from `main` with version `0.1.1`, approve the `pypi` environment deployment, then verify PyPI -> MCP Registry -> GitHub pre-release in that fail-closed order.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=9518d03e1e5603efaa84e88c3b5c7e1456c3ec2f322aeed498760e463ac168b1 bytes=1126 -->
## 2026-09-26 — v0.1.1 PyPI identity reconciled

- Active branch: `release/v0.1.1-aifordable-pypi`.
- PyPI rejected the new project name `runner-mcp` as too similar to an existing project; no package was published under that name.
- The pending Trusted Publisher is now configured for `aifordable-runner-mcp`, repository `Blacksp1d3r/runner-mcp`, workflow `publish.yml`, environment `pypi`.
- The GitHub `pypi` environment is restricted to `main` and requires the repository owner as reviewer; no long-lived PyPI API token is used.
- This branch changes only distribution/branding metadata: PyPI package `aifordable-runner-mcp`, CLI/product name remains `runner-mcp` / Runner MCP, official MCP Registry identity remains `io.github.blacksp1d3r/runner-mcp`.
- Public umbrella branding is being reconciled to AIfordable; the previous umbrella brand is retired from current project materials. Runtime/security authority remains unchanged.
- Publication remains blocked until this branch is exact-head green, reviewed, merged to `main`, and the human-triggered `Publish Runner MCP` workflow is approved/run for version `0.1.1`.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=50e458194413f210993e696afc2b2ecfeeb3c6d945d7f3fe84e14ca7de29af69 bytes=1137 -->
## 2026-09-26 — v0.1.1 distribution/discovery release prepared

- Active branch: `release/v0.1.1-discovery`.
- This slice changes packaging, discovery, release automation and public positioning only; it adds no new Runner MCP runtime authority.
- Package/version metadata is prepared for `runner-mcp` 0.1.1 and official MCP Registry identity `io.github.blacksp1d3r/runner-mcp`.
- `server.json`, distribution metadata regression tests, PyPI Trusted Publishing guidance and a human-triggered publish workflow are included.
- Publication order is fail-closed: exact release validation and artifact build -> PyPI OIDC publication -> PyPI visibility proof -> MCP Registry GitHub-OIDC publication -> GitHub pre-release.
- External publication is NOT complete yet. The first PyPI release still requires the one-time pending Trusted Publisher configuration plus matching protected GitHub `pypi` environment; then the publish workflow must be explicitly run from merged `main`.
- README/launch copy now lead with the concrete problem: useful AI development/staging operations without making a general-purpose remote shell the normal interface.

<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=14c4f6b9090db72fe83702ed416f810df8ab58b659b82c4d3d1bb2eb4b55ebeb bytes=1477 -->
## 2026-09-24 — v0.1.0 alpha released and public docs reconciled

- GitHub pre-release `v0.1.0` is published from exact validated release commit `f00ac3fd03df234cb186a4dfcd804136501c0cf7`; the published notes preserve the alpha limitations and validation provenance.
- Post-release docs PR #98 merged as `5647aa8839af90451189d2d943ce393edfacfe78`. Exact PR head `adc08c86628aed6256ba44271d0a55cd366ae3e8` passed run #514 / `36041142332`; merged-main run #515 / `36041352332` is fully green.
- README now links the current alpha, CHANGELOG records the dated 0.1.0 release, and launch-readiness no longer describes the first tag as pending.
- The immutable release reference remains the earlier exact green commit `f00ac3fd03df234cb186a4dfcd804136501c0cf7`; post-release documentation is intentionally later on `main`.
- GitHub repository metadata still needs the prepared public wording: description `Security-first self-hosted MCP for controlled AI development and staging operations without a general-purpose remote shell.`; topics `mcp`, `model-context-protocol`, `self-hosted`, `ai-tools`, `developer-tools`, `devops`, `staging`, `security`, `python`, `automation`.
- Runner Fabric remains a separate private/proprietary project and is not part of the Runner-MCP MIT release.
- Remaining broader-launch gates: clean-host install verification from published `v0.1.0`, repository metadata, then optional ecosystem/registry submission and human-controlled community timing.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=6002cf750599eb0a6b3d054857c129d4581cab4357a232d9364e0469901f6aab bytes=1151 -->
## 2026-09-24 — release-track reconciliation after Task 41 integration

- Runner Fabric remains a separate private repository/project. Runner-MCP stays the small, auditable execution product intended for release and must not absorb Runner Fabric orchestration scope.
- PR #97 `feat: add reusable bounded text redaction` merged as `9ce5fe94f417e4e7f910c9945727f70cffd33ecb`.
- Exact PR head `91e0c1b1e737ad14a43b31750cfdfbf1bf582f24` passed validation run `36037258558` fully green: Ruff/pytest/whitespace, clean five-minute demo and built release artifact.
- Live reconciliation after the merge found no open Runner-MCP pull requests and no open Runner-MCP issues.
- This coordination update must itself receive exact-main green CI before any first alpha tag is considered.
- Task 10 private-host self-update/recovery proof remains unproven; release wording must keep that limitation explicit rather than implying live-host proof.
- The next release-track action after exact-main CI is a final alpha-candidate gate check. Tag/release, repository description/topics, registry submission and external posting remain explicit user-controlled actions.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=fc3146aa56cb65353ed1f13c4d5a5a98f58cf2698e7366727ce831fbff28a6e7 bytes=1173 -->
## 2026-09-24 — Task 41 bounded redaction complete; Task 43 lock prerequisite found

- Task 41 implementation is COMPLETE on PR #97 pending final exact-head CI/integration.
- New shared bounded text-redaction primitive handles known secrets, known private paths and the existing bearer/password/token/GitHub-token patterns with explicit input/output byte limits and deterministic truncation.
- TestRunner now delegates its log scrubbing to the shared primitive; no journal reader or remote log authority was added.
- Direct implementation prep for Task 43 found a real safety prerequisite: `DeploymentManager._lock_for()` uses in-process `threading.Lock`, while Task 43 is a local CLI process and can therefore race deploy/rollback in the long-lived MCP process.
- Task 43 is blocked on Task 46 cross-process release-mutation lock review. Do not implement pruning until that boundary is resolved.
- Task 44 is now prerequisite-safe because Task 42 / PR #96 merged as `82ecef725d828b69e328f8f474553e01ef8548cb`.
- Task 47 is queued after Task 41 for a local/private service-journal reader with explicit per-service opt-in only; MCP/mailbox log exposure remains deferred.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=af7d47a86c5ac626ae5b923109086e8769df0c9b0097f813a91f7d732e2aa5a3 bytes=1097 -->
## 2026-09-24 — Task 42 durable migration-job substrate review complete

- Task 42 review is COMPLETE on PR #96 pending integration.
- A dedicated persisted migration-job substrate is justified, but it must be additive first: the current MCP/bridge `apply_migrations` path remains synchronous until the substrate is independently proven.
- Future migration jobs must durably persist queued state before worker start, revalidate the exact approval-bound migration plan, call existing `DatabaseManager.apply_migrations()` at most once, and never replay queued/running work after restart.
- Restarted queued/running migration jobs become terminal `interrupted`; ambiguous success is reported for attention rather than guessed or retried.
- Deployment-triggered migrations remain synchronous inside deployment.
- Task 44 is queued for the private job substrate plus read-only completion scanner. Task 45 is separately blocked on Task 44 for any later remote asynchronous integration decision.
- Task 43 is prerequisite-safe after Task 40 / PR #95; Task 39 is already integrated on main via PR #94.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=47c9352595aa3647a43376324fe0ad9082faf13b7e9792beb897891ad9123857 bytes=1069 -->
## 2026-09-24 — Task 39 adapter preset boundary refactor complete on PR #94

- Task 39 implementation is COMPLETE on PR #94 pending final exact-head CI/integration.
- Built-in pytest, Ruff and Alembic recipe materialization moved out of generic `config_manager.py` framework branches and behind typed adapter methods.
- Python adapter executable discovery remains project-local, rejects symlinked roots/virtualenvs/executables, requires executable access and verifies the resolved executable remains under the project root.
- The generic adapter has no built-in recipe authority. Unknown/ambiguous presets fail closed.
- The `custom` path remains explicit/local with the previous validation and no shell command string.
- Direct adapter/config-manager regression coverage and extension documentation were updated.
- No dynamic plugin loading, framework dependency, speculative adapter or new execution authority was added.
- Tasks 37 and 40 are already integrated on main; Task 43 remains blocked only on its explicit ownership/implementation claim, not on Task 40.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=361f76afdeeeb058b8facab8ae61107d685852fdb0c5e3a4211d786e3ef63e94 bytes=991 -->
## 2026-09-24 — Task 40 retention pruning execute-boundary review complete

- Task 40 review is COMPLETE on `chatgpt/task40-retention-pruning-review` pending integration.
- Task 34 evidence is sufficient for one conservative next mutation only: local/manual pruning of exactly one old non-migration orphan release outside the entire retained rollback chain.
- The first executable slice must preserve current/direct rollback/reference closure and every migration-boundary release, acquire the deployment lock, recompute eligibility, bind a short-lived local plan, quarantine atomically, and use only symlink-safe fd-relative recursive deletion.
- Manual backups remain indefinite-retention/non-candidates. Backup pair pruning remains separately deferred because flat dump+metadata deletion needs its own durable crash-recovery transaction.
- Automatic/unattended pruning and all MCP/mailbox deletion authority remain deferred.
- Task 43 is queued but blocked until Task 40 is integrated.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=820b31a70d9dcff10a728138f31967a0f3afa907dcb3e58c44cb2159584fad4c bytes=1569 -->
## 2026-09-24 — Task 34 read-only retention preview implementation complete on PR #92

- Task 34 implementation is COMPLETE on PR #92 pending final exact-head CI/integration.
- New local CLI: `runner-mcp retention preview PROJECT`.
- Preview is advisory only and explicitly reports `deletion_authorized=false`; no release, backup or metadata deletion/rewrite path was added.
- Strict scanning fails closed on unsafe/symlink/broad-permission/malformed release or backup metadata, incomplete backup pairs and dump-size mismatch.
- Current release, direct rollback target, retained release references and migration-recovery references are protected; manual backups are never automatically eligible.
- Production/non-staging projects remain read-only; preview remains available while the emergency stop is active.
- Public output contains only bounded project/environment/ID/timestamp/kind/category state and does not expose filesystem paths, DSN, service units, health URLs, dump content or private configuration.
- Focused tests plus the full suite have passed during implementation; final exact-head PR CI remains authoritative before merge.
- Actual pruning/deletion remains deferred. A later execute-boundary review must separately resolve locking, crash-safe deletion, rollback-chain semantics and typed confirmation.
- PR #91 already merged as `11b9a4d4e508ac93cd436037563c09d08cfa43ab`, completing Tasks 33, 35 and 38.
- Task 37 restore-execution boundary review is proceeding independently on PR #93; Task 39 is now prerequisite-safe after Task 38 integration.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=3e3a558be3f32037b4820a73eea9f6365942d157e350fec62395fad9d4152478 bytes=1352 -->
## 2026-09-24 — Tasks 32 and 36 alpha-readiness work landed

- Task 32 COMPLETE: PR #89 merged as `e629515f9c7e7a5d44506dfb82a48343870f94da`.
- Task 32 exact PR head `99c72037eff4ed54cf7e92f7a08b278b48af4e45` passed CI run 35967246877 fully green: Ruff, whitespace, 1267 pytest tests, built release artifact and clean demo.
- Audit conclusion: package/build/demo mechanics are suitable for an alpha candidate, but six public-documentation drift items had to be reconciled before any tag.
- Task 36 COMPLETE: PR #90 merged as `8c971016e4fc3cd821dc52d28334567c20835ff4`.
- Task 36 exact PR head `1b3567b5de1f5a4ac5a67db16c609db2edac25dd` passed CI run 35967550375 fully green: Ruff, whitespace, 1267 pytest tests, built release artifact and clean demo.
- CHANGELOG now treats 0.1.0 as an unreleased alpha candidate; restore/security wording, mailbox launch copy, README rendering, public-data hygiene wording and connectivity limitation are reconciled.
- Live GitHub still has no `v0.1.0` tag or GitHub release. Repository description/topics, tag/release, registry submission and external posts remain explicit user-controlled actions.
- Task 10 private-host live self-update/recovery proof remains externally BLOCKED and must not be overclaimed in release wording.
- Current bounded queue: Tasks 33–35. No release/publication action was performed.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=6d05f19394dd630fd8df6c5e7ba8175565c7684bc274399db8d7d251898936f9 bytes=1260 -->
## 2026-09-24 — Task 31 local read-only restore preflight landed

- Task 31 COMPLETE: PR #88 merged as `e54a0684bdc9da3a32d062e0e0e45261c1616020`.
- Exact PR head `fc08b60c6feed85824b6097bf1479e7e41a29844` passed CI run 35966414093 fully green: Ruff, whitespace, 1267 pytest tests, built release artifact and clean demo.
- Local CLI now supports `runner-mcp database restore-plan PROJECT BACKUP_ID` for a read-only PostgreSQL backup preflight.
- The preflight validates strict backup identity/shape, private regular-file modes, size, symlink-free storage and fixed trusted `pg_restore --list` parseability without reading the configured DSN or connecting to a database.
- The archive is opened once with no-follow semantics, streamed through SHA-256 privately, passed to `pg_restore` over stdin so the private dump path is not placed in argv, and revalidated/hash-checked after parse to detect content/permission races.
- Production projects report ineligible. Emergency stop does not block the read-only preflight.
- Database restore execution, pre-restore backup, restore approval authority, WAL/PITR, production recovery and MCP/bridge/mailbox restore exposure remain deferred.
- Current bounded queue: Tasks 32–34. Task 10 remains externally BLOCKED.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=934ef0ce9c83c310970b419c65349fb862ae121f27cdf10c2480b73098fd7c4e bytes=901 -->
## 2026-09-24 — Task 30 retention-pruning boundary review landed

- Task 30 COMPLETE: PR #87 merged as `99d081cd242642bfa8346031a22079b7397869bc`.
- Exact PR head `0a6e09fe4e4cd403c6ee6c4cc66461694b019a2a` passed CI run 35958661041 fully green: Ruff, whitespace, 1237 pytest tests, built release artifact and clean demo.
- Review conclusion: existing age/count predicates are policy inputs, not destructive authorization. Manual backups have no automatic-deletion policy; current/rollback/reference/migration-recovery relationships require additional protection.
- Automatic deletion remains deferred. Task 34 is queued as the smallest safe follow-up: local read-only retention preview only.
- Current bounded queue: Tasks 31–34. Task 10 remains externally BLOCKED.
- No backup/release deletion, metadata rewrite, retention change, approval expansion or mailbox deletion authority was performed.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=ff41fb920d2b4d80417ad5e3ee2ef6fa6af76f100966e9766ec68ef2109c8f25 bytes=1006 -->
## 2026-09-24 — Task 29 privacy-safe connectivity guidance landed

- Task 29 COMPLETE: PR #86 merged as `b0f54cb14d73fba3b7c5b8655b5b051af779fd0a`.
- Exact PR head `7d4c264fbfac6881badbdf8f9bc69ea7a7ab12e8` passed CI run 35958283065 fully green: Ruff, whitespace, 1237 pytest tests, built release artifact and clean demo.
- `runner-mcp guide` now reports only a generic connectivity category and bounded next steps. Configured external hostnames/resource URLs/auth issuers/tokens/private paths are not printed.
- Public setup is now documented consistently as external HTTPS identity only; it does not bind publicly or configure TLS, DNS, firewall, proxy or tunnel state.
- Current Secure MCP Tunnel guidance is linked to canonical OpenAI documentation; Runner MCP remains loopback-first and vendor provisioning stays external.
- Current bounded queue: Tasks 30–32. Task 10 remains externally BLOCKED.
- No network exposure, TLS/DNS/firewall, tunnel, tag, release or publication action was performed.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=c6c0538c419449c174a4741dbcecabbaaf2b91cbe5ae448c42030317afd68ebc bytes=1385 -->
## 2026-09-24 — Task 28 deployment/rollback completion delivery landed

- Task 28 COMPLETE: PR #85 merged as `131e168e02b7d5781441bbc8256e65de434e6166`.
- Exact PR head `87f1d0c8295b059b4504e2971c5ef89ed9dc8422` passed CI run 35951310986 fully green: Ruff, whitespace, 1235 pytest tests, built release artifact and clean demo.
- Completion delivery now scans configured deployment/rollback job metadata read-only and never instantiates `DeploymentJobRunner`.
- Strict validation requires exact lowercase 32-hex job identity, explicit deploy/rollback operation, safe project, known state, private regular metadata and timezone-aware terminal timestamp; malformed/duplicate/non-finite/oversized/unsafe metadata fails closed.
- Deploy and rollback events use source-scoped deterministic IDs and the existing bootstrap cutoff, local delivery ledger and remote marker idempotency.
- Notification bodies omit `Test profile: None` for non-test events and expose only validated project, allow-listed operation, state and event ID. Deployment result/error/commit/release/path metadata is not copied.
- Migration completion remains blocked pending a separately reviewed durable migration-job substrate.
- Current bounded queue: Tasks 29–31. Task 10 remains externally BLOCKED.
- No tag, release, publication, deployment, rollback, migration or external mutation was performed by this task.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=84f161e67d7d150c292879ec55f11cf436e0771b698ac551dac212d412325bc2 bytes=954 -->
## 2026-09-24 — Task 27 database restore/recovery review landed

- Task 27 COMPLETE: PR #84 merged as `f1e92bb2997ad8b9d26e978892319289e1b7e4f1`.
- Exact PR head `a90667259b7dea7d6dcddf1ead26fc982d4fb893` passed CI run 35949363983 fully green: Ruff, whitespace, 1211 pytest tests, built release artifact and clean demo.
- Review preserves the hard separation between code rollback, one-backup logical restore and WAL/PITR. Automatic/remote restore remains unavailable; production restore remains outside Runner MCP mutation authority.
- Task 31 queued as the smallest safe follow-up: local read-only restore preflight/plan only, with strict backup identity/privacy and fixed pg_restore parseability checks; no database mutation or MCP/mailbox restore action.
- Task 10 remains externally BLOCKED. Current bounded queue: Tasks 28–31.
- No tag, release, publication, deployment, migration, restore, deletion or external database action was performed.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=8a80b4133b4e6d7cac496985297f1a908fc0cd61afc4e63d493fd28de6182ced bytes=916 -->
## 2026-09-24 — Task 26 bounded service-journal review landed

- Task 26 COMPLETE: PR #83 merged as `b08a0b10afcce754440c37025230773da72c6c05`.
- Exact PR head `faa5126548021c9294e3a395c6b71344505e545d` passed CI run 35949004101 fully green: Ruff, whitespace, 1211 pytest tests, built release artifact and clean demo.
- Review conclusion: remote/MCP service-journal access stays deferred. Current alias/process boundaries are strong, but arbitrary application journal content needs an explicit per-service log-read opt-in and a reusable bounded text-redaction prerequisite before any local reader is justified.
- Task 30 was added from the roadmap's explicit deferred retention-pruning work to keep the public queue dependency-safe.
- Task 10 remains externally BLOCKED. Current bounded queue: Tasks 27–30.
- No tag, release, publication, deployment, migration, restore, log exposure or deletion was performed.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=a1f2d273a181abad84ae9e151c77e173887d493dfa24f1458b65520eed736475 bytes=1155 -->
## 2026-09-24 — Task 25 private connectivity/TLS onboarding review landed

- Task 25 COMPLETE: PR #82 merged as `f2c1d6a135133033ab1e0059f9a92cfec3021d88`.
- Exact PR head `38b3143d53d49c58af896adfe96b943e34c2ee5a` passed CI run 35948648167 fully green: Ruff, whitespace, 1211 pytest tests, built release artifact and clean demo.
- Review confirms Runner MCP already preserves the required runtime safety boundary: setup does not mutate network exposure, serve/autostart remain loopback-first, non-loopback bind requires explicit override, and non-loopback HTTP is rejected/flagged.
- Demonstrated onboarding drift: `security/CONNECTIVITY.md` still describes Secure MCP Tunnel as a future connection, while current official OpenAI guidance and Runner MCP's own README/Quickstart describe it as available for supported products.
- Task 29 queued for documentation + privacy-safe guide reconciliation only; it must not configure TLS, DNS, firewall, reverse proxy or tunnel state.
- Task 10 remains externally BLOCKED. Current bounded queue: Tasks 26–29.
- No tag, release, publication, deployment, migration, restore or network mutation was performed.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=e46c7f5e8915349ee071dce99c37792dc9e2e2f54954d3a92ce2084e89d22cc9 bytes=808 -->
## 2026-09-24 — Task 24 completion-delivery expansion review landed

- Task 24 COMPLETE: PR #81 merged as `d9f7d40f952ab39478d4a0286d317f160d6b46ce`.
- Exact PR head `22d5e9a7c7e5ab854b81d84b7b9997202837caf4` passed CI run 35915217076 fully green: Ruff, whitespace, 1211 pytest tests, built release artifact and clean demo.
- Review finding: persisted deployment and rollback jobs are safe candidates for one bounded read-only completion-delivery integration; migration completion is blocked because no dedicated persisted migration-job substrate exists.
- Task 28 queued from this evidence for deployment/rollback completion delivery only.
- Task 10 remains externally BLOCKED. Current bounded queue: Tasks 25–28.
- No tag, release, publication, deployment, migration or database action was performed.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=6bb39f30ed92e984fe9b0a09c6fa6f7a2632a5933707ed9da16917e2bb721e15 bytes=810 -->
## 2026-09-23 — Task 23 completion watcher diagnostics landed

- Task 23 COMPLETE: PR #80 merged as `873f905c64cdfbfc0ec6ac4b5091c04877b84d59`.
- Exact PR head `595bb6466e7eca50b4b21a9dbc8695a59b248c11` passed CI run 35914643900 fully green: Ruff, whitespace, 1211 pytest tests, built release artifact and clean demo.
- `CompletionNotifierRuntime.run_forever()` now emits only enum-rendered lifecycle, healthy/degraded cycle and bounded restart-failure diagnostics through an optional sink.
- Delivery/replay/idempotency behavior remains unchanged; tests inject repository/path/token/event/URL/exception literals and prove they cannot enter diagnostics.
- Task 10 remains externally BLOCKED. Current bounded queue: Tasks 24, 25 and 26.
- No tag, release, publication, deployment or migration was performed.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=683d726d57b2db15f8b02983cccc8cdff4070ae1cc277a574e0419558787ecc0 bytes=930 -->
## 2026-09-23 — Task 22 cron supervisor diagnostics landed

- Task 22 COMPLETE: PR #79 merged as `1bfeb9e7e8991058fb82a31b6d93b94f77c5ba72`.
- Exact PR head `65e15a9654e131073d8e90dc90cfa5e0536b9781` passed CI run 35903803377 fully green: Ruff, whitespace, 1208 pytest tests, built release artifact and clean demo.
- `run_cron_component()` now emits only enum-rendered `cron_supervisor` diagnostics for lock-held, exec handoff and bounded start/restart failure states through an optional sink.
- Diagnostics contain no selected component, argv, executable/config path, environment value or raw exception text; adversarial tests inject sensitive literals and prove they cannot escape.
- Cron ownership, locking, command construction and execution authority were not changed.
- Task 10 remains externally BLOCKED. Current bounded queue: Tasks 23, 24 and 25.
- No tag, release, publication, deployment or migration was performed.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=3f209fe165aac430d03b097120ff3a99926f12a5b3d37a3d188ecb40ac27375b bytes=1156 -->
## 2026-09-23 — Task 21 managed autostart secure I/O landed

- Task 21 COMPLETE: PR #78 merged as `22e14fff99a4f02a30f2edf9abffd98a8b1792ea`.
- Exact PR head `01ee0c0bfeaeae8f3a07a47f4162d4f9560304ab` passed CI run 35903107229 fully green: Ruff, whitespace, 1207 pytest tests, built release artifact and clean demo.
- `autostart._write_managed_unit` now uses the shared private atomic-replace primitive while preserving the existing managed-marker ownership refusal.
- Regressions prove unmanaged unit content is preserved, successful writes end at 0600, fsync/replace failures keep the previous managed unit and emit only bounded errors, and a symlink swap cannot alter its referent.
- Cron, job metadata, ledgers, create-only writers, deployment activation/tar extraction and self-update were not changed.
- Queue refilled from explicit roadmap items: Tasks 22 and 23 remain CODE lanes; Tasks 24 and 25 are bounded CHAT REVIEW lanes for completion-delivery expansion and private connectivity/TLS onboarding.
- Task 10 remains externally BLOCKED on a usable private-host proof path. No tag, release, publication, deployment or migration was performed.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=ba58742bb14764525f60a202300a3e07f4a1847f0e46fde6cb5ee59a7f62f730 bytes=1139 -->
## 2026-09-23 — Task 20 bridge adversarial matrix landed

- Task 20 COMPLETE: PR #77 merged as `4bfd71d85cb5228ba328ee17fc60414c84c43e0a`.
- Exact PR head `666a399803db41bae4deae73fc4f205de5e97854` passed CI run 35895116909 fully green: Ruff, whitespace, 1203 pytest tests, built release artifact and clean demo.
- Test-only hardening: one minimal valid fixture now exists for every BridgeAction, every syntactically valid non-owned optional field is rejected per action, action case/hyphen/prefix variants fail closed, duplicate request_id and request-side NaN/Infinity fail closed, and uppercase self-update commit remains rejected.
- Every adversarial rejection is exercised through BridgeProcessor with fail-if-reached replay/result boundaries and an executor invocation counter, proving invalid requests do not reach execution.
- No production protocol, action enum, alias, normalization, identifier regex, replay state, executor mapping or capability changed.
- Current UNCLAIMED bounded public queue: Tasks 21, 22 and 23. Task 10 remains externally BLOCKED.
- No tag, release, publication, deployment or migration was performed.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=e39ce98f0657f141b05b0221225c8eca8dc37566fb861caf6aa95bf7ce32390b bytes=1229 -->
## 2026-09-23 — Task 18 private atomic-replace hardening landed

- Task 18 COMPLETE: PR #76 merged as `5c4f5db350cdafa99066bdb091866b7d6979a7a9`.
- Exact PR head `97fcde693d6264171920c386d10e9e63403a9a9a` passed CI run 35894315537 fully green: Ruff, whitespace, 794 pytest tests, built release artifact and clean demo.
- Added one internal `secure_io.atomic_replace_private` overwrite primitive using a random same-directory temp, exact 0600 descriptor mode, file fsync before atomic replace, symlink refusal, ordinary-failure cleanup and bounded errors.
- `config_manager` and `approval_manager` now use the primitive while retaining their existing higher-level locks and serialization/state ordering.
- Completion notifier config/bootstrap private JSON state now uses the primitive while retaining size/schema checks and parent-creation behavior.
- Autostart, cron, high-churn job metadata, in-place ledgers, create-only writers, deployment activation/tar extraction and self-update were not changed.
- Queue refilled from existing review evidence: Tasks 20, 21, 22 and 23 are UNCLAIMED; Task 10 remains externally BLOCKED on a private-host proof path.
- No tag, release, publication, deployment or migration was performed.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=ede7f3c4f6f229718ffd4923639ffbca112b1d4229e1579d52887359b150bbee bytes=816 -->
## 2026-09-23 — Tasks 16/17 landed and session reconciled

- Canonical main checkpoint after PR #74: `3d7792ee088a10ca44126415394e74c8e3c29ce3`.
- Task 16 COMPLETE: adversarial protocol review merged via PR #72; no runtime capability-expansion defect demonstrated; bounded follow-up Task 20 queued for exhaustive fail-closed regression coverage.
- Task 17 COMPLETE: append-only audit writer hardening merged via PR #73. Exact final head `60466a72b1c8492eac54e4963b9d7ef4bb572977` passed CI run 35891213181 fully green.
- PR #74 merged the queue/agent handoff evidence for Tasks 16/17.
- Task 10 remains externally BLOCKED pending a usable private-host proof path.
- Next safe implementation work is Task 18 or Task 20 after live ownership reconciliation.
- No release/tag/publication was authorized or performed.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=ed5ac5c77c3cab2903284bc6b66de0b4ad8dc05db75ba771c8b538f8df669287 bytes=837 -->
## 2026-09-23 — v0.1.0 public release docs prepared

- PR #57 merged: the changelog now has a dated v0.1.0 release-candidate section and Unreleased is reopened.
- `docs/RELEASE_NOTES_0.1.0.md` now covers the completed self-update hardening, bounded runtime visibility and the no-dependency bootstrap boundary.
- The release notes explicitly state that the newest private-host self-update recovery matrix has not yet been freshly re-proven.
- No tag, GitHub release or external publication has been created.
- After this handoff-only update lands, the resulting exact `main` commit must pass public CI and a final privacy review before it can be considered a tag candidate.
- The remaining non-public evidence item is the private-host live self-update proof; if it is not completed before release, the limitation must remain explicit.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=08dd9e9c524dcfd65dbd247a9791018db7624b5d84f866a563089b3b234d6fed bytes=1389 -->
## 2026-09-23 — Tasks 2–9 queue complete

Current public repository state:
- PR #53 merged as `0c46bbefb8fcad6ae5c7f87450e638c40492a41a`: Task 6 documentation/CLI contract audit complete; `runtime_doctor` is documented and the stale evergreen pre-tag test count is gone.
- PR #54 merged as `69e604935bfe0fef0dd61b48dfdde76fed8f46ba`: Task 7 dependency compatibility/bootstrap design complete; `docs/SELF_UPDATE_COMPATIBILITY.md` is the canonical boundary.
- PR #55 merged as `358f8f6345a7ff6f094eb6c8e4d7db4b9943aed7`: Task 9 release-candidate hygiene dry run complete.
- Tasks 2–9 are complete; no open Runner-MCP PR existed when this checkpoint was reconciled.
- No tag, release or external artifact has been created.

Next safe release-preparation work:
- finalize the v0.1.0 changelog and release-notes draft;
- validate the exact candidate commit and repeat public-repository privacy review before any tag;
- keep dependency/build/interpreter contract changes on the normal dependency-resolving bootstrap path;
- reconcile the remaining private-host self-update live proof, or explicitly retain that limitation in release notes.

Private runtime state:
- this batch did not re-probe the private host;
- older watcher recovery-attention observations remain historical/last-known, not current health evidence;
- never reset watcher replay/cursor/transaction state as a shortcut.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=69cc8f5a50d7abd90789f9f356917bcbbb6142cef86c1ae11ecfbd545d53929f bytes=778 -->
## 2026-09-22 — Task 8 checkpoint

- PR #52 merged as `d6821ddb0773b586b6a106b66b2e18154c90cc7a`.
- local release validation now has one fail-fast wrapper: `bash scripts/release-check.sh`;
- the wrapper covers compile, Ruff, pytest, branch/local whitespace, built-artifact smoke and clean-demo smoke while explicitly leaving GitHub CI authoritative;
- the clean demo no longer creates or deletes the repository's developer `.venv`; its project virtualenv lives under the temporary demo root;
- Task 6 audit has one demonstrated documentation drift ready for the next slice: `runtime_doctor` exists in the bridge protocol/executor/server but is omitted from README and the public bridge supported-action list;
- private watcher/recovery state was not re-probed in this batch.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=fb28f04c11a186eda61825145e01d5f021bbff699ab919a2f48ea93f44d3e03d bytes=1819 -->
## 2026-09-22 — current reconciliation checkpoint

Current public GitHub state:
- `main` includes PR #46 installer/operator robustness, PR #47 secure-I/O inventory, PR #48 self-update durability fsync hardening, PR #49 safe diagnostics contract, PR #50 CLI removal-confirmation deduplication and PR #51 reconciled self-update recovery visibility.
- PR #51 merged as `011fcbfec4e0b75a93820ca1c4c487111da6b495` after current-main CI passed Ruff, 773 pytest tests, whitespace validation, clean demo and built release artifact.
- stale PR #45 was closed unmerged after its functionality was rebuilt on current main in #51.
- there are no open Runner-MCP pull requests at this checkpoint.
- self-update transaction and installed-state markers now flush/fsync the file before replace and fsync the parent directory after replace.
- local `status` exposes install recovery only as `clear`, `REQUIRED` or `INVALID`; `doctor` warns/fails on pending/invalid recovery without exposing transaction details.
- watcher/notifier/supervisor diagnostics now have a category-only safe contract; production logging integration remains a separate later slice.
- ordinary REMOVE-style CLI confirmations share one narrow helper; emergency-stop, approval, watcher-recovery and self-update-recovery confirmations remain separate.

Agent-capacity policy:
- analysis/design-heavy Claude work is marked `CHAT REVIEW` and should be done in normal Claude chat rather than Claude Code;
- ChatGPT is the default implementer for CODE work unless explicitly reassigned;
- a Claude rate limit never blocks the critical path.

Private runtime state was not re-probed during this GitHub-only reconciliation. The prior handoff's degraded watcher/recovery-attention observation therefore remains historical/last-known, not a newly verified current fact.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=3a9e213061941ac58d926afaf7c9e948dafb43d00241d298ba5ed02318e6003f bytes=694 -->
## Controlled multi-project concurrency — 2026-09-21

Bounded fair multi-project concurrency is merged and validated. Runner MCP now separates mailbox acceptance from durable test execution, maintains fair logical per-project queues, returns immediate job IDs, exposes safe queue/worker/job state, and keeps same-project overlap opt-in only. High-risk mailbox actions remain excluded.

The authenticated MCP request limit was also raised from 60 to a still-bounded 600 requests per minute so concurrent mailbox workers and normal status polling do not hit a transport bottleneck before worker or queue capacity. Test-worker, project-lock and queue limits remain independent safety controls.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=b69822459ba8f4c5d4f9a71708e921f29d77ba446b399e92d3c9d4a62232e534 bytes=1204 -->
## Shared watcher migration proof — 2026-09-21

A private deployment has been migrated from the pilot poller to the shared `runner-mcp github-watcher run` runtime. The watcher was explicitly bootstrapped at the current request head, so historical mailbox entries were not replayed. After fresh requests and a package restart, the private cursor matched the request head, the replay ledger contained only completed records, and the heartbeat reported healthy with zero recovery attention.

Live protocol-v1 checks completed for `project_status`, `project_capabilities`, `list_test_profiles`, `queue_status` and `worker_status`. A real predefined test request was accepted asynchronously and later reached a terminal passed state through `job_status`. During that proof, the MCP SDK's multi-item encoding for list-returning tools exposed a compatibility gap; the loopback executor was hardened to accept bounded object-only multi-item list results while scalar tools remain fail-closed.

The legacy private poller is disabled in that deployment. Completion-notification transport remains an independent capacity concern and is not part of mailbox execution authority.

# Current state

Date: 2026-09-21


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=935873d3eb6c92f3fa0761bc7f40aefc967a3595a7b20c8d2a72d325276e7e11 bytes=22190 -->
## Status

Runner MCP Phases 0 through 9 and Phase 3.9 launch-readiness are merged to main. Phase 3.7 formalizes the GitHub mailbox transport; Phase 3.8 adds bounded results and replay protection. Phases 3.8.1 through 3.8.7 add completion events, restart safety, the transport-neutral processor, hardened GitHub transport, incremental watcher coordination, the loopback MCP executor and private-config watcher runtime. Phase 3.8.8 adds bounded fair multi-project concurrency. The shared watcher runtime has now also been proven in a private deployment with explicit bootstrap, restart-safe cursor/replay recovery, bounded concurrent request handling, strict result publication and asynchronous test-job follow-up. GitHub remains the source-code surface, while Runner MCP remains the local execution and safety boundary.

Phase 0:
- repository structure defined;
- public infrastructure-data ban documented;
- security baseline drafted;
- threat model drafted;
- example project configuration added;
- public example safety tests added;
- manual privacy scan clean.

Phase 1 foundation:
- MCP server skeleton added;
- bearer-token verification hook added;
- health endpoint added;
- project registry added;
- `list_projects` added;
- `project_status` added;
- append-oriented audit logging added;
- per-request IDs added;
- bounded in-memory rate limiting added;
- health endpoint exempted from operator rate limiting;
- unauthenticated MCP requests verified to fail closed;
- project roots/repositories/services validated before use;
- DNS-rebinding protection bound to the private runtime MCP resource URL;
- authenticated MCP handshake and tool discovery verified end-to-end.

Phase 2 safe file access:
- `read_project_file` added with bounded line pagination;
- `list_project_files` added with bounded non-recursive listing;
- `file_metadata` added without exposing configured root paths;
- absolute paths, traversal, backslashes and symlinks rejected;
- secret paths such as environment files, keys and database artifacts blocked;
- binary/private-key content blocked;
- known literal secret values redacted;
- file-size, line-count and directory-entry limits enforced;
- MCP-level allowed/denied file reads and audit behavior tested end-to-end.

Phase 2.5 operator safety:
- external operator-stop file policy added;
- future operator actions fail closed until stop mechanism is configured;
- future operator actions remain read-only until retention values are explicitly confirmed;
- `safety_status` exposes safety state without returning private paths;
- code-release cleanup requires both count and age thresholds;
- default proposal is 20 releases and 90 days;
- PITR and pre-migration backup retention are separate controls;
- one approved code rollback may move back exactly one release;
- database restore always requires explicit approval;
- automatic production database restore is prohibited;
- operator-safety rules documented for later test/deploy/migration phases.

Phase 3 controlled test execution:
- private predefined test-profile schema added;
- MCP clients select only project and profile name, never a command string;
- executables must be absolute and are launched with `shell=False`;
- unsafe working-directory traversal and process-control environment variables are blocked;
- asynchronous jobs expose safe status, cancellation and paged scrubbed logs;
- per-project and global concurrency are bounded;
- test timeout and log-size limits are enforced;
- external operator stop terminates running test process groups;
- unfinished jobs are marked interrupted after Runner MCP restart;
- job metadata/logs use restrictive permissions;
- environment secrets, project paths and absolute command paths are scrubbed from logs;
- MCP lifecycle from `run_tests` through `test_status` and `get_test_log` is tested end-to-end;
- test-code trust boundary is documented; untrusted public-fork code remains excluded until stronger isolation exists.

Phase 3.5 onboarding:
- installable `runner-mcp` console command added;
- non-root `install.sh` added;
- interactive setup supports safe local mode and explicit public mode;
- generated private config uses restrictive filesystem permissions;
- inherited shell variables do not override setup-managed private runtime config;
- setup overwrite preserves the existing bearer credential unless `--rotate-token` is explicit;
- `status`, `doctor`, `emergency-stop` and `serve` commands added;
- project add/list/remove commands added without manual YAML editing;
- test-profile add/list/remove commands added;
- pytest and Ruff presets auto-detect project virtual environments;
- custom executable and project paths reject symlink components;
- project config updates are lock-protected and atomic;
- user-first README and QUICKSTART added.


Phase 3.7 GitHub mailbox bridge protocol:
- public infrastructure-neutral architecture and usage guidance added;
- versioned JSON requests are size-bounded and reject duplicate keys;
- request fields are strict and unknown fields fail closed;
- only list_projects, safety_status, project_status, project_capabilities, list_test_profiles and run_tests are allow-listed;
- no shell, executable, filesystem path, environment, service or arbitrary MCP tool may be supplied through the protocol;
- migration, deployment, rollback and restore remain outside the mailbox bridge and keep their existing approval boundaries;
- reusable public protocol logic is separated from private watcher credentials and infrastructure configuration.


Phase 3.8 bridge result envelope and replay protection:
- strict protocol-v1 result envelopes added for completed and failed operations;
- result payload size, nesting, collection count and string length are bounded;
- unknown result fields and duplicate JSON keys fail closed;
- sensitive result keys and absolute locations/URLs are conservatively redacted;
- failed results use bounded safe error codes instead of arbitrary raw process or exception output;
- canonical SHA-256 request fingerprints added;
- local replay ledger stores only request ID, fingerprint, allow-listed action and first-seen timestamp;
- duplicate identical requests are detected and must not execute again;
- reusing an existing request ID with changed content fails closed;
- corrupt, oversized, capacity-exhausted and symlinked replay-ledger states fail closed;
- replay ledger files are restricted to the service account;
- an initial umbrella project identity and a free public-launch-readiness plan were added without changing Runner MCP's product identity or security boundaries;
- public CI validates pull requests and main on a fresh standard GitHub-hosted runner with read-only repository permissions, pinned official actions and no private secrets; standard runners are free for this public repository.


Phase 3.9 public launch readiness:
- README now leads with a concise problem statement, architecture and safety boundary;
- the umbrella identity remains secondary; Runner MCP retains its own product/package identity;
- five-minute local evaluation demo added alongside the full Quickstart;
- root security-reporting policy added;
- public changelog and release checklist added;
- factual launch copy prepared without publishing external posts;
- privacy-safe bug and feature request forms added;
- pull-request template reinforces security invariants and public-repository hygiene;
- package metadata expanded for future public distribution;
- launch-readiness gate explicitly tracks what is complete and what still needs clean-environment/release verification;
- no marketing telemetry or paid runtime dependency added.

Service auto-start packaging — 2026-09-21:
- fixed local CLI management for the Runner MCP server, shared GitHub watcher and completion watcher;
- systemd user services remain preferred when a usable user bus exists;
- a managed cron backend is available for headless accounts without a usable user bus;
- the cron backend uses a marked private-user crontab block and per-component file locks; it executes only fixed Runner MCP argv and never accepts a shell command;
- unmanaged pre-existing Runner MCP cron entries make installation fail closed to prevent duplicate supervisors;
- the server remains loopback-only and no generic service/unit/cron command can be supplied by a remote client;
- optional watcher supervision requires private configuration plus explicit bootstrap state before installation;
- generated autostart state contains no credentials; foreign systemd units and unrelated cron entries are preserved;
- safe status reports only backend plus component installed/enabled/active state.

Test runtime hardening — 2026-09-21:
- local PostgreSQL validation exposed that the existing per-job `TMPDIR` could make Unix-domain socket paths exceed the platform limit when the private jobs root is long;
- Runner MCP now allocates a short, unique 0700 temporary directory below the fixed system temp root for each test job;
- the short temp path is included in private-path log scrubbing and removed after the job terminates;
- this is project-neutral and does not add environment passthrough or project-specific command authority.

Phase 3.8.1 task-completion feedback:
- strict terminal completion events added for succeeded, failed and cancelled outcomes;
- deterministic event IDs provide notification deduplication without exposing private source identifiers;
- completion source and operation are fail-closed bound;
- test completion requires a safe predefined profile identifier;
- attention state is derived from the terminal result;
- event parsing rejects unknown fields, duplicate keys, non-standard JSON constants and oversized payloads;
- completion payloads exclude paths, hosts, URLs, credentials, environment values, service names and raw logs;
- execution replay protection remains separate from notification deduplication;
- notification transport failure may be retried but must never rerun the completed task;
- public completion contract is transport-neutral; private destinations remain private configuration;
- built-in completion delivery now observes persisted terminal test jobs, uses deterministic event markers plus a private delivery ledger, and has a live exactly-once private proof; it no longer depends on repository-specific self-hosted Actions capacity.

Fail-closed mailbox recovery — 2026-09-21:
- exact claimed/completed requests missing a durable result can be locally resolved to terminal `RECOVERY_REQUIRED` without invoking the executor;
- a strictly valid unclaimed request can be locally abandoned to terminal `OPERATOR_ABORTED` without execution;
- a malformed historical request can be quarantined only when every sibling request in the current backlog already has a matching durable result and the request head remains unchanged;
- the raw recovery fetch is bounded and fixed-path; normal watcher processing remains strict protocol-v1 parsing;
- a live malformed legacy `sync_project` request was quarantined after 40 sibling requests were verified durable/completed, restoring heartbeat to healthy with zero replay;
- no replay-ledger reset, cursor reset command, request deletion or blind task retry exists in these recovery paths.

Phase 3.8.2 watcher resilience and restart recovery:
- replay entries now carry an explicit claimed/completed lifecycle;
- legacy replay entries without state are treated conservatively as claimed;
- completion is recorded only after a safe result is durable;
- restart classification distinguishes process, result-exists, ambiguous-claim and result-missing states;
- ambiguous or missing-result work is never automatically re-executed;
- public heartbeat exposes only healthy/backlog/degraded plus bounded counts and oldest-pending age;
- request IDs and infrastructure metadata are excluded from heartbeat output;
- stale thresholds and observation counts are bounded;
- duplicate pending observations fail closed;
- transient transport retries are bounded and limited to timeout/rate-limit/unavailable failures;
- authorization and invalid-response failures are not automatically retried;
- watcher resilience and task-completion notification remain separate concerns.

Phase 3.8.3 transport-neutral bridge processor:
- request parsing and replay claim are enforced before execution;
- completed duplicate requests never execute again;
- claimed duplicates become an ambiguous recovery state;
- executor interface exposes only the six mailbox-allow-listed actions;
- run_tests is represented as an explicit run_tests_to_completion(project, suite) operation;
- executor exceptions are converted to generic safe failure envelopes;
- unsafe executor output fails closed as UNSAFE_RESULT;
- only scrubbed/bounded serialized results reach the transport sink;
- durable result persistence precedes replay lifecycle completion;
- persistence/finalization failures require recovery and never authorize action replay;
- GitHub credentials, branches, endpoints and supervisor configuration remain outside the public processor.

Phase 3.8.4 hardened GitHub mailbox transport:
- fixed GitHub API host; no caller-supplied endpoint;
- safe repository/ref/token shape validation;
- fixed request/result/heartbeat mailbox locations;
- bounded API response and mailbox entry counts;
- strict GitHub JSON rejects duplicate keys and non-standard constants;
- wrapped base64 is accepted only after validation;
- request payload ID must match its filename;
- results are create-once and idempotent only for identical existing content;
- conflicting result content fails closed;
- all result read/write transport failures enter the BridgeProcessor persistence-recovery boundary;
- heartbeat publication is bounded and validated;
- HTTP/network failures are safely classified without raw response leakage;
- transport uses the Python standard library and adds no paid runtime dependency.

Phase 3.8.5 incremental watcher coordinator:
- bounded transient GitHub retries only for timeout/rate-limit/unavailable failures;
- fast-forward request discovery from a private local cursor;
- no historical replay on first start; bootstrap is explicit;
- cursor file is 0600, lock-protected and refuses symlinks;
- cursor advancement uses an expected previous SHA to detect concurrent watchers;
- existing durable results are reconciled without action execution;
- claimed or completed requests missing results never execute again automatically;
- persistence/finalization recovery leaves the cursor behind for safe reconciliation;
- malformed request changes fail closed and block cursor advancement;
- heartbeat publication stays independent of completed task execution;
- heartbeat delivery failure cannot cause an action replay;
- non-request commits advance the cursor without creating fake work.

Phase 3.8.6 loopback MCP bridge executor:
- local MCP endpoint is restricted to loopback HTTP(S) and the exact /mcp path;
- URL credentials, query strings and fragments are rejected;
- bearer token, MCP session ID and test job ID values are bounded/validated;
- MCP response bytes and JSON/SSE parsing are fail-closed;
- raw transport/server/tool errors are not exposed through bridge results;
- public executor exposes only the six mailbox bridge operations;
- generic MCP dispatch remains private and internally allow-listed;
- run_tests uses internal test_status polling only until terminal state;
- test logs are never fetched by the bridge executor;
- terminal run_tests output contains only project, suite and status;
- polling and total wait durations are bounded.

Phase 3.8.7 private-config watcher runtime and CLI:
- private GitHub repository/refs/token are stored only in the 0600 runtime environment;
- mailbox configure/status/remove use existing atomic private-config locking;
- status output never returns repository, refs or token;
- token entry uses a hidden prompt and there is no token CLI argument;
- setup overwrite preserves DB and mailbox secrets, including during bearer-token rotation;
- private replay/cursor files are derived inside the private config directory;
- explicit watcher bootstrap skips historical requests;
- one-cycle watcher output is limited to safe state/counts;
- continuous watcher polling and heartbeat cadence are separately bounded;
- heartbeat is slower than request polling by default and is refreshed on state transitions;
- heartbeat failure remains independent from completed action execution.

Phase 3.8.9 bounded operational bridge:
- the mailbox action enum now reaches existing configured service, backup, migration, deployment and rollback capabilities through explicit methods only;
- test-log retrieval is bounded to 100 lines per request and remains subject to test-runner redaction plus bridge-result scrubbing;
- service mutations accept only configured service aliases and preserve per-alias opt-in plus emergency-stop enforcement;
- backup creation uses only configured database state; no DSN/path/command input is accepted from the mailbox;
- migration/deploy/rollback plans can be requested and inspected remotely, but approval granting remains local/human-controlled;
- apply/deploy/rollback execution requires a valid pre-approved opaque approval ID and cannot bypass action/project/binding/expiry checks;
- deployment/rollback status accepts only validated opaque job IDs;
- restore/PITR, production mutations, arbitrary shell/argv/path/env/unit/tool input remain unavailable.

Phase 4 staging service management:
- private service aliases map to systemd-user units;
- service aliases default to read-only;
- start, stop and restart permissions are independently opt-in;
- MCP list/status output never exposes private unit names or health URLs;
- optional HTTP health checks return only safe health state;
- operator emergency stop blocks mutating service actions while status stays available;
- systemctl invocation uses fixed argument arrays with `shell=False`;
- raw systemctl failure output is not returned to MCP;
- no sudo or generic system-service control;
- CLI service-config add/list/remove avoids manual YAML editing;
- MCP list/status/restart/emergency-stop flow is integration tested.

Phase 5 PostgreSQL backup and migrations:
- private DB connection strings use dedicated `RUNNER_MCP_DB_*` variables;
- CLI database connection input is hidden and never echoed;
- setup overwrite preserves existing DB secrets;
- backup root/project directories and dump/metadata files have restrictive permissions;
- pg_dump receives the DSN via child environment and not command-line arguments;
- MCP exposes backup metadata only, never dump contents or private paths;
- migration status/apply use predefined argv arrays and `shell=False`;
- migration output is bounded and scrubbed for DSN/private paths/secrets;
- apply always creates a pre-migration backup and rechecks operator stop afterwards;
- migration failure keeps the backup and never performs automatic restore;
- database restore, PITR/WAL orchestration and retention pruning remain intentionally unimplemented.

Phase 6 staging deployment:
- staging-only deployment config with private release storage;
- clean Git HEAD is the only deployment source;
- client cannot supply arbitrary Git ref or build shell;
- Git hooks/fsmonitor disabled during preflight/archive operations;
- required tests run before release creation and source cleanliness is rechecked;
- repository symlinks are rejected from release archives;
- optional database migrations use the Phase 5 pre-migration backup flow;
- current-release activation uses an atomic symlink replacement;
- service restart requires a configured health check;
- activation failure auto-rolls code back one release only when no DB migration ran;
- post-migration activation failure requires manual recovery and never auto-restores DB;
- deployment jobs are asynchronous, private, persisted, and marked interrupted after restart;
- MCP plan/start/status lifecycle is integration tested;
- deployment config is manageable by CLI without exposing release paths.

Phase 7 controlled rollback:
- release history exposes safe metadata, retention protection and rollback eligibility;
- retention protection uses both minimum count and minimum age;
- release metadata identity/commit/timestamp/environment/permissions are fail-closed validated;
- rollback target is always the direct previous release from trusted metadata;
- unknown MCP tool arguments are globally rejected;
- current releases that applied DB migrations block code rollback;
- rollback runs as a persisted async job sharing the per-project deploy/rollback exclusion;
- successful rollback restarts and health-checks the configured service;
- failed rollback health reactivates the original current release when the stop is not active;
- no database restore, arbitrary target, production rollback or automatic cascade.

Phase 8 adapter foundation:
- built-in allow-listed adapter registry with no dynamic imports from config;
- generic adapter never guesses commands or automatic presets;
- Python adapter inspects safe local markers/tooling without returning paths;
- project adapter IDs are validated fail-closed;
- CLI and MCP can list adapters and inspect safe project capabilities;
- `auto` resolves only to existing allow-listed test/migration presets;
- named private/company project adapters remain outside the public repository.


Phase 9 human approval gates:
- migration, deployment and rollback require short-lived human approvals;
- MCP can request/inspect plans but cannot approve them;
- approval is local CLI only with explicit confirmation phrase;
- approvals are action/project/plan-bound, short-lived and single-use;
- migration approval binds a clean Git HEAD;
- deployment and rollback jobs are pinned to their approved commit/release targets;
- production project mutations are blocked; staging remains the only mutable environment;
- AIfordable-owned Agent Bus is the required primary runtime control path;
- GitHub mailbox is bootstrap/fallback only and must be independently disable-able;
- Desktop Commander remains break-glass only;
- optional third-party client tunnels do not become control authority.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=b4266264414c0a975bc9b4aa336e04410d98e59c38ee8aa8a70f972d56528f47 bytes=3103 -->
## Validation

Current validation is green:
- Python 3.12 compile: green;
- Ruff: green;
- pytest: green in current CI; exact test counts are recorded with dated validation/release evidence rather than treated as durable status here;
- merged request-capacity change passed public CI including whitespace checks;
- live private bridge validation passed both Runner MCP lint and unit profiles;
- git diff whitespace check: green;
- HTTP auth/rate-limit tests: green;
- authenticated MCP handshake/tool-discovery test: green;
- unexpected Host rejection test: green;
- traversal/symlink/secret/binary/size/pagination file tests: green;
- MCP file-read allow/deny integration test: green;
- operator-stop/retention/rollback guard tests: green;
- startup fail-closed retention-confirmation tests: green;
- MCP safety-status integration test: green;
- controlled test-runner timeout/cancel/stop/concurrency/log-redaction tests: green;
- MCP test-job lifecycle integration test: green;
- test-profile schema and startup fail-closed tests: green;
- dependency check: green;
- non-root installer integration test: green;
- installed console command version/help smoke test: green;
- project-aware guide smoke test: green;
- GitHub mailbox bridge protocol validation tests on merged Phase 3.7: green;
- live private mailbox probe for the configured runner-mcp test-profile listing: green;
- isolated Phase 3.8 result-envelope/replay logic checks: green;
- full Phase 3.8 branch CI on the free standard runner for this public repository: green;
- operator-wrapper installer tests: green;
- onboarding/project/test-profile CLI tests: green;
- service manager permission/emergency-stop/subprocess tests: green;
- MCP service alias/status/restart integration test: green;
- service-config CLI/config-manager tests: green;
- PostgreSQL backup/metadata/permissions/secret-isolation tests: green;
- migration timeout/failure/pre-backup/redaction tests: green;
- MCP database backup/migration/emergency-stop lifecycle test: green;
- database-config and hidden-prompt CLI tests: green;
- staging release/git cleanliness/symlink/test/migration/health rollback tests: green;
- deployment job persistence/interruption/error-sanitization tests: green;
- deployment-config storage/validation/CLI tests: green;
- MCP asynchronous deployment plan/start/status/emergency-stop test: green;
- release listing/metadata-tamper/migration-boundary rollback tests: green;
- rollback job persistence/blocking tests: green;
- MCP one-step rollback/list/plan/status and arbitrary-target rejection test: green;
- adapter registry/inspection/symlink-safety tests: green;
- adapter auto-preset/config validation tests: green;
- CLI and MCP adapter capability tests: green;
- approval expiry/replay/action/project/fingerprint/permission tests: green;
- clean-Git high-risk source binding tests: green;
- production mutation gate tests: green;
- local approval CLI explicit-confirmation test: green;
- MCP approval request/consume migration/deploy/rollback flows: green;
- git diff whitespace check: green;
- private-address/path scan: clean.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=9d5eb2390935f1726a444ce4299ef8a13ba72adf449ff5ea20cc98f4db59fcd2 bytes=341 -->
## Deliberately not implemented yet

- arbitrary shell;
- production actions;
- database restore;
- PostgreSQL WAL/PITR orchestration;
- automated backup-retention pruning;
- production deployment;
- production rollback;
- arbitrary/multi-step automatic rollback target selection;
- automatic database restore;
- automatic release pruning.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=d3cf8e1054d78e56e1860ec956c905df304ba8148ebf3b62f48c78d2cabb64e3 bytes=656 -->
## Next steps

The shared watcher migration, restart/reconciliation proof, exactly-once completion-notification proof, clean-Linux five-minute demo validation and non-root systemd user autostart packaging are complete. Keep obsolete pilot execution paths disabled, continue guided private-connectivity/TLS onboarding, and prepare the first tagged alpha only from an exact green commit.

Before activating real project test/service/database/deployment profiles, create the private runtime configuration and verify Linux-account, service-health and PostgreSQL recovery boundaries on the actual host.

Do not add real environment values to this repository.



<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=f2c841f3f6d92ede8785a9beb4cd053d77fabdcf95433e0921c8184f07ed1885 bytes=6307 -->
## Safe project sync and adapter test presets — 2026-09-21
- Added a narrow `sync_project(project, commit)` mailbox capability for staging validation. The request accepts only an allow-listed project code and a full 40-character commit ID.
- Source sync requires a clean worktree, blocks submodules, validates that `origin` is exactly the configured GitHub repository, fetches with Git hooks disabled and terminal prompting off, verifies the commit is reachable from `origin/*`, and checks out the exact commit detached.
- Source sync refuses to run while that project's tests are queued or active. No branch, remote, filesystem path, executable, command, service or environment variable can be supplied by the mailbox.
- Python projects now expose fixed safe adapter presets `pytest` and `ruff` when the required executable is detected in `.venv/bin` or `venv/bin`. Configured profiles still take precedence.
- Adapter presets use fixed argv/cwd/env/timeout definitions. `custom` is deliberately excluded from implicit mailbox availability.
- Added protocol, executor, source-control and test-runner regression coverage for commit pinning, extra-field rejection, busy-project rejection, safe preset discovery/execution and custom-preset denial.
- This change does not enable migration, deployment, rollback, arbitrary shell or arbitrary Git ref execution through the mailbox.

Runtime observability bridge — 2026-09-21:
- added fixed read-only `runtime_status` and `runtime_doctor` MCP/bridge actions;
- output is intentionally host-neutral: version, safe capacity/configuration booleans and bounded check summaries only;
- private paths, endpoints, hostnames, environment values, service units and raw process output remain excluded;
- this is the first self-operations step toward removing routine dependence on general-purpose remote desktop tooling.

Shared Playwright runtime — 2026-09-21:
- Runner MCP E2E jobs previously replaced HOME and therefore could not see a shared Playwright/Chromium cache unless it was passed through manually;
- test profiles can now declare `runtime: playwright`;
- the browser cache comes only from private `RUNNER_MCP_PLAYWRIGHT_BROWSERS_PATH`, is locally validated and is scrubbed from logs;
- missing or unsafe browser runtime fails closed; PastEntrance does not need a project-code workaround for this boundary.

Runner MCP self-update — 2026-09-21:
- added fixed `self_update(commit)` and `self_update_status(job_id)` operations for the configured canonical Runner MCP project;
- commits are lowercase full object IDs and must be reachable from `origin/main`; direct MCP calls and mailbox calls enforce the same lowercase boundary;
- lint and unit profiles gate installation, and the source commit is rechecked immediately before the fixed local install;
- server, GitHub watcher and completion watcher use component-specific restart/reexec paths; callers cannot choose executables, commands, services or paths;
- private job/state/restart metadata is permission-restricted and restart recovery marks unfinished update jobs interrupted rather than replaying them;
- the current read-only `runtime_status` and `runtime_doctor` behavior is preserved, with self-update readiness/state added to runtime status;
- the local MCP bridge allow-list now explicitly includes both observability actions as well as the two self-update actions, closing the gap where protocol support existed but local dispatch could still reject runtime observability;
- arbitrary package-manager arguments, repositories, refs, paths, environment values, process controls and general remote-shell behavior remain excluded.


Self-update hardening follow-up — 2026-09-22:
- review of PR #37 found and fixed three integration gaps before merge: local MCP dispatch had not allow-listed runtime observability, the direct self-update capability normalized uppercase commits instead of rejecting them, and `self_update_status` was present in the enum/mapping but missing from strict request validation;
- the self-update source is now guarded across post-sync verification, lint, unit and install, closing the window where another source sync could change the checkout between validation steps;
- the project source guard was made re-entrant so the self-update orchestration can hold it while existing test-start/install paths safely re-enter it;
- PR #37 merged as `8570f842ffad5282bb28a89a77bcbcba5dd01bcd` after clean five-minute demo, built-artifact validation, Ruff and 704 pytest tests all passed.

Self-update activation recovery — 2026-09-22:
- follow-up work makes restart intent durable across fixed-component re-exec failure rather than consuming the marker before an unsuccessful activation;
- restart markers now cover server, GitHub watcher and completion watcher, are create-once and are batch-prepared so partial marker creation is rolled back;
- a new self-update is refused while any fixed activation marker remains pending;
- runtime status exposes only a boolean pending state and bounded fixed-component count, not paths/process identifiers;
- server self-reexec retries are bounded; watcher/notifier re-exec failure restores the marker so managed systemd/cron supervision can retry after process restart;
- failures after package installation are distinguished as activation failures with restart required, while pre-install failures remain ordinary self-update failures;
- package-install rollback remains a separate future hardening item; this slice improves activation recovery without claiming atomic package rollback.

Activation recovery merged — 2026-09-22:
- PR #40 merged as `1d160afdb9c0b6e0d3ebb3a74b88644b84eb348e`;
- validation was fully green: Ruff, 708 pytest tests, clean five-minute demo and built-release artifact;
- fixed-component restart intent now survives a failed re-exec, pending activation blocks overlapping self-updates, and runtime status reports only a bounded pending state/count;
- issue #7 (mailbox liveness/stale-request recovery) was closed as completed because its heartbeat, retry and fail-closed recovery scope is already implemented and live-proven;
- next self-update hardening target is package-install rollback/staging; current activation recovery does not claim atomic recovery from a failed in-place pip installation.



<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=65a4c17bd261c08b99cd160400a4caecc738377716483d4fdfd6fdc6b9e7ea97 bytes=5127 -->
## 2026-09-22 — external review triage and low-risk cleanup

Claude's read-only review branch `claude/roadmap-review-suggestions-xxbhfo` was evaluated against the newer main baseline rather than merged wholesale. The review branch was based on `319259c7...`, before the commit-pinned self-update and recoverable activation work, so its exact test counts and some roadmap observations were already stale.

Accepted low-risk findings in this slice:
- gate the demo-smoke and release-artifact CI jobs on the main validate job so obviously invalid commits do not spend extra runner time;
- expose the validation workflow status from README and clarify that the operator wrapper is unnecessary for same-account installs;
- define status authority explicitly: roadmap for architectural phase status, handover for chronology, CI/release records for exact validation results;
- reconcile stale roadmap "Next" items that still described watcher migration, coordinator integration, completion proof and self-operation work that is already implemented;
- add direct unit coverage for the append-only audit logger and its 0600 file-permission contract.

Deferred rather than applied blindly:
- a shared `secure_io` rewrite: worthwhile, but the existing atomic/private-write call sites have different lifecycle and failure semantics, so this needs an inventory plus dedicated regression tests rather than a mechanical replacement;
- a generic audited-tool decorator: potentially useful, but audit payloads and failure categories differ by tool family and should not be homogenized without a separate design/test slice;
- watcher `logging`: operationally useful, but must first define a scrubbed, category-only logging contract so diagnostics cannot become a new private-data leak;
- large `server.py`/`cli.py` splits and adapter plug-in discovery: maintenance work, not current safety or self-update blockers;
- a full roadmap status table: not added because it would duplicate per-phase status and create another drift surface. The source-of-truth rule and stale-status cleanup address the underlying problem with less duplication.

The next functional priority remains the staged/rollback-capable self-update package-install strategy, plus live bootstrap/proof on the private host when that host can be upgraded through an available safe path.


Review cleanup merged — 2026-09-22:
- PR #41 merged as `0e66368ca1377359019de1d594833377892db7aa`;
- validation: Ruff and whitespace checks green, pytest 711 passed with one known third-party warning, clean demo green, built release artifact green;
- Claude's review branch remains unmerged by design; only independently revalidated low-risk findings were adopted;
- next functional target remains staged/rollback-capable self-update installation plus live private-host bootstrap/proof.


Self-update package-install recovery hardening — 2026-09-22:
- PR #43 stages the validated target as a private wheel instead of installing directly from the checkout;
- when a known installed baseline exists, a private recovery wheel is built before source sync while the project source guard remains held across baseline staging, target sync, lint/unit validation, target staging and package mutation;
- a strict private 0600 install-transaction marker is persisted before the in-place pip operation; pending recovery is exposed only as a bounded boolean and blocks overlapping self-updates;
- target installation must also pass a fresh-process Runner MCP import verification;
- a caught target install/import failure rolls back only when both baseline-package reinstall/import verification and exact baseline source restoration succeed; otherwise the transaction remains fail-closed as `install_recovery_required`;
- same-commit self-update requests still verify reachability through `origin/main` and then avoid unnecessary reinstall/restart;
- clean CI exposed that offline `--no-build-isolation` wheel staging requires the setuptools build backend to remain available at runtime, so `setuptools>=75` is now an explicit runtime dependency; this dependency-set change reinforces that the first private-host bootstrap must use the normal dependency-resolving installation path;
- the current design deliberately does not claim atomic in-place pip mutation. A process interruption can leave an install transaction pending; the next hardening slice is a bounded local recovery command before live package-install fault injection.


Package-install recovery merged — 2026-09-22:
- PR #43 merged as `2b7dac9fb3c9e5168c07c7967333995b646957de`;
- final validation was fully green: Ruff, whitespace, 742 pytest tests with one known third-party warning, clean five-minute demo and built release artifact;
- the source guard now remains held through installed-state persistence, restart-marker preparation and install-transaction finalization, closing a final post-install source-race window;
- the next hardening target is a bounded local operator recovery command for persisted install transactions; live package-interruption fault injection remains deferred until that local recovery path exists.



<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=902f6a51376e73e48a36900210ac10dc03811d6b77b554a6f8d563ece1d5610b bytes=1994 -->
## 2026-09-22 — bounded local self-update install recovery

A local operator-only recovery path is being added for persisted rollback-capable self-update install transactions:
- `runner-mcp self-update-recovery` is local CLI only; it is not mapped into MCP or the GitHub mailbox;
- recovery requires the operator emergency stop to be active and exact confirmation `RECOVER SELF UPDATE`;
- only the private staged baseline wheel from the persisted transaction can be used;
- the installed package is reinstalled and import-verified, source is restored to the exact baseline commit reachable from `origin/main`, and installed-state metadata is reset to that same commit;
- the transaction is cleared only after all of those checks succeed; otherwise recovery remains pending and further self-update stays blocked;
- bootstrap/first-install transactions without a known baseline are deliberately not auto-recoverable;
- pending activation markers and install recovery are not allowed to overlap.


Local install recovery merged — 2026-09-22:
- PR #44 merged as `3ce122012d56ead3fbf75dfbf8fe770572f3ed47`;
- validation was fully green: Ruff, whitespace, 753 pytest tests with one known third-party warning, clean five-minute demo and built release artifact;
- persisted rollback-capable self-update transactions can now be recovered only through local `runner-mcp self-update-recovery`, with the operator emergency stop active and exact confirmation;
- the recovery path restores the private staged baseline package, fresh-process import validity, exact baseline source commit and installed-state metadata before clearing the transaction;
- bootstrap/no-baseline transactions and overlapping activation recovery remain fail-closed;
- no install-recovery action was added to MCP or the GitHub mailbox;
- next: bootstrap this merged baseline on the private host and prove same-commit, forward-update and deliberately interrupted/recovered package-install paths through the safe operating model.


<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=1d962fddb2194b13471317ed172b0b0de11678fc911cf4a36775c9d45a382919 bytes=719 -->
## Coordination checkpoint — 2026-09-22

Canonical coordination now uses `SESSION_HANDOFF.md`, `AGENT_EXCHANGE.md` and `RESUME_PROMPT.md`. GitHub live state wins over stale handoff text.

Immediate priority:
1. reconcile the four private watcher recovery-attention items without replay/reset shortcuts;
2. confirm the pending read-only runtime-status probe;
3. reconcile and, if still green/current, merge PR #45;
4. bootstrap/prove the newest recovery-capable self-update baseline on the private host.

Current blocker: watcher heartbeat is degraded by four recovery-attention items, so cursor advancement is intentionally withheld. Desktop Commander is unavailable; use GitHub plus the bounded Runner-MCP bridge.



<!-- /doc-memory-backup -->
<!-- doc-memory-backup/v1 sha256=8e04b6dda313a6c40ecba752d75b075e63dfdea9c343b4377b92fd7a86147c69 bytes=435 -->
## Agent Bus architecture correction — 2026-09-29

A GitHub primary-rate-limit incident proved that the mailbox cannot remain operationally primary.
The required target is now explicit: AIfordable-owned durable relay + outbound-only Runner Fabric
Agent Bus. GitHub remains source/CI during migration and later optional mirror/bootstrap/fallback.
Runner MCP #125/#130 and Runner Fabric #356 track the implementation and live cutover.

<!-- /doc-memory-backup -->
