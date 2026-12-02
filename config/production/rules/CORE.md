<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# CORE — Secrets

Applies — always: static-site, content-site, web-app, ecommerce, marketplace, mobile-app, api-service; only rules that name the type: cli-or-library, browser-extension.
Not applicable when: browser-extension and other rare cells: rules are added when a project needs them (gaps doc §6); recheck if a project of this type needs the module.

## CORE-01 — Secrets only in the secret store (blocker)

Secrets live in the platform's secret store, never in code, chat, logs, screenshots or browser bundles; local development uses an ignored env file with test keys.

- Test: Secret scan of the tree and full history is clean; the built frontend bundle is grepped for key prefixes and holds none.
- Phase: Foundations
- Only for: types +cli-or-library, +browser-extension
- Refs: A04, ASVS-V13
- Sources: A§3.3

## CORE-02 — Separate keys per environment (blocker)

Every environment has its own keys, and the database service key is used only on the server.

- Test: The environment list shows distinct keys per environment; a search of client code finds no service key name.
- Phase: Foundations
- Sources: A§3.3

## CORE-03 — Secret scanning in CI (blocker)

Secret scanning runs on every commit and once over the full history.

- Test: The CI log shows the scanner on the last commit and a full-history run with no findings.
- Phase: Foundations
- Only for: types +cli-or-library, +browser-extension
- Example: Gitleaks
- Sources: A§3.3, A§3.12

## CORE-04 — No key reaches the frontend (blocker)

A feature that needs a paid API calls it from the server behind limits and a spending cap.

- Test: The bundle check of CORE-01 passes and each paid API call site is a server route.
- Phase: Foundations
- Sources: A§3.3

## CORE-05 — Rotate keys at handover and after exposure

Every key is rotated at handover and after any suspected exposure, with a written runbook.

- Test: The rotation runbook exists and its last run is logged with a date.
- Phase: Load test and launch
- Sources: A§3.3

## CORE-06 — Security headers on every response (blocker)

Every response carries a strict Content-Security-Policy with frame-ancestors 'none', HSTS with includeSubDomains once the domain is final, nosniff, a strict-origin-when-cross-origin referrer policy and a Permissions-Policy that turns off unused device features.

- Test: A header check on the home page, a signed-in page, an API route and an error page shows every header.
- Phase: Foundations
- Refs: A02, ASVS-V3
- Sources: A§3.5

## CORE-07 — HTTPS forced (blocker)

Every http request gets a 301 to https, TLS 1.2 or later, Secure cookies and no mixed content.

- Test: curl of the http address returns 301 to https; a TLS scan shows no version below 1.2; the browser console shows no mixed-content warning.
- Phase: Foundations
- Refs: A02, A04
- Sources: A§3.5

## CORE-08 — XSS protections (blocker)

Framework escaping everywhere, strict CSP, rich text cleaned with an allow-list and raw HTML off in structured content.

- Test: An XSS payload list is sent through every text field and rendered page and nothing executes.
- Phase: Foundations
- Refs: A05
- Sources: A§3.5

## CORE-09 — Dependencies locked and scanned (blocker)

Lockfiles committed, automated vulnerability alerts on, upgrades reviewed and dependency scans in CI; high and critical findings block merge.

- Test: CI shows the dependency scan on the last commit with no open high or critical finding.
- Phase: Foundations
- Only for: types +cli-or-library, +browser-extension
- Refs: A03, A06
- Example: Trivy, Dependabot, Renovate
- Sources: A§3.5, A§3.12

## CORE-10 — Static analysis in CI (blocker)

Static analysis for injection, missing checks and weak crypto runs on every pull request.

- Test: The CI log shows the static analyser on the last pull request with no open high finding.
- Phase: Foundations
- Only for: types +cli-or-library
- Example: Semgrep CE
- Sources: A§3.12

## CORE-11 — Container image scan

Every container image is scanned for vulnerabilities and licences before deploy.

