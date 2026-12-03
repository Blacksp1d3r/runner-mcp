<!-- KOP | Eigenaar: Blacksp1d3r | Project: runner-mcp | Programma: IIT #341 | Aangemaakt in versie: 0.1.235 (bron) | Datum: 2026-12-03 | Doel: oorspronkelijke API/SQL- en Native-custody-verwachtingen documenteren. -->

# #341 — Verwisselde servicepoort en bewust D1 Normal-herstelanker

**Incident 2–3 december 2026.** De fout betrof een privé, operatorgebonden, uitsluitend lezende toelatingscontrole voor een Runner-MCP-update. Er is **geen** SQL-dienstuitval, Native-herstelfout of defect in de gepubliceerde Runner-MCP-bron aangetoond. De oorspronkelijke diensten en configuraties zijn niet gewijzigd.

## Twee verschillende diagnosefouten

**1. Verkeerde SQL-listenerverwachting.** De eerste controle vergeleek de SQL-relay-MainPID met de luisterpoort van de afzonderlijke API. Dat leverde de STOP-categorie `SQL_LISTENER_OWNER_DRIFT` op. De canonieke infrastructuurregistratie en onafhankelijke kernel-, service-cgroup- en HTTP-metingen wezen de twee bestaande, gezonde diensten correct aan. De herstelactie in de **private preflight** was het corrigeren van de verwachte service/poort-koppeling met behoud van de exacte FD-/PID-/procesgeneratiecontroles. De SQL-service zelf hoefde niet te worden veranderd.

**2. Te brede linkcount-regel.** De daaropvolgende API-toevoeging aan dezelfde preflight eiste `st_nlink == 1` voor ieder unitconfiguratiebestand. Een bestaande API-drop-in had eigenaar UID1001, mode 0600, toegelaten grootte maar `st_nlink=2`. Twee stabiele oorspronkelijke snapshots bevestigden dat dit de enige afwijzing was. Een afzonderlijke, door de originele operator uitgevoerde read-only metadatalocator vond **precies één** andere naam: `AF227_D1_NORMAL_ANCHOR`, volledig binnen de toegelaten onderzochte roots.

Het bestaande AF227 D1 Native Normal-algoritme maakt deze tweede harde link **bewust**: `E8NativeFiles.publish_normal` hardlinkt het blijvende Normal-herstelanker vóór de atomaire vervanging van het actieve profiel. `D1NativeCustodyReader.observe` bewaakt reeds de originele, Held-, Ready- en Normal-receipts, de Normal/Ready-ankers, de exacte inode, bestandsinhoud en profielhash. Runner-MCP hergebruikt de bestaande reader via `AF227VerifiedCustodyAdapter`.

## Preventie en hersteldiscipline

- Haal de verwachte service/poort-identiteit uit het **bestaande** infrastructuurregister en bewijs telkens de actuele MainPID, socket-FD en cgroup. De beveiligingscontrole niet verwijderen om een onjuiste verwachting te laten slagen.
- Behoud de generieke `nlink==1`-eis voor alle andere Runner-MCP-, SQL-, Fabric- en unitconfiguraties. Een uitzondering mag **uitsluitend de exacte originele API-drop-in** betreffen, na authentieke oorspronkelijke F35-operatie/Original-receipt, tweemaal een onafhankelijke Native D1 Normal-custody-readback, stabiele Manager-/procesgeneratie en geverifieerde F35 terminal result + onafhankelijke requester-ACK. Een herkenbare alias of een gematchte bestandsnaam alleen is **nooit** voldoende.
- **Niet** `chmod`, `chown`, `unlink`, herlinken of de F35/AF227 Native fase opnieuw uitvoeren om de controle te laten slagen; de herstelankerketen moet behouden blijven.
- Een privaat voor 0.1.234 vastgepinde diagnostische preflight mag geen 0.1.235-release toelaten. Een rechtstreekse update vereist afzonderlijke exacte candidate-wheel- en dependency-custody, zes rollen, herstel-/rollback-, lease-/fencing- en geïnstalleerde/geladen-codebewijzen.

## Acceptatiegrens op 3 december

