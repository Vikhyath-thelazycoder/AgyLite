<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# SUBS — Subscriptions

Applies — not applicable: static-site, cli-or-library, browser-extension; with facet subscriptions: content-site, web-app, ecommerce, marketplace, mobile-app, api-service.
Not applicable when: no recurring billing; recheck if plans.

## SUBS-01 — Subscription state machine (blocker)

Subscriptions have states pending, active, past_due, cancelling and expired in the database, moved only by verified gateway events, reconciliation or an audited staff action.

- Test: A test tries every illegal move and each is refused.
- Phase: Payments gate (before taking payments)
- Sources: A§6.2

## SUBS-02 — Grace period for failed renewals (blocker)

A failed renewal moves to past_due with a decided grace period, retries on a fixed schedule and emails, then expired.

- Test: A staging failed renewal follows the schedule and expires after the grace period.
- Phase: Payments gate (before taking payments)
- Decision (grace-period): How long is the grace period after a failed renewal (for example 3 to 7 days)?
- Sources: A§6.2

## SUBS-03 — Allowance resets on each customer's billing date (blocker)

Allowances reset on each customer's own billing date; annual plans grant a monthly allowance twelve times, exactly once each.

- Test: A clock-moved test grants each monthly allowance exactly once.
- Phase: Payments gate (before taking payments)
- Sources: A§6.2

## SUBS-04 — Upgrade and downgrade rule (blocker)

Upgrades and downgrades follow one decided rule, with one open change at a time.

- Test: Tests cover upgrade proration, downgrade at renewal and a second change refused.
- Phase: Payments gate (before taking payments)
- Decision (plan-changes): How do upgrades and downgrades work (prorated at once, or at the next renewal)?
- Sources: A§6.2

## SUBS-05 — One trial per person (blocker)

Trials are checked against verified email, OAuth account, phone if collected and payment instrument.

- Test: A second trial with a new email but the same card is refused.
- Phase: Payments gate (before taking payments)
- Decision (trial-rule): Is there a free trial, and how long?
- Refs: API6
- Sources: A§6.2, A§3.6

## SUBS-06 — Cancel as easy as subscribe (blocker)

Cancel takes two taps from the plans page, cancels the recurring mandate at once and nothing is charged after.

- Test: A browser test cancels in two taps and the gateway shows the mandate cancelled.
- Phase: Payments gate (before taking payments)
- Sources: A§6.2, A§4.3

## SUBS-07 — Ledger and audit per state change (blocker)

Every state change writes a ledger row and an audit row.

- Test: A full lifecycle test leaves one ledger and audit row per move.
- Phase: Payments gate (before taking payments)
- Sources: A§6.2

## SUBS-08 — India e-mandates (blocker)

Recurring payments in India register the mandate with authentication, send a pre-debit notice at least 24 hours before each charge, need extra authentication above the current limit and can be cancelled any time.

- Test: A staging renewal sends the pre-debit notice 24 hours ahead.
- Phase: Payments gate (before taking payments)
- Only for: markets IN
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: A§4.3, A§6.2

## SUBS-09 — Failed paid work returns the allowance

Paid work that fails returns its reserved allowance automatically.

- Test: A forced job failure restores the allowance.
- Phase: Core features
- Sources: A§6.2
