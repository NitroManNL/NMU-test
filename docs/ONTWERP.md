# NMU – uitgangspunten voor product en website

Bijgewerkt op 23 december 2026. De openbare versie is een gratis oefenomgeving. Gebruik alleen fictieve gegevens.

## De kern
De Nederlandse maakindustrie binnen handbereik. Een inkoper kan met een omschrijving of een tekening beginnen, passende fabrikanten uitnodigen en één opdracht volgen tot de levering. Een fabrikant beschrijft wat hij in Nederland maakt, bepaalt waarop hij offreert en plant het werk zelf in.

## Toets voor elke wijziging

1. Beperk het aantal klikken. Laat een gekozen bewerking, revisie of hoeveelheid meereizen naar de aanvraag.
2. Vraag alleen wat nodig is voor de volgende stap. Een tekening is optioneel. Voor de eerste selectie volstaan een omschrijving of bestand en het aantal. Zonder techniek kan de gebruiker wel een concept maken.
3. Gebruik de bestaande schermen. Toon per rol de relevante aanvragen, offertes en orders. Behoud secundaire details achter een uitklapbare toelichting.
4. Houd teksten kort en concreet. Illustreer verschillen met dezelfde specificaties, aantallen en kostenbasis. Beloof geen besparing, opdracht of leverdatum.
5. Laat gebruikers het proces zelf doorlopen. Ondersteuning is voor technische problemen. Geen kennismakingsgesprek of bemiddeling per aanvraag.
6. Geen kosten zonder resultaat. Aanvragen, aansluiten en offreren blijven in het beoogde model gratis. De pilot factureert nooit.
7. Elke functie moet aantoonbaar helpen om een opdracht te plaatsen, te winnen of uit te voeren. Voeg geen apart product toe als een bestaand scherm volstaat.

## Keuzes in de openbare pilot

- Vier bewerkingen in Nederlands en Engels. CNC-frezen, CNC-draaien, lasersnijden en plaatbewerking.
- Een leverancier vergelijken is een reden om de gewone aanvraag te starten. Geen aparte prijsfunctie, prijsveld voor de huidige leverancier of extra menu.
- NMU Flex is een leveringskeuze. De uitleg en de bestaande directe links blijven beschikbaar.
- Mijn NMU gebruikt openbare voorbeeldrecords. Herhalen gebruikt uitsluitend de identificatie van een fictief onderdeel. Een echte order moet opnieuw worden bevestigd. Een eerdere prijs geldt nooit automatisch.
- De vaste voorbeelden staan los van een eigen oefenproject. Berichten in dat project blijven in het tabblad. Aanvraag en profiel zijn te downloaden als tekst. Bijlagen blijven op het apparaat.
- De rekenhulp voor fabrikanten toont een mogelijke vergoeding op het totaal na korting, exclusief btw. De getoonde bedragen zijn fictief. Een echte tariefkeuze en incasso zijn niet actief.
- Zie `assets/flow.js` en voer `node tests/pilot.cjs` uit bij wijzigingen. GitHub Pages gebruikt de bestanden in de hoofdmap van main. Houd de ingesloten voorbeeldonderdelen in index.html gelijk aan de gegevens in mijn-nmu.html. Verouderde generators mogen de openbare bestanden niet overschrijven.

## Controle van de pilot op 22 december 2026

- De startpagina combineert aanvraag, onderdeel en bewerkingskeuze. Uitleg en het rekenvoorbeeld staan onder ‘Hoe het werkt’. De route voor fabrikanten toont de profielstappen.
- De gekozen bewerking moet overeenkomen op de startpagina, in het formulier en bij de controle. Controleer dit ook na een wijziging in het formulier en na het wissen van een concept.
- Test beide knoppen die vanaf NMU Flex naar de aanvraag leiden. De gekozen bewerking en de planning NMU Flex moeten allebei meekomen. Test ook het bewaren, dubbel invoeren en verwijderen van een vrije productieweek.
- Bij ‘Nu niet’ worden de Flex-velden van het bedrijfsprofiel uitgesloten van het concept. Wijzig de capaciteit terug naar ‘Ja’ om de invoer in hetzelfde formulier weer te zien.
- Controleer de Nederlandse en Engelse weergave van de voorbeeldoffertes, het dashboard en de veelgestelde vragen. Gebruik voor de geautomatiseerde controles `node tests/pilot.cjs`.

## Voor echte transacties

