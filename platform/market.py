"""Transacties en autorisatie. Eén aanvraag levert maximaal één opdracht op."""
from core import *

def fits(m,p):
    return (p['tech']==m['tech'] and p['material'] in m['materials'].split(',')
      and m['minimum']<=p['qty']<=m['maximum'] and all(p[k]<=m[k] for k in 'xyz'))
def candidates(s,r,parts):
    result=[]
    for c in s.many('SELECT * FROM companies WHERE active=1 AND available=1 AND id<>?',r['buyer']):
        if r['cert'] and r['cert'].lower() not in [v.strip().lower() for v in c['certs'].split(',')]:continue
        machines=s.many('SELECT * FROM machines WHERE company=? AND active=1',c['id'])
        if not all(any(fits(m,p) for m in machines) for p in parts):continue
        flex=flex_for(s,c['id'],r,parts)
        result.append((bool(flex),secrets.token_hex(4),c['id']))
    return [x[2] for x in sorted(result,reverse=True)[:5]]
def flex_for(s,c,r,parts):
    if r['planning']!='Flex':return []
    rows=s.many("""SELECT m.*,f.id AS flexid,f.week,f.hours,f.discount FROM capacity f JOIN machines m ON m.id=f.machine
      WHERE m.company=? AND m.active=1 AND f.state='open' AND f.week BETWEEN ? AND ?""",c,today().isoformat(),r['deadline'])
    return [v for v in rows if all(fits(v,p) for p in parts) and sum(p['qty'] for p in parts)<=v['maximum']]
def parts_for(s,r):return s.many('SELECT * FROM parts WHERE request=? ORDER BY position',r['id'])
def refresh(s,r):
    s.sql('DELETE FROM invitations WHERE request=? AND sent IS NULL',r['id'])
    for n,c in enumerate(candidates(s,r,parts_for(s,r))):
        s.add('invitations',request=r['id'],supplier=c,alias=chr(65+n))
def access(s,u,r):
    if u['company']==r['buyer']:return True
    i=s.one('SELECT * FROM invitations WHERE request=? AND supplier=? AND sent IS NOT NULL',r['id'],u['company'])
    require(i and not i['declined'] and (not r['nda'] or i['accepted']))
    if r['state']=='awarded':
        require(s.one('SELECT o.id FROM orders o JOIN bids b ON b.id=o.bid WHERE b.invitation=?',i['id']))
    else:require(r['state']=='open')
    return False

def drawing(s,u,ident):
    f=s.get('drawings',ident)
    r=s.get('requests',s.get('parts',f['part'])['request'])
    access(s,u,r)
    audit(s,u,'download',ident)
    return bytes(f['data']),f['ext']

def dimensions(d):
    x,y,z=[number(d,k,1,1000000 if k=="z" else 100000) for k in 'xyz']
    if d['tech']=='CNC draaien':z=1
    if d['tech'] in TECH[2:]:x,y=max(x,y),min(x,y)
    return dict(x=x,y=y,z=z)

def new_request(s,c,d):
    items=d.get('parts')
    check(isinstance(items,list) and 1<=len(items)<=30 and all(isinstance(p,dict) for p in items))
    plan=field(d,'planning')
    check(plan in ('Express','Standard','Flex'))
    rid=s.add('requests',buyer=c,title=field(d,'title'),deadline=day(d,'deadline'),planning=plan,nda=int(d.get('nda') is True),cert=field(d,'cert',80,True),created=now())
    for n,p in enumerate(items):
        check(p.get('tech') in TECH and p.get('material') in METALS)
        pid=s.add('parts',request=rid,item=field(p,'item'),revision=field(p,'revision',32),qty=number(p,'qty'),tech=p['tech'],material=p['material'],specs=field(p,'specs',1200,True),position=n,**dimensions(p))
        files=p.get('files',[])
        check(isinstance(files,list) and len(files)<=8)
        for f in files:
            check(isinstance(f,dict) and f.get('ext') in ('step','stp','dxf','dwg','pdf','xlsx','csv'),'Bestandstype niet toegestaan.')
            try:content=base64.b64decode(field(f,'data',15000000),validate=True)
            except ValueError:check(False,'Ongeldig bestand.')
            check(0<len(content)<=10485760,'Maximaal 10 MB per bestand.')
            s.add('drawings',part=pid,ext=f['ext'],data=content)
    refresh(s,s.get('requests',rid))
    return rid

