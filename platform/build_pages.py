from pathlib import Path
import tempfile,os,contextlib,io,json
Path('local').mkdir(exist_ok=True)
if os.getenv('NMU_DATABASE_URL'):raise SystemExit('Bouw alleen met synthetische gegevens.')
tmp=tempfile.TemporaryDirectory(dir='local')
os.environ['NMU_DATA']=tmp.name
import sample as m
with contextlib.redirect_stdout(io.StringIO()):m.seed()
with m.db(write=False) as s:
 data=[m.snapshot(s,s.one("SELECT * FROM users WHERE email=?",a+'@example.invalid')) for a in ('inkoop','fabriek','beheer')]
raw=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
assert not any(x in raw for x in ('"password"','"otp"','"token"','"secret"','"session"'))
out=Path('local/public8')
out.mkdir(exist_ok=True)
js=Path('app.js').read_text()
js=js[:js.index('async function api')] + """
const examples="""+raw+""";
const manager=location.search.includes('beheer'),maker=!manager&&location.search.includes('fabrikant');
const pilotMessage='In deze openbare pilot kun je rondkijken. Er wordt niets opgeslagen of verzonden.';
async function api(action){if(action==='state')return examples[manager?2:+maker];throw Error(pilotMessage)}
""" +js[js.index('const logo'):]
js=js.replace('href="/"','href="./"').replace("||/^(verify|invite|reset)\\//.test(route())","").replace("${btn('logout','','Uitloggen')}","<a href=\"./\">Naar NMU</a>")
js=js.replace('<small>Mijn NMU / lokale pilot</small>',"""<div class="pilot"><strong>Pilot · fictieve gegevens</strong><small>Alleen bekijken. Wijzigingen worden niet opgeslagen of verzonden.</small><div class="row"><a class="${maker||manager?'':'chosen'}" href="?inkoper#overzicht">Inkoper</a><a class="${maker?'chosen':''}" href="?fabrikant#werk">Fabrikant</a><a class="${manager?'chosen':''}" href="?beheer#beheer">Beheer</a><a href="./#mijn-nmu">Offertevoorbeeld</a></div></div>""")
js=js.replace(' calculate()\n}',""" root.querySelectorAll('input[type=file][name=files],input[type=password],input[type=email]').forEach(x=>x.disabled=true);
 root.querySelectorAll('a[href^="/api/"]').forEach(x=>{x.removeAttribute('href');x.textContent+=' (voorbeeld)'});
 calculate()
}""",1)
js=js.replace('run(e.submitter,()=>submit(e.target))','toast(pilotMessage)').replace("if(b.dataset.do==='award')","if(b.dataset.do){toast(pilotMessage);return}\n if(b.dataset.do==='award')")
js=js[:js.index('// Vernieuw uitsluitend')]+'window.onhashchange=load;load();'
js=js[:js.index("card('Tweestapsverificatie'")]+" '<p>Beveiliging is alleen beschikbaar bij een echt account.</p>'"+js[js.index('\n}',js.index("card('Tweestapsverificatie'")):]
assert 'fetch(' not in js and '</script' not in js
css=Path('app.css').read_text()+'.pilot{display:grid;gap:6px}.pilot .row a{padding:5px 9px;border-radius:8px;font-size:13px}.pilot .chosen{background:#5030de;color:white}.bar{flex-wrap:wrap}'
page=Path('app.html').read_text()
page=page[:page.index('<link')]+'<style>'+css+'</style></head>'+page[page.index('<body>'):].replace('</body>','<script>'+js+'</script></body>')
(out/'mijn-nmu.html').write_text(page)

