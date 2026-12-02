<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# PT — Common pentest findings

Applies — not applicable: static-site, cli-or-library, browser-extension; with facet accounts: content-site; always: web-app, ecommerce, marketplace, mobile-app, api-service.
Not applicable when: no server with accounts; recheck if accounts or server routes are added.

## PT-01 — Host header injection (blocker)

Every link is built from a fixed site address setting and never from the Host or X-Forwarded-Host header.

- Test: A reset request with a forged Host header sends a link to the real site.
- Phase: Hardening
- Sources: A§3.16

## PT-02 — Race conditions (blocker)

Double-spend paths run in one transaction or row lock.

- Test: 20 parallel requests on each money path succeed once.
- Phase: Hardening
- Refs: A06
- Sources: A§3.16

## PT-03 — CSV formula injection (blocker)

Export cells starting with =, +, -, @, tab or carriage return are escaped.

- Test: An export of a value starting with = is escaped.
- Phase: Hardening
- Sources: A§3.16

## PT-04 — Log injection (blocker)

Logs are structured and user text cannot add lines.

- Test: A value with a newline stays one log entry.
- Phase: Hardening
- Refs: A09
- Sources: A§3.16

## PT-05 — Clickjacking (blocker)

frame-ancestors none on every page.

- Test: Framing the site from another origin fails.
- Phase: Hardening
- Sources: A§3.16, A§3.5

## PT-06 — Web cache deception (blocker)

Private routes are no-store whatever the extension.

- Test: A request for /account/x.css returns no-store and is not cached.
- Phase: Hardening
- Sources: A§3.16

## PT-07 — SSRF-safe fetcher (blocker)

Any feature that fetches a URL allows http and https only, checks DNS and redirects, blocks private, loopback and metadata addresses and limits size and time.

- Test: Fetches of 169.254.169.254, localhost and a redirect to a private address are refused.
- Phase: Hardening
- Refs: API7
- Sources: A§3.5, A§3.12

## PT-08 — HTTP parameter pollution (blocker)

Schemas reject repeated parameters where one is expected.

- Test: A request with a repeated id is refused.
- Phase: Hardening
- Sources: A§3.16

## PT-09 — Insecure deserialisation (blocker)

Never deserialise untrusted data into objects; JSON only and schema-checked.

- Test: A code search finds no unsafe deserialiser on request data.
- Phase: Hardening
- Refs: A08
- Sources: A§3.16

## PT-10 — Command injection (blocker)

External commands run with argument arrays, never a shell string.

- Test: A file name with shell characters is processed safely.
- Phase: Hardening
- Refs: A05
- Sources: A§3.16, A§3.9
