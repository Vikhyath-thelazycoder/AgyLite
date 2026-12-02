<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# KIDS — Children

Applies — not applicable: static-site, cli-or-library, browser-extension; with facet children: content-site, web-app, ecommerce, marketplace, mobile-app, api-service.
Not applicable when: no audience under 18; recheck if the product is aimed at or used by children.

## KIDS-01 — Verifiable parental consent (blocker)

Users under the minimum age need verifiable parental consent before any processing.

- Test: A child account cannot be used before parental consent is recorded.
- Phase: Accounts
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: A§4.1, C:general

## KIDS-02 — No tracking or targeted ads for children (blocker)

No tracking, behavioural monitoring or targeted advertising directed at children.

- Test: Child accounts load no tracker.
- Phase: Accounts
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: A§4.1, A§4.8

## KIDS-03 — US COPPA amended rule (blocker)

Verifiable parental consent, separate consent for third-party disclosure and a written retention policy (compliance date 22 April 2026).

- Test: The consent flow has both consents; the retention policy exists.
- Phase: Accounts
- Only for: markets US
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: C:general

## KIDS-04 — Children's data minimised (blocker)

Collect only what the child-facing feature needs and delete it when the purpose ends.

- Test: The field audit marks every child field with its use.
- Phase: Accounts
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: A§4.1, A§4.6
