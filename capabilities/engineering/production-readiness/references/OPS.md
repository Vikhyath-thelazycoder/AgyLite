<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# OPS — Monitoring

Applies — only rules that name the type: static-site, cli-or-library; always: content-site, web-app, ecommerce, marketplace, mobile-app, api-service; not applicable: browser-extension.
Not applicable when: browser-extension and other rare cells: rules are added when a project needs them (gaps doc §6); recheck if a project of this type needs the module.

## OPS-01 — Uptime checks from outside (blocker)

Uptime checks run every minute from outside the edge and alert a phone after two failures.

- Test: Stopping staging triggers an alert to the phone.
- Phase: Foundations
- Only for: types +static-site
- Sources: A§11

## OPS-02 — Alerts on security signals (blocker)

Alerts fire on repeated sign-in failures, token decrypt errors, unusual provider spend, permission denials, admin changes and balance mismatches.

- Test: Each signal is triggered on staging and alerts.
- Phase: Foundations
- Refs: A09
- Sources: A§3.11

## OPS-03 — Logs redacted (blocker)

Logs never hold tokens, cookies, keys or full personal content; logs are structured JSON so user text cannot add lines.

- Test: A redaction test sends secrets through each route and none appear in logs.
- Phase: Foundations
- Refs: A09
- Sources: A§3.11, A§3.16

## OPS-04 — Incident steps

Emergency steps pause the feature or provider with a switch, rotate keys, end affected sessions, keep logs, fix and release, and tell users and authorities as the law requires.

- Test: An incident drill follows the steps and is logged.
- Phase: Hardening
- Sources: A§3.11

## OPS-05 — security.txt and disclosure policy

Publish /.well-known/security.txt with a security contact and an Expires field, plus a vulnerability disclosure policy.

- Test: The file is served with Contact and Expires; the policy page exists.
- Phase: Load test and launch
- Only for: types +static-site, +cli-or-library
- Sources: A§3.11, C:general

## OPS-06 — Status page and support hours

A status page for the main services fed by uptime checks and published support hours.

- Test: The status page is live and linked from the footer.
- Phase: Load test and launch
- Sources: A§3.11, A§11

## OPS-07 — Health check and worker heartbeats (blocker)

A health check plus heartbeats from workers, with alerts that reach a phone.

- Test: Stopping a worker raises a heartbeat alert.
- Phase: Foundations
- Sources: A§6.4

## OPS-08 — Error tracking

A named error tracker with release tags, privately uploaded source maps and personal data scrubbed.

- Test: A forced error appears with its release and request ID and no personal field.
- Phase: Foundations
- Sources: B#34, A§11

## OPS-09 — Dashboards

Dashboards show traffic, errors, latency, queue depth, spend and sign-ups.

- Test: The dashboard shows each panel with live data.
- Phase: Load test and launch
- Sources: A§11

## OPS-10 — Timeouts on every outbound call

Every outbound call has a timeout shorter than its caller's.

- Test: A mocked slow provider times out before the request does.
- Phase: Core features
- Sources: B#20

## OPS-11 — Retry budgets

Every retry has a budget, backoff and jitter and respects Retry-After.

- Test: A failing provider sees at most the budgeted retries.
- Phase: Core features
- Refs: A10
- Sources: A§5, A§3.16

## OPS-12 — Dead-letter replay and alert

Dead-lettered jobs can be replayed with a tool and DLQ depth alerts.

- Test: A job is replayed from dead letters; the depth alert fires.
- Phase: Core features
- Sources: B#25

## OPS-13 — Scheduled job heartbeats

Every scheduled job reports a heartbeat and a missed run alerts.

- Test: Disabling a job raises the missed-run alert.
- Phase: Foundations
- Sources: B#26

## OPS-14 — Autoscaling with an upper bound

Scaling limits have an upper bound that acts as a cost cap.

- Test: The scaling config shows a maximum.
- Phase: Foundations
- Sources: B#30

## OPS-15 — Gradual rollout

Risky features roll out by percentage or cohort behind a flag.

- Test: A flag at 10 percent serves the feature to about 10 percent of test users.
- Phase: Core features
- Sources: B#43, A§11

## OPS-16 — Kill switches (blocker)

Every risky feature is behind a switch; payments, posting and paid AI have kill switches that fail closed.

- Test: Each kill switch stops its feature on staging.
- Phase: Core features
- Sources: A§11, A§3.8

## OPS-17 — Circuit breakers

Each outside provider has a circuit breaker and the open state shows a clear message.

- Test: A provider mocked down opens the breaker and the message shows.
- Phase: Core features
- Sources: B#45

## OPS-18 — Named fallbacks

Each dependency has a named fallback (cached data, queue for later, read-only mode).

- Test: The dependency list names each fallback and one is tried on staging.
- Phase: Core features
- Sources: B#46

## OPS-19 — On-call and severity levels

Who answers alerts and when is written down, with severity levels.

- Test: The on-call page names people and hours.
- Phase: Load test and launch
- Sources: A§11

## OPS-20 — Blameless postmortems

Every serious incident gets a blameless review with timeline, cause, actions and owners.

- Test: The template exists and the last incident has a filled one.
- Phase: After launch
- Sources: B#47, A§11

## OPS-21 — Disaster-recovery drill beyond data

A DR drill covers data, secrets, DNS, the domain registrar, the host account and the CI pipeline.

- Test: The drill log covers each item.
- Phase: Hardening
- Sources: B#103

## OPS-22 — Monthly review

Spend, consent, retention jobs and scan results are reviewed every month.

- Test: The monthly review log has an entry for the last month.
- Phase: After launch
- Only for: types +cli-or-library
- Sources: A§1

## OPS-23 — Configuration that fails closed

Settings have safe defaults that fail closed and one list says who can change each and where.

- Test: Removing a setting makes its feature fail closed; the settings list exists.
- Phase: Foundations
- Sources: A§11

## OPS-24 — Crash and ANR reporting

Crash and ANR reporting with personal data scrubbed and a crash-free sessions target before full rollout.

- Test: A forced crash appears in the tracker; the target is set.
- Phase: Store release (mobile apps)
- Only for: types mobile-app
- Sources: B#34, C:general

## OPS-25 — Certificate expiry alert

An alert fires 14 days before any certificate expires.

- Test: The monitor shows the check.
- Phase: Foundations
- Only for: types +static-site
- Sources: B#75
