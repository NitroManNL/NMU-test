from contextlib import redirect_stdout
import io
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import core
import delivery


class Outbox(unittest.TestCase):
    def setUp(self):
        folder=self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.object(core,'DATA',Path(folder)))
        self.enterContext(patch.dict(os.environ,NMU_DATABASE_URL='',NMU_ACCOUNT_KEY_FILE='',
                       SMTP_USER='test',SMTP_PASSWORD='test',SMTP_HOST='local.invalid',
                       SMTP_FROM='pilot@example.invalid'))
        self.origin='https://test.invalid'
        self.client=self.enterContext(patch('delivery.smtplib.SMTP_SSL'))
        self.transport=self.client.return_value
        with core.db(init=True) as s:
            company=s.add('companies',name='Test',kvk='00000000',created=core.now())
            self.person=s.add('users',email='pilot@example.invalid',company=company,name='NMU',
                              role='owner',password='-',accepted=0,verified=1)
            core.notify(s,company,'Testbericht','Test','werk')

    def test_delivery_outside_transaction(self):
        def send(msg,**kwargs):
            with core.db() as s:
                core.audit(s,None,'write_during_send','test')
            self.assertIsNone(delivery.claim(self.origin))
            self.assertEqual(kwargs['to_addrs'],['pilot@example.invalid'])
        self.transport.send_message.side_effect=send
        self.assertEqual(delivery.process(self.origin),1)
        self.assertEqual(delivery.process(self.origin),0)
        self.assertEqual(self.transport.send_message.call_count,1)

    def test_retry_limit(self):
        self.client.side_effect=TimeoutError()
        clock=core.now()
        for attempt in range(4):
            with patch('core.now',return_value=clock):
                self.assertEqual(delivery.process(self.origin),0)
                self.assertEqual(self.client.call_count,attempt+1)
            clock+=1000
        with core.db() as s:self.assertEqual(delivery.metrics(s)['failed'],1)
        self.assertIsNone(delivery.claim(self.origin))

    def test_uncertain_delivery(self):
        self.transport.send_message.side_effect=TimeoutError()
        self.assertEqual(delivery.process(self.origin),0)
        with core.db() as s:self.assertEqual(delivery.metrics(s)['uncertain'],1)
        self.assertIsNone(delivery.claim(self.origin))

    def test_inbox_and_expiry(self):
        with core.db() as s:
            core.invite_mail(s,self.person,'reset')
            output=io.StringIO()
            with redirect_stdout(output):delivery.preview(s,self.origin)
            self.assertIn('/app#reset/',output.getvalue())
        with patch('core.now',return_value=core.now()+2000):
            self.assertEqual(delivery.process(self.origin),1)
        self.assertEqual(self.transport.send_message.call_count,1)
        self.assertNotIn('/reset/',str(self.transport.send_message.call_args))

    def test_invalid_configuration(self):
        with self.assertRaises(ValueError):delivery.process('http://127.0.0.1:8123')
        self.client.assert_not_called()
        with core.db() as s:self.assertEqual(delivery.metrics(s)['waiting'],1)
