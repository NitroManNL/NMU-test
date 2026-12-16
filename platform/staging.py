"""Tijdelijke NMU-testomgeving. Gebruik python staging.py of python staging.py --serve."""
import argparse
import json
import secrets
import shutil
import subprocess
import sys

from pathlib import Path

HERE = Path(__file__).resolve().parent

def configuration(serve=False):
    key = secrets.token_hex(32)
    url = f'postgresql://nmu_test:{key}@testdb/nmu_test'
    sql = (f"CREATE ROLE nmu_test LOGIN PASSWORD '{key}' NOSUPERUSER NOCREATEDB NOCREATEROLE;\n"
           "CREATE DATABASE nmu_test OWNER nmu_test;\n")
    common = dict(build={'context': '.', 'dockerfile': 'platform/Dockerfile'},
                  networks=['private'], read_only=True, tmpfs=['/tmp'],
                  cap_drop=['ALL'], security_opt=['no-new-privileges:true'],
                  depends_on={'testdb': {'condition': 'service_healthy'}})
    db = dict(image='postgres:16-bookworm', networks=['private'],
              environment={'POSTGRES_PASSWORD': secrets.token_hex(32)},
              tmpfs=['/var/lib/postgresql/data'],
              configs=[{'source':'init','target':'/docker-entrypoint-initdb.d/01-test.sql'}],
              healthcheck={'test':['CMD','pg_isready','-h','127.0.0.1','-U','postgres'],
                           'interval':'2s','timeout':'3s','retries':30})
    tests = dict(common, environment={'NMU_PG_TEST':'1','NMU_TEST_KEY':key},
                 volumes=['./platform/test_pilot.py:/srv/nmu/platform/test_pilot.py:ro'],
                 command=['python','-m','unittest','-v','test_pilot'])
    app = dict(common, environment={'NMU_DATABASE_URL':url,'NMU_ORIGIN':'http://127.0.0.1:8123'})
    for service in (app,tests):service['environment']['NMU_STAGE_KEY']=secrets.token_hex(32)
    networks={'private':{'internal':True}}
    if serve:
        networks['ui']={}
        app['networks']=['private','ui']
        app['ports']=['127.0.0.1:8123:8123']
    return dict(services=dict(testdb=db,tests=tests,app=app),
                networks=networks, configs={'init':{'content':sql}})

def run(serve):
    if not shutil.which('docker'):
        raise SystemExit('Docker ontbreekt. Installeer Docker met Compose v2.23.1 of hoger.')
    config=json.dumps(configuration(serve))
    project='nmu-'+secrets.token_hex(6)
    def compose(*args,check=True):
        return subprocess.run(['docker','compose','--project-directory',str(HERE.parent),
                               '-p',project,'-f','-',*args],cwd=HERE.parent,text=True,
                              input=config,check=check).returncode
    compose('config','--quiet')
    print('Tijdelijk project',project,flush=True)
    try:
        compose('build','tests','app')
        compose('up','-d','--wait','testdb')
        compose('run','--rm','--no-deps','-T','tests')
        compose('up','-d','--no-deps','app')
        # Test via loopback binnen de container. Geen publieke testpoort nodig.
        probe="""import httpx,time
with httpx.Client(base_url='http://127.0.0.1:8123',trust_env=False) as c:
    for _ in range(40):
        try:
            r=c.get('/app')
            break
        except httpx.ConnectError:
            time.sleep(.5)
    else:
        raise SystemExit('De applicatie start niet.')
    assert r.status_code==200 and 'Mijn NMU' in r.text
    assert c.get('/api/state').status_code==401
    assert c.post('/api/login',json={}).status_code==403
"""
        compose('exec','-T','app','python','-c',probe)
        print('PostgreSQL-tests en HTTP-controles geslaagd.',flush=True)
        if serve:
            print('Alleen fictieve gegevens op http://127.0.0.1:8123/app. Ctrl+C stopt en wist deze sessie.',flush=True)
            print('Typ post voor de lokale activatielinks of stop om af te sluiten.',flush=True)
            while True:
                choice=input('NMU > ').strip()
                if choice=='stop':break
                if choice=='post':compose('exec','-T','app','python','server.py','mail')
    finally:
        if compose('down','--volumes','--remove-orphans',check=False):
            print('Controleer de opruiming van '+project,file=sys.stderr)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--serve',action='store_true')
    try:run(parser.parse_args().serve)
    except (KeyboardInterrupt,EOFError):pass
