"""Controleer per omgeving de belofte aan de bezoeker en de bijbehorende knoppen."""
import re
import unittest
from pathlib import Path

import server


class Website(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.public = (Path(__file__).resolve().parent.parent / 'index.html').read_text()
        cls.private = server.home().body.decode()

    def test_trial_routes(self):
        for href in ('#offerte', '#aansluiten', '#mijn-nmu'):
            self.assertIn(f'href="{href}"', self.public)
            self.assertNotIn(f'href="{href}"', self.private)
        for href in ('/app#nieuw', '/app#registreren', '/app#aanvragen'):
            self.assertIn(f'href="{href}"', self.private)
            self.assertNotIn(f'href="{href}"', self.public)
        self.assertIn('Vergelijk voorbeeldoffertes →', self.public)
        self.assertIn('Bekijk je aanvragen →', self.private)

    def test_storage_and_planning(self):
        for notice in ('Je aanvraag wordt niet verstuurd.', 'Voorbeeld bewaren',
                       'In de openbare pilot blijft je tekening op je apparaat.'):
            self.assertIn(notice, self.public)
            self.assertNotIn(notice, self.private)
        for notice in ('Naar mijn planning', 'De pilot bewaart testbestanden op de server.'):
            self.assertIn(notice, self.private)
            self.assertNotIn(notice, self.public)
        self.assertNotIn('<!--pilot:', self.private)
        self.assertEqual(self.public.count('<!--pilot:'), self.public.count('<!--/pilot-->'))

    def test_public_offer_examples(self):
        for page in (self.public, self.private):
            buyer = re.search(r'<div id="faqBuyer"[^>]*>(.*?)</div>', page, re.S)
            self.assertIsNotNone(buyer)
            self.assertIn('maximaal vijf fabrikanten', buyer[1])
            self.assertIn('CNC-frezen, CNC-draaien, lasersnijden en plaatbewerking', page)
            self.assertIn('De hele pilot is gratis', page)
            self.assertIn('Voor een volgende versie willen we AI', page)
