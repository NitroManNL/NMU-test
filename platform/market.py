"""Transacties en autorisatie. Eén aanvraag levert maximaal één opdracht op."""
from features import *

def fits(s,m,p):
    return (p['tech']==m['tech'] and p['material'] in m['materials'].split(',')
      and m['minimum']<=p['qty']<=m['maximum'] and all(p[k]<=m[k] for k in 'xyz') and meets(attributes(s,m['id']),p['attrs']))
def score_match(s,r,c,flex):
    w=workshop(s,c)
    pref=preference(s,r['buyer'],c)
    days=(date.fromisoformat(r['deadline'])-today()).days
    speed=bool(w['lead'] and w['lead']<=days)
    # Geen bonus of straf op basis van een klein aantal beoordelingen.
    score=70+15*speed+10*bool(flex)+5*(pref=='preferred')
    return dict(score=score,lead=w['lead'],speed=speed,domestic=w['domestic'],preference=pref)

def candidates(s,r,parts):
    result=[]
    domestic=sourcing(s,r["id"])["domestic"]
    for c in s.many('SELECT * FROM companies WHERE active=1 AND available=1 AND id<>?',r['buyer']):
        if r['cert'] and r['cert'].lower() not in [v.strip().lower() for v in c['certs'].split(',')]:continue
        machines=s.many('SELECT * FROM machines WHERE company=? AND active=1',c['id'])
        if not all(any(fits(s,m,p) for m in machines) for p in parts):continue
        flex=flex_for(s,c['id'],r,parts)
        score=score_match(s,r,c['id'],flex)
        if score['preference']=='exclude' or (domestic and not score['domestic']):continue
        if r['planning']=='Express' and not (score['speed'] or flex):continue
        result.append((score['score'],digest(r['id']+c['id']),c['id']))
    ids=[x[-1] for x in sorted(result,reverse=True)]
    return ids
def flex_for(s,c,r,parts):

    rows=s.many("""SELECT m.*,f.id AS flexid,f.week,f.hours,f.discount FROM capacity f JOIN machines m ON m.id=f.machine
      WHERE m.company=? AND m.active=1 AND f.state='open' AND f.week BETWEEN ? AND ?""",c,today().isoformat(),r['deadline'])
    for v in rows:v["hours"]=remaining(s,v)
    return [v for v in rows if v["hours"]>0 and all(fits(s,v,p) for p in parts) and sum(p['qty'] for p in parts)<=v['maximum']]
def parts_for(s,r):
    return [dict(p,attrs=attributes(s,p['id'])) for p in s.many('SELECT * FROM parts WHERE request=? ORDER BY position',r['id'])]

def refresh(s,r):
    old=s.many('SELECT * FROM invitations WHERE request=?',r['id'])
    sent=[i for i in old if i['sent']]
    seen={i['supplier'] for i in sent}
    ids=[k for k in candidates(s,r,parts_for(s,r)) if k not in seen][:5-len(sent)]
    record_matches(s,r,ids)
    if workshop(s,r['buyer'])['flexmail']:
        for k in ids+list(seen):
            if k not in ids and not any(i['supplier']==k and not i['declined'] for i in sent):continue
            weeks=flex_for(s,k,r,parts_for(s,r))
            for f in sorted(weeks,key=lambda v:v['week'])[:1]:
                notify(s,r['buyer'],'Passende Flex-capaciteit','Bekijk de beschikbare productieweek en vraag een offerte aan.',r['id'],'flexmatch'+r['id']+f['flexid'])
    pending=[i for i in old if not i['sent']]
    if set(ids)=={i['supplier'] for i in pending}:return
    s.sql('DELETE FROM invitations WHERE request=? AND sent IS NULL',r['id'])
    aliases=[v for v in 'ABCDE' if v not in {i['alias'] for i in sent}]
    for alias,c in zip(aliases,ids):
        s.add('invitations',request=r['id'],supplier=c,alias=alias)
    if ids and (r['state']=='open' or not old and now()-r['created']>5):
        notify(s,r['buyer'],'Nieuwe voorstellen','Kies zelf wie je uitnodigt.',r['id'],'match'+r['id']+digest(str(ids)))

