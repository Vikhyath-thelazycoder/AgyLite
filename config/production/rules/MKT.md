<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# MKT — Marketplace

Applies — not applicable: static-site, content-site, web-app, ecommerce, mobile-app, api-service, cli-or-library, browser-extension; always: marketplace.
Not applicable when: one seller only; recheck if other sellers can list goods.

## MKT-01 — Seller KYC through the provider (blocker)

Sellers are onboarded with KYC through the payment provider; payout details change only with fresh 2FA and a cooling-off period.

- Test: A payout change without 2FA is refused; a changed account waits the cooling-off period.
- Phase: Payments gate (before taking payments)
- Sources: C:general, B#58

## MKT-02 — Split payments through the provider (blocker)

Splits and payouts use the provider's split feature and the platform never holds funds it is not licensed to hold.

- Test: The money-flow diagram shows funds moving only through the provider; the provider's model is confirmed.
- Phase: Payments gate (before taking payments)
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: C:general

## MKT-03 — India GST TCS (blocker)

In India the operator collects tax at source on sellers' net sales and files the returns.

- Test: The accountant confirms the TCS setup; a payout statement shows TCS deducted.
- Phase: Payments gate (before taking payments)
- Only for: markets IN
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: C:general

## MKT-04 — Seller isolation (blocker)

A seller sees only their own orders and only the customer data delivery needs, with masked phone numbers where possible.

- Test: The cross-account matrix runs for two sellers and each sees nothing of the other.
- Phase: Payments gate (before taking payments)
- Sources: A§3.2, C:general

## MKT-05 — Listing moderation and takedown (blocker)

Listings are moderated with a takedown process and intermediary grievance handling.

- Test: A reported listing is taken down within the stated time in a staging run.
- Phase: Core features
- Sources: A§4.3, C:general
