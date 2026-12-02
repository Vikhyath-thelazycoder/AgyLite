<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# MOB — Mobile app security (MASVS)

Applies — not applicable: static-site, content-site, web-app, ecommerce, marketplace, api-service, cli-or-library, browser-extension; always: mobile-app.
Not applicable when: no mobile app; recheck if an Android or iOS app is added.

## MOB-01 — MASVS level chosen (blocker)

Verify against OWASP MASVS v2.1 with MASTG tests, MAS-L1 for most apps and L2 for money or health.

- Test: The security document names the level and maps rows to MASVS groups.
- Phase: Prep (before money is spent)
- Refs: MASVS-CODE
- Sources: C:owasp-masvs

## MOB-02 — The app is an untrusted client (blocker)

Every server rule still applies; the backend never trusts the app.

- Test: The cross-account matrix runs against the API with a modified app client.
- Phase: Core features
- Sources: C:owasp-masvs

## MOB-03 — No secrets in the bundle; secure storage (blocker)

No keys in the app bundle and tokens only in Keychain or Android Keystore.

- Test: A MobSF scan finds no secret; a code search shows tokens only in secure storage.
- Phase: Core features
- Refs: MASVS-STORAGE, MASVS-CRYPTO
- Sources: A§6.5

## MOB-04 — No sensitive data in logs or screenshots (blocker)

Sensitive data never goes to logs and screenshots of sensitive screens are blocked where needed.

- Test: Device logs during the main journeys hold no personal data.
- Phase: Core features
- Refs: MASVS-PRIVACY, MASVS-PLATFORM
- Sources: C:general

## MOB-05 — TLS only (blocker)

App Transport Security and the Android network security config allow no cleartext; certificate pinning only with a rotation plan.

- Test: A cleartext request from the app fails.
- Phase: Core features
- Refs: MASVS-NETWORK
- Sources: C:general

## MOB-06 — Device attestation for value

Sign-up, payments and free credits use Play Integrity and App Attest or DeviceCheck.

- Test: A request without a valid attestation is refused on those routes.
- Phase: Core features
- Refs: MASVS-RESILIENCE
- Sources: C:general

## MOB-07 — Deep links verified; WebViews locked (blocker)

Android App Links and iOS Universal Links are verified and WebViews load only the project's own origins.

- Test: assetlinks.json and apple-app-site-association validate; a WebView refuses a foreign URL.
- Phase: Core features
- Refs: MASVS-PLATFORM
- Sources: A§6.5

## MOB-08 — MobSF on every build (blocker)

MobSF static scan of every build and dynamic scan of test builds before each store release, with no high finding open.

- Test: The scan report for the release build has no high finding.
- Phase: Store release (mobile apps)
- Sources: A§6.5, A§3.12

## MOB-09 — Push notifications done right

Push permission is asked in context, opt-out is respected and no personal data shows on the lock screen.

- Test: The permission prompt appears only at the related action; a lock-screen notification hides details.
- Phase: Core features
- Sources: C:general

## MOB-10 — Forced update path

A minimum-version check can force an update; over-the-air updates only for JavaScript or assets within store rules.

- Test: Raising the minimum version on staging forces the update screen.
- Phase: Core features
- Sources: C:general
