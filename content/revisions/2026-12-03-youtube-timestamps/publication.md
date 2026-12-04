# Publication authorization and checks

Raphael approved this delivered refresh on 2026-12-04 with the message
"approved". This authorizes the existing-page copy and matching FAQ refresh.
The original proposal and preview remain the reviewed historical draft.

Release changes retain the existing canonical URL, correct block-timestamp
wording in both visible copy and schema, add the walkthrough and export FAQs,
and record a truthful sitemap lastmod of 2026-12-04. The walkthrough uses
compact responsive spacing instead of repeating the large marketing-section gap.

Predeployment checks passed:

- Six existing transcript tests and ten SEO/discovery checks.
- Authenticated-user fixture integration generated a transcript project using
  owned test text; extraction was mocked and no live video or user quota was used.
- The actual browser export helpers produced checked SRT and VTT timing cues,
  untimed TXT, structured JSON, chapter text, and whole-second source links.

A real signed-in YouTube generation/download session was not exercised. These
fixture checks are not described as a live processing smoke test. This release
changes documentation and presentation, not transcription or export behavior.