- Koppel de bestaande platformcode pas na controle van authenticatie, rechten per organisatie, database en toegangscontrole op alle bestanden en berichten. Haal echte profielen en orders nooit op uit openbare HTML. Een verborgen knop is geen toegangscontrole.
- Bouw beveiligde opslag, neutrale bestandsnamen, controle van documentinhoud en metadata, inzage per geselecteerde fabrikant en een controleerbare vertrouwelijkheidsstap. De lokale tekstcontrole is een waarschuwing en kan fouten maken.
- Leg offerteversie, geldigheid, beide bevestigingen en vrijgave van identiteit op de server vast. Bevestig herhaalorders opnieuw. Voorkom dubbel verwerken bij herhaald klikken of netwerkproblemen.
- Beslis over tarieven, uitzonderingen en annulering voor activering. Test fabrikantkosten en toon het netto bedrag vóór het indienen. Leg tarieven per order vast. Automatische facturen en creditnota’s moeten herhaalbaar zijn zonder dubbele kosten.
- Toets voorwaarden, privacy, betalingsafspraken en de eerste echte klantreis. Meet hoeveel aanvragen uitmonden in bruikbare offertes en bevestigde orders.
- Later beoordelen op basis van vraag uit de pilot: automatisch tekeningen uitlezen, stuklijsten en verdere analyses.

## Presentatie van de pilot · versie 16
- Start met het lagerhuis. ‘Wie kan dit maken?’ toont voor 100 stuks drie fictieve offertes met transport, exclusief btw. Bij 600 stuks past alleen fabrikant C. Alleen de vaste voorbeeldseries hebben prijzen. Een ander aantal toont de capaciteit per fabrikant.
- ‘Gebruik dit voorbeeld’ neemt het gekozen onderdeel en aantal mee naar het formulier. ‘Vergelijk offertes’ opent de bijbehorende voorbeeldserie. Ook het rekenvoorbeeld bij ‘Hoe het werkt’ volgt de bewerking.
- Laat een fabrikant de aanvraag voor 120 flensbussen openen. Mijn NMU werkt met een vaste peildatum, zodat de voorbeelden reproduceerbaar blijven.
- Controleer bij wijzigingen ook op een echte telefoon de 3D-weergave en het toetsenbord bij invoer van aantallen. De pilot gebruikt fictieve gegevens. Echte verzending, accounts en actuele beschikbaarheid vallen buiten deze versie.

## Vormgeving · versie 17
- Eén gedeelde stijl in platform.css. Staalblauw voor het werkvlak, wit voor invoervelden en vergelijkingen, marineblauw voor de afsluiting en elektrisch blauw voor de primaire actie.
- Het technische raster en de schaduw staan los van de 3D-renderer. Mijn NMU gebruikt de bestaande lijntekening van het lagerhuis. Op smalle schermen blijft alleen het raster achter de welkomsttekst staan.
- Controleer bij wijzigingen rond 1100 px de Nederlandse en Engelse bewerkingsnamen, de compacte weergave op 390 px en de instelling voor minder beweging. Vernieuw bij CSS-wijzigingen de versiesleutel in alle tien HTML-bestanden.

## Navigatie en koppen · versie 18
- Manrope 700 uit identiteit voor navigatie en koppen. Gebruik de bestaande letterbestanden en licenties. Voeg geen externe fontserver toe.
- De vaste kop heeft een linkergroep met lijniconen en een rechtergroep met taal, account en de actie voor de betreffende route. De iconen zijn decoratief. De linktekst en aria-current bepalen de toegankelijke naam en de huidige pagina.
- Bij 1010 px en smaller opent de menuknop de lijst. Controleer toetsenbordfocus, Escape en het sluiten na een keuze. Test bij 801, 1011 en 1101 px ook de Engelse versie.
- Het getoonde voorbeeld en de expliciete keuze voor de aanvraag zijn aparte toestanden. Een vinkje of blauwe rand verschijnt alleen na een keuze. De vier bewerkingen blijven direct toegankelijk.

## Technische controle · versie 19
- De keuzeknoppen gebruiken mini0.webp tot en met mini3.webp (224 pixels breed, samen 28.222 bytes). De originele voorbeelden (samen 496.514 bytes) en tekeningen worden pas geladen wanneer ze in beeld komen. Controleer bij nieuwe voorbeelden ook de miniaturen en beide modelweergaven.
- Behoud de volledige materiaalaanduiding in de voorbeelden, de offertevergelijking en het aanvraagformulier. De selectie uit de gidsen wordt verwerkt zodra het document klaar is.
- Voer vanuit de hoofdmap zowel `node tests/pilot.cjs` als `node tests/models.cjs` uit. De tweede test gebruikt een gesimuleerde grafische context voor de laadvolgorde, snelle modelwissels, herladen na een fout en de terugval zonder WebGL. Test de grafische weergave en aanraakbediening ook op een echt toestel.

## Versie 20 • 23 december 2026

