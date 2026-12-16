"""Gedeelde specificaties, planning en bedrijfsrapportage voor de pilot."""
import json
from core import *

# De browser bouwt beide formulieren uit dezelfde lijst. Onbekend is geen match
# voor een harde eis. Nabehandelingen zijn exacte, afzonderlijke keuzen.
FIELDS = {
 'axes':['Assen','Max. assen','min',3,5],
 'tol':['Tolerantie ± (µm)','Kleinste tolerantie ± (µm)','max',1,10000],
 'rough':['Max. Ra (µm)','Min. Ra (µm)','max',0.01,100],
 'bar':['Staafdiameter (mm)','Max. staafdoorlaat (mm)','min',0.1,2000],
 'thread':['Schroefdraad','Ondersteunde schroefdraad','set','Metrisch','UNC','UNF','BSP'],
 'finish':['Nabehandeling','Nabehandelingen','set','Anodiseren','Stralen','Verzinken','Polijsten','Lak','Poedercoating'],
 'quality':['Snijkwaliteit','Snijkwaliteiten','set','Standaard','Fijn','Oxidevrij'],
 'deburr':['Ontbramen','Ontbramen','set','Vereist'],
 'length':['Kantlengte (mm)','Max. kantlengte (mm)','min',1,30000],
 'bends':['Aantal zettingen','Max. zettingen per deel','min',1,500],
 'radius':['Binnenradius (mm)','Min. binnenradius (mm)','max',0.01,2000],
 'coat':['Coating','Coatings','set','Poedercoating','Natlak','Verzinken']
}
RULES=dict(zip(TECH,[
 ['axes','tol','rough','finish'],['bar','thread','tol','rough','finish'],
 ['quality','deburr','tol','finish'],['length','bends','radius','coat','tol']
]))

def attributes(s,key):
    r=s.one('SELECT attributes FROM specifications WHERE object_id=?',key)
    return json.loads(r['attributes']) if r else {}

def store_attrs(s,key,d,machine=False):
    data=d.get('attrs',{})
    check(isinstance(data,dict) and set(data)<=set(RULES[d['tech']]),'Controleer de techniek en kenmerken.')
    values={}
    for k,v in data.items():
        name,_,rule,*limits=FIELDS[k]
        if v in ('',None,[]):continue
        if rule=='set':
            selected=v if machine else [v]
            check(isinstance(selected,list) and all(t in limits for t in selected),'Controleer '+name)
            values[k]=selected if machine else v
        else:
            check(re.fullmatch(r'\d{1,6}(?:[.]\d{1,3})?',str(v)) and limits[0]<=float(v)<=limits[1], 'Controleer '+name)
            check(k not in ('bends','axes') or float(v).is_integer(), 'Vul een heel aantal in.')
            values[k]=float(v)
    s.sql('DELETE FROM specifications WHERE object_id=?',key)
    s.sql('INSERT INTO specifications VALUES(?,?)',key,json.dumps(values))

def meets(machine,part):
    for k,v in part.items():
        if k not in machine:return False
        rule=FIELDS[k][2]
        if rule=='set' and v not in machine[k]:return False
        if rule=='min' and machine[k]<v:return False
        if rule=='max' and machine[k]>v:return False
    return True

def contact_guard(s,company,*values):
    text=' '.join(values).casefold()
    name=s.get('companies',company)['name'].strip().casefold()
    match=re.search(r'@|https?://|www\.|\b[\w-]+\.(?:nl|com|net|be|eu|de|org|io)\b|(?:\+31|0031|(?<!\d)0)(?:[\s().-]*\d){9}(?!\d)',text)
    check(not match and not (len(name)>=4 and name in text),'Verwijder contactgegevens of je bedrijfsnaam. Je kunt deze na gunning delen.')

def booked(s,cap):
    # Oude boekingen zonder urenregel gebruikten de volledige week.
    return s.one('''SELECT COALESCE(SUM(COALESCE(q.hours,f.hours)),0) AS n
        FROM orders o JOIN bids b ON b.id=o.bid JOIN capacity f ON f.id=b.capacity
        LEFT JOIN flex_quotes q ON q.bid=b.id WHERE f.id=?''',cap)['n']

