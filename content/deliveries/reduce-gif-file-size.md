# How to reduce GIF file size while keeping animation

Status: publication approved following the owner instruction to continue on 2026-12-01. By Viddash.

Target question: F1

Viddash reduces animated GIF file size by lowering dimensions and colour count. Upload your GIF, choose the settings, and compare the output size while checking the animated preview.

## Compress your GIF in Viddash

Open GIF Compressor from All Tools, under Compress. Sign in with a free account, then choose a GIF file up to 25 MB.

Start with the default 75% dimensions and 128 colours. These are starting settings, not a promise of a particular file size or visual result.

1. Choose your GIF file.
2. Select the percentage of the original dimensions to keep.
3. Select a colour count.
4. Choose Compress GIF and wait for the result.
5. Compare the original size and output size, check the animation, then download the GIF.

## Choose smaller dimensions or fewer colours

The dimensions selector offers original size, 75%, 50%, or 25% of the original width and height. The colour selector offers 256, 128, 64, or 32 colours. Smaller settings trade dimensions and colour detail for a more compact output.

Change one setting at a time and compare the preview. If the text or edges become difficult to read, try a larger dimension setting or a higher colour count. Large animations may be resized further automatically to fit the processing budget.


## Check the animation before downloading

The compressor carries animation timing and looping metadata into the output and retains transparency. Inspect the preview for the parts that matter to your file, such as moving text, transparent edges, or small interface details.

If the compressed output would be larger, Viddash returns the original GIF. The result then shows no file-size saving; try smaller dimensions or fewer colours.


## A target size needs a comparison

The current GIF compressor offers dimension and colour controls. It does not offer a target-size input or guarantee a result below an attachment limit. Compare the displayed output size with the limit you need to meet, and try another setting if necessary.


[Open GIF Compressor](https://viddash.app/gif-compress?utm_source=viddash&utm_medium=guide&utm_campaign=product-guides&utm_content=reduce-gif-file-size)

## Sources

- [Viddash GIF Compressor](https://viddash.app/gif-compress)
- [GIF compression implementation and limits](https://github.com/Rand-Web-Services/Viddash/blob/8ec36a1/gif_compression.py)

## Frequently asked questions

### Can I keep the original dimensions?

Yes. Choose Original size in the dimensions selector. Large animations may still be resized further automatically to fit the output memory budget.

### Why did the download have the same size?

Viddash returns the original when the compressed version would be larger. Try fewer colours or smaller dimensions if you need a stronger reduction.

---

Publishing notes: owner authorization to proceed and the 2026-12-01 API baseline are recorded in questions.json and measurements/. The structured source ledger is in content/articles/reduce-gif-file-size.json. Independent reviews corrected frame-coalescing wording and strengthened the source excerpts. No customer results or typical savings are claimed.
