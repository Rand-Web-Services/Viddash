# Verified product facts

Checked 2026-12-01 against the repository and production changes shipped in
8ec36a1. Recheck when code, pricing, or infrastructure changes.

| Fact | Primary implementation source |
| --- | --- |
| GIF compression requires a free account | app.py::gif_compress and require_login |
| GIF upload limit is 25 MB | app.py::MAX_IMAGE_BYTES, gif_compress |
| Dimension settings are 25%, 50%, 75%, and original | gif_compression.py::compress_gif |
| Colour settings are 32, 64, 128, 256 | gif_compression.py::compress_gif |
| Large accepted animations can resize below the requested percentage | gif_compression.py::MAX_OUTPUT_PIXELS and ratio |
| Limits are 2,000 frames, 16M pixels per frame, 1B source pixels | gif_compression.py constants |
| The result cannot be larger than the input | gif_compression.py return expression |
| Preview includes input/output size and percentage saved | static/gif-compress.js |
| GIF controls do not guarantee a target byte size | templates/gif-compress.html; no target-size algorithm |
| Tests cover timing, looping, transparency, resizing, and >500 frames | test_gif_compression.py |

No verified claims about being fastest, best, cheapest, universally lossless,
guaranteed citations, typical savings, customer counts, or platform-wide support.
Treat exact image/pixel preservation separately from retained animation behavior.
Do not claim all files stay on the user's device: GIF processing runs on the server.

Other tool facts must be researched from the relevant endpoint and live UI before
writing. Existing marketing copy is not sufficient evidence for a technical claim.
