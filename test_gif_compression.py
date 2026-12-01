import io
import random
import unittest
from unittest import mock

from PIL import Image

import app as viddash
from gif_compression import compress_gif


def animated_gif():
    rng = random.Random(42)
    frames = []
    for _ in range(3):
        frame = Image.frombytes('RGB', (100, 80), rng.randbytes(100 * 80 * 3)).convert('RGBA')
        frame.putpixel((0, 0), (0, 0, 0, 0))
        frames.append(frame)
    output = io.BytesIO()
    frames[0].save(output, format='GIF', save_all=True, append_images=frames[1:],
                   duration=[100, 200, 300], loop=2, disposal=2)
    return output.getvalue()


class GifCompressionTests(unittest.TestCase):
    def test_reduces_size_and_preserves_animation(self):
        original = animated_gif()
        compressed = compress_gif(original, 50, 64)
        self.assertLess(len(compressed), len(original))
        with Image.open(io.BytesIO(compressed)) as image:
            self.assertEqual(image.size, (50, 40))
            self.assertEqual(image.n_frames, 3)
            self.assertEqual(image.info['loop'], 2)
            for i, duration in enumerate([100, 200, 300]):
                image.seek(i)
                self.assertEqual(image.info['duration'], duration)

    def test_preserves_transparent_background(self):
        frames = []
        for color in ('red', 'blue'):
            frame = Image.new('RGBA', (80, 80))
            frame.paste(color, (20, 20, 60, 60))
            frames.append(frame)
        output = io.BytesIO()
        frames[0].save(output, format='GIF', save_all=True, append_images=frames[1:],
                       duration=120, loop=0, disposal=2)
        with Image.open(io.BytesIO(compress_gif(output.getvalue(), 50, 32))) as image:
            for i in range(image.n_frames):
                image.seek(i)
                self.assertEqual(image.convert('RGBA').getpixel((0, 0))[3], 0)

    def test_never_returns_larger_file(self):
        output = io.BytesIO()
        Image.new('RGB', (2, 2), 'red').save(output, format='GIF')
        self.assertEqual(compress_gif(output.getvalue()), output.getvalue())

    def test_rejects_excessive_decoded_work(self):
        output = io.BytesIO()
        Image.new('P', (6500, 6500)).save(output, format='GIF')
        with self.assertRaisesRegex(ValueError, 'dimensions are too large'):
            compress_gif(output.getvalue())

    def test_large_animation_is_automatically_resized(self):
        # Exercise the same budget calculation with a small deterministic input.
        with mock.patch('gif_compression.MAX_OUTPUT_PIXELS', 6000):
            result = compress_gif(animated_gif(), 100, 64)
        with Image.open(io.BytesIO(result)) as image:
            self.assertEqual(image.n_frames, 3)
            self.assertLessEqual(image.width * image.height * image.n_frames, 6000)
            self.assertAlmostEqual(image.width / image.height, 100 / 80, delta=0.05)

    def test_accepts_more_than_500_frames(self):
        frames = [Image.new('RGB', (8, 8), 'red' if i % 2 else 'blue') for i in range(501)]
        original = io.BytesIO()
        frames[0].save(original, format='GIF', save_all=True, append_images=frames[1:], duration=40, loop=0)
        with Image.open(io.BytesIO(compress_gif(original.getvalue(), 50, 32))) as image:
            self.assertEqual(image.n_frames, 501)
            self.assertEqual(image.info['duration'], 40)

    def test_rejects_excessive_source_decoding(self):
        with mock.patch('gif_compression.MAX_SOURCE_PIXELS', 100):
            with self.assertRaisesRegex(ValueError, 'too long or too high-resolution'):
                compress_gif(animated_gif())

    def test_rejects_invalid_input_and_settings(self):
        for data, scale, colors in [(b'bad', 75, 128), (animated_gif(), 0, 128),
                                    (animated_gif(), 75, 999)]:
            with self.assertRaises(ValueError):
                compress_gif(data, scale, colors)
        png = io.BytesIO()
        Image.new('RGB', (5, 5)).save(png, format='PNG')
        with self.assertRaises(ValueError):
            compress_gif(png.getvalue())

    def test_api_auth_validation_and_download(self):
        client = viddash.app.test_client()
        self.assertEqual(client.post('/api/gif/compress').status_code, 401)
        with client.session_transaction() as session:
            session['user_id'] = 1
        self.assertEqual(client.post('/api/gif/compress').status_code, 400)
        response = client.post('/api/gif/compress', data={
            'file': (io.BytesIO(animated_gif()), 'sample.gif'), 'scale': '50', 'colors': '64'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, 'image/gif')
        self.assertIn('sample-compressed.gif', response.headers['Content-Disposition'])
        self.assertEqual(response.headers['Cache-Control'], 'no-store')
        response.close()

    def test_page_and_discovery(self):
        client = viddash.app.test_client()
        self.assertEqual(client.get('/gif-compress').status_code, 200)
        self.assertIn(b'/gif-compress', client.get('/tools').data)
        self.assertIn(b'/gif-compress', client.get('/sitemap.xml').data)


if __name__ == '__main__':
    unittest.main()
