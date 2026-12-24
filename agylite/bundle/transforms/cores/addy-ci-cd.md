# Build and deploy pipelines (core)

No change reaches production without passing the checks. Catch problems as early as possible, and ship small changes often: a
deploy of 3 changes is easier to debug than one of 30.

## Before you write

Look at the repository: the host (GitHub Actions, GitLab), existing workflows, the package manager and lock file, the language
version, and which commands exist for lint, types, tests and build. **Use the project's own commands and versions.** Do not
invent a script; if one is missing, say so. Run each command locally first, so the first pipeline run is not the first test.

## The gates, in this order

Lint → types → unit tests → build → integration tests → end-to-end (when it exists) → dependency audit.

- Run on every pull request and on every push to the main branch.
- **No gate is skipped or silenced.** Fix the code, not the rule. A flaky test is a bug.
- Failures block the merge: that is a branch protection setting only the user can make. Tell them which checks to require.

## Workflow rules

- Install from the lock file (`npm ci`, `uv sync --locked`, …), with the setup action's cache.
- Pin the language version to the one the project uses, and actions to a version.
- Give the job the smallest `permissions` it needs; `contents: read` is enough for checks.
- Integration tests: a service container with a health check, then migrations, then tests.
- End-to-end tests: install only the browsers used, and upload the report when they fail.
- Secrets live in the host's secret store. The pipeline that runs tests never holds production secrets. Never print one.

```yaml
name: CI
on:
  pull_request:
  push: { branches: [main] }
permissions: { contents: read }
jobs:
  quality:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with: { node-version: '22', cache: npm }
      - run: npm ci
      - run: npm run lint
      - run: npx tsc --noEmit
      - run: npm test
      - run: npm run build
      - run: npm audit --audit-level=high
```

This is the shape for a Node project. Take the commands from the repository, not from here.

## Deploying

- Pull request → preview. Main → staging → checks → production → watch errors for 15 minutes → done or roll back.
- Production needs a person's approval, or proof that staging passed. Do not set up automatic production deploys unasked.
- **Every deploy can be undone**, and the way back has been tried. Database changes must work with the previous version too.
- Risky features sit behind a flag, turned on for 1%, 10%, then everyone. Give each flag a removal date.
- For hosting, health checks and rollback commands: `agylite skill load ecc/deployment-patterns`.

## Slow pipeline (over 10 minutes)

Measure the steps, then in this order: cache dependencies; run lint, types and tests in parallel; skip jobs a change cannot
affect; split the test suite over several runners; move slow tests to a schedule; larger runners last.

## Finish line

- The workflow file is valid and every command in it ran locally, or the reply says which did not.
- A real run is green. If you could not push, the reply says it has not run yet.
- A failing test makes the pipeline fail: `|| true` and `continue-on-error` hide nothing.
- The reply lists the settings only the user can make: secrets by name, required checks, environments with approval.
- If it deploys: the way back is written down.

## Sections (same folder)

- `SKILL-pipeline.md`: the gates, and full workflows for checks, database and browser tests. Read before writing those jobs.
- `SKILL-failures.md`: working through a failing run.
- `SKILL-deploy.md`: previews, feature flags, staged rollout, a rollback workflow. Read when the pipeline deploys.
- `SKILL-settings.md`: environment files, dependency updates, pull request rules.
- `SKILL-speed.md`: making it faster, common excuses, warning signs, the checklist.
