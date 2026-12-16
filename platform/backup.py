"""SQLite-kopie, geverifieerd archief en herstel in een nieuwe map."""
import argparse
from contextlib import closing, contextmanager
import hashlib
import hmac
import os
from pathlib import Path
import secrets
import sqlite3
import tempfile

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

import core
import vault

MAGIC = b'NMU-SQLITE-1\0'
REPOSITORY = core.ROOT.parent
CHUNK = 1024 * 1024


def validate(conn):
    if conn.execute('PRAGMA integrity_check').fetchall() != [('ok',)]:
        raise ValueError('Integriteitscontrole mislukt.')
    if conn.execute('PRAGMA foreign_key_check').fetchone():
        raise ValueError('Ongeldige verwijzingen in de database.')
    tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    required = {'users','companies','orders','requests','drawings','tokens','notifications','bids','parts','capacity'}
    if not required <= tables:
        raise ValueError('Geen complete NMU-pilotdatabase.')
    return tables


def sqlite_only():
    if os.getenv('NMU_DATABASE_URL'):
        raise ValueError('Gebruik de back-upvoorziening van de PostgreSQL-host.')


def exclusive(path):
    return open(path,'xb',opener=lambda p,flags: os.open(p,flags,0o600))


@contextmanager
def source_db(source):
    sqlite_only()
    path = Path(source).resolve()
    if not path.is_file() or path.stat().st_size == 0:
        raise ValueError('Geen bestaande pilotdatabase.')
    with closing(sqlite3.connect(path.as_uri()+'?mode=ro', uri=True)) as src:
        src.execute('BEGIN')
        yield src, validate(src)


def confirm_account_key(src,tables):
    if 'instance_info' not in tables:
        return
    row=src.execute('SELECT account_key_id FROM instance_info WHERE id=1').fetchone()
    key=vault.account_key(core.DATA,False)
    if not row or not hmac.compare_digest(row[0],vault.key_id(key)):
        raise ValueError('Verkeerde accountsleutel. Stel NMU_ACCOUNT_KEY_FILE in.')


def copy_database(source, target, restore=False):
    target = Path(target).absolute()
    with source_db(source) as (src,tables):
        if restore:
            confirm_account_key(src,tables)
            target.mkdir(mode=0o700, exist_ok=False)
            target = target/'pilot.sqlite'
        with exclusive(target):pass
        try:
            with closing(sqlite3.connect(target)) as dst:
                src.backup(dst)
                if restore:
                    with dst:
                        dst.execute('PRAGMA foreign_keys=ON')
                        dst.execute('DELETE FROM tokens')
                        if 'recovery_codes' in tables:dst.execute('DELETE FROM recovery_codes')
                        if 'maintenance_status' in tables:dst.execute('DELETE FROM maintenance_status')
                        if 'instance_info' in tables:
                            dst.execute('UPDATE instance_info SET instance_id=?',(core.uid(),))
                        dst.execute("UPDATE notifications SET body='Vervallen', sent=0 WHERE target LIKE '@%'")
                        dst.execute("UPDATE notifications SET sent=0 WHERE sent IS NULL")
                validate(dst)
        except BaseException:
            target.unlink(missing_ok=True)
            raise
    return target


def archive_key():
    config=os.getenv('NMU_BACKUP_KEY_FILE')
    if not config:
        raise ValueError('Stel NMU_BACKUP_KEY_FILE in.')
    return vault.read_key(config)


def stream(src,dst,cipher,size,*,encrypting):
    digest=hashlib.sha256()
    while size:
        chunk=src.read(min(size,CHUNK))
        if not chunk:raise ValueError('Afgebroken archief.')
        size-=len(chunk)
        block=cipher.update(chunk)
        dst.write(block)
        digest.update(chunk if encrypting else block)
    dst.write(cipher.finalize())
    return digest.digest()


def encrypt(source,target,key):
    nonce=secrets.token_bytes(12)
    header=MAGIC+nonce
    cipher=Cipher(algorithms.AES(key),modes.GCM(nonce)).encryptor()
    cipher.authenticate_additional_data(header)
    with source.open('rb') as src, exclusive(target) as dst:
        dst.write(header)
        checksum=stream(src,dst,cipher,source.stat().st_size,encrypting=True)
        dst.write(cipher.tag)
        dst.flush()
        os.fsync(dst.fileno())
    return checksum


def decrypt(source,target,key):
    with Path(source).open('rb') as src:
        header=src.read(len(MAGIC)+12)
        length=os.fstat(src.fileno()).st_size-len(header)-16
        if not header.startswith(MAGIC) or length<=0:
            raise ValueError('Ongeldig archief.')
        src.seek(-16,os.SEEK_END)
        cipher=Cipher(algorithms.AES(key),modes.GCM(header[-12:],src.read(16))).decryptor()
        cipher.authenticate_additional_data(header)
        src.seek(len(header))
        with exclusive(target) as dst:
            return stream(src,dst,cipher,length,encrypting=False)