def make_bid(s,i,r,d):
    parts=parts_for(s,r)
    units=d.get('units')
    check(isinstance(units,dict) and set(units)=={p['id'] for p in parts},'Geef elk onderdeel een prijs.')
    prices={k:number(units,k,1,100000000) for k in units}
    setup=number(d,'setup',0,100000000)
    shipping=number(d,'shipping',0,100000000)
    delivery,valid=day(d,'delivery'),day(d,'valid')
    check(valid<=delivery<=r['deadline'],'Controleer geldigheid, leverdatum en deadline.')
    cap=field(d,'capacity',30,True) or None
    discount=0
    if cap:
        choice=next((x for x in flex_for(s,i['supplier'],r,parts) if x['flexid']==cap),None)
        check(choice and choice['week']<=delivery and valid<=choice['week'],'De gekozen productieperiode past niet meer.')
        discount=choice['discount']
    gross=setup+shipping+sum(p['qty']*prices[p['id']] for p in parts)
    saving=(gross*discount+5000)//10000
    check(not s.one('SELECT id FROM bids WHERE invitation=?',i['id']),'Deze offerte is al ingediend.')
    b=s.add('bids',invitation=i['id'],delivery=delivery,valid=valid,setup=setup,shipping=shipping,discount=discount,saving=saving,total=gross-saving,capacity=cap,conditions=field(d,'conditions',800,True),created=now())
    for k,v in prices.items():s.sql('INSERT INTO prices VALUES(?,?,?)',b,k,v)
    notify(s,r['buyer'],'Offerte ontvangen','Bekijk de prijs en leverdatum in Mijn NMU.',r['id'])

