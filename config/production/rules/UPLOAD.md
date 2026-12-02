<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# UPLOAD — Uploads and file links

Applies — not applicable: static-site, cli-or-library, browser-extension; with facet uploads, ugc: content-site, web-app, ecommerce, mobile-app, api-service; always: marketplace.
Not applicable when: no file uploads; recheck if users can upload files.

## UPLOAD-01 — Types checked by content (blocker)

Uploads are allow-listed by file content, not name; no SVG or HTML.

- Test: An HTML file renamed .jpg and an SVG are refused.
- Phase: Core features
- Refs: A05
- Sources: A§3.5, A§3.15

## UPLOAD-02 — Size, pixel and length limits (blocker)

Uploads have size, pixel and duration limits checked before processing.

- Test: An over-limit file and a decompression bomb image are refused.
- Phase: Core features
- Refs: API4
- Sources: A§3.5

## UPLOAD-03 — Strip location data (blocker)

EXIF and GPS data are stripped from every image.

- Test: A processed test photo has no GPS tags.
- Phase: Core features
- Sources: A§3.5

## UPLOAD-04 — Holding area and isolated re-encode (blocker)

Files are uploaded with a signed link into a holding area and re-encoded on an isolated worker before use.

- Test: A file is not readable from the public path until re-encoding finishes.
- Phase: Core features
- Sources: A§3.5

## UPLOAD-05 — Served from a separate domain (blocker)

User files are served from a separate domain with a fixed content type, nosniff and download headers.

- Test: A user file response shows the separate host and headers.
- Phase: Core features
- Sources: A§3.5

## UPLOAD-06 — Private buckets and short signed links (blocker)

Buckets are private by default; customer files are served only through owner-checked signed links of about 15 minutes; bucket CORS lists only the project's addresses.

- Test: The bucket's public access is off; a 16-minute-old link is refused.
- Phase: Core features
- Refs: A01, A02
- Sources: A§3.5, A§3.15

## UPLOAD-07 — Upload idempotency

A retried upload creates one file and one record.

- Test: The same upload sent twice with one key leaves one row.
- Phase: Core features
- Sources: A§3.12

## UPLOAD-08 — Mass upload limits (blocker)

Uploads are limited per account and per address on the server.

- Test: A mass-upload bot on staging is limited.
- Phase: Core features
- Sources: A§5, A§3.12
