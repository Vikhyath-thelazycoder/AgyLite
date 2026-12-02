<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# OAUTH — OAuth integrations

Applies — not applicable: static-site, cli-or-library, browser-extension; with facet oauth-integrations: content-site, web-app, ecommerce, marketplace, mobile-app, api-service.
Not applicable when: no connected third-party accounts; recheck if the product connects to a user's Google.

## OAUTH-01 — State and PKCE (blocker)

Every OAuth flow uses a state value and PKCE.

- Test: A callback with a missing or wrong state is refused.
- Phase: Integrations (OAuth
- Sources: A§1

## OAUTH-02 — Smallest scope (blocker)

Ask for the smallest scopes the feature needs.

- Test: The requested scopes match the documented list.
- Phase: Integrations (OAuth
- Sources: A§1, A§4.8

## OAUTH-03 — Tokens encrypted at rest (blocker)

OAuth tokens are encrypted with authenticated encryption and the key is in the secret store.

- Test: The database column holds ciphertext; the round-trip test passes.
- Phase: Integrations (OAuth
- Refs: A04
- Sources: A§1, A§3.16

## OAUTH-04 — invalid_grant handled (blocker)

A revoked or expired grant marks the connection broken and asks the user to reconnect.

- Test: A mocked invalid_grant shows the reconnect message and stops jobs for that account.
- Phase: Integrations (OAuth
- Sources: A§3.12

## OAUTH-05 — Disconnect revokes access (blocker)

Disconnecting or deleting the account revokes the third-party token at the provider.

- Test: After disconnect the provider shows the app's access removed.
- Phase: Integrations (OAuth
- Sources: A§4.6
