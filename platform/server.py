"""Start lokaal met python server.py. Externe koppelingen staan standaard uit."""
from market import *
from fastapi import FastAPI, Request, Response
from fastapi.responses import FileResponse,HTMLResponse
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
from collections import deque
import backup,delivery
import asyncio,json,sys,uvicorn,logging,re
from contextlib import suppress

ORIGIN=os.getenv('NMU_ORIGIN','http://127.0.0.1:8123')
@asynccontextmanager
async def startup(app):
    with db(init=True):pass
    tasks=[asyncio.create_task(maintenance_loop())]
    if os.getenv('NMU_MAIL_AUTOMATIC')=='1':
        tasks.append(asyncio.create_task(dispatch_loop()))
    try:yield
    finally:
        for task in tasks:task.cancel()
        for task in tasks:
            with suppress(asyncio.CancelledError):await task

async def dispatch_loop():
    while True:
        try:await asyncio.to_thread(delivery.process,ORIGIN)
        except Exception:logging.error('Controleer de uitgaande post en de serverconfiguratie.')
        await asyncio.sleep(60)

def maintenance():
    with db() as s:reminders(s)

async def maintenance_loop():
    while True:
        try:await asyncio.to_thread(maintenance)
        except Exception:logging.exception('Onderhoud NMU mislukt')
        try:await asyncio.to_thread(backup.daily)
        except Exception:logging.error('Controle van het NMU-archief is mislukt. Controleer sleutels en opslag.')
        await asyncio.sleep(900)

app=FastAPI(lifespan=startup,docs_url=None,redoc_url=None,openapi_url=None)
app.mount('/assets',StaticFiles(directory=ROOT.parent/'assets'),name='assets')
attempts={}
@app.middleware('http')
async def guard(req:Request,call):
    if req.method=='POST' and (req.headers.get('origin')!=ORIGIN or req.headers.get('content-type','')!='application/json'):
        return Response(status_code=403)
    result=await call(req)
    result.headers.update({'Cache-Control':'no-store','X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer',
       'Content-Security-Policy':"default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; font-src 'self' data:; script-src 'self'"+(" 'unsafe-inline'" if req.url.path=='/' else '')+"; object-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'"})
    return result
@app.get('/')
def home():
    f=ROOT.parent/'index.html'
    if not f.exists():return FileResponse(ROOT/'app.html')
    s=f.read_text()
    for before,after in [('#mijn-nmu','/app'),('#offerte','/app#nieuw'),('#aansluiten','/app#registreren')]:
        s=s.replace('href="'+before+'"','href="'+after+'"')
    # De openbare site werkt zonder opslag. Gebruik vaste tekstsleutels voor de besloten pilot.
    pilot_copy={
        'drawing': 'Tekening toevoegen',
        'hero': 'Besloten pilot · Gebruik alleen fictieve gegevens en testbestanden.',
        'sample': '<a href="/app#aanvragen">Bekijk je aanvragen →</a>',
        'other': '<a class="link" href="#vragen">Welke bewerkingen doen mee? →</a>',
        'compare': 'Bekijk je aanvragen',
        'save': 'Naar mijn planning',
        'capacity': 'Controleer je aanbod en bevestig het in je planning.',
        'flexcompare': 'Bekijk je aanvragen',
        'test': 'Maak een testaccount aan, nodig fabrikanten uit en vergelijk offertes. De pilot bewaart je gegevens en bijlagen op de server. Gebruik alleen fictieve gegevens.',
        'storage': 'Bewaar je concept in Mijn NMU om later verder te gaan. Alleen leden van je bedrijf met de juiste toegang kunnen je concept bekijken.',
        'roles': 'Ja. Je kunt als bedrijf werk uitbesteden en je eigen machines en bewerkingen toevoegen om ook uitnodigingen te ontvangen.',
        'privacy': 'De pilot bewaart testbestanden op de server. Jij kiest wie je uitnodigt. Vraag je om geheimhouding, dan moet de fabrikant die eerst bevestigen om de bestanden te bekijken. Gebruik alleen fictieve bestanden.',
        'offers': 'Je kunt maximaal vijf fabrikanten uitnodigen. Iedere fabrikant beslist zelf of hij een offerte uitbrengt. Het aantal reacties kan dus verschillen.',
        'buyer': 'Maak een testaanvraag, nodig fabrikanten uit en vergelijk offertes.',
        'maker': 'Maak je profiel en bekijk uitnodigingen voor werk dat bij je bedrijf past.',
        'pilot': 'Gebruik fictieve gegevens. Je testaanvragen en bijlagen worden op de pilotserver bewaard.',
        'footer': 'Besloten pilot · Gebruik alleen fictieve gegevens.',
    }
    s=re.sub(r'<!--pilot:([a-z]+)-->.*?<!--/pilot-->',lambda m:pilot_copy[m[1]],s,flags=re.S)
    bridge="""<script>
    const pilotRoutes={'#offerte':'nieuw','#aansluiten':'registreren','#mijn-nmu':'overzicht'};
    function goToAccount(){
      if(Object.hasOwn(pilotRoutes,location.hash))location.replace('/app#'+pilotRoutes[location.hash])
    }
    goToAccount();addEventListener('hashchange',goToAccount);
    document.addEventListener('drop',e=>{
      if(e.target.closest('#uploadNow')){e.preventDefault();e.stopImmediatePropagation();location.href='/app#nieuw'}
    },true);
    document.addEventListener('click',e=>{
      const a=e.target.closest('a,button');
      if(!a)return;
      if(a.id==='saveFlex'){
        e.preventDefault();e.stopImmediatePropagation();
        const q=new URLSearchParams({tech:document.getElementById('activeTech').dataset.tech,
          hours:document.getElementById('hours').value,discount:document.getElementById('discount').value,
          offset:document.getElementById('flexWeek').selectedIndex,pieces:document.getElementById('pieces').value});
        location.href='/app?'+q+'#flex';return
      }
      if(a.id==='uploadNow'||a.matches('a[href="/app#nieuw"],a[data-tech],a[data-mode]')){
        e.preventDefault();e.stopImmediatePropagation();
        const q=new URLSearchParams();
        if(a.dataset.tech)q.set('tech',['CNC frezen','CNC draaien','Lasersnijden','Plaatbewerking'][+a.dataset.tech]||'');
        if(a.dataset.mode){
          q.set('tech',document.getElementById('activeTech').dataset.tech);
          q.set('plan',['Express','Standard','Flex'][+a.dataset.mode]);
        }
        location.href='/app?'+q+'#nieuw';
      }
    },true);
    </script>"""
    return HTMLResponse(s.replace('</body>',bridge+'</body>'))
