# How to get a YouTube transcript with timestamps

Draft refresh proposal for /youtube-transcript-generator. Prepared 2026-12-03.

Question F3. No new public URL. Owner approval required.

To get a YouTube transcript with timestamps in Viddash, sign in, paste the video URL, choose a caption language, and select Build transcript project. Open a timestamp beside a transcript block to return to that moment on YouTube, or export SRT or VTT to keep caption timings.

## How do I get a YouTube transcript with timestamps?

Viddash keeps source links beside the transcript blocks, so you can return to the video while reading or checking a passage. Use a video you are authorized to process.

1. Sign in to Viddash and open YouTube Transcript Studio.
2. Paste the YouTube video URL into YouTube video URL.
3. Choose a Caption language, or leave Best available selected.
4. Select Build transcript project. When the project is ready, open the Transcript view.
5. Use Search this transcript to find a word or phrase, then select the timestamp beside a matching block to open the source video.

## Which export keeps the timestamps?

Choose SRT or VTT from the export menu, then select Export. These files contain start and end times for the caption segments.

TXT exports readable transcript text without timing cues. Choose JSON for the structured project, or Chapters for a separate text file of chapter start times and titles.


## What to check before you reuse the transcript

A transcript-block link opens the start of that block, rounded down to a whole second; it is not a separate timestamp for every word. Review the source video before relying on a quotation or an edit point.

Available caption tracks determine what the caption-first workflow can retrieve. Paid processing can attempt speech recognition when usable captions are unavailable, but this is not a guarantee that every video will produce a transcript.

Free accounts can create three successful transcript projects per day. Failed requests do not use that allowance. Videos with a reported duration longer than four hours are rejected.


[Open YouTube Transcript Studio](https://viddash.app/youtube-transcript-generator)

## Frequently asked questions

### Can I download a YouTube transcript with timestamps?

Yes. In Viddash, choose SRT or VTT and select Export to download caption segments with start and end times. TXT exports the transcript text without those timing cues.

### Does every word have a clickable timestamp?

No. The Transcript view links each displayed block to its start time on YouTube. The link rounds down to a whole second, so check the video when you need a precise edit point.

### Can I export YouTube chapter drafts too?

Yes. Choose Chapters in the export menu for a separate text file containing chapter start times and titles. Review the draft against the source video before using it.

## Sources

- [Viddash YouTube Transcript Studio](https://viddash.app/youtube-transcript-generator)
- [Transcript UI and export implementation](https://github.com/Rand-Web-Services/Viddash/blob/b6e13b0/templates/youtube-transcript-generator.html)
- [Transcript processing and limits](https://github.com/Rand-Web-Services/Viddash/blob/b6e13b0/app.py)

---

Publishing notes

Keep the existing canonical URL. This is a proposal only: no live template or public article record was changed.
The template proposal updates the meta description and hero, inserts the walkthrough, and adds export-specific FAQs. The separate schema proposal synchronizes app.py SEO_PAGE_FAQS. Apply and review both together; neither patch has been applied to the working tree.
Source excerpts, claim mappings, and actual check dates are in proposal.json. The baseline is from December 1; no new visibility measurement or demand estimate was produced.
Before publication: owner approval and a signed-in generation/export smoke test using an authorized video. No processing quota was consumed by this drafting run.
Independent review findings and validation results are recorded in review.md.
