<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# DEV — Environments

Applies — always: static-site, content-site, web-app, ecommerce, marketplace, mobile-app, api-service, cli-or-library, browser-extension.
Not applicable when: browser-extension and other rare cells: rules are added when a project needs them (gaps doc §6); recheck if a project of this type needs the module.

## DEV-01 — Separate environments (blocker)

Local, preview, staging and production are separate, with separate keys and data; staging mirrors production settings.

- Test: The environment list shows four with distinct keys and data.
- Phase: Foundations
- Sources: A§11

## DEV-02 — Pull requests with green CI (blocker)

Every change goes through a pull request with review and green CI (types, lint, unit, end-to-end, scans).

- Test: Branch protection requires review and the CI checks.
- Phase: Foundations
- Only for: types +cli-or-library, +browser-extension
- Sources: A§11, A§3.9

## DEV-03 — Preview per pull request without production data

Each pull request gets a preview deploy that uses test keys and no production data.

- Test: A preview's environment shows test keys.
- Phase: Foundations
- Sources: A§11, B#69

## DEV-04 — Seed data

A seed script fills environments with fake data only.

- Test: The seed script runs on a fresh database and creates only fake records.
- Phase: Foundations
- Sources: B#70

## DEV-05 — One-step rollback and no-logout releases

Releases roll back in one step and never log customers out.

- Test: A staging release and rollback keep a signed-in session.
- Phase: Load test and launch
- Sources: A§11, A§6.4

## DEV-06 — Semantic versions

Releases and APIs use semantic versions.

- Test: Release tags follow semver.
- Phase: Foundations
- Only for: types +cli-or-library, +browser-extension
- Sources: B#71

## DEV-07 — User-facing changelog

A changelog users can read.

- Test: The changelog has an entry for the last release.
- Phase: Foundations
- Only for: types +cli-or-library, +browser-extension
- Sources: B#72

## DEV-08 — Documentation set

A README to run it locally in minutes, architecture and data flow, runbooks for each alert, a decisions log, an API description and handover notes.

- Test: A new developer runs it locally from the README; each alert links a runbook.
- Phase: Foundations
- Only for: types +cli-or-library
- Sources: A§11

## DEV-09 — Monthly upgrades and deprecation watch

Dependencies and runtimes are updated monthly, each provider API has a deprecation watch and keys, accounts and access are reviewed yearly.

- Test: The maintenance log has the last monthly entry.
- Phase: After launch
- Only for: types +cli-or-library, +browser-extension
- Sources: A§11

## DEV-10 — Threat model per feature

Each feature gets a short threat model and abuse cases before it is built.

- Test: The feature's design note has a threat and abuse section.
- Phase: Design and frontend (sample data only)
- Refs: A06
- Sources: A§3.16
