<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# COST — Cost protection

Applies — with facet ai, uploads, video-publishing: static-site, content-site; always: web-app, ecommerce, marketplace, mobile-app, api-service; not applicable: cli-or-library, browser-extension.
Not applicable when: no paid usage-based resources; recheck if a usage-billed provider is added.

## COST-01 — Caps that stop spending, per provider (blocker)

For each provider, record whether its cap stops usage or only emails; where it only alerts, the app's own budget guard and kill switch stop spending.

- Test: The provider table records the cap type; the guard stops a staging spend test.
- Phase: Foundations
- Example: Cloudflare Workers and Google Cloud budgets only alert; Supabase's spend cap stops some usage
- Sources: A§5, A§2

## COST-02 — Spend alerts to a phone

Alerts at 50, 80 and 100 percent of each budget go to a phone.

- Test: A lowered staging budget sends the three alerts.
- Phase: Foundations
- Sources: A§5

## COST-03 — Bandwidth protected (blocker)

File bandwidth is protected by short-lived owner-only links and download limits, with usage alerts on storage operations.

- Test: A download bot on staging hits the limit.
- Phase: Foundations
- Only for: facets uploads, video-publishing
- Sources: A§5

## COST-04 — No constant polling

Polling slows over time, stops when the tab is hidden and adds jitter; no live sockets unless reviewed.

- Test: A hidden tab sends no polls.
- Phase: Core features
- Sources: A§5

## COST-05 — Free-tier alerts

Alerts fire near free-tier limits (analytics events, replays, email credits).

- Test: Each free tier in use has an alert.
- Phase: Foundations
- Sources: A§5

## COST-06 — Expensive work limited (blocker)

Uploads, generation and paid calls are limited per account and per address on the server.

- Test: A bot doing expensive work is limited.
- Phase: Foundations
- Sources: A§5

## COST-07 — AI provider quotas as backup

AI provider console quotas are set as a backup to the app's hard cap.

- Test: The provider console shows the quota.
- Phase: Foundations
- Only for: facets ai
- Sources: A§5
