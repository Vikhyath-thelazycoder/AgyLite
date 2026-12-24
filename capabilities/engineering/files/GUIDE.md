---
name: engineering-files
description: Build features that take in, import, convert or export files - uploads to storage, image processing, CSV and Excel import with a preview, PDF and spreadsheet export - safely, in the background, and without losing rows.
---

# Files: upload, import, convert, export

1. **Look at the project first.** Existing storage, upload helper, job queue, image or PDF library, size limits at the proxy and
   the host. Use them. Then ask what is missing: which file types, the largest real file, who may read the result, how long it
   is kept.
2. **Treat every file as hostile.** This holds for all the jobs below.
   - A short list of allowed types, checked by content (the first bytes, then a real decoder), not by name or by the type the
     browser sends. No SVG or HTML from users.
   - Limits on the server before any processing: bytes, pixels, pages, rows, length, and the unpacked size of archives and
     Office files, which are zip files. A tiny file can unpack to gigabytes.
   - Your own random storage name. The original name is only text to show, escaped. Never build a path from it.
   - Parsers and converters run with a time limit and a memory limit, away from the web process, without network access if you can.
     Turn off external entities in XML. Never pass a file name into a shell string.
   - Every read checks that this user may see this file.
3. **Uploads.**
   - Large files go straight from the browser to storage with a short signed link, made by the server after it checked the user,
     the type and the size. Small ones (a few megabytes) may pass through the server. Serverless hosts limit the body size: look
     it up.
   - The signed link points at a private holding area and fixes the size and type. A "done" call then checks the real object and
     starts processing. Only the processed copy is ever served.
   - Images: decode and encode again, turn them by their EXIF direction first, then drop the metadata, including the GPS position.
     Make the needed sizes once.
   - The bucket is private; links last about 15 minutes. Serve from another domain with a fixed type, `nosniff`, and
     `Content-Disposition: attachment` unless it must show in the page.
   - A key per upload, so a retry makes one file and one record. Clean up uploads that never finished.
   - Limit per account and per address. In the interface: progress, cancel, retry, and the reason for a refusal.
4. **Import (CSV, Excel).**
   - Use a real parser: quotes, line breaks inside cells, `;` as a separator, a byte-order mark and other encodings all occur.
   - Upload → match columns → **preview with errors by row and column** → confirm → import in a job. Nothing is written before
     the confirm.
   - Keep text as text: leading zeros, long numbers, phone numbers. Dates and decimal commas are ambiguous (`03/04/2026`): ask or
     show how they were read.
   - Decide with the user: all or nothing, or the good rows plus a file of the refused ones. Never drop a row silently.
   - A natural key decides between new and update, so the same file twice changes nothing. Read as a stream, write in batches.
5. **Export.**
   - Small: stream it in the request. Large: a job, then a link that expires. The same access filter as the screen it came from.
   - A cell that starts with `=`, `+`, `-`, `@`, a tab or a carriage return can run as a formula in Excel: put `'` in front of
     text from users. Real negative numbers stay numbers.
   - CSV for Excel is UTF-8 with a byte-order mark. Use real XLSX when types, several sheets or long numbers matter.
   - Dates with a time zone, money with its currency, a header row, and names that match the import.
6. **PDF.** From an HTML template with a headless browser when it must look like a page, with a PDF library when it is simple or
   the host cannot run a browser. Escape user text. Block the renderer from loading addresses from user content: it can reach your
   internal network. Embed fonts and test long names, several pages and non-Latin text.
7. **Slow work goes to a queue** (more than about two seconds, or any video). Show waiting, working, done or failed. The job can run
   twice without harm. Video belongs with a service or `ffmpeg` on a worker.
8. **Clean up.** Deleting the record deletes the file and all its sizes. Temporary files and old exports go by a storage rule.

## Report

- Types and limits allowed, and why.
- Where files are kept, who can read them, for how long.
- What the user must set up: the bucket, its CORS list, secrets by name, lifecycle rules.
- Real files you tested, and formats you did not.

## Before you finish

- Refused with a clear message: an HTML file renamed to `.jpg`, a file over the limit, an image with huge dimensions.
- Another signed-in user cannot open the file, and an old link stops working.
- A processed photo has no GPS data and stands the right way up.
- An import with a bad row, quotes, line breaks and leading zeros gives the expected rows; the same file again adds none.
- An export opened in a spreadsheet shows the right characters, and a cell holding `=1+1` stays text.
- The largest allowed file works without the server running out of memory.
