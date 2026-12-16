import os,tempfile,unittest
from pathlib import Path
from fastapi.testclient import TestClient
import core,server
from core import db,today,timedelta,TECH

class Pilot(unittest.TestCase):
 def setUp(self):
    self.tmp=tempfile.TemporaryDirectory()
    self.addCleanup(self.tmp.cleanup)
    old=core.DATA
    core.DATA=Path(self.tmp.name)
    self.addCleanup(setattr,core,'DATA',old)
    self.assertFalse(os.getenv('NMU_DATABASE_URL'),'Gebruik een geïsoleerde lokale testdatabase.')
    with db(init=True):pass
    server.attempts.clear()
    self.a,self.b,self.c,self.d=[self.account(i) for i in range(4)]
    server.attempts.clear() # Fixtureverkeer telt niet mee voor het te testen gebruikerspad.
    self.week=today()+timedelta(days=7-today().weekday())
    self.date=(self.week+timedelta(days=7)).isoformat()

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
        token=s.one("SELECT body FROM notifications WHERE person=(SELECT id FROM users WHERE email=?)",email)['body']
    self.api(client,'activate',purpose='verify',token=token)
    self.api(client,'activate',401,purpose='verify',token=token)
    self.api(client,'login',**data)
    return client

 def machine(self,x,t):
    return self.api(x,'machine',name='Machine',tech=t,materials=['Staal'],minimum=1,maximum=500,x=3000,y=1200,z=600)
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
        token=s.one("SELECT body FROM notifications WHERE target='@invite'")['body']
    self.api(self.d,'activate',purpose='invite',token=token,password='Eenlangwachtwoord',terms=True)
    self.api(self.d,'login',email='team@example.invalid',password='Eenlangwachtwoord')
    self.api(self.d,'profile',403,name='Fout')
    self.api(self.a,'toggleUser',id=self.state(self.d)['user']['id'])
    self.assertEqual(self.d.get('/api/state').status_code,401)

 def test_security_and_admin(self):
    email='test0@example.invalid'
    self.api(self.a,'forgot',email=email)
    with db() as s:
        token=s.one("SELECT body FROM notifications WHERE target='@reset'")['body']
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
    self.api(self.a,'otp',key=key,code=otp())
    self.assertNotIn(key,str(self.state(self.a)))
    self.api(self.a,'logout')
    self.api(self.a,'login',401,**data)
    self.api(self.a,'login',**data,code=otp())
    self.assertNotIn('admin',self.state(self.b))
    with db() as s:s.sql("UPDATE users SET role='admin' WHERE email=?",email)
    self.assertEqual(self.state(self.a)['admin']['counts'][0],4)
    self.api(self.a,'toggleCompany',id=self.state(self.b)['company']['id'])
    self.assertEqual(self.b.get('/api/state').status_code,401)
    self.assertEqual(self.c.post('/api/logout',headers={'origin':'https://example.invalid'},json={}).status_code,403)
    server.attempts['testclient'].extend([core.now()]*25)
    self.api(self.a,'login',429,**data)

class RegisterCheck(unittest.TestCase):
 def test_lookup_without_network(self):
    import httpx,register_check
    def reply(req):
        self.assertEqual(req.headers['apikey'],'fake')
        return httpx.Response(200,json={'naam':'Test','kvkNummer':'12345678'})
    with httpx.Client(transport=httpx.MockTransport(reply)) as client:
        self.assertEqual(register_check.compare('12345678','TEST','fake',client),'match')
        self.assertEqual(register_check.compare('12345678','Anders','fake',client),'mismatch')
