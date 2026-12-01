import unittest
from unittest import mock

import app as viddash
from scripts.indexnow import changed_urls, submit


class IndexNowTests(unittest.TestCase):
    def test_key_file_is_exact_and_optional(self):
        client = viddash.app.test_client()
        with mock.patch.dict('os.environ', {'INDEXNOW_KEY': 'test-indexnow-key-123'}):
            response = client.get('/test-indexnow-key-123.txt')
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.mimetype, 'text/plain')
            self.assertEqual(response.text, 'test-indexnow-key-123')
            self.assertEqual(client.get('/wrong-indexnow-key.txt').status_code, 404)
        with mock.patch.dict('os.environ', {'INDEXNOW_KEY': ''}):
            self.assertEqual(client.get('/test-indexnow-key-123.txt').status_code, 404)

    def test_public_reads_exempt_but_processing_and_account_writes_are_not(self):
        if viddash.limiter is None:
            self.skipTest('Flask-Limiter unavailable')
        for path, method, expected in [('/tools', 'GET', True), ('/es/tools', 'HEAD', True),
                                        ('/tools', 'POST', False), ('/api/gif/compress', 'POST', False),
                                        ('/api/max-upload-size', 'GET', False), ('/account', 'GET', False),
                                        ('/login', 'POST', False), ('/robots.txt', 'GET', True)]:
            with self.subTest(path=path, method=method), viddash.app.test_request_context(path, method=method):
                self.assertEqual(viddash.public_read_is_unlimited(), expected)

    def test_submission_verifies_key_and_deduplicates(self):
        session = mock.Mock()
        session.get.return_value.status_code = 200
        session.get.return_value.text = 'abcdefgh12345678'
        session.post.return_value.status_code = 202
        result = submit('https://viddash.app', 'abcdefgh12345678', ['https://viddash.app/tools'] * 2, session)
        self.assertEqual(result['urls'], 1)
        self.assertEqual(result['status'], 'key_validation_pending')
        self.assertEqual(session.post.call_args.kwargs['json']['urlList'], ['https://viddash.app/tools'])

    def test_invalid_host_or_missing_key_prevents_submission(self):
        session = mock.Mock()
        for url in ('https://evil.example/', 'https://viddash.app@evil.example/', 'https://viddash.app/tools?copy=1'):
            with self.assertRaises(ValueError):
                submit('https://viddash.app', 'abcdefgh12345678', [url], session)
        session.post.assert_not_called()
        session.get.return_value.status_code = 404
        with self.assertRaisesRegex(ValueError, 'ownership key'):
            submit('https://viddash.app', 'abcdefgh12345678', ['https://viddash.app/tools'], session)
        session.post.assert_not_called()

    def test_changed_pages_and_drafts(self):
        urls = {'https://viddash.app/tools', 'https://viddash.app/audio-editor'}
        pages = {'tools': 'tools.html', 'audio-editor': 'audio-editor.html'}
        self.assertEqual(changed_urls('https://viddash.app', urls, ['templates/tools.html'], pages),
                         ['https://viddash.app/tools'])
        self.assertEqual(changed_urls('https://viddash.app', urls, ['content/articles/unpublished.json'], pages), [])
        self.assertEqual(set(changed_urls('https://viddash.app', urls, ['templates/partials/site-header.html'], pages)), urls)


if __name__ == '__main__':
    unittest.main()
