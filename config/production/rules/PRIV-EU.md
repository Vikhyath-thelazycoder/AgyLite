<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# PRIV-EU — GDPR

Applies — market EU, UK: static-site, content-site, web-app, ecommerce, marketplace, mobile-app, api-service, browser-extension; only rules that name the type: cli-or-library.
Not applicable when: browser-extension and other rare cells: rules are added when a project needs them (gaps doc §6); recheck if a project of this type needs the module.

## PRIV-EU-01 — GDPR scope decided (blocker)

Either limit sign-up to the home market or comply with GDPR and UK GDPR.

- Test: The decision is logged; if limited, sign-up refuses EU and UK addresses.
- Phase: Prep (before money is spent)
- Only for: types +cli-or-library
- Decision (gdpr-scope): Which countries may sign up or buy (this decides GDPR)?
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: A§4.2, A§8

## PRIV-EU-02 — Lawful basis and record of processing (blocker)

Each purpose has a lawful basis recorded in an Article 30 record of processing.

- Test: The record exists with a basis per purpose.
- Phase: Load test and launch
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: A§4.2

## PRIV-EU-03 — GDPR rights within one month (blocker)

Access, rectification, erasure, restriction, portability and objection are answered within one month.

- Test: Each right has a tested path and a tracked deadline.
- Phase: Load test and launch
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: A§4.2

## PRIV-EU-04 — 72-hour breach notice (blocker)

Breaches are reported to the supervisory authority within 72 hours where required.

- Test: The breach runbook has the step and the timeline.
- Phase: Load test and launch
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: A§4.2

## PRIV-EU-05 — Transfer terms (blocker)

Data leaving the EU or UK uses Standard Contractual Clauses or an adequacy decision.

- Test: Each non-adequate provider's SCCs are saved.
- Phase: Load test and launch
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: A§4.2

## PRIV-EU-06 — EU or UK representative

Without an establishment there, appoint an EU or UK representative when targeting their residents.

- Test: The representative is named in the privacy policy.
- Phase: Load test and launch
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: A§4.2

## PRIV-EU-07 — ePrivacy cookie consent (blocker)

No non-essential cookies or trackers before consent.

- Test: The tracker check of PRIV-02 passes from an EU address.
- Phase: Load test and launch
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: A§4.2

## PRIV-EU-08 — Cyber Resilience Act reporting (blocker)

Products with digital elements on the EU market (apps, desktop software, CLIs, devices) report actively exploited vulnerabilities and severe incidents through ENISA's platform since 11 September 2026; full rules from December 2027; pure SaaS is mostly out of scope.

- Test: The applicability decision is recorded; the incident runbook has the CRA reporting step if it applies.
- Phase: Load test and launch
- Only for: types mobile-app, cli-or-library, browser-extension
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: C:eu-cra

## PRIV-EU-09 — European Accessibility Act (blocker)

E-commerce and listed services sold in the EU meet the EAA since 28 June 2025 (EN 301 549, WCAG 2.1 AA today).

- Test: An accessibility audit of the buying journey passes.
- Phase: Load test and launch
- Only for: types ecommerce, marketplace, mobile-app, web-app
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: C:eaa

## PRIV-EU-10 — Imprint where required

Sites aimed at Germany or Austria publish an imprint.

- Test: The imprint page exists when those markets are targeted.
- Phase: Load test and launch
- Only for: types +static-site; markets EU
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: C:general
