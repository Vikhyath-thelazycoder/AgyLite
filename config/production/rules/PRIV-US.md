<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# PRIV-US — United States consumer and privacy rules

Applies — market US: static-site, content-site, web-app, ecommerce, marketplace, mobile-app, api-service, browser-extension; not applicable: cli-or-library.
Not applicable when: browser-extension and other rare cells: rules are added when a project needs them (gaps doc §6); recheck if a project of this type needs the module.

## PRIV-US-01 — FTC fake-reviews rule

No fake, bought or suppressed reviews or testimonials.

- Test: The review process is documented and has no incentive without disclosure.
- Phase: Load test and launch
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: C:general

## PRIV-US-02 — State age-signal laws (blocker)

Where app stores pass age bands (Texas, Utah, Louisiana), the app uses them and rates the app and its purchases.

- Test: The age-range API is called and its answer gates the app.
- Phase: Load test and launch
- Only for: types mobile-app
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: C:age-signal-laws

## PRIV-US-03 — Privacy policy covers US rights

The privacy policy states the rights US users have and how to use them.

- Test: The policy section exists and was confirmed by counsel.
- Phase: Load test and launch
- Only for: types +static-site
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: C:general
