---
name: engineering-analytics
description: Add product analytics to an app - decide the questions, write a short event plan, send events once and without personal data, respect consent, build a funnel, and prove the numbers against the database.
---

# Product analytics

1. **Look at the project first.** An analytics tool already installed, a helper that sends events, a consent banner, how users
   are identified, and which events exist today. Extend that. Never add a second tool next to a working one.
2. **Start from decisions, not from clicks.** Ask what the user will decide with the numbers, for example "where do people drop
   out before their first invoice?". Write 3 to 5 questions. An event that answers none of them is not added.
3. **Write the event plan before the code**, in one file in the repository:

   | Event | Sent when | Sent from | Properties | Answers |
   |---|---|---|---|---|
   | `signup_completed` | the account row exists | server | `method` | How many finish sign-up? |
   | `invoice_created` | the first save succeeds | server | `is_first`, `plan` | Do they reach the first useful result? |

   - Names: `object_action`, past tense, lower case, one style. Never put a value in the name (`plan_pro_clicked`).
   - Five to fifteen events cover most products: sign-up, first useful result, the main action, payment, cancel.
   - Properties come from small fixed sets. State the type of each.
4. **Choose the side.** Anything about money, accounts or a completed action is sent by the server after the database commit:
   browsers block trackers, close early and can be faked. The browser sends page views and interface steps only.
5. **Choose the tool only if there is none.** Page counts alone: a cookie-free counter. Funnels and retention: a product
   analytics tool. Few events and one database: a table and a SQL query may be enough. Name the cost and the free limit from
   the provider's current page, and let the user pick.
6. **One helper, typed.** All code calls `track(event, properties)` in one module that knows the plan, so a misspelt event fails
   in the type check or a test. It must never break the app: no waiting for it in a request, a short timeout, errors caught and
   logged. Off in tests and local development.
7. **Privacy is part of the build.**
   - Nothing loads and nothing is sent before consent where the law asks for it, and Reject stops it without a reload.
     No consent mechanism yet: `agylite context engineering/privacy`.
   - No names, emails, phone numbers, free text, or full addresses with tokens in the query. Identify by the internal id.
   - Session replay masks all text and inputs. It is off unless the user asked for it.
   - Reset the identity at sign-out, or two people on one computer become one user.
   - Server events follow the same choice: pass the consent state along, do not route around it.
   - The tool is a new outside service: add it to the privacy policy and the services list.
8. **Send each event once.** A retried request, a webhook sent twice or a component that renders twice makes duplicates. Give
   server events a stable id built from the record (`signup_completed:<user id>`), and send from the place where the thing
   happens, not from a page that can be reloaded.
9. **Joining before and after sign-up.** Link the anonymous visitor to the account once, at sign-up, with the tool's own call.
   Check that one person's visit and sign-up appear as one user.
10. **Leave out the noise.** Test accounts, your own team, bots and preview deployments, by a property set in the helper.
11. **Build the funnel** for each question: ordered steps, a time window, counted per user and not per event. Write down what each
    step means, so a number can be repeated next month.

## Report

- The questions, the event plan, and where the plan is kept.
- Which events come from the server and which from the browser.
- What the user must do: create the account, set the key by name, build charts, update the policy.
- What was seen arriving in the tool, and what was only tested with a stand-in.

## Before you finish

- Doing the action once in the running app sends the event once, with the planned properties; a repeat of the request adds none.
- Before consent, and after Reject, the network shows no analytics request.
- No event holds personal data: read the real payloads, not the code.
- The count of one server event matches the rows in the database for the same period.
- With the analytics host blocked, the app still works.