def change(s,u,action,d):
    c=u['company']
    ident=field(d,'id',32,True)
    owner=u['role']=='owner'
    if action=='toggleCompany':
        require(u['role']=='admin' and ident!=c)
        s.get('companies',ident)
        s.sql('UPDATE companies SET active=1-active WHERE id=?',ident)
        s.sql('DELETE FROM tokens WHERE person IN (SELECT id FROM users WHERE company=?)',ident)
    elif action=='bookmark':
        b=s.get('bids',ident)
        i=s.get('invitations',b['invitation'])
        require(s.get('requests',i['request'])['buyer']==c)
        if not s.sql('DELETE FROM bookmarks WHERE company=? AND bid=?',c,ident).rowcount:
            s.sql('INSERT INTO bookmarks VALUES(?,?)',c,ident)
    elif action=='otp':
        key=field(d,'key',32,True)
        check(not key or re.fullmatch('[A-Z2-7]{32}',key))
        check(bool(key)!=bool(u['otp']) and otp_ok(key or u['otp'],field(d,'code',6)),'Controleer je code.')
        s.sql('UPDATE users SET otp=? WHERE id=?',key,u['id'])
    elif action=='profile':
        require(owner)
        s.sql('UPDATE companies SET certs=?,available=?,verified=CASE WHEN name=? THEN verified ELSE 0 END,name=? WHERE id=?',field(d,'certs',250,True),int(d.get('available') is True),field(d,'name'),field(d,'name'),c)
    elif action=='team':
        require(owner)
        email=mailaddress(d)
        check(not s.one('SELECT id FROM users WHERE email=?',email),'Dit adres is al gekoppeld.')
        ident=s.add('users',email=email,company=c,name=field(d,'name'),role='member',password='-',accepted=0)
        invite_mail(s,ident,'invite')
    elif action=='toggleUser':
        member=s.get('users',ident)
        require(owner and member['company']==c and member['role']=='member')
        s.sql('UPDATE users SET active=1-active WHERE id=?',ident)
        s.sql('DELETE FROM tokens WHERE person=?',ident)
    elif action=='machine':
        require(owner)
        metals=d.get('materials')
        check(isinstance(metals,list) and metals and all(v in METALS for v in metals) and d.get('tech') in TECH)
        low,high=number(d,'minimum'),number(d,'maximum')
        check(low<=high)
        ident=s.add('machines',company=c,name=field(d,'name'),tech=d['tech'],materials=','.join(metals),minimum=low,maximum=high,**dimensions(d))
    elif action=='retire':
        require(owner and s.get('machines',ident)['company']==c)
        s.sql('UPDATE machines SET active=0 WHERE id=?',ident)
        s.sql("UPDATE capacity SET state='closed' WHERE machine=? AND state='open'",ident)
    elif action=='capacity':
        m=s.get('machines',field(d,'machine'))
        require(owner and m['company']==c and m['active'])
        week=day(d,'week')
        check(date.fromisoformat(week).weekday()==0,'Kies de maandag van de productieweek.')
        check(not s.one('SELECT id FROM capacity WHERE machine=? AND week=?',m['id'],week),'Deze week staat al in de kalender.')
        ident=s.add('capacity',machine=m['id'],week=week,hours=number(d,'hours',1,168),discount=number(d,'discount',0,3000))
    elif action=='toggleFlex':
        f=s.get('capacity',ident)
        m=s.get('machines',f['machine'])
        require(owner and m['company']==c and m['active'] and f['state']!='booked')
        s.sql('UPDATE capacity SET state=? WHERE id=?','closed' if f['state']=='open' else 'open',ident)
    elif action=='new':
        ident=new_request(s,c,d)
    elif action in ('match','send','cancel'):
        r=s.get('requests',ident)
        require(c==r['buyer'] and r['state'] in ('draft','open'))
        if action=='cancel':
            s.sql("UPDATE requests SET state='closed' WHERE id=?",ident)
            for i in s.many('SELECT supplier FROM invitations WHERE request=? AND sent IS NOT NULL',ident):
                notify(s,i['supplier'],'Aanvraag gesloten','De inkoper heeft de aanvraag gesloten.',ident)
        else:
            require(r['state']=='draft')
            check(r['deadline']>=today().isoformat(),'De deadline is verstreken.')
            if action=='match':refresh(s,r)
            else:
                ids=d.get('invites')
                check(isinstance(ids,list) and 1<=len(ids)<=5 and all(isinstance(k,str) for k in ids) and len(set(ids))==len(ids),'Kies één tot vijf fabrikanten.')
                for k in ids:
                    i=s.get('invitations',k)
                    require(i['request']==ident)
                    supplier=s.get('companies',i['supplier'])
                    check(supplier['active'] and supplier['available'],'Zoek opnieuw naar beschikbare fabrikanten.')
                    s.sql('UPDATE invitations SET sent=? WHERE id=?',now(),k)
                    notify(s,i['supplier'],'Nieuwe aanvraag','Bekijk je uitnodiging en de gewenste leverdatum.',ident)
                s.sql("UPDATE requests SET state='open' WHERE id=?",ident)
    elif action in ('nda','decline','bid','award','message'):
        i=s.get('invitations',ident)
        r=s.get('requests',i['request'])
        buyer=c==r['buyer']
        require(i['sent'] and not i['declined'] and (buyer or c==i['supplier']))
        other=i['supplier'] if buyer else r['buyer']
        if action=='message':
            access(s,u,r)
            require(not r['nda'] or i['accepted'])
            if r['state']=='awarded':require(s.one('SELECT o.id FROM orders o JOIN bids b ON b.id=o.bid WHERE b.invitation=?',ident))
            body=field(d,'body',1500)
            s.add('messages',sender=u['id'],invitation=ident,body=body,created=now())
            notify(s,other,'Nieuw bericht','Lees het bericht in de aanvraag.',r['id'])
        else:
            require(r['state']=='open' and buyer==(action=='award'))
            check(today().isoformat()<=r['deadline'],'De aanvraag is verlopen.')
            if action=='nda':
                require(r['nda'] and not i['accepted'])
                s.sql('UPDATE invitations SET accepted=?,signer=? WHERE id=?',now(),u['id'],ident)
            elif action=='decline':
                require(not s.one('SELECT id FROM bids WHERE invitation=?',ident))
                s.sql('UPDATE invitations SET declined=1 WHERE id=?',ident)
                notify(s,other,'Uitnodiging afgewezen','Een fabrikant ziet af van een offerte.',r['id'])
            elif action=='bid':
                access(s,u,r)
                make_bid(s,i,r,d)
            else:
                b=s.one('SELECT * FROM bids WHERE invitation=?',ident)
                check(b and b['valid']>=today().isoformat() and s.get('companies',other)['active'],'Deze offerte is niet meer beschikbaar.')
                if b['capacity']:
                    check(s.sql("UPDATE capacity SET state='booked' WHERE id=? AND state='open' AND week>=?",b['capacity'],today().isoformat()).rowcount==1,'Productieweek niet meer beschikbaar.')
                s.sql("UPDATE requests SET state='awarded' WHERE id=?",r['id'])
                s.add('orders',bid=b['id'],request=r['id'],created=now())
                notify(s,c,'Opdracht bevestigd','De contactgegevens staan klaar.',r['id'])
                for v in s.many('SELECT * FROM invitations WHERE request=? AND sent IS NOT NULL',r['id']):
                    won=v['id']==ident
                    notify(s,v['supplier'],'Opdracht ontvangen' if won else 'Aanvraag afgerond','Bekijk de opdracht.' if won else 'De inkoper heeft een andere fabrikant gekozen.',r['id'])
        ident=r['id']
    elif action in ('advance','review'):
        o=s.get('orders',ident)
        r=s.get('requests',o['request'])
        buyer=access(s,u,r)
        if action=='review':
            require(buyer and o['state']=='done' and o['rating'] is None)
            s.sql('UPDATE orders SET rating=?,review=? WHERE id=?',number(d,'rating',1,5),field(d,'review',500,True),ident)
        else:
            state={'confirmed':'production','production':'shipped','shipped':'done'}.get(o['state'])
            require(state and buyer==(state=='done'))
            s.sql('UPDATE orders SET state=?,delivered=? WHERE id=?',state,now() if state=='done' else None,ident)
            supplier=s.get('invitations',s.get('bids',o['bid'])['invitation'])['supplier']
            notify(s,supplier if buyer else r['buyer'],'Orderstatus gewijzigd','Bekijk de voortgang van je opdracht.',r['id'])
        ident=r['id']
    elif action=='seen':
        s.sql("UPDATE notifications SET seen=1 WHERE person=? AND target NOT LIKE '@%'",u['id'])
    else:check(False,'Onbekende actie.')
    audit(s,u,action,ident or c)
    return ident

