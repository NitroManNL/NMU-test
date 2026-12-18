from pathlib import Path
import shutil,tempfile,os,contextlib,io,json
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
out=Path('local/public10')
out.mkdir(exist_ok=True)
# Gebruik uitsluitend de publieke, versiebeheerde assets.
(out/'assets').mkdir(exist_ok=True)
for name in ['language.css','language.js','nmu.css','viewer.js','werkplaats.webp',*(f'drawing{i}.svg' for i in range(4)),*(f'part{i}.js' for i in range(4))]:
    shutil.copyfile(Path('../assets')/name,out/'assets'/name)
js=Path('app.js').read_text()
js=js[:js.index('async function api')] + """
const exampleMode=true;
const examples="""+raw+""";
const manager=location.search.includes('beheer'),maker=!manager&&location.search.includes('fabrikant');
const pilotMessage='Dit is een voorbeeld. Je wijzigingen worden niet bewaard en er wordt niets verstuurd.';
async function api(action){if(action==='state')return examples[manager?2:+maker];throw Error(pilotMessage)}
""" +js[js.index('const logo'):]
js=js.replace('href="/"','href="./"').replace("||/^(verify|invite|reset)\\//.test(route())","").replace("${btn('logout','','Uitloggen')}","<a href=\"./\">Naar NMU</a>")
js=js.replace('<small>Mijn NMU / besloten pilot</small>',"""<div class="pilot"><strong>Mijn NMU · Fictieve gegevens</strong><small>Wissel van rol om de pilot te verkennen. Je wijzigingen worden niet bewaard of verstuurd.</small><div class="rolePicker"><a class="${maker||manager?'':'chosen'}" href="?inkoper#overzicht">Inkoper</a><a class="${maker?'chosen':''}" href="?fabrikant#werk">Fabrikant</a><a class="${manager?'chosen':''}" href="?beheer#beheer">Beheer</a></div></div>""")
assert 'class="rolePicker"' in js
# Zet de primaire actie per voorbeeldrol in de bijbehorende context.
js=js.replace("${link('nieuw','+ Nieuwe aanvraag','btn primary')}", "${manager?link('beheer','Platformbeheer','btn primary'):maker?link('machines','Machinepark','btn primary'):link('nieuw','+ Nieuwe aanvraag','btn primary')}")
assert 'const exampleMode=true;' in js and 'const exampleMode=false;' not in js
assert 'Maak een aanvraag op de website' in js
js=js.replace(' calculate()\n}',""" root.querySelectorAll('input[type=file][name=files],input[type=password],input[type=email]').forEach(x=>x.disabled=true);
 root.querySelectorAll('a[href^="/api/"]').forEach(x=>{x.removeAttribute('href');x.textContent+=' (voorbeeld)'});
 calculate()
}""",1)
js=js.replace('run(e.submitter,()=>submit(e.target))','toast(pilotMessage)').replace("if(b.dataset.do==='award')","if(b.dataset.do){toast(pilotMessage);return}\n if(b.dataset.do==='award')")
js=js[:js.index('// Vernieuw uitsluitend')]+'window.onhashchange=load;load();'
js=js[:js.index('// Accountbeheer is alleen')] + "function accountSecurity(){return ''}\n" + js[js.index('function company(){'):]
js=js.replace('if(result.codes)showCodes(result.codes);','')
assert 'fetch(' not in js and 'pairKey' not in js and '</script' not in js
assert 'toast(pilotMessage)' in js and '()=>submit(e.target)' not in js
assert 'NMU_ACCOUNT_KEY' not in js and 'NMU_STAGE_KEY' not in js
css=Path('app.css').read_text()+'.bar{flex-wrap:wrap}'
page=Path('app.html').read_text()
page=page[:page.index('<link')]+'<style>'+css+'</style></head>'+page[page.index('<body>'):].replace('</body>','<script>'+js+'</script></body>')
language='<link rel="stylesheet" href="assets/language.css"><script defer src="assets/language.js"></script>'
(out/'mijn-nmu.html').write_text(page.replace('</head>',language+'</head>'))