# De homepage van platform-pilot bevat de oorspronkelijke, zelfstandige HTML.
base='https://nitromannl.github.io/NMU-test/'
pages=[
 ('cnc-frezen','CNC-frezen uitbesteden','Van een aluminium prototype tot een serie lagerhuizen. Vergelijk fabrikanten op de maatvoering en afwerking die voor jouw onderdeel tellen.',
 'Omschrijf het werkstuk','Geef de buitenmaten van het uitgangsmateriaal, de legering en het aantal op. Benoem kritische passingen en de vlakken waarvoor je een bepaalde ruwheid nodig hebt.',
 'Is vijfassig frezen nodig?','Schrijf het alleen voor als het proces vastligt. Laat anders de fabrikant bepalen hoe hij schuine vlakken, diepe kamers en opspanningen aanpakt.'),
 ('cnc-draaien','CNC-draaien uitbesteden','Vraag een offerte aan voor assen, flenzen of bussen. Met de juiste diameter, lengte en seriegrootte kan NMU gericht zoeken.',
 'Van staf tot eindmaat','Noteer de grootste diameter en totale lengte. Geef aan welke schroefdraad en passing nodig zijn en of je een materiaalcertificaat verwacht.',
 'Wat bepaalt de stukprijs?','Het uitgangsmateriaal, het omstellen en eventuele nabewerkingen tellen mee. Vergelijk bij series de instelkosten apart van de prijs per bus of as.'),
 ('lasersnijden','Lasersnijden uitbesteden','Laat contouren uit staal, rvs of aluminium snijden. Geef de plaatdikte per onderdeel op om geschikte machines te vinden.',
 'Bereid je snijbestand voor','Lever bij voorkeur een DXF op schaal met gesloten contouren. Controleer de eenheden en verwijder dubbele lijnen. Vermeld het aantal per contour.',
 'Wanneer vraag je om ontbramen?','Benoem welke randen veilig aanraakbaar of geschikt voor montage moeten zijn. Laat ontbramen en eventuele oppervlaktebehandeling meenemen in de offerte.'),
 ('plaatbewerking','Plaatbewerking uitbesteden','Zoek een passende fabrikant voor gezette beugels, afdekkappen en behuizingen. Leg vast welke maten na het zetten bepalend zijn.',
 'Geef de buigingen aan','Vermeld de plaatdikte, de langste zetlijn, het aantal buigingen en de gewenste binnenradius. Voeg een aanzicht van de gezette vorm toe.',
 'Hoe vergelijk je afwerking?','Vraag bij poedercoaten naar de kleur en structuur. Geef aan welke gaten, schroefdraden of contactvlakken vrij moeten blijven.'),
 ('kleine-series','Kleine series laten produceren','Eén stuk om te passen, daarna een kleine serie. Ontdek hoe het aantal de prijs per onderdeel beïnvloedt.',
 'Vraag dezelfde revisie uit','Gebruik voor alle aantallen dezelfde tekening en materiaalsoort. Vermeld of je eerst een proefstuk wilt laten controleren.',
 'Hoe lees je een staffel?','Een prijs bij 50 stuks geldt voor dat aantal. Vergelijk daarnaast transport en instellen. Vraag een aangepaste offerte aan als je het aantal verandert.'),
 ('spoedproductie','Spoedproductie in Nederland','Heb je een stilstaande machine of een naderende montagedatum? Kies Express en leg vast wanneer je het onderdeel op locatie nodig hebt.',
 'Geef prioriteiten aan','Noteer de uiterste leverdatum, hoeveelheid en toegestane alternatieven. Vermeld of een eerste deellevering helpt.',
 'Is levering gegarandeerd?','Een vrije productieweek is een aanwijzing. Controleer de bevestigde leverdatum, transporttijd en eventuele spoedtoeslag voordat je kiest.'),
 ('machinecapaciteit','Vrije machinecapaciteit benutten','Heb je ruimte tussen twee series? Maak per machine zichtbaar in welke productieweken je extra werk kunt aannemen.',
 'Plan je uren met NMU Flex','Kies een machine, een maandag en het aantal vrije uren. Je kunt meerdere weken aanbieden. Bepaal zelf of je korting wilt geven.',
 'Wanneer zijn uren geboekt?','Je geeft per offerte de benodigde uren op. Bij gunning reserveert NMU die uren. Overblijvende capaciteit blijft beschikbaar voor andere opdrachten.'),
 ('opdrachtgevers-vinden','Nieuwe opdrachtgevers vinden als maakbedrijf','Maak je bedrijf vindbaar op basis van wat je kunt produceren. Een volledig machineprofiel helpt je ook als je weinig tijd hebt voor marketing.',
 'Laat je machines voor je spreken','Vul het werkbereik, de materialen, toleranties en seriegrootte in. Houd je doorlooptijd bij. Zo kan NMU passende aanvragen voorstellen zonder openbare bedrijvengids.',
 'Hoe meet je het resultaat?','Bekijk hoe vaak je voorgesteld en uitgenodigd wordt, hoeveel offertes je uitbrengt en hoeveel opdrachten je wint. Een match garandeert geen opdracht.')]
home=Path('../index.html').read_text()
home=home.replace('href="#mijn-nmu">Mijn NMU','href="mijn-nmu.html">Mijn NMU').replace('href="#mijn-nmu" class="account"','href="mijn-nmu.html" class="account"').replace('if(a.hash===location.hash)','if(a.hash&&a.hash===location.hash)')
if 'Bekijk het volledige pilotdashboard' not in home:
    home=home.replace('<div id="drafts">','<p><a class="link" href="mijn-nmu.html">Bekijk het volledige pilotdashboard →</a></p><div id="drafts">')
