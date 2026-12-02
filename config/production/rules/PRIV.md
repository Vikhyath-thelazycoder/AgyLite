<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# PRIV — Privacy

Applies — only rules that name the type: static-site, browser-extension; always: content-site, web-app, ecommerce, marketplace, mobile-app, api-service; not applicable: cli-or-library.
Not applicable when: handles no personal data; recheck if personal data.

## PRIV-01 — Privacy policy written from the code (blocker)

The privacy policy names every outside service that touches personal data, what it receives, why and where, plus purposes, retention, rights, grievance contact, children and cookies.

- Test: The policy is compared with the outside-services list and every entry appears.
- Phase: Load test and launch
- Only for: types +static-site, +browser-extension
- Sources: A§4.5

## PRIV-02 — No trackers before consent (blocker)

No analytics, ad pixel or session replay loads before the user accepts; Reject is as easy as Accept; consent is stored with its version.

- Test: A fresh browser shows no tracker request before Accept.
- Phase: Load test and launch
- Only for: types +static-site
- Example: GA4, PostHog, Meta Pixel, Hotjar
- Sources: A§4.4

## PRIV-03 — Withdrawal stops collection at once (blocker)

Rejecting after accepting, or opening a page that must not be tracked, stops collection without a reload; blocked storage never defaults to Accept.

- Test: After Reject the browser sends no further tracker request.
- Phase: Load test and launch
- Only for: types +static-site
- Example: GA4 window['ga-disable-<ID>'] = true
- Sources: A§4.4

## PRIV-04 — Replays and events hold no personal data (blocker)

Session replays mask all rendered text and analytics events hold no names, emails or phone numbers.

- Test: A replay of a signed-in page shows masked text; the event schema has no personal field.
- Phase: Load test and launch
- Sources: A§4.4, A§11

## PRIV-05 — Cookie-free analytics option

A cookie-free analytics option may run without consent where the law allows.

- Test: The market's rule is confirmed and recorded.
- Phase: Load test and launch
- Only for: types +static-site
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Example: Cloudflare Web Analytics
- Sources: A§4.4

## PRIV-06 — Separate marketing consent (blocker)

Marketing emails need their own consent, off by default.

- Test: The sign-up form has an unticked marketing box and a consent row is written only when ticked.
- Phase: Design and frontend (sample data only)
- Sources: A§4.4, A§1

## PRIV-07 — Field audit (blocker)

Every field collected but not used is deleted; no ID photos, selfies or precise location unless a law or the core feature needs them.

- Test: The field audit lists every personal field with its use.
- Phase: Load test and launch
- Sources: A§4.6

## PRIV-08 — Retention table and jobs (blocker)

Every kind of data has a retention period and a job that deletes it.

- Test: The table exists and each job's last run is logged.
- Phase: Load test and launch
- Decision (retention): How long is each kind of data kept, including invoices?
- Sources: A§4.6

## PRIV-09 — Delete account (blocker)

Account deletion in settings, confirmed by email, with a stated recovery window, then final deletion that revokes OAuth, deletes files, cancels subscriptions, mandates and scheduled work, and removes personal data except what tax law keeps.

- Test: An end-to-end deletion test checks each step.
- Phase: Load test and launch
- Sources: A§4.6

## PRIV-10 — Data export (blocker)

Users can download their data.

- Test: An export contains every personal field of the test account.
- Phase: Load test and launch
- Sources: A§4.6

## PRIV-11 — Outside-services list (blocker)

One list (an admin screen the privacy page reads) of each service, what it receives, purpose, region and DPA status.

- Test: The list matches the services in the code and config.
- Phase: Prep (before money is spent)
- Only for: types +static-site
- Sources: A§4.7

## PRIV-12 — DPAs accepted (blocker)

A data processing agreement is accepted or signed with every provider.

- Test: Each list entry shows a saved DPA.
- Phase: Prep (before money is spent)
- Sources: A§4.7, A§1

## PRIV-13 — Analytics plan tied to decisions

A short event plan tied to decisions (sign-up, first success, payment, cancel) with test accounts excluded.

- Test: The event plan exists and test accounts are filtered.
- Phase: Load test and launch
- Sources: A§11

## PRIV-14 — Sign-up consent screens in design

Sign-up shows the minimum-age box and a separate, unticked marketing box; delete-account, cancel and cookie screens exist from the design phase.

- Test: The design review lists each screen.
- Phase: Design and frontend (sample data only)
- Sources: A§1

## PRIV-15 — No real customer data before the gate (blocker)

Design and frontend work uses sample data only; private recordings and secrets are ignored by git.

- Test: The data folder holds only seed data; .gitignore lists recordings and env files.
- Phase: Design and frontend (sample data only)
- Only for: types +static-site
- Sources: A§1

## PRIV-16 — Logs and backups follow deletion (blocker)

Deletion removes personal data from logs and a minimal deletion record outside the backup is reapplied after any restore.

- Test: The restore drill reapplies the deletion record.
- Phase: Load test and launch
- Sources: A§4.6

## PRIV-17 — Store privacy forms match the policy (blocker)

Play Data safety and App Store privacy labels are filled from the outside-services list.

- Test: Each form entry matches a list entry.
- Phase: Store release (mobile apps)
- Only for: types mobile-app
- Sources: A§4.8, A§6.5
