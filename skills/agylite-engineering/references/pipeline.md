# Building a whole product: the pipeline

For a new product, from one sentence to "ready to launch". One command says what comes next at every point:
`agylite pipeline status` for the overview, `agylite pipeline task` for the next task. The plan is the only list of
tasks, and the current stage is read from its statuses.

## The way through

1. `agylite pipeline start "<what the owner said>"`. Ask the questions it prints, in one message, and wait.
2. Record the answers with the command printed next to each question. Fill in `docs/PRD.md`, show the scope in a few
   lines and ask for approval.
3. On approval: `agylite pipeline approve brief --by "<who, when>"`. It writes the documents, the phases and the
   production rules.
4. Turn each feature of the first release into one task with acceptance criteria, small enough for one session. Show
   the list and ask for approval of the plan.
5. Work through the tasks, one at a time, with the loop below. A stage that ends with an approval stops there.

Never approve for the owner. An approval is something they wrote in this conversation; "continue" while a stage waits
is a reason to show the result and ask, not an approval of something they have not seen.

## The loop for one task

1. `agylite plan set-status <T-id> IN_PROGRESS`.
2. In the Accounts and Features stages, one fresh `implementer` subagent does the work order. Never two at a time. A
   host without subagents, and every other stage, does the work order in this session.
3. Run `agylite verify --task <T-id>` yourself; the subagent's own result is not evidence. Add `--browser` when a
   screen changed.
4. One review of the diff against the acceptance criteria. Sign-in, payment, permission and personal-data tasks go to
   the `security-reviewer` agent; the others you review yourself. In the hardening stage that agent reads all of the
   product's code once.
5. Something has to change: `agylite pipeline fix <T-id> "<what>"`, then send it back. After two rounds the command
   marks the task BLOCKED. Stop and tell the owner what was tried and what you saw. The count is in the plan, so a new
   session does not start it again.
6. Good: `READY_FOR_VERIFICATION`, then `VERIFIED --evidence <evidence file>`. The command prints the next task.

A bug report or another request in the middle is handled like any other request; "continue" returns to the pipeline.

## Unattended

`agylite pipeline auto [--tasks N] [--hours N]` when the owner asks for it: up to 5 tasks or 2 hours, on a local branch,
one commit per finished task, never a push. On Claude Code a Stop hook hands over the next task. On other hosts, run
`agylite pipeline task` after each task and go on.

The run ends by itself at an approval, an open question, a BLOCKED task, a limit, or two turns without progress. End
it yourself with `agylite pipeline stop --reason "<why>"` when

- a password, key, account or payment is needed, or
- the next step would leave the computer: push, deploy, publish, send, buy, or delete data.

These are instructions and a hook, not a lock: the permission prompts of the host stay the real barrier.
