"""Lokale consistente kopie met controle. Buiten de repository opslaan."""
from core import DATA,os,sqlite3,Path
import sys
if os.getenv('NMU_DATABASE_URL'):raise SystemExit('Gebruik de back-upvoorziening van de PostgreSQL-host.')
target=Path(sys.argv[1]).resolve()
if not (DATA/'pilot.sqlite').is_file():raise SystemExit('Geen bestaande pilotdatabase.')
with target.open('xb'):pass
target.chmod(0o600)
with sqlite3.connect(DATA/'pilot.sqlite') as src,sqlite3.connect(target) as dst:
    src.backup(dst)
    if dst.execute('PRAGMA integrity_check').fetchone()[0]!='ok':raise SystemExit('Herstelcontrole mislukt.')
print('Integriteitscontrole geslaagd.')
