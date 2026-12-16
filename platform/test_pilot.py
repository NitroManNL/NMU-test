import os,tempfile,unittest
from pathlib import Path
from fastapi.testclient import TestClient
import core,server
from core import db,today,timedelta,TECH

class Pilot(unittest.TestCase):
 def setUp(self):
    from unittest.mock import patch
    self.enterContext(patch.dict(os.environ, NMU_ACCOUNT_KEY_FILE='', NMU_BACKUP_DIR='', NMU_BACKUP_KEY_FILE=''))
    self.tmp=tempfile.TemporaryDirectory()
    self.addCleanup(self.tmp.cleanup)
    old=core.DATA
    core.DATA=Path(self.tmp.name)
    self.addCleanup(setattr,core,'DATA',old)
    self.assertFalse(os.getenv('NMU_DATABASE_URL'),'Gebruik een geïsoleerde lokale testdatabase.')
    if os.getenv('NMU_PG_TEST')=='1':
        self.postgres_fixture()
    with db(init=True):pass
    server.attempts.clear()
    self.a,self.b,self.c,self.d=[self.account(i) for i in range(4)]
    server.attempts.clear() # Fixtureverkeer telt niet mee voor het te testen gebruikerspad.
    self.week=today()+timedelta(days=7-today().weekday())
    self.date=(self.week+timedelta(days=7)).isoformat()

 def postgres_fixture(self):
    import psycopg
    from psycopg import sql
    from psycopg.conninfo import make_conninfo
    # Alleen de tijdelijke testservice. Nooit de URL van de applicatie overnemen.
    url=make_conninfo(host='testdb',dbname='nmu_test',user='nmu_test',
                      password=os.environ['NMU_TEST_KEY'],connect_timeout=5)
    name='test_'+core.uid()
    conn=psycopg.connect(url,autocommit=True)
    self.addCleanup(conn.close)
    self.assertEqual(conn.execute("SHOW is_superuser").fetchone()[0],'off')
    conn.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(name)))
    self.addCleanup(conn.execute,sql.SQL("DROP SCHEMA {} CASCADE").format(sql.Identifier(name)))
    os.environ['NMU_DATABASE_URL']=make_conninfo(url,options='-c search_path='+name)
    self.addCleanup(os.environ.pop,'NMU_DATABASE_URL')

 def api(self,client,action,status=200,**body):
    r=client.post('/api/'+action,json=body)
    self.assertEqual(r.status_code,status,(action,r.text))
    return r.json().get('id')
 def state(self,x):return x.get('/api/state').json()
 def account(self,i):
    client=TestClient(server.app,headers={'origin':server.ORIGIN})
    email=f'test{i}@example.invalid'
    data=dict(email=email,password='Tijdelijk-12345')
    self.api(client,'register',**data,name='Tester',business='Fictief '+str(i),kvk=str(12345678+i),terms=True)
    self.api(client,'login',401,**data)
    with db() as s:
        token=core.mail_token(s,s.one("SELECT * FROM notifications WHERE person=(SELECT id FROM users WHERE email=?)",email))
    self.api(client,'activate',purpose='verify',token=token)
    self.api(client,'activate',401,purpose='verify',token=token)
    self.api(client,'login',**data)
    return client

 def machine(self,x,t):
    key=self.api(x,'machine',name='Machine',tech=t,materials=['Staal'],minimum=1,maximum=500,x=3000,y=1200,z=600)
    self.activate_shop(x)
    return key
 def activate_shop(self,x):
    info=self.state(x)['company']
    if not info['available']:self.api(x,'profile',name=info['name'],town='Breda',lead=5,available=True)
 def request(self,t,thickness=200):
    p=dict(item='Plaat',revision='B',qty=10,tech=t,material='Staal',x=100,y=200,z=thickness,files=[dict(ext='pdf',data='dGVzdA==')])
    return self.api(self.a,'new',parts=[p,dict(p,item='Beugel',qty=5)],title='Project',cert='',planning='Flex',deadline=self.date,nda=True)
 def row(self,x,key):
    return next(r for r in self.state(x)['requests'] if r['id']==key)
 def test_market(self):
    machine=self.machine(self.b,TECH[2]);self.machine(self.c,TECH[2])
    f=self.api(self.b,'capacity',machine=machine,week=self.week.isoformat(),hours=16,discount=1000)
    self.api(self.b,'capacity',422,machine=machine,week=self.week.isoformat(),hours=16,discount=0)
    self.assertEqual(self.row(self.a,self.request(TECH[2],700))['offers'],[])
    choices=[]
    for run in range(2):
        key=self.request(TECH[2]);r=self.row(self.a,key)
        self.assertEqual(len(r['offers']),2)
        file='/api/file/'+r['parts'][0]['files'][0]['id']
        self.assertEqual(self.b.get(file).status_code,403)
        self.api(self.a,'send',id=key,invites=[i['id'] for i in r['offers']])
        self.assertNotIn('buyer',self.row(self.b,key))
        self.assertEqual(self.b.get(file).status_code,403)
        self.assertEqual(self.d.get(file).status_code,403)
        for x in [self.b,self.c]:
            i=self.row(x,key)['offers'][0]['id']
            self.api(self.d,'nda',403,id=i)
            self.api(x,'nda',id=i)
            self.assertEqual(x.get(file).content,b'test')
            self.api(x,'message',id=i,body='Vraag')
            self.api(x,'bid',id=i,units={p['id']:1000 for p in r['parts']},setup=1000,shipping=1000,capacity=f if x==self.b else '',delivery=self.date,valid=self.week.isoformat())
            if x==self.b:choices.append(i)
            if x==self.b:
                bid=self.row(x,key)['offers'][0]['bid']['id']
                self.api(self.a,'bookmark',id=bid)
                self.api(self.d,'bookmark',403,id=bid)
        self.assertEqual(len(self.row(self.c,key)['offers']),1)
        self.assertNotIn('contact',self.row(self.a,key))
        self.assertEqual(self.row(self.b,key)['offers'][0]['bid']['total'],15300)
    self.api(self.d,'award',403,id=choices[0])
    self.api(self.a,'award',id=choices[0])
    self.api(self.a,'award',403,id=choices[0])
    self.api(self.a,'award',422,id=choices[1])
    order=next(r for r in self.state(self.a)['requests'] if r['order'])
    self.assertEqual(order['contact']['name'],'Fictief 1')
    oid=order['order']['id']
    self.api(self.a,'advance',403,id=oid)
    for x in [self.b,self.b,self.a]:self.api(x,'advance',id=oid)
    self.api(self.a,'review',id=oid,rating=5,review='Top')
    self.api(self.a,'review',403,id=oid,rating=5,review='Top')
    self.assertEqual(self.row(self.b,order['id'])['order']['rating'],5)
 def test_all_methods(self):
    for tech in TECH:
        self.machine(self.b,tech)
        self.assertEqual(len(self.row(self.a,self.request(tech))['offers']),1)
    self.api(self.a,'toggleCompany',403,id=self.state(self.b)['company']['id'])
    self.api(self.b,'profile',name='Pauze',available=False)
    self.assertFalse(self.row(self.a,self.request(TECH[0]))['offers'])
    self.api(self.a,'logout')
    self.assertEqual(self.a.get('/api/state').status_code,401)
 def test_team(self):
    self.api(self.a,'team',email='team@example.invalid',name='Collega')
    with db() as s:
        token=core.mail_token(s,s.one("SELECT * FROM notifications WHERE target='@invite'"))
    self.api(self.d,'activate',purpose='invite',token=token,password='Eenlangwachtwoord',terms=True)
    self.api(self.d,'login',email='team@example.invalid',password='Eenlangwachtwoord')
    self.api(self.d,'profile',403,name='Fout')
    self.api(self.a,'toggleUser',id=self.state(self.d)['user']['id'])
    self.assertEqual(self.d.get('/api/state').status_code,401)

 def test_security_and_admin(self):
    email='test0@example.invalid'
    self.api(self.a,'forgot',email=email)
    with db() as s:
        token=core.mail_token(s,s.one("SELECT * FROM notifications WHERE target='@reset'"))
    self.assertNotIn(token,str(self.state(self.a)))
    self.api(self.a,'activate',purpose='reset',token=token,password='Mijn-nieuwe-wachtwoord')
    self.assertEqual(self.a.get('/api/state').status_code,401)
    data=dict(email=email,password='Mijn-nieuwe-wachtwoord')
    self.api(self.a,'login',**data)
    import base64, hmac
    key=base64.b32encode(os.urandom(20)).decode()
    def otp():
        buf=hmac.digest(base64.b32decode(key),(core.now()//30).to_bytes(8,'big'),'sha1')
        i=buf[-1]&15
        return str((int.from_bytes(buf[i:i+4],'big')&0x7fffffff)%1000000).zfill(6)
    from unittest.mock import patch
    first=core.now()
    with patch('core.now',return_value=first):
        self.api(self.a,'otp',key=key,code=otp(),current=data['password'])
    self.assertNotIn(key,str(self.state(self.a)))
    self.api(self.a,'logout')
    self.api(self.a,'login',401,**data)
    with patch('core.now',return_value=first):
        self.api(self.a,'login',401,**data,code=otp())
    with patch('core.now',return_value=first+30):
        self.api(self.a,'login',**data,code=otp())
    self.assertNotIn('admin',self.state(self.b))
    with db() as s:s.sql("UPDATE users SET role='admin' WHERE email=?",email)
    self.assertEqual(self.state(self.a)['admin']['counts'][0],4)
    self.api(self.a,'toggleCompany',id=self.state(self.b)['company']['id'])
    self.assertEqual(self.b.get('/api/state').status_code,401)
    self.assertEqual(self.c.post('/api/logout',headers={'origin':'https://example.invalid'},json={}).status_code,403)
    server.attempts['testclient'].extend([core.now()]*25)
    self.api(self.a,'login',429,**data)

 def test_matching_schedule_and_guards(self):
    attrs=[{'axes':5,'tol':8,'rough':0.8,'finish':'Anodiseren'},
           {'bar':22,'thread':'UNC','tol':12,'rough':0.5},
           {'quality':'Fijn','deburr':'Vereist'},
           {'length':1500,'bends':6,'radius':1,'coat':'Natlak'}]
    for tech,d in zip(TECH,attrs):
        p=dict(item='Test',tech=tech,qty=5,x=100,y=120,z=300,material='Staal',revision='A',attrs=d)
        req=self.api(self.a,'new',parts=[p],planning='Standard',deadline=self.date,title='Materiaal')
        self.assertFalse(self.row(self.a,req)['offers'])
        machine=dict(name='Machine',tech=tech,materials=['Staal'],minimum=1,maximum=30,x=1700,y=1200,z=600)
        m=self.api(self.b,'machine',**machine)
        self.activate_shop(self.b)
        server.maintenance()
        self.assertFalse(self.row(self.a,req)['offers'])
        opts={k:([v] if isinstance(v,str) else v) for k,v in d.items()}
        self.api(self.b,'updateMachine',**machine,attrs=opts,id=m)
        server.maintenance()
        offer=self.row(self.a,req)['offers'][0]
        self.assertFalse(offer['sent'])
        self.api(self.b,'updateMachine',**machine,id=m)
        self.api(self.a,'send',422,id=req,invites=[offer['id']])
        self.api(self.b,'updateMachine',**machine,attrs=opts,id=m)
        self.api(self.a,'send',id=req,invites=[offer['id']])
        self.api(self.b,'message',422,id=offer['id'],body='Bel 06 12345678')
        self.api(self.a,'message',422,id=offer['id'],body='mail test@example.invalid')
        self.api(self.a,'message',id=offer['id'],body='Lukt levering volgende week?')
    self.assertEqual(self.state(self.b)['commercial']['matches'],4)
    self.assertEqual(self.state(self.b)['commercial']['invited'],4)

 def test_parallel_flex_awards(self):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    machine=self.machine(self.b,TECH[2])
    cap=self.api(self.b,'capacity',machine=machine,week=self.week.isoformat(),hours=8,discount=500)
    ids=[]
    for _ in range(2):
        req=self.request(TECH[2])
        row=self.row(self.a,req)
        inv=row['offers'][0]['id']
        self.api(self.a,'send',id=req,invites=[inv])
        self.api(self.b,'nda',id=inv)
        self.api(self.b,'bid',id=inv,hours=8,capacity=cap,delivery=self.date,
                 valid=self.week.isoformat(),setup=0,shipping=0,units={p['id']:1000 for p in row['parts']})
        ids.append(inv)
    start=Barrier(2,timeout=10)
    def award(inv):
        client=TestClient(server.app,headers={'origin':server.ORIGIN})
        client.cookies.update(self.a.cookies)
        try:
            start.wait()
            return client.post('/api/award',json={'id':inv,'version':1}).status_code
        finally:client.close()
    with ThreadPoolExecutor(max_workers=2) as pool:
        self.assertEqual(sorted(pool.map(award,ids)),[200,422])
    with db(write=False) as s:
        self.assertEqual(s.one('SELECT count(*) n FROM orders')['n'],1)
        self.assertEqual(server.booked(s,cap),8)
    self.assertEqual(self.state(self.b)['calendar'][0]['remaining'],0)

 def test_partial_and_versions(self):
    machine=self.machine(self.b,TECH[2])
    self.api(self.b,'capacity',machine=machine,week=self.week.isoformat(),hours=16,discount=1000,repeat=4)
    self.assertEqual(len(self.state(self.b)['calendar']),4)
    cap=self.state(self.b)['calendar'][0]['id']
    for index in range(2):
        req=self.request(TECH[2])
        r=self.row(self.a,req)
        inv=r['offers'][0]['id']
        self.api(self.a,'send',id=req,invites=[inv])
        self.api(self.b,'nda',id=inv)
        prices={p['id']:1000 for p in r['parts']}
        data=dict(id=inv,units=prices,setup=0,shipping=0,capacity=cap,delivery=self.date,valid=self.week.isoformat())
        self.api(self.b,'bid',hours=6,**data)
        self.api(self.b,'bid',version=1,hours=8,**dict(data,setup=1000))
        b=self.row(self.a,req)['offers'][0]['bid']
        self.assertEqual((b['history'][0]['total'],b['total']),(13500,14400))
        self.api(self.a,'award',422,id=inv,version=1)
        self.api(self.a,'award',id=inv,version=2)
        f=self.state(self.b)['calendar'][0]
        self.assertEqual(f['remaining'],8-index*8)
        self.api(self.b,'editFlex',422,id=cap,hours=7,discount=500)
        file=r['parts'][0]['files'][0]['id']
        p=dict(item='Plaat',revision='B',qty=10,tech=TECH[2],material='Staal',x=100,y=200,z=200,reuse=[file])
        repeat=dict(parts=[p],title='Opnieuw',planning='Standard',deadline=self.date)
        self.api(self.b,'new',403,**repeat)
        new=self.api(self.a,'new',**repeat)
        self.assertNotEqual(file,self.row(self.a,new)['parts'][0]['files'][0]['id'])
    report=self.state(self.b)['commercial']
    self.assertEqual((report['hours'],report['customers'],report['value'],report['flex']),(16,1,28800,28800))

 def test_automatic_expiry_and_limit(self):
    self.machine(self.b,TECH[0])
    key=self.request(TECH[0])
    invite=self.row(self.a,key)['offers'][0]['id']
    self.api(self.a,'send',id=key,invites=[invite])
    self.machine(self.c,TECH[0])
    with db() as s:
        s.sql('UPDATE invitations SET sent=?',core.now()-90000)
    server.maintenance()
    first=self.state(self.b)['notices']
    server.maintenance()
    self.assertEqual(len(first),len(self.state(self.b)['notices']))
    self.assertEqual(len(self.row(self.a,key)['offers']),2)
    self.assertEqual(self.state(self.c)['requests'],[])
    with db() as s:s.sql("UPDATE requests SET deadline='2020-01-01'")
    server.maintenance()
    self.assertEqual(self.row(self.a,key)['state'],'closed')
    self.assertEqual(self.state(self.b)['requests'],[])

 def test_selfservice(self):
    self.machine(self.b,TECH[2])
    self.machine(self.c,TECH[2])
    self.api(self.b,'profile',name='Fabriek',town='Zwolle',lead=2,domestic=True,available=True,digestmail=True)
    part=dict(article='ART-17',item='Flens',revision='A',tech=TECH[2],material='Staal',qty=10,x=50,y=40,z=200)
    key=self.api(self.a,'new',folder='Privé',title='Frame',planning='Express',domestic=True,parts=[part],deadline=self.date)
    r=self.row(self.a,key)
    self.assertEqual(len(r['offers']),1)
    i=r['offers'][0]
    self.assertEqual(i['match']['score'],85)
    self.api(self.a,'send',id=key,invites=[i['id']])
    other=self.row(self.b,key)
    self.assertNotIn('folder',other)
    self.assertNotIn('article',other['parts'][0])
    pid=r['parts'][0]['id']
    d=dict(id=i['id'],units={pid:800},setup=100,shipping=200,delivery=self.date,valid=self.date)
    self.api(self.b,'bid',422,extras={pid:dict(tiers={'11':90})},**d)
    self.api(self.b,'bid',extras={pid:dict(tiers={'50':600},alternative='Rvs')},**d)
    offer=self.row(self.a,key)['offers'][0]
    self.assertEqual(offer['bid']['extras'][pid]['tiers']['50'],600)
    self.assertEqual(offer['bid']['total'],8300)
    self.api(self.a,'preference',403,id=i['id'],preference='exclude')
    self.api(self.a,'award',id=i['id'])
    self.api(self.a,'preference',id=i['id'],preference='exclude')
    self.assertEqual(len(self.row(self.a,self.request(TECH[2]))['offers']),1)
    with db() as s:
        server.reminders(s)
        server.reminders(s)
        self.assertEqual(s.one("SELECT count(*) n FROM notifications WHERE subject='Je weekoverzicht'")['n'],1)

 def test_support(self):
    key=self.api(self.b,'support',topic='Bestanden',body='Bestand kan niet open')
    self.api(self.a,'resolve',403,id=key,answer='Onbevoegd')
    self.assertFalse(self.state(self.c)['support'])
    with db() as s:
        s.sql("UPDATE users SET role='admin' WHERE email='test3@example.invalid'")
    admin=self.state(self.d)['admin']
    self.assertEqual(len(admin['support']),1)
    self.assertIn(admin['archive']['state'],['host','off'])
    self.assertIn('delivery',admin)
    self.assertNotIn('admin',self.state(self.b))
    self.api(self.d,'resolve',id=key,answer='Probeer STL')
    self.assertEqual(self.state(self.b)['support'][0]['answer'],'Probeer STL')
    self.assertFalse(self.state(self.d)['admin']['support'])

 def test_recovery(self):
    from unittest.mock import patch
    import base64,hmac
    user='test0@example.invalid'
    pw='Tijdelijk-12345'
    creds=dict(email=user,password=pw)
    start=core.now()
    def enroll():
        key=base64.b32encode(os.urandom(20)).decode()
        raw=hmac.digest(base64.b32decode(key),(start//30).to_bytes(8,'big'),'sha1')
        i=raw[-1]&15
        code=str((int.from_bytes(raw[i:i+4],'big')&0x7fffffff)%1000000).zfill(6)
        result=self.a.post('/api/otp',json=dict(key=key,code=code,current=pw))
        self.assertEqual(result.status_code,200)
        codes=result.json()['codes']
        self.assertEqual(len(set(codes)),8)
        with db() as s:
            secret=s.one('SELECT otp FROM users WHERE email=?',user)['otp']
            self.assertNotIn(key,secret)
            self.assertNotIn(codes[0],str(s.many('SELECT * FROM recovery_codes')))
        return codes
    with patch('core.now',return_value=start):
        old_cookie=self.a.cookies.get('nmu')
        codes=enroll()
        self.assertNotEqual(old_cookie,self.a.cookies.get('nmu'))
        self.assertNotIn(codes[0],str(self.state(self.a)))
        self.api(self.a,'logout')
        self.api(self.a,'login',**creds,code=codes[0])
        self.assertTrue(self.state(self.a)['recovered'])
        self.assertEqual(self.state(self.a)['codesLeft'],7)
        self.api(self.a,'login',401,**creds,code=codes[0])
        new=enroll()
        self.assertFalse(self.state(self.a)['recovered'])
        self.api(self.a,'logout')
        self.api(self.a,'login',401,**creds,code=codes[1])
        self.api(self.a,'login',**creds,code=new[0])
    with patch('core.now',return_value=start+601):
        self.assertFalse(self.state(self.a)['recovered'])
        self.api(self.a,'otp',403,current=pw,key='A'*32,code='000000')

 def test_password_change(self):
    pw='Tijdelijk-12345'
    fresh='Nieuw-wachtwoord-102'
    user='test0@example.invalid'
    self.api(self.a,'forgot',email=user)
    with db() as s:
        row=s.one("SELECT * FROM notifications WHERE target='@reset'")
        link=core.mail_token(s,row)
        self.assertNotIn(link,row['body'])
    self.api(self.a,'change_password',403,current='Verkeerd-1234',newPassword=fresh)
    self.api(self.a,'change_password',current=pw,newPassword=fresh)
    self.api(self.a,'activate',401,token=link,purpose='reset',password=pw)
    self.api(self.a,'logout')
    self.api(self.a,'login',401,email=user,password=pw)
    self.api(self.a,'login',email=user,password=fresh)

 def test_draft_revision(self):
    self.machine(self.b,TECH[2])
    key=self.request(TECH[2])
    original=self.row(self.a,key)
    first=original['parts'][0]
    part=dict(tech=first['tech'],qty=50,material='Staal',item=first['item'],x=300,y=100,z=200,
              revision=first['revision'],reuse=[first['files'][0]['id']])
    data=dict(id=key,revisionKey=first['id'],title='Nieuw',planning='Standard',
              deadline=self.date,parts=[part])
    self.api(self.c,'revise',403,**data)
    self.api(self.a,'revise',422,**dict(data,parts=[dict(part,revision='X')]))
    self.assertEqual(self.row(self.a,key)['parts'],original['parts'])
    self.api(self.a,'revise',**data)
    self.api(self.a,'revise',409,**data)
    updated=self.row(self.a,key)
    self.assertEqual((len(updated['parts']),updated['parts'][0]['qty']),(1,50))
    self.assertEqual(self.state(self.b)['requests'],[])
    self.assertEqual(self.a.get('/api/file/'+updated['parts'][0]['files'][0]['id']).content,b'test')
    self.api(self.a,'send',403,id=key,invites=[original['offers'][0]['id']])
    self.api(self.a,'send',id=key,invites=[updated['offers'][0]['id']])
    self.api(self.a,'revise',403,**data)
    with db() as s:s.sql("UPDATE requests SET deadline='2020-01-01' WHERE id=?",key)
    self.assertEqual(self.b.get('/api/file/'+updated['parts'][0]['files'][0]['id']).status_code,403)
    self.assertEqual(self.state(self.b)['requests'],[])

class RegisterCheck(unittest.TestCase):
 def test_lookup_without_network(self):
    import httpx,register_check
    def reply(req):
        self.assertEqual(req.headers['apikey'],'fake')
        return httpx.Response(200,json={'naam':'Test','kvkNummer':'12345678'})
    with httpx.Client(transport=httpx.MockTransport(reply)) as client:
        self.assertEqual(register_check.compare('12345678','TEST','fake',client),'match')
        self.assertEqual(register_check.compare('12345678','Anders','fake',client),'mismatch')

