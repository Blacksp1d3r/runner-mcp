# Runner-MCP #866/#341 — cronregeltelling verward met zes oude rolprocessen

- **Registratiedatum:** 6 december 2026.
- **Type:** diagnostische interpretatiefout en te beperkt classificatiepatroon, **geen aangetoonde productstoring**.
- **Eigenaars:** Runner-MCP #341 (native zesrollen/installer), Runner-Fabric F30 #924 (updatecampagne), F35 #1400 (claim-/effectuitsluiting) en A7 #943 (offline rollback).
- **Productiehandelingen:** geen cronwijziging, geen systemd-herstart, geen installaties, geen SQL-actie en geen nieuwe scheduler.

## Vastgestelde feiten

1. De oorspronkelijke #866-migratie bracht op 22 november **zes echte applicatierollen** onder afzonderlijke user-systemd-services. De bevoegde eigenaar bevestigde deze later opnieuw als alle zes `active`, `enabled`, en stabiel vóór/na een alleen-lezende controle. Eerder bewezen functionaliteit mag niet opnieuw worden gemigreerd.
2. Een brede eerste telling zag **zeven niet-becommentarieerde crontabregels** en zes mogelijke schrijvers. Een cron-omgevingregel zoals `MAILTO` is echter **geen geplande opdracht**. De originele eigenaar bevestigde vervolgens precies **zes werkelijke geplande opdrachten**, zonder de canonieke markerparen voor het oude Runner-MCP-rollencronblok of het afzonderlijke bestaande CI-runnercronblok.
3. De eerste beperkende tijdparser accepteerde alleen vijf tijdvelden met cijfers/asterisken en classificeerde daarom vier regels als `OPAQUE_NONSTANDARD_SCHEDULE`. Een gerichte V2-parser, synthetisch **15/15 PASS** en daarna echt onder dezelfde bevoegde eigenaar uitgevoerd, toonde **vier `@reboot`-opdrachten en twee normale periodieke opdrachten**. `@reboot` betekent niet dat de opdracht iedere minuut opnieuw loopt; langlevende nakomelingen zijn evenmin uitgesloten.
4. Binnen die zes opdrachten waren vier opdrachtfuncties onbekend, één slechts lexicaal MCP-gerelateerd en één slechts lexicaal back-up/spiegelgerelateerd. Dit bewijst **noch** zes gelijktijdige applicatierollen **noch** dat ze allemaal onschuldig zijn. Onbekende shellwrappers en indirecte native effecten vereisen eigen actorbinding vóór een beschermde update.
5. Vier geïnstalleerde user-timerunitbestanden en één timer in het actuele timers-overzicht mogen niet als identieke inventaris worden gelezen. Er werd geen als Runner-MCP-software-installatie herkenbare timer geattesteerd. Bovendien bepaalt de reeds aanvaarde F30-roadmap uit 22 november expliciet: automatische *detectie*, maar **geen periodieke software-installatie zonder gerichte operatoropdracht**.

## Oorzaak en aangepaste werkwijze

**Oorzaak:** regels tellen zonder `MAILTO`/omgevingregels apart te behandelen; vijfveldenparser zonder `@reboot`; brede sleutelwoorden zoals `runner`/ `MCP` onterecht behandelen als proces-/schrijfbevoegdheid; historische cronactivering verwarren met de actuele systemd-rolbeheerder.

**Correctie:** exact één bevoegde, uitsluitend lezende opdracht inspecteert de bestaande oorspronkelijke crontab inclusief volledige byte-identieke voor-/na-readback en de zes user-systemd-servicegeneraties. De gerichte parser onderscheidt kalender- en `@reboot`-opdrachten en rapporteert alleen veilige functiegroepen, niet de eigenlijke commando's, argumenten of credentials. Originele private data blijven buiten de publieke repository. Geen productwijziging of autonome cronreparatie.

**Voorkoming:**
- Nooit een gemarkeerd oud Runner-MCP-rolcronblok veronderstellen enkel door aantallen, en nooit cronjobs met `grep` verwijderen.
- De onafhankelijke F35-writerclosure moet **werkelijke effectgrenzen** bevatten; alleen conflictsituaties met een beschermde resource vergen uitsluiting.
- Reeds bewezen zesrollen-systemd moet worden hergebruikt. Een oude A7-zes-cron-herstelproef bewijst **geen** actuele zes-systemd-rollen-rollback.
- Een offline-herstelwatchdogtimer is niet hetzelfde als een periodieke software-updater. Geen nieuwe scheduler maken.
- Bij softwareovergang ook de oude self-updatebronregistratie als historisch behandelen: een oud commitlabel en een oudere broncheckout mogen niet als huidige versie- of herstelautoriteit worden gebruikt.


