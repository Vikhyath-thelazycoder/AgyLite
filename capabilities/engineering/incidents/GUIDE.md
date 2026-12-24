---
name: engineering-incidents
description: Prepare for and learn from outages - runbooks written from the real system, severity levels, who is called, message templates, a drill, and a blameless review after an incident.
---

# Incidents: runbooks, on-call and reviews

Pick the job: **something is down right now** (step 1), **write a runbook** (steps 2 to 5), **set up on-call** (step 6), or **review an
incident** (step 7).

1. **Down right now.** Restore service first, find the cause later.
   - Say what users see, since when, and how many. Note the time of every action.
   - What changed last? A deploy, a setting, a migration, a certificate, a provider: check its status page. If a deploy came just
     before, propose rolling it back.
   - Prefer the step that can be undone: roll back, turn the feature off, add capacity, switch to read-only. Ask before each
     action on production, one at a time, and look at the result before the next.
   - Keep the evidence: save logs and the failing state before a restart wipes them. For a break-in: turn off the affected part,
     rotate keys, end sessions, keep the logs, and tell the user that legal deadlines for reporting may already be running.
   - Service is back when a real user action works, not when the dashboard is green. Then debug the cause.
2. **Look at the project first.** The host, database, queues, scheduled jobs, outside providers, alerts, dashboards, kill switches,
   backups, and the deploy and rollback commands. A runbook made of general advice is useless at 3 a.m.
3. **Choose which to write.** One for each alert that pages someone, then the likely and expensive failures: site down, database
   full or slow, bad deploy, a provider down (payments, email, AI), queue stuck, certificate or domain expired, leaked key,
   data deleted by mistake. Start with three good ones, not twenty thin ones.
4. **One page each, in this order,** in `docs/runbooks/` or where the project keeps them:

   ```markdown
   # Payments failing
   Alert: payment_error_rate above 5% for 5 minutes · Severity: 1 · Owner: … · Last tried: 2026-…
   ## What users see
   ## Check first (2 minutes)
   1. command or link → what a good answer looks like → what a bad one means
   ## Stop the damage
   1. exact command · who may run it · how to undo it
   ## Find the cause
   ## Check that it is over
   ## Who to call, and when
   ```

   - Exact commands and links that you ran or opened, with the expected output. Mark the ones you could not run: `NOT TRIED`.
   - Written for someone tired who did not build the system. One action per line. A decision is "if you see X, do Y".
   - Commands that destroy data carry a warning and need a second person. Names of secrets and where they live, never values.
   - Reachable when the system is down: not only on the server it describes.
5. **Try it.** Break staging on purpose and follow the page word for word, or have someone else follow it. Fix every place where
   you had to know something the page does not say. Write the date.
6. **On-call, as small as the team.** Never invent names, numbers or hours: ask.

   | Level | Means | Answer |
   |---|---|---|
   | 1 | Many users cannot use the main thing, money or data at risk | Now, day or night |
   | 2 | Part of it broken, or there is a way around | The same working day |
   | 3 | Small, few users | Planned work |

   Add who is called first and second, how long before the next one is called, who speaks to customers, and access that was tested.
   For one person: the phone alert, the three runbooks, and what happens when they are asleep or away. Prepare two messages:
   "we know, this is affected, next update at …" and "it is fixed, this happened". No cause until it is known, no blame.
7. **Review after a level 1 or 2 incident,** within a few days, from logs, deploy history and chat, not from memory:
   - Summary in three sentences, impact in numbers (users, minutes, money), timeline with times and time zone.
   - Causes: ask why until you reach something that can be changed in the system. "Someone made a mistake" is not a cause; ask why
     the system let it through. There is usually more than one.
   - What went well, what was luck, how it was noticed, and how it could have been noticed sooner.
   - Three to five actions, each with an owner, a date and a way to see it is done. At least one makes this failure impossible
     or caught earlier, not "be more careful".
   - Roles instead of names. Mark guesses as guesses.

## Report

- What was written, where it is, and which commands were really run.
- What is missing: alerts, access, a rollback that was never tried, a backup that was never restored.
- Names, numbers and hours the user must fill in.

## Before you finish

- Every command, link, alert and service named in a runbook exists in this project.
- At least one runbook was followed from start to end on staging or locally, or the reply says none was.
- Each alert that pages someone links to its page.
- No secret, private phone number or customer's data is in the files.