# De homepage van platform-pilot bevat de oorspronkelijke, zelfstandige HTML.
base='https://nitromannl.github.io/NMU-test/'
pages=[
 ('cnc-frezen','CNC-frezen uitbesteden','Van één aluminium prototype tot een serie lagerhuizen. Geef de maten, toleranties en gewenste afwerking door om passende freesbedrijven te vinden.',
 'Omschrijf het werkstuk','Vermeld de buitenmaten, het materiaal en het aantal onderdelen. Geef op de tekening aan welke passingen en oppervlakteruwheid vereist zijn.',
 'Is vijfassig frezen nodig?','Geef aan welke vlakken en hoeken belangrijk zijn. Laat de fabrikant de beste werkwijze kiezen, tenzij vijfassig frezen voor jouw opdracht verplicht is.'),
 ('cnc-draaien','CNC-draaien uitbesteden','Wil je assen, flenzen of bussen laten draaien? Met de diameter, lengte en seriegrootte zoekt NMU naar fabrikanten met geschikte draaibanken.',
 'Welke maten zijn belangrijk?','Noteer de grootste diameter en totale lengte. Geef aan welke schroefdraad en passing nodig zijn en of je een materiaalcertificaat verwacht.',
 'Wat bepaalt de stukprijs?','De fabrikant rekent materiaal, insteltijd en eventuele nabewerkingen mee. Vergelijk daarom naast de prijs per stuk ook de eenmalige kosten voor de hele serie.'),
 ('lasersnijden','Lasersnijden uitbesteden','Wil je onderdelen uit staal, rvs of aluminium laten snijden? Geef per onderdeel de plaatmaat en dikte op. Zo kan NMU geschikte machines selecteren.',
 'Bereid je snijbestand voor','Gebruik bij voorkeur een DXF-bestand op ware grootte met gesloten contouren. Controleer de maateenheid, verwijder dubbele lijnen en vermeld het aantal per onderdeel.',
 'Wanneer vraag je om ontbramen?','Geef aan welke snijranden glad moeten zijn, bijvoorbeeld voor montage. Controleer of ontbramen en de gewenste afwerking in de prijs zitten.'),
 ('plaatbewerking','Plaatbewerking uitbesteden','Laat beugels, afdekkappen of behuizingen maken. Vermeld welke maten na het buigen moeten kloppen, zodat de fabrikant de maakbaarheid kan beoordelen.',
 'Hoe beschrijf je het zetwerk?','Vermeld de plaatdikte, de langste zetlijn, het aantal buigingen en de gewenste binnenradius. Voeg een aanzicht van de gezette vorm toe.',
 'Wat moet de fabrikant weten over de afwerking?','Wil je de onderdelen laten poedercoaten? Vermeld de kleur en structuur en geef aan welke gaten, schroefdraden of contactvlakken vrij van coating moeten blijven.'),
 ('kleine-series','Kleine series laten produceren','Eerst een proefstuk en daarna een serie? Vergelijk de prijs per stuk bij verschillende aantallen en kijk welke kosten je maar één keer betaalt.',
 'Gebruik dezelfde tekening','Gebruik voor alle aantallen dezelfde tekening en materiaalsoort. Vermeld of je eerst een proefstuk wilt laten controleren.',
 'Wat kost een extra serie?','De stukprijs bij 50 onderdelen kan verschillen van die bij 10. Controleer per aantal de instel- en transportkosten. Vraag een nieuwe offerte als je het aantal aanpast.'),
 ('spoedproductie','Spoedproductie in Nederland','Staat een machine stil of komt de montage in gevaar? Kies Express en vermeld wanneer de onderdelen op locatie moeten zijn.',
 'Geef prioriteiten aan','Noteer de uiterste leverdatum, hoeveelheid en toegestane alternatieven. Vermeld of een eerste deellevering helpt.',
 'Is levering gegarandeerd?','Nee. Met Express vraag je om de snelst mogelijke levering. Controleer de leverdatum, transporttijd en eventuele spoedtoeslag in de offerte.'),
 ('machinecapaciteit','Vrije machinecapaciteit benutten','Nog uren vrij tussen twee series? Met NMU Flex kun je werk inplannen voor inkopers die ruimte hebben in hun leverplanning.',
 'Plan je uren met NMU Flex','Kies een bewerking en een productieweek. Geef aan hoeveel uur je vrij hebt en hoeveel stuks je kunt maken. In het rekenvoorbeeld zie je wat een eventuele korting doet met de totaalprijs.',
 'Wanneer zijn uren geboekt?','In de openbare pilot wordt niets geboekt. In Mijn NMU kun je met fictieve gegevens bekijken hoe de planning per machine eruitziet als een inkoper een offerte kiest.'),
 ('opdrachtgevers-vinden','Nieuwe opdrachtgevers vinden als maakbedrijf','Weinig tijd voor marketing? Met één profiel kun je in beeld komen bij inkopers die precies jouw bewerkingen, materialen en seriegroottes zoeken.',
 'Wat zet je in je profiel?','Beschrijf per machine de maximale afmetingen, materialen en nauwkeurigheid. Zo kan NMU je bij een passende aanvraag voorstellen zonder je bedrijfsnaam openbaar te maken.',
 'Hoe meet je het resultaat?','Bekijk in Mijn NMU het voorbeeld van een fabrikant. Je ziet hoeveel aanvragen passen, hoeveel uitnodigingen volgen en welke offertes een opdracht opleveren. De inkoper kiest zelf wie hij uitnodigt.')]
