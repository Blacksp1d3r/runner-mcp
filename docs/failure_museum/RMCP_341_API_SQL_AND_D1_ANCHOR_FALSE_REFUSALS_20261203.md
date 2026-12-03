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
