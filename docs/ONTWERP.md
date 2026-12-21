# NMU – uitgangspunten voor product en website

Bijgewerkt op 21 december 2026. De openbare versie is een gratis oefenomgeving. Gebruik alleen fictieve gegevens.

## De kern
De Nederlandse maakindustrie binnen handbereik. Een inkoper kan met een omschrijving of een tekening beginnen, passende fabrikanten vinden, offertes vergelijken en een keuze maken. Een fabrikant beschrijft wat hij in Nederland maakt, bepaalt waarop hij offreert en plant het werk zelf in.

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
- Voorbeeldberichten blijven alleen in het huidige scherm. Aanvraag en profiel zijn te downloaden als tekst. Bijlagen blijven op het apparaat.
- De rekenhulp voor fabrikanten toont een mogelijke vergoeding op het totaal na korting, exclusief btw. De getoonde bedragen zijn fictief. Een echte tariefkeuze en incasso zijn niet actief.
- Zie `assets/flow.js` en voer `node tests/pilot.cjs` uit bij wijzigingen. GitHub Pages gebruikt de bestanden in de hoofdmap van main. Houd de ingesloten voorbeeldonderdelen in index.html gelijk aan de gegevens in mijn-nmu.html. Verouderde generators mogen de openbare bestanden niet overschrijven.

## Voor echte transacties

- Koppel de bestaande platformcode pas na controle van authenticatie, rechten per organisatie, database en toegangscontrole op alle bestanden en berichten. Haal echte profielen en orders nooit op uit openbare HTML. Een verborgen knop is geen toegangscontrole.
- Bouw beveiligde opslag, neutrale bestandsnamen, controle van documentinhoud en metadata, inzage per geselecteerde fabrikant en een controleerbare vertrouwelijkheidsstap. De lokale tekstcontrole is een waarschuwing en kan fouten maken.
- Leg offerteversie, geldigheid, beide bevestigingen en vrijgave van identiteit op de server vast. Bevestig herhaalorders opnieuw. Voorkom dubbel verwerken bij herhaald klikken of netwerkproblemen.
- Beslis over tarieven, uitzonderingen en annulering voor activering. Test fabrikantkosten en toon het netto bedrag vóór het indienen. Leg tarieven per order vast. Automatische facturen en creditnota’s moeten herhaalbaar zijn zonder dubbele kosten.
- Toets voorwaarden, privacy, betalingsafspraken en de eerste echte klantreis. Meet hoeveel aanvragen uitmonden in bruikbare offertes en bevestigde orders.
- Later beoordelen op basis van vraag uit de pilot: automatisch tekeningen uitlezen, stuklijsten en verdere analyses.
