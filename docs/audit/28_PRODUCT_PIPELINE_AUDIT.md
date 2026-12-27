# 28 — Product pipeline (S7-0 to S7-7)

Date: 2026-12-27 · Decision: D-066 · Design and steps: `docs/plan/IMPLEMENTATION_PLAN.md`, section "Step 7 — product
pipeline (S7)" · How it works: `docs/architecture/PRODUCT_PIPELINE.md`.

All sessions ran on Sonnet 5.5 in scratch folders, with a copy of the checkout as the plugin, no web access and no push.
Costs are the ones the sessions report. A resumed session reports the total of its whole conversation.

## 1. Before: what 2.6.0 did (S7-0)

Two products, one sentence each, then "ok, continue with the next step". The transcript lines are in brackets.

| Gap in the plan | Result | Seen in |
|---|---|---|
| A new product only gets skills, no start | **Confirmed.** Both sessions loaded one skill and wrote code at once, with no question, plan or document | web1 [7, 35], cli1 [7, 23] |
| No `agylite` command is used | **Confirmed** for the first prompt in both | web1, cli1: no such call |
| "Continue" sends nothing | **Confirmed.** One agent invented the next step (an email button, without a test); the other said there was no larger plan | web2 [10, 18], cli2 [7, 21] |
| The web screens are not opened in a browser | **New.** The session said so itself | web1 [60], web2 [18] |
| A subagent's report is routed as a request | **Struck out.** It arrives inside `<task-notification>`, which the hook has ignored since 2.5.0 | separate test |

The other rows of the plan's table (phase order, no feature tasks, no search phase, a product that is not stored) were
checked without a model on 2026-12-25 and were still true.

**Stop hook limits.** A hook that always blocks was let go after 8 forced continuations. `background_tasks` lists a running
subagent. Not tested: that the count starts again after a tool call (this comes from the documentation only).

## 2. What the test builds found, and the fixes

| Found | Fix |
|---|---|
| The CLI session skipped the pipeline because the tool looked small | It may be skipped only when the owner's own words ask for a quick prototype, a one-off script or no questions |
| Told "work on your own" with the plan approval, the web session wrote the whole app at once and never started a run. It could not close tasks without the approval of the look, but the code was there | The hook answers such a message with `agylite pipeline auto`; the work order says that code for later tasks waits |
| After a task closed, the output named only the next task, so a session that went straight on skipped the subagent and the review | The full step is printed: who does it, the check, the review, the fix limit |
| A request for one 3D page was sent to the pipeline (found by the test suite) | Pages and static sites keep the design skill, as before |
| Told to use the implementer and the security reviewer, the web session did the work and the review itself "to keep cost down" | The plan approval now says that subagents build and review, and the work order says that the owner asked for them |
| It closed the sign-in rules task with about 15 rules still in progress and did not say so | `agylite plan set-status` refuses to close a rules task while a rule has no answer, and names the rules carried forward |
| The invoice tasks and the public page got no independent security review, because their titles do not mention security | The security reviewer reads all of the product's code once in the hardening stage |

## 3. Results (2026-12-27)

Both products were built from one sentence on `claude-sonnet-5-5` in scratch folders. The tester played the owner.

| | Command-line tool | Web app with sign-in and invoices |
|---|---|---|
| Mode | attended | unattended after the plan was approved |
| Owner messages | 8 | 9 |
| Tasks finished, each with recorded evidence | 9 of 9 | 15 of 15 |
| Recorded fix rounds | 0 | 0 |
| Tests in the product | 6 pass | 79 pass |
| Session time | about 4 minutes | about 20 minutes, without the turn that was stopped |
| Cost | $0.96 | $4.91 |
| End state | `ready_to_launch: true` | `ready_to_launch: true`, two accepted risks |

All test sessions together, with the first look at 2.6.0 and the two abandoned tries, cost about $9 of the $20 limit.

**Checked by hand on the web app, from a fresh clone:** its 79 tests; the whole flow in a real browser; a wrong password is
refused; one user cannot see, delete or mark another user's invoice; a request from another site is refused; a script in a
client name is shown as text; a negative rate is refused; the public link does not show the owner's email. The
command-line tool gave the right answer on three identical files.

**What the subagents did:** implementers built the feature tasks of the web app. The security reviews led to three fixes:
strict request length, refusal of foreign host names, and the owner's email taken off the public page.

**What this does not show**

- The web build was not free of help. The tester stopped one turn to fix Agylite, and two of the nine messages also asked
  for a security review. The changes in section 2 are meant to make that unnecessary. The last one, the review of the whole
  product in the hardening stage, has a unit test but has not run in a session.
- The command-line tool was built before the subagent step was fixed, so its feature was written without an implementer.
- No fix round was recorded, although review findings were fixed. The two-round limit is proven by tests only.
- Two small products, one model, one host. Cursor, Codex and Antigravity were not measured.
- The web app runs on one computer. Hosting, real payments and a store release were not tried.

## 4. Install and upgrade

In scratch homes, from commit c20dd4d: a fresh install and an upgrade from 2.6.0 both succeed. `agylite doctor` gives 63
passed, 0 failed and 5 warnings in both. The new-product message, `pipeline start` and the Stop hook work in both.
