<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# TAX — Tax and invoices

Applies — not applicable: static-site, content-site, cli-or-library, browser-extension; with facet payments-one-time, subscriptions: web-app, mobile-app, api-service; always: ecommerce, marketplace.
Not applicable when: nothing is sold; recheck if payments are added.

## TAX-01 — Prices with tax shown as the law requires (blocker)

Prices are in the local currency with tax shown as the law requires, written once.

- Test: Checkout and plans pages show the same tax wording.
- Phase: Payments gate (before taking payments)
- Sources: A§6.2

## TAX-02 — Tax invoice for every payment (blocker)

Every payment gets a tax invoice with a continuous number series per financial year and credit notes for refunds.

- Test: A staging payment and refund produce an invoice and credit note with consecutive numbers.
- Phase: Payments gate (before taking payments)
- Sources: A§6.2, A§4.3

## TAX-03 — India GST split and record keeping (blocker)

Invoices carry the correct CGST, SGST or IGST split and records are kept for the period the law requires.

- Test: An intra-state and an inter-state test invoice show the right split; the accountant confirms the retention period.
- Phase: Payments gate (before taking payments)
- Only for: markets IN
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: A§4.3

## TAX-04 — India GST e-invoicing threshold

E-invoicing is used when turnover passes the threshold the government sets.

- Test: The accountant confirms the threshold and whether it applies.
- Phase: Payments gate (before taking payments)
- Only for: markets IN
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: C:general

## TAX-05 — Tax by customer location (blocker)

Tax is charged by customer location per market (GST, EU VAT with OSS, US sales tax through a tax service).

- Test: Test orders from each market show the right tax.
- Phase: Payments gate (before taking payments)
- Only for: markets EU, UK, US
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: B#81
