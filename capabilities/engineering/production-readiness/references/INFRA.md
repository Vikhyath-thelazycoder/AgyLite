<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# INFRA — Workers

Applies — not applicable: static-site, cli-or-library, browser-extension; with facet uploads, ai: content-site; always: web-app, ecommerce, marketplace, mobile-app, api-service.
Not applicable when: only a managed static host; recheck if servers.

## INFRA-01 — Servers locked down (blocker)

SSH keys only, root login off, no inbound ports (reached through a tunnel) and automatic security updates.

- Test: A port scan finds nothing open; the SSH config shows keys only and root off.
- Phase: Foundations
- Example: Cloudflare Tunnel
- Sources: A§3.9

## INFRA-02 — Containers hardened (blocker)

Pinned base image, non-root user, read-only root filesystem, per-job resource limits, dropped capabilities and outbound traffic only to approved hosts.

- Test: The container spec shows each setting; a test job cannot write to the root filesystem.
- Phase: Foundations
- Sources: A§3.9

## INFRA-03 — Media tools restricted (blocker)

Media tools run with safe protocols only and strict argument arrays, never a shell string.

- Test: A file name with shell characters is processed safely; a URL input with a file protocol is refused.
- Phase: Foundations
- Refs: A05
- Example: FFmpeg -protocol_whitelist
- Sources: A§3.9

## INFRA-04 — No payment, OAuth or email secrets on workers (blocker)

Workers hold only the credentials their jobs need, never payment, OAuth or email secrets.

- Test: The worker's environment list holds none of those secrets.
- Phase: Foundations
- Sources: A§3.9

## INFRA-05 — Queues with leases and dead letters (blocker)

Queues have leases, retries with backoff, a dead-letter state, poison-job quarantine and a depth limit; only the current attempt may publish or settle a job.

- Test: A worker crash test re-runs the job once; a poison job lands in dead letters.
- Phase: Core features
- Sources: A§3.9, A§3.12, B#25

## INFRA-06 — Infrastructure as code

Platform config, migrations, DNS, WAF and cache rules are kept as code and changed through review and CI.

- Test: The repository holds each config and the last change came through a pull request.
- Phase: Foundations
- Sources: A§3.9, A§11

## INFRA-07 — Edge WAF or self-hosted WAF

A public origin without an edge WAF gets a self-hosted WAF reverse proxy.

- Test: The architecture doc names the WAF in front of every public origin.
- Phase: Foundations
- Example: SafeLine WAF only without an edge WAF
- Sources: A§3.12

## INFRA-08 — Versioned job payloads

Job payloads carry a version so old and new workers can run side by side during a release.

- Test: A test runs an old-version payload on the new worker.
- Phase: Core features
- Sources: A§6.4, A§2
