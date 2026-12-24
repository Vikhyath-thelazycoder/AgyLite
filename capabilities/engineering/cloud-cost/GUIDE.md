---
name: engineering-cloud-cost
description: Lower a cloud bill or keep a new app from causing a large one - read the real bill, find the biggest causes, fix the cheapest wins first, and add caps, alerts and a switch that stops spending.
---

# Cloud cost

Two jobs share this page: **the bill is too high** (steps 1 to 5) and **keep it from running away** (steps 6 to 8). Never delete,
resize, stop or buy anything without a yes for that item, and never print billing details or keys.

1. **Look at the project first.** List every provider in the code, the config, the README and the docs (host, database, storage,
   email, AI, logs, error tracking, uptime checks), the plan for each, environments, and how much traffic there is.
2. **Get the real numbers.** Ask for the last bill or the cost page by service and by day, for two or three months; read it with a
   read-only account if there is one. Without a bill, say plainly that you are estimating, from usage times the provider's price
   page opened today. **Prices change: never quote one from memory.**
3. **Find the few lines that matter.** Sort by cost. Usually three lines make most of the bill. For each: what drives it (hours,
   gigabytes, requests, tokens), since when, and which code or setting causes it. A jump on one day points at a deploy, a loop
   or an attack: look there first.
4. **Usual causes, cheapest fix first:**

   | Cause | Look for | Fix |
   |---|---|---|
   | Things nobody uses | Old previews, stopped machines with disks, unattached volumes and addresses, old snapshots, test databases | List them with the owner, remove after a yes |
   | Always on, rarely used | Staging at night, a large database at 5% | Smaller size, schedule, scale to zero |
   | Logs and metrics | Debug level in production, whole bodies, labels with user ids, endless retention | Level, sampling, shorter retention |
   | Data leaving the cloud | Large images, no CDN, services talking across regions, public address inside one network | Compress, cache, same region, private endpoint |
   | Database | Missing index, a query per row, polling | Fix the query before buying a bigger one |
   | Functions | Long waits on other services, too much memory, retry loops | Shorter timeout, a queue, a retry limit |
   | AI calls | A large model for a small job, the same prompt again, long context, no output limit | Smaller model, cache, shorter context, a cap |
   | Storage | Unfinished multipart uploads, every old version kept | Lifecycle rules |

   Commitments and yearly plans come last, after the size is right, because they fix today's waste in place.
5. **Change one thing at a time.** Write the expected saving per month, how it was calculated, the risk, and how to undo it. Check
   speed and errors afterwards. A saving that costs a day of work and 3 a month is not worth it: say so. Do not remove backups,
   the second database copy, security logs or monitoring to save money without naming what is lost.
6. **Know which limits really stop spending.** For every usage-billed provider record whether its limit stops the service or only
   sends an email; many budgets only send an email, hours late. Read that in its current documentation.
7. **Add your own brake where the provider has none:**
   - A counter for the expensive action, per account and in total per day, checked on the server before the call.
   - Above the total: the feature turns off with a clear message, and someone is told. It must fail closed: if the counter
     cannot be read, the paid call is not made.
   - Upper bounds on autoscaling, queue workers, retries, upload size and AI output.
   - Rate limits per account and per address on anything that costs money, including sign-up emails and text messages.
   - No fast polling: slow down over time and stop when the tab is hidden.
8. **Alerts** at 50, 80 and 100% of the monthly budget and near each free limit, to a place someone reads. Add a daily check for an
   unusual jump. Tag resources by project and environment so the next bill explains itself.

## Report

- A table: cause, cost now, change, saving a month, risk, status (done, or waits for a yes).
- Which numbers come from a bill and which are estimates, with the date of each price page.
- A second table with one row for every provider on the list from step 1, also the small and free ones: provider, its limit, and
  one of `stops spending`, `only warns` or `not checked`. An alert or a budget email never counts as a cap.
- What the user must click in a provider's console.

## Before you finish

- Each change shows a lower usage number, or the reply says when the next bill will show it.
- A test drives the brake over its limit: the next paid call is refused and the alert goes out.
- The app's tests pass, and nothing slower or less safe was introduced without being named.
- Nothing was deleted, resized or bought without its own yes.
