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

    def test_visual_assets(self):
        for source in (self.public, self.private):
            for name in ('assets/nmu.css', 'assets/language.js', 'assets/language.css', 'assets/viewer.js', 'id="viewer"', 'id="weekGrid"', 'id="partPicks"', 'id="reveal"', 'id="matchDetail"'):
                self.assertIn(name, source)
        directory = Path(__file__).resolve().parent.parent / 'assets'
        for name in ('nmu.css', 'language.js', 'language.css', 'viewer.js', 'werkplaats.webp', *(f'part{i}.js' for i in range(4)), *(f'drawing{i}.svg' for i in range(4))):
            self.assertGreater((directory / name).stat().st_size, 1000)

    def test_interactive_samples(self):
        for page in (self.public, self.private):
            for i in range(4):
                self.assertEqual(page.count(f'src="assets/drawing{i}.svg"'), 1)
            for name in ('matchAction', 'matchQty', 'partPicks', 'expandMatches', 'buyerPreview', 'makerPreview'):
                self.assertEqual(page.count(f'id="{name}"'), 1)
        self.assertIn('id="matchAction" href="#offerte"', self.public)
        self.assertIn('id="matchAction" href="/app#nieuw"', self.private)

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

    def test_role_specific_flex(self):
        for page in (self.public, self.private):
            for name in ('flexRole', 'buyerFlex', 'makerFlex', 'flexTiming', 'compareFlex'):
                self.assertEqual(page.count(f'id="{name}"'), 1)
            for name in ('buyerFlex', 'makerFlex'):
                self.assertIn(f'aria-controls="{name}"', page)
            self.assertIn('href="#flex-fabrikant"', page)
        self.assertIn('id="flexQuote" href="#offerte"', self.public)
        self.assertIn('id="flexQuote" href="/app#nieuw"', self.private)

    def test_quote_navigation(self):
        self.assertIn('id="compareFlex" href="#mijn-nmu"', self.public)
        self.assertIn('id="compareFlex" href="/app"', self.private)
        self.assertIn('id="bidStart" href="#offerte"', self.public)
        self.assertIn('id="bidStart" href="/app#nieuw"', self.private)
        self.assertIn('Kan ik beginnen zonder tekening?', self.public)
        self.assertIn('aria-controls="detail-${o.id}"', self.public)
        self.assertIn('id="detail-${o.id}"', self.public)
