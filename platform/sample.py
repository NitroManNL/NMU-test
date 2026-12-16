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
            s.sql('INSERT INTO workshops VALUES(?,?,?,?,?,?)',u['company'],'Hengelo' if u==users[1] else 'Breda',1,4 if u==users[1] else 8,1,1)
            for n,t in enumerate(TECH):
                machine=change(s,u,'machine',dict(tech=t,materials=METALS[:4],x=3000,y=1500,z=1000,minimum=1,maximum=500,attrs=[{'axes':5,'tol':10,'rough':0.8,'finish':['Anodiseren']},{'bar':80,'thread':['Metrisch']},{'deburr':['Vereist'],'quality':['Fijn','Standaard']},{'length':2500,'radius':1,'bends':8,'coat':['Poedercoating']}][n],name=['Freesbank','Draaibank','Vlakbedlaser','Kantbank'][n]))
                change(s,u,'capacity',dict(machine=machine,week=monday.isoformat(),hours=16+n*2,repeat=n+2,discount=1000))
        for n,t in enumerate(TECH):
            title=['Lagerhuis','Flensbus','Montageplaat','Gezette beugel'][n]
            part=dict(article='NM-20'+str(n),item=title,tech=t,material='Staal',qty=100,x=180,y=100,z=200,revision='B')
            rid=change(s,users[0],'new',dict(title=title,folder='Machinebouw' if n<2 else 'Frames',planning='Flex',deadline=deadline,parts=[part],nda=n==3))
            if n==0:continue
            i=s.many('SELECT * FROM invitations WHERE request=?',rid)
            change(s,users[0],'send',dict(id=rid,invites=[v['id'] for v in i]))
            if n==3:continue
            p=s.one('SELECT id FROM parts WHERE request=?',rid)
            for u in users[1:3]:
                inv=next(v for v in i if v['supplier']==u['company'])
                cap=flex_for(s,u['company'],s.get('requests',rid),parts_for(s,{'id':rid}))[0]
                change(s,u,'bid',dict(id=inv['id'],extras={p['id']:dict(tiers={'10':1650,'50':1320,'100':1000,'500':870} if u==users[1] else {'10':1700,'50':1400,'100':1200,'500':850},alternative='Aluminium' if u==users[1] else '')},units={p['id']:1000 if u==users[1] else 1200},setup=10000,shipping=2000,delivery=deadline,valid=monday.isoformat(),capacity=cap['flexid'],hours=6))
            if n==1:change(s,users[0],'award',dict(id=i[0]['id']))
        change(s,users[1],'support',dict(topic='Bestanden',body='Welke bestanden kan ik in de 3D-weergave bekijken?'))
        # Historische oefenorders vullen prijs- en activiteitengrafieken vanuit dezelfde tabellen.
        for n,age in enumerate([28,23,21,17,14,9,8,6,4]):
            created=now()-age*86400
            project='Montageplaat' if n%2==0 else 'Lagerhuis'
            tech=TECH[2] if n%2==0 else TECH[0]
            rr=s.add('requests',title=project,buyer=users[0]['company'],planning='Standard',
                cert='',nda=0,deadline=deadline,state='awarded',created=created)
            pp=s.add('parts',request=rr,item=project,revision='A' if n<6 else 'B',qty=100,
                tech=tech,material='Staal',x=180,y=100,z=200,specs='',position=0)
            for k,shop in enumerate(users[1:3]):
                c=shop['company']
                s.sql('INSERT INTO coverage VALUES(?,?,?)',rr,c,created)
                invitation=s.add('invitations',request=rr,supplier=c,alias='AB'[k],sent=created)
                price=1340-33*n+45*k+80*(n%3)
                delivery=datetime.fromtimestamp(created+2*86400,ZONE).date().isoformat()
                bid=s.add('bids',invitation=invitation,created=created+3600*(4+k),total=price*100,valid=delivery,
                    delivery=delivery,setup=0,shipping=0,discount=0,saving=0,conditions='')
                s.sql('INSERT INTO prices VALUES(?,?,?)',bid,pp,price)
                if k==int(n%3==0):
                    end=created+(3 if n==0 else 2)*86400
                    order=s.add('orders',bid=bid,request=rr,created=created+43200,state='done',delivered=end,rating=4+n%2)
                    for stage,ts in zip(('confirmed','production','shipped','done'),(created+43200,created+86400,end-3600,end)):
                        s.add('milestones',order_id=order,state=stage,created=ts)
if __name__=='__main__':seed()
