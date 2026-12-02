<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# SHOP — E-commerce store

Applies — not applicable: static-site, content-site, web-app, mobile-app, api-service, cli-or-library, browser-extension; always: ecommerce, marketplace.
Not applicable when: not a store; recheck if physical or digital goods are sold through a cart or checkout.

## SHOP-01 — Order totals recalculated on the server (blocker)

Prices, stock, discounts, shipping and tax are recalculated on the server at order time; the cart's numbers are display only.

- Test: A tampered cart total is ignored and the order shows the server total.
- Phase: Payments gate (before taking payments)
- Refs: API6
- Sources: A§2, C:general

## SHOP-02 — Order saved before payment, finalised once (blocker)

The order is saved as pending before payment and finalised once, atomically, from a verified webhook or reconciliation.

- Test: Two concurrent webhooks for one order finalise it once.
- Phase: Payments gate (before taking payments)
- Sources: C:general, A§6.2

## SHOP-03 — Order state machine (blocker)

Orders move pending, paid, packed, shipped, delivered, with cancelled, refund_requested, refunded and returned, through allowed moves only.

- Test: A test tries every illegal move and each is refused.
- Phase: Payments gate (before taking payments)
- Sources: C:general

## SHOP-04 — Stock reserved with a timeout (blocker)

Stock is reserved at checkout with a timeout and released on payment failure; no overselling.

- Test: 20 parallel buys of the last item succeed once; an abandoned checkout releases stock after the timeout.
- Phase: Payments gate (before taking payments)
- Sources: B#9, B#10

## SHOP-05 — Card-testing defence (blocker)

Payment attempts are limited per IP, device, email and card BIN, with CAPTCHA or 3-D Secure after failures, an alert on decline spikes and no hint of which check failed.

- Test: A card-testing bot on staging is blocked and raises an alert.
- Phase: Payments gate (before taking payments)
- Sources: C:stripe-card-testing

## SHOP-06 — Coupon and gift-card abuse (blocker)

Codes are single-use where stated, per-customer limits apply, no stacking unless stated and balance changes are locked.

- Test: Stacking two codes and redeeming one twice in parallel both fail.
- Phase: Payments gate (before taking payments)
- Refs: API6
- Sources: A§3.16

## SHOP-07 — Business logic limits (blocker)

The server checks quantities, prices and order of steps; no negative, zero or huge values.

- Test: Orders with quantity -1, 0 and 10^9 are refused.
- Phase: Payments gate (before taking payments)
- Refs: A06
- Sources: A§3.16

## SHOP-08 — Address, phone and delivery checks (blocker)

Addresses and phones are validated, delivery areas checked and shipping partner webhooks verified like payment webhooks.

- Test: An unsigned shipping webhook is refused; an undeliverable pin code is refused at checkout.
- Phase: Core features
- Sources: C:general

## SHOP-09 — Cash on delivery limits

Cash on delivery has limits per order and customer, OTP or call confirmation for high-risk orders and a tracked return-to-origin rate.

- Test: An order above the COD limit cannot choose COD; the RTO report runs.
- Phase: Payments gate (before taking payments)
- Only for: markets IN
- Sources: C:general

## SHOP-10 — Returns and refunds policy (blocker)

A written returns policy per category with the window, who pays return shipping and refunds to the original method through the gateway.

- Test: The policy page exists and a staging return refunds through the gateway.
- Phase: Payments gate (before taking payments)
- Sources: A§6.2, C:ecom-rules-2020

## SHOP-11 — India product disclosures (blocker)

Product pages show seller name and address, country of origin, total price with taxes and charges, return, refund, exchange, warranty and delivery terms and the grievance officer, plus the 2026 amendment's extra disclosures when in force.

- Test: A product page checklist is ticked for each field.
- Phase: Payments gate (before taking payments)
- Only for: markets IN
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: C:ecom-rules-2020, C:ecom-amend-2026

## SHOP-12 — India Legal Metrology declarations

Packaged goods show the Legal Metrology (Packaged Commodities) declarations on product pages.

- Test: A packaged product page shows the required declarations.
- Phase: Payments gate (before taking payments)
- Only for: markets IN
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: C:general

## SHOP-13 — EU shop rules (blocker)

EU shops meet the European Accessibility Act on the whole buying journey, offer the 14-day withdrawal right with its form and use the VAT One-Stop Shop.

- Test: An accessibility audit of the buying journey passes; the withdrawal form is linked at checkout.
- Phase: Payments gate (before taking payments)
- Only for: markets EU
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: C:eaa

## SHOP-14 — Real reviews only

Only verified buyers can review and reviews are not edited or hidden for being negative.

- Test: A non-buyer cannot post a review; the moderation log shows no negative-only removals.
- Phase: Core features
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: C:general

## SHOP-15 — Order emails once per event

Confirmation, shipping and refund emails are sent once per event with the invoice attached or linked.

- Test: A replayed event sends no second email.
- Phase: Core features
- Sources: A§11

## SHOP-16 — Abandoned-cart emails only with consent

Abandoned-cart emails go only to people who gave marketing consent.

- Test: A cart abandoned without consent sends nothing.
- Phase: Payments gate (before taking payments)
- Sources: A§4.4