## Aanvullende faalmodus — één historische drop-in verward met twee actuele lagen

- De werkelijk uitgevoerde vierrollenreleasewissel uit november (#669) was **specifiek voor de toenmalige preimage**: vier originele servicefragmenten, geen bestaande drop-in-mappen vóór de wissel, één door die procedure gegenereerde `.conf` per rol tijdens de wissel en uitsluitend die eigen bestanden verwijderen bij rollback.
- Op 6 december heeft de oorspronkelijke beheerder een **nieuwe, afzonderlijke vierrollen-readback** uitgevoerd: oorspronkelijke fragment-SHA256 4/4 exact gelijk aan de historische bron, huidige effectieve releaseslot voor 4/4 gelijk, maar nu **twee reeds bestaande drop-inbestanden per rol**. De inspectie is vóór/na stabiel en alleen-lezen. Daarom zou hergebruik van de **letterlijke historische** apply/rollback-opdracht fail-closed stoppen; blind verruimen van de historische directory-opschoning zou gevaarlijk zijn omdat het niet-eigen configuratielagen zou verwijderen.
- **Veilige oplossingsrichting:** hergebruik precies dezelfde originele vierrollen-user-systemd-actuator, geserialiseerde serviceacties en begrensde PID-/readiness-verificatie. Kwalificeer op de oorspronkelijke owner onder dezelfde actuele epoch de **acht huidige drop-inpreimages** met hash/UID/nlink/no-follow, hun rangorde, het actuele effectieve ExecStart, de alleen later te creëren unieke hoger-prioritaire kandidaatselector en de exacte omkeerbare verwijdering van uitsluitend deze kandidaat. De acht bestaande bestanden blijven byte-exact aanwezig; twee andere Fabric-rollen worden niet gewijzigd. Geen algemene herinstaller, updater, timer of servicearchitectuur.
- **Controle:** originele readback `EXACT_FOUR_ROLE_PREIMAGES=PASS_STABLE`; alleen-lezen private laaginspectievoorbereiding met vijf synthetische parsergevallen PASS en fout-UID-weigering PASS. Een echte toekomstige private launcher met vijf geauthenticeerde #341-ownercallbacks, F35 native JIT-writerfence, A6 Black en A7 offline rollback/`COMMITTED` moet afzonderlijk zijn bewezen. **Geen productie-update uitgevoerd.**
- **Bron:** [oorspronkelijke owner-readback en bestaande actuatorgrens](https://github.com/Blacksp1d3r/runner-mcp/issues/341#issuecomment-7459552551).


## Acceptatiebewijs en resterende grens

- **PASS:** zes originele systemd-rollen geladen/actief/enabled, crontab stabiel vóór/na, exacte scheiding van zes geplande opdrachten, 15/15 parserfixtures, geen wijziging in proces-, cron-, SQL- of updatebeveiliging.
- **NIET BEWEZEN:** exacte echte functie van vier opdrachtregels, mogelijke indirecte effecten of processgebonden claimuitsluiting; onafhankelijke huidige A7-hersteltoelating; operationeel gekoppelde vijf update-ownercallbacks en F35 SQL-resultaat/ACK.
- **UPDATE_AUTHORIZED=FALSE.** Een volledig nieuwe software-update blijft een afzonderlijke F30/F35/A7-geautoriseerde handeling.

**Bronnen:** [#866 historische systemd-overgang](https://github.com/Blacksp1d3r/runner-mcp/issues/866), [#341 oorspronkelijke operationele controle](https://github.com/Blacksp1d3r/runner-mcp/issues/341#issuecomment-7458869720), [F30 #924 actuele toelating](https://github.com/Blacksp1d3r/Runner-Fabric/issues/924), [goedgekeurd updatebeleid](https://github.com/Blacksp1d3r/Runner-Fabric/blob/main/roadmap/FLEET_UPDATE_PLANE_BUILD_VS_BORROW.md).
