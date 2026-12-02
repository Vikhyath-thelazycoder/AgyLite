<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# ADMIN — Admin panel and CMS

Applies — not applicable: static-site, api-service, cli-or-library, browser-extension; with facet admin: content-site, web-app, mobile-app; always: ecommerce, marketplace.
Not applicable when: no staff or admin screens; recheck if an admin panel.

## ADMIN-01 — MFA on every admin API (blocker)

Every admin API needs MFA, dangerous actions need fresh MFA, admin sessions have limits and only the owner changes staff.

- Test: A dangerous action without a fresh MFA is refused; a non-owner cannot add staff.
- Phase: Admin
- Refs: A01, API5
- Sources: A§3.8, A§1

## ADMIN-02 — Admin pages hidden and checked on the server (blocker)

Admin pages look missing without a staff session and every admin action is checked on the server.

- Test: A signed-out and a customer request to admin routes return 404.
- Phase: Admin
- Sources: A§3.15, A§3.8

## ADMIN-03 — Safe edited content (blocker)

CMS content is structured, cleaned with an allow-list, links use safe schemes and media is referenced by ID only.

- Test: A javascript link and a script tag saved in the CMS render as text or are removed.
- Phase: Admin
- Sources: A§3.8

## ADMIN-04 — Drafts never leak through the cache (blocker)

Previews use an uncached route; caching is HTML-only and keyed on the right headers.

- Test: A draft URL fetched signed out returns 404 and no cache entry.
- Phase: Admin
- Sources: A§3.8

## ADMIN-05 — Switches fail closed (blocker)

One real switch list; payments, posting and paid AI fail closed and workers check switches on each job.

- Test: Turning a switch off or making the switch store unavailable stops the feature and its jobs.
- Phase: Admin
- Sources: A§3.8, A§2

## ADMIN-06 — Public settings allow-list (blocker)

Only settings on a public allow-list are served publicly, and keys are never shown or edited in the admin panel.

- Test: The public settings endpoint returns only listed keys; the admin panel shows no secret value.
- Phase: Admin
- Sources: A§3.8

## ADMIN-07 — Safe email templates (blocker)

Email templates are logic-less and escaped, links use the project's own domain and changes need fresh MFA.

- Test: A template with a script and a foreign link is refused or escaped.
- Phase: Admin
- Sources: A§3.8

## ADMIN-08 — Bulk export caps (blocker)

Staff exports have daily caps and alerts.

- Test: An export over the cap is refused and raises an alert.
- Phase: Admin
- Sources: A§3.8

## ADMIN-09 — Tamper-proof audit log (blocker)

No role can update or delete the audit log; entries are hash-chained and a locked copy is made daily.

- Test: An update on the audit table as every role fails; the hash chain verifies.
- Phase: Admin
- Refs: A09
- Sources: A§3.8, A§3.15

## ADMIN-10 — Bad publish does not survive a restore

A restore purges caches and bumps the content version; browser cache is short.

- Test: The restore drill shows the purge and the new version.
- Phase: Hardening
- Sources: A§3.8

## ADMIN-11 — Outside-services, retention and caps screens

Admin screens exist for the outside-services list, retention periods and spending caps.

- Test: Each screen loads with sample data in the design phase.
- Phase: Design and frontend (sample data only)
- Sources: A§1, A§4.7
