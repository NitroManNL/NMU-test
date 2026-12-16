"""Vul uitsluitend een lege lokale database met fictieve bedrijven."""
from market import *
def seed():
    if os.getenv('NMU_DATABASE_URL'):raise SystemExit('Alleen lokale SQLite-opslag.')
    with db(init=True) as s:
        if s.one('SELECT id FROM companies LIMIT 1'):raise SystemExit('Bestaande gegevens blijven ongewijzigd.')
        users=[]
        for i,name in enumerate(['Polder Engineering','Vonk Plaatwerk','Draaipunt Metaal','NMU Beheer']):
            c=s.add('companies',name=name,kvk='0000000'+str(i),created=now(),available=int(i!=3))
            key=secrets.token_urlsafe(16)
            email=['inkoop','fabriek','metaal','beheer'][i]+'@example.invalid'
            user=s.add('users',email=email,company=c,name=['Robin','Tessa','Amin','Alex'][i],verified=1,password=password(key),role='owner' if i!=3 else 'admin',accepted=now())
            users.append(s.get('users',user))
            print(email,key)
        monday=today()+timedelta(days=7-today().weekday())
        deadline=(monday+timedelta(days=10)).isoformat()
        for u in users[1:3]:
            for n,t in enumerate(TECH):
                machine=change(s,u,'machine',dict(tech=t,materials=METALS[:4],x=3000,y=1500,z=1000,minimum=1,maximum=500,name=['Freesbank','Draaibank','Vlakbedlaser','Kantbank'][n]))
                change(s,u,'capacity',dict(machine=machine,week=monday.isoformat(),hours=16,discount=1000))
        for n,t in enumerate(TECH):
            title=['Lagerhuis','Flensbus','Montageplaat','Gezette beugel'][n]
            part=dict(item=title,tech=t,material='Staal',qty=100,x=180,y=100,z=200,revision='B')
            rid=change(s,users[0],'new',dict(title=title,planning='Flex',deadline=deadline,parts=[part],nda=n==3))
            if n==0:continue
            i=s.many('SELECT * FROM invitations WHERE request=?',rid)
            change(s,users[0],'send',dict(id=rid,invites=[v['id'] for v in i]))
            if n==3:continue
            p=s.one('SELECT id FROM parts WHERE request=?',rid)
            for u in users[1:3]:
                inv=next(v for v in i if v['supplier']==u['company'])
                cap=flex_for(s,u['company'],s.get('requests',rid),parts_for(s,{'id':rid}))[0]
                change(s,u,'bid',dict(id=inv['id'],units={p['id']:1000 if u==users[1] else 1200},setup=10000,shipping=2000,delivery=deadline,valid=monday.isoformat(),capacity=cap['flexid']))
            if n==1:change(s,users[0],'award',dict(id=i[0]['id']))
if __name__=='__main__':seed()
