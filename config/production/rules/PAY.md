<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# PAY — Payments and refunds

Applies — not applicable: static-site, content-site, cli-or-library, browser-extension; with facet payments-one-time, subscriptions: web-app, mobile-app, api-service; always: ecommerce, marketplace.
Not applicable when: no payments; recheck if anything is sold.

## PAY-01 — Gateway holds card data (blocker)

The gateway handles card data through hosted checkout or its iframe fields; the app stores only references and status.

- Test: A search of the schema and logs finds no card number field; the checkout page posts cards only to the gateway.
- Phase: Payments gate (before taking payments)
- Refs: A04
- Sources: A§6.2, C:pci-saq-a

## PAY-02 — PCI SAQ decided with the acquirer (blocker)

The PCI SAQ is decided with the acquirer; for SAQ A the payment page is protected from script attacks (6.4.3 inventory and 11.6.1 tamper detection) or the provider confirms it; SAQ A-EP and D implement both.

- Test: The SAQ choice and the acquirer's confirmation are saved; the payment page script inventory exists.
- Phase: Payments gate (before taking payments)
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: C:pci-saq-a, C:pci-643

## PAY-03 — Signed, replay-safe webhooks (blocker)

Webhooks verify an HMAC over timestamp and raw body in constant time, refuse old timestamps and store event IDs uniquely so replays do nothing.

- Test: A replayed, a re-signed-with-wrong-key and an old webhook each change nothing.
- Phase: Payments gate (before taking payments)
- Refs: A08
- Sources: A§6.2, A§3.5

## PAY-04 — Reconciliation job (blocker)

A job reconciles payments against the gateway's API and alerts staff on a mismatch.

- Test: Dropping a webhook on staging is caught by the next reconciliation run.
- Phase: Payments gate (before taking payments)
- Sources: A§6.2, A§3.5

## PAY-05 — The return page never grants anything (blocker)

The browser's return from checkout never starts a plan or finalises an order; only a verified webhook or reconciliation does.

- Test: Visiting the return URL without a payment grants nothing.
- Phase: Payments gate (before taking payments)
- Refs: A06
- Sources: A§6.2

## PAY-06 — Prices decided on the server (blocker)

Price, plan, discount and quantity are decided on the server; values from the browser are display only.

- Test: A tampered price in the checkout request is ignored.
- Phase: Payments gate (before taking payments)
- Refs: A01, API6
- Sources: A§2, A§3.15

## PAY-07 — Idempotent payment actions (blocker)

Every payment action takes an idempotency key so a double click or retry charges once.

- Test: Two identical charge requests with one key create one charge.
- Phase: Payments gate (before taking payments)
- Sources: A§6.2

## PAY-08 — Refund rule written once (blocker)

The refund rule is written once and the same words are reused in the Terms, refund page, checkout and receipts.

- Test: A text comparison shows the same wording on each page.
- Phase: Payments gate (before taking payments)
- Decision (refund-rule): What is the refund rule (no refunds and cancel any time, or a refund window)?
- Sources: A§6.2, A§2

## PAY-09 — Refunds through the gateway (blocker)

Refunds go through the gateway's refund API and webhooks, remove what they paid for and write a ledger row, a credit note and an audit row.

- Test: A staging refund produces the four records.
- Phase: Payments gate (before taking payments)
- Sources: A§6.2

## PAY-10 — Exceptional refunds staff-only and capped

Exceptional refunds are staff-only, need a reason, are capped and audited, with fresh MFA for large ones.

- Test: A refund above the cap without fresh MFA is refused.
- Phase: Payments gate (before taking payments)
- Only for: facets admin
- Sources: A§6.2

## PAY-11 — Own mistakes fixed automatically

A captured payment that did not grant its purchase is reconciled and a double capture is refunded or flagged.

- Test: Reconciliation on a staging double capture flags or refunds it.
- Phase: Payments gate (before taking payments)
- Sources: A§6.2

## PAY-12 — Disputes and chargebacks (blocker)

Dispute webhooks freeze what was paid for, evidence (invoice, usage, terms version) is kept and a runbook is followed.

- Test: A staging dispute event freezes the purchase; the runbook is dated.
- Phase: Payments gate (before taking payments)
- Sources: A§6.2

## PAY-13 — Refund and chargeback abuse

Repeated refunds or chargebacks after heavy use are flagged and the account can be suspended under the Terms.

- Test: A seeded abuser is flagged by the report.
- Phase: Payments gate (before taking payments)
- Sources: A§6.2

## PAY-14 — Gateway outage behaviour

During a gateway outage checkout shows a clear message and access follows the last verified state.

- Test: With the gateway mocked down, checkout shows the message and existing access is unchanged.
- Phase: Payments gate (before taking payments)
- Sources: A§6.2

## PAY-15 — India card storage rules (blocker)

In India the merchant stores no card numbers; card-on-file tokenisation keeps only the last four digits and issuer.

- Test: The schema holds no card number column; saved cards are network tokens.
- Phase: Payments gate (before taking payments)
- Only for: markets IN
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: C:rbi-coft

## PAY-16 — India authentication never bypassed (blocker)

Payments in India use two factors with one dynamic, as the 2025 RBI directions require from 1 April 2026; the merchant never bypasses the gateway's checks.

- Test: The checkout flow shows the gateway's authentication step on a staging card.
- Phase: Payments gate (before taking payments)
- Only for: markets IN
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: C:rbi-auth-2025

## PAY-17 — Honest discounts (blocker)

Discounts and sales have clear rules and real end dates, with no fake countdowns or fake stock.

- Test: Every timer on the site reads a real end date from the server.
- Phase: Payments gate (before taking payments)
- Sources: A§6.2, A§4.3

## PAY-18 — Outage credits through an audited grant

Outages are made up with credits through an audited grant, not ad hoc refunds.

- Test: A staff grant writes an audit row.
- Phase: After launch
- Sources: A§6.2

## PAY-19 — Race-safe money changes (blocker)

Allowance, coupons, trials, refunds and plan changes run in one transaction or row lock.

- Test: 20 parallel redemptions of one coupon succeed once.
- Phase: Payments gate (before taking payments)
- Refs: A06
- Sources: A§3.16
