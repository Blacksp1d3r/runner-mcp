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


## Aanvullende faalmodus — `.conf`-substrings verkeerd geteld als twee bestaande drop-ins

- **Historische actor blijft correct begrensd:** de daadwerkelijk uitgevoerde vierrollenreleasewissel uit november (#669) was specifiek voor toenmalige lege oorspronkelijke drop-in-mappen. Hij creëerde zijn ene eigen `.conf` per rol en verwijderde bij rollback dat eigen bestand én de daarvoor aangemaakte map. De gecertificeerde historische procedure mag niet letterlijk op een andere generatie met reeds bestaande drops worden uitgevoerd.
- **Diagnostische interpretatiefout (6 december 2026):** een eerdere vierrollen-readback rapporteerde twee `DROPIN_COUNT` per rol met `DropInPaths.count(".conf")`. Dit telt occurrences van `.conf` in de managertekst; het kwalificeert **geen exact aantal bestanden**. V3 verwachtte daardoor onterecht twee gesplitste drop-in-padentries en stopte vóór file-verificatie met `ORIGINAL_DROPIN_COUNT_CHANGED`. Er is **geen** bewijs dat oorspronkelijk acht bestanden bestonden of dat er daarna iets is verwijderd.
- **Bevoegde oorspronkelijke oplossing en V4-acceptatie:** een gerichte UID1001 controle van exact de vier oorspronkelijke Runner-MCP-rollen vond tweemaal **één** systemd-geregistreerd én identiek één werkelijk bestand per rol, zonder symlink en met `NeedDaemonReload=no`. Daarop controleerde SHA-pinned V4 onder dezelfde UID1001 elke originele drop-infile met no-follow, eigenaar/links/mode, dubbele stat-race-check, SHA256, exacte prioriteit en effectieve `ExecStart`. Het resultaat was tweemaal identiek `MCP341_OWNER4_V4_FOUR_ROLE_SINGLE_DROPIN_PREIMAGES=PASS_STABLE`. Werkelijk vastgelegde vier SHA256's (rollenvolgorde) zijn `387f4b60c5c94ab4fc556271428cfc9c14042198fef5e84b662add44e6bb3732`, `0e58ab7044d346193bb59959bf991ccaf1c487c6c5c7138fc485ffc59b08abde`, `d693020ad8262fe09c4e520c6b7feb8429efca95a8a5ea9b83ffe7032f5c800e`, `89494dc0d6edec5dd12acb2e5164b77b30760c53dddc645def1d8f01f9665e78`. Bron V4 SHA256 `31e533b1873725187eb1c6e951e75a1211d0c14dfa54a6d589394b42379c1d66`; oorspronkelijke V3 intact gebleven. Geen bestaande services, bestanden of chronologie gemuteerd.
- **Veilige latere activeringsroute:** hergebruik de bestaande originele vierrollen-user-systemd-actuator, geserialiseerde serviceacties en begrensde PID-/readiness-verificatie. Zijn huidige oorspronkelijke rollbackpreimage omvat **vier éénlaagse bestanden**, geen acht. Eén toekomstig daadwerkelijk door F30/F35/Black/A7 en de echte UID1001-owner geautoriseerd hoger-prioritaire tweede selector mag alleen naast elke huidige file worden aangemaakt. Rollback moet uitsluitend de eigen gecreëerde tweede `.conf` verwijderen en de bestaande 4 bestanden plus hun directories byte-identiek behouden. **Nooit `parent.rmdir()` op een oorspronkelijke map of de letterlijke historische `.88→.196` apply/rollback aanroepen**. Twee afzonderlijke Fabric-rollen blijven buiten scope.
- **Bewijsgrens:** de oorspronkelijke fysieke V4-fileintegriteit is PASS. Echte vijf private ownermanagercallbacks, current JIT global claim/effect fencing, native F35-SQL-resultaat en duurzame requester-ACK, Black A6 en A7 autonome offline rollback/`COMMITTED` zijn nog niet bewezen. `UPDATE_AUTHORIZED=FALSE`, actieve `.232` ongemoeid, `.241` en `.242` PR-only.
- **Bron:** [oorspronkelijke historische #669-actuator](https://github.com/Blacksp1d3r/runner-mcp/issues/669#issuecomment-7096103679), [#341 oorspronkelijke ownerreadback en V4](https://github.com/Blacksp1d3r/runner-mcp/issues/341), [F30 #924](https://github.com/Blacksp1d3r/Runner-Fabric/issues/924).


## Acceptatiebewijs en resterende grens

- **PASS:** zes originele systemd-rollen geladen/actief/enabled, crontab stabiel vóór/na, exacte scheiding van zes geplande opdrachten, 15/15 parserfixtures, geen wijziging in proces-, cron-, SQL- of updatebeveiliging.
- **NIET BEWEZEN:** exacte echte functie van vier opdrachtregels, mogelijke indirecte effecten of processgebonden claimuitsluiting; onafhankelijke huidige A7-hersteltoelating; operationeel gekoppelde vijf update-ownercallbacks en F35 SQL-resultaat/ACK.
- **UPDATE_AUTHORIZED=FALSE.** Een volledig nieuwe software-update blijft een afzonderlijke F30/F35/A7-geautoriseerde handeling.

**Bronnen:** [#866 historische systemd-overgang](https://github.com/Blacksp1d3r/runner-mcp/issues/866), [#341 oorspronkelijke operationele controle](https://github.com/Blacksp1d3r/runner-mcp/issues/341#issuecomment-7458869720), [F30 #924 actuele toelating](https://github.com/Blacksp1d3r/Runner-Fabric/issues/924), [goedgekeurd updatebeleid](https://github.com/Blacksp1d3r/Runner-Fabric/blob/main/roadmap/FLEET_UPDATE_PLANE_BUILD_VS_BORROW.md).
