# NMU · voortgang en overdracht

**16 december 2026 · eerste lokale versie.** Branch platform-pilot, gebaseerd op de publieke versie 8fc9497. De bestaande GitHub Pages-site op main is ongewijzigd. De database-applicatie draait via Python en kan niet op GitHub Pages worden uitgevoerd.

## Werkwijze voor vervolgwerk

Lees eerst dit bestand, README.md en BEHEER.md. Controleer daarna de actuele branch en de wijzigingen sinds dit log. Werk na iedere inhoudelijke wijziging dit bestand bij met datum, gewijzigde onderdelen, bewijs van tests en eerstvolgende stap. Noteer afhankelijkheden en open beslissingen. Zet hier geen persoonsgegevens, tokens of sleutels. Publiceer nooit testaccounts of een ontwikkelomgeving met echte bedrijfsgegevens.

## Productbeslissingen

- De pilot is kosteloos. Toon geen platformtarieven. Bewaar bedragen voor maakwerk per offerte in eurocenten en geef de korting in basispunten door.
- Eén bedrijf kan inkopen en produceren. Geen kennismakingsgesprek, kaart of openbaar bedrijvenregister. Alleen technische ondersteuning.
- Vier bewerkingen vanaf dag één. CNC-frezen, CNC-draaien, lasersnijden en plaatbewerking.
- Maximaal vijf uitnodigingen per aanvraag. Koppeling op alle onderdelen, materiaal, afmetingen, serie en optioneel certificaat. Een leverancier moet alle regels kunnen uitvoeren. Flex krijgt voorrang, overige gelijke matches worden willekeurig gesorteerd.
- Een Flex-aanbod reserveert in deze versie de volledige aangeboden capaciteit van één machine in één week. De leverancier bevestigt zelf de haalbaarheid. Geen automatische berekening van bewerkingstijd. De tijdelijke optie uit het losse rekenvoorbeeld is nog geen echte reservering.
- Anonieme weergave tot gunning. Vrije tekst en bestandsinhoud kunnen identificerende gegevens bevatten. Automatische anonimisering ontbreekt.
- De werkende lokale versie gebruikt Python, FastAPI en SQLite met eigen accounts. PostgreSQL is voorbereid. De eerder genoemde Next.js en Supabase Auth zijn niet geïmplementeerd.

## Status per onderdeel

| Onderdeel | Wat werkt lokaal | Open werk |
| --- | --- | --- |
| Toegang | Registratie, activatie, wachtwoordherstel, sessie, TOTP, teamuitnodiging, blokkeren | Herstelcodes, eigendomsoverdracht, eigen account verwijderen, herauthenticatie en beveiligingsreview |
| Bedrijf | Profiel, certificaten, pauzeren, medewerkers, naamcontrole met gesimuleerde KVK-API | Echt KVK-contract, bevoegdheidscontrole, verificatie van certificaten, Nederlandse productie en afhandeling van dubbele registraties |
| Machines | Toevoegen en archiveren, materiaallijst, aantal en bereik | Direct bewerken, toleranties, machine-import, materiaalafhankelijke grenzen en controle van beschikbare uren |
| Aanvraag | Meerdere regels, revisie, bestanden, concept, matching, gerichte uitnodigingen | Concept bewerken, matches voor verzending volledig hercontroleren, vervangende uitnodigingen, sluiten bij verloop |
| Bestanden | Opslag in database, toegangscontrole, downloadlog, eenvoudige geheimhoudingsbevestiging | Privé-objectopslag indien gekozen, malwarecontrole, bestandsvalidatie, versies, verwijderbeleid, bindende NDA |
| Offertes | Prijs per regel, instellen, transport, korting, sorteren, bewaren, geldigheid | Nieuwe offerteversies, overige valuta indien nodig, favorieten voor bedrijven, uitgebreidere vergelijking |
| Opdrachten | Gunning, contact na keuze, productie, verzending, ontvangst en beoordeling | Juridische bevestiging, annulering, afwijkingen, bewijs van ontvangst en geschillen |
| Dashboards | Inkoop, verkoop, orderwaarde, conversie, korting, prijshistorie, herhalen, beheer | Trendgrafieken, reactietijd, werkelijke levering, verloren offertes terugzien en servicebeheer |
| Berichten | Conversatie per uitnodiging, meldingen, postbus en herinneringscommando | Afgeschermde SMTP-test, automatische planning, retries, afleverstatus, signalering van contactgegevens |
| Beheer | Activiteiten, bedrijven blokkeren, totalen, wachtrij en aanvragen zonder match | Fijnere beheerdersrechten, monitoring, uitzonderingen en privacyverzoeken |
| Herstel | Consistente SQLite-kopie en integriteitscontrole | Versleutelde automatische back-ups en volledige herstelproef |
| Later | AI-herkenning blijft als toekomstplan op de publiekswebsite | Stuklijst uit tekeningen, 3D-viewer, ERP en eventueel betalingen pas na validatie |

## Uitgevoerde controles

- Python 3.12, SQLite en FastAPI. Vijf tests geslaagd met python -m unittest -v. Vier fictieve bedrijven, alle vier bewerkingen, plaatdikte, geheimhouding en bestanden, afscherming van offertes, berichten, favorieten, kortingsberekening, één gunning, dubbele Flex-boeking geweigerd, orderverloop, beoordeling, team, blokkeren, sessies, herstel, 2FA, herkomstcontrole, aanmeldlimiet en KVK-vergelijking zonder netwerk.
- Lokale WebKit-proef op 1280 en 360 pixels. Login, navigatie door tien schermen, nieuwe aanvraag met plaatdikte 2,5 mm en uitnodiging versturen. De laatste wijziging van het KVK-statuslabel volgde daarna. Geen volledige browserregressietest.
- Voorbeeldgenerator en SQLite-back-up uitgevoerd. De testclient meldt een waarschuwing over de toekomstige vervanging van httpx door httpx2.
- Niet uitgevoerd met extern netwerk, echte post, PostgreSQL, echte KVK-gegevens, Docker of een schone Windows/macOS-installatie. Geen onafhankelijke beveiligingsaudit.

## Eerstvolgende stappen

1. **Afgeschermde staging.** Maak een reproduceerbare installatie op een aparte host. Test de container en een lege PostgreSQL-database. Controleer dat de database buiten de API niet publiek bereikbaar is. Voer dezelfde tests op PostgreSQL uit met geïsoleerde fixtures en parallelle gunningen.
2. **Toegang en gegevens.** Controleer bedrijfsbevoegdheid, sessies, objectrechten, identiteitslekken en bestanden. Verplaats eenmalige mailtokens en TOTP-geheimen naar passende beveiligde opslag. Voeg versiebeheer van SQL-migraties, quotas en beheerde sleutels toe.
3. **Automatisering.** Verbind eerst testpost en KVK-testomgeving. Splits verzending af van de schrijftransactie, voeg een scheduler, retries en foutmeldingen toe. Stel dagelijkse back-ups in en bewijs herstel.
4. **Praktijktest.** Verbind de resterende losse websitevoorbeelden volledig met de accounts. Test offertewijzigingen, annulering, verval en meerdere gelijktijdige gebruikers. Laat de conceptteksten, AVG-processen en beveiliging beoordelen.
5. **Besloten pilot.** Pas na de voorgaande controles met enkele bedrijven en vooraf afgesproken gegevens starten. Meet aanvragen zonder resultaat, reacties, gunningen en noodzakelijke menselijke interventies.

[Startinstructies](README.md) · [Beheer](BEHEER.md) · [Conceptafspraken](PILOTAFSPRAKEN.md)
