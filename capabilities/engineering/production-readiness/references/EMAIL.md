<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# EMAIL — Email and notifications

Applies — with facet email-sending, accounts: static-site, mobile-app, api-service; always: content-site, web-app, ecommerce, marketplace; not applicable: cli-or-library, browser-extension.
Not applicable when: sends no email; recheck if the product sends email.

## EMAIL-01 — Own sending domain with SPF, DKIM and DMARC (blocker)

Email is sent from the project's own domain with SPF, DKIM and DMARC.

- Test: A received message passes all three.
- Phase: Foundations
- Only for: types +static-site
- Sources: A§11, A§3.1

## EMAIL-02 — Transactional and marketing streams apart

Transactional and marketing email use separate streams.

- Test: The sender config shows two streams.
- Phase: Foundations
- Sources: A§11

## EMAIL-03 — Bounces and complaints handled

Bounces and complaints stop further sends to that address.

- Test: A simulated bounce suppresses the address.
- Phase: Foundations
- Sources: A§11

## EMAIL-04 — Unsubscribe on non-essential mail (blocker)

Every non-essential email has an unsubscribe link; account, billing and security emails always send.

- Test: A marketing email has a working unsubscribe link.
- Phase: Foundations
- Sources: A§4.4, A§11

## EMAIL-05 — Each event sends once

Each event sends its email once, even on retries.

- Test: A replayed event sends no second email.
- Phase: Foundations
- Sources: A§11

## EMAIL-06 — No header injection (blocker)

Names and subjects that reach email headers cannot contain line breaks.

- Test: A name with CRLF is cleaned before sending.
- Phase: Foundations
- Sources: A§3.16
