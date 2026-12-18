# Beheer van de lokale oefenversie

Gebruik Python 3.12. Werk vanuit de map platform. Voer de opdrachten uit met de Python uit de virtuele omgeving. Lokale bestanden bevatten vertrouwelijke testgegevens. Zet ze nooit in GitHub.

## Overstappen van pilot 003

Stop de lokale server, maak eerst een consistente kopie met de bestaande versie en bewaar die buiten de repository. Werk de virtuele omgeving bij via `python -m pip install -r requirements.txt`. Oefen eerst met een kopie. Bij de eerste start met de nieuwe code worden de bestaande verificatiesleutels omgezet en alle oude sessies en eenmalige links ongeldig. Vraag zo nodig nieuwe links aan. Gebruik geen oudere software op de omgezette database.

SQLite maakt bij de eerste initialisatie automatisch een willekeurige accountsleutel in `NMU_DATA/accounts.key` als geen externe sleutel is ingesteld. De sleutel is nodig voor de verificatie-apps en voor tijdelijk opgeslagen activatie-, uitnodigings- en herstelkoppelingen. Een kwijtgeraakte sleutel wordt niet automatisch vervangen. Bewaar een aparte, beveiligde kopie en bewaar deze nooit bij een databasearchief. Voor een andere opslaglocatie stel je NMU_ACCOUNT_KEY_FILE in met het absolute pad naar dezelfde sleutel. Voor een eigen PostgreSQL-installatie is dit verplicht. De tijdelijke staging-proef maakt eigen sleutels aan.

Deze versleuteling geldt voor de genoemde velden. De actieve database als geheel blijft leesbaar. Behandel ook oudere kopieën, tijdelijke bestanden en het lokale gegevensvolume als vertrouwelijk. De lokale sleutels naast de database zijn uitsluitend bedoeld voor de oefenomgeving.

## Dagelijks SQLite-archief en herstelproef

Gebruik twee verschillende sleutelbestanden. Houd de accountsleutel van een bestaande installatie intact. De volgende POSIX-voorbeelduitvoering veronderstelt een bestaande pilotdatabase, een privémap voor sleutels en een bestaande schrijfbare archiefmap buiten de repository en de datamap. De archiefmap moet het publiceren via een harde link ondersteunen. Bij een voorziening zonder deze mogelijkheid stopt de taak met een fout.

```sh
export NMU_BACKUP_KEY_FILE=/pad/naar/sleutels/archief.key
export NMU_BACKUP_DIR=/pad/naar/archieven
python backup.py --new-key "$NMU_BACKUP_KEY_FILE"
python backup.py --encrypt "$NMU_BACKUP_DIR/proef.nmu"
python backup.py --check "$NMU_BACKUP_DIR/proef.nmu"
python backup.py --restore "$NMU_BACKUP_DIR/proef.nmu" /pad/naar/nieuwe-herstelmap
```

- Genereer de archiefsleutel eenmalig. De opdracht overschrijft geen bestand. Op POSIX mogen andere gebruikers en groepen een sleutelbestand niet lezen. Laat de server met dezelfde instellingen draaien via `python server.py`. Het oefenscript start.py schakelt de dagelijkse taak uit.
- Het onderhoud controleert bij starten en elk kwartier of het dagarchief voor de betreffende database is gemaakt. Zowel het archief als de accountsleutel worden gecontroleerd voordat een kopie wordt gepubliceerd. De status staat in Platformbeheer. Voer herstel nooit automatisch uit op de actieve database.
- Bij herstel vanaf een andere host moeten de originele NMU_ACCOUNT_KEY_FILE en NMU_BACKUP_KEY_FILE beschikbaar zijn. Stel voor het testen van de herstelde database NMU_DATA in op de nieuwe map en NMU_ACCOUNT_KEY_FILE op de oorspronkelijke accountsleutel. Houd SMTP en automatische archivering uit tijdens de herstelproef. Controleer orders en tekeningen. Maak nieuwe herstelcodes aan met de bestaande verificatie-app. Sessies, wachtende e-mail en oude herstelcodes zijn na herstel buiten gebruik.
- De tijdelijke SQLite-kopie tijdens archiveren en herstel is leesbaar voor de uitvoerende gebruiker. Zorg voor afgeschermde tijdelijke opslag. De toepassing wist geen oude archieven. Regel bewaartermijn, capaciteitsbewaking, sleutelbeheer en externe kopieën op de uiteindelijke host.

## Uitgaande e-mail

Standaard blijft de post lokaal. Controleer eerst met een lege testomgeving en een afgeschermde testinbox. `python server.py mail` toont persoonlijke links en stuurt niets. `python server.py send` verwerkt hooguit twintig berichten. Alleen met NMU_MAIL_AUTOMATIC=1 voert de server deze taak iedere minuut uit. Stel ook de HTTPS-origin en alle SMTP-waarden in. Gebruik deze instelling nooit op een onbeoordeelde wachtrij. Start.py schakelt de automatische verzending uit.

