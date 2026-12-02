<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# PERF — Speed and scale

Applies — always: static-site, content-site, web-app, ecommerce, marketplace, mobile-app, api-service; not applicable: cli-or-library, browser-extension.
Not applicable when: no service to load-test; recheck if a hosted service is added.

## PERF-01 — Page budgets

Each page has budgets (LCP under 2.5 s, INP under 200 ms, CLS under 0.1 at the 75th percentile on mobile).

- Test: A lab run per template and field data after launch meet the budgets.
- Phase: Hardening
- Sources: A§11

## PERF-02 — Images optimised

Images use modern formats, responsive sizes and lazy loading, with a build check on image weight.

- Test: The build check fails on an oversized image.
- Phase: Hardening
- Sources: A§11, B#32

## PERF-03 — Video below the fold

Videos have posters and preload none below the fold.

- Test: The page loads no video bytes before scroll.
- Phase: Hardening
- Sources: A§11

## PERF-04 — JavaScript budget per route

Each route has a JavaScript budget checked in CI.

- Test: CI fails when a route passes its budget.
- Phase: Hardening
- Sources: B#33

## PERF-05 — Static assets on a CDN

Static assets are served from a CDN with long cache and hashed names.

- Test: An asset response shows a long max-age and a hashed name.
- Phase: Hardening
- Sources: B#31

## PERF-06 — Cache invalidation named

Every cached value has a named invalidation trigger and prices and stock are never stale at checkout.

- Test: Changing a price shows the new price at checkout at once.
- Phase: Hardening
- Sources: B#17

## PERF-07 — Cold starts measured

Cold start is measured on the chosen host and checkout and auth paths are kept warm or off cold-start platforms.

- Test: The measurement is recorded with p95 numbers.
- Phase: Hardening
- Sources: B#19

## PERF-08 — Measure first

Find the bottleneck before changing machines; use the platform's parallelism, fix queries, cache hot reads, queue write bursts and change language last.

- Test: Each scaling change has a before and after measurement.
- Phase: Hardening
- Only for: types +api-service
- Sources: A§6.3

## PERF-09 — Load test at launch traffic (blocker)

Load tests run at launch traffic and above with human pacing, with fake providers at full load and a recorded speed ladder and breaking point.

- Test: The load-test report records requests per second, errors and the breaking point.
- Phase: Load test and launch
- Sources: A§6.3, A§11

## PERF-10 — Queue limits and back-pressure

Queues have limits and back-pressure so a burst cannot sink the service.

- Test: The load test overfills the queue and new work is refused politely.
- Phase: Hardening
- Sources: A§11

## PERF-11 — App size and startup

The app's download size and cold startup time have budgets.

- Test: The release build report shows size and startup under budget.
- Phase: Hardening
- Only for: types mobile-app
- Sources: C:general
