# engineering/realtime — Realtime

Live updates, chat and presence over WebSockets or server-sent events — origin and room checks, heartbeats, fan-out, reconnect without lost messages.

- **Use when:** websocket, websockets, socket.io, server-sent events, live chat, live updates
- **Activation:** on-demand · priority 50 · context L2
- **Needs:** runtime none; codebase analysis first
- **Loads:** Agylite guide (skill agylite/engineering-realtime)
- **Done means:** a connection from a foreign origin and a join to a room the user does not belong to are both refused in a test · a client that drops and reconnects receives the messages it missed
- **Related:** engineering/backend, engineering/secure-coding · **Fallback:** —
