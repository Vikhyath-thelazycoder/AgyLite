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
