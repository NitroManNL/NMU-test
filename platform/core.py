"""Opslag, accounts en lokale koppelingen van de besloten NMU-pilot."""
import vault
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
            initialize_protection(store)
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
    protected = vault.seal(protection_key(s), 'mail:'+user+':'+purpose, link)
    s.add('notifications',person=user,subject=label,body=protected,target='@'+purpose,created=now())

def protection_key(s):
    key = vault.account_key(DATA,s.pg)
    row = s.one('SELECT account_key_id FROM instance_info WHERE id=1')
    if not row or not hmac.compare_digest(vault.key_id(key),row['account_key_id']):
        raise ValueError('De accountsleutel past niet bij deze database.')
    return key


def initialize_protection(s):
    # De transactie omvat ook de eenmalige omzetting van pilot 003.
    if s.one('SELECT id FROM instance_info WHERE id=1'):
        protection_key(s)
        return
    key = vault.account_key(DATA,s.pg,initialize=True)
    s.sql('INSERT INTO instance_info VALUES(1,?,?)',uid(),vault.key_id(key))
    for user in s.many("SELECT id,otp FROM users WHERE otp<>''"):
        check(re.fullmatch('[A-Z2-7]{32}',user['otp']),'Controleer de bestaande 2FA-gegevens.')
        s.sql('UPDATE users SET otp=? WHERE id=?',vault.seal(key,'otp:'+user['id'],user['otp']),user['id'])
    # Eerder verzonden tokens vervallen bij de eerste migratie.
    s.sql('DELETE FROM tokens')
    s.sql("UPDATE notifications SET body='Vervallen', sent=? WHERE target LIKE '@%'",now())


def mail_token(s,row):
    purpose=row['target'][1:]
    token=vault.unseal(protection_key(s),'mail:'+row['person']+':'+purpose,row['body'])
    if s.one('SELECT person FROM tokens WHERE digest=? AND person=? AND purpose=? AND expires>?',
             digest(token),row['person'],purpose,now()):
        return token


def totp_step(secret,code):
    current=now()//30
    for offset in (-1,0,1):
        buf=hmac.digest(base64.b32decode(secret),(current+offset).to_bytes(8,'big'),'sha1')
        i=buf[-1]&15
        value=(int.from_bytes(buf[i:i+4],'big')&0x7fffffff)%1000000
        if hmac.compare_digest(str(value).zfill(6),code if code.isascii() else ''):return current+offset
    return None


def verify_factor(s,u,code,allow_recovery=False):
    if not u['otp']:return 'none'
    user=u['id']
    if allow_recovery and re.fullmatch(r'[0-9A-Fa-f]{5}(-?[0-9A-Fa-f]{5}){3}',code):
        hashed=digest(user+':'+code.replace('-','').lower())
        if s.sql('DELETE FROM recovery_codes WHERE person=? AND digest=?',user,hashed).rowcount:
            return 'recovery'
        return None
    step=totp_step(vault.unseal(protection_key(s),'otp:'+user,u['otp']),code)
    if step is None:return None
    updated=s.sql('''INSERT INTO second_factor_usage VALUES(?,?) ON CONFLICT(person) DO UPDATE
        SET last_step=excluded.last_step WHERE second_factor_usage.last_step<excluded.last_step''',user,step)
    return 'totp' if updated.rowcount else None


def recovery_active(s,cookie):
    return bool(s.one('SELECT 1 FROM recovery_sessions WHERE session_digest=? AND expires>?',digest(cookie),now()))


def issue_codes(s,user):
    s.sql('DELETE FROM recovery_codes WHERE person=?',user)
    codes=[]
    for _ in range(8):
        raw=secrets.token_hex(10)
        s.sql('INSERT INTO recovery_codes VALUES(?,?)',user,digest(user+':'+raw))
        codes.append('-'.join(raw[i:i+5] for i in range(0,20,5)))
    return codes


def account_change(s,u,action,d,cookie):
    user=u['id']
    stored=u['password']
    require(hmac.compare_digest(password(field(d,'current',128),stored.split(':')[0]),stored),
            'Controleer je huidige wachtwoord.',403)
    result={}
    if action=='change_password':
        check(verify_factor(s,u,field(d,'code',6,True)),'Controleer je verificatiecode.')
        value=field(d,'newPassword',128)
        check(value!=field(d,'current',128),'Kies een nieuw wachtwoord.')
        s.sql('UPDATE users SET password=? WHERE id=?',password(value),user)
        subject='Wachtwoord gewijzigd'
    elif action=='refresh_codes':
        require(u['otp'] and verify_factor(s,u,field(d,'code',6)),'Controleer je verificatiecode.')
        result['codes']=issue_codes(s,user)
        subject='Nieuwe herstelcodes aangemaakt'
    else:
        key=field(d,'key',32,True)
        if key:
            require(not u['otp'] or recovery_active(s,cookie),'Gebruik een herstelcode om de app opnieuw te koppelen.')
            check(re.fullmatch('[A-Z2-7]{32}',key))
            step=totp_step(key,field(d,'code',6))
            check(step is not None,'Controleer de code van je nieuwe app.')
            s.sql('DELETE FROM second_factor_usage WHERE person=?',user)
            s.sql('INSERT INTO second_factor_usage VALUES(?,?)',user,step)
            s.sql('UPDATE users SET otp=? WHERE id=?',vault.seal(protection_key(s),'otp:'+user,key),user)
            result['codes']=issue_codes(s,user)
            subject='Verificatie-app gekoppeld'
        else:
            require(u['otp'] and verify_factor(s,u,field(d,'code',6)),'Controleer je verificatiecode.')
            s.sql("UPDATE users SET otp='' WHERE id=?",user)
            s.sql('DELETE FROM recovery_codes WHERE person=?',user)
            s.sql('DELETE FROM second_factor_usage WHERE person=?',user)
            subject='Tweestapsverificatie uitgeschakeld'
    s.sql('DELETE FROM tokens WHERE person=?',user)
    s.sql("UPDATE notifications SET sent=?,body='Vervallen' WHERE person=? AND target LIKE '@%' AND sent IS NULL",now(),user)
    audit(s,u,action,user)
    s.add('notifications',person=user,subject=subject,body='Was jij dit niet? Neem contact op met technische ondersteuning.',target='bedrijf',created=now())
    result['session']=ticket(s,user,'session',43200)
    return result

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
    factor = (ok and u and u['verified'] and u['active'] and s.get('companies',u['company'])['active']
              and verify_factor(s,u,field(d,'code',24,True),allow_recovery=True))
    require(factor,'Controleer je account, wachtwoord en eventuele verificatie- of herstelcode.',401)
    audit(s,u,'login',u['company'])
    session=ticket(s,u['id'],'session',43200)
    if factor=='recovery':
        s.sql('INSERT INTO recovery_sessions VALUES(?,?)',digest(session),now()+600)
        s.add('notifications',person=u['id'],subject='Herstelcode gebruikt',
              body='Koppel je nieuwe verificatie-app bij Bedrijf en team.',target='bedrijf',created=now())
    return {'session':session,'recovered':factor=='recovery'}
