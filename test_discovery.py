import re
import unittest
import xml.etree.ElementTree as ET

import app as viddash


class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.client = viddash.app.test_client()

    def test_sitemap_matches_indexable_pages_and_canonicals(self):
        response = self.client.get('/sitemap.xml')
        self.assertEqual(response.mimetype, 'application/xml')
        root = ET.fromstring(response.data)
        ns = {'s': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
        urls = [element.text for element in root.findall('s:url/s:loc', ns)]
        expected = {f'https://viddash.app/{path}' for path in viddash.PUBLIC_PAGES
                    if path not in viddash.SEO_NOINDEX_PAGES}
        self.assertEqual(set(urls), expected)
        self.assertEqual(len(urls), len(set(urls)))
        for url in urls:
            with self.subTest(url=url):
                page = self.client.get(url.removeprefix('https://viddash.app'))
                self.assertEqual(page.status_code, 200)
                self.assertIn(f'rel="canonical" href="{url}"', page.text)
        self.assertNotIn(b'<changefreq>', response.data)

    def test_llms_overview_and_all_links(self):
        response = self.client.get('/llms.txt')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, 'text/plain')
        self.assertTrue(response.text.startswith('# Viddash\n'))
        self.assertIn('requires a free account', response.text)
        self.assertIn('2,000 frames', response.text)
        links = re.findall(r'\]\((https://viddash.app/[^)]*)\)', response.text)
        self.assertGreater(len(links), 25)
        for link in links:
            self.assertEqual(self.client.get(link.removeprefix('https://viddash.app')).status_code, 200, link)
        self.assertNotIn('/api-documentation', response.text)

    def test_alias_and_discovery(self):
        response = self.client.get('/llm.txt')
        self.assertEqual(response.status_code, 301)
        self.assertEqual(response.location, '/llms.txt')
        self.assertIn('https://viddash.app/llms.txt', self.client.get('/robots.txt').text)
        self.assertIn('<https://viddash.app/llms.txt>; rel="describedby"',
                      self.client.get('/gif-compress').headers['Link'])


if __name__ == '__main__':
    unittest.main()
