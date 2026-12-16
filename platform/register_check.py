"""Vergelijk KVK-nummer en naam. Nooit als bewijs van vertegenwoordigingsbevoegdheid gebruiken."""
from core import db, os, re, audit
import httpx

def compare(kvk,name,key,client):
    if not re.fullmatch('[0-9]{8}',kvk):return 'invalid'
    response=client.get('https://api.kvk.nl/api/v1/basisprofielen/'+kvk,headers={'apikey':key,'Accept':'application/json'})
    if response.status_code==404:return 'missing'
    response.raise_for_status()
    entry=response.json()
    if entry.get('kvkNummer')!=kvk:return 'mismatch'
    choices=[entry.get('naam'),entry.get('statutaireNaam')]
    choices.extend(v.get('naam') for v in entry.get('handelsnamen') or [])
    return 'match' if name.strip().casefold() in {v.strip().casefold() for v in choices if v} else 'mismatch'

def check_pending():
    key=os.environ['KVK_API_KEY']
    with db(write=False) as s:
        rows=s.many("""SELECT c.* FROM companies c WHERE active=1 AND verified=0 AND
          EXISTS (SELECT id FROM users WHERE company=c.id AND role='owner' AND verified=1)""")
    with httpx.Client(timeout=8,follow_redirects=False) as client:
        for c in rows:
            outcome=compare(c['kvk'],c['name'],key,client)
            with db() as s:
                if s.get('companies',c['id'])['name']!=c['name']:continue
                s.sql('UPDATE companies SET verified=? WHERE id=?',1 if outcome=='match' else -1,c['id'])
                audit(s,None,'register-'+outcome,c['id'])
if __name__=='__main__':check_pending()
