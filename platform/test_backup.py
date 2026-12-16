import os
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch
from contextlib import closing, redirect_stdout
import io

import core
import sample
from backup import copy_database


class Restore(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.enterContext(patch.object(core,'DATA',self.root))
        self.enterContext(patch.dict(os.environ, NMU_DATABASE_URL=''))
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
