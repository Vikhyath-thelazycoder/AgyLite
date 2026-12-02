---
name: testing-browser-qa
description: QA a site with gstack's /qa skill and browse daemon (installed whole inside Agylite by agylite runtime install gstack); report every defect with evidence, fix, re-verify.
---

<!-- Agylite-authored. gstack /qa runs from its own setup, as gstack ships it, inside Agylite's home. -->

# Browser QA (gstack /qa)

1. Check the install: `agylite runtime status` (row `gstack`). Missing: `agylite runtime install gstack` (needs Bun;
   telemetry is set to off, optional global hooks are skipped — owner decision 2026-10-22).
2. Run gstack's **/qa** skill on the target URL, exactly as it instructs: read `qa/SKILL.md` in the `skills` folder
   that `agylite runtime status` prints for gstack (inside Agylite's home, not `~/.claude/skills`); gstack rendered
   it for that install, so its paths already point there. Its browse daemon runs only while the QA task uses it; gstack's
   `browse` stop command ends it at the end of the task.
3. gstack drives Aside (the owner's real browser) only when Aside is installed; otherwise its own headless browser.
   No other logged-in session is used.
4. Done means: every defect gstack found is fixed and re-verified, `agylite verify` (tests) passes, and
   `agylite verify --browser --url <url>` passes (screenshots at 1440/768/390, console, network, overflow, flows).

## Report

For each defect: the steps to reproduce it, what happened and what should have happened, the evidence (the
screenshot path or the console or network line), the fix (`file:line`), and the result of the re-check. Then:
defects found but not fixed, with the reason; pages and flows that were not covered; the evidence file of
`agylite verify`.

## Before you finish

- Every defect has steps that someone else can follow to see it.
- Every fix was re-checked in the browser after the change, not assumed.
- "No defects found" names the pages and flows that were explored.
- A defect you could not fix is listed, not dropped.
- The browse daemon is stopped.