home=home.split('<!-- gids:start -->')[0]+home.split('<!-- gids:end -->')[-1] if '<!-- gids:start -->' in home else home
links=''.join(f'<a href="{slug}.html">{title}</a>' for slug,title,*_ in pages)
guide='<details class="guide"><summary>Maakwerk en capaciteit per onderwerp</summary><div>'+links+'</div></details>'
home=home.replace('<div class="row bottom"><span>©','''<!-- gids:start --><style>.guide{margin:24px 0;border-top:1px solid #ffffff36;padding:16px 0}.guide summary{color:white;cursor:pointer;background:transparent}.guide div{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;padding-top:16px}.guide a{color:#dedbf6;font-size:15px}</style>'''+guide+'''<script>
window.addEventListener('load',()=>{
const topic=new URLSearchParams(location.search).get('bewerking');
if(location.hash==='#offerte' && topic && /^[0-5]$/.test(topic)){
 const tech=document.querySelector('#tech');
 if(+topic<4)tech.value=['CNC frezen','CNC draaien','Lasersnijden','Plaatbewerking'][+topic];
 tech.dispatchEvent(new Event('change',{bubbles:true}));
 if(+topic===5)document.querySelector('#delivery input').checked=true;
}
})
</script><!-- gids:end --><div class="row bottom"><span>©''')
assert home.count('gids:start')==1
(out/'index.html').write_text(home)
logo=next(l for l in home.splitlines() if l.startswith('<a class="brand"')).replace('href="#home"','href="./"')
for n,(slug,title,intro,h1,a,h2,b) in enumerate(pages):
    maker=n>5
    cta='Bedrijfsprofiel opstellen' if maker else 'Offerteaanvraag opstellen'
    target='./#aansluiten' if maker else f'./?bewerking={n}#offerte'
    preview='?fabrikant#flex' if n==6 else '?fabrikant#werk' if maker else '?inkoper#aanvragen'
    label='Voor fabrikanten' if maker else 'Voor opdrachtgevers'
    page=f'''<!doctype html><html lang="nl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} | Nederlandse Maak Unie</title><link rel="canonical" href="{base}{slug}.html"><meta name="description" content="{intro}">
<style>
*{{box-sizing:border-box}}body{{margin:0;color:#171625;font:17px/1.58 system-ui,sans-serif}}main,header,footer{{width:min(90%,1050px);margin:auto}}
a{{color:#512cd7;text-decoration:none;font-weight:650}}a:hover{{text-decoration:underline}}header,.brand,nav{{display:flex;align-items:center;gap:12px;flex-wrap:wrap}}header{{justify-content:space-between;padding:18px 0;border-bottom:1px solid #e8e7f2}}.brand{{font-size:30px;letter-spacing:-2px;color:#191629}}svg{{color:#5935db}}section{{padding:clamp(34px,6vw,76px) 0}}h1,h2{{letter-spacing:-.05em;line-height:1.08}}h1{{font-size:clamp(38px,6vw,68px);max-width:820px;margin:18px 0}}section p{{max-width:720px;font-size:21px}}p{{color:#565668}}strong{{color:#512cd7}}nav a{{padding:12px 18px;border-radius:12px;background:#f2effe}}nav a:first-child{{background:#5331da;color:white}}small{{display:block;margin-top:15px;color:#656477}}article,footer div{{display:grid;gap:20px;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr))}}article div{{background:#f6f7fb;padding:26px;border-radius:20px}}h2{{margin:0;font-size:26px}}footer{{padding:40px 0}}footer div{{margin-top:20px;font-size:15px}}
</style></head><body><header>{logo}<a href="mijn-nmu.html">Mijn NMU →</a></header>
<main><section><strong>{label} &nbsp; / &nbsp; Kosteloze pilot</strong><h1>{title}</h1><p>{intro}</p>
<nav><a href="{target}">{cta} →</a><a href="mijn-nmu.html{preview}">Bekijk het dashboard</a></nav>
<small>Gebruik fictieve gegevens. Je kunt een concept maken. Er wordt niets verzonden.</small></section>
<article><div><h2>{h1}</h2><p>{a}</p></div><div><h2>{h2}</h2><p>{b}</p></div></article></main>
<footer><h2>Meer over maakwerk</h2><div>{links.replace(f'<a href="{slug}.html">{title}</a>','')}</div></footer></body></html>'''
    (out/(slug+'.html')).write_text(page)
