> **Agylite:** the status board and the GitHub page checks are optional: offer them once on a first release and create them only on a yes. Commit and push only when the user asks.

# Ship to the App Store and Google Play (core)

Take a working mobile build into the stores. Many users have never shipped before: use plain words, and never assume they
know what a provisioning profile, a version code or an app bundle is. The full text of each step is in the section files.

## Rules for every step

- **Store rules change. Never state one from memory.** Open the source link in the references, or the current official
  docs, before you say what a store requires or where something is in App Store Connect or Play Console. If it differs from
  the reference, follow the current docs and say so.
- **Ask before anything leaves the machine:** a build, metadata, screenshots, and above all submitting for review. Say what
  is sent and where, then wait. One yes covers one step.
- Never print signing keys, passwords or API keys. Do not query or change live services unless asked.
- Keep the answers (platforms, level, how builds are made, versions) in the Settings table of the project's rules file, or in
  a shipping notes file made from `templates/shipping.md`.

## 0. Where you stand

Work it out from the files, then ask only what is missing.

1. **Stack:** `references/stacks.md`. A web app needs a native wrapper first, and Apple rejects one that adds nothing over the
   website.
2. **Platforms and level:** iOS, Android or both; Quick ship, Standard or Full (`references/levels.md`). Web only: stop, a
   deploy is the release.
3. **First release or update? Settle this before planning, and say which in the first line of your reply.**
   - **First release:** a project. Ask about the Apple and Google developer accounts now: the closed-testing rule for new
     personal Google accounts can take weeks (`references/facts.md`, `references/play-closed-test.md`). Public pages must
     exist at their final address before the build: privacy policy (also linked in the app), a support page (Apple), an
     account deletion page (Google, if there are accounts). Apple also wants account deletion inside the app.
   - **Update:** a small job. Skip accounts and pages unless one is broken. The plan is three lines: what is in it, what
     blocks it, what to test. No board unless asked.

"Check the app without releasing it" means steps 0 and 1, then stop: nothing bumped, built or uploaded. A clean sweep is
not an approval.

## 1. Rejection sweep

Check the app itself, not its docs: the bundled text for other platforms' names, the release manifest's permissions, icon and
splash, account deletion, buying without signing in, placeholder text, dead buttons on the first screens.

- Walk every trap that applies in `references/traps.md`, then the rulebooks section by section (`references/rulebooks.md`),
  and the app's own past rejections (`references/rejection-log.md`). Check listing rules against the live listing.
- **On an update,** check in full only what changed since the build that last shipped; that can block. Everything older has
  passed review: one line at the end, offered for the backlog, never a new alarm.
- Something a store may have granted an exception for is a question, not a blocker.
- **Lead with the answer:** how many things block the release, "none" if none. Then each blocker with file, line, rule and
  source. Fix code blockers one at a time, with a yes for each.

## 2. Version, build, test

- Raise the user-facing version and the build number. Google refuses a `versionCode` it has seen. If a value is set in two
  places, check they agree. Commit the bump on its own.
- Run the stack's free local checks before a cloud build. Android needs a signed `.aab`; help back up the upload key. Check
  the current minimum Xcode, SDK and target API level in `references/facts.md`.
- Test the **release** build on a real device: cold start, the main task end to end, sign-in, the paywall and a sandbox
  purchase (`references/payments.md`). Play Billing needs a build on a Play testing track. Confirm a test crash arrives.

## 3. Listing

Draft it from `templates/store-listing.md` and show it before uploading. Describe only what the app does today. Privacy
answers: list every SDK and network call that sends data, map each to the store's data types, and mark each as found in code
or a guess. They are a legal statement, so the user confirms them. If there is a sign-in, give the reviewer a demo account.

## 4. Upload, submit, and a rejection

Use the stack's command-line tool, and ask before each upload. Only the user can pay for accounts, accept agreements, fill tax
and banking forms and create API keys: give steps from docs fetched now, then wait. Submit only when the user says so.

After a rejection: read the guideline named, fix only that, draft a short polite reply, raise the build number, resubmit with
a yes. Log it in the user's rejection log with their agreement.

## Finish line

- The reply says first release or update, and how many things block it.
- Every store rule you stated has a source opened in this session.
- The release build was tested on a device, or the reply says it was not.
- Nothing was uploaded or submitted without its own yes, and the reply lists what only the user can do next.

## Sections (same folder)

- `SKILL-start.md`: the rules, where answers are kept, the status board, scope. Read when the user wants the board.
- `SKILL-plan.md`: step 0 in full, web pages and domains, first release against update. Read for a first release.
- `SKILL-sweep.md`: the whole rejection sweep. Read before a sweep.
- `SKILL-build.md`: version bump, build, testing the release build. Read before you build.
- `SKILL-listing.md`: listing text, screenshots, privacy answers, review notes. Read before drafting it.
- `SKILL-submit.md`: upload, submit, rejection, after release. Read before the first upload.
