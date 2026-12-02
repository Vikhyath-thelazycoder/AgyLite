<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# SITE — Forms

Applies — always: static-site, content-site, web-app, ecommerce, marketplace; not applicable: mobile-app, api-service, cli-or-library, browser-extension.
Not applicable when: no website is published; recheck if a website or landing page is added.

## SITE-01 — Forms through a server function (blocker)

Forms post to a server function with CAPTCHA, a honeypot and limits; no form-to-email service that exposes the address.

- Test: A bot submission without a CAPTCHA token is refused; the page source holds no email address.
- Phase: Foundations
- Sources: A§3.5, C:general

## SITE-02 — Hosting config as code

HTTPS, headers and redirects are configured in a file in the repository, not by hand in a console.

- Test: The repository holds the host's config file and a header check matches it.
- Phase: Foundations
- Example: _headers, vercel.json, netlify.toml
- Sources: A§3.5

## SITE-03 — Null email policy for domains that send no mail

A domain that sends no email publishes SPF v=spf1 -all, DMARC p=reject and a null MX.

- Test: DNS lookups show the three records.
- Phase: Foundations
- Sources: C:general

## SITE-04 — Redirect map when replacing a site

When an old site is replaced, every old address gets a 301 to its new address.

- Test: A crawl of the old sitemap returns 301 to a live page for every address.
- Phase: Load test and launch
- Sources: C:general

## SITE-05 — Search basics

Titles, descriptions, canonical addresses, sitemap, robots, structured data and noindex on private and staging pages.

- Test: An SEO audit of the main templates shows each field; staging returns noindex.
- Phase: Load test and launch
- Sources: A§11

## SITE-06 — Search console after launch

Verify the domain in Google Search Console and Bing Webmaster Tools with a kept DNS record, submit the sitemap and check indexing and Core Web Vitals reports two weeks after launch.

- Test: Both consoles show the domain verified and the sitemap read; the two-week check is logged.
- Phase: After launch
- Sources: B#90, C:general

## SITE-07 — Open Graph images

Every shared page has a title, description and an Open Graph image.

- Test: A link preview check on the main pages shows the image and text.
- Phase: Load test and launch
- Sources: C:general

## SITE-08 — Direct answers for search and AI answers

Pages give a direct answer to each question people ask, and chosen AI answer bots may reach public pages.

- Test: robots.txt allows the chosen bots; each main question has a page with a short answer.
- Phase: Load test and launch
- Sources: A§11, A§3.6

## SITE-09 — Cache only finished public pages (blocker)

Only finished public HTML is cached, keyed on the headers that change it; preview routes skip the cache and send noindex.

- Test: A preview URL returns no-store and noindex; a public page shows a cache hit.
- Phase: Foundations
- Refs: A02
- Sources: A§3.5

## SITE-10 — DNS TTL lowered before moves

Lower DNS TTL a day before any move and raise it after.

- Test: The move runbook has the TTL step; a lookup before the move shows the low TTL.
- Phase: Load test and launch
- Sources: B#74

## SITE-11 — Certificate renewal watched (blocker)

Certificates renew automatically and an alert fires 14 days before expiry.

- Test: The monitor shows the certificate expiry check and its alert route.
- Phase: After launch
- Sources: B#75
