# IIT #431 — Git bundle verify is geen herstelbewijs (2026-12-02)

## Context en symptoom

Bij de geïsoleerde eerste AIfordable-bronproef werd het bestaande Runner-Fabric
Git-spiegelmechanisme hergebruikt. Een volledige Git-spiegel en een bundel konden
in een private tijdelijke testomgeving worden teruggelezen en hersteld.
Afzonderlijke foutinjectie op een **synthetische, niet-productie-Git-repository**
liet een valkuil zien: een bundel die na het maken halverwege was afgekapt,
werd door `git bundle verify` nog als geldig aangemerkt, hoewel de daaropvolgende
`git clone --mirror` terecht mislukte.

Dit is een **reproduceerbare testbevinding**, geen bekende mislukte productieback-up
of beweerde corruptie van AIfordable of I4. Geen actieve service, vaste
backup, geselecteerde SSD of klantbestand werd aangepast.

## Oorzaak en begrenzing

`git bundle verify` alleen garandeert in dit geteste geval niet dat de
volledige pack-inhoud herstelbaar is. Succes van dat commando is daarom
geen zelfstandig bewijs van volledig herstel. Hetzelfde geldt voor het
enkel bestaan, de grootte of een transportreceipt van een bundel.

De bestaande `ManagedGitMirrorSyncBackend` gebruikt reeds een echte Git-clone,
`git fsck --full` en een controle van de standaardbranch; kopieer geen tweede
mirror-engine. Bronintegratie loopt via de huidige IIT #431-contracten en
de bestaande Runner-Fabric-schema-parser, niet via de stopgezette
F34-opslagactivatie.

## Uitgevoerde positieve en negatieve tests

- Echte private AIfordable-repository in een tijdelijke owner-private
  omgeving gespiegeld en gebundeld; volledige `--mirror`-restore,
  `git fsck --full` en **alle exacte referenties** vergeleken: PASS.
  Er is geen privé-referentie, toegangstoken of inhoud in dit openbare
  dossier gepubliceerd.
- Synthetische bundel gemaakt en halverwege afgekapt: alleen
  `git bundle verify` gaf ten onrechte een positief oordeel voor
  *die specifieke corrupte fixture*; de daadwerkelijke clone weigerde
  het beschadigde bestand: PASS voor foutdetectie.
- De intacte synthetische bundel werd hersteld: Git-objectcontrole en
  exacte referentiegelijkheid: PASS.
- De bestaande Fabric-spiegelbackend synchroniseerde één echte
  AIfordable-bron, behield de laatst geldige spiegel bij een
  gesimuleerde mislukte fetch tegen een ontbrekende lokale testremote,
  ruimde de tijdelijke stage op en kon opnieuw synchroniseren: PASS.

## Voortaan vereist herstelcontract

1. Ontvang of bewaar de bundel uitsluitend in een reeds gekwalificeerde
   owner-private opslagnamespace; laat eerdere goede kopieën ongemoeid.
2. Voer een **daadwerkelijke herstelclone** uit naar een andere,
   nieuwe en geïsoleerde tijdelijke locatie; behandel een mislukte
   restore altijd als HOLD.
3. Controleer `git fsck --full --no-reflogs` op de herstelde repository.
4. Vergelijk de volledig gesorteerde `refname/objectid`-inventaris met
   het vastgelegde oorspronkelijke spiegelbewijs; accepteer geen
   ontbrekende, gewijzigde of onverwachte referenties.
5. Pas na volledige onafhankelijke lees-/herstelcontrole kan een
   artifact als logisch herstelbaar worden aangemerkt. Dit bewijst
   **niet** automatisch een tweede fysieke foutdomein, afgescheiden
   backup-media, productie-installatie of vrijgegeven retentie.
6. Als een stap faalt: behoud de laatst bewezen goede spiegel en
   oorspronkelijke backup, meld HOLD en voer geen automatische
   overschrijving of live-reconcile uit.

## Reikwijdte en eigenaarschap

Runner-MCP/IIT #431 bezit de eerste éénbron-AIfordable-proef en opslagvoorbereiding;
de centrale infrastructuurregistratie blijft bij AIfordable #428.
Runner-Fabric I4 behoudt zijn eigen back-up- en herstelbeleid. F34 is
stopgezet als IIT-opslagtraject. **Historische vaststelling op het moment van deze bronproef:** de SSD was toen
nog niet gekwalificeerd en de bronproeven verleenden op zichzelf geen
montage-, schrijf-, installatie- of activatiebevoegdheid.

**Latere afzonderlijke fysieke acceptatie (2–3 december 2026):** na eigen
hardware-/gastidentiteit-, scope- en herstelcontroles is één nieuwe begrensde
AIfordable-only SSD-spiegel daadwerkelijk gesynchroniseerd en vanuit een bundle
op een afzonderlijke tijdelijke locatie hersteld; alle Git-referenties en de
integriteit kwamen overeen. Een geïnjecteerde synchronisatiefout behield de
laatst geldige spiegel en een gewone retry slaagde. De oorspronkelijke les
blijft gelden: `git bundle verify` alleen is geen herstelacceptatie.
De lokale Git-bundle is evenmin een fysiek onafhankelijke I4-back-up.
Herstartbestendigheid van host en gast is apart en nog **NIET GETEST**.
Zie ook [het operationele bewijs in IIT #431](https://github.com/Blacksp1d3r/runner-mcp/issues/431#issuecomment-7359299280).

Zie [IIT #431](https://github.com/Blacksp1d3r/runner-mcp/issues/431)
en de bronkwalificatie in [PR #1120](https://github.com/Blacksp1d3r/runner-mcp/pull/1120).
