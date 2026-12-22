# Ship: Fully Automated Ship Workflow (core)

gstack's own tools are not part of Agylite: steps marked *removed* are skipped; record progress with `agylite plan` and
evidence with `agylite verify`. The full text of every step is in the section files at the end.

STOP blocks advancement until its repair route clears; without one, end this attempt. Answer each AskUserQuestion before
continuing. Routine authorization never waives a gate.

**No confirmation needed for:** including uncommitted changes, a MICRO/PATCH bump, drafting CHANGELOG and commits, marking
completed TODOs, auto-fixing findings.

You own advancement; subagents return evidence, not permission. Keep one invocation record outside the product tree:
versions, approvals and their scope, reviews, checks (command, result, time, log), documentation, and the ordered list of
next steps. Every new invocation repeats Steps 1–16. A repair is inserted into that list before the pending steps; attempt
counts never reset.

## Steps, in order

Read each named file when you reach its step. `sections/` is in this skill's folder.

- **0 Base branch.** The PR's target, else the repository default. App Store or TestFlight distribution: read
  `sections/apple-release.md` first and follow it instead.
- **1 Pre-flight.** On the base branch: **abort**, ship from a feature branch. `git status`, then `git fetch origin <base>`;
  a failed fetch is a STOP. Look at the diff, untracked files and commits.
- **2 Distribution.** A new CLI, package or tool without a release pipeline: ask (add it now, defer as a P1 TODO, not
  needed). Never publish a release during `/ship`.
- **3 Merge the base before testing.** `git merge origin/<base> --no-edit`. Complex or ambiguous conflicts: **STOP**, show the
  choices, ask, wait.
- **4–6 Tests** and, if prompt files changed, evals: `sections/tests.md`. A red eval or shard: `sections/measure.md`.
- **6.5 Early Greptile PR:** `sections/greptile-early.md`.
- **7 Coverage:** `sections/test-coverage.md`. Generated tests must pass before commit.
- **8 Plan completion and scope drift:** `sections/plan-completion.md`.
- **9 Pre-landing review:** `sections/review-army.md`; 9.3 `sections/shared-code-reuse.md`.
- **10 Greptile comments:** `sections/greptile.md`. **11 Adversarial review:** `sections/adversarial.md`.
- **11.5 Bind the reviews.** Both reviews must cover the same final content. If not, repeat 9 → 10 → 11 → 11.5. Earlier
  reviews never count.
- **12 Version.** MICRO: under 50 lines, trivial. PATCH: 50+ lines, no feature. MINOR (any feature signal or 500+ lines) and
  MAJOR (breaking): **ask**, wait; cancel stops before any release write. No version file: ship without a bump, never create
  one. Already bumped: do not bump again. VERSION and the manifest disagree, or a version file is malformed: STOP.
- **13 CHANGELOG:** `sections/changelog.md`.
- **14 TODOS.md.** Add only approved deferrals, move proven completions, never turn dropped scope into TODOs.
- **14.5 Documentation audit, every ship:** `sections/documentation.md`. One initial run plus one more at most.
- **15 Commit** in bisectable chunks: each works alone, dependencies first, VERSION + CHANGELOG + TODOS last. No empty
  commit, no Git tag.
- **16 Verification gate**, below.
- **17 Push**, below.
- **18–19 PR/MR:** look up an open one first; a failed or ambiguous lookup is a STOP. `sections/pr-body.md` (in a Capy
  session also `sections/capy-pr.md`), or `sections/handoff.md` for `--no-pr` and automation lanes.
- **20–21 Metrics and nudge:** gstack tools, removed.

## Verification gate (Step 16)

**IRON LAW: NO COMPLETION CLAIMS WITHOUT FRESH VERIFICATION EVIDENCE.**

1. All writers, including the docs child, have finished. Run the declared build commands. A failed build or missing
   prerequisite stops shipping; never invent a substitute command.
2. Compare with the reviewed content. Behaviour, prompts, tests or build inputs changed: repeat 5–11.5, 12–14, 16.
3. The documentation audit matches the final content, or the user accepted that named risk. Never a third audit.
4. Freeze, then verify every test lane on this exact content. Reuse a result only when its inputs, command and environment
   are the same. A run of zero tests proves nothing. No test lanes: explicit approval of the untested scope.
5. New, changed or unwaived test failure: **STOP publication**, go back to Step 5. Any content change restarts this gate.

Report build, docs and test results with real counts, and every gate you edited (`kept`, `restored` or `open`, with the
reason). Do not defend them.

## Push (Step 17)

- Check the diff for credentials first. Never overwrite or bypass a pre-push hook.
- Open gate findings and a ready (non-draft) PR exists: ask, or stop when no human is present.
- Already pushed and up to date: skip. Else `git push -u origin <branch-name>`.
- Push fails: **STOP**, no publication claim. Non-fast-forward: merge as in Step 3, then repeat 5–16. Authentication, hook or
  network: repair the cause, then repeat Step 16.
- **Never force-push. Never rewrite history.**

## Finish line

The gate passed on the pushed content, the push succeeded (or was verified as already pushed), the PR/MR exists with the
documentation outcome, and you opened every section file that applied. If you worked from memory, read it and redo the step.

## Sections (same folder)

- `SKILL-control.md`: the invocation record, repair lists, attempt counts and the index of `sections/`. Read before the first
  repair or when resuming.
- `SKILL-prepare.md`: Steps 0–3 and pointers for 4–11. Read for conflicts, a new artifact or an Apple target.
- `SKILL-release.md`: Steps 11.5–15: binding reviews, version states and queue, TODOs, commits. Read before Step 12.
- `SKILL-verify.md`: Step 16 in full. Read before the gate.
- `SKILL-push.md`: Steps 17–21, the credential hook, lookups, failures, important rules. Read before pushing.
