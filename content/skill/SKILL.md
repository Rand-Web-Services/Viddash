---
name: viddash-aeo
description: Research, draft, review, and measure Viddash SEO and AEO content using its verified product facts, claim-ledger article catalog, focus questions, and AI-search observation reports. Use for Viddash editorial batches, content updates, citation audits, and reviewer feedback.
---

# Viddash content workflow

Repository: `G:/Founders Projects/Viddash`. Work from that directory. Read
`content/STRATEGY.md`, `content/FACT_BANK.md`, `content/FEEDBACK.md`, and
`content/questions.json` before the first editorial task. They replace the
medical-industry defaults in the supplied Barbara skill pack.

## Draft and update

1. Refresh the public catalog and inspect content/articles/*.json. Prefer an update
   when a page already answers the same question. Proposed questions and an
   unmeasured baseline are explicitly marked; never present them as approved data.
2. Build a source brief and claim ledger before prose. Use code, reproducible
   tests, official technical documentation, and genuine approved interviews.
   Reopen changing external facts. Preserve excerpts and date checked.
3. Write one useful answer, steps, truthful limits, public sources, and a relevant
   tool CTA. Each section and FAQ references its supporting claim IDs. Length
   and FAQ count follow the question; there is no medical citation quota.
4. Run `python scripts/editorial.py check`. Use the preview command in the strategy
   to render the draft locally. Structural checks supplement source verification.
5. When drafting a batch, use an independent factual reviewer and a reader reviewer
   with the final copy and ledger. Fix findings; do not invent an owner review.
6. Deliver copy and open items. Preserve draft/delivered/reviewed/approved/published
   states, and record reviewer feedback in content/FEEDBACK.md.

Before first publication, obtain approval of the focus questions, establish the
real baseline, and obtain owner approval of the actual copy. Drafting and local
implementation do not authorize public publishing. No arbitrary forced brand
recommendations, fabricated benchmarks, hidden AI content, or omitted limitations.

## Measurement

Run `python scripts/editorial.py report --observations <file>` using the observation
format in the strategy. Preserve raw provider data privately. Report brand named,
human-assessed recommendation, and own-page citation separately. Keep engine,
model, question version, date, and live-search setting. No answers means unmeasured,
not zero. Failed runs are not answers; monitored questions are not demand estimates.
Do not add paid monitors, change quotas, or schedule jobs without user scope.

## Citation opportunities

Research pages actually cited by the monitored engines. Label search-discovered
opportunities separately from observed citations. Record fit, current listing,
source URL, real contact route, and next action. Prepare editorial contribution
or demo pitches only when requested. Do not guess email addresses, trade links,
self-merge, send outreach, schedule appearances, or accept commercial terms.

Do not install or run the original pack's inbox workflow as part of this skill.
