<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# MOB-STORE — App store release

Applies — not applicable: static-site, content-site, web-app, ecommerce, marketplace, api-service, cli-or-library, browser-extension; always: mobile-app.
Not applicable when: no mobile app; recheck if an Android or iOS app is added.

## MOB-STORE-01 — Google Play target API (blocker)

New apps and updates target Android 16 (API 36) from 31 August 2026; the level rises every year.

- Test: The build's targetSdkVersion meets the current requirement.
- Phase: Store release (mobile apps)
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: C:play-target-api

## MOB-STORE-02 — 16 KB memory pages (blocker)

Apps targeting Android 15 and later support 16 KB memory pages (Google gives 1 February 2027 for updates).

- Test: The 16 KB alignment check passes on the release build.
- Phase: Store release (mobile apps)
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: C:android-16kb

## MOB-STORE-03 — Closed test for new personal Play accounts (blocker)

New personal Play accounts run a closed test with at least 12 testers opted in for the last 14 days before production access; plan two to three weeks.

- Test: The Play Console shows the closed test completed.
- Phase: Hardening
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: C:play-closed-testing

## MOB-STORE-04 — Android developer verification (blocker)

From 30 September 2026 users in Brazil, Indonesia, Singapore and Thailand install only apps from verified developers; global in 2027.

- Test: The developer account shows verified.
- Phase: Store release (mobile apps)
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: C:android-dev-verification

## MOB-STORE-05 — Apple privacy manifest (blocker)

The app and every third-party SDK ship a privacy manifest with required-reason APIs declared.

- Test: The archive validates with no missing-manifest warning.
- Phase: Store release (mobile apps)
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: C:apple-required-reason

## MOB-STORE-06 — In-app account deletion (blocker)

Accounts can be deleted inside the app, plus a web link for Google Play.

- Test: Deletion works from the app and from the web link.
- Phase: Store release (mobile apps)
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: C:apple-account-deletion, A§4.8

## MOB-STORE-07 — App Tracking Transparency (blocker)

The ATT prompt is shown before any cross-app tracking.

- Test: No tracking SDK starts before the ATT answer.
- Phase: Store release (mobile apps)
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: A§4.8, C:general

## MOB-STORE-08 — In-app purchase rules (blocker)

Digital goods and subscriptions use the store's billing (with the US external-link exception); physical goods and real-world services do not.

- Test: The purchase flows are checked against the current guidelines.
- Phase: Store release (mobile apps)
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: C:apple-us-guidelines

## MOB-STORE-09 — Signing key safe (blocker)

The signing key is in Play App Signing or a backed-up keystore.

- Test: The key backup or Play App Signing enrolment is confirmed.
- Phase: Store release (mobile apps)
- Sources: C:general

## MOB-STORE-10 — Staged rollouts

Releases roll out in stages with a crash-free target before full rollout.

- Test: The release shows a staged percentage.
- Phase: Store release (mobile apps)
- Sources: C:general

## MOB-STORE-11 — Store listing complete (blocker)

Screenshots, privacy policy URL, support URL, content rating questionnaire and review notes with a demo account.

- Test: The store console shows every field filled.
- Phase: Store release (mobile apps)
- Sources: C:general
