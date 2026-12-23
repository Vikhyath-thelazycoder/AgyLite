---
name: engineering-offline
description: Make an app open and keep working without a connection (PWA or mobile) - cache the app, store data on the device, queue changes, sync without duplicates, settle conflicts, and clear everything at sign-out.
---

# Working offline

1. **Look at the project first.** Web or mobile, an existing service worker, local database or sync library, and which
   data the server owns. Then settle what "offline" must mean here:

   | Level | The user can |
   |---|---|
   | 1. Opens | Start the app and see a clear offline state |
   | 2. Reads | See what they loaded before, with its age |
   | 3. Writes | Make changes that are sent later |

   Build the lowest level that does the job. Level 3 costs far more than the other two. Payments, bookings and anything with
   limited stock should stay online only; say so in the interface.
2. **Web: make it open.** A service worker needs HTTPS (or `localhost`). Use the framework's PWA plugin or Workbox rather
   than your own cache code.
   - Save the app's own files at install, by their hashed names, together with one page to serve when a navigation fails.
   - Serve hashed files from the cache first. For pages, try the network with a time limit of about 3 seconds, then the
     cache: a slow connection is more common than none, and it hangs without a limit.
   - Never cache sign-in answers, other users' data or anything that is not a GET. Cache API answers only from a list you
     wrote, separately for each user.
   - Serve the service worker file itself with `Cache-Control: no-cache`, or a bad version can stay for a long time.
3. **Updates.** A new service worker waits until every tab is closed. Show "New version, reload" and switch on the user's
   click. Switching by itself can mix old pages with new files. Delete old caches when the new version starts. Have a way
   to turn the worker off: a version that unregisters itself.
4. **Store data on the device.** IndexedDB on the web, SQLite or the platform's database on mobile; not `localStorage`. Read
   the screen from the local copy, then refresh it. Give the local data a version and test the upgrade from the last
   released one. Ask for `navigator.storage.persist()`, and handle a full disk.
5. **Queue the changes.** Save the change and its queue entry in one transaction, then show it as "waiting to send".
   - Create record ids on the device (a UUID), so later edits can point at a record the server has not seen.
   - Send a unique key with each change and let the server ignore a repeat. A lost answer means it will be sent twice.
   - Send in order per record. Retry with growing waits. A rejected change (400, 403, 409) leaves the queue and is shown to
     the user; it must not block the rest or disappear.
6. **Sync when you can.** At start, when the app returns to the front, after a change, and on the `online` event. Background
   Sync does not exist in every browser (not in Safari), so never depend on it. `navigator.onLine` only says a network is
   connected; the test is whether the request works. Fetch only what changed since the last sync, including deletions.
7. **Decide conflicts per kind of data.** Send the version the edit was based on; the server refuses an outdated one. Then:
   last change wins for simple settings, merge by field for forms, ask the user for text two people edited. Use the
   server's clock. Shared live documents need a CRDT library; do not write one.
8. **Sign-out and expiry.** Clear the local database, caches and queue; warn first when changes are unsent. When the session
   ends while offline, keep the queue, ask for sign-in, and send only if it is the same user. Assume a lost phone: store
   little, and nothing secret.
9. **iPhone and iPad.** Safari may delete a site's stored data after 7 days without use; adding it to the Home Screen
   avoids that. There is no install prompt, so explain the steps. Use `viewport-fit=cover` with `env(safe-area-inset-*)`.
10. **Tell the user the state:** offline, waiting changes, last updated, failed. Use words as well as colour.

## Report

- The level built, and what stays online only.
- What is stored on the device, for how long, and when it is cleared.
- The conflict rule for each kind of data.
- Browsers and devices tested, and those not tested.

## Before you finish

- With the network off the app opens from a cold start and shows the promised data.
- A change made offline arrives exactly once, also when the first answer was lost.
- Two devices edit the same record offline and the outcome is the one you chose.
- A new version reaches a user who had the old one open, and signing out leaves no data behind.