def access(s,u,r):
    if u['company']==r['buyer']:return True
    i=s.one('SELECT * FROM invitations WHERE request=? AND supplier=? AND sent IS NOT NULL',r['id'],u['company'])
    require(i and not i['declined'] and (not r['nda'] or i['accepted']))
    if r['state']=='awarded':
        require(s.one('SELECT o.id FROM orders o JOIN bids b ON b.id=o.bid WHERE b.invitation=?',i['id']))
    else:require(r['state']=='open' and r['deadline']>=today().isoformat())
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

def new_request(s,c,d,draft=None):
    items=d.get('parts')
    check(isinstance(items,list) and 1<=len(items)<=30 and all(isinstance(p,dict) for p in items))
    plan=field(d,'planning')
    check(plan in ('Express','Standard','Flex'))
    contact_guard(s,c,field(d,'title'),field(d,'cert',80,True))
    values=dict(title=field(d,'title'),deadline=day(d,'deadline'),planning=plan,
                nda=int(d.get('nda') is True),cert=field(d,'cert',80,True))
    if draft is None:
        rid=s.add('requests',buyer=c,created=now(),**values)
    else:
        rid=draft
        r=s.get('requests',rid)
        require(c==r['buyer'] and r['state']=='draft')
        require(not s.one('SELECT id FROM invitations WHERE request=? AND sent IS NOT NULL',rid))
        old=s.one('SELECT id FROM parts WHERE request=? AND position=0',rid)
        require(old and old['id']==d.get('revisionKey'),'Iemand heeft dit concept al gewijzigd. Open de nieuwste versie.',409)
        # Laat oude tekeningen beschikbaar tot de nieuwe regels binnen dezelfde transactie zijn bevestigd.
        s.sql('UPDATE parts SET position=-1-position WHERE request=?',rid)
        s.sql('UPDATE requests SET '+','.join(k+'=?' for k in values)+' WHERE id=?',*values.values(),rid)
        s.sql('DELETE FROM sourcing WHERE request=?',rid)
        s.sql('DELETE FROM invitations WHERE request=?',rid)
    file_size=0
    s.sql('INSERT INTO sourcing VALUES(?,?,?)',rid,int(d.get('domestic') is True),field(d,'folder',80,True))
    for n,p in enumerate(items):
        check(p.get('tech') in TECH and p.get('material') in METALS)
        pid=s.add('parts',request=rid,item=field(p,'item'),revision=field(p,'revision',32),qty=number(p,'qty'),tech=p['tech'],material=p['material'],specs=field(p,'specs',1200,True),position=n,**dimensions(p))
        store_attrs(s,pid,p)
        s.sql('INSERT INTO catalog VALUES(?,?)',pid,field(p,'article',60,True))
        contact_guard(s,c,p['item'],p['revision'],p.get('specs',''))
        reuse=p.get('reuse',[])
        check(isinstance(reuse,list) and len(reuse)<=8 and all(isinstance(v,str) for v in reuse))
        for fid in reuse:
            source=s.get('drawings',fid)
            old=s.get('parts',source['part'])
            require(s.get('requests',old['request'])['buyer']==c)
            check(old['revision']==p['revision'] and old['item']==p['item'] and old['tech']==p['tech'],'Bij een andere revisie of ander artikel moet je de juiste bestanden opnieuw toevoegen.')
            file_size+=len(source['data'])
            check(file_size<=20971520,'Maximaal 20 MB samen, inclusief bestaande bestanden.')
            s.add('drawings',part=pid,ext=source['ext'],data=source['data'])
        files=p.get('files',[])
        check(isinstance(files,list) and len(files)+len(reuse)<=8)
        for f in files:
            check(isinstance(f,dict) and f.get('ext') in ('step','stp','dxf','dwg','pdf','xlsx','csv','stl'),'Bestandstype niet toegestaan.')
            try:content=base64.b64decode(field(f,'data',15000000),validate=True)
            except ValueError:check(False,'Ongeldig bestand.')
            check(0<len(content)<=10485760,'Maximaal 10 MB per bestand.')
            file_size+=len(content)
            check(file_size<=20971520,'Maximaal 20 MB samen, inclusief bestaande bestanden.')
            s.add('drawings',part=pid,ext=f['ext'],data=content)
    if draft is not None:
        for table,column in [('drawings','part'),('catalog','part'),('specifications','object_id')]:
            s.sql('DELETE FROM '+table+' WHERE '+column+' IN (SELECT id FROM parts WHERE request=? AND position<0)',rid)
        s.sql('DELETE FROM parts WHERE request=? AND position<0',rid)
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
    hours=discount=0
    if cap:
        choice=next((x for x in flex_for(s,i['supplier'],r,parts) if x['flexid']==cap),None)
        check(choice and choice['week']<=delivery and valid<=choice['week'],'De gekozen productieperiode past niet meer.')
        hours=number(d,'hours',1,choice['hours']) if 'hours' in d else choice['hours']
        discount=choice['discount']
    gross=setup+shipping+sum(p['qty']*prices[p['id']] for p in parts)
    saving=(gross*discount+5000)//10000
    conditions=field(d,'conditions',800,True)
    contact_guard(s,i['supplier'],conditions)
    old=s.one('SELECT * FROM bids WHERE invitation=?',i['id'])
    payload=dict(delivery=delivery,valid=valid,setup=setup,shipping=shipping,discount=discount,saving=saving,total=gross-saving,capacity=cap,conditions=conditions,created=now())
    if old:
        b=old['id']
        check(d.get('version')==version(s,b),'Deze offerte is al gewijzigd. Vernieuw het overzicht.')
        s.add('versions',bid=b,snapshot=json.dumps(bid_view(s,old)),created=now())
        s.sql('DELETE FROM prices WHERE bid=?',b)
        s.sql('DELETE FROM flex_quotes WHERE bid=?',b)
        s.sql('UPDATE bids SET '+','.join(k+'=?' for k in payload)+' WHERE id=?',*payload.values(),b)
    else:
        b=s.add('bids',invitation=i['id'],**payload)
    save_options(s,b,d,parts)
    s.sql('INSERT INTO responses VALUES(?,?) ON CONFLICT(invitation) DO NOTHING',i['id'],now())
    if cap:s.sql('INSERT INTO flex_quotes VALUES(?,?)',b,hours)
    for k,v in prices.items():s.sql('INSERT INTO prices VALUES(?,?,?)',b,k,v)
    notify(s,r['buyer'],'Offerte ontvangen','Bekijk de prijs en leverdatum in Mijn NMU.',r['id'])