De fysieke link-classificatie met twee snapshots is **PASS**; beschermde wijzigingen **GEEN**; upgrade **NIET** toegestaan. Een nieuwe, privé uitgewerkte D1-receipt-readonlycontrole heeft **20/20 synthetische tests PASS**, maar is **niet** op de originele service uitgevoerd. First-party verbonden Runner-MCP blijft 0.1.232; 0.1.235 is alleen bron/CI-kandidaat. Niet dezelfde vorige diagnose opnieuw draaien.

Relevante bewijzen: [Runner-MCP #341 oorspronkelijke classificatie](https://github.com/Blacksp1d3r/runner-mcp/issues/341#issuecomment-7365365612), [bestaande D1 Native source map](https://github.com/Blacksp1d3r/runner-mcp/issues/341#issuecomment-7365411958), [nieuwe read-only bronproef en CI-artefact](https://github.com/Blacksp1d3r/runner-mcp/issues/341#issuecomment-7365483200), [AF227 D1-bevestiging](https://github.com/Blacksp1d3r/AIfordable/issues/227#issuecomment-7365366273).


## Derde diagnosefout: ontoegankelijkheidstest vóór de juiste servicegebruiker

De eerste afzonderlijke AF227 D1 Native-receiptproef op 3 december stopte met
`IIT_D1_NATIVE_WRAPPER_REMOTE_EXIT_CODE=2` zonder een `IIT_D1_NATIVE_STOP=`-categorie.
Een onafhankelijke uitsluitend lezende controle op de juiste oorspronkelijke
host, als normale operator UID1000, bevestigde dat de bestaande beschermde
service-home van UID1001 mode **0750** heeft. De normale operator heeft daarom
géén zoektoegang tot de private Python-interpreter van de service.

**Eigen fout in het privé operatorscript:** de shell testte de uitvoerbaarheid
van die owner-private interpreter met `[ -x PRIVATE_INTERPRETER ] || exit 2`
**vóór** het bestaande toegelaten `sudo -H -u SERVICE_OWNER`-commando.
Het resultaat was dus een voorafgaande false refusal, géén AF227 Native
receipt-fout, geen SQL-incident en geen grond voor minder strenge rechten.
Het daadwerkelijke Python Native-diagnoseprogramma is bij die poging niet
bereikt; ook de UID1001-receipts werden niet gelezen.

**Gericht herstel:** verwijder uitsluitend de operator-UID-gebonden
pre-sudo-uitvoerbaarheidstest. Laat het onveranderde, exacte originele
gehashte Python-script onder de **bestaande** sudo-eigenaarsgrens uitvoeren,
zonder toestemming of rechten te veranderen. De bestaande bron-SHA-
controle, bestandsoverdracht met tijdelijke cleanup, juiste host/UID,
Native-authenticiteit, fail-closed readback en **geen updatevrijgave** blijven.
Laat `sudo` nooit omzeilen, schakel de check op Native-receipts nooit uit.

**FIX1-bewijs:** Python-bron identiek SHA256
`3137328e7f9ebef336a8e705eedcbc7df94e1067cc7cb6fcc02ce2f90bb2bbcd`;
nieuwe private ZIP SHA256
`5163439e101f12b5fdcce4121225b1eaad0381d86a8c4ba7bd291e2c545d5505`;
20/20 oorspronkelijke synthetische Native-tests PASS, 11/11 vaste
wrapperregressiechecks PASS, ZIP CRC/manifest PASS. Windows PowerShell 5
parserproef van de exact beoogde verwijdering in geheugen PASS, zonder
bestandswijziging. **De daadwerkelijke nieuwe UID1001-executie is nog niet
bewezen**; alleen nieuwe fysieke, interactieve readback kan die stap bevestigen.
Geen beschermde serverbestanden, API/SQL-services of configuratie zijn
gewijzigd. De oorspronkelijke Normal-herstelhardlink blijft onaangeroerd.

## Vierde diagnosefout: D1 API-serving interpreter is niet de AF227 Native-bron

De interactieve eigenaarspoging met FIX1 bereikte daadwerkelijk UID1001,
maar stopte met `IIT_D1_NATIVE_STOP=MODULENOTFOUNDERROR`. De privé
diagnosecode rapporteerde toen alleen de exceptieklasse, niet de exacte
ontbrekende modulenaam. **Er is dus geen bewijs uit deze uitvoer alleen
welke import mislukte**; verdere broncontrole vernauwde de oorzaak.

De FIX1-diagnose importeerde `aifordable_api.af227_d1_native` vanuit
de vaste Python-omgeving van de oorspronkelijke D1 API-serving-release
`d1d3491368c810cdb676079c1b2bbe17408aa70b`. Een exacte
GitHub-bronvergelijking bevestigde dat `af227_d1_native.py` **niet**
bestaat op die D1-revisie; het oudere `af227_e8_native_files.py` bestaat
daar wel. Dit is dus de verkeerde **importbron voor de afzonderlijke
AF227 Native-operator**, niet bewezen ontbreken van de draaiende API,
Native Normal-fase of database.

De eerste-partij D1 Native-actor bevindt zich afzonderlijk in de bestaande,
eerder door F35 gebruikte private voorbereide bronset van AF227.
De bijbehorende bron is volledig opgenomen in AIfordable
[PR #1074](https://github.com/Blacksp1d3r/AIfordable/pull/1074)
(merge `6cbe826b24c7fcad0222673d2e1efcc0f888d21b`).
De originele F35-code voegt de bestaande Native-prepared root **bewust**
aan zijn individuele Python `sys.path` toe, samen met de gepinde
Runner-MCP/F35-code, zonder de oudere API-serving wheel te vervangen.
Dat werkte al bij het daadwerkelijke F35 N/SQL/ACK-traject; herhaal
**geen** N/ACK/CI-restauratie om een onafhankelijke diagnose te repareren.

**Gerichte FIX2:** behoud de ouderlijke sudo-grens, originele API-
interpreter en alle disk-CAS/receipt-observaties. Verifieer in de eigen
niet-draaiende controle eerst **vijf exacte AF227 #1074-bronbestanden**
op SHA256, UID1001, ongewijzigde stat, niet-schrijfbare groep/anderen
en veilige bronpaden. Voeg alleen in dat tijdelijke Python-proces
de bestaande F35-native-bronlocatie toe vóór een eigen import;
installeer niets, maak geen tweede native engine en pas geen
serviceomgeving aan. Zonder volledige bronmatch: **STOP**, geen fallback.

**FIX2-bewijs:** lokale hermetische tests **30/30 PASS** (oorspronkelijke
20 plus 10 nieuwe bron-/importbeperkingen), SHA/ZIP CRC en manifest
PASS, Windows PowerShell 5-parserproef PASS zonder lokale schrijfacties.
Private Python SHA256
`6033c645152b40379e3c93604c1bad2f8cfc235bae2aa340ff2b686de5cb02fd`;
private FIX2 ZIP SHA256
`49b7617f90e6673f6aba5ffa7bbf5dad57cce094580589fffc81c10bfa72b3cc`.
**Geen fysieke FIX2-Native ontvangstbewijs-readback uitgevoerd** op het
moment van documenteren. F35 authentieke operationele fase/SQL-ACK,
actief API-proces, Runner-MCP zes rollen en upgrade-/hersteltoelating
blijven onderscheiden bewijsketens. Geen API/SQL/Native-bestanden,
diensten of herstelankers gewijzigd.

## Vijfde diagnosefout: rendered systemd-unit ≠ originele AF227-brontemplate

**Werkelijke originele FIX2-poging:** UID1001 Python weigerde met `IIT_D1_NATIVE_STOP=UNITPROFILEREVIEWSTOP`, `UPGRADE_AUTHORIZED=NO`, `PROTECTED_CHANGES=NONE`. De concrete root cause is opnieuw de **eigen inspectiecode**, niet een bewezen defecte native receipt of SQL-relay.

FIX2 valideerde de gerenderde V9 API-user-unit tegen `ORIGINAL_SHA`, maar gaf die vervolgens rechtstreeks als `unit_template` aan `D1NativeFiles.for_original_owner(original_bytes)`. De bestaande AF227 D1-native actor verwacht juist de afzonderlijke oorspronkelijke AF227 **Git-source template** met twee `@@PINNED_API_EXECUTABLE@@`-plaatsaanduidingen, waarna hij zelf immutable Held/Ready/Normal-profielen rendert. F35's succesvolle originale owner-scope gebruikt voor exact die scheiding `_original_profile_template(rendered_unit)` in `f35_d1_original_manual_owner.py`: valideer eerst de actieve originele V9-unit, daarna de **andere** AF227-template (Git blob `64c60a543c073a8168a954041d0e509797a31230`).

Een extra originele UID1000 read-only AST-extractie van de bestaande F35-owner-bron bevestigde één statische bron-template van **1972 bytes**, SHA256 `fe4cb4ed2d5568c731b979a3b138f5fa821a7eb13ae0c70dc02b9db38b9c8d53`, Git blob exact `64c60a...`; geen template-bytes, private hosts of gegevens worden in openbare documentatie gedeeld.

**FIX3:** geen nieuwe renderer en geen F35-effect. De inspectie behoudt de oorspronkelijke owner sudo, API-manager, live originele V9 unit digest, de vijf exact gepinde AF227-staged-bronmodules en Native-custody dubbele readback. Leest daarnaast uit **de reeds bestaande F35-owner-stage** uitsluitend één letterlijke `_ORIGINAL_API_PROFILE_SOURCE` via Python AST, zonder de F35-file te importeren of uit te voeren. Controleert oorspronkelijke F35-source root, UID1001, nlink1, stat-stabiliteit en niet-groepsschrijfbaar, de 1972 bytes en exact SHA256, plus de bestaande AF227 `verify_original_unit_source`, voordat hij de echte `D1NativeFiles.for_original_owner(template)` aanroept. Elke afwijking blijft STOP, geen fallback, geen rechteruiming.

**Bewijs:** FIX3-private Python SHA256 `e68e9e66045b42531213d48bb535ee0d206d5cc9769bc8223639ab9a0f23f951`; ZIP SHA256 `254aedc564aa85610040381341644f3cdcbc459993983d79617fcb6734037b46`; **45/45** offline tests PASS, SHA-manifest/ZIP CRC PASS, echte Windows PowerShell 5.1 AST parser PASS (alleen geheugen). Afzonderlijke hermetische integratie op `aifordable-lab`: **vijf originele SHA-pinned AF227 #1074 Python-modules** + exacte F35 #2608 brontemplate, echte first-party `D1NativeFiles`-constructor en de drie Held/Ready/Normal D1-SHA256/Restart-policyvoorwaarden PASS zonder geïnstalleerde wijzigingen. De zes aangemaakte eigen tijdelijke labbronbestanden zijn veilig geïdentificeerd en verwijderd.

**Nog niet bewezen:** werkelijke fysieke FIX3-readback onder oorspronkelijke UID1001. De originele D1-ontvangstbewijzen, manager/six-role, authentieke F35 issuer/SQL/ACK, lease/fence, terugzetbewijs en release .235 blijven afzonderlijke toelatingsvoorwaarden. Het eerdere vijfde F35 N→SQL→ACK/CI mag niet opnieuw worden uitgevoerd. Geen oorspronkelijke API, SQL, Fabric, systemd, Normal anchor of rechten gewijzigd.

## Einde van de diagnoseketen: FIX3 fysiek PASS op originele UID1001

**3 december 2026, werkelijk uitgevoerd op de originele service-eigenaar:** de operator heeft de bestaande, SHA256-gecontroleerde FIX3 PowerShell/SSH/sudo-route **éénmaal** uitgevoerd. Exacte oorspronkelijke uitkomst: wrapper source PASS, bestaande AF227-stage SHA PASS, historische F35 Git-brontemplate PASS, originele owner + manager stabiel op twee onafhankelijke snapshots PASS, actuele ACTIVE-file en AF227 D1 `normal.anchor` exact dezelfde inode **met verwachte `st_nlink=2`** PASS, bestaande AF227 D1 Native Normal CAS PASS, Held/Ready/Normal-ontvangstbewijsketen PASS, `IIT_D1_NATIVE_PROTECTED_CHANGES=NONE`, `IIT_D1_NATIVE_WRAPPER_REMOTE_EXIT_CODE=0`, `IIT_D1_NATIVE_RESULT=READONLY_NATIVE_CUSTODY_ONLY`, `IIT_D1_NATIVE_UPGRADE_AUTHORIZED=NO`. Origineel bewijs staat in [Runner-MCP #341](https://github.com/Blacksp1d3r/runner-mcp/issues/341#issuecomment-7368898075).

Hiermee zijn de oorspronkelijke **diagnostische** weigeringen van de foutieve SQL/API-verwisseling, generieke nlink1-voorwaarde, premature UID1000-private-interpretercheck, verkeerde D1-importbron én verwarring tussen gerenderde unit en bron-template doelgericht opgelost. **Geen** rechten, originele drop-ins, Normal-herstelhardlinks, processen, Native-receipts, SQL-commando's, F35-fases of CI-lifecycle zijn gewijzigd.

Nieuwe, onafhankelijke **alleen-lezen** UID1000-servicecheck op exact de geregistreerde oorspronkelijke host na de geslaagde FIX3: API8010, SQL8020, MCP8000 en Fabric9020 allemaal HTTP **200** op de lokale healthz, en **geen** overgebleven tijdelijke Native-transfermap. Dit is bereikbaarheid, **geen** release/loaded-wheel/issuer-attestatie.

**Strikte grens:** Dit sluit AF227 D1 **Native DISK/CAS+rolreceipts** af, niet het volledige Fleet Update Plan. De privé-uitvoer zegt expliciet `IMPORTED_WHEEL_RECORD=NOT_IN_SCOPE`, `F35_AUTHENTIC_PHASE_AND_ACK=NOT_IN_SCOPE` en `SIX_ROLE_AND_ROLLBACK=NOT_IN_SCOPE`. De authentieke F35 D1 *historische* N→SQL-terminale requester-ACK en CI-herstel zijn afzonderlijk reeds fysiek voltooid op 2 december via [F35 PR #2608](https://github.com/Blacksp1d3r/Runner-Fabric/pull/2608#issuecomment-7350662897); ze mogen **nooit** wegens deze diagnose opnieuw worden uitgevoerd. Nieuwe Runner-MCP 0.1.235-vrijgave vereist nog originele owner-actieve bron/RECORD, gepinde volledige dependencies, bestaande attended vier rol/rollback of afzonderlijke automatische A6/A7-supervisor, protected peer/lease en acceptatiebewijs. De aangesloten oorspronkelijke MCP blijft op **0.1.232** en `self_update_ready=false`; geen upgrade geautoriseerd.

## Preventieve zesde fout: één rollback-SHA verkeerd overgenomen vóór uitvoering

Bij het voorbereiden van een **nieuwe, afzonderlijke**, uitsluitend lezende originele 0.1.232→0.1.235-vierrollenpreflight zijn de acht historische bron-/override-SHA256 uit de **reeds geaccepteerde oude 0.1.232-operatorprocedure** hergebruikt. Een eerste hermetische test controleerde slechts vorm, aantal, volgorde en interne zelfconsistentie, maar **niet** de volledige 8×64 hex tegen de oorspronkelijke autoritatieve operatorbron.

Een extra originele Windows-check heeft **vóór enige uitvoering op de beschermde UID1001-service** de acht volledige oorspronkelijke waarden rechtstreeks uit het oude script gelezen en de hele geordende lijst vergeleken met de nieuwe bron. Eén (de achtste) bleek verkeerd gekopieerd, hoewel de prefix goed leek. De check stopte dus terecht met `ORIGINAL_PINS_SOURCE_MISMATCH`. Het oorspronkelijke 0.1.232-script was correct; dit was uitsluitend een **eigen voorbereidende transcriptiefout** en geen herstel- of serverdrift. Er werd niet geprobeerd de oude 0.1.232-procedure opnieuw te draaien.

**Gerichte oplossing:** één verkeerde SHA in de private nieuwe preflight vervangen door de exacte oorspronkelijke waarde; vervolgens een permanente Python-regressie toegevoegd die de SHA256 van de volledige geordende oorspronkelijke acht-pinslijst vergelijkt met onafhankelijk op Windows gemeten manifest-SHA256 `405928de89b01c2b3ae414d8026e53604deade02cef296e2acafe5e4d2e3a2d9`. De originele operator-Windows heeft tevens de oude oorspronkelijke 0.1.232 officiële kandidaat-Wheel SHA256 en **150 non-RECORD-members** opnieuw in geheugen bevestigd, zonder bestanden te wijzigen.

**Definitieve release-neutrale vierrollen-baseline (privé):** `IIT_0232_four_role_baseline_readonly_20261203.zip`, SHA256 `8256d89435f2fa44f8b395db46e9aaa35e06b6bfe685f38602c83f02dc4d089d`; Python SHA256 `c008b74efc1392dc75c43bc3baf8c7983a85a6862560b71bc6638b673a9ba4d4`; PowerShell-wrapper SHA256 `580b42c3210db6e1c50a74cff14a26188b40aede78df194420da386ee2651992`. De nieuwe baseline controleert uitsluitend de **huidige** 0.1.232 vier rollen en historische 0.1.200-herstelpreimage, zonder voorgestelde releaseversie, stage of upgrade. Offline tests **60/60 PASS**, ZIP CRC+vijf SHA-manifestentries PASS en exact byte-gehashte wrapper Windows PowerShell5.1 parser PASS zonder bestandsschrijfacties. Het voorafgaande *ontwerp*-archief met SHA256 `ed45fcd38d0d3b334e74f7b83e9f65846f4c3a919f445d65bc0f51743cc61dde` en de daaropvolgende 0.1.235 PIN_VERIFIED tussenvorm met SHA256 `bf4b00ed7a11422e5d1748cf6a127294a173d73ddff8e8cd5d64acd612fbc284` zijn **ONGELDIG VOOR UITVOERING / NIET GEBRUIKEN**; geen ervan werd onder de originele service-eigenaar uitgevoerd. De hoofdbranch is intussen door [Runner-MCP PR #1130](https://github.com/Blacksp1d3r/runner-mcp/pull/1130) naar 0.1.236 verschoven: dit verandert de huidige 0.1.232-baselinecontrole niet, maar vereist een **nieuwe exacte** release- en CI-toelating voordat een kandidaat gekozen wordt.

**Algemene les:** een uit oude beveiligde operatorcode overgenomen SHA-set moet byte-voor-byte tegen de **oorspronkelijke** bron worden geverifieerd; controle van alleen het prefix, formaat of het aantal en tests die uitsluitend de nieuwe kopie vergelijken, geven foutieve zekerheid. Exacte Python-/PowerShell-hashes betekenen niets zolang een foutieve bronconstant zelf niet aan het oorspronkelijke bewijs is gebonden.

**Operationele grens:** bestaande succesvolle AF227 D1 Native Normal en F35 N/SQL/ACK mogen niet worden herhaald; de originele 0.1.235 vierrollenpreflight is met dit preventief herstel **nog niet fysiek uitgevoerd**. Geen systeemdienst, originele release, SQL/API/Fabric, herstelanker, toegang of productiebestand veranderd. Verdere staged wheel-/lease-/rollback- en releasechecks blijven afzonderlijk.

## Zevende diagnose: alle vier actieve Python-procesimages vervangen door unattended-upgrade (3 december)

**Werkelijk originele UID1001-diagnose, door operator uitgevoerd:** de release-neutrale read-only vierrollencontrole bevestigde de originele 0.1.232-/0.1.200-wheel-hashes en **150** geïnstalleerde 0.1.232-wheelleden, maar weigerde bij `ROLE_EXECUTABLE_NOT_0232`. Een afzonderlijke SHA-geverifieerde, uitsluitend lezende Python-/procfs-controle, uitgevoerd door dezelfde originele operator, gaf `IIT_0232_EXEC_SNAPSHOTS=PASS_TWO_IDENTICAL` en voor **ieder van de vier** systemd-managed Runner-MCP-rollen `RUNNING_IMAGE_DELETED`; exitcode **0** betekent **diagnostisch geslaagd**, niet release-toelating. `UPGRADE_AUTHORIZED=NO`, `PROTECTED_CHANGES=NONE`, tijdelijke transportcleanup PASS. Het Python-/procfs-script classificeert de suffix ` (deleted)` op `/proc/PID/exe` zonder een vervangende inode-match te claimen.

**Oorspronkelijke hostoorzaak nu met echte tijdsbron verklaard:** afzonderlijk, uitsluitend lezend op de juiste `github-runner` onder normale operator UID1000: **alle vier oorspronkelijke .232-processen startten op 2026-12-02 tussen 18:20:32–18:20:33 +01:00**. `/var/log/apt/history.log` toont op **2026-12-03 06:52:44 +01:00** een werkelijke `Commandline: /usr/bin/unattended-upgrade`, met Ubuntu Python 3.12 en venv-/libpython-pakketten **3.12.3-1ubuntu0.17 → 3.12.3-1ubuntu0.18**; dpkg meldt `python3.12` upgrade om **06:52:52** en `python3.12-minimal` om **06:52:54**. Het unattended-upgrades-log bevestigt automatische start **06:52:30** en succesvolle installatie **06:54:47**. Dit is een **automatische OS-pakketupgrade**, geen handmatige Runner-MCP-installatie of bewijs van een dienst-herstart. Een proces kan een verwijderde oude ELF blijven uitvoeren terwijl de inmiddels geïnstalleerde Python-interpreter nieuw is. Het exacte oude-versus-nieuwe ELF-hashbewijs is niet verkregen; root-cause causality is sterk ondersteund door precies vier verwezen procesbeelden plus apt-transactie/tijden, zonder PID-/pad-/secretpublicatie.

**Oorspronkelijke continuïteit na de update:** onafhankelijke lokale `/healthz` op **MCP8000, API8010, SQL8020 en Fabric9020** telkens HTTP **200**. First-party verbonden `runtime_status` meldt serving+installed **0.1.232**, `self_update_ready=false`, active source/artifact provenance **onbewezen**; runtime Doctor blijft terecht `source_baseline_drift` en `active_revision_unavailable` FAIL. Het succes van HTTP is **geen** identieke interpreter/geladen wheel-attestatie.

**Preventie/herstel (zonder nieuwe infrastructuur):**
- **Niet** `systemctl restart`, Python opnieuw installeren, APT uitschakelen, oude interpreter terugkopiëren of `ROLE_EXECUTABLE_NOT_0232` negeren. Een ` (deleted)` procfs-exe is een belangrijke oude procesgeneratiegrens, geen vrijstelling van attestatie.
- Vóór één bestaande operatorgestuurde overgang: de actuele disk-interpreter met exacte `.232` release/wheel/RECORD en de bewaarde `.200` rollback bewijzen; vier actuele systemd-rollen/PID/startticks, beschermde API/SQL/Fabric/Agent Bus peer-generaties, pending SQL/lease/fence en reeds bestaande F35 Native/CAS/ACK onderscheiden, net als de beoogde nieuwe exact gehashte release en ongewijzigde dependencies. Bij ontbrekend bewijs STOP.
- **Hergebruik** bestaande attended vierrollen-rollout en terugzetroute met actuele post-activatie vierrollen-/HTTP-/originele requester-ACK. Automatische A6/A7-supervisor, separate volume/rollback/ACK blijft apart en is nu niet klaar. Geen nieuwe daemon, updater of controleketen.
- De normale Ubuntu-beveiligingsupdates niet globaal afzetten om deze fout te maskeren. Plan veilige procesvernieuwing en geladen-versie-attestatie na een OS-interpreterwissel, via de bestaande Fleet Update Plane, zonder SQL/Fabric-peers te verstoren.
- **Niet** de eerder geslaagde F35 N→SQL→ACK of AF227 D1 Native Normal opnieuw uitvoeren; een diagnostische exitcode 0 verleent op zichzelf geen updatebevoegdheid.

Nieuwe bewijzen: [Runner-MCP #341 owner executable diagnose](https://github.com/Blacksp1d3r/runner-mcp/issues/341#issuecomment-7383228456) en de daaropvolgende originele operatoruitvoer van 3 december 2026. Geen installatie, unitwijziging, serviceherstart of nieuwe release tijdens dit onderzoek.
