# IIT #431 — Windows-volumeletter, Hyper-V SCSI-slot en rollback-fouten (2026-12-02)

## Afbakening en incidenten

In de eerste **beperkte** SSD-naar-virtuele-schijf-proef voor één AIfordable-bron werden vier fouten zichtbaar. De oorspronkelijke Windows-systeemschijf, bestaande fysieke data, de VM-systeemschijf en het reeds aanwezige virtuele dvd-station moesten gedurende alle pogingen intact blijven. De hier genoemde locatiegegevens zijn synthetisch; echte hardware-identificaties, volumeguids, gebruikers, paden en credentials horen niet in een publieke bronrepository.

Deze geschiedenis staat los van de eerdere [Git-bundle-herstelvalkuil](IIT_GIT_BUNDLE_VERIFY_NOT_RESTORE_20261202.md). Een geslaagde bron- of CI-test bewijst geen fysieke diskmutatie en een herstelactie is pas afgerond na onafhankelijke actuele uitlezing.

## 1. Volume-GUID is niet voor iedere Hyper-V-aanmaakfunctie bruikbaar

**Symptoom.** `New-VHD` op een Windows Extended-Length Volume GUID-pad gaf fout `0x8007007B` (ongeldige bestand-/padnaam); een geprefixt pad werd niet als het beoogde Hyper-V-bestandspad geaccepteerd. Er bleef hoogstens een lege doelmap van de gedeeltelijke voorbereiding achter. **Geen VHDX** was aangemaakt.

**Oorzaak.** Een bestaande GUID-gebonden NTFS-map die via .NET leesbaar was, werd ten onrechte als rechtstreeks geldige bestandsnaam voor `New-VHD` aangenomen.

**Correctie.** Controleer de oorspronkelijke fysieke volume-identiteit via de onafhankelijke GUID-binding, maar geef de Hyper-V-cmdlet een **normaal stationsletterpad** dat vooraf exact aan diezelfde fysieke disk en partitie is gekoppeld. Schrijf niet in een map met onverwachte inhoud of een eerder VHDX-bestand. Bevestig `Get-VHD`-metadata, de nieuwe bestandsgrootte en herstel van de oorspronkelijke diskstatus.

## 2. Windows kent zelf al een stationsletter toe

**Symptoom.** Een volgende poging probeerde expliciet een tweede letter toe te voegen en kreeg `Cannot assign multiple drive letters to a partition`. De gebruiker zag de bestaande volumeweergave ook meerdere keren in Verkenner; dat bewijst op zichzelf **niet** dat er twee fysieke disks zijn.

**Oorzaak.** Windows had de doelpartitie tijdens de overgang naar online-status zelf van een beschikbare letter voorzien. Het script had die automatische keuze niet meegenomen en probeerde onterecht een eigen letter toe te voegen.

**Correctie.** Hergebruik **uitsluitend de bestaande, exact aan de fysieke doelpartitie bewezen** stationsletter. Geen systeemwijd `automount`-/SAN-beleid wijzigen en geen andere letter ontnemen. Als er geen of meerdere onverklaarbare bindings zijn: HOLD vóór de VHDX-schrijfactie. In PowerShell kan een partitie zonder letter als het NUL-teken worden gerepresenteerd; een test op lege string alleen volstaat dan niet.

## 3. SCSI-slotinventaris moet alle apparaattypen omvatten

**Symptoom.** Een Hyper-V-hot-attach op SCSI-controller 0, locatie 1 faalde met `no available locations were found on the disk controller`.

**Oorzaak.** Het script had alleen `Get-VMHardDiskDrive` gebruikt om een vrije positie te bepalen. Een bestaand `Get-VMDvdDrive`-apparaat bezette dezelfde positie; de virtuele cd/dvd-drive mocht niet verwijderd of verplaatst worden.

**Correctie.** Lees **alle** apparaten die de gedeelde SCSI-ruimte bezetten. Laat OS-disk 0:0 en dvd-drive 0:1 intact en gebruik uitsluitend een aangetoonde vrije positie (in deze testcase: 0:2). Bevestig na de mutatie zowel de Hyper-V-configuratie als de nieuwe unieke Linux-schijfidentiteit, capaciteit en HCTL vóór formatteren.

## 4. Foutafhandeling mag niet op `.Count` van een scalar vertrouwen

**Symptoom.** Na de mislukte attach faalde een cleanup-assertie onder PowerShell StrictMode met `The property 'Count' cannot be found on this object`. De fysieke SSD bleef hierdoor tijdelijk online, terwijl het script geen schijf gekoppeld had.

**Oorzaak.** Nul resultaatobjecten waren niet expliciet als array gematerialiseerd. De herstelroutine bereikte hierdoor haar oorspronkelijke offline-bevestiging niet.

**Correctie.** Materialiseer nul/één/meer-resultaatverzamelingen expliciet, bijv. `@(Get-VMHardDiskDrive ... | Where-Object {...})`, en test zowel nul als één resultaat onder StrictMode. Maak een afzonderlijke, minimaal begrensde herstelactie die **eerst** bewijst dat **geen VM** het nieuwe VHDX-bestand gebruikt. Pas dan mag alleen de originele fysieke doeldisk opnieuw offline. Als een guest de VHDX nog gebruikt, liever bewust online laten dan guest-I/O onderbreken. Herhaal nooit blind het mislukte attach-script.

## Bewijsgrenzen en preventieve contracten

- **Fysiek herstelbewijs:** een afzonderlijke operator-uitgevoerde herstelactie bracht de doel-SSD offline/read-write terug, terwijl de VM-schijf en dvd-station onveranderd bleven. Een onafhankelijke host-readback bevestigde de toestand.
- **Geslaagde nieuwe poging:** met de juiste bestaande Windows-letter en vrije SCSI-slot heeft de latere VHDX-attach werkelijk gewerkt. Linux herkende precies één nieuwe lege 16 GiB-schijf naast de originele systeemschijf, die pas na aanvullende unieke apparaat- en handtekeningcontrole werd ingericht.
- **Echte functionele acceptatie:** de afzonderlijke SSD-spiegel gebruikte de **bestaande** Runner-Fabric-mirrormotor voor uitsluitend AIfordable. Werkelijke Git-fsck, volledige bundle-clone/restore met exacte refs en foutinjectie met last-good-behoud plus retry slaagden. Een bundle op dezelfde fysieke SSD is géén onafhankelijke I4-back-up.
- **Nog niet bewezen:** na configuratie van een optionele UUID-gebonden Linux-mount is er **geen** echte fysieke Windows/Hyper-V/Linux-herstart uitgevoerd. Dat blijft een afzonderlijke gecontroleerde acceptatie, zonder lopende andere VM's te onderbreken.
- **Algemene regel:** verifieer vooraf exact host, bootdisk, doelschijf, volumes, privileges, bindings, Hyper-V/guest apparaten, software-revisie en rollback; wijzig alleen de expliciet afgebakende scope. Werk niet via de stopgezette F34-activatie of een nieuwe scheduler/controller.

Operationele checkpoints en terminalbewijzen: [Runner-MCP IIT #431](https://github.com/Blacksp1d3r/runner-mcp/issues/431). Het Failure Museum is preventieve bronkennis, **geen** nieuwe uitvoeringsmachtiging.
