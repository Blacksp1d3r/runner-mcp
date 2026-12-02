<!-- KOP | Eigenaar: Blacksp1d3r | Project: Runner-MCP | Programma: kop-gebruiksaanwijzing | Aangemaakt in versie: 0.1.232 | Datum: 2026-12-02 | Doel: Gebruik van de gedeelde broncode-KOP zonder extra software toelichten -->
# KOP voor nieuwe eigen broncode

KOP gebruikt uitsluitend de Python-standaardbibliotheek en Git. Het programma start **geen dienst** en installeert niets. De officiële bron staat in Runner-MCP; GitHub en Forgejo gebruiken dezelfde regels. `PROJECT_IDENTITY` in de repositoryroot is verplicht en moet het bestaande schema van [#1111](https://github.com/Blacksp1d3r/runner-mcp/pull/1111) volgen.

## Een nieuw broncodebestand voorzien van de KOP

Voer onderstaande opdrachten uit **in de root van de doelrepository**, op de eigen ontwikkelwerkplek, voordat je een commit maakt:

```sh
git add -- pad/nieuw.py
python3 pad/naar/runner-mcp/tools/kop/kop.py add pad/nieuw.py --doel "Specifiek doel van het bestand" --versie "PROJECTVERSIE"
git add -- pad/nieuw.py
python3 pad/naar/runner-mcp/tools/kop/kop.py check
```

Gebruik voor `--versie` de **werkelijke introductieversie** van het project, geen letterlijk `PROJECTVERSIE` en geen verzonnen waarde. De AI/auteur geeft altijd zelf het doel op. `add` schrijft alleen de header in een **nieuw staged bestand dat byte-identiek aan de index** is; de tool staged en commit niets. Het tweede `git add` is dus noodzakelijk. Bestaande bestanden blijven ongemoeid.

## Alleen-lezen controles

```sh
python3 pad/naar/runner-mcp/tools/kop/kop.py identify .
python3 pad/naar/runner-mcp/tools/kop/kop.py check
# Na het ophalen van de hoofdbranch, geschikt voor CI en PR-diffs:
python3 pad/naar/runner-mcp/tools/kop/kop.py check --base origin/main
```

`check` wijzigt niets en controleert alleen nieuwe, toegelaten broncodebestanden. Het keurt ontbrekende/ongeldige headers, afwijkende eigenaar/projectnaam, lege en binaire bronbestanden af. De bestaande Git-hook blijft **adviserend** tot een afzonderlijk gekwalificeerde CI-integratie. Er is **geen** automatische CI-commit of serverwijziging.

## Harde grenzen

Alleen nieuwe `.py`, `.js`, `.jsx`, `.ts`, `.tsx`, `.sh`, `.bash`, `.ps1`, `.css`, `.scss`, `.c`, `.h`, `.cpp`, `.hpp` bestanden komen voor toevoeging in aanmerking. Geen PDF, Office, Markdown, YAML, JSON, CSV, database, externe bibliotheek, vendor-/gegenereerde code, symlink of eerder bestaand bronbestand. Een onzekere headerpositie (bijvoorbeeld compiler-, encoding-, shebang- of SPDX-richtlijnen) wordt geweigerd in plaats van code te herschrijven.

Zonder een geldige, project-eigen `PROJECT_IDENTITY` in de Git-root volgt een duidelijke weigering. De marker dient voor *identificatie*, niet voor hostautorisatie of beveiligingsbewijs. Gebruik de bestaande AIfordable-infrastructuurregistratie voor machine- en runtimeautoriteit.
