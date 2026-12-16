"""Start een afgeschermde lokale oefenomgeving met elke keer een nieuw testbestand."""
from pathlib import Path
import os,subprocess,sys,venv,webbrowser,threading,uuid
root=Path(__file__).resolve().parent
os.chdir(root)
if os.getenv('NMU_DATABASE_URL') or os.getenv('NMU_ORIGIN'):
    raise SystemExit('Dit startscript is alleen voor lokaal testen zonder externe koppelingen.')
os.environ['NMU_MAIL_AUTOMATIC']='0'
os.environ.pop('NMU_BACKUP_DIR',None)
env=root/'.venv'
python=env/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
if not python.exists():venv.create(env,with_pip=True)
run=lambda *args:subprocess.run([str(python),*args],check=True)
run('-m','pip','install','-r','requirements.txt')
os.environ['NMU_DATA']=str(root/'local'/('test-'+uuid.uuid4().hex[:8]))
print('Oefengegevens worden bewaard in',os.environ['NMU_DATA'],flush=True)
run('sample.py')
print('Kies hierboven een account en gebruik het wachtwoord ernaast. Stop met Ctrl+C.',flush=True)
threading.Timer(2,lambda:webbrowser.open('http://127.0.0.1:8123/app')).start()
run('server.py')