def remaining(s,cap):
    return max(0,cap['hours']-booked(s,cap.get('flexid',cap['id'])))

def hours_for(s,b):
    if not b['capacity']:return 0
    q=s.one('SELECT hours FROM flex_quotes WHERE bid=?',b['id'])
    return q['hours'] if q else s.get('capacity',b['capacity'])['hours']

def reputation(s,company):
    deliveries=s.many('''SELECT o.delivered,b.delivery FROM orders o JOIN bids b ON b.id=o.bid
      JOIN invitations i ON i.id=b.invitation WHERE i.supplier=? AND o.delivered IS NOT NULL''',company)
    count=len(deliveries)
    ontime=sum(datetime.fromtimestamp(v['delivered'],ZONE).date().isoformat()<=v['delivery'] for v in deliveries)
    return dict(count=count,ontime=round(100*ontime/count) if count else None)

def report(s,company=None):
    """Zelfde periode en definities voor fabrikanten en beheer."""
    cutoff=now()-30*86400
    clause=' AND i.supplier=?' if company else ''
    args=(company,) if company else ()
    offers=s.many('''SELECT i.sent,i.supplier,b.created AS submitted,b.total,b.capacity,b.id AS bid,
        o.created AS awarded,r.buyer,r.id AS request FROM invitations i JOIN requests r ON i.request=r.id
        LEFT JOIN bids b ON b.invitation=i.id LEFT JOIN orders o ON o.bid=b.id
        WHERE i.sent IS NOT NULL'''+clause,*args)
    incoming=[x for x in offers if x['sent']>=cutoff]
    quotes=[x for x in offers if (x['submitted'] or 0)>=cutoff]
    orders=[x for x in offers if (x['awarded'] or 0)>=cutoff]
    previous={(x['buyer'],x['supplier']) for x in offers if x['awarded'] and x['awarded']<cutoff}
    new={(x['buyer'],x['supplier']) for x in orders}-previous
    flex=[x for x in orders if x['capacity']]
    days=[]
    for n in reversed(range(6)):
        a,b=cutoff+n*432000,cutoff+(n+1)*432000
        days.append(dict(day=datetime.fromtimestamp(a,ZONE).strftime('%d/%m'),
          sent=sum(a<=x['sent']<b for x in incoming),
          bids=sum(a<=x['submitted']<b for x in quotes),
          orders=sum(a<=x['awarded']<b for x in orders)))
    seen=s.one('SELECT count(*) n FROM coverage WHERE created>=?'+(' AND company=?' if company else ''),cutoff,*args)['n']
    return dict(matches=seen,invited=len(incoming),quotes=len(quotes),orders=len(orders),customers=len(new),
        conversion=round(100*sum(bool(x['awarded']) for x in quotes)/len(quotes)) if quotes else None,
        value=sum(x['total'] for x in orders),flex=sum(x['total'] for x in flex),
        hours=sum(hours_for(s,dict(capacity=x['capacity'],id=x['bid'])) for x in flex),
        response=round(sum(x['submitted']-x['sent'] for x in quotes)/3600/len(quotes),1) if quotes else None,
        trend=list(reversed(days)))

def record_matches(s,r,ids):
    for company in ids:
        s.sql('INSERT INTO coverage VALUES(?,?,?) ON CONFLICT(request,company) DO NOTHING',r['id'],company,now())

def add_week(s,d,m):
    start=date.fromisoformat(day(d,'week'))
    check(start.weekday()==0,'Kies de maandag van de productieweek.')
    result=None
    for n in range(number(d,'repeat',1,12) if 'repeat' in d else 1):
        week=(start+timedelta(days=n*7)).isoformat()
        check(not s.one('SELECT id FROM capacity WHERE machine=? AND week=?',m['id'],week),'Er bestaat al een aanbod voor '+week+'. Er is niets gewijzigd.')
        result=s.add('capacity',machine=m['id'],week=week,hours=number(d,'hours',1,168),discount=number(d,'discount',0,3000))
    return result
