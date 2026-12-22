# Security Audit (core)

Find vulnerabilities that violate a real trust boundary, then give the owner source evidence, a safe reproduction, a
priority and the smallest effective fix. Defensive and source-first. A candidate without a concrete affected principal,
resource or security outcome is not a confirmed finding. The full text is in the section files at the end.

## Choose the mode

- **Guidance mode (default):** security questions, focused reviews, triage, one finding. This core is enough. Do not run
  the six phases, create an output directory or write audit files.
- **Full audit mode:** only when the user asks to audit or pen-test a codebase, asks for a full, comprehensive or
  end-to-end review, or asks for report files. Before anything else read `SKILL-execution-safety.md`,
  `SKILL-audit-setup.md`, `SKILL-audit-planning.md` and `SKILL-principles.md` whole, then follow the six phases below.
- If it could be either, ask one question before creating files.

## Safety rules (both modes, no exceptions)

- Source inspection is read-only. The audit describes fixes; it does not modify target source.
- Run target-controlled code (builds, tests, processes, browsers, emulators, fuzzers, fixtures) only inside an OS-enforced
  sandbox with **all** of these: no external network (isolated loopback only); an empty environment filled from an
  explicit allowlist of safe values, with scratch-local `HOME`, temp and caches; a read-only target and toolchain,
  writing only inside its assigned `scratch/`; explicit low CPU, memory, process, file-size, disk and time limits.
- If any control cannot be enforced, do not execute target code: report the missing capability as a needs-validation
  blocker and give a safe validation plan.
- Do not install dependencies or let builds fetch them. Never expose the host home directory, credentials, sockets,
  shared services, retained output or another agent's directory to target code.
- Use dummy principals, fixtures and secrets. Never probe deployed endpoints, external services, shared infrastructure,
  production identities, other users' data or live control planes. Do not test availability on a live or shared process,
  publish artifacts, alter releases or spend paid API quota.
- Stop at the minimum local effect that proves the defect. No persistence, post-fault or concealment material.
- For a reproduced check record the command, exact input, sandbox limits and only allowlisted non-secret values. Never
  capture the ambient environment, credentials, authentication state or unrelated host paths.

## How to judge a candidate

1. **Boundary and result.** Name the lower-trust principal, the accepted input or action, the intended control, the
   crossed boundary, the affected principal or resource, and the concrete result. A missing best practice, guessed
   deployment behaviour, a generic parser crash or self-impact is not a finding.
2. **Evidence.** Static analysis gives the source path. A small sandboxed test (function harness, existing unit test,
   parser fixture, dummy-tenant test) settles behaviour.
3. **Visibility.** Proxy, provider, browser, identity and deployment controls are real. When one is required and absent
   from the repository, assume neither presence nor absence: mark `needs_validation` with the exact missing fact and a
   safe plan for the owner.
4. **States.** `confirmed`, `needs_validation` (a source-grounded hypothesis that is blocked) or `rejected`. Only
   `confirmed` gets a severity, and severity never exceeds the demonstrated impact.
5. **Fix.** Name the invariant the code must enforce and the narrowest change at the last trusted decision point, with a
   regression test.

**Severity**
- **critical:** an unauthenticated actor gains code execution, full data-store access or takeover of arbitrary accounts.
- **high:** an explicit control is fully defeated with real consequences: authentication bypass, cross-tenant read or
  write, stored script affecting other users, authenticated code execution, unauthenticated remote stop of a shared
  service.
- **medium:** a real violation with limited blast radius, uncommon preconditions or a narrow resource set.
- **low:** disclosure of non-secret internals, or sustained effort for minimal gain.
- **informational:** confirmed, minimal impact. If you cannot state the concrete damage, the severity is lower than it
  feels.

## What to check

Read `ATTACK-CLASSES.md` for the ordinary attack classes, then only the companions the code calls for:
`WEB-PROTOCOL-AND-AUTH.md`, `CLIENT-SIDE.md`, `DATA-ISOLATION-AND-LIFECYCLE.md`, `PROTOCOLS-RPC-AND-MESSAGING.md`,
`CLOUD-AND-DEPLOYMENT.md`, `SUPPLY-CHAIN-AND-RELEASE.md`, `AI-AND-LLM.md`, `RESOURCE-EXHAUSTION-AND-AVAILABILITY.md`,
`MEMORY-SAFETY-AND-BINARY.md`, `DESKTOP-MOBILE-AND-LOCAL-IPC.md`.

## Full audit: six phases in order

1. Reconnaissance and the coverage ledger (`RECONNAISSANCE.md`).
2. Coverage-led hunting waves (`HUNTING.md`, `ATTACK-CLASSES.md`, companions).
3. Candidate validation by a fresh verifier (`VALIDATION-AND-REPORTING.md`).
4. `findings.json`, checked with `report-schema.json`, `validate-findings.cjs` and `validate-coverage-ledger.cjs`.
5. Independent verification of the final records by fresh agents.
6. `REPORT.md`, `FINDINGS-DETAIL.md` and `NEEDS-VALIDATION.md`, with no live-probe instructions.

End only when all phase 6 files are written and both validators pass, or `run_status: "incomplete"` is recorded with its
exact reason and disclosed in the report. A `quick` or scoped run says it is partial coverage.

## Finish line for a focused review

Every finding has file and line, the six facts of rule 1, its state, a severity only when confirmed, and the smallest fix
with a regression test. Findings are the confirmed ones only. Everything unconfirmed goes in its own list after them,
"Needs validation", without a severity: the concern, the missing fact and a safe way to check it. Say what you did not
check. Never report a checklist deviation as a vulnerability.

## Sections (same folder)

- `SKILL-execution-safety.md`: modes, agent roles and the execution safety rules in full. Read before running any target
  code.
- `SKILL-audit-setup.md`: output directory, write isolation, promoting evidence, run metadata. Full audits.
- `SKILL-audit-planning.md`: coverage, prior runs, `quick`/`standard`/`deep` profiles, scope, agent budget. Full audits.
- `SKILL-principles.md`: the principles, severity anchors, workflow and anti-patterns in full. Read when a severity or
  state is in doubt.
