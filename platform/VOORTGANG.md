# NMU · voortgang en overdracht

**18 december 2026 · pilot 004.** De technische versie staat op platform-pilot. De [publieke website](https://nitromannl.github.io/NMU-test/) op main toont een statische oefenversie met uitsluitend fictieve gegevens. De database-applicatie draait via Python en kan niet op GitHub Pages worden uitgevoerd.

## Rondgang op de publieke website · 18 december 2026

- De route voor [fabrikanten](https://nitromannl.github.io/NMU-test/#fabrikanten) legt uit hoe inkopers een bedrijf vinden. [Over NMU](https://nitromannl.github.io/NMU-test/#over) licht de selectie toe. De vragen over uitbesteden behandelen ook beginnen zonder tekening.
- [NMU Flex voor opdrachtgevers](https://nitromannl.github.io/NMU-test/#flex) laat per bewerking de drie en vier weken en de voorbeeldbedragen uit dezelfde offertes zien. [Fabrikanten](https://nitromannl.github.io/NMU-test/#flex-fabrikant) kunnen hun eigen vrije uren en korting verkennen. Beide weergaven staan op één pagina. Het rekenvoorbeeld voor het aanbieden van capaciteit blijft los van de vaste voorbeeldoffertes.
- Vanuit het onderdeel op de homepage, NMU Flex en de vier bewerkingsgidsen opent de vergelijking bij de gekozen techniek. De offertes gebruiken vaste aantallen. Op kleine schermen zijn de details per offerte uit te klappen. Het fictieve plaatwerkprofiel L is afgestemd op de beugel van 4 mm uit de voorbeelden. De selectie in het aanvraagformulier legt nu ook uit welke invoer geen match geeft. Maten die niet kunnen worden gelezen leveren geen schijnbaar geschikte bedrijven op.
- Alle acht onderwerppagina’s hebben een teruglink. Het dashboard op mobiel toont alle menuopties via één knop. De hoofdactie van de openbare oefenomgeving past bij de gekozen rol. De publieke momentopname van Mijn NMU is opnieuw opgebouwd met de fictieve gegevens van `sample.py`.
- De 33 Python-tests zijn geslaagd. JavaScript en lokale verwijzingen van de tien gegenereerde pagina’s zijn gecontroleerd. De WebKit-rondgang omvatte Nederlands en Engels, breedtes van 320 tot 1380 pixels, de drie voorbeeldrollen, routes vanaf de bewerkingsgidsen, de Flex-keuzes en invoer met ongeldige maten. Er is geen fysieke iPhone getest.
- Volgende stap voor de website is een korte gebruikstest. Laat een inkoper zelf ontdekken hoe het verschil in levertijd de keuze tussen offertes beïnvloedt. Laat een fabrikant op een telefoon een vrije productieweek kiezen. De technische proef met Docker en PostgreSQL blijft apart open.

## Interactieve homepage en formulieren · 18 december 2026

- De lichtere homepage laat bezoekers vier onderdelen kiezen, de lijntekening met het eindproduct vergelijken en het model in 3D bekijken. De vier SVG’s in `assets/drawing0.svg` tot en met `assets/drawing3.svg` zijn illustraties op basis van de voorbeeldmodellen. Ze zijn uitsluitend bedoeld voor de website. Controleer bij vervanging van een model ook de uitlijning met de afbeelding en de lijntekening.
- Bij een ander aantal stuks verandert de selectie van fictieve fabrikanten. De openbare pilot kan de gegevens van een voorbeeld overnemen in een bewerkbare aanvraag. De bezoeker kan ook direct beginnen met een eigen omschrijving, zonder tekening.
- Opdrachtgevers zien tijdens het invullen hoeveel voorbeeldprofielen passen. Fabrikanten zien na hun keuze van een bewerking een voorbeeldaanvraag. Op smalle schermen staat die informatie in het formulier. De taalwisselaar vertaalt voorbeeldgegevens en laat eigen omschrijvingen intact.
- De 31 geautomatiseerde tests slagen. In WebKit zijn de mobiele en brede weergave, de taalwissel, het onderdeel in 3D, de schuifregelaars en beide routes tot de controlestap bekeken. De publieke versie blijft een simulatie zonder verzending.
- Volgende stap voor de website is een korte gebruikstest met opdrachtgevers en fabrikanten. Laat ze zonder uitleg een aanvraag zonder tekening starten of een passende voorbeeldaanvraag vinden. Controleer de overdracht van de voorbeeldkeuzes naar de besloten app apart bij de koppeling. De PostgreSQL-proef blijft open.

## Nederlands en Engels · 16 december 2026

De openbare pilot heeft een taalwisselaar op alle tien pagina’s. De knop toont de taal waarnaar je kunt wisselen. Alleen de taalkeuze wordt lokaal onthouden. De beelden zijn taalonafhankelijk. Bijschriften, knoppen, 3D-bediening, formulieren, voorbeeldgegevens en conceptdownloads zijn vertaald. Eigen invoer blijft staan. De besloten app en serverberichten vallen buiten deze publieke versie.

Onderhoud de Engelse teksten in `assets/language.js` bij elke tekstwijziging. De Nederlandse labels en formulierwaarden blijven de basis van de matching. Controleer nieuwe voorbeeldgegevens, samengestelde teksten en de drie rollen in Mijn NMU in beide talen. De vormgeving staat in `assets/language.css`. De generator neemt beide bestanden mee.

## Knoppen voor deelname · 16 december 2026

De homepage gebruikt ‘Vind een fabrikant’ en ‘Word fabrikant bij NMU’. De navigatie, het formulier en de gidsen gebruiken ‘Aanvraag starten’. De routes en de verwerking van gegevens blijven gelijk.

## Kortere route naar deelname · 16 december 2026

De homepage biedt direct een aanvraag en een fabrikantenprofiel. De oude links naar opdrachtgevers en fabrikanten openen nu de juiste drie stappen onder ‘Zo werkt NMU’. De voorbeelden openen op verzoek. De pilotinformatie en veelgestelde vragen staan bij Over NMU. De aanvraag werkt met een omschrijving of tekening. NMU Flex behoudt de weekkeuze en berekening. Er zijn geen wijzigingen in opslag, registratie of koppelingen. Publiceer voor deze wijziging alleen de gegenereerde index.html en assets/nmu.css. De bestaande momentopname van Mijn NMU blijft staan.

## Vernieuwde website en Mijn NMU · 16 december 2026

- De homepage laat bezoekers vier onderdelen draaien en inzoomen. De modellen laden pas na een klik. Het AI-beeld van de vier bewerkingen is illustratief en toont geen aangesloten bedrijven.
- Bij de voorbeeldmatching veranderen de fictieve resultaten met de bewerking en de seriegrootte. De route voor fabrikanten legt uit hoe ze nieuwe inkopers kunnen bereiken. NMU Flex laat acht productieweken en een rekenvoorbeeld zien.
- Mijn NMU toont de verdeling van de inkoop, prestaties van fabrikanten, opdrachtstatussen en de offertevergelijking. De openbare versie blijft een simulatie. De besloten pilot gebruikt de bestaande opslag.
- De generator, FastAPI en Docker gebruiken de map `assets`. Zie BEHEER.md voor de publicatiestappen. De 30 Python-tests slagen. WebKit is gecontroleerd op mobiel, tablet en desktop. Docker en externe koppelingen blijven apart te verifiëren.
- Controleer voor commerciële ingebruikname of de voorbeeldbeelden vervangen kunnen worden door eigen werkplaatsfoto’s met toestemming. Verifieer de daadwerkelijke registratie en verzending in de besloten omgeving.

## Projectoverdracht · 16 december 2026

[CLAUDE.md](../CLAUDE.md) bundelt de productkeuzes, de rol van beide branches, de belangrijkste bestanden en de lokale testinstructies. De applicatie en de publieke website zijn bij deze overdracht ongewijzigd.

- Alle 29 tests zijn opnieuw geslaagd op Python 3.12 met SQLite in een aparte kopie van [de bronversie](https://github.com/NitroManNL/NMU-test/tree/21a0d0823c04b77336d49463bd745eeb7f843854). Ook `node --check app.js` en `python build_pages.py` zijn geslaagd.
- De tien gegenereerde pagina’s zijn vergeleken met [de gepubliceerde versie](https://github.com/NitroManNL/NMU-test/tree/f796edc86af278bf3c3598632f6f5fe56aa72a64). Alleen de gegenereerde voorbeeldgegevens in mijn-nmu.html weken af. De oorspronkelijke openbare bestanden blijven behouden.
- Volgende stap blijft de tijdelijke PostgreSQL-proef met Docker op een geschikte testhost. De huidige omgeving heeft geen Docker.

## Nieuwe homepagekop · 16 december 2026

**De Nederlandse maakindustrie binnen handbereik.** De introductie legt uit dat je met of zonder tekening kunt beginnen en dat NMU passende fabrikanten zoekt. Ook de beschrijving voor zoekmachines en de deeltekst zijn bijgewerkt. De drie websitetests zijn geslaagd. In WebKit is de kop op 17 schermbreedtes van 320 tot 1440 pixels gecontroleerd. De aanvraagknop opent het formulier zonder verplichte bijlage.

## Website en klantteksten · 16 december 2026

- De homepage verwijst rechtstreeks naar [voorbeeldoffertes](https://nitromannl.github.io/NMU-test/#mijn-nmu). Deze voorbeelden staan los van een zelfgemaakte aanvraag. De vier pilotbewerkingen zijn CNC-frezen, CNC-draaien, lasersnijden en plaatbewerking.
- Opdrachtgevers vergelijken de totaalprijs en leverdatum. Fabrikanten zien hoe ze via één profiel ook bij nieuwe inkopers in beeld kunnen komen. Een passend profiel garandeert geen uitnodiging. Deelname aan de pilot is voor beide partijen gratis. Bij NMU Flex kiest de fabrikant zelf of er korting geldt.
- In de openbare formulieren blijft de invoer in het tabblad. Het tekstbestand bevat de bestandsnamen van bijlagen. [Mijn NMU](https://nitromannl.github.io/NMU-test/mijn-nmu.html) gebruikt fictieve gegevens. Vanuit het voorbeeldformulier kun je doorklikken naar de website om zelf een concept te maken. Automatisch uitlezen van tekeningen en voorstellen van een stuklijst blijven toekomstplannen.
- Bijgewerkt in de bronpagina, de acht onderwerppagina’s en het dashboard. De besloten server kiest via gemarkeerde tekstblokken de uitleg over opslag en accountacties. Bij wijzigingen aan deze blokken ook server.py en test_website.py controleren. Bouw de openbare bestanden met `python build_pages.py` vanuit platform.
- Controle met `python -m unittest -v` geeft 29 geslaagde tests, inclusief drie controles op publiek en besloten gebruik. JavaScript en links gecontroleerd. De openbare routes, voorbeeldselectie, beide formulieren tot de downloadstap en rollen in Mijn NMU zijn met WebKit getest op 360 en 1440 pixels. Er zijn geen echte aanvragen verstuurd. De volgende technische stap blijft de proef met Docker en PostgreSQL.
- Vorige versies van de [broncode](https://github.com/NitroManNL/NMU-test/tree/fcd5b32b2d3609a2a3755702265663d06080be42) en de [publieke website](https://github.com/NitroManNL/NMU-test/tree/ae68de97bfe238852ab537ad25c0514773eed949).

## Actueel · pilot 004 · 16 december 2026

**Hervatten bij de Docker- en PostgreSQL-proef** met `python staging.py` op een geschikte testhost. De huidige werkruimte bevat geen Docker, PostgreSQL of psycopg. Er is geen externe omgeving uitgerold. Lees eerst de [beheerinstructies](BEHEER.md) voor de sleutelbestanden en de overgang van een bestaande pilotdatabase.

- Mijn acties toont alleen werk binnen het eigen bedrijf. Prioriteit op datum, filters op zoekterm, rol en uiterlijk morgen. Dashboard toont de inkoopwaarde per techniek. De statische versie toont de rollen en voorbeelden, zonder serveracties of toegang tot accountgegevens.
- Concepten kunnen tot verzending worden aangepast. De server herberekent de kandidaten. Oude tabbladen krijgen bij een gelijktijdige wijziging een conflict. Behouden bestanden tellen mee voor de totale limiet van 20 MB. Toegang tot een verlopen aanvraag vervalt voor de fabrikant ook tussen onderhoudsrondes.
- Tweestapsverificatie met eenmalige herstelcodes, tijdvenster van tien minuten voor een nieuwe app en een nieuw sessietoken na beveiligingswijzigingen. Verificatiesleutels en tijdelijke koppelingen worden versleuteld. Bij de eerste omzetting vervallen bestaande sessies en tijdelijke links.
- Dagelijkse versleutelde SQLite-archieven met controle van inhoud en integriteit. Aparte mailverwerking met begrensde herhalingen. Beide functies vereisen configuratie en staan standaard uit. Platformbeheer rapporteert de status op de besloten server.
- Controle met Python 3.12 en SQLite, 26 geslaagde tests. De mailtests gebruiken een nagebootste SMTP-verbinding. Getest met beschadigde bestanden, onjuiste sleutels, herstel naar een aparte map, gelijktijdige gunningen en accountwijzigingen. WebKit op 360 en 1440 pixels voor het openbare dashboard en 360 en 1280 voor de besloten applicatie. Controle van zoeken, concept bewerken, aanvraag verzenden, koppelen van de verificatie-app en weergave van acht herstelcodes. Geen onafhankelijke beveiligingsaudit.
- Terugkijken kan via de [vorige technische versie](https://github.com/NitroManNL/NMU-test/tree/50f9afc94f2c7d09f4fe75ef5e2ddc6a2fef61ad/platform) en de [vorige publieke versie](https://github.com/NitroManNL/NMU-test/tree/410f79c443bf88eab423a0ea1c67b617fbff0a5c). Open een omgezette database nooit met de oude code.

## Herstelproef · 16 december 2026

SQLite-herstel naar een nieuwe map toegevoegd aan backup.py. Beide tests in test_backup.py geslaagd met fictieve gegevens, inclusief vergelijking van gebruikers, orders, bestanden, offertes, capaciteit en aanvragen. Overschrijven en een ongeldig archief zijn geweigerd. Oude sessies en de bestaande verzendwachtrij zijn uitgeschakeld in de herstelkopie. Zie BEHEER.md. Nog open zijn versleutelde opslag, periodieke back-ups en de aparte PostgreSQL-proef op een Docker-host. Publieke site ongewijzigd.

## Eerdere stand · 16 december 2026 · ontwikkeling hervat

De openbare Pilot 003 is ongewijzigd. Op platform-pilot staat nu staging.py voor een tijdelijke, afzonderlijke PostgreSQL-proef. Zie [beheerinstructies](BEHEER.md). Geen nieuwe hosting of externe gegevensverwerking geactiveerd.

- Lokaal zijn 13 tests geslaagd, inclusief twee controles van de configuratie en foutafhandeling. De gelijktijdige gunningen voor dezelfde acht Flex-uren leverden precies één opdracht op. De tweede gunning werd geweigerd. Gecontroleerd met SQLite.
- Een aparte HTTP-proef met een lege SQLite-database controleerde de app-pagina, de sessiecontrole en het blokkeren van een POST zonder geldige origin.
- Eerstvolgende stap is de echte containerproef met `python staging.py` op een Docker-host. Docker, PostgreSQL en psycopg ontbreken in deze werkruimte. De Docker-build, PostgreSQL-schema’s, netwerkisolatie en opruiming zijn dus nog niet in uitvoering geverifieerd. Leg de resultaten vast vóór inzet buiten een lokale testhost.

## Eerder hervatpunt · 16 december 2026

Pilot 003 is opgeslagen. De ontwikkeling werd hier tijdelijk gepauzeerd. De openbare oefensite blijft bereikbaar.

- [Vaste versie van de openbare website](https://github.com/NitroManNL/NMU-test/tree/410f79c443bf88eab423a0ea1c67b617fbff0a5c) · main · tien gepubliceerde HTML-bestanden gecontroleerd.
- [Vaste versie van de technische pilot](https://github.com/NitroManNL/NMU-test/tree/d3ebdae924c1c8a05a351eb78f3ed1a6879c1de5/platform) · platform-pilot · tien bron- en testbestanden en drie documenten gecontroleerd vóór deze logaanvulling.
- Alle 23 bestanden kwamen overeen met de lokale versies. Tien integratietests geslaagd. In de lokale browserproef werkten inloggen, aanvraag opslaan en uitnodigen op desktop en mobiel. De navigatie en fictieve beheerweergave zijn ook op de openbare site gecontroleerd.
- Houd de pilot kosteloos en zelfstandig. De inkoper beslist over het delen van tekeningen en de gunning. Beheer is gericht op technische hulp en uitzonderingen.
- Begin bij hervatting met de wijzigingen sinds bovenstaande versies en de lijst onder Eerstvolgende stappen. Eerste technische doel is een afgeschermde testomgeving met fictieve gegevens. Echte klantgegevens, externe mail en KVK-verificatie zijn nog niet in gebruik.

## Werkwijze voor vervolgwerk

Lees eerst dit bestand, README.md en BEHEER.md. Controleer daarna de actuele branch en de wijzigingen sinds dit log. Werk na iedere inhoudelijke wijziging dit bestand bij met datum, gewijzigde onderdelen, bewijs van tests en eerstvolgende stap. Noteer afhankelijkheden en open beslissingen. Zet hier geen persoonsgegevens, tokens of sleutels. Publiceer nooit testaccounts of een ontwikkelomgeving met echte bedrijfsgegevens.

## Productbeslissingen

- De pilot is kosteloos. Toon geen platformtarieven. Bewaar bedragen voor maakwerk per offerte in eurocenten en geef de korting in basispunten door.
- Eén bedrijf kan inkopen en produceren. Geen kennismakingsgesprek, kaart of openbaar bedrijvenregister. Alleen technische ondersteuning.
- Vier bewerkingen vanaf dag één. CNC-frezen, CNC-draaien, lasersnijden en plaatbewerking.
- Maximaal vijf uitnodigingen per aanvraag. Koppeling op alle onderdelen, materiaal, afmetingen, serie en optioneel certificaat. Een leverancier moet alle regels kunnen uitvoeren. De score sorteert geschikte kandidaten met een vaste loting per aanvraag bij gelijke scores.
- Een fabrikant plant per machine maximaal twaalf weken in één reeks. Bij gunning reserveert NMU de opgegeven uren en houdt de rest beschikbaar. De leverancier bevestigt zelf de haalbaarheid. Geen automatische berekening van bewerkingstijd. De tijdelijke optie uit het losse rekenvoorbeeld is nog geen echte reservering.
- Anonieme weergave tot gunning. Vrije tekst en bestandsinhoud kunnen identificerende gegevens bevatten. Automatische anonimisering ontbreekt.
- De werkende lokale versie gebruikt Python, FastAPI en SQLite met eigen accounts. PostgreSQL is voorbereid. De eerder genoemde Next.js en Supabase Auth zijn niet geïmplementeerd.

## Status per onderdeel

| Onderdeel | Wat werkt lokaal | Open werk |
| --- | --- | --- |
| Toegang | Registratie, activatie, wachtwoordherstel, sessie, TOTP, eenmalige herstelcodes, teamuitnodiging, blokkeren | Eigendomsoverdracht, eigen account verwijderen, herauthenticatie en beveiligingsreview |
| Bedrijf | Profiel, certificaten, pauzeren, medewerkers, naamcontrole met gesimuleerde KVK-API | Echt KVK-contract, bevoegdheidscontrole, verificatie van certificaten, Nederlandse productie en afhandeling van dubbele registraties |
| Machines | Toevoegen en archiveren, materiaallijst, aantal, bereik, direct bewerken en eisen per techniek | Machine-import, materiaalafhankelijke grenzen en controle van beschikbare uren |
| Aanvraag | Meerdere regels, revisie, bestanden, concept bewerken, matching, hercontrole voor verzending, gerichte uitnodigingen en automatisch sluiten | Vervanging na vijf verstuurde uitnodigingen |
| Bestanden | Opslag in database, toegangscontrole, downloadlog, eenvoudige geheimhoudingsbevestiging | Privé-objectopslag indien gekozen, malwarecontrole, bestandsvalidatie, versies, verwijderbeleid, bindende NDA |
| Offertes | Prijs per regel, instellen, transport, korting, sorteren, bewaren, geldigheid, vergelijking en versies | Overige valuta indien nodig en een eigen PDF-export zonder afdrukdialoog |
| Opdrachten | Gunning, contact na keuze, productie, verzending, ontvangst en beoordeling | Juridische bevestiging, annulering, afwijkingen, bewijs van ontvangst en geschillen |
| Dashboards | Inkoop, verkoop, orderwaarde, conversie, korting, prijsgrafiek, tekeningen hergebruiken, beheer en trends over 30 dagen | werkelijke levering, verloren offertes terugzien en servicebeheer |
| Berichten | Conversatie per uitnodiging, meldingen, postbus, contactcontrole, geplande verzending en herhaalpogingen | Afgeschermde SMTP-proef en afleverstatus |
| Beheer | Activiteiten, bedrijven blokkeren, totalen, wachtrij en aanvragen zonder match | Fijnere beheerdersrechten, monitoring, uitzonderingen en privacyverzoeken |
| Herstel | Versleutelde SQLite-archieven en herstelcontrole | Bewaarbeleid, offsite-opslag en herstel op aparte host |
| Later | AI-herkenning blijft als toekomstplan op de publiekswebsite | Stuklijst uit tekeningen, STEP-weergave, ERP en eventueel betalingen pas na validatie |

## Derde versie · 16 december 2026

1. **Matching.** Eerst alle technische eisen, certificaten, uitsluitingen en optionele Nederlandse productie controleren. Bij Express is een passende opgegeven doorlooptijd of vrije Flex-week nodig. Geschikte bedrijven starten op 70 punten. Een passende doorlooptijd geeft 15, een passende Flex-week 10 en een voorkeur 5 extra. Geen slaagkans of levergarantie. Voorkeuren gelden na een eerste gunning. Na 48 uur zonder offerte volgt een melding met de resterende suggesties. Geen automatische nieuwe ontvangers.
2. **Flex.** Kleurlegenda inclusief gedeeltelijk geboekte weken. Ook bij Express en Standard kan een fabrikant passende uren aanbieden. Maximaal twaalf weken per reeks. Een boeking geldt voor één machine die de hele aanvraag aankan.
3. **Offertes.** Staffels bij 10, 50, 100 en 500 stuks en alternatief materiaal per regel zijn indicatief. Alleen de aangevraagde aantallen en het gevraagde materiaal tellen voor gunning. Een aanpassing bewaart de eerdere versie. Afdrukken en bewaren als PDF via de browser. Offertes intrekken kan vóór gunning.
4. **Bibliotheek.** Privé-artikelnummer en projectmap blijven bij de inkoper. CSV-invoer met voorbeeldbestand en controle per regel. STL-weergave van lokale bestanden en een voorbeeldmodel. Controleer maten altijd aan de hand van de brontekening.
5. **Kwaliteit.** Tijd tot eerste offerte of afwijzing, antwoordpercentage, eerdere ontvangsten, beoordeling en ingetrokken offertes. Geen straf voor een nieuwe leverancier. Ingetrokken offertes zijn geen geannuleerde orders. Geschillen en annulering na gunning zijn nog open.
6. **Aanmelden.** Zeven stappen met voortgang. Nieuwe bedrijven beginnen als inkoper. Productie inschakelen vereist een machine, plaats en doorlooptijd. Nederlandse productie is een eigen verklaring. Controle van certificaten, productielocatie en bevoegdheid blijft open.
7. **Beheer.** Technische vragen per bedrijf, antwoord en afsluiten voor beheerders. Wachtrij, te late leveringen, bedrijven met onvolledige gegevens, herhaalklanten en activiteitssignaal vanaf 30 downloads binnen een uur. Eerst beoordelen, geen automatische blokkade.
8. **Communicatie.** Optionele weekoverzichten en meldingen over passende Flex-weken, statusgebonden orderberichten en bestaande herinneringen. De lokale postbus en externe verzending zijn gescheiden.
9. **Contactbescherming.** Uitgebreide tekstcontrole op contactgegevens, ook in certificaattekst. Geen inhoudelijke controle van bestanden, metadata, titelblokken of afbeeldingen. Controleer die zelf. Na gunning zijn contactgegevens beschikbaar aan de gekozen partijen.
10. **Vindbaarheid.** Acht HTML-pagina’s op main met eigen tekst, paginatitel, beschrijving, canonieke URL en vervolgstap. Geen openbare profielen. Indexering en acquisitie zijn niet gegarandeerd.

### Publicatie en controles

- Publieke versie gebouwd met build_pages.py vanuit een tijdelijke lege database, zonder echte accounts. Main bevat index.html, mijn-nmu.html en de acht informatiepagina’s. De openbare beheerweergave is een voorbeeld. Zij heeft geen toegang tot de besloten server.
- Controle op 360 en 1440 pixels in WebKit. Overzichten, bedrijf, bibliotheek, vergelijking, Flex, beheer, laden van de voorbeeldgeometrie, genereren van het afdrukdocument, CSV-regel met 2,5 mm plaatdikte en de link van de laserpagina naar het juiste aanvraagformulier. Het daadwerkelijk opslaan van een PDF hangt af van de browser.
- Tests toegevoegd voor technische ondersteuning, rechten, wekelijkse ontdubbeling, eigen verklaring, score, verborgen inkoopvelden, staffels en leveranciersuitsluiting. Bij de volgende ronde ook testen met grote bestanden, echte mailbezorging in een testinbox, privacycontrole en gelijktijdige gebruikers.

## Tweede versie · 16 december 2026

- De inkoper bepaalt wie de aanvraag ontvangt en wie het werk krijgt. NMU actualiseert suggesties zonder zelfstandig tekeningen te verspreiden. De fabrikant kan de offerte herzien. Bij gunning controleert de server de versie en de beschikbare Flex-uren.
- De server verwerkt verlopen aanvragen, suggesties en herinneringen bij het starten en daarna iedere vijftien minuten. Bij stilstand loopt deze taak niet. Externe e-mail blijft apart.
- Controleer bij een herhaalorder de revisie en het bestand. De signalering van contactgegevens in tekst en bestandsnamen leest geen tekeningen uit. Controleer ook titelblokken en metadata voor delen.
- Orderwaarde is de waarde van gegunde opdrachten. Geboekte uren zijn geen gemeten machine-uren. De ontvangstdatum hangt af van bevestiging door de inkoper.
- Test bij wijzigingen aan features.py, market.py en server.py ook de weergave in app.js en app.css. Gebruik sample.py voor fictieve voorgeschiedenis. Neem nieuwe modules op in beide Docker-bestanden.

## Uitgevoerde controles

- Python 3.12, SQLite en FastAPI. Tien tests geslaagd met python -m unittest -v. Vier fictieve bedrijven, alle vier bewerkingen, plaatdikte, geheimhouding en bestanden, afscherming van offertes, berichten, favorieten, kortingsberekening, één gunning, dubbele Flex-boeking geweigerd, orderverloop, beoordeling, team, blokkeren, sessies, herstel, 2FA, herkomstcontrole, aanmeldlimiet en KVK-vergelijking zonder netwerk.
- Lokale WebKit-proef op 1280 en 360 pixels. Login, navigatie door tien schermen, nieuwe aanvraag met plaatdikte 2,5 mm en uitnodiging versturen. Aanvullende schermcontrole bij 360 en 1440 pixels. Geen volledige browserregressietest.
- Voorbeeldgenerator en SQLite-back-up uitgevoerd. De testclient meldt een waarschuwing over de toekomstige vervanging van httpx door httpx2.
- Niet uitgevoerd met extern netwerk, echte post, PostgreSQL, echte KVK-gegevens, Docker of een schone Windows/macOS-installatie. Geen onafhankelijke beveiligingsaudit.

## Eerstvolgende stappen

1. **Afgeschermde staging.** Maak een reproduceerbare installatie op een aparte host. Test de container en een lege PostgreSQL-database. Controleer dat de database buiten de API niet publiek bereikbaar is. Voer dezelfde tests op PostgreSQL uit met geïsoleerde fixtures en parallelle gunningen.
2. **Toegang en gegevens.** Controleer bedrijfsbevoegdheid, sessies, objectrechten, identiteitslekken en bestanden. Controleer de omzetting van bestaande accounts en plan sleutelrotatie. Voeg versiebeheer van SQL-migraties, quotas en beheerde sleutels toe.
3. **Automatisering.** Verbind eerst testpost en KVK-testomgeving. Test bezorging en storingen met een aparte testinbox. Bevestig herstel op een afzonderlijke host.
4. **Praktijktest.** Verbind de resterende losse websitevoorbeelden volledig met de accounts. Test offertewijzigingen, annulering, verval en meerdere gelijktijdige gebruikers. Laat de conceptteksten, AVG-processen en beveiliging beoordelen.
5. **Besloten pilot.** Pas na de voorgaande controles met enkele bedrijven en vooraf afgesproken gegevens starten. Meet aanvragen zonder resultaat, reacties, gunningen en noodzakelijke menselijke interventies.

[Startinstructies](README.md) · [Beheer](BEHEER.md) · [Conceptafspraken](PILOTAFSPRAKEN.md)
