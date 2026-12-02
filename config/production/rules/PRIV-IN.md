<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# PRIV-IN — India privacy and app law (DPDP

Applies — market IN: static-site, content-site, web-app, ecommerce, marketplace, mobile-app, api-service, browser-extension; not applicable: cli-or-library.
Not applicable when: browser-extension and other rare cells: rules are added when a project needs them (gaps doc §6); recheck if a project of this type needs the module.

## PRIV-IN-01 — DPDP notice (blocker)

Before or at consent, an itemised notice says what personal data, for what purpose, how to withdraw, how to use rights and how to complain to the Data Protection Board, in English or an Eighth Schedule language on request.

- Test: The notice page has each item and a language option.
- Phase: Load test and launch
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: A§4.1, C:dpdp-rules

## PRIV-IN-02 — DPDP consent (blocker)

Consent is free, specific, informed and given by a clear action, one purpose per consent, recorded with notice version and time; withdrawal is as easy and stops processing.

- Test: Consent rows store version and time; withdrawal stops the purpose's processing.
- Phase: Load test and launch
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: A§4.1

## PRIV-IN-03 — Legitimate uses recorded

Each purpose records whether it uses consent or a legitimate use.

- Test: The record of purposes has a basis per row.
- Phase: Load test and launch
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: A§4.1

## PRIV-IN-04 — Minimum age decided (blocker)

Users under 18 need verifiable parental consent and no tracking or targeted ads; the simplest path is an 18+ rule in the Terms and at sign-up.

- Test: The decision is logged; sign-up shows the age box.
- Phase: Load test and launch
- Decision (minimum-age): What is the minimum age (18 is simplest under the DPDP Act)?
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: A§4.1

## PRIV-IN-05 — DPDP rights (blocker)

Users can get a summary of their data, correct, complete, update and erase it, use grievance redressal and nominate someone.

- Test: Each right has a working path tested end to end.
- Phase: Load test and launch
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: A§4.1

## PRIV-IN-06 — Grievance contact (blocker)

A named grievance contact (email and page) answered within the time the Rules set.

- Test: The page exists and a test grievance gets an answer in time.
- Phase: Load test and launch
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: A§4.1, A§4.5

## PRIV-IN-07 — DPDP breach notice (blocker)

Affected users and the Data Protection Board are told without delay, with a detailed report to the Board within the time the Rules set (72 hours as published).

- Test: The breach runbook has both notices and the timeline.
- Phase: Load test and launch
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: A§4.1

## PRIV-IN-08 — DPDP log retention (blocker)

Logs the Rules name are kept for the minimum period (one year as published) and every kind of data has a retention period.

- Test: The log store's retention setting matches.
- Phase: Load test and launch
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: A§4.1

## PRIV-IN-09 — Cross-border transfers checked

Transfers go only to countries the government has not restricted.

- Test: The outside-services list regions are checked against the current list.
- Phase: Load test and launch
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: A§4.1

## PRIV-IN-10 — Significant Data Fiduciary duties

If notified as a Significant Data Fiduciary, appoint a Data Protection Officer in India and run audits and impact assessments.

- Test: The notification status is recorded.
- Phase: Load test and launch
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: A§4.1

## PRIV-IN-11 — DPDP phase dates

The DPDP Rules were notified on 13–14 November 2025; consent managers from November 2026; most fiduciary duties about May 2027; check which apply on the launch date.

- Test: The plan records which duties are in force on the launch date.
- Phase: Load test and launch
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: C:dpdp-rules

## PRIV-IN-12 — CERT-In reporting, logs and clocks (blocker)

Report listed cyber incidents to CERT-In within 6 hours, keep system logs for 180 days within India and sync clocks to an Indian time source.

- Test: The incident runbook has the 6-hour step; log retention and NTP settings match.
- Phase: Foundations
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: A§3.11, A§4.3

## PRIV-IN-13 — No dark patterns (blocker)

No false urgency, basket sneaking, confirm shaming, forced action, subscription traps, interface interference, bait and switch, drip pricing, disguised ads, nagging, trick questions or SaaS billing tricks.

- Test: A dark-pattern review of sign-up, checkout and cancel finds none.
- Phase: Load test and launch
- Only for: types +static-site
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: A§4.3

## PRIV-IN-14 — E-Commerce Rules basics (blocker)

Seller details, clear prices including taxes, a refund and cancellation policy and a grievance officer.

- Test: The pages show each item.
- Phase: Load test and launch
- Only for: facets payments-one-time, subscriptions
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: A§4.3, C:ecom-rules-2020

## PRIV-IN-15 — Intermediary rules for user content (blocker)

Products where users publish content have a grievance officer and takedown handling under the IT Act intermediary rules.

- Test: The grievance and takedown process is documented and tested.
- Phase: Load test and launch
- Only for: facets ugc
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: A§4.3
