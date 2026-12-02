<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# UGC — User content and moderation

Applies — not applicable: static-site, api-service, cli-or-library, browser-extension; with facet ugc: content-site, web-app, ecommerce, mobile-app; always: marketplace.
Not applicable when: users publish nothing others see; recheck if comments.

## UGC-01 — Grievance officer and takedown handling (blocker)

Products where users publish content have a grievance officer and a takedown process with stated times.

- Test: The contact page names the officer; a staging report is handled within the stated time.
- Phase: Core features
- Sources: A§4.3, A§4.5

## UGC-02 — Report and moderation tools (blocker)

Every published item can be reported and staff can hide it, with a log of moderation actions.

- Test: A report hides the item after staff action and writes a log row.
- Phase: Core features
- Sources: C:general

## UGC-03 — User content cleaned before display (blocker)

User content is escaped or cleaned with an allow-list and links get safe schemes and rel attributes.

- Test: The XSS list posted as a comment renders as text.
- Phase: Core features
- Refs: A05
- Sources: A§3.5, A§3.16

## UGC-04 — Spam limits on posting (blocker)

Posting is limited per account and per address, with new accounts limited more.

- Test: A spam bot on staging is limited.
- Phase: Core features
- Sources: A§3.6

## UGC-05 — Rules for what may be posted

The Terms state acceptable use and what happens to content that breaks it.

- Test: The Terms contain the acceptable-use section.
- Phase: Load test and launch
- Sources: A§4.5
