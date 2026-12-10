"""Executive positioning and preservation contracts."""
import json
from pathlib import Path
import subprocess
import unittest
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
HEADLINE = 'Los Angeles Fractional CTO | Technology Leadership & Software Architecture'

class PositioningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = (ROOT / 'index.html').read_text()
        cls.page = BeautifulSoup(cls.source, 'html.parser')
        cls.base = BeautifulSoup(subprocess.check_output(
            ['git', 'show', 'f3b3faf:index.html'], cwd=ROOT, text=True), 'html.parser')

    def test_headline_and_metadata(self):
        self.assertEqual(self.page.select_one('.my-about').get_text(), HEADLINE)
        self.assertEqual(self.page.title.string, 'Ryan Vinson | ' + HEADLINE)
        for selector in ['meta[property="og:title"]', 'meta[itemprop="name"]', 'meta[name="twitter:title"]']:
            self.assertEqual(self.page.select_one(selector)['content'], self.page.title.string)
        records = [json.loads(s.string) for s in self.page.select('script[type="application/ld+json"]')]
        person = next(r for r in records if r['@type'] == 'Person')
        self.assertEqual(person['jobTitle'], 'Fractional CTO | Technology Leadership & Software Architecture')
        self.assertNotIn('AI & Media Pipeline Architect', self.source)

    def test_introduction_and_credentials(self):
        intro = self.page.select_one('.top-section')
        self.assertEqual(intro.h1.get_text(' ', strip=True), 'I help businesses build, modernize and scale technology through hands-on engineering leadership, software architecture and strategic execution.')
        self.assertIn('With more than 25 years of software engineering and technology consulting experience', intro.get_text())
        strip = intro.select_one('.credentials-strip')
        self.assertIsNotNone(strip, 'Compact credentials strip missing')
        self.assertEqual([dt.get_text() for dt in strip.select('dt')], ['25+ Years', '20+ Years', 'Multi-Industry', 'Since the 1990s'])
        self.assertEqual([dd.get_text() for dd in strip.select('dd')], ['Software engineering and technology consulting', 'Longest client relationships', 'Technology leadership and architecture', 'Commercial internet experience'])

    def test_services_and_engagement_options(self):
        self.assertEqual([h.get_text() for h in self.page.select('.consulting-services h3')], [
            'Fractional CTO & Technology Leadership', 'Software Architecture & Modernization',
            'AI Systems & Automation', 'Security, Compliance & Reliability',
            'Technical Advisory & Due Diligence', 'Media & Streaming Infrastructure'])
        self.assertEqual([li.get_text() for li in self.page.select('.engagement-list li')], [
            'Fractional CTO engagements', 'Interim technology leadership', 'Technical advisory engagements',
            'Software architecture and modernization projects', 'Technical due diligence',
            'Long-term technology consulting', 'Select full-time technology leadership opportunities'])
        self.assertIn('HIPAA-sensitive systems', self.page.get_text())
        self.assertIn('SOC 2 readiness', self.page.get_text())

    def test_portfolio_intro_and_preserved_content(self):
        section = self.page.select_one('#companies-heading').parent
        self.assertEqual(section.p.get_text(), 'A selection of companies, brands, products and organizations I have worked with throughout my career through software development, technology consulting and technical services.')
        self.assertFalse(section.select('.portfolio-note'))
        for selector in ['.experience-grid', '.portfolio-grid', '.film-projects tbody']:
            self.assertEqual(str(self.page.select_one(selector)), str(self.base.select_one(selector)))
        # All independent product, book, podcast and personal sections are untouched.
        self.assertEqual(self.source.split('<h4 class="my-technologies">CREATION</h4>')[1],
                         str(subprocess.check_output(['git', 'show', 'f3b3faf:index.html'], cwd=ROOT, text=True)).split('<h4 class="my-technologies">CREATION</h4>')[1])
        for selector, attribute in [('a', 'href'), ('iframe', 'src')]:
            # Only the explicitly requested new navigation link may be added.
            self.assertEqual([e.get(attribute) for e in self.page.select(selector)
                              if e.get(attribute) != '/two-weeks-with-a-cto/'],
                             [e.get(attribute) for e in self.base.select(selector)])
        self.assertNotIn('\u2014', self.page.get_text())

    def test_broader_seo_and_valid_service_schema(self):
        records = [json.loads(s.string) for s in self.page.select('script[type="application/ld+json"]')]
        service = next((r for r in records if r['@type'] == 'Service'), None)
        self.assertIsNotNone(service, 'Professional service schema missing')
        person = next(r for r in records if r['@type'] == 'Person')
        self.assertEqual(service['provider']['@id'], person['@id'])
        for theme in ['Interim CTO', 'Technical due diligence', 'Software modernization', 'Enterprise software', 'API architecture', 'Django', 'Python']:
            self.assertIn(theme, person['knowsAbout'])
        for selector in ['meta[name="description"]', 'meta[property="og:description"]', 'meta[name="twitter:description"]']:
            self.assertIn('modernization', self.page.select_one(selector)['content'])
        for selector in ['link[rel="canonical"]', 'meta[name="robots"]', 'meta[property="og:url"]']:
            self.assertEqual(str(self.page.select_one(selector)), str(self.base.select_one(selector)))

if __name__ == '__main__':
    unittest.main()
