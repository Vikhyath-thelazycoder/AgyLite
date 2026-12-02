<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# LOC — Location data

Applies — not applicable: static-site, cli-or-library, browser-extension; with facet location: content-site, web-app, ecommerce, marketplace, mobile-app, api-service.
Not applicable when: no location data; recheck if maps.

## LOC-01 — Location only when the core feature needs it (blocker)

Precise location is collected only when the core feature needs it and with permission asked in context.

- Test: The field audit justifies location; the prompt appears at the related action.
- Phase: Core features
- Sources: A§4.6

## LOC-02 — Location never exposed to others (blocker)

Other users see only coarse or chosen locations.

- Test: An API response for another user's profile has no precise coordinates.
- Phase: Core features
- Sources: C:general

## LOC-03 — Maps keys restricted

Maps keys are restricted by referrer or app and calls with cost go through the server with limits.

- Test: The key restriction is set in the provider console.
- Phase: Core features
- Sources: A§3.3, A§5