home=Path('../index.html').read_text()
home=home.replace('href="#mijn-nmu">Mijn NMU','href="mijn-nmu.html">Mijn NMU').replace('href="#mijn-nmu" class="account"','href="mijn-nmu.html" class="account"').replace('if(a.hash===location.hash)','if(a.hash&&a.hash===location.hash)')
if 'Open het voorbeeld in Mijn NMU' not in home:
    home=home.replace('<div id="drafts">','<p><a class="link" href="mijn-nmu.html">Naar Mijn NMU →</a></p><div id="drafts">')
home=home.split('<!-- gids:start -->')[0]+home.split('<!-- gids:end -->')[-1] if '<!-- gids:start -->' in home else home
links=''.join(f'<a href="{slug}.html">{title}</a>' for slug,title,*_ in pages)
guide='<details class="guide"><summary>Meer over maakwerk en capaciteit</summary><div>'+links+'</div></details>'
home=home.replace('<div class="row bottom"><span>©','''<!-- gids:start --><style>.guide{margin:24px 0;border-top:1px solid #ffffff36;padding:16px 0}.guide summary{color:white;cursor:pointer;background:transparent}.guide div{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;padding-top:16px}.guide a{color:#dedbf6;font-size:15px}</style>'''+guide+'''<script>
window.addEventListener('load',()=>{
const topic=new URLSearchParams(location.search).get('bewerking');
if(location.hash==='#mijn-nmu' && topic && /^[0-3]$/.test(topic)){
 const sample=document.querySelector('#exampleTech');
 sample.selectedIndex=+topic;
 sample.dispatchEvent(new Event('change',{bubbles:true}));
}
if(location.hash==='#offerte' && topic && /^[0-5]$/.test(topic)){
 const tech=document.querySelector('#tech');
 if(+topic<4)tech.value=['CNC frezen','CNC draaien','Lasersnijden','Plaatbewerking'][+topic];
 tech.dispatchEvent(new Event('change',{bubbles:true}));
 if(+topic===5)document.querySelector('#delivery input').click();
}
})
</script><!-- gids:end --><div class="row bottom"><span>©''')
assert home.count('gids:start')==1
assert 'Vergelijk voorbeeldoffertes →' in home and 'Je aanvraag wordt niet verstuurd.' in home
assert 'href="mijn-nmu.html" class="account"' in home and 'href="#mijn-nmu">Mijn NMU' not in home
(out/'index.html').write_text(home)
logo=next(l for l in home.splitlines() if l.startswith('<a class="brand"')).replace('href="#home"','href="./"')
icon=next(l for l in home.splitlines() if l.startswith('<link rel="icon"'))
for n,(slug,title,intro,h1,a,h2,b) in enumerate(pages):
    maker=n>5
    cta='Probeer NMU Flex' if n==6 else 'Profiel maken' if maker else 'Aanvraag starten'
    target='./#flex-fabrikant' if n==6 else './#aansluiten' if maker else f'./?bewerking={n}#offerte'
    preview=f'./?bewerking={n}#mijn-nmu' if n<4 else 'mijn-nmu.html'+('?fabrikant#flex' if n==6 else '?fabrikant#werk' if maker else '?inkoper#aanvragen')
    label='Voor fabrikanten' if maker else 'Voor opdrachtgevers'
    page=f'''<!doctype html><html lang="nl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
{icon}<title>{title} | Nederlandse Maak Unie</title><link rel="canonical" href="{base}{slug}.html"><meta name="description" content="{intro}">
<style>
*{{box-sizing:border-box}}body{{margin:0;color:#171625;font:17px/1.58 system-ui,sans-serif}}main,header,footer{{width:min(90%,1050px);margin:auto}}
a{{color:#512cd7;text-decoration:none;font-weight:650}}a:hover{{text-decoration:underline}}header,.brand,nav{{display:flex;align-items:center;gap:12px;flex-wrap:wrap}}header{{justify-content:space-between;padding:18px 0;border-bottom:1px solid #e8e7f2}}.brand{{font-size:30px;letter-spacing:-2px;color:#191629}}svg{{color:#5935db}}section{{padding:clamp(34px,6vw,76px) 0}}h1,h2{{letter-spacing:-.05em;line-height:1.08}}h1{{font-size:clamp(38px,6vw,68px);max-width:820px;margin:18px 0}}section p{{max-width:720px;font-size:21px}}p{{color:#565668}}strong{{color:#512cd7}}nav a{{padding:12px 18px;border-radius:12px;background:#f2effe}}nav a:first-child{{background:#5331da;color:white}}small{{display:block;margin-top:15px;color:#656477}}article,footer div{{display:grid;gap:20px;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr))}}article div{{background:#f6f7fb;padding:26px;border-radius:20px}}h2{{margin:0;font-size:26px}}footer{{padding:40px 0}}footer div{{margin-top:20px;font-size:15px}}
</style><link rel="stylesheet" href="assets/nmu.css">{language}</head><body class="guidePage"><header>{logo}<a href="mijn-nmu.html">Mijn NMU →</a></header>
<main><a class="guideBack" href="./">← Terug naar NMU</a><section><div class="story"><strong>{label} &nbsp; / &nbsp; Gratis pilot</strong><h1>{title}</h1><p>{intro}</p>
<nav><a href="{target}">{cta} →</a><a href="{preview}">{'Vergelijk voorbeeldoffertes' if n<4 else 'Bekijk de voorbeeldplanning' if n==6 else 'Bekijk voorbeeldresultaten' if maker else 'Bekijk aanvragen in Mijn NMU'}</a></nav>
<small>{'Probeer de berekening met fictieve gegevens. Er worden geen uren geboekt.' if n==6 else 'Gebruik fictieve gegevens. Je kunt je concept downloaden. Er wordt niets verstuurd.'}</small></div><div class="process photo{[0,1,2,3,1,2,0,3][n]}" aria-hidden="true"></div></section>
<article><div><h2>{h1}</h2><p>{a}</p></div><div><h2>{h2}</h2><p>{b}</p></div></article></main>
<footer><h2>Meer over maakwerk</h2><div>{links.replace(f'<a href="{slug}.html">{title}</a>','')}</div></footer></body></html>'''
    (out/(slug+'.html')).write_text(page)
