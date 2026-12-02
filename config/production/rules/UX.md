<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# UX — Error states

Applies — always: static-site, content-site, web-app, ecommerce, marketplace; only rules that name the type: mobile-app; not applicable: api-service, cli-or-library, browser-extension.
Not applicable when: no user interface; recheck if a user interface is added.

## UX-01 — Every state designed

Every screen has loading, empty, error, offline and limit states with plain messages that say what to do next.

- Test: A visual check per screen shows each state.
- Phase: Design and frontend (sample data only)
- Only for: types +mobile-app
- Sources: A§11

## UX-02 — Nothing lost on a failed save

A failed save keeps the user's input and retries are safe.

- Test: A forced save failure keeps the form filled.
- Phase: Core features
- Only for: types +mobile-app
- Sources: A§11

## UX-03 — Error boundaries

UI error boundaries per region so one widget cannot blank the screen.

- Test: A widget forced to throw leaves the rest of the page working.
- Phase: Core features
- Sources: B#39

## UX-04 — Friendly 404 and 500 pages

Custom 404 and 500 pages with a way back and the request ID.

- Test: Both pages render with a link home and the request ID.
- Phase: Core features
- Sources: B#40

## UX-05 — Browser and device support list

A written support list with end-to-end tests on Chromium, WebKit and Firefox and hand checks on a real iPhone and a low-end Android phone.

- Test: The support list exists and the cross-browser suite passes.
- Phase: Hardening
- Sources: A§11

## UX-06 — Mobile web fit

Every page fits a 360 px screen without sideways scroll, with safe-area insets and inputs that do not zoom.

- Test: A 360 px browser check finds no horizontal overflow.
- Phase: Hardening
- Sources: A§11

## UX-07 — Internationalisation

Text in one place per language, dates, numbers and currency formatted per locale, fonts for every script and layouts tested with the longest language.

- Test: A pseudo-locale run shows no clipped or hard-coded text.
- Phase: Core features
- Only for: types +mobile-app
- Sources: A§11

## UX-08 — Time handled right

Store UTC, show the customer's time zone and handle month ends and daylight-saving changes in schedules.

- Test: Tests schedule across a month end and a DST change.
- Phase: Core features
- Only for: types +mobile-app
- Sources: A§11

## UX-09 — Visual checks at three sizes

Visual checks at phone, tablet and laptop sizes.

- Test: Screenshots at the three sizes are reviewed per release.
- Phase: Hardening
- Sources: A§11

## UX-10 — Outside links safe

Outside links use rel noopener noreferrer.

- Test: A lint rule or HTML check finds no unsafe target blank link.
- Phase: Core features
- Sources: A§3.16
