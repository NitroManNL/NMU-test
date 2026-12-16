"""Opslag, accounts en lokale koppelingen van de besloten NMU-pilot."""
import base64, hashlib, hmac, os, re, secrets, sqlite3, time
from pathlib import Path
from contextlib import contextmanager
from datetime import datetime, date, timedelta
from zoneinfo import ZoneInfo
from fastapi import HTTPException

ROOT = Path(__file__).resolve().parent
DATA = Path(os.getenv('NMU_DATA', ROOT/'local'))
ZONE = ZoneInfo('Europe/Amsterdam')
TECH = ['CNC frezen','CNC draaien','Lasersnijden','Plaatbewerking']
METALS = ['Staal','Rvs','Aluminium','Messing','Koper','Kunststof','Titanium']
def now(): return int(time.time())
def today(): return datetime.now(ZONE).date()
def uid(): return secrets.token_hex(12)
def require(test, msg='Geen toegang tot dit onderdeel.', status=403):
    if not test: raise HTTPException(status,msg)
def check(test,msg='Controleer de ingevulde gegevens.'):
    require(test,msg,422)
def field(d,k,n=100,optional=False):
    v=d.get(k,'')
    check(isinstance(v,str) and (optional or v.strip()) and len(v)<=n and '\x00' not in v)
    return v.strip()
def number(d,k,low=1,high=1000000):
    v=str(d.get(k,''))
    check(re.fullmatch('[0-9]{1,12}',v) and low<=int(v)<=high, f'Vul een geheel getal van {low} tot {high} in.')
    return int(v)
def day(d,k):
    v=field(d,k)
    try: result=date.fromisoformat(v)
    except ValueError: check(False,'Ongeldige datum.')
    check(result.isoformat()==v and result>=today(),'Kies vandaag of een latere datum.')
    return v
def mailaddress(d):
    v=field(d,'email',254).lower()
    check(re.fullmatch(r'[^\s@<>]+@[^\s@<>]+\.[^\s@<>]+',v),'Controleer je e-mailadres.')
    return v

class Store:
    def __init__(self,conn,pg): self.conn,self.pg=conn,pg
    def sql(self,q,*values): return self.conn.execute(q.replace('%','%%').replace('?','%s') if self.pg else q,values)
    def many(self,q,*values): return [dict(r) for r in self.sql(q,*values)]
    def one(self,q,*values):
        r=self.sql(q,*values).fetchone()
        return dict(r) if r else None
    def get(self,table,key):
        row=self.one(f'SELECT * FROM {table} WHERE id=?',key)
        require(row)
        return row
    def add(self,table,**kw):
        ident=uid()
        self.sql(f"INSERT INTO {table}(id,{','.join(kw)}) VALUES(?{',?'*len(kw)})",ident,*kw.values())
        return ident

@contextmanager
def db(init=False,write=True):
    url=os.getenv('NMU_DATABASE_URL')
    if url:
        import psycopg
        from psycopg.rows import dict_row
        conn=psycopg.connect(url,row_factory=dict_row)
    else:
        DATA.mkdir(mode=0o700,parents=True,exist_ok=True)
        conn=sqlite3.connect(DATA/'pilot.sqlite',timeout=15)
        conn.row_factory=sqlite3.Row
        conn.execute('PRAGMA foreign_keys=ON')
    store=Store(conn,bool(url))
    try:
        if write:
            if url: store.sql('SELECT pg_advisory_xact_lock(64289011)')
            else: store.sql('BEGIN IMMEDIATE')
        if init:
            for stmt in (ROOT/'schema.sql').read_text().split(';'):
                if stmt.strip():store.sql(stmt)
        yield store
        conn.commit()
    finally: conn.close()

def digest(v):return hashlib.sha256(v.encode()).hexdigest()
def password(p,salt=None):
    check(12<=len(p)<=128,'Gebruik een wachtwoord van 12 tot 128 tekens.')
    salt=salt or secrets.token_hex(16)
    return salt+':'+hashlib.scrypt(p.encode(),salt=bytes.fromhex(salt),n=2**15,r=8,p=3,maxmem=67108864).hex()
def ticket(s,user,purpose,ttl):
    v=secrets.token_urlsafe(32)
    s.sql('DELETE FROM tokens WHERE expires<=? OR (person=? AND purpose=?)',now(),user,purpose)
    s.sql('INSERT INTO tokens VALUES(?,?,?,?)',digest(v),user,purpose,now()+ttl)
    return v
