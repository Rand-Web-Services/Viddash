# Review and validation

Prepared 2026-12-03 for the scheduled Viddash drafting task.

## Independent factual review

The reviewer compared the proposal and literal claim excerpts with the current
transcript endpoint and UI implementation. Two findings were fixed:

- The initial text said a project opens in Transcript view. The UI can retain
  a previously selected view, so the step now instructs the user to open it.
- The free-allowance claim now includes the success-only activity query and
  success event, rather than relying only on the UI promise and configured limit.

The reviewer reread the final proposal and delivery and reported no remaining
factual concerns. No reset-time claim or unsupported accuracy claim was added.

## Independent reader review

The reviewer flagged existing FAQ wording promising the exact source moment.
The proposed template and matching schema patches now say the start of the
relevant transcript block, consistent with whole-second link rounding.
The reviewer checked the final delivery and both patches and reported no
remaining actionable reader/editor findings.

## Validation

- `editorial.validate_article(..., publication=False)` passes for proposal.json.
- Every literal excerpt matches its named local implementation source.
- `python scripts/editorial.py check` passes for the existing live catalog:
  two valid published articles. The revision is deliberately outside that catalog.
- `python -m unittest test_youtube_transcript` passes all six existing transcript
  tests. These implementation checks do not replace the signed-in smoke test.
- The generator renders preview.html and verifies its draft banner, noindex,
  target heading, and visible FAQ text against the proposed schema entries.
- Both proposed patches are generated from tracked HEAD, excluding unrelated
  working-tree localization edits. Neither patch has been applied.
- Preview scripts are removed and forms are inert, so the preview cannot submit
  a transcript job. Links and static assets resolve against the live site.

The public live UI was read on December 3. No signed-in processing was tested;
no real transcript quota was consumed. A signed-in generation/export smoke test
with an authorized video and owner approval remain prepublication requirements.

No existing article, template, focus-question version, or publication state was
modified. No commit, push, deployment, outreach, or new schedule was performed.
