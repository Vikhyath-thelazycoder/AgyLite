<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# ABUSE — Rate limits

Applies — only rules that name the type: static-site; always: content-site, web-app, ecommerce, marketplace, mobile-app, api-service; not applicable: cli-or-library, browser-extension.
Not applicable when: no network service; recheck if a server or form is added.

## ABUSE-01 — Limits on a shared store (blocker)

Rate limits are enforced on the server in a shared store, never per process and never only by disabling a button.

- Test: A burst from two app instances is counted together and blocked at the limit.
- Phase: Accounts
- Refs: API4
- Example: one Durable Object or Redis key per counter
- Sources: A§3.6

## ABUSE-02 — Real client address (blocker)

The client address comes only from the header the edge sets, never X-Forwarded-For; limits also count per account and per email.

- Test: A request with a forged X-Forwarded-For is still counted against the real address.
- Phase: Accounts
- Refs: API4
- Example: cf-connecting-ip
- Sources: A§3.6, A§3.10

## ABUSE-03 — Starting limits per endpoint (blocker)

Sign-in 5 per 15 minutes per email and 20 per hour per address, reset 3 per hour per email, about 120 calls per minute per account, with expensive, URL-fetch, job and download limits; admins can change them without a release.

- Test: A test hits each limit and gets 429; the limits are read from admin settings.
- Phase: Accounts
- Sources: A§3.6

## ABUSE-04 — Polite 429

A blocked request gets 429 with Retry-After and a plain message and costs the user nothing.

- Test: The 429 response has Retry-After and no allowance is spent.
- Phase: Accounts
- Sources: A§3.6

## ABUSE-05 — Webhooks never dropped by limits (blocker)

Webhooks check the signature first and no limit can drop real payment events.

- Test: A burst of signed webhooks is processed in full.
- Phase: Accounts
- Only for: facets payments-one-time, subscriptions
- Sources: A§3.6

## ABUSE-06 — CAPTCHA on every public form (blocker)

Every public form has a CAPTCHA verified on the server (token used once, hostname and action checked), a hidden honeypot and per-address and per-email limits, before any email is sent or row written.

- Test: A submission with a reused token, a filled honeypot or no token is refused and writes nothing.
- Phase: Foundations
- Only for: types +static-site
- Refs: API6
- Example: Cloudflare Turnstile
- Sources: A§3.5

## ABUSE-07 — Fake account controls (blocker)

Email verified before anything of value, throwaway domains refused for free value, sign-up velocity limits, plus-addressing and dots normalised, linked new accounts flagged and banned users cannot return with the same email, Google account or card.

- Test: A bot test creates accounts with variants of one address and only the first gets free value.
- Phase: Accounts
- Only for: facets accounts
- Refs: API6
- Sources: A§3.6

## ABUSE-08 — Account suspension honoured everywhere

Staff can suspend an account and the API, database and workers all honour it.

- Test: A suspended account's API call, direct database read and queued job all stop.
- Phase: Accounts
- Only for: facets accounts
- Sources: A§3.6

## ABUSE-09 — Credential stuffing defence (blocker)

Limits per email and address, CAPTCHA after a few failures and an alert on spikes of failures.

- Test: A login-guessing bot on staging is slowed, challenged and raises an alert.
- Phase: Accounts
- Only for: facets accounts
- Refs: A07
- Sources: A§3.6

## ABUSE-10 — Scraping limits

Lists and search are limited per account and per address, with capped cursor pages and no bulk export without staff approval.

- Test: A scraping bot on staging is limited before reading the whole catalogue.
- Phase: Accounts
- Sources: A§3.6

## ABUSE-11 — Free-plan farming (blocker)

Free credits only after verified sign-in, none for throwaway domains, limits per device and address range, repeat sign-ups flagged, free output watermarked and one trial per person.

- Test: The farming bot test gets free value once.
- Phase: Accounts
- Only for: facets accounts
- Refs: API6
- Sources: A§3.6

## ABUSE-12 — DDoS behind an edge (blocker)

Every public address sits behind an edge with always-on DDoS protection; origins are never exposed and pull-only workers accept no inbound traffic.

- Test: A scan of the origin's direct address finds nothing open; DNS shows only edge addresses.
- Phase: Foundations
- Only for: types +static-site
- Sources: A§3.6, A§3.10

## ABUSE-13 — Under-attack runbook

An under-attack runbook exists and was rehearsed on staging.

- Test: The rehearsal is logged with a date.
- Phase: Hardening
- Sources: A§3.6

## ABUSE-14 — Good bots and bad bots

Real users, search engines and chosen AI answer bots reach public pages; the rest are challenged or blocked.

- Test: The edge's bot rule list matches the decision; a search bot fetch succeeds.
- Phase: Load test and launch
- Only for: types +static-site
- Sources: A§3.6
