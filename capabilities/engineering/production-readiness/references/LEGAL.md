<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# LEGAL — Legal pages

Applies — only rules that name the type: static-site, cli-or-library, browser-extension; always: content-site, web-app, ecommerce, marketplace, mobile-app, api-service.
Not applicable when: browser-extension and other rare cells: rules are added when a project needs them (gaps doc §6); recheck if a project of this type needs the module.

## LEGAL-01 — Terms (blocker)

Terms cover minimum age, accounts, acceptable use, AI-content rules, output ownership, payments and renewal, cancellation, liability, takedown contact and governing law.

- Test: The Terms contain each section.
- Phase: Load test and launch
- Sources: A§4.5

## LEGAL-02 — Cookie notice (blocker)

A cookie notice lists what each cookie and tracker does and how to change consent.

- Test: The notice lists every cookie the browser shows.
- Phase: Load test and launch
- Only for: types +static-site
- Sources: A§4.5

## LEGAL-03 — Contact and grievance page (blocker)

A contact page with the named grievance officer and support hours.

- Test: The page exists and is linked from the footer.
- Phase: Load test and launch
- Sources: A§4.5

## LEGAL-04 — Trademark search before the domain

Search the product name in the relevant trademark classes before buying the domain.

- Test: The search result is saved with its date.
- Phase: Prep (before money is spent)
- Only for: types +static-site, +cli-or-library, +browser-extension
- Sources: A§6.1

## LEGAL-05 — Licence audit (blocker)

Fonts, music, stock media, images and every code dependency are checked for commercial use, attribution and AI-training or competing-service bans.

- Test: The licence audit lists each asset with its licence.
- Phase: Prep (before money is spent)
- Only for: types +static-site, +cli-or-library, +browser-extension
- Sources: A§6.1

## LEGAL-06 — Provider accounts owned by the client (blocker)

Every provider account is created and owned by the client.

- Test: The access list shows the client as owner of each account.
- Phase: Prep (before money is spent)
- Only for: types +static-site
- Decision (account-ownership): Who owns each provider account and pays each bill?
- Sources: A§6.1, A§8

## LEGAL-07 — Not-legal-advice header and confirmation (blocker)

Legal pages and rows marked confirm are checked by the client's lawyer or accountant before launch.

- Test: The register shows each confirm row checked with a date.
- Phase: Load test and launch
- Only for: types +static-site, +cli-or-library, +browser-extension
- Sources: A§0, C:general
