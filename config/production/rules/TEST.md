<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# TEST — Security testing and release checks

Applies — only rules that name the type: static-site, cli-or-library; always: content-site, web-app, ecommerce, marketplace, mobile-app, api-service; not applicable: browser-extension.
Not applicable when: browser-extension and other rare cells: rules are added when a project needs them (gaps doc §6); recheck if a project of this type needs the module.

## TEST-01 — Test layers (blocker)

Types, lint, unit, integration, end-to-end, RLS and cross-account, public-key, webhook replay, worker crash, SSRF, session expiry, OAuth invalid_grant, upload idempotency and key-rotation tests exist where the feature does.

- Test: The test plan maps each layer to a suite or marks it not applicable.
- Phase: Foundations
- Sources: A§3.12

## TEST-02 — Web scanner baseline in CI (blocker)

A passive web scanner baseline runs in CI on staging and an authenticated full scan passes before launch.

- Test: The CI log shows the baseline; the full scan report has no high finding.
- Phase: Hardening
- Only for: types +static-site
- Example: OWASP ZAP
- Sources: A§3.12, A§3.13

## TEST-03 — Template scanner on staging

A template scanner for known holes and misconfigurations runs on staging before launch.

- Test: The scan report has no high finding.
- Phase: Hardening
- Example: Nuclei
- Sources: A§3.12

## TEST-04 — Attack bots on staging (blocker)

Fake sign-up bots, login guessing, free-plan spam, scraping, mass uploads, replayed webhooks and a jailbreak prompt list run against staging only, with a written scope.

- Test: Each bot run is logged with its result and scope.
- Phase: Hardening
- Sources: A§3.12, A§0

## TEST-05 — User bots walk every journey (blocker)

User bots walk every journey at human pace on staging, and a live bot check runs after launch.

- Test: The journey suite passes on staging; the live check runs on a schedule.
- Phase: Hardening
- Sources: A§3.12, A§11

## TEST-06 — High findings block release (blocker)

High and critical findings block merge or release unless accepted in writing.

- Test: The release checklist shows no open high finding without acceptance.
- Phase: Hardening
- Only for: types +static-site, +cli-or-library
- Sources: A§3.12, A§3.13

## TEST-07 — Release security checks (blocker)

Secret, dependency, static and container scans pass; RLS, cross-account and public-key suites pass; every applying 20-attack row has a passing test.

- Test: The release checklist links each passing run.
- Phase: Load test and launch
- Only for: types +cli-or-library
- Sources: A§3.13

## TEST-08 — Security review per sensitive change (blocker)

Security-sensitive changes get a dedicated security review, and a full review runs before launch and each later phase.

- Test: The pull request shows the review; the pre-launch review is dated.
- Phase: Hardening
- Sources: A§3.13

## TEST-09 — Pentest coverage mapped (blocker)

Every OWASP Top 10, API Top 10 and LLM Top 10 item that applies maps to a rule and a test, and an outside pentest or full authenticated scan passes before launch.

- Test: The coverage map has a test per applying item; the pentest report is saved.
- Phase: Load test and launch
- Sources: A§3.16, A§7

## TEST-10 — Quality bar for the core output

A written bar for what the product makes, a fixed test set scored on every change and the result must not get worse.

- Test: The scored test set runs in CI.
- Phase: Core features
- Sources: A§11
