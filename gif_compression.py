"""Bounded, in-memory animated GIF compression."""
import io
import math

from PIL import Image, UnidentifiedImageError

MAX_FRAME_PIXELS = 16_000_000
MAX_SOURCE_PIXELS = 1_000_000_000
MAX_OUTPUT_PIXELS = 40_000_000
MAX_FRAMES = 2000


def compress_gif(data, scale=75, colors=128):
    if scale not in (25, 50, 75, 100) or colors not in (32, 64, 128, 256):
        raise ValueError("Choose a valid size and colour setting.")
    try:
        with Image.open(io.BytesIO(data)) as source:
            if source.format != "GIF":
                raise ValueError("Upload a valid GIF file.")
            width, height = source.size
            # Bound decoding separately from the much smaller retained output.
            if width * height > MAX_FRAME_PIXELS:
                raise ValueError("This GIF's dimensions are too large. Resize it below 16 megapixels per frame.")
            count = source.n_frames
            if count > MAX_FRAMES or width * height * count > MAX_SOURCE_PIXELS:
                raise ValueError("This animation is too long or too high-resolution. Try a shorter GIF or reduce its dimensions first.")
            # Large animations automatically use smaller dimensions instead of
            # rejecting ordinary inputs based on their uncompressed source size.
            ratio = min(scale / 100, math.sqrt(MAX_OUTPUT_PIXELS / (width * height * count)))
            size = (max(1, int(width * ratio)), max(1, int(height * ratio)))
            frames, durations = [], []
            loop = source.info.get("loop")
            for index in range(count):
                source.seek(index)
                # Pillow composites partial GIF frames before conversion.
                rgba = source.convert("RGBA").resize(size, Image.Resampling.LANCZOS)
                frame = rgba.convert("RGB").quantize(colors=colors - 1)
                # Reserve index 255 for transparent pixels in every local palette.
                frame.putpalette(frame.getpalette() + [0] * (768 - len(frame.getpalette())))
                frame.paste(255, mask=rgba.getchannel("A").point(lambda a: 255 if a < 128 else 0))
                frame.info["transparency"] = 255
                frames.append(frame)
                durations.append(source.info.get("duration", 0))
            output = io.BytesIO()
            options = {"loop": loop} if loop is not None else {}
            frames[0].save(output, format="GIF", save_all=True,
                           append_images=frames[1:], duration=durations,
                           disposal=2, transparency=255, background=255,
                           optimize=False, **options)
            result = output.getvalue()
            # Already efficient inputs should never become larger downloads.
            return result if len(result) < len(data) else data
    except (UnidentifiedImageError, OSError, EOFError, Image.DecompressionBombError) as exc:
        raise ValueError("The GIF is invalid, damaged, or too large to process.") from exc
