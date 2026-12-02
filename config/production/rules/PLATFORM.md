<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# PLATFORM — Platform policies (Google API data

Applies — not applicable: static-site, cli-or-library, browser-extension; with facet oauth-integrations, video-publishing: content-site, web-app, ecommerce, marketplace, mobile-app, api-service.
Not applicable when: no platform APIs used for users; recheck if Google.

## PLATFORM-01 — Google API Limited Use (blocker)

Follow the Google API Services User Data Policy (Limited Use), explain the use in the privacy policy and link to Google's settings for removing access.

- Test: The privacy policy has the Limited Use statement and the link.
- Phase: Integrations (OAuth
- Only for: facets oauth-integrations
- Sources: A§4.8

## PLATFORM-02 — YouTube terms and synthetic content (blocker)

Follow the YouTube API Services Terms and disclose altered or synthetic content where required.

- Test: The upload flow sets the synthetic-content disclosure when needed.
- Phase: Integrations (OAuth
- Only for: facets video-publishing
- Sources: A§4.8

## PLATFORM-03 — Made-for-kids flag (blocker)

Children's content gets the made-for-kids flag and no ads targeted at children.

- Test: The upload form requires the flag decision.
- Phase: Integrations (OAuth
- Only for: facets video-publishing
- Sources: A§4.8

## PLATFORM-04 — Music and footage licences

Music and footage used in published video are licensed for commercial use and the licence is saved.

- Test: Each asset in a published video has a saved licence.
- Phase: Integrations (OAuth
- Only for: facets video-publishing
- Sources: A§6.1, C:general
