---
name: engineering-privacy
description: Build the privacy parts of an app - find what personal data it holds, write the privacy, terms and cookie pages from the code, a consent banner that really blocks trackers, account deletion, data export and retention jobs.
---

# Privacy pages and features

Not legal advice. You can make the pages true and the features work; a lawyer confirms the text. Say this in your report, not
in every paragraph of the page.

1. **Look at the project first.** Which of these exist: policy and terms pages, a banner, account deletion, export. Which
   countries the users are in, whether children may use it, and who runs it (name, address, contact). Ask for what you cannot
   find. **Never invent a company name, address, officer, retention period or certificate:** leave `[TO FILL: …]` and list it.
2. **Make the data map from the code.** Everything else is written from it.
   - Personal data in the database models, forms, logs, file storage, cookies and browser storage.
   - Every outside service that receives some of it: read the dependencies, the environment variable names, script tags and
     outgoing requests. Payment, email, analytics, error tracking, AI providers, hosting, fonts and embedded videos all count.
   - Then read the README, the docs and the deploy files. A service named there but not found in the code still goes in the map
     and in the policy, marked `[TO FILL: confirm that <service> is used]`. Leaving it out would make the policy untrue.

   | Data | Where | Why | Goes to | Kept for |
   |---|---|---|---|---|

   Data that is collected and never used: propose deleting the field.
3. **Privacy policy, from the map.** Who runs the service and how to reach them; what is collected and why; the legal basis where
   the law asks for one; each outside service, what it gets and where; how long data is kept; the user's rights and how to use
   them; children; cookies; the date and how changes are announced. Plain words, short sections. Promise only what the code
   does: "we delete your data in 30 days" needs a job that does it.
4. **Terms**, when there are accounts or payments: minimum age, acceptable use, who owns content, payment, renewal, cancellation
   and refunds, liability, governing law, contact. The commercial choices are the user's: ask, do not decide them.
5. **Check the law for the actual markets.** Rules differ and change: read the current official text or say that you did not. The
   production pages hold a dated summary: `agylite production rules --module PRIV` (also `PRIV-EU`, `PRIV-IN`, `PRIV-US`, `KIDS`).
6. **Consent banner**, only when something needs consent. No trackers and only necessary cookies: no banner, and say so.
   - Nothing optional loads before Accept: no script tag, no preload, no pixel. Hiding the banner is not consent.
   - Reject is as visible and as few clicks as Accept, on the first layer. No boxes ticked in advance.
   - Store the choice, its date and the policy version. Ask again when the purposes change.
   - A "Cookie settings" link on every page. Withdrawing stops collection at once, without a reload, and removes the cookies.
   - If storage is blocked or fails, treat it as Reject.
   - It works by keyboard and screen reader, and does not cover the page's own buttons on a phone.
7. **Delete account.**
   - In the settings, for a user who signed in recently, with a clear list of what will go. Then a stated waiting period during
     which it can be undone, then final deletion by a job.
   - The job removes rows, files, search entries and vectors, cancels subscriptions and scheduled work, ends sessions, revokes
     connected accounts, and asks outside services to delete. It can stop halfway and be run again.
   - Keep what the law requires (invoices) without the rest, and say so on the page. Records shared with other people lose the
     name, not the content they need.
   - Write a minimal deletion record outside the backups and apply it again after a restore.
8. **Export.** A job collects every personal field and file of that user in a common format (JSON or CSV), and sends a link that
   expires and works only for them, signed in. It must hold no other person's data.
9. **Retention.** One period for each kind of data, chosen by the user, and a scheduled job per row that deletes and logs its
   count. Logs and uploads count too.
10. **Marketing email** has its own unticked box and its own stored consent, apart from the terms.

## Report

- The data map, and where it is kept.
- Every `[TO FILL]` and every decision only the user can make.
- What needs a lawyer, for which countries, and which official texts you read, with dates.
- Data processing agreements to accept, one line per provider.

## Before you finish

- Every service in the code, the README, the docs and the deploy files is in the policy; the ones not found in code are marked.
- A fresh browser shows no optional request or cookie before Accept, after Reject, and after withdrawing.
- A test creates a full account, deletes it, and finds no personal data left except what the page says is kept.
- The export of a test account holds every personal field, and another user cannot open the link.
- The pages are linked from the footer, the sign-up form and, for a mobile app, inside the app.