def archive(source,target):
    sqlite_only()
    target=Path(target).absolute()
    if target.suffix!='.nmu':raise ValueError('Gebruik de extensie .nmu.')
    key=archive_key()
    if hmac.compare_digest(key,vault.account_key(core.DATA,False)):
        raise ValueError('Gebruik aparte sleutels voor accounts en archieven.')
    with tempfile.TemporaryDirectory(dir=core.DATA) as work, tempfile.TemporaryDirectory(dir=target.parent) as stage:
        snapshot=copy_database(source,Path(work)/'snapshot.sqlite')
        sealed=Path(stage)/'sealed'
        expected=encrypt(snapshot,sealed,key)
        snapshot.unlink()
        # De gekopieerde bytes worden pas als SQLite geopend na authenticatie van het gehele archief.
        actual=decrypt(sealed,snapshot,key)
        if not hmac.compare_digest(actual,expected):raise ValueError('Herstelcontrole mislukt.')
        with source_db(snapshot) as (src,tables):confirm_account_key(src,tables)
        os.link(sealed,target)
    return target


def from_archive(source,target=None):
    sqlite_only()
    with tempfile.TemporaryDirectory() as work:
        snapshot=Path(work)/'restore.sqlite'
        decrypt(source,snapshot,archive_key())
        if target is not None:return copy_database(snapshot,target,True)
        with source_db(snapshot) as (src,tables):
            confirm_account_key(src,tables)
            return src.execute('SELECT instance_id FROM instance_info WHERE id=1').fetchone()[0]


def backup_status(s):
    if s.pg:return {'state':'host'}
    if not os.getenv('NMU_BACKUP_DIR'):return {'state':'off'}
    return s.one("SELECT state,checked,succeeded FROM maintenance_status WHERE job='archive'") or {'state':'pending'}


def daily():
    destination=os.getenv('NMU_BACKUP_DIR')
    if not destination or os.getenv('NMU_DATABASE_URL'):return
    try:
        if check_daily(destination):
            record_result('ok')
    except Exception:
        record_result('error')
        raise


def check_daily(destination):
    folder=Path(destination).resolve()
    source=core.DATA/'pilot.sqlite'
    if folder.is_relative_to(REPOSITORY) or folder.is_relative_to(core.DATA.resolve()):
        raise ValueError('Kies een back-upmap buiten de repository en database.')
    if not folder.is_dir():raise ValueError('De back-upmap ontbreekt.')
    for name in ('NMU_BACKUP_KEY_FILE','NMU_ACCOUNT_KEY_FILE'):
        if os.getenv(name) and Path(os.environ[name]).resolve().is_relative_to(folder):
            raise ValueError('Bewaar sleutels buiten de back-upmap.')
    with core.db(write=False) as s:
        ident=s.one('SELECT instance_id FROM instance_info WHERE id=1')['instance_id']
        last=backup_status(s)
    day=core.today()
    path=folder/f'nmu-{ident}-{day.isoformat()}.nmu'
    if path.exists():
        if last['state']=='ok' and core.datetime.fromtimestamp(last['succeeded'],core.ZONE).date()==day:
            return
        if from_archive(path)!=ident:raise ValueError('Verkeerde database.')
    else:
        archive(source,path)
    return True


def record_result(state):
    with core.db() as s:
        stamp=core.now()
        s.sql("""INSERT INTO maintenance_status(job,checked,succeeded,state) VALUES('archive',?,?,?)
            ON CONFLICT(job) DO UPDATE SET checked=excluded.checked,state=excluded.state,
            succeeded=COALESCE(excluded.succeeded,maintenance_status.succeeded)""",
            stamp,stamp if state=='ok' else None,state)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    modes=parser.add_mutually_exclusive_group()
    modes.add_argument('--restore',type=Path,metavar='KOPIE')
    modes.add_argument('--check',action='store_true')
    modes.add_argument('--encrypt',action='store_true')
    modes.add_argument('--new-key',action='store_true')
    parser.add_argument('target',type=Path,help='Archief, nieuw sleutelbestand of nieuwe herstelmap')
    args=parser.parse_args()
    try:
        if args.new_key:
            vault.create_key(args.target)
            print('Nieuw sleutelbestand gemaakt.')
        elif args.check:
            from_archive(args.target)
            print('Archief gecontroleerd.')
        elif args.restore:
            if args.restore.suffix=='.nmu':from_archive(args.restore,args.target)
            else:copy_database(args.restore,args.target,True)
            print('Herstel gecontroleerd. Gebruik bij het starten de oorspronkelijke accountsleutel.')
        elif args.encrypt:
            archive(core.DATA/'pilot.sqlite',args.target)
            print('Versleutelde back-up en herstelcontrole geslaagd.')
        else:
            if args.target.suffix=='.nmu':raise ValueError('Gebruik --encrypt voor een .nmu-archief.')
            copy_database(core.DATA/'pilot.sqlite',args.target)
            print('Onversleutelde kopie gecontroleerd.')
    except InvalidTag:
        parser.exit(1,'De sleutel of de archiefinhoud klopt niet.\n')
    except (OSError, sqlite3.Error, ValueError) as error:
        parser.exit(1,f'Niet uitgevoerd. {error}\n')


if __name__=='__main__':main()