De toepassing reserveert één bericht en rondt de databasetransactie af vóór het netwerkverzoek. Een tijdelijke fout krijgt maximaal drie nieuwe pogingen met tussenpozen van 1, 5 en 15 minuten. Na een onduidelijke overdracht of onderbroken taak moet de beheerder eerst de maildienst controleren. Het systeem herhaalt zo'n verzending niet vanzelf. Acceptatie door SMTP bewijst geen ontvangst in de inbox. De automatische worker draait alleen zolang de server actief is.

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
| SMTP_HOST, SMTP_USER, SMTP_PASSWORD, SMTP_FROM | SMTP over TLS op poort 465. Gebruik een afgeschermde testinbox en een geverifieerd afzenderdomein. Verzending met `python server.py send` of na expliciete inschakeling van NMU_MAIL_AUTOMATIC. Start nooit met voorbeeldadressen of een ongecontroleerde wachtrij. |
| KVK_API_KEY | `python register_check.py` vergelijkt het nummer en de opgegeven naam van actieve bedrijven met bevestigde eigenaar via [KVK Basisprofiel](https://developers.kvk.nl/nl/documentation/basisprofiel-api). Dit kan kosten veroorzaken. Eerst met testgegevens en testcontract valideren. |

Gebruik bij Supabase een afgeschermd PostgreSQL-schema zonder directe publieke API-toegang. Dit project gebruikt eigen accounts en sessies. Een overstap naar Supabase Auth of Storage vereist aanvullende code. De applicatie geeft via de API alleen de toegestane gegevens terug. Gebruik geen directe databaseverbinding vanuit een browser.

## Staging en productie

Een lokaal containerrecept staat in platform/Dockerfile. Bouw vanuit de repository-root met `docker build -f platform/Dockerfile -t nmu-pilot .` en start bijvoorbeeld met `docker run --rm -p 127.0.0.1:8123:8123 -v nmu-pilot:/data nmu-pilot`. Dit recept is nog niet uitgevoerd. De directe Python-route is de geteste route.

Voor productie zijn onder meer een migratieproces, vastgezette en gescande afhankelijkheden, hersteltests, beperkte databasepermissies, aparte taakverwerking voor mail, logging zonder geheimen, verstoringsmeldingen en misbruikpreventie nodig. Controleer de open punten in VOORTGANG.md vóór gebruik met echte gegevens.

## Publieke HTML opnieuw genereren

Gebruik vanuit platform op de branch platform-pilot de opdracht `python build_pages.py`. De generator gebruikt de homepage in de bovenliggende map als uitgangspunt. Controleer voor publicatie wijzigingen aan de homepage op main om later handwerk niet te overschrijven. De generator weigert een ingestelde NMU_DATABASE_URL, maakt een nieuwe tijdelijke SQLite-database met sample.py en schrijft de tien publieke HTML-bestanden naar local/public10. Publiceer de tien gecontroleerde HTML-bestanden en de dertien bijbehorende bestanden uit `local/public10/assets/` op main. Behoud de mapnaam `assets` naast `index.html`. Controleer in de browser de afbeeldingen, de 3D-modellen, de bewerkingskeuze en Mijn NMU. Publiceer nooit de hele map local. Verander bij een nieuw domein ook de basis-URL in de generator.

Controleer de bron op uitsluitend fictieve gegevens, afwezigheid van tokens en afwezigheid van API-verzoeken. De drie rollen zitten samen in de openbare HTML. Hun onderlinge afscherming is daar alleen visueel. Gebruikers kunnen lokaal een STL of CSV bekijken. Gebruik nooit echte klantbestanden in de oefenomgeving.

De besloten server verwerkt bij het starten en iedere vijftien minuten ook optionele weekoverzichten en meldingen over passende capaciteit. Weekoverzichten worden per bedrijf per ISO-week voorbereid en geven een momentopname plus handelscijfers over dertig dagen. Een externe verzender is standaard uitgeschakeld. Behandel technische vragen in Platformbeheer. De downloadteller is uitsluitend een indicatie voor controle.

## Tijdelijke PostgreSQL-proef na Pilot 003

Voer vanuit platform op een eigen testhost met Python 3.12 en Docker Compose met ondersteuning voor inline configs de opdracht `python staging.py` uit. Gebruik een lokale Docker-engine. De eerste build haalt containerimages en Python-pakketten op. Er is geen externe account- of mailkoppeling nodig.

- Elke uitvoering krijgt een eigen projectnaam, tijdelijke sleutels en een PostgreSQL 16-database in geheugen. De applicatie gebruikt een afzonderlijke rol zonder superuserrechten. De database heeft geen gepubliceerde poort.
- De tests van test_pilot.py krijgen elk een nieuw schema. De applicatie start alleen na succesvolle tests. De HTTP-proef controleert de pagina, toegang zonder sessie en het weigeren van een schrijfactie zonder geldige origin.
- Met `python staging.py --serve` blijft de sessie daarna tijdelijk beschikbaar via [Mijn NMU](http://127.0.0.1:8123/app) op de Docker-host. Gebruik alleen fictieve gegevens. Registreer een testbedrijf en typ `post` in de terminal voor de activatielink. Deel deze uitvoer niet. Er gaat geen externe e-mail uit.
- Typ `stop` of gebruik Ctrl+C. Bij normaal afsluiten verwijdert de runner alleen de containers, netwerken en volumes van het unieke testproject. Na een harde onderbreking kun je de afgedrukte projectnaam opzoeken met `docker compose ls -a`. Ook de accountsleutel is tijdelijk en wordt apart gegenereerd per testservice. De tijdelijke database verdwijnt ook bij het stoppen van de databasecontainer. Gebruik deze omgeving dus nooit als permanente opslag.
- De lokale configuratietests simuleren een mislukte testrun. De containerbuild en echte PostgreSQL-proef moeten nog op een Docker-host worden bevestigd.
