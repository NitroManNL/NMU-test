"""SQLite-kopie en herstel naar een nieuwe, afzonderlijke map."""
import argparse
from contextlib import closing
import os
from pathlib import Path
import sqlite3

from core import DATA


def validate(conn):
    if conn.execute('PRAGMA integrity_check').fetchall() != [('ok',)]:
        raise ValueError('Integriteitscontrole mislukt.')
    if conn.execute('PRAGMA foreign_key_check').fetchone():
        raise ValueError('Ongeldige verwijzingen in de database.')
    tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    required = {'users','companies','orders','requests','drawings','tokens','notifications','bids','parts','capacity'}
    if not required <= tables:
        raise ValueError('Geen complete NMU-pilotdatabase.')


def copy_database(source, target, restore=False):
    if os.getenv('NMU_DATABASE_URL'):
        raise ValueError('Gebruik de back-upvoorziening van de PostgreSQL-host.')
    source, target = Path(source).resolve(), Path(target).absolute()
    if not source.is_file() or source.stat().st_size == 0:
        raise ValueError('Geen bestaande pilotdatabase.')
    with closing(sqlite3.connect(source.as_uri()+'?mode=ro', uri=True)) as src:
        src.execute('BEGIN')
        validate(src)
        if restore:
            target.mkdir(mode=0o700, exist_ok=False)
            target = target/'pilot.sqlite'
        os.close(os.open(target, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
        try:
            with closing(sqlite3.connect(target)) as dst:
                src.backup(dst)
                if restore:
                    # Oude sessies en eenmalige links mogen niet opnieuw werken.
                    with dst:
                        dst.execute('DELETE FROM tokens')
                        dst.execute("UPDATE notifications SET body='Vervallen', sent=0 WHERE target LIKE '@%'")
                        dst.execute("UPDATE notifications SET sent=0 WHERE sent IS NULL")
                validate(dst)
        except BaseException:
            target.unlink(missing_ok=True)
            raise
    return target


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--restore', type=Path, metavar='KOPIE')
    parser.add_argument('target', type=Path, help='Nieuw bestand of bij herstel een nieuwe map')
    args = parser.parse_args()
    try:
        path = copy_database(args.restore or DATA/'pilot.sqlite', args.target, args.restore is not None)
    except (OSError, sqlite3.Error, ValueError) as error:
        parser.exit(1, f'Niet uitgevoerd. {error}\n')
    print('Herstel gecontroleerd.' if args.restore else 'Back-up gecontroleerd.', path)
