# Why a GIF is too large or too complex to compress

Status: publication approved following the owner instruction to continue on 2026-12-01. By Viddash.

Target question: F2

Viddash checks both GIF upload size and decoded animation size. A GIF below the 25 MB upload limit can still exceed the frame-count or decoded-pixel limits; large accepted animations are resized automatically for processing.

## File size and animation complexity are different checks

Viddash accepts GIF uploads up to 25 MB. The compressor also checks the dimensions and frame count after opening the file. Passing the upload check does not mean the decoded animation fits the processing limits.

The source limit is 2,000 frames, 16 million pixels in any frame, and one billion pixels across the frames. The total source-pixel calculation multiplies width by height by frame count.


## Large accepted GIFs resize automatically

Viddash keeps the combined output frames within a 40-million-pixel budget. It calculates a smaller output width and height when the selected percentage would exceed that budget.

This can make the exported animation smaller in dimensions than the percentage you selected. The resize keeps the source aspect ratio apart from rounding to whole pixels. Automatic sizing changes dimensions rather than deliberately lowering the animation frame rate. Frames that become identical after resizing or reducing colours may be combined during export.


## What to do when a limit is exceeded

For an upload over 25 MB, prepare a smaller GIF before uploading. For an animation that exceeds the source limits, shorten the animation or reduce its original dimensions in your source editor, then export and upload it again.

Changing the Viddash output percentage cannot bypass a source-decoding limit: that check happens before the output frames are resized. An accepted source can then use the available dimension and colour settings.


## Check the actual result

Use the output preview and before-and-after sizes to decide whether a result meets your needs. If the result would be larger than the upload, Viddash returns your original file rather than a larger download.


[Open GIF Compressor](https://viddash.app/gif-compress?utm_source=viddash&utm_medium=guide&utm_campaign=product-guides&utm_content=gif-compression-limits)

## Sources

- [Viddash GIF Compressor](https://viddash.app/gif-compress)
- [GIF compression implementation and limits](https://github.com/Rand-Web-Services/Viddash/blob/8ec36a1/gif_compression.py)
- [Pillow GIF frame encoding](https://github.com/python-pillow/Pillow/blob/10.4.0/src/PIL/GifImagePlugin.py)

## Frequently asked questions

### Does selecting 25% allow an over-limit source?

No. Source dimensions and frame count are checked before the selected output resize is applied. Reduce the original dimensions or shorten the animation before trying again.

### Does automatic resizing remove frames?

Automatic sizing changes output dimensions rather than deliberately lowering the animation frame rate. Frames that become identical after resizing or reducing colours may be combined during export.

---

Publishing notes: owner authorization to proceed and the 2026-12-01 API baseline are recorded in questions.json and measurements/. The structured source ledger is in content/articles/gif-compression-limits.json. Independent reviews corrected frame-coalescing wording and strengthened the source excerpts. No customer results or typical savings are claimed.