def resolve(s,v,purpose):
    u=s.one('''SELECT u.* FROM users u JOIN companies c ON u.company=c.id JOIN tokens t ON t.person=u.id
      WHERE t.digest=? AND t.purpose=? AND t.expires>? AND u.active=1 AND c.active=1''',digest(v),purpose,now())
    require(u,'Log opnieuw in of vraag een nieuwe link aan.',401)
    return u
def audit(s,u,action,target):
    s.add('events',actor=u['id'] if u else None,action=action,target=target,created=now())
def notify(s,company,subject,body,target='',key=None):
    for person in s.many('SELECT id FROM users WHERE company=? AND active=1 AND verified=1',company):
        ref=(key+person['id']) if key else None
        if ref and s.one('SELECT id FROM notifications WHERE dedup=?',ref):continue
        s.add('notifications',person=person['id'],subject=subject,body=body,target=target,created=now(),dedup=ref)
def invite_mail(s,user,purpose):
    # Lokale postbus is uitsluitend via de terminal van de ontwikkelaar te openen.
    link=ticket(s,user,purpose,1800)
    label={'verify':'Bevestig je e-mailadres','reset':'Kies een nieuw wachtwoord','invite':'Activeer je teamaccount'}[purpose]
    s.sql('UPDATE notifications SET body=?, sent=? WHERE person=? AND target=? AND sent IS NULL', 'Vervallen',now(),user,'@'+purpose)
    s.add('notifications',person=user,subject=label,body=link,target='@'+purpose,created=now())

def otp_ok(secret,code):
    if not secret: return True
    for offset in (-1,0,1):
        buf=hmac.digest(base64.b32decode(secret),(now()//30+offset).to_bytes(8,'big'),'sha1')
        i=buf[-1]&15
        value=(int.from_bytes(buf[i:i+4],'big')&0x7fffffff)%1000000
        if hmac.compare_digest(str(value).zfill(6),code if code.isascii() else ''):return True
    return False

def auth(s,action,d):
    if action=='activate':
        purpose=field(d,'purpose')
        check(purpose in ('verify','reset','invite'))
        u=resolve(s,field(d,'token'),purpose)
        if purpose!='verify':
            if purpose=='invite':check(d.get('terms') is True,'Accepteer de pilotafspraken.')
            s.sql('UPDATE users SET password=?,accepted=? WHERE id=?',password(field(d,'password',128)),now(),u['id'])
        s.sql('UPDATE users SET verified=1 WHERE id=?',u['id'])
        s.sql('DELETE FROM tokens WHERE person=?',u['id'])
        s.sql("UPDATE notifications SET body='Gebruikt',sent=? WHERE person=? AND target LIKE '@%'",now(),u['id'])
        audit(s,u,purpose,u['company'])
        return {'message':'Account bijgewerkt. Je kunt nu inloggen.'}
    email=mailaddress(d)
    u=s.one('SELECT * FROM users WHERE email=?',email)
    if action=='register':
        kvk=field(d,'kvk')
        check(re.fullmatch('[0-9]{8}',kvk),'Een KVK-nummer bestaat uit acht cijfers.')
        check(d.get('terms') is True,'Accepteer de pilotafspraken.')
        check(not u and not s.one('SELECT id FROM companies WHERE kvk=?',kvk),'Account of bedrijf al bekend. Vraag een uitnodiging aan de beheerder.')
        c=s.add('companies',name=field(d,'business'),kvk=kvk,created=now(),available=0)
        user=s.add('users',company=c,name=field(d,'name'),email=email,password=password(field(d,'password',128)),role='owner',accepted=now())
        invite_mail(s,user,'verify')
        audit(s,{'id':user},action,c)
        return {'message':'Open de activatielink in de lokale testpostbus.'}
    if action=='forgot':
        if u and u['active']:invite_mail(s,u['id'],'reset' if u['verified'] else ('invite' if u['role']=='member' else 'verify'))
        return {'message':'Bij een bekend adres staat een link in de testpostbus.'}
    check(action=='login')
    pw=field(d,'password',128)
    stored=u['password'] if u and ':' in u['password'] else '00'*16+':-'
    ok=hmac.compare_digest(password(pw,stored.split(':')[0]),stored)
    require(ok and u and u['verified'] and u['active'] and s.get('companies',u['company'])['active'] and otp_ok(u['otp'],field(d,'code',6,True)),'Controleer je account, activatie, wachtwoord en eventuele 2FA-code.',401)
    audit(s,u,'login',u['company'])
    return {'session':ticket(s,u['id'],'session',43200)}
