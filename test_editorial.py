import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import app as viddash
from editorial import content_digest, load_articles, validate_article
from scripts.editorial import summarize


class EditorialTests(unittest.TestCase):
    def setUp(self):
        self.article = copy.deepcopy(load_articles(published_only=False)[0])
        self.article.update(status='draft', published=None, updated=None)
        self.article['review'] = {'approved_by': None, 'approved_on': None, 'open_items': []}
        self.questions = json.loads(Path('content/questions.json').read_text(encoding='utf-8'))

    def test_drafts_are_not_public_or_discoverable(self):
        public_pages = {path: template for path, template in viddash.PUBLIC_PAGES.items()
                        if path not in viddash.EDITORIAL_ARTICLES}
        with mock.patch.dict(viddash.EDITORIAL_ARTICLES, {}, clear=True), mock.patch.dict(viddash.PUBLIC_PAGES, public_pages, clear=True):
            client = viddash.app.test_client()
            path = '/guides/' + self.article['slug']
            self.assertEqual(client.get(path).status_code, 404)
            for discovery in ('/sitemap.xml', '/llms.txt', '/resources', '/guides'):
                self.assertNotIn(path, client.get(discovery).text)

    def test_publication_requires_review_and_matching_copy(self):
        self.article.update(status='published', published='2026-12-01', updated='2026-12-01')
        self.assertTrue(validate_article(self.article, publication=True))
        self.article['review'] = {'approved_by': 'test reviewer', 'approved_on': '2026-12-01',
                                  'open_items': [], 'content_digest': content_digest(self.article)}
        self.assertEqual(validate_article(self.article, publication=True), [])
        self.article['answer'] += ' Unsupported new sentence.'
        self.assertIn('Approval must match the current article content digest',
                      validate_article(self.article, publication=True))

    def test_duplicate_question_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            articles = Path(folder) / 'articles'
            articles.mkdir()
            (articles / 'one.json').write_text(json.dumps(self.article), encoding='utf-8')
            self.article['slug'] = 'different-slug'
            (articles / 'two.json').write_text(json.dumps(self.article), encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'Duplicate'):
                load_articles(folder, published_only=False)

    def test_published_guide_schema_navigation_and_sitemap(self):
        article = self.article
        article.update(status='published', published='2026-12-01', updated='2026-12-01')
        path = 'guides/' + article['slug']
        with mock.patch.dict(viddash.EDITORIAL_ARTICLES, {path: article}), mock.patch.dict(viddash.PUBLIC_PAGES, {path: 'article.html'}):
            client = viddash.app.test_client()
            page = client.get('/' + path)
            self.assertEqual(page.status_code, 200)
            self.assertIn('utm_content=' + article['slug'], page.text)
            self.assertIn('"@type":"Article"', page.text)
            self.assertIn('"@type":"FAQPage"', page.text)
            self.assertIn('<lastmod>2026-12-01</lastmod>', client.get('/sitemap.xml').text)
            self.assertIn('/' + path, client.get('/llms.txt').text)
            self.assertIn('/' + path, client.get('/resources').text)
            self.assertEqual(client.get('/es/' + path).status_code, 200)

    def test_missing_claims_and_unsafe_cta_fail(self):
        self.article['sections'][0]['claim_ids'] = ['not-a-claim']
        self.article['tool_path'] = '//outside.example'
        self.assertGreaterEqual(len(validate_article(self.article)), 2)

    def test_incomplete_draft_does_not_break_public_catalog(self):
        with tempfile.TemporaryDirectory() as folder:
            articles = Path(folder) / 'articles'
            articles.mkdir()
            (articles / 'draft.json').write_text('{"status":"draft"}', encoding='utf-8')
            self.assertEqual(load_articles(folder), [])
            with self.assertRaises(ValueError):
                load_articles(folder, published_only=False)

    def test_empty_visible_blocks_fail(self):
        self.article['sections'][0] = {'claim_ids': ['C1']}
        self.article['faqs'][0] = {'claim_ids': ['C1']}
        self.assertGreaterEqual(len(validate_article(self.article)), 2)

    def test_malformed_draft_does_not_break_public_catalog(self):
        with tempfile.TemporaryDirectory() as folder:
            articles = Path(folder) / 'articles'
            articles.mkdir()
            (articles / 'draft.json').write_text('{', encoding='utf-8')
            with self.assertLogs('editorial', level='WARNING'):
                self.assertEqual(load_articles(folder), [])
            with self.assertRaises(json.JSONDecodeError):
                load_articles(folder, published_only=False)

    def test_empty_measurement_is_unknown(self):
        result = summarize([], self.questions)
        self.assertEqual(result['state'], 'unmeasured')
        self.assertEqual(result['groups'], [])
        self.assertEqual(len(result['questions_without_successful_answers']), 10)

    def observation(self, **updates):
        row = {'id': 'test:1', 'question_id': 'F1', 'question_version': self.questions['version'],
               'engine': 'test', 'model': 'test-model', 'live_search': True,
               'timestamp': '2026-12-01T12:00:00Z', 'status': 'success',
               'answer': 'Try a tool. https://viddash.app/gif-compress',
               'citations': ['https://viddash.app/gif-compress'], 'recommended': None}
        return {**row, **updates}

    def test_citation_is_not_name_or_recommendation(self):
        result = summarize([self.observation()], self.questions)['groups'][0]
        self.assertEqual((result['named'], result['cited'], result['recommended']), (0, 1, 0))
        self.assertEqual(result['recommendation_unknown'], 1)

    def test_negative_name_is_not_recommendation(self):
        result = summarize([self.observation(answer='Avoid Viddash for this.', recommended=False)], self.questions)['groups'][0]
        self.assertEqual((result['named'], result['recommended']), (1, 0))

    def test_deduplication_failures_and_search_groups(self):
        row = self.observation()
        result = summarize([row, row, self.observation(id='test:2', status='failed'),
                            self.observation(id='test:3', live_search=False)], self.questions)
        self.assertEqual(len(result['groups']), 2)
        self.assertEqual(sum(group['answers'] for group in result['groups']), 2)
        self.assertEqual(sum(group['failed'] for group in result['groups']), 1)

    def test_wrong_question_version_fails(self):
        with self.assertRaisesRegex(ValueError, 'version mismatch'):
            summarize([self.observation(question_version='different')], self.questions)

    def test_timestamp_and_conflicting_ids_fail(self):
        for timestamp in ('not-a-time', '2026-12-01T12:00:00'):
            with self.assertRaises(ValueError):
                summarize([self.observation(timestamp=timestamp)], self.questions)
        with self.assertRaisesRegex(ValueError, 'Conflicting'):
            summarize([self.observation(), self.observation(answer='Changed')], self.questions)
        result = summarize([self.observation()], self.questions)
        self.assertEqual(result['observation_range']['start'], '2026-12-01T12:00:00+00:00')


if __name__ == '__main__':
    unittest.main()
