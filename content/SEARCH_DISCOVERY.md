# Bing discovery and link plan

## IndexNow

Production uses a random INDEXNOW_KEY stored in .env.production and passed
through Docker Compose. The app serves the exact root key file only when
configured. The key is not a login credential and is intentionally readable
at its verification URL; do not include it in public reports or commit it.

After deployments, use `bash deploy/update.sh`. It updates the clean checkout,
builds the app, waits for health, and notifies IndexNow of affected published
pages. Shared templates and app-wide changes notify all sitemap URLs.
Draft-only changes do not notify search engines. Notifications happen during
deployment, not in user requests. Missing keys or rejected submissions fail
visibly; no automatic retries or false claims of indexing.

Inside the configured production container, manual commands are:

```text
python scripts/indexnow.py --all
python scripts/indexnow.py --url https://viddash.app/tools
```

For a deleted URL, use --url after it returns the intended 404/410 or redirect.
An HTTP 200 submission means receipt; 202 means ownership validation is pending.
Neither guarantees indexing or rankings. Submit changes, not unchanged pages daily.

Protocol: https://www.indexnow.org/documentation

## Crawl capacity

The app's default rate limit was 200 requests/hour per endpoint and remote
address, using the reverse proxy's address. Public GET/HEAD pages and crawler
discovery files are now exempt; processing APIs and account writes remain limited.
This removes a possible app-level crawl bottleneck, not proof that it caused
the Bing recommendation. Synthetic crawler user agents cannot prove access from
real verified Bingbot IPs.

The production container's available logs on 2026-12-01 contained no Bingbot
requests or matching 429/5xx access-log statuses. The container was recently
recreated, so this is a short observation window, not a historical audit.

Check Bing Webmaster Tools Crawl Control and crawl errors, plus Cloudflare bot
and firewall events. Current account access has not been connected here, so
those settings cannot be verified from the app. Do not blindly maximize crawl
speed or exempt traffic solely on a claimed user-agent string.

## Earn relevant inbound links

Prioritize independent editorial mentions over reciprocal-link deals. Research
opportunities from actual cited pages in measurements/2026-12-01-baseline.md.
That list is evidence of sampled citations, not evidence that those publishers
accept submissions or that every domain is a suitable outreach target.

1. Produce a reproducible GIF benchmark using files we own. Publish source
   dimensions, frame count, colour settings, measured sizes, visual examples,
   and limitations. Do not promise typical savings from synthetic samples.
2. Make a real YouTube-transcript walkthrough and a focused troubleshooting
   reference, with clear screenshots. Target creator and accessibility workflow
   publications where this material would help readers.
3. Research independent media-tool directories, creator newsletters, and relevant
   open-source resource lists. Verify their current editorial/submission policy,
   relevance, and an actual contact route before preparing a pitch.
4. Offer a useful demonstration or contribution; do not promise reciprocal links,
   buy ranking links, fabricate testimonials, or send automated batches.
5. Record target URL, topic fit, evidence of audience relevance, contact route,
   draft pitch, approval, and the final live mention. A target is not an acquired link.

No outreach has been sent and no inbound-link acquisition is claimed. Contacting
publishers requires owner authorization for the specific outreach scope.

Bing guidance: https://www.bing.com/webmasters/help/bing-webmaster-guidelines-30fba23a
