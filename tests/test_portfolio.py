"""Content regression checks. Run: python -m unittest discover -s tests -v.

Requires beautifulsoup4 (pip install -r requirements-dev.txt).
"""
import json
from pathlib import Path
import unittest
from urllib.parse import urlsplit

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]


class PortfolioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = (ROOT / 'index.html').read_text()
        cls.page = BeautifulSoup(cls.source, 'html.parser')

    def test_section_order(self):
        headings = [h.get_text(' ', strip=True) for h in self.page.select('h2, h4')]
        expected = [
            'What I Actually Do', 'AI Systems and Agent Workflows', 'Hire Me',
            'Selected Client & Technology Leadership Experience', 'Core Capabilities',
            'Selected Companies, Brands & Organizations',
            'Official Motion Picture Website Projects', 'CREATION',
            'AI-powered Film Industry Pre-Production Tools', 'Beach Conditions API',
            'Film Festival API', "Books I've Written", 'Podcasts',
            'Mandarin Chinese Proficiency 中文普通话', 'Hobbies', 'Wine Blog', 'Photography',
        ]
        positions = [headings.index(title) for title in expected]
        self.assertEqual(positions, sorted(positions))
        for title in expected:
            self.assertEqual(headings.count(title), 1, title)

    def test_exact_named_experience_and_relationship_qualifiers(self):
        entries = self.page.select('.experience-entry')
        self.assertEqual([e.h3.get_text() for e in entries], [
            'ChangeForce / Liirn', 'Sauce Magazine', 'ALCOS / Brown & Brown of Detroit',
            'LifeSpeed.io', 'BadamiTV', 'Strive LA', 'Media & Streaming Studio',
            'Global Team Leadership',
        ])
        self.assertIn('2003–2016', entries[2].get_text())
        self.assertIn('until the business was sold', entries[1].get_text())
        for entry, year in [(entries[4], '2004'), (entries[5], '2017')]:
            self.assertIn('Since ' + year, entry.get_text())
            self.assertIn('ongoing, intermittent', entry.get_text())
        self.assertNotIn('Corporate AI Platform', self.page.get_text())
        self.assertNotIn('Film & Entertainment Projects', self.page.get_text())

    def test_company_groups_exactly_once_without_links(self):
        expected = [
            ['Capital Brands', 'Magic Bullet Express', 'Baby Bullet', 'HatchBeauty Brands',
             'JAPONESQUE', 'Peter Lamas', 'Youthology', 'Wanderlove Beauty',
             'Mighty Kind Co', 'Shrine of Hollywood'],
            ['Aperio Technologies', 'HomeExchange', 'LaundryAlert', 'StreamSearch.com',
             'Cox Interactive Media', 'Midwest Internet'],
            ['Whole Life Times', 'Zach Brock', 'Von Cello'],
        ]
        actual = [[li.get_text() for li in group.select('li')]
                  for group in self.page.select('.portfolio-names')]
        self.assertEqual(actual, expected)
        self.assertFalse(self.page.select('.portfolio-grid a'))

    def test_exact_film_credits_and_accessible_table(self):
        table = self.page.select_one('.film-projects')
        actual = [[c.get_text() for c in row.select('th, td')]
                  for row in table.select('tbody tr')]
        self.assertEqual(actual, [
            ['21 & Over', 'Relativity Media', '2013'],
            ['The Other Woman', '20th Century Fox', '2014'],
            ['Far from the Madding Crowd', 'Fox Searchlight Pictures', '2015'],
            ['True Story', 'Fox Searchlight Pictures', '2015'],
            ['Pan', 'Warner Bros. Pictures', '2015'],
        ])
        self.assertTrue(table.caption)
        self.assertEqual(len(table.select('thead th[scope="col"]')), 3)
        self.assertEqual(len(table.select('tbody th[scope="row"]')), 5)
        self.assertEqual('My role across these projects was the development of their official promotional websites.',
                         self.page.select_one('#film-contribution').get_text())

    def test_structured_data_has_no_new_company_affiliations(self):
        records = [json.loads(s.string) for s in self.page.select('script[type="application/ld+json"]')]
        person = next(r for r in records if r['@type'] == 'Person')
        self.assertEqual([o['name'] for o in person['worksFor']], ['VersusMedia'])
        self.assertIn('Software architecture', person['knowsAbout'])
        self.assertIn('Healthcare technology', person['knowsAbout'])
        self.assertEqual(self.page.select_one('link[rel="canonical"]')['href'],
                         'https://www.ryanvinson.com/')

    def test_local_link_and_asset_targets_exist(self):
        missing = []
        for element in self.page.select('[href], [src]'):
            value = element.get('href', element.get('src', ''))
            url = urlsplit(value)
            if url.scheme or url.netloc or not url.path:
                continue
            target = ROOT / url.path.lstrip('/')
            if url.path.endswith('/'):
                target /= 'index.html'
            if not target.exists():
                missing.append(value)
        self.assertEqual(missing, [])

    def test_unique_ids_no_em_dashes_and_mobile_zoom(self):
        ids = [e['id'] for e in self.page.select('[id]')]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertNotIn('\u2014', self.page.select_one('#selected-experience').get_text())
        for section in self.page.select('.portfolio-section'):
            self.assertNotIn('\u2014', section.get_text())
        self.assertNotIn('user-scalable=no', self.page.select_one('meta[name="viewport"]')['content'])


if __name__ == '__main__':
    unittest.main()
