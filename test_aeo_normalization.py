import unittest

from scripts.normalize_aeo import normalize


class NormalizationTests(unittest.TestCase):
    def test_only_cited_results_count(self):
        raw = {'call_id': '1', 'status': 200, 'endpoint_id': 'perplexity.web.answer.fast',
               'body': {'status': 'completed', 'model': 'reported-model', 'output': [
                   {'type': 'search_results', 'results': [
                       {'id': 1, 'url': 'https://example.com/a'},
                       {'id': '2', 'url': 'https://example.com/b'},
                       {'id': 3, 'url': 'https://viddash.app/gif-compress'}]},
                   {'type': 'message', 'content': [{'type': 'output_text', 'text': 'Answer [1, 2].'}]}]}}
        row = normalize(raw, 'F1', 'v1', '2026-12-01T00:00:00Z')
        self.assertEqual(row['citations'], ['https://example.com/a', 'https://example.com/b'])
        self.assertTrue(row['live_search'])
        self.assertEqual(row['status'], 'success')

    def test_you_uses_citations_not_all_results(self):
        row = normalize({'call_id': '2', 'status': 200, 'endpoint_id': 'you.web.answer',
                         'body': {'answer': 'An answer.', 'citations': [{'source': 'https://example.com/'}],
                                  'results': {'web': [{'url': 'https://viddash.app/'}]}}},
                        'F1', 'v1', '2026-12-01T00:00:00Z')
        self.assertEqual(row['citations'], ['https://example.com/'])
        self.assertEqual(row['model'], 'not disclosed by API')
        self.assertIsNone(row['recommended'])

    def test_failed_response_stays_failed(self):
        row = normalize({'call_id': '3', 'status': 500, 'endpoint_id': 'you.web.answer'},
                        'F1', 'v1', '2026-12-01T00:00:00Z')
        self.assertEqual(row['status'], 'failed')

    def test_missing_live_search_is_not_fabricated(self):
        row = normalize({'call_id': '4', 'status': 200, 'endpoint_id': 'perplexity.web.answer.fast',
                         'body': {'status': 'completed', 'output': [
                             {'type': 'message', 'content': [{'type': 'output_text', 'text': 'Answer.'}]}]}},
                        'F1', 'v1', '2026-12-01T00:00:00Z')
        self.assertFalse(row['live_search'])


if __name__ == '__main__':
    unittest.main()
