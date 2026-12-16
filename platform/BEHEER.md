# Beheer van de lokale oefenversie

Gebruik Python 3.12. Werk vanuit de map platform. Voer de opdrachten uit met de Python uit de virtuele omgeving. Lokale bestanden bevatten vertrouwelijke testgegevens. Zet ze nooit in GitHub.

## Handmatig starten en heropenen

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python sample.py
python server.py
```

Activeer op Windows met `.venv\Scripts\Activate.ps1`. Laat sample.py weg voor een lege database of bij heropenen. Standaard staat de database in local/pilot.sqlite. Stel NMU_DATA in op een eerder gemaakte map om die te openen. Gebruik voor alle onderhoudscommando's dezelfde map. Start geen tweede server op dezelfde poort.

- [Publieke presentatie lokaal](http://127.0.0.1:8123/) met verwijzingen naar de nieuwe applicatie. De oude interactieve rekenvoorbeelden blijven voorbeelden.
- [Applicatie](http://127.0.0.1:8123/app). Voor een nieuw bedrijf moet de testgebruiker de lokale activatielink openen.
- `python server.py mail` toont de lokale wachtrij inclusief persoonlijke links. Deel de uitvoer niet. De geldigheidsduur van activatie en herstel is 30 minuten.
- `python server.py admin adres@example.invalid` wijzigt de rol van een bestaand geverifieerd testaccount. Reserveer een apart bedrijf voor deze rol. Gebruik bij voorkeur het meegeleverde beheeraccount.
- `python server.py reminders` verwerkt uitnodigingen na 24 uur, offertes die morgen verlopen, naderende leveringen en verstreken Flex-weken. De server voert dit onderhoud automatisch uit bij het opstarten en daarna elke vijftien minuten. De opdracht is ook bruikbaar voor een extra controle. De verwerking actualiseert suggesties en sluit verlopen aanvragen. De taak verstuurt geen externe e-mail.
- `python backup.py /pad/buiten/repo/kopie.sqlite` maakt een nieuwe lokale kopie met integriteitscontrole. Gebruik voor herstel uitsluitend een vertrouwde eigen kopie. Voer `python backup.py --restore /pad/buiten/repo/kopie.sqlite /pad/buiten/repo/nieuwe-map` uit. De doelmap mag nog niet bestaan. Alleen de nieuwe pilot.sqlite wordt aangepast. Oude sessies en eenmalige links vervallen en de bestaande mailwachtrij wordt onderdrukt. Start voor een herstelproef een aparte lokale server met NMU_DATA ingesteld op deze nieuwe map en zonder externe koppelingen. Controleer orders en tekeningen voordat je een herstel accepteert. De huidige database blijft staan. Versleutel back-ups en beperk toegang.

## Externe diensten voorbereiden

Bewaar sleutels in de afgeschermde configuratie van de host. Er zijn geen externe diensten geactiveerd of sleutels meegeleverd.

| Instelling | Gebruik en controle vóór inschakelen |
| --- | --- |
| NMU_ORIGIN | Exacte HTTPS-origin zonder eindslash. De server vergelijkt de browser-origin bij schrijfacties. Controleer cookie, proxy en routes in staging. |
| NMU_DATABASE_URL | PostgreSQL-connectiestring voor een eigen besloten applicatiedatabase. Installeer psycopg met binary-extra. De server maakt het initiële schema aan. Test eerst met een lege database en een rol met beperkte rechten. |
| NMU_DATA | Alleen voor SQLite. Geef de server exclusieve toegang tot een persistent volume. |
| SMTP_HOST, SMTP_USER, SMTP_PASSWORD, SMTP_FROM | SMTP over TLS op poort 465. Gebruik een afgeschermde testinbox en een geverifieerd afzenderdomein. Alleen de expliciete opdracht `python server.py send` verstuurt de wachtrij. Start nooit met voorbeeldadressen of een ongecontroleerde wachtrij. |
| KVK_API_KEY | `python register_check.py` vergelijkt het nummer en de opgegeven naam van actieve bedrijven met bevestigde eigenaar via [KVK Basisprofiel](https://developers.kvk.nl/nl/documentation/basisprofiel-api). Dit kan kosten veroorzaken. Eerst met testgegevens en testcontract valideren. |

Gebruik bij Supabase een afgeschermd PostgreSQL-schema zonder directe publieke API-toegang. Dit project gebruikt eigen accounts en sessies. Een overstap naar Supabase Auth of Storage vereist aanvullende code. De applicatie geeft via de API alleen de toegestane gegevens terug. Gebruik geen directe databaseverbinding vanuit een browser.

## Staging en productie

Een lokaal containerrecept staat in platform/Dockerfile. Bouw vanuit de repository-root met `docker build -f platform/Dockerfile -t nmu-pilot .` en start bijvoorbeeld met `docker run --rm -p 127.0.0.1:8123:8123 -v nmu-pilot:/data nmu-pilot`. Dit recept is nog niet uitgevoerd. De directe Python-route is de geteste route.

Voor productie zijn onder meer een migratieproces, vastgezette en gescande afhankelijkheden, hersteltests, beperkte databasepermissies, aparte taakverwerking voor mail, logging zonder geheimen, verstoringsmeldingen en misbruikpreventie nodig. Controleer de open punten in VOORTGANG.md vóór gebruik met echte gegevens.

## Publieke HTML opnieuw genereren

Gebruik vanuit platform op de branch platform-pilot de opdracht `python build_pages.py`. De generator gebruikt de homepage in de bovenliggende map als uitgangspunt. Controleer voor publicatie wijzigingen aan de homepage op main om later handwerk niet te overschrijven. De generator weigert een ingestelde NMU_DATABASE_URL, maakt een nieuwe tijdelijke SQLite-database met sample.py en schrijft de tien publieke HTML-bestanden naar local/public8. Publiceer alleen de gecontroleerde HTML-bestanden op main. Publiceer nooit de hele map local. Verander bij een nieuw domein ook de basis-URL in de generator.

Controleer de bron op uitsluitend fictieve gegevens, afwezigheid van tokens en afwezigheid van API-verzoeken. De drie rollen zitten samen in de openbare HTML. Hun onderlinge afscherming is daar alleen visueel. Gebruikers kunnen lokaal een STL of CSV bekijken. Gebruik nooit echte klantbestanden in de oefenomgeving.

De besloten server verwerkt bij het starten en iedere vijftien minuten ook optionele weekoverzichten en meldingen over passende capaciteit. Weekoverzichten worden per bedrijf per ISO-week voorbereid en geven een momentopname plus handelscijfers over dertig dagen. Een externe verzender is niet geactiveerd. Behandel technische vragen in Platformbeheer. De downloadteller is uitsluitend een indicatie voor controle.

## Tijdelijke PostgreSQL-proef na Pilot 003

Voer vanuit platform op een eigen testhost met Python 3.12 en Docker Compose met ondersteuning voor inline configs de opdracht `python staging.py` uit. Gebruik een lokale Docker-engine. De eerste build haalt containerimages en Python-pakketten op. Er is geen externe account- of mailkoppeling nodig.

- Elke uitvoering krijgt een eigen projectnaam, tijdelijke sleutels en een PostgreSQL 16-database in geheugen. De applicatie gebruikt een afzonderlijke rol zonder superuserrechten. De database heeft geen gepubliceerde poort.
- De tests van test_pilot.py krijgen elk een nieuw schema. De applicatie start alleen na succesvolle tests. De HTTP-proef controleert de pagina, toegang zonder sessie en het weigeren van een schrijfactie zonder geldige origin.
- Met `python staging.py --serve` blijft de sessie daarna tijdelijk beschikbaar via [Mijn NMU](http://127.0.0.1:8123/app) op de Docker-host. Gebruik alleen fictieve gegevens. Registreer een testbedrijf en typ `post` in de terminal voor de activatielink. Deel deze uitvoer niet. Er gaat geen externe e-mail uit.
- Typ `stop` of gebruik Ctrl+C. Bij normaal afsluiten verwijdert de runner alleen de containers, netwerken en volumes van het unieke testproject. Na een harde onderbreking kun je de afgedrukte projectnaam opzoeken met `docker compose ls -a`. De tijdelijke database verdwijnt ook bij het stoppen van de databasecontainer. Gebruik deze omgeving dus nooit als permanente opslag.
- De lokale configuratietests simuleren een mislukte testrun. De containerbuild en echte PostgreSQL-proef moeten nog op een Docker-host worden bevestigd.