De kern is een productieopdracht met één projectnummer. Laat eerst zien waarom een fabrikant past. Prijs is één van de gegevens bij het voorstel. De fabrikant beoordeelt de maakbaarheid, levert en factureert zelf. Geen belofte van een directe offerte, beschikbare machine of vaste leverdatum.

### Demonstratie zonder persoonsgegevens

1. Typ ‘50 rvs-beugels’ op de homepage. Start de aanvraag en neem het voorstel over. Eenvoudige herkenningsregels suggereren aantal, bewerking en materiaal. Controleer de specificaties. Een tekening is optioneel.
2. Bekijk de machinegrenzen en kies een ontvanger. Geen passend profiel? Verander de specificaties of bewaar een concept. Bij meerdere ontvangers speelt de eerste de reactie in de oefening.
3. Volg het project in Mijn NMU. Wissel van rol, accepteer zo nodig de gesimuleerde geheimhouding en stel een vraag. Geef als inkoper antwoord. Een gewijzigde revisie maakt een eerder voorstel ongeldig.
4. Doe als fabrikant een voorstel met bedrag en datum. Kies als inkoper het voorstel. Laat de fabrikant apart bevestigen. Test ook afwijzen en intrekken vóór bevestiging.
5. Start productie, meld verzending en bevestig als inkoper de ontvangst. Maak een herhaalserie met een nieuw aantal en een nieuwe datum. Verwijder daarna het oefenproject.

De oefening gebruikt sessionStorage voor maximaal twaalf projecten. Er worden geen bijlagen in het project opgeslagen. Het wisselen van rol is een simulatie op hetzelfde apparaat. De bestaande bibliotheek en historie bevatten losse fictieve voorbeelden.

### De eerste tien gebruikstests

Vraag vijf inkopers zonder hulp de 50 beugels aan te vragen. Vraag vijf fabrikanten of zij de 120 flensbussen zouden aannemen en op basis waarvan. Noteer zonder namen het eerste struikelpunt, de tijd tot de juiste actie en of men weet wie aan zet is. Streef per groep naar minstens vier van de vijf zonder uitleg. Stuur bij als iemand de simulatie aanziet voor een echte bestelling.

### Werving na activering van de registratie

- Inkopers via LinkedIn — “Je vaste leverancier zit vol. Laat dezelfde serie opnieuw beoordelen met de juiste revisie en een nieuwe leverdatum.” Link naar [Kleine series](../kleine-series.html).
- Fabrikanten — “Volgende week ruimte op de draaibank? Bekijk of 120 flensbussen passen bij je machine en planning.” Link naar [Opdrachtgevers vinden](../opdrachtgevers-vinden.html).
- Zoekverkeer — begin met “rvs beugels laten kanten” en [Plaatbewerking](../plaatbewerking.html). Test vervolgens “aluminium lagerhuis frezen”, “messing flensbus draaien” en “rvs plaat lasersnijden” op de eigen techniekpagina's. Publiceer alleen aantoonbare praktijkresultaten met toestemming.

Meet per bron afzonderlijk de interesse en de voltooide profielen. Tel per project één gekwalificeerde aanvraag met een passende ontvanger, daarna een ontvangen voorstel en pas na twee akkoorden een order. Rapporteer intrekkingen en herhaalorders apart. Sluit oefenverkeer en fictieve scores uit. Deze site stuurt geen meetgegevens door.

### Vrijgave

De registratie, rechten en orderverwerking staan op de aparte ontwikkeltak platform-pilot. Zie platform/V20.md. Test toegang met twee onafhankelijke bedrijven vóór gebruik van echte bestanden. Houd de pilot gratis. Beslis pas na de proef over betaler, grondslag, annulering en vergoeding bij herhaling. Geen automatische incasso.

## Versie 21 • 23 december 2026

- De hoofdpagina houdt één primaire actie. Toon de maatvoering van het actieve voorbeeld bij het 3D-model op brede schermen. Op smallere schermen blijft de tekening beschikbaar. De afmetingen beschrijven het voorbeeld en zijn geen afgeleide maat van de ingevoerde aanvraag.
- Gebruik Manrope voor koppen, Inter voor de invoer en lopende tekst en NMU Mono voor maatvoering en projectgegevens. De laatste is een lokale websubset van IBM Plex Mono. De lettertypen en licenties staan in identiteit. Laad geen extern lettertypescript.
- Het technische overzicht bij de aanvraag leest de huidige formulierwaarden. Een lege waarde blijft leeg. Op mobiel staan de vier belangrijkste gegevens bij elkaar. De voorgestelde materiaalnaam volgt de taal van de interface. Vrije gebruikersinvoer wordt niet automatisch vertaald.
- Mijn NMU groepeert de stappen van een oefenproject in aanvraag, voorstel, productie en levering. De status en de primaire knop tonen de volgende handeling. De miniaturen zijn voorbeelden per bewerking, geen weergave van een upload. De oefenomgeving, gegevensopslag en servergrens van versie 20 blijven gelijk.
- Controleer bij wijzigingen op een smal en breed scherm de vier voorbeeldonderdelen, wisselen van taal, foutmeldingen, fabrikantenkaart, suggesties, selectie, bevestiging en herhaalserie. Draai daarnaast node tests/pilot.cjs, node tests/models.cjs en node tests/project.cjs.

