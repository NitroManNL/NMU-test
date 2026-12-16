# Mijn NMU · pilot 004

De applicatie staat in de branch **platform-pilot**. Gebruik uitsluitend verzonnen gegevens. De publieke GitHub Pages-site op main is zelfstandig en gebruikt deze database niet.

[Voortgang, beslissingen en open werk](VOORTGANG.md) · [Draaiboek voor koppelingen en beheer](BEHEER.md)

## Wat is nieuw?

- [Mijn acties](https://nitromannl.github.io/NMU-test/mijn-nmu.html?inkoper#acties) bundelt open werk. Zoek op opdracht, filter op rol en bekijk wat er uiterlijk morgen aandacht vraagt. Het overzicht gebruikt de zichtbare aanvragen, uitnodigingen en opdrachten van het bedrijf.
- Inkoop per bewerking verdeelt de waarde van gegunde orders exclusief btw. Een order met meerdere technieken staat onder Combinatie en telt één keer mee.
- Open Lagerhuis via Mijn acties. In de besloten versie kun je het concept aanpassen, tekeningen behouden en opnieuw laten matchen. Verzending blijft een aparte keuze. Het openbare voorbeeld bewaart geen wijzigingen.
- Onder Bedrijf en team in de besloten versie kun je je wachtwoord wijzigen of een verificatie-app koppelen. Bewaar alle acht herstelcodes buiten NMU. Een code werkt één keer. Log bij verlies van de app in met je wachtwoord en één herstelcode. Koppel binnen tien minuten een nieuwe app. Dit vervangt alle oude herstelcodes.
- Platformbeheer toont in de besloten versie ook de status van archieven en e-mail. Externe e-mail en dagelijkse archieven staan standaard uit.

**Bestaande lokale database?** Maak vóór de eerste start een aparte kopie. Lees de [overstapinstructies](BEHEER.md). Bij de eerste omzetting vervallen bestaande sessies en tijdelijke links. Bewaar ook je accountsleutel.

## Snel proberen

Installeer Python 3.12 met venv en pip. Download de [hele branch](https://github.com/NitroManNL/NMU-test/archive/refs/heads/platform-pilot.zip), pak deze uit en open een terminal in de submap `platform`.

- Windows gebruikt `py -3.12 start.py`
- macOS en Linux gebruiken `python3.12 start.py`

Het script installeert de afhankelijkheden in .venv, maakt een nieuwe oefendatabase en opent [Mijn NMU](http://127.0.0.1:8123/app). De terminal toont vier e-mailadressen en willekeurige wachtwoorden. Bewaar die alleen lokaal. Iedere start maakt een nieuwe map local/test-… aan. Stop met Ctrl+C. Gebruik voor dezelfde database de instructies in BEHEER.md.

## Eerste rondgang

1. Open met het inkoopaccount de aanvraag Montageplaat. Bekijk de twee offertes, bewaar er één en vergelijk prijs en datum.
2. Open in een apart browserprofiel het fabrieksaccount. Bevestig de geheimhouding bij Gezette beugel. Stuur de inkoper een bericht en vul een offerte in. Bij Flex mag de geldigheidsdatum niet later zijn dan de start van de productieweek.
3. Vernieuw de pagina van de inkoper, kies een offerte en controleer de contactgegevens. Start als fabrikant de productie en bevestig verzending. Bevestig als inkoper de ontvangst en geef een beoordeling.
4. Bekijk onder Onderdelen de prijzen per revisie en maak een herhaalaanvraag. Selecteer bij dezelfde revisie een bestaande tekening en controleer deze voor verzending.
5. Plan bij NMU Flex meerdere weken voor één machine. Geef in een Flex-offerte het aantal benodigde uren op. Controleer na gunning de resterende uren in de kalender.
6. Meld aan als beheerder om totalen, blokkeringen en activiteit te bekijken. De beheerder krijgt via het dashboard geen toegang tot tekeningen en offertes van andere bedrijven.

Verschillende tabs van dezelfde browser delen de inlogcookie. Gebruik verschillende browserprofielen of log tussendoor uit. Meldingen vernieuwen bij navigeren of herladen.

## Opbouw

| Bestand | Verantwoordelijkheid |
| --- | --- |
| core.py | Database, accounts, sessies, wachtwoorden, TOTP en postbus |
| schema.sql | Relationeel schema met bedrijf, aanvraag, onderdelen, offertes, orders en auditlog |
| features.py | Technische eisen, Flex-uren, contactcontrole en statistieken |
| market.py | Autorisatie, matching, Flex, offertes, berichten en orderstatus |
| server.py | FastAPI, publieke site, applicatie, bestandsdownloads en onderhoudscommando's |
| app.html, app.css, app.js | Nederlandstalige gebruikersomgeving zonder externe scripts |
| sample.py, test_pilot.py | Fictieve pilot en geïsoleerde integratietests |
| backup.py, vault.py | SQLite-archieven, herstelcontrole en bescherming van accountgegevens |
| delivery.py | Lokale postbus, uitgaande berichten en nieuwe verzendpogingen |

Voer in een geactiveerde virtuele omgeving `python -m unittest -v` uit vanuit platform. Gebruik geen ingestelde NMU_DATABASE_URL voor deze tests.

## Pilot 004 proberen

- [Open de publieke dashboards](https://nitromannl.github.io/NMU-test/mijn-nmu.html). Wissel tussen Inkoper, Fabrikant en Beheer. Alleen het besloten Python-platform verwerkt wijzigingen.
- Bekijk als inkoper bij Uitbesteden de aanvraag Montageplaat. Vergelijk staffels, leverdata en Flex-korting. Gebruik Afdrukken / PDF om de offerte via de browser te bewaren.
- Open Onderdelen en kies 3D-model bekijken. Probeer het voorbeeld of laad een ASCII- of binair STL-bestand tot 10 MB en maximaal 50.000 driehoeken. Het bestand blijft lokaal in de viewer. Een bijlage toevoegen aan een besloten aanvraag is een aparte handeling.
- Open Nieuwe aanvraag voor de CSV-import. Gebruik een puntkomma, één regel per onderdeel, maximaal dertig regels en een punt als decimaalteken. Gebruik het voorbeeldbestand voor de kolomvolgorde. Automatisch uitlezen van technische tekeningen is toekomstig werk.
- Gebruik als fabrikant Bedrijf en team voor de profielstappen en meldingen. Activeer beschikbaarheid nadat een machine, doorlooptijd en productielocatie zijn ingevuld. Kies NMU Flex om de planning te bekijken.
- Probeer in de besloten pilot een technische vraag. Het beheeraccount kan bij Platformbeheer antwoorden. De aanvrager vindt het antwoord onder Bedrijf en team.