- Test: The CI log shows the image scan for the deployed image digest.
- Phase: Foundations
- Example: Trivy
- Sources: A§3.12

## CORE-12 — Supply chain hygiene (blocker)

Lockfile installs, CI actions pinned to commit SHAs with a read-only token, a protected main branch, automated update pull requests, and new packages checked for age, maintainers and lookalike names.

- Test: The workflow files pin every action to a 40-character SHA; branch protection is on; the new-package checklist is in the pull request template.
- Phase: Foundations
- Only for: types +cli-or-library, +browser-extension
- Refs: A03, A08
- Sources: A§3.16

## CORE-13 — Verification level chosen

Pick an OWASP ASVS 5.0 level (L1 for sites and simple apps, L2 for anything with accounts, money or personal data) and map the register rows to its chapters.

- Test: The security document names the level and the register has an ASVS column filled for every security row.
- Phase: Prep (before money is spent)
- Sources: C:owasp-asvs

## CORE-14 — Third-party script inventory (blocker)

Every script on a page is listed with owner and purpose, loaded only from hosts the CSP allows, with Subresource Integrity where the file is static.

- Test: The inventory matches the scripts a browser loads on each page template; static files carry integrity attributes.
- Phase: Foundations
- Sources: C:pci-643, A§3.16

## CORE-15 — Exposed files never served (blocker)

.git, .env, backups, source maps and config files are never served.

- Test: A request for each path on production returns 404.
- Phase: Foundations
- Refs: A02
- Sources: A§3.16

## CORE-16 — Default and shared credentials removed (blocker)

No default or shared credentials anywhere; every staff and provider account is personal with MFA.

- Test: The access list shows one named person per account and MFA on each.
- Phase: Foundations
- Refs: A07
- Sources: A§3.16

## CORE-17 — Domain protection (blocker)

The domain has registrar lock, auto-renew, MFA on the registrar account and CAA records.

- Test: A WHOIS shows the lock; the registrar shows auto-renew and MFA; a DNS lookup shows CAA records.
- Phase: Prep (before money is spent)
- Only for: types static-site, content-site, web-app, ecommerce, marketplace, mobile-app, api-service
- Sources: C:general

## CORE-18 — Subdomain takeover prevented

No DNS record is left pointing at a removed service; DNSSEC on where the registrar supports it.

- Test: Every CNAME and A record resolves to a service the project owns; the DNS review is dated.
- Phase: Foundations
- Sources: A§3.16

## CORE-19 — Licence check in CI

A licence check runs in CI and refuses GPL or AGPL code in a closed product unless its terms were accepted in writing.

- Test: The CI log shows the licence check with no refused licence.
- Phase: Foundations
- Only for: types +cli-or-library, +browser-extension
- Sources: A§6.1, A§1

## CORE-20 — Encryption for stored tokens (blocker)

Stored third-party tokens use authenticated encryption (AES-256-GCM), never CBC, with the key in the secret store; provider encryption at rest is on.

- Test: A unit test round-trips a token and a tampered ciphertext fails to decrypt.
- Phase: Accounts
- Only for: types content-site, web-app, ecommerce, marketplace, mobile-app, api-service
- Refs: A04
- Sources: A§3.16, A§3.10

## CORE-21 — Cryptographic randomness (blocker)

Every token, ID and code comes from a cryptographic random source; a lint rule refuses Math.random outside visual effects.

- Test: The lint rule is on and a search finds no Math.random in token or ID code.
- Phase: Foundations
- Refs: A04
- Sources: A§3.10

## CORE-22 — Signed or pinned dependencies and builds (blocker)

Untrusted data is never deserialised into objects or code, and releases come only from CI with pinned dependencies.

- Test: A search finds no unsafe deserialiser on request data; the release log shows CI as the only publisher.
- Phase: Foundations
- Only for: types +cli-or-library
- Refs: A08
- Sources: A§3.16
