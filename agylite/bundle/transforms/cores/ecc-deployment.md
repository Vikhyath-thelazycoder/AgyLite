# Deploying an app (core)

Get an app onto a host safely: a repeatable build, checked settings, a health check, and a way back that works.

## Before you start

Find what exists: host settings (`vercel.json`, `fly.toml`, `Dockerfile`, a workflow), the database and its migrations, how
settings are read, and the domain. Then:

- **Host already chosen:** use it. **Not chosen:** a static site or a small web app belongs on a managed host; do not propose
  Kubernetes for one app. Recommend one host with its cost, and let the user choose.
- Never deploy, change DNS, run a production migration or spend money without a yes for that step.
- Command names and plans change: check the host's current documentation before giving a command.

## Steps

1. **Build it the way the host will,** from a clean checkout and the lock file. Run tests and the production build locally.
2. **Settings.** All configuration comes from the environment. Validate it at startup and stop with a clear message when a value
   is missing. Keep an example file with names and no values. Secrets go into the host's secret store, never into an image, a
   client bundle or the repository.
3. **Health.** `/health` says the process is alive, fast and without outside calls. A second check, `/ready`, covers the database
   and what the app cannot work without. Neither shows versions, hosts or error text to strangers.
4. **Database.** Migrations run once, before the new code, and must work with the old version too: add first, remove in a later
   release. Take a backup and know how to restore it.
5. **Staging or a preview first.** Then a smoke test: home page, sign-in, the main action, one write.
6. **Production,** with a yes. Watch errors and response times for at least 15 minutes.
7. **Domain and HTTPS** redirecting to one address.

## How to switch versions

| Way | When | Cost |
|---|---|---|
| Rolling (default) | Normal changes | Old and new run together, so both must work with the same data |
| Blue-green | An instant way back matters | Twice the servers during the switch |
| Canary | Risky change, much traffic | Needs split traffic and good metrics |

Most managed hosts do the first or second for you. Do not build your own.

## Way back, decided before the deploy

- The previous version is kept and can be put back with one command or click. Write down which: `vercel rollback`,
  `kubectl rollout undo deployment/<name>`, or the host's dashboard.
- Rolling back code does not roll back data. Undo a schema change with a reviewed down migration or a new forward one.
- Decide what triggers it, for example an error rate twice the normal one for 5 minutes.
- Try it once on staging.

## Containers, when the host needs one

Multi-stage build, a fixed base version, a non-root user, dependency files copied before the source, a `.dockerignore`, no
secrets in the image, no development packages in the last stage. Templates for Node, Go and Python are in `SKILL-docker.md`.

## Before the first production deploy

HTTPS everywhere, security headers, CORS for your own origins only, rate limits on public endpoints, resource limits,
structured logs without personal data, error tracking, an uptime check from outside, and backups restored once as a test.
For a real product the full list is `agylite production status`.

## Finish line

- The address answers with the new version, checked by opening it or calling the health check. If you did not deploy, say so.
- The smoke test passed on the deployed app, not only locally.
- The way back is written down, and the reply says whether it was tried.
- No secret is in the repository, the image, the client bundle or the reply.
- The reply lists what the user must do: accounts, DNS records, secrets by name, and the monthly cost if it is known.

## Sections (same folder)

- `SKILL-strategies.md`: rolling, blue-green and canary in full.
- `SKILL-docker.md`: Dockerfiles for Node, Go and Python. Read before writing one.
- `SKILL-pipeline.md`: a GitHub Actions pipeline with an image build. Read when a pipeline deploys.
- `SKILL-health.md`: health check code, probes, validating settings.
- `SKILL-rollback.md`: rollback commands, and the full readiness checklist. Read before production.
