# NMU · werken aan de Nederlandse Maak Unie

NMU koppelt opdrachtgevers en Nederlandse maakbedrijven op basis van wat ze nodig hebben en kunnen maken. Het platform moet zelfstandig werken. Deelnemers regelen hun eigen profiel, aanvragen, offertes, planning en contact. Ondersteuning is bedoeld voor technische problemen.

## Begin hier

1. Controleer of je de broncode hebt. In de hoofdmap staan `index.html`, dit bestand en de mappen `assets/` en `platform/`. De ontwikkelbranch is [platform-pilot](https://github.com/NitroManNL/NMU-test/tree/platform-pilot). De standaardbranch [main](https://github.com/NitroManNL/NMU-test/tree/main) bevat de gegenereerde [openbare pilot](https://nitromannl.github.io/NMU-test/).
2. Lees de meest recente notities en het hervatpunt in [VOORTGANG.md](platform/VOORTGANG.md). Oudere onderdelen beschrijven eerdere versies. Controleer bij een lokale kopie of er sindsdien commits zijn toegevoegd.
3. Gebruik [README.md](platform/README.md) voor de rondgang, [BEHEER.md](platform/BEHEER.md) voor configuratie en herstel en [PILOTAFSPRAKEN.md](platform/PILOTAFSPRAKEN.md) voor de nog te beoordelen conceptteksten.
4. Houd wijzigingen voor ontwikkeling gescheiden van publicatie. Maak voor gezamenlijk werk een werkbranch vanaf `platform-pilot`. Richt een eventuele pull request op diezelfde bronbranch. Het samenvoegen van de hele bronbranch in `main` zou de publicatiestructuur doorbreken.

## Productafspraken

- Schrijf in toegankelijk Nederlands en spreek bezoekers aan met je en jij. De homepagekop is **De Nederlandse maakindustrie binnen handbereik.** Een omschrijving is voldoende om te beginnen. Een tekening is optioneel.
- De pilot is gratis voor beide kanten. Toon geen platformtarieven. Offertes voor maakwerk mogen bedragen bevatten. Benadruk de technische geschiktheid van de fabrikant, kwaliteit en levertijd naast de prijs.
- CNC-frezen, CNC-draaien, lasersnijden en plaatbewerking horen alle vier bij de pilot, ook bij NMU Flex. Gebruik de bestaande technische waarden in API en database. De interface toont de Nederlandse schrijfwijze.
- Eén bedrijf kan inkopen en produceren. Fabrikanten kunnen ook zonder marketingteam bij nieuwe inkopers in beeld komen. Beloof geen aanvragen, omzet of gegarandeerde reacties.
- Volledig online, zonder kennismakingsgesprek, openbare bedrijvengids of kaart. De veelgestelde vragen staan bij Over NMU. Gebruik de termen **pilot** en **NMU Flex**.
- De inkoper kiest maximaal vijf ontvangers per aanvraag. De fabrikant beslist of hij reageert. De contactgegevens komen na de keuze beschikbaar. Tekst en tekeningen kunnen alsnog de identiteit verraden. Er is geen automatische anonimisering.
- NMU Flex koppelt ruimte in de planning aan een uiterste leverdatum. De fabrikant bepaalt de vrije uren en eventuele korting. In de besloten toepassing worden de benodigde uren bij gunning geboekt. Een openbare voorbeeldreservering boekt niets.
- CSV-import en de lokale STL-weergave bestaan. Automatisch uitlezen van technische tekeningen en daaruit een stuklijst voorstellen zijn toekomstplannen.

## De twee versies

| Onderdeel | Wat gebeurt er? |
| --- | --- |
| Openbare [homepage](https://nitromannl.github.io/NMU-test/) | Aanvraag en profiel als concept in het tabblad. De download bevat tekst en bestandsnamen. De voorbeeldoffertes staan los van de eigen invoer. |
| Openbaar [Mijn NMU](https://nitromannl.github.io/NMU-test/mijn-nmu.html) | Fictieve inkoper, fabrikant en beheerder. De rollen zijn voorbeelden in één HTML-bestand. Er worden geen aanvragen verstuurd en er is geen gekoppelde accountdatabase. |
| Besloten pilot | De Python-server verwerkt accounts, teamrechten, aanvragen, bijlagen, offertes, opdrachten, berichten en planning in een lokale testomgeving. Gebruik fictieve gegevens. |

## Wegwijs in de broncode

| Bestand in platform | Functie |
| --- | --- |
| `server.py` | FastAPI, de routes voor de website en de app, toegangscontrole en onderhoud. Let op de gemarkeerde tekstblokken voor de besloten versie in de bovenliggende `index.html`. |
| `../assets/` | Gedeelde vormgeving, AI-beeld van de vier bewerkingen en de 3D-viewer. De vier modellen worden op verzoek geladen. |
| `app.html`, `app.css`, `app.js` | Mijn NMU, formulieren, dashboards en prijsvergelijking. |
| `core.py`, `schema.sql`, `vault.py` | SQLite, voorbereide PostgreSQL-route, accounts, sessies en sleutelgebruik. |
| `market.py`, `features.py` | Toegang per bedrijf, machine-eisen, selectie, offertes, capaciteit, berichten en opdrachtstatus. |
| `sample.py`, `start.py` | Lokale oefengegevens en opstarten met vier tijdelijke testaccounts. |
| `delivery.py`, `register_check.py`, `backup.py` | Mailverwerking, KVK-controle en SQLite-archieven. Houd externe diensten tijdens lokaal testen uitgeschakeld. |
| `build_pages.py` | Bouwt de tien publieke HTML-bestanden uit de bovenliggende homepage, de app en fictieve gegevens. |
| `staging.py`, `Dockerfile`, `test_*.py` | Tijdelijke PostgreSQL-proef, container en tests. |

Voor een match moet de fabrikant alle onderdelen aankunnen. Controleer onder meer materiaal, afmetingen, aantallen en technische eisen. De score ordent geschikte kandidaten. Bewaar geldbedragen in eurocenten en kortingspercentages in basispunten. Een aanvraag kan tot één opdracht leiden.

## Lokaal werken

Gebruik Python 3.12. Begin in een schone kopie zonder externe database-, mail- of KVK-instellingen. Voer de volgende opdrachten uit vanuit de bronmap.

```sh
cd platform
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v
python build_pages.py
```

Op Windows kun je de omgeving maken met `py -3.12 -m venv .venv` en activeren met `.venv\Scripts\Activate.ps1`. Met Node.js kun je ook `node --check app.js` uitvoeren. Voor de interactieve rondgang gebruik je vanuit `platform/` de opdracht `python start.py`. Dit maakt bij elke start een nieuwe lokale oefendatabase en opent [de applicatie](http://127.0.0.1:8123/app). De willekeurige testwachtwoorden verschijnen in de terminal. Houd ze lokaal. Gebruik aparte browserprofielen voor verschillende bedrijven.

### Controle vóór een overdracht

- Beschrijf welke tests je daadwerkelijk hebt uitgevoerd. Controleer bij aanpassingen de betrokken rollen en de mobiele weergave. Werk [VOORTGANG.md](platform/VOORTGANG.md) bij met datum, gewijzigde onderdelen, testresultaten en eerstvolgende stap.
- Controleer bij een websitewijziging de HTML in `platform/local/public10/`. Vergelijk met de actuele versie van `main`. De fictieve momentopname van Mijn NMU kan per bouw verschillen. Publiceer alleen de bedoelde, gecontroleerde HTML-bestanden en de dertien bijbehorende bestanden uit `public10/assets/` als publicatie is gevraagd.
- Houd `local/`, configuratiebestanden met geheimen, databases, archieven, sleutels, postbusinhoud en klantbestanden buiten GitHub en chat. Het beheerhandboek beschrijft de overstap van een bestaande database.
- De eerstvolgende technische proef voor pilot 004 is `python staging.py` vanuit `platform/` op een geschikte Docker-host. Controleer eerst het actuele voortgangslogboek. De SQLite-tests bewijzen niet dat de PostgreSQL-proef is geslaagd.
