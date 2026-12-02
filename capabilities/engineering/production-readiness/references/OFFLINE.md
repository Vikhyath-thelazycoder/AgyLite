<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# OFFLINE — Offline and sync

Applies — not applicable: static-site, content-site, api-service, cli-or-library, browser-extension; with facet offline: web-app, ecommerce, marketplace, mobile-app.
Not applicable when: works online only; recheck if offline use or a PWA is added.

## OFFLINE-01 — Local data encrypted (blocker)

Data stored for offline use is encrypted on the device.

- Test: A device file inspection shows no plain personal data.
- Phase: Core features
- Sources: C:general

## OFFLINE-02 — Conflict rules written

Conflict rules for sync are written down and tested.

- Test: A two-device edit test resolves as documented.
- Phase: Core features
- Sources: C:general

## OFFLINE-03 — Queued actions idempotent (blocker)

Actions queued offline carry idempotency keys and apply once.

- Test: A replayed queue applies each action once.
- Phase: Core features
- Sources: C:general, A§3.4
