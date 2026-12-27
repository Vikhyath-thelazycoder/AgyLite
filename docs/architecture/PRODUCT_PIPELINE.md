# Product pipeline

A user says what they want to build, once. Agylite asks what it must, writes the documents and the plan, and carries the
product through design, build, security, search and launch, one task at a time. The user answers, approves and says
"continue". Decision: D-066. How it was tested: `docs/audit/28_PRODUCT_PIPELINE_AUDIT.md`.

```
"Build a web app where …" ─► hook: agylite pipeline start ─► questions ─► scope approved ─► documents, phases, rules
                                                                                                   │
      ready to launch ◄─ … ◄─ look approved ◄─ one task ─► verify ─► review ─► VERIFIED ◄─ plan approved
```

A project without a pipeline behaves as before. A single request, a small change, a landing page or other static website,
or a one-off script does not start one automatically.

## Stages

`config/pipeline.yaml` lists 11 stages and the plan phases each one uses:

| # | Stage | Skipped for | Ends with the owner's approval |
|---|---|---|---|
| 1 | Brief | never | the scope |
| 2 | Documents and plan | never (a command-line tool gets a short set) | the plan |
| 3 | Design direction and sample screens | API, CLI | the look |
| 4 | Foundations | never | |
| 5 | Accounts and payments | products with neither | real payments only |
| 6 | Features | never | |
| 7 | Security and hardening | never | |
| 8 | Search and content | API, CLI, private apps | |
| 9 | Store release | everything but mobile apps | the submission |
| 10 | Launch | never | going live |
| 11 | After launch | never | |

The plan (`docs/IMPLEMENTATION_PLAN.md`) is the only list of tasks. The current stage is read from its statuses, so the
two cannot disagree. A stage without tasks is skipped. The `pipeline` entry in `.agylite/state.yaml` holds only the
pitch, the approvals and the current or last unattended run.

## Commands

| Command | What it does |
|---|---|
| `agylite pipeline start "<pitch>"` | Creates the project state, detects the product and prints the open questions |
| `agylite pipeline status` | The stages, their tasks and what comes next |
| `agylite pipeline approve <stage> --by "<who, when>"` | Records the owner's approval of the current stage (`brief`, `plan`, `design`, `accounts`, `store` or `launch`), for example `--by "Asha, 2027-01-04"`. Refused while a question or task of that stage is open, and during an unattended run |
| `agylite pipeline task [T-id]` | The work order for the next task, or for one named task |
| `agylite pipeline fix <T-id> "<what>"` | Records a fix round; the third one marks the task BLOCKED |
| `agylite pipeline auto [--tasks N] [--hours N]` | Starts an unattended run |
| `agylite pipeline stop [--reason "<why>"]` | Ends it and writes a handoff |

In a project with a pipeline, `agylite next` prints its next step: a question, an approval or a task. Other projects get
the same answer as before. `agylite plan set-status` refuses to
start a task while an earlier approval is missing.

## The prompt hook

`agylite/context/pipeline_hook.py` runs before the normal routing:

- **A new product in an empty folder:** the hook sends `agylite pipeline start` instead of a skill.
- **"Continue", "next step" and similar:** the next task, its acceptance criteria and its skill.
- **While the scope or the plan is open:** every message is about it, because nothing is built yet.
- **"Work on your own":** the instruction to start an unattended run.
- **Anything else,** such as a bug report: routed as in any other project.

## One task

A feature task goes to one fresh `implementer` subagent (`agents/implementer.md`) with the work order. The main session
then runs `agylite verify` itself and has the change reviewed once; tasks about sign-in, payments, permissions or
personal data go to the security reviewer, which also reads the whole product once in the hardening stage. Two fix rounds at most. The count is kept in the plan, so a new session cannot
reset it. Hosts without subagents do the same steps in the main session.

The owner hears about these subagents before approving the plan. A task that settles production rules cannot be closed
while one of its rules has no answer in `docs/PRODUCTION_READINESS.md`. Rules that can only be tested later are carried
forward and named, and going live is refused while a blocker is open.

## Unattended runs

On Claude Code a Stop hook (`agylite hook stop`) gives the session its next task. Other hosts follow the same loop from
the written instructions. The run ends, and a handoff says why, when

1. an approval or a question is reached;
2. a task is BLOCKED;
3. the limit is reached (5 tasks or 2 hours unless changed), or two turns pass without progress;
4. a password, key, account or payment is needed;
5. the next step would leave the computer: push, deploy, publish, send, buy, or delete data;
6. the owner writes a message in that session or runs `agylite pipeline stop`. An interrupt pauses the session; the
   owner's next message there closes the run.

On Claude Code the program checks 1 to 3 when a task is closed and at the end of each turn, so a long task can run past
the time limit. On other hosts it checks them only when a task is closed, and does not notice turns without progress.
The agent has to follow 4 and 5 itself. These are instructions and a hook, not a lock: **the host's permission prompts
remain the real barrier**, and an unattended run does not change them. In a git repository each finished task is one
commit on a local branch. Nothing is pushed.

The hook acts only for the session that started the run, so a second session in the same folder is not held open.
After a crash the run stays recorded: run `agylite pipeline stop` before approving a stage or starting another run.

## Code

| File | Job |
|---|---|
| `config/pipeline.yaml` | Stages, limits, first tasks |
| `agylite/project/pipeline.py` | Stage of a plan, approvals, next task, fix rounds, unattended run |
| `agylite/context/pipeline_hook.py` | What the prompt hook and the Stop hook say |
| `skills/agylite-engineering/references/pipeline.md` | The guide the agent reads |
| `tests/project/test_pipeline.py` | A test per product type, per stop condition and per hook case |