def version(s,key):
    return s.one('SELECT count(*) n FROM versions WHERE bid=?',key)['n']+1

def bid_view(s,b):
    v=public(b,'capacity')
    v['extras']=options(s,b['id'])
    v['version']=version(s,b['id'])
    v['hours']=hours_for(s,b)
    v['units']={x['part']:x['unit'] for x in s.many('SELECT * FROM prices WHERE bid=?',b['id'])}
    if b['capacity']:v['week']=s.get('capacity',b['capacity'])['week']
    return v

def change(s,u,action,d):
    c=u['company']
    ident=field(d,'id',32,True)
    owner=u['role']=='owner'
    if action=='support':
        topic=field(d,'topic')
        check(topic in ('Bestanden','Technische storing','Toegang','Anders'))
        check(not s.one("SELECT id FROM support WHERE company=? AND answer='' AND topic=?",c,topic),'Er staat al een vraag open in deze categorie.')
        ident=s.add('support',company=c,topic=topic,body=field(d,'body',900),created=now())
        for a in s.many("SELECT DISTINCT company FROM users WHERE role='admin'"):
            notify(s,a['company'],'Technische vraag',topic,'beheer')
    elif action=='resolve':
        require(u['role']=='admin')
        t=s.get('support',ident)
        check(not t['answer'],'Deze vraag is al beantwoord.')
        s.sql('UPDATE support SET answer=? WHERE id=?',field(d,'answer',900),ident)
        notify(s,t['company'],'Antwoord van technische ondersteuning','Bekijk het antwoord in je bedrijfsomgeving.','bedrijf')
    elif action=='preference':
        i=s.get('invitations',ident)
        require(owner and s.get('requests',i['request'])['buyer']==c and s.one('SELECT o.id FROM orders o JOIN bids b ON b.id=o.bid WHERE b.invitation=?',ident))
        check(d.get('preference') in ('normal','preferred','exclude'))
        s.sql('INSERT INTO relations VALUES(?,?,?) ON CONFLICT(buyer,supplier) DO UPDATE SET preference=excluded.preference',c,i['supplier'],d['preference'])
    elif action=='withdraw':
        i=s.get('invitations',ident)
        r=s.get('requests',i['request'])
        require(i['supplier']==c and r['state']=='open' and not i['declined'] and s.one('SELECT id FROM bids WHERE invitation=?',ident))
        s.sql('UPDATE invitations SET declined=1 WHERE id=?',ident)
        s.sql('INSERT INTO withdrawals VALUES(?,?)',ident,now())
        notify(s,r['buyer'],'Offerte ingetrokken','Bekijk de overige offertes.',r['id'])
        refresh(s,r)
    elif action=='toggleCompany':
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
    elif action=='profile':
        require(owner)
        contact_guard(s,c,field(d,'certs',250,True))
        check(not d.get('available') or 'town' in d,'Vul je productieprofiel in.')
        if 'town' in d:
            town=field(d,'town',80,True)
            lead=number(d,'lead',0,365)
            check(not d.get('domestic') or town,'Vul je productielocatie in.')
            check(not d.get('available') or (town and lead and s.one('SELECT id FROM machines WHERE company=? AND active=1',c)),'Vul locatie en doorlooptijd in en voeg een machine toe voordat je activeert.')
            s.sql('''INSERT INTO workshops VALUES(?,?,?,?,?,?) ON CONFLICT(company) DO UPDATE SET town=excluded.town,
                domestic=excluded.domestic,lead=excluded.lead,digestmail=excluded.digestmail,flexmail=excluded.flexmail''',
                c,town,int(d.get('domestic') is True),lead,int(d.get('digestmail') is True),int(d.get('flexmail') is True))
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
    elif action in ('machine','updateMachine'):
        require(owner)
        metals=d.get('materials')
        check(isinstance(metals,list) and metals and all(v in METALS for v in metals) and d.get('tech') in TECH)
        low,high=number(d,'minimum'),number(d,'maximum')
        check(low<=high)
        values=dict(name=field(d,'name'),tech=d['tech'],materials=','.join(metals),minimum=low,maximum=high,**dimensions(d))
        if action=='updateMachine':
            m=s.get('machines',ident)
            require(m['company']==c and m['active'])
            check(m['tech']==d['tech'],'Archiveer de machine als de bewerking verandert.')
            s.sql('UPDATE machines SET '+','.join(k+'=?' for k in values)+' WHERE id=?',*values.values(),ident)
        else:ident=s.add('machines',company=c,**values)
        store_attrs(s,ident,d,True)
    elif action=='retire':
        require(owner and s.get('machines',ident)['company']==c)
        s.sql('UPDATE machines SET active=0 WHERE id=?',ident)
        s.sql("UPDATE capacity SET state='closed' WHERE machine=? AND state='open'",ident)
    elif action=='capacity':
        m=s.get('machines',field(d,'machine'))
        require(owner and m['company']==c and m['active'])
        ident=add_week(s,d,m)
    elif action=='editFlex':
        f=s.get('capacity',ident)
        m=s.get('machines',f['machine'])
        require(owner and m['company']==c and m['active'] and f['week']>=today().isoformat())
        used=booked(s,ident)
        hours=number(d,'hours',max(1,used),168)
        state='booked' if used==hours else ('closed' if f['state']=='closed' else 'open')
        s.sql('UPDATE capacity SET hours=?,discount=?,state=? WHERE id=?',hours,number(d,'discount',0,3000),state,ident)
    elif action=='toggleFlex':
        f=s.get('capacity',ident)
        m=s.get('machines',f['machine'])
        require(owner and m['company']==c and m['active'] and f['state']!='booked')
        s.sql('UPDATE capacity SET state=? WHERE id=?','closed' if f['state']=='open' else 'open',ident)
    elif action in ('new','revise'):
        ident=new_request(s,c,d,ident if action=='revise' else None)
    elif action in ('match','send','cancel'):
        r=s.get('requests',ident)
        require(c==r['buyer'] and r['state'] in ('draft','open'))
        if action=='cancel':
            s.sql("UPDATE requests SET state='closed' WHERE id=?",ident)
            for i in s.many('SELECT supplier FROM invitations WHERE request=? AND sent IS NOT NULL',ident):
                notify(s,i['supplier'],'Aanvraag gesloten','De inkoper heeft de aanvraag gesloten.',ident)
        else:
            require(r['state'] in ('draft','open'))
            check(r['deadline']>=today().isoformat(),'De deadline is verstreken.')
            if action=='match':refresh(s,r)
            else:
                ids=d.get('invites')
                check(isinstance(ids,list) and 1<=len(ids)<=5 and all(isinstance(k,str) for k in ids) and len(set(ids))==len(ids),'Kies één tot vijf fabrikanten.')
                sent=s.one('SELECT count(*) AS n FROM invitations WHERE request=? AND sent IS NOT NULL',ident)['n']
                check(sent+len(ids)<=5,'Maximaal vijf ontvangers per aanvraag.')
                valid=candidates(s,r,parts_for(s,r))
                for k in ids:
                    i=s.get('invitations',k)
                    require(i['request']==ident and not i['sent'])
                    check(i['supplier'] in valid,'De mogelijkheden zijn gewijzigd. Zoek opnieuw.')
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
            if r['state']!='awarded':contact_guard(s,c,body)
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
                s.sql('INSERT INTO responses VALUES(?,?) ON CONFLICT(invitation) DO NOTHING',ident,now())
                refresh(s,r)
                notify(s,other,'Uitnodiging afgewezen','Een fabrikant ziet af van een offerte.',r['id'])
            elif action=='bid':
                access(s,u,r)
                check(c in candidates(s,r,parts_for(s,r)),'Je profiel past niet meer bij deze aanvraag.')
                make_bid(s,i,r,d)
            else:
                b=s.one('SELECT * FROM bids WHERE invitation=?',ident)
                check(b and b['valid']>=today().isoformat() and s.get('companies',other)['active'],'Deze offerte is niet meer beschikbaar.')
                check(other in candidates(s,r,parts_for(s,r)),'De fabrikant voldoet niet meer aan je selectie. Zoek opnieuw.')
                check(d.get('version',1)==version(s,b['id']),'Deze offerte is gewijzigd. Controleer eerst de nieuwe prijs.')
                if b['capacity']:
                    cap=s.get('capacity',b['capacity'])
                    left=remaining(s,cap)
                    used=hours_for(s,b)
                    check(cap['state']=='open' and cap['week']>=today().isoformat() and left>=used,'Onvoldoende vrije uren. Vraag een aangepaste offerte.')
                    if left==used:s.sql("UPDATE capacity SET state='booked' WHERE id=?",cap['id'])
                s.sql("UPDATE requests SET state='awarded' WHERE id=?",r['id'])
                order=s.add('orders',bid=b['id'],request=r['id'],created=now())
                s.add('milestones',order_id=order,state='confirmed',created=now())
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
            s.add('milestones',order_id=ident,state=state,created=now())
            supplier=s.get('invitations',s.get('bids',o['bid'])['invitation'])['supplier']
            notify(s,supplier if buyer else r['buyer'],{'production':'Productie gestart','shipped':'Opdracht verzonden','done':'Ontvangst bevestigd'}[state],'Bekijk de voortgang van je opdracht.',r['id'])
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
    result['codesLeft']=s.one('SELECT count(*) n FROM recovery_codes WHERE person=?',u['id'])['n']
    result.update(workshop=workshop(s,c),quality=quality(s,c),support=s.many('SELECT * FROM support WHERE company=? ORDER BY created DESC',c))
    result.update(rules=RULES,fields=FIELDS,commercial=report(s,c))
    for machine in result['machines']:machine['attrs']=attributes(s,machine['id'])
    for f in result['calendar']:f['remaining']=remaining(s,f)
    result['performance']=s.one('''SELECT count(*) AS completed, AVG(o.rating) AS score FROM orders o
       JOIN bids b ON b.id=o.bid JOIN invitations i ON i.id=b.invitation WHERE i.supplier=? AND o.state='done' ''',c)
    result['sales']=s.one('''SELECT count(*) AS invited, count(b.id) AS quoted,count(o.id) AS won
       FROM invitations i LEFT JOIN bids b ON b.invitation=i.id LEFT JOIN orders o ON o.bid=b.id
       WHERE i.supplier=? AND i.sent IS NOT NULL''',c)
    if u['role']=='admin':
        result['admin']=dict(metrics=administration(s),support=s.many("SELECT * FROM support WHERE answer='' ORDER BY created"),commercial=report(s),companies=s.many('SELECT * FROM companies ORDER BY created DESC'),
          events=s.many('SELECT action,created FROM events ORDER BY created DESC LIMIT 60'),
          counts=[s.one('SELECT count(*) n FROM '+t)['n'] for t in ['companies','requests','bids','orders']],
          unmatched=s.one('SELECT count(*) n FROM requests r WHERE state IN (\'draft\',\'open\') AND NOT EXISTS (SELECT id FROM invitations WHERE request=r.id)')['n'],
          volume=s.one('SELECT COALESCE(sum(total),0) n FROM orders o JOIN bids b ON b.id=o.bid')['n'],
          queue=s.one('SELECT count(*) n FROM notifications WHERE sent IS NULL')['n'])
    for r in s.many('''SELECT * FROM requests WHERE buyer=? OR id IN
        (SELECT request FROM invitations WHERE supplier=? AND sent IS NOT NULL AND declined=0) ORDER BY created DESC''',c,c):
        buyer=r['buyer']==c
        inv=s.many('SELECT * FROM invitations WHERE request=? AND (supplier=? OR ?=1) ORDER BY alias',r['id'],c,int(buyer))
        o=s.one('SELECT * FROM orders WHERE request=?',r['id'])
        winner=s.get('bids',o['bid'])['invitation'] if o else None
        if not buyer and (r['state']=='closed' or (r['state']=='open' and r['deadline']<today().isoformat()) or (o and winner!=inv[0]['id'])):continue
        if o:o['timeline']=s.many('SELECT state,created FROM milestones WHERE order_id=? ORDER BY created',o['id'])
        row=dict(public(r,'buyer'),own=buyer,parts=[],offers=[],order=o)
        if buyer:row.update(sourcing(s,r['id']))
        locked=not buyer and r['nda'] and not inv[0]['accepted']
        if locked:row['title']='Vertrouwelijke aanvraag'
        for p in parts_for(s,r):
            if locked:row['parts'].append(dict(tech=p['tech'],qty=p['qty'],material=p['material']))
            else:
                files=s.many('SELECT id,ext FROM drawings WHERE part=?',p['id'])
                if buyer:p['article']=(s.one('SELECT article FROM catalog WHERE part=?',p['id']) or {}).get('article','')
                row['parts'].append(dict(p,files=files))
        for i in inv:
            if r['state'] not in ('draft','open') and not i['sent']:continue
            item=public(i,'supplier','signer')
            supplier=s.get('companies',i['supplier'])
            item['certs']=supplier['certs']
            item['performance']=reputation(s,i['supplier'])
            item['rating']=s.one('''SELECT ROUND(AVG(o.rating),1) AS score FROM orders o JOIN bids b ON b.id=o.bid
                JOIN invitations v ON b.invitation=v.id WHERE v.supplier=?''',i['supplier'])['score']
            flex=flex_for(s,i['supplier'],r,parts_for(s,r))
            item['flex']=bool(flex)
            if buyer:
                item['match']=score_match(s,r,i['supplier'],flex)
                item['quality']=quality(s,i['supplier'])
                item['overdue']=bool(i['sent'] and not i['declined'] and now()-i['sent']>=172800)
            if not buyer and not locked:row['options']=flex
            if winner==i['id']:
                peer=i['supplier'] if buyer else r['buyer']
                row['contact']=s.one("SELECT c.name,c.kvk,u.email FROM companies c JOIN users u ON u.company=c.id WHERE c.id=? AND u.role='owner'",peer)
            item['won']=winner==i['id']
            item['messages']=s.many('''SELECT m.body,m.created,(u.company=?) AS own FROM messages m JOIN users u ON u.id=m.sender
                WHERE invitation=? ORDER BY m.created''',c,i['id'])
            b=s.one('SELECT * FROM bids WHERE invitation=?',i['id'])
            if b:
                item['bid']=bid_view(s,b)
                item['bid']['history']=[json.loads(h['snapshot']) for h in s.many('SELECT snapshot FROM versions WHERE bid=? ORDER BY created',b['id'])]
                if not buyer:item['bid']['capacity']=b['capacity']
                item['bid']['usable']=not i['declined'] and b['valid']>=today().isoformat() and bool(supplier['active'])
                if b['capacity']:
                    cap=s.get('capacity',b['capacity'])
                    item['bid']['usable'] &= cap['state']=='open' and cap['week']>=today().isoformat() and remaining(s,cap)>=item['bid']['hours']
                item['bid']['saved']=bool(s.one('SELECT bid FROM bookmarks WHERE company=? AND bid=?',c,b['id']))
            row['offers'].append(item)
        result['requests'].append(row)
    return result
