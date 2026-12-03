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
