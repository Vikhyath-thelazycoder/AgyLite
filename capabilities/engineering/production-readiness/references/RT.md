<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# RT — Realtime and sockets

Applies — not applicable: static-site, cli-or-library, browser-extension; with facet realtime: content-site, web-app, ecommerce, marketplace, mobile-app, api-service.
Not applicable when: no live connections; recheck if chat.

## RT-01 — Origin and session on connect (blocker)

Sockets check Origin and the session on connect and drop when the session ends.

- Test: A foreign Origin and a signed-out client are refused.
- Phase: Core features
- Sources: A§3.10

## RT-02 — Channel authorization (blocker)

A client joins only channels it is allowed to see.

- Test: Subscribing to another user's channel is refused.
- Phase: Core features
- Sources: A§3.2a

## RT-03 — Message limits

Messages have size and rate limits per connection.

- Test: An over-size message and a flood are dropped.
- Phase: Core features
- Sources: A§3.6, C:general
