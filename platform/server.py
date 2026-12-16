"""Start lokaal met python server.py. Externe koppelingen staan standaard uit."""
from market import *
from fastapi import FastAPI, Request, Response
from fastapi.responses import FileResponse,HTMLResponse
from contextlib import asynccontextmanager
from collections import deque
import asyncio,json,sys,uvicorn

ORIGIN=os.getenv('NMU_ORIGIN','http://127.0.0.1:8123')
@asynccontextmanager
async def startup(app):
    with db(init=True):pass
    yield
app=FastAPI(lifespan=startup,docs_url=None,redoc_url=None,openapi_url=None)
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
    # Zet de publieksknoppen naar de applicatie, met de gekozen techniek en planning.
    bridge="""<script>
    document.addEventListener('click',e=>{
      const a=e.target.closest('a,button');
      if(!a)return;
      if(a.id==='uploadNow'||a.matches('a[href="/app#nieuw"],a[data-tech],a[data-mode]')){
        e.preventDefault();e.stopImmediatePropagation();
        const q=new URLSearchParams();
        if(a.dataset.tech)q.set('tech',['CNC frezen','CNC draaien','Lasersnijden','Plaatbewerking'][+a.dataset.tech]||'');
        if(a.dataset.mode){
          q.set('tech',document.getElementById('activeTech').textContent);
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
    with db(write=False) as s:return snapshot(s,session(s,req))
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
        return dict(id=change(s,u,action,d))
@app.post('/api/{action}')
async def post(action:str,req:Request,res:Response):
    if action in ('login','activate','forgot','register','otp'):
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
def outbox(s,send=False):
    import smtplib,ssl
    from email.message import EmailMessage
    for row in s.many('SELECT n.*,u.email FROM notifications n JOIN users u ON u.id=n.person JOIN companies c ON u.company=c.id WHERE sent IS NULL AND u.active=1 AND c.active=1 ORDER BY n.created'):
        special=row['target'].startswith('@')
        if special and not s.one('SELECT person FROM tokens WHERE digest=? AND expires>?',digest(row['body']),now()):continue
        path=(row['target'][1:]+'/'+row['body']) if special else row['target']
        text=('Open deze link binnen 30 minuten.' if special else row['body'])+'\n'+ORIGIN+'/app#'+path
        if not send:
            print(row['email'],row['subject'],text)
            continue
        check(ORIGIN.startswith('https://'))
        msg=EmailMessage()
        msg['Subject']='NMU · '+row['subject']
        msg['From']=os.environ['SMTP_FROM']
        msg['To']=row['email']
        msg.set_content(text)
        with smtplib.SMTP_SSL(os.environ['SMTP_HOST'],465,context=ssl.create_default_context(),timeout=10) as smtp:
            smtp.login(os.environ['SMTP_USER'],os.environ['SMTP_PASSWORD'])
            smtp.send_message(msg)
        s.sql('UPDATE notifications SET sent=?,body=? WHERE id=?',now(),'' if special else row['body'],row['id'])

if __name__=='__main__':
    cmd=sys.argv[1] if len(sys.argv)>1 else 'run'
    with db(init=True) as s:
        if cmd=='admin':
            check(s.sql("UPDATE users SET role='admin' WHERE email=? AND verified=1",sys.argv[2].lower()).rowcount==1,'Account niet gevonden')
        elif cmd=='reminders':reminders(s)
        elif cmd in ('mail','send'):outbox(s,cmd=='send')
    if cmd=='run':uvicorn.run(app,host='127.0.0.1',port=8123,access_log=False)
