import os
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch
from contextlib import closing, redirect_stdout
import io

import backup, vault
import core
import sample
from backup import copy_database


class Restore(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.enterContext(patch.object(core,'DATA',self.root))
        self.enterContext(patch.dict(os.environ, NMU_DATABASE_URL='', NMU_ACCOUNT_KEY_FILE='', NMU_BACKUP_KEY_FILE='', NMU_BACKUP_DIR=''))
        self.source = self.root/'pilot.sqlite'
        self.archive = self.root/'copy.sqlite'

    def test_roundtrip(self):
        with redirect_stdout(io.StringIO()):
            sample.seed()
        with core.db() as s:
            user = s.one('SELECT id FROM users LIMIT 1')['id']
            core.ticket(s,user,'session',3600)
            core.invite_mail(s,user,'reset')
            part = s.one('SELECT id FROM parts LIMIT 1')['id']
            s.add('drawings',part=part,ext='pdf',data=b'voorbeeld')
        copy_database(self.source,self.archive)
        restored = copy_database(self.archive,self.root/'hersteld',True)
        with closing(sqlite3.connect(restored)) as db:
            db.execute('ATTACH DATABASE ? AS original',(str(self.source),))
            for table in ('users','orders','drawings','bids','capacity','requests'):
                for a,b in [('main','original'),('original','main')]:
                    self.assertFalse(db.execute(f'SELECT * FROM {a}.{table} EXCEPT SELECT * FROM {b}.{table}').fetchall())
            self.assertTrue(db.execute('SELECT 1 FROM original.tokens').fetchone())
            self.assertFalse(db.execute('SELECT 1 FROM tokens').fetchone())
            self.assertFalse(db.execute('SELECT 1 FROM notifications WHERE sent IS NULL').fetchone())
        with self.assertRaises(FileExistsError):
            copy_database(self.archive,restored.parent,True)
        with self.assertRaises(FileExistsError):
            copy_database(self.source,self.archive)

    def test_invalid_archive(self):
        self.archive.write_bytes(b'ongeldig')
        with self.assertRaises(sqlite3.DatabaseError):
            copy_database(self.archive,self.root/'hersteld',True)
        self.assertFalse((self.root/'hersteld').exists())
        with patch.dict(os.environ,NMU_DATABASE_URL='postgresql://test'):
            with self.assertRaises(ValueError):
                copy_database(self.archive,self.source)

    def test_encrypted_restore(self):
        from cryptography.exceptions import InvalidTag
        key=self.root/'archive.key'
        vault.create_key(key)
        os.environ['NMU_BACKUP_KEY_FILE']=str(key)
        target=self.root/'restored'
        archive=self.root/'pilot.nmu'
        with core.db(init=True) as s:
            company=s.add('companies',name='Testbedrijf',kvk='00000000',created=core.now())
            user=s.add('users',email='pilot@example.invalid',company=company,name='NMU',
                       role='owner',password='-',accepted=0)
            s.sql('INSERT INTO recovery_codes VALUES(?,?)',user,'test')
            s.add('notifications',person=user,subject='Test',target='bedrijf',
                  body='NMU-persoonlijk'*100000,created=core.now())
        backup.archive(self.source,archive)
        self.assertNotIn(b'NMU-persoonlijk',archive.read_bytes())
        with core.db() as s:
            self.assertEqual(backup.from_archive(archive),s.one('SELECT instance_id FROM instance_info')['instance_id'])
        wrong=self.root/'wrong.key'
        vault.create_key(wrong)
        with patch.dict(os.environ,NMU_BACKUP_KEY_FILE=str(wrong)):
            with self.assertRaises(InvalidTag):backup.from_archive(archive,target)
        with patch.dict(os.environ,NMU_ACCOUNT_KEY_FILE=str(wrong)):
            with self.assertRaises(ValueError):backup.from_archive(archive,target)
        self.assertFalse(target.exists())
        backup.from_archive(archive,target)
        with patch.object(core,'DATA',target),patch.dict(os.environ,NMU_ACCOUNT_KEY_FILE=str(self.root/'accounts.key')):
            with core.db(init=True) as s:
                self.assertEqual(s.get('users',user)['name'],'NMU')
                self.assertFalse(s.one('SELECT * FROM recovery_codes'))
        data=bytearray(archive.read_bytes())
        data[100]^=1
        archive.write_bytes(data)
        with self.assertRaises(InvalidTag):backup.from_archive(archive,self.root/'invalid')
        self.assertFalse((self.root/'invalid').exists())

    def test_daily_archive_and_error(self):
        folder=self.root/'backups'
        folder.mkdir()
        data=self.root/'data'
        os.environ['NMU_BACKUP_DIR']=str(folder)
        with patch.object(core,'DATA',data):
            self.enterContext(patch.object(backup,'REPOSITORY',self.root/'mock-repo'))
            with core.db(init=True):pass
            with self.assertRaises(ValueError):backup.daily()
            with core.db() as s:self.assertEqual(backup.backup_status(s)['state'],'error')
            key=self.root/'archive.key'
            vault.create_key(key)
            os.environ['NMU_BACKUP_KEY_FILE']=str(key)
            backup.daily()
            backup.daily()
            self.assertEqual(len(list(folder.iterdir())),1)
            with core.db() as s:self.assertEqual(backup.backup_status(s)['state'],'ok')
            with patch.object(core,'today',return_value=core.today()+core.timedelta(days=1)):
                backup.daily()
            self.assertEqual(len(list(folder.iterdir())),2)
            with patch.dict(os.environ,NMU_BACKUP_DIR=str(self.root/'missing')):
                with self.assertRaises(ValueError):backup.daily()
                with core.db() as s:
                    result=backup.backup_status(s)
                    self.assertEqual(result['state'],'error')
                    self.assertTrue(result['succeeded'])

    def test_migration(self):
        with core.db(init=True) as s:
            s.sql('DROP TABLE instance_info')
            company=s.add('companies',name='Testbedrijf',kvk='00000000',created=core.now())
            user=s.add('users',email='pilot@example.invalid',company=company,name='NMU',
                       role='owner',password='-',accepted=0,otp='Z'*32)
            core.ticket(s,user,'session',7200)
        with core.db(init=True) as s:
            self.assertFalse(s.one('SELECT * FROM tokens'))
            stored=s.get('users',user)['otp']
            self.assertNotEqual(stored,'Z'*32)
            self.assertEqual(vault.unseal(core.protection_key(s),'otp:'+user,stored),'Z'*32)
        with core.db(init=True) as s:self.assertEqual(s.get('users',user)['otp'],stored)
        (self.root/'accounts.key').rename(self.root/'reserve.key')
        with self.assertRaises(FileNotFoundError):
            with core.db(init=True):pass
        self.assertFalse((self.root/'accounts.key').exists())
