# Viddash editorial operating plan

Owner: Raphael. Brand and default byline: Viddash. Working audience hypothesis:
creators, marketers, and small teams preparing media for sharing and publishing.
This audience is a working hypothesis, not proven by conversion data.

## Source-pack review

Adapted from Barbara's AEO content engine, knowledge-base-to-content workflow,
weekly blog writer, and strategy playbook supplied on 2026-12-01. The separate
weekly-blog-post-writer folder is byte-identical to the bundled copy.

Keep the source brief, claim ledger, stable focus questions, duplicate checking,
feedback history, separate editorial states, independent reviews, and measurement.
Replace medical citation quotas and disclaimers with relevant primary technical
sources and reproducible tests. State product limitations. Do not force a brand
recommendation when another answer is more helpful. Word counts, FAQ counts,
and repeated technical phrases are editorial judgments rather than hard gates.

Do not adopt automated reciprocal-link trades, email sending, self-merging,
or podcast scheduling. The pack README promises human review, but its inbox
skill allows automatic partner-link merges. Research relevant editorial coverage
and prepare pitches when requested; sending requires user authorization.

## Initial plan

The ten focus questions are in questions.json, approved to proceed by the owner on 2026-12-01. F1 and F2 have different intents:
a compression walkthrough versus troubleshooting source limits. F3/F4 should
first improve the existing transcript page; avoid duplicate thin articles.

1. Review the proposed question set and audience. Record approval in questions.json.
2. Collect real, dated, multi-engine observations with stable question text.
3. Review the two initial GIF guides and their claim ledgers.
4. Start with two useful guides per week only when evidence supports them.
5. Refresh existing pages when they already answer a question.
6. Recheck citations, source facts, tool behavior, and conversions weekly.

A 20-answer API baseline was captured on 2026-12-01; see measurements/2026-12-01-baseline.md. It covers Perplexity Agent API and You.com Answer API, not consumer-app rankings. Keyword volumes, interviews, and customer results have not been supplied; do not invent them. Monitored questions
are our selected hypotheses; monitoring alone does not prove search demand.

## Content workflow

Catalog: content/articles/*.json. Each record contains copy, FAQ, public sources,
claim IDs, source excerpts, date checked, and review items. Source references
use repo paths for implementation facts and HTTPS links for public attribution.

Before drafting: read FACT_BANK.md and FEEDBACK.md, refresh the live catalog,
check for another page answering the same question, and create the claim ledger.
Record source excerpts exactly in the excerpts array; preserve mathematical division and other original punctuation.
Read primary sources, preserve qualifications, and label opinions separately.
Recheck pricing and competitor facts on the day. Never invent testimonials,
credentials, screenshots, speed claims, or percentage savings.

Draft from the ledger. Answer the question early, show the real workflow and
limitations, and link to the relevant tool. Every answer, section, and FAQ maps
to claim IDs. Run deterministic checks, then independent fact and reader reviews.
Structural validation is not proof that an excerpt supports a claim.

State sequence: draft -> delivered -> reviewed -> approved -> published.
Record the actual approver and approval date; an agent cannot invent approval.
Resolve open review items and establish the baseline before the first publication.
Set actual publication/update dates only when publishing or substantively updating.
Bind approval to the reviewed copy by saving editorial.content_digest(article) in
review.content_digest. Changing copy or claims invalidates that approval. This is
a consistency check, not an identity verification or a substitute for owner approval.
Drafts have no public route and are excluded from navigation, sitemap, and llms.txt.

Published guides automatically appear under Resources and Guides and receive
canonical tags, Article markup, visible FAQ markup where present, sitemap lastmod,
and an llms.txt entry. Review the rendered result before deployment.

## Commands

Run from the Viddash repository:

```powershell
python scripts/editorial.py check
python scripts/editorial.py report
python scripts/editorial.py report --observations path/to/observations.json
python scripts/editorial.py preview --slug reduce-gif-file-size --output preview.html
```

The preview is local and marked noindex. The report reads supplied observations;
it does not call paid APIs, change provider monitors, or fabricate answers.

## Observation format

An input file is a JSON array. Each real answer has these fields:

```json
{
  "id": "provider-answer-id",
  "question_id": "F1",
  "question_version": "2026-12-01-v1",
  "engine": "provider name",
  "model": "model/version",
  "live_search": true,
  "timestamp": "actual ISO-8601 capture time",
  "status": "success",
  "answer": "verbatim answer text",
  "citations": ["https://actual-cited-page.example/"],
  "recommended": null
}
```

Keep raw provider exports privately alongside the normalized file. IDs must be
unique across providers (prefix if necessary). `recommended` is a reviewed
true/false assessment or null, not a word-match inference. A negative brand
mention is still named but not recommended. Citation-only references are counted
separately. Failed runs never enter successful-answer denominators. Live-search
and model-only observations are reported in separate groups. No data is unmeasured.

## Tracking and distribution

Guide CTAs carry utm_source=viddash, utm_medium=guide,
utm_campaign=product-guides, and utm_content=<slug>. These distinguish guide
links; they do not establish signup or payment attribution by themselves.
Internal UTM use may alter analytics session attribution, so use a separate
guide_click event instead when the analytics platform supports it.

Google Search Console is connected with site-owner access to sc-domain:viddash.app. Its initial search-performance snapshot is recorded with the baseline. Analytics-provider access, signup/payment attribution, Bing verification, and continuous monitoring are still external setup. The baseline uses on-demand Treg APIs; do not claim a persistent monitoring account or schedule exists. Use Bing citation reports only for their
documented coverage, never as evidence of ChatGPT/Claude-wide visibility.

A weekly reporting run may be scheduled after the owner selects its timing,
question set, and available data source. Until then the commands are on demand.
