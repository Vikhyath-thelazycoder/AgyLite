# Observability (core)

Make production behaviour visible: logs, metrics, traces and alerts, written with the feature like its tests. Not for a failure
happening right now (that is debugging) and not for tuning measured slowness.

## 1. Questions first

Look at what the project already sends and where. Then write the 2 to 4 questions someone on call will ask about this feature,
for example "what share of payments fail, and why?". Every signal must help answer one. If you cannot name the questions, do
not instrument yet.

| Signal | Answers |
|---|---|
| Metric | That something is wrong: how often, how fast |
| Trace | Where the time went, across services |
| Structured log | Why, for this one case |

## 2. Logs

- Events, not sentences: JSON with a stable `event` name and fields (`payment_failed`, `provider`, `errorCode`, `attempt`),
  through the project's logger, never `console.log`.
- `error`: someone may need to act. `warn`: degraded but handled. `info`: a business event. `debug`: off in production.
- **A request ID on every line.** Accept or create it at the edge, and pass it to every outbound call and queue message.
- When a scheduler, a webhook and a person can start the same job, add an `entryPoint` field where the run starts and pass it on.
- **Never log secrets, tokens, passwords or personal data.** List the fields that may be logged; never log a whole request
  body or header set.

## 3. Metrics

- Every endpoint and outside dependency: rate, errors, duration. Queues, pools and hosts: use, saturation, errors.
- Duration is a histogram, read as p50, p95 and p99. An average hides the slow 1%.
- **Labels come from small fixed sets:** route template, status class, provider. Never a user id, email, request id, full URL
  or error text: each new value is a new series, and the metrics store falls over.

## 4. Traces

OpenTelemetry with automatic instrumentation, loaded before anything else. Add your own spans only around meaningful work.
Carry the context across HTTP headers and queue messages. Sample low; keep all errors if the backend can.

## 5. Error tracking and uptime

Give each error its release, environment and request ID, and scrub personal data before it is sent. Upload source maps
privately. Check the site from outside as well: an app that is down cannot report itself.

## 6. Alerts

Alert on what users feel, not on causes:

| Page someone | Show on a dashboard |
|---|---|
| Error rate above 1% for 5 minutes | CPU at 85% |
| p99 above 2 seconds | One pod restarted |
| Oldest queue item above 10 minutes | Disk at 70% |

- Every alert needs an action. If the answer is "ignore it", delete the alert.
- Threshold and duration come from past data or the agreed target, not a guess. Say so when you had to guess.
- Two levels only: page (now) and ticket (this week).
- Every alert links to a runbook of at least three lines: what it means, the first check, who to call.
  `agylite context engineering/incidents` covers runbooks.

## 7. Prove it works

Telemetry is code and can be wrong. Force an error and find it by its request ID. Send test traffic and look at the series and
their labels. Follow one request through every service. Fire each new alert once, with a lowered threshold, and see it arrive.

## Finish line

- The questions are written down and each signal answers one.
- You looked at real output: structured, with a request ID, and with no secret or personal data in it.
- New endpoints and dependencies have rate, errors and a duration histogram, with bounded labels.
- Each new alert was fired once and links to a runbook, or the reply says it was not.
- The reply lists what the user must do: accounts, keys, where alerts go.

## Sections (same folder)

- `SKILL-questions.md`: when to use this, the questions, choosing a signal.
- `SKILL-logs.md`: logger code, request IDs, entry points. Read before writing logging code.
- `SKILL-metrics.md`: histogram and tracing code, label rules. Read before adding metrics or traces.
- `SKILL-alerts.md`: alert rules and runbook template. Read before creating alerts.
- `SKILL-verify.md`: checking the telemetry, common excuses, warning signs, the full checklist. Read for a review.
