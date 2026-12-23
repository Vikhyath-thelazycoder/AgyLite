---
name: engineering-realtime
description: Live updates, chat and presence over polling, server-sent events or WebSockets - pick the simplest transport, then make the server safe and the client able to reconnect without losing messages.
---

# Realtime

1. **Look at the project first.** Find an existing realtime library, broker or hosted service and use it. Check where
   the app runs: many serverless platforms cannot hold a socket open, so there you need a hosted service or a separate
   long-running process. Tell the user before adding either.
2. **Pick the simplest transport that fits.**

   | Need | Use |
   |---|---|
   | Fresh within 10 seconds or more | Polling with a conditional request |
   | Server to browser only: status, feed, progress | Server-sent events (`EventSource` reconnects by itself and sends `Last-Event-ID`). Serve over HTTP/2: on HTTP/1.1 a browser allows about 6 connections per site, across all tabs |
   | Both directions, often: chat, presence, shared editing, games | WebSocket |

3. **Keep the database as the truth.** Write first, then broadcast. A socket message is a hint that something changed;
   a client that missed it must be able to fetch it.
4. **Guard the connection.**
   - Compare the `Origin` header with a fixed list of your own sites during the handshake and refuse the rest. CORS
     does not protect WebSockets, so with cookie login any website could otherwise open a socket as your user.
   - Log the user in before accepting anything: the session cookie, or a single-use ticket that expires in seconds and
     was fetched over HTTPS. Never put a long-lived token in the URL; URLs end up in logs.
   - Close the socket when the session ends or the user's access is removed.
5. **Guard every message.** Being connected is not permission.
   - Check that the user belongs to the room on join, on every send and on every history request. Take the sender's
     identity from the connection, never from the message.
   - Validate each message against a schema. Set a maximum size in the server library, and a rate limit per user.
   - Escape what users wrote when you show it.
6. **Notice dead connections.** Ping about every 25 seconds, under the idle timeout of your proxy (often 60 seconds),
   and drop a client that misses two. Browsers cannot see ping frames, so also send a small heartbeat message and let
   the client reconnect when it stops arriving.
7. **Work on more than one server.** Users in one room will be on different instances. Publish each event through a
   broker (Redis pub/sub, NATS, or the library's adapter) and let every instance deliver to its own sockets. Presence is
   counted per connection with an expiry, so closing one of two tabs does not show the user as offline.
8. **Reconnect without losing messages.**
   - Give each message an id that increases within its room. On reconnect the client sends the last id it saw and the
     server returns what came after, from the database. Redis pub/sub keeps nothing, so it cannot do this.
   - Subscribe first, then read the missed messages, and drop duplicates by id; the other order leaves a gap.
   - The client sends its own id with each message, so a retry is stored once.
   - Wait longer after each failed attempt, with a random part and a cap of about 30 seconds. Stop on "not logged in"
     or "not allowed" and tell the user.
9. **Handle slow clients and deploys.** Limit how much may wait for one client; past the limit, skip updates that a
   newer one replaces, or disconnect and let the client catch up. On shutdown stop accepting, close with code 1001, and
   spread the disconnects so thousands do not reconnect in the same second.
10. **Test with two real clients:** a foreign origin, a room the user is not in, an oversized message, a dropped
    connection that catches up, and two server instances if production runs more than one.

For queues behind the socket load `sysdesign/messaging-streaming`; for the balancer in front of it load
`sysdesign/load-balancing` (`agylite skill load <name>`).

## Report

- The transport chosen and why the simpler one was not enough.
- Where origin, login and room membership are checked (file and line).
- How a client catches up after a drop, and how many connections or instances this was tested with.
- Anything added to run: a broker, a hosted service, a long-running process.

## Before you finish

- A foreign origin and a room the user is not in are both refused, each with a test.
- Stopping the server for a minute and starting it again loses no message.
- No long-lived token appears in a URL or a log.
- Listeners and timers are removed when a page or component goes away.