## Versie 22 • 23 december 2026

### Proef in vijf minuten

1. Typ “250 aluminium flensbussen” en controleer de suggestie. Een expliciete proceskeuze heeft voorrang. De herkenning gebruikt lokale taalregels en genereert geen CAD-bestand. De voorbeeldmaten zijn geen ingevulde productspecificaties.
2. Vergroot het model. Sleep horizontaal of verticaal, zoom in en kies een maat om de voorbeeldtekening te openen. De WebGL-weergave toont een materiaalindruk. Bij ontbrekende WebGL-ondersteuning blijft een vaste voorbeeldafbeelding beschikbaar.
3. Start de aanvraag, neem het voorstel over en controleer de bewerking. Alleen ingevulde criteria worden getoetst aan fictieve machineprofielen. De fabrikant beoordeelt uiteindelijke haalbaarheid, materiaalkwaliteit en levering.
4. Open een voorbeeldofferte en kies Vraag over voorstel. Wissel van rol in Mijn NMU en geef antwoord. Controleer het bedrag, bevestig als beide partijen en volg productie en levering. Bekijk het tijdstip van iedere stap. Een nieuwe revisie vervangt eerdere voorstellen. Bijlagen worden niet opgeslagen.
5. Kies als fabrikant NMU Flex. Bewaar uren, open Eigen capaciteitsplanning en wissel van week of bewerking. De tabel toont drie weken binnen een periode van acht weken. Alleen de oefening in dit tabblad gebruikt de planning. Het dashboard toont aparte voorbeeldresultaten over dertig dagen.

### Grenzen

Er is geen serververbinding toegevoegd. De pilot verstuurt geen aanvragen, gegevens of bestanden en sluit geen overeenkomsten. Rollen in hetzelfde tabblad zijn een demonstratie van de workflow. Gebruik alleen fictieve gegevens. Echte accounts, toegangscontrole, registratie van pilotinteresse en orderverwerking vereisen de afzonderlijke serveromgeving en de controles uit versie 20.

## Versie 23 • werving vóór aanvragen

De openbare website is een demo. De primaire route is [Aansluiten als fabrikant](https://nitromannl.github.io/NMU-test/?v=23#deelnemen). Deelnemers kunnen een hoofdbewerking en beschikbaarheid kiezen en een demoprofiel uitwerken. De route [Interesse als opdrachtgever](https://nitromannl.github.io/NMU-test/?v=23#interesse) leidt naar een oefenaanvraag. [Platform ontdekken](https://nitromannl.github.io/NMU-test/?v=23#demo) opent de interactieve ervaring uit versie 22.

### Controle voor een demonstratie

1. Kies als fabrikant CNC-draaien en Nu ruimte. Bewaar het oefenprofiel en controleer de voorselectie.
2. Kies als inkoper Lasersnijden en simuleer interesse. Bekijk een voorbeeld in de demo.
3. Bezoek in hetzelfde tabblad [het beheervoorbeeld](https://nitromannl.github.io/NMU-test/mijn-nmu.html?beheer#beheer). Controleer de bovenste tabel. Ze bevat maximaal één lokale keuze per rol. Een nieuwe keuze vervangt de vorige. De overige cijfers zijn losse fictieve oefendata.
4. Via de oorspronkelijke aanmeldknoppen kun je een keuze wissen. Er vindt geen verzending plaats. Sluit het tabblad na de demonstratie.

### Vrijgave

Alle vier de bewerkingen zijn gesloten voor echte aanvragen. De demo kan geen registraties of bestellingen accepteren. Een lokaal profiel geldt nooit als lead. Het eigen beheer met echte gegevens en vrijgave per bewerking staat in de apart bewaarde serverwijzigingen. Publiceer nooit persoonsgegevens of geheime instellingen via GitHub Pages.

Configureer de afzonderlijke registratie pas na verificatie van de beveiligde dienst. De schakelaar voor die registratie staat in assets/pilot.js. Werk de scriptversie op beide HTML-pagina's en de test voor gesloten registratie dan mee bij. Voor echte inkoopaanvragen is een afzonderlijke vrijgave op de server nodig. De richtlijn van twintig bedrijven is een zakelijk doel. Drie actieve, geverifieerde fabrikanten per vrijgegeven bewerking en toelating van de inkoper zijn technische voorwaarden.