@app.get('/app')
def frontend():return FileResponse(ROOT/'app.html')
@app.get('/app.js')
def script():return FileResponse(ROOT/'app.js',media_type='text/javascript')
@app.get('/app.css')
def style():return FileResponse(ROOT/'app.css')
def session(s,req):return resolve(s,req.cookies.get('nmu',''),'session')
@app.get('/api/state')
def state(req:Request):
    with db(write=False) as s:
        value=snapshot(s,session(s,req))
        if 'admin' in value:
            value['admin']['archive']=backup.backup_status(s)
            value['admin']['delivery']=dict(delivery.metrics(s),automatic=os.getenv('NMU_MAIL_AUTOMATIC')=='1',
                                           configured=delivery.configured(ORIGIN))
        value['recovered']=recovery_active(s,req.cookies.get('nmu',''))
        return value
@app.get('/api/file/{ident}')
def download(ident:str,req:Request):
    with db() as s:content,ext=drawing(s,session(s,req),ident)
    return Response(content,media_type='application/octet-stream',headers={'Content-Disposition':f'attachment; filename="NMU-{ident}.{ext}"'})
def execute(action,d,cookie):
    with db() as s:
        if action in ('register','activate','login','forgot'):return auth(s,action,d)
        if action=='logout':
            s.sql('DELETE FROM tokens WHERE digest=?',digest(cookie))
            return {}
        u=resolve(s,cookie,'session')
        if action in ('otp','refresh_codes','change_password'):return account_change(s,u,action,d,cookie)
        return dict(id=change(s,u,action,d))
@app.post('/api/{action}')
async def post(action:str,req:Request,res:Response):
    if action in ('login','activate','forgot','register','otp','refresh_codes','change_password'):
        attempts_for=attempts.setdefault(req.client.host,deque())
        while attempts_for and attempts_for[0]<now()-300:attempts_for.popleft()
        require(len(attempts_for)<25,'Te veel pogingen. Probeer het over vijf minuten.',429)
        attempts_for.append(now())
    buf=bytearray()
    async for chunk in req.stream():
        require(len(buf)+len(chunk)<=30000000,'Bestanden te groot. Maximaal 20 MB samen.',413)
        buf.extend(chunk)
    try:d=json.loads(buf)
    except (ValueError,RecursionError):check(False)
    check(isinstance(d,dict))
    result=await asyncio.to_thread(execute,action,d,req.cookies.get('nmu',''))
    if 'session' in result:res.set_cookie('nmu',result.pop('session'),httponly=True,secure=ORIGIN.startswith('https:'),samesite='strict',max_age=43200)
    if action=='logout':res.delete_cookie('nmu')
    return result

