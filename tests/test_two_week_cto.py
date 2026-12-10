"""Two-week engagement landing-page contracts."""
from pathlib import Path
import unittest
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
ROUTE = '/two-weeks-with-a-cto/'

class TwoWeekCTOTests(unittest.TestCase):
    def test_landing_page_and_email_calls_to_action(self):
        target = ROOT / ROUTE.strip('/') / 'index.html'
        self.assertTrue(target.exists(), 'Two-week landing page missing')
        page = BeautifulSoup(target.read_text(), 'html.parser')
        self.assertEqual(page.h1.get_text(), 'Two Weeks With a CTO')
        buttons = page.select('a.cta-button')
        self.assertEqual(len(buttons), 2)
        for button in buttons:
            self.assertEqual(button.get_text(), 'Discuss a Two-Week Engagement')
            self.assertEqual(button['href'], 'mailto:info@ryanvinson.com?subject=Two-Week%20CTO%20Engagement%20Inquiry')
        self.assertGreaterEqual(len(page.find_all('a', string='info@ryanvinson.com')), 2)
        self.assertEqual(len(page.select('#how-it-works .callout')), 2)
        self.assertFalse(page.select('form, iframe'))
        self.assertIn('single flat fee paid upfront', page.get_text())
        self.assertIn('agreed scope, time commitment', page.get_text())

    def test_navigation_context_and_sitemap(self):
        for path in ['5-types-of-cto/index.html']:
            page = BeautifulSoup((ROOT / path).read_text(), 'html.parser')
            self.assertIsNotNone(page.select_one('.blackbar a[href="' + ROUTE + '"]'), path)
        article = BeautifulSoup((ROOT / '5-types-of-cto/index.html').read_text(), 'html.parser')
        self.assertIsNotNone(article.select_one('main a[href="' + ROUTE + '"]'))
        import xml.etree.ElementTree as ET
        sitemap = ET.parse(ROOT / 'sitemap.xml')
        self.assertIn('https://ryanvinson.com' + ROUTE,
                      [e.text for e in sitemap.iter() if e.tag.endswith('}loc')])

    def test_homepage_callout_placement_and_preservation(self):
        import subprocess
        page = BeautifulSoup((ROOT / 'index.html').read_text(), 'html.parser')
        base = BeautifulSoup(subprocess.check_output(
            ['git', 'show', '3d801c8:index.html'], cwd=ROOT, text=True), 'html.parser')
        callout = page.select_one('.two-week-callout')
        self.assertIsNotNone(callout, 'Homepage engagement callout missing')
        self.assertEqual(callout.h2.get_text(), 'Two Weeks With a CTO')
        self.assertEqual([p.get_text(' ', strip=True) for p in callout.select('p')], [
            'Experienced technology leadership. Two weeks. One flat fee. No ongoing commitment.',
            'Get an independent assessment of your technology, engineering operations and strategic direction.',
            'Explore the two-week CTO engagement →'])
        self.assertEqual(callout.find_previous_sibling().select_one('a')['href'], '/5-types-of-cto/')
        self.assertEqual(callout.a['href'], ROUTE)
        self.assertIsNone(page.select_one('.blackbar a[href="' + ROUTE + '"]'))
        base.select_one('.blackbar a[href="' + ROUTE + '"]').decompose()
        self.assertEqual(page.select_one('.blackbar').prettify(), base.select_one('.blackbar').prettify())
        hire = page.find('h4', string='Hire Me').find_parent(class_='white-section')
        self.assertEqual(hire.select_one('a[href="' + ROUTE + '"]').get_text(), 'Explore the two-week CTO engagement')
        self.assertEqual(len(page.select('a[href="' + ROUTE + '"]')), 2)
        self.assertEqual((ROOT / 'two-weeks-with-a-cto/index.html').read_bytes(),
                         subprocess.check_output(['git', 'show', '3d801c8:two-weeks-with-a-cto/index.html'], cwd=ROOT))

    def test_metadata_and_local_targets(self):
        page = BeautifulSoup((ROOT / ROUTE.strip('/') / 'index.html').read_text(), 'html.parser')
        self.assertEqual(page.title.string, 'Two Weeks With a CTO | Ryan Vinson')
        self.assertEqual(page.select_one('link[rel="canonical"]')['href'], 'https://ryanvinson.com' + ROUTE)
        self.assertEqual(page.select_one('meta[property="og:url"]')['content'], 'https://ryanvinson.com' + ROUTE)
        self.assertEqual(page.select_one('meta[property="og:title"]')['content'], 'Two Weeks With a CTO')
        self.assertEqual(page.select_one('meta[name="description"]')['content'], 'Engage an experienced fractional CTO for two weeks of technology assessment, strategic guidance and actionable recommendations. One flat fee, no ongoing commitment.')
        self.assertEqual(page.select_one('meta[property="og:description"]')['content'], 'Experienced technology leadership. Two weeks. One flat fee. No ongoing commitment.')
        self.assertEqual(page.select_one('meta[property="og:image"]')['content'], 'https://www.ryanvinson.com/assets/img/ryan-vinson.jpg')
        from urllib.parse import urlsplit
        for el in page.select('[href], [src]'):
            url = urlsplit(el.get('href', el.get('src', '')))
            if url.scheme or url.netloc or not url.path:
                continue
            target = ROOT / url.path.lstrip('/')
            if url.path.endswith('/'):
                target /= 'index.html'
            self.assertTrue(target.exists(), str(target))
        self.assertEqual(len(page.select('h1')), 1)
        self.assertEqual(len(page.select('li')), 15)

if __name__ == '__main__':
    unittest.main()
