<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# LAUNCH — Launch

Applies — only rules that name the type: static-site, cli-or-library, browser-extension; always: content-site, web-app, ecommerce, marketplace, mobile-app, api-service.
Not applicable when: browser-extension and other rare cells: rules are added when a project needs them (gaps doc §6); recheck if a project of this type needs the module.

## LAUNCH-01 — Gap register kept (blocker)

Every applying rule has a row with status, where, phase and blocker, and no row is marked done without its code and test.

- Test: The register has a row per selected rule and done rows link their test.
- Phase: Design and frontend (sample data only)
- Only for: types +static-site, +cli-or-library, +browser-extension
- Sources: A§0, A§9

## LAUNCH-02 — Risk acceptance in writing (blocker)

An open high or critical finding needs written acceptance from the owner and the client with reason, compensating control, owner and expiry.

- Test: Each open blocker has a filled acceptance form.
- Phase: Load test and launch
- Only for: types +static-site, +cli-or-library, +browser-extension
- Sources: A§3.14

## LAUNCH-03 — Go or no-go review (blocker)

A go or no-go review closes or accepts every blocker row before launch.

- Test: The review is dated with the blocker list empty or accepted.
- Phase: Load test and launch
- Only for: types +static-site, +cli-or-library, +browser-extension
- Sources: A§1, A§7

## LAUNCH-04 — Production A to Z done (blocker)

Every production A to Z area is done with its check recorded or written as not applicable with the reason.

- Test: The register shows each area with a check or a reason.
- Phase: Load test and launch
- Sources: A§11, A§7

## LAUNCH-05 — Decisions logged (blocker)

Every decision item is asked before it is decided and logged with the date and who made it.

- Test: The decisions log has an entry per decision row.
- Phase: Prep (before money is spent)
- Only for: types +static-site
- Sources: A§0, A§8

## LAUNCH-06 — Support ready

Help pages, a contact form with CAPTCHA, ticket tracking, published response times and canned answers for billing and account questions.

- Test: A test ticket goes through to a tracked answer.
- Phase: Load test and launch
- Sources: A§11

## LAUNCH-07 — Handover

The client owns every account, keys are rotated at handover, documentation and the access list are delivered and a support period is agreed.

- Test: The handover checklist is signed.
- Phase: After launch
- Only for: types +static-site, +cli-or-library
- Sources: A§11

## LAUNCH-08 — Vendors list with fallbacks

One list of outside services with owner, bill, limits, data agreement, status page and a fallback or failure plan.

- Test: Every vendor row has each field.
- Phase: Load test and launch
- Sources: A§11, A§4.7

## LAUNCH-09 — Documents updated, not only code

The plan, security notes, gap register, decisions log and test plan are updated with each rule as it lands.

- Test: Each done row's commit touches the register.
- Phase: After launch
- Only for: types +cli-or-library
- Sources: A§0