def reminders(s):
    summaries(s)
    # Alleen suggesties. Zonder een keuze van de koper krijgt niemand toegang.
    for r in s.many("SELECT * FROM requests WHERE state IN ('open','draft')"):
        if r['deadline']<today().isoformat():
            s.sql("UPDATE requests SET state='closed' WHERE id=?",r['id'])
            notify(s,r['buyer'],'Aanvraag verlopen','Maak indien gewenst een herhaalaanvraag.',r['id'])
            for inv in s.many('SELECT supplier FROM invitations WHERE request=? AND sent IS NOT NULL',r['id']):
                notify(s,inv['supplier'],'Aanvraag verlopen','De termijn is verstreken.','werk')
            continue
        refresh(s,r)
        if r['state']=='open' and now()-r['created']>=48*3600 and not s.one('SELECT b.id FROM bids b JOIN invitations i ON b.invitation=i.id WHERE i.request=?',r['id']):
            notify(s,r['buyer'],'Nog geen offertes','Bekijk je aanvraag en eventuele andere voorstellen.',r['id'],'nobids'+r['id'])
    for o in s.many("SELECT * FROM orders WHERE state='done' AND rating IS NULL"):
        notify(s,s.get('requests',o['request'])['buyer'],'Hoe verliep de levering?','Beoordeel de uitgevoerde opdracht.',o['request'],'rating'+o['id'])
    for task in s.many("SELECT id,company FROM machines WHERE active=1"):
        for f in s.many("SELECT id FROM capacity WHERE machine=? AND state='open' AND week=?",task['id'],(today()+timedelta(days=1)).isoformat()):
            notify(s,task['company'],'Productieweek begint morgen','Controleer de resterende vrije uren.','flex','week'+f['id'])
    s.sql('DELETE FROM tokens WHERE expires<=?',now())
    s.sql("UPDATE notifications SET body='Vervallen',sent=? WHERE target LIKE '@%' AND created<=? AND sent IS NULL",now(),now()-1800)
    for r in s.many("SELECT * FROM requests WHERE state='open'"):
        for i in s.many('SELECT * FROM invitations WHERE request=? AND sent IS NOT NULL AND declined=0',r['id']):
            bid=s.one('SELECT * FROM bids WHERE invitation=?',i['id'])
            if not bid and now()-i['sent']>86400 and r['deadline']>=today().isoformat():
                notify(s,i['supplier'],'Herinnering','Er staat nog een uitnodiging open.',r['id'],'invite'+i['id'])
            if bid and bid['valid']==(today()+timedelta(days=1)).isoformat():
                notify(s,r['buyer'],'Offerte verloopt morgen','Vergelijk je offertes.',r['id'],'expire'+bid['id'])
    for f in s.many("SELECT f.*,m.company FROM capacity f JOIN machines m ON m.id=f.machine WHERE f.state='open' AND week<?",today().isoformat()):
        s.sql("UPDATE capacity SET state='closed' WHERE id=?",f['id'])
        notify(s,f['company'],'Productieweek voorbij','Controleer de volgende weken.','flex')
    for o in s.many("SELECT o.*,i.supplier,b.delivery FROM orders o JOIN bids b ON b.id=o.bid JOIN invitations i ON i.id=b.invitation WHERE o.state IN ('confirmed','production')"):
        if o['delivery']==(today()+timedelta(days=1)).isoformat():
            notify(s,o['supplier'],'Levering morgen','Controleer de orderstatus.',o['request'],'delivery'+o['id'])
if __name__=='__main__':
    cmd=sys.argv[1] if len(sys.argv)>1 else 'run'
    with db(init=True) as s:
        if cmd=='admin':
            check(s.sql("UPDATE users SET role='admin' WHERE email=? AND verified=1",sys.argv[2].lower()).rowcount==1,'Account niet gevonden')
        elif cmd=='reminders':reminders(s)
        elif cmd=='mail':delivery.preview(s,ORIGIN)
    if cmd=='send':print('Aangenomen door mailserver',delivery.process(ORIGIN))
    if cmd=='run':uvicorn.run(app,host='127.0.0.1',port=8123,access_log=False)