def public(row,*omit):return {k:v for k,v in row.items() if k not in omit}
def snapshot(s,u):
    c=u['company']
    result=dict(user=public(u,'otp','password'),twofactor=bool(u['otp']),company=s.get('companies',c),tech=TECH,metals=METALS,today=today().isoformat(),
      machines=s.many('SELECT * FROM machines WHERE company=? AND active=1',c),
      calendar=s.many('SELECT f.*,m.name FROM capacity f JOIN machines m ON m.id=f.machine WHERE m.company=? ORDER BY week',c),
      team=s.many('SELECT name,email,role,active,id,verified FROM users WHERE company=?',c) if u['role']=='owner' else [],
      notices=s.many("SELECT subject,body,seen,target,created FROM notifications WHERE person=? AND target NOT LIKE '@%' ORDER BY created DESC LIMIT 100",u['id']),
      requests=[])
    result['performance']=s.one('''SELECT count(*) AS completed, AVG(o.rating) AS score FROM orders o
       JOIN bids b ON b.id=o.bid JOIN invitations i ON i.id=b.invitation WHERE i.supplier=? AND o.state='done' ''',c)
    result['sales']=s.one('''SELECT count(*) AS invited, count(b.id) AS quoted,count(o.id) AS won
       FROM invitations i LEFT JOIN bids b ON b.invitation=i.id LEFT JOIN orders o ON o.bid=b.id
       WHERE i.supplier=? AND i.sent IS NOT NULL''',c)
    if u['role']=='admin':
        result['admin']=dict(companies=s.many('SELECT * FROM companies ORDER BY created DESC'),
          events=s.many('SELECT action,created FROM events ORDER BY created DESC LIMIT 60'),
          counts=[s.one('SELECT count(*) n FROM '+t)['n'] for t in ['companies','requests','bids','orders']],
          unmatched=s.one('SELECT count(*) n FROM requests r WHERE NOT EXISTS (SELECT id FROM invitations WHERE request=r.id)')['n'],
          volume=s.one('SELECT COALESCE(sum(total),0) n FROM orders o JOIN bids b ON b.id=o.bid')['n'],
          queue=s.one('SELECT count(*) n FROM notifications WHERE sent IS NULL')['n'])
    for r in s.many('''SELECT * FROM requests WHERE buyer=? OR id IN
        (SELECT request FROM invitations WHERE supplier=? AND sent IS NOT NULL AND declined=0) ORDER BY created DESC''',c,c):
        buyer=r['buyer']==c
        inv=s.many('SELECT * FROM invitations WHERE request=? AND (supplier=? OR ?=1) ORDER BY alias',r['id'],c,int(buyer))
        o=s.one('SELECT * FROM orders WHERE request=?',r['id'])
        winner=s.get('bids',o['bid'])['invitation'] if o else None
        if not buyer and (r['state']=='closed' or (o and winner!=inv[0]['id'])):continue
        row=dict(public(r,'buyer'),own=buyer,parts=[],offers=[],order=o)
        locked=not buyer and r['nda'] and not inv[0]['accepted']
        if locked:row['title']='Vertrouwelijke aanvraag'
        for p in parts_for(s,r):
            if locked:row['parts'].append(dict(tech=p['tech'],qty=p['qty'],material=p['material']))
            else:
                files=s.many('SELECT id,ext FROM drawings WHERE part=?',p['id'])
                row['parts'].append(dict(p,files=files))
        for i in inv:
            if r['state']!='draft' and not i['sent']:continue
            item=public(i,'supplier','signer')
            supplier=s.get('companies',i['supplier'])
            item['certs']=supplier['certs']
            item['rating']=s.one('''SELECT ROUND(AVG(o.rating),1) AS score FROM orders o JOIN bids b ON b.id=o.bid
                JOIN invitations v ON b.invitation=v.id WHERE v.supplier=?''',i['supplier'])['score']
            flex=flex_for(s,i['supplier'],r,parts_for(s,r))
            item['flex']=bool(flex)
            if not buyer and not locked:row['options']=flex
            if winner==i['id']:
                peer=i['supplier'] if buyer else r['buyer']
                row['contact']=s.one("SELECT c.name,c.kvk,u.email FROM companies c JOIN users u ON u.company=c.id WHERE c.id=? AND u.role='owner'",peer)
            item['won']=winner==i['id']
            item['messages']=s.many('''SELECT m.body,m.created,(u.company=?) AS own FROM messages m JOIN users u ON u.id=m.sender
                WHERE invitation=? ORDER BY m.created''',c,i['id'])
            b=s.one('SELECT * FROM bids WHERE invitation=?',i['id'])
            if b:
                item['bid']=public(b,'capacity')
                item['bid']['saved']=bool(s.one('SELECT bid FROM bookmarks WHERE company=? AND bid=?',c,b['id']))
                item['bid']['units']={x['part']:x['unit'] for x in s.many('SELECT * FROM prices WHERE bid=?',b['id'])}
            row['offers'].append(item)
        result['requests'].append(row)
    return result
