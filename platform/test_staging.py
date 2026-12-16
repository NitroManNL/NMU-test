import subprocess
import unittest
from unittest.mock import patch
import staging

class Staging(unittest.TestCase):
    def test_isolation(self):
        for serve in (True,False):
            cfg=staging.configuration(serve)
            db,tests,app=[cfg['services'][k] for k in ('testdb','tests','app')]
            self.assertTrue(cfg['networks']['private']['internal'])
            self.assertEqual(db['networks'],['private'])
            self.assertNotIn('ports',db)
            self.assertNotIn('ports',tests)
            self.assertEqual(app.get('ports',[]),['127.0.0.1:8123:8123'] if serve else [])
            self.assertNotIn('NMU_DATABASE_URL',tests['environment'])
            self.assertNotEqual(tests['environment']['NMU_TEST_KEY'],db['environment']['POSTGRES_PASSWORD'])
            self.assertNotEqual(tests['environment']['NMU_STAGE_KEY'],app['environment']['NMU_STAGE_KEY'])
            self.assertNotIn('NMU_MAIL_AUTOMATIC',app['environment'])
            self.assertIn('NOSUPERUSER',cfg['configs']['init']['content'])
            self.assertNotIn('SMTP_HOST',app['environment'])
            self.assertNotIn('KVK_API_KEY',app['environment'])
            self.assertIn('/var/lib/postgresql/data',db['tmpfs'])

    def test_failed_tests_stop_launch_and_clean_up(self):
        calls=[]
        def fake(cmd,**kwargs):
            calls.append(cmd)
            if 'run' in cmd:raise subprocess.CalledProcessError(1,cmd)
            return subprocess.CompletedProcess(cmd,0)
        with patch.object(staging.shutil,'which',return_value='docker'),patch.object(subprocess,'run',side_effect=fake):
            with self.assertRaises(subprocess.CalledProcessError):staging.run(True)
        self.assertEqual(calls[-1][-3:],['down','--volumes','--remove-orphans'])
        self.assertFalse(any('up' in cmd and 'app' in cmd for cmd in calls))
