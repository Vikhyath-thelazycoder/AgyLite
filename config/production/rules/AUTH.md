<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# AUTH — Authentication

Applies — not applicable: static-site, cli-or-library, browser-extension; with facet accounts: content-site; always: web-app, ecommerce, marketplace, mobile-app; only rules that name the type: api-service.
Not applicable when: nobody signs in; recheck if accounts.

## AUTH-01 — One managed auth provider (blocker)

Use one managed auth service with verified email and password plus at most a few reviewed social providers; each new provider is reviewed against nOAuth.

- Test: The auth config lists the providers and each has a review note.
- Phase: Accounts
- Refs: A07
- Example: Supabase Auth with Google
- Sources: A§3.1

## AUTH-02 — Short access tokens with refresh rotation (blocker)

Access tokens last 5 to 60 minutes and refresh tokens rotate on every use with reuse detection that ends the session outside the provider's grace cases.

- Test: A test reuses an old refresh token outside the grace interval and the session ends.
- Phase: Accounts
- Decision (access-token-length): How long should access tokens last (5–60 minutes; shorter is safer, longer means fewer renewals)?
- Refs: API2, A07
- Sources: A§3.1

## AUTH-03 — Verify every token on the server (blocker)

Tokens are verified with asymmetric keys, a fixed algorithm list, iss, aud, exp, nbf and kid from a cached JWKS with about 30 s clock skew; never decoded without verifying.

- Test: Tests send a token signed with none, with HS256, expired and with a wrong audience, and each is refused.
- Phase: Accounts
- Only for: types +api-service
- Refs: A07, ASVS-V9
- Sources: A§3.1, A§3.10

## AUTH-04 — Staff MFA (blocker)

MFA on every staff account and every provider console; each code works once and 5 wrong tries lock the account.

- Test: A replayed code is refused; the sixth wrong code is refused even when right.
- Phase: Accounts
- Only for: facets admin
- Sources: A§3.1, A§3.10

## AUTH-05 — Staff role from the user ID (blocker)

The staff role is stored against the user ID after a verified sign-in, never matched on an email claim, with no shared role passwords.

- Test: A user whose email claim matches a staff email but whose ID is not on the staff list gets 403.
- Phase: Accounts
- Only for: facets admin
- Sources: A§3.1, A§3.10

## AUTH-06 — Signing keys rotated with overlap

Signing keys rotate with overlap and an emergency runbook revokes a leaked key.

- Test: A key-rotation drill on staging keeps signed-in users signed in; the runbook is dated.
- Phase: Hardening
- Sources: A§3.1, A§3.12

## AUTH-07 — Auth emails from your own sender (blocker)

Auth emails go through the project's own sender with SPF, DKIM and DMARC, never the provider's test sender.

- Test: A received sign-up email passes SPF, DKIM and DMARC in its headers.
- Phase: Accounts
- Sources: A§3.1

## AUTH-08 — Normalised emails and handles (blocker)

Emails and handles are trimmed, NFKC-normalised and lowercased before compare or store, and compared by Unicode confusable skeleton.

- Test: Signing up with a lookalike of an existing or staff email is refused.
- Phase: Accounts
- Refs: A07
- Sources: A§3.1, A§3.10

## AUTH-09 — Password hashing (blocker)

Leave hashing to the auth provider; without one use Argon2id (or bcrypt with the 72-byte rule) and never hash a username and password joined together.

- Test: Code review shows the provider call or Argon2id with tuned cost; a test with a 73-byte password fails on a one-byte change.
- Phase: Accounts
- Refs: A04
- Sources: A§3.1, B#54

## AUTH-10 — Leaked-password check

Turn on the provider's leaked-password check, or check new passwords against a breach list.

- Test: Signing up with a known breached password is refused.
- Phase: Accounts
- Sources: A§3.6, B#54

## AUTH-11 — Optional 2FA for customers

Customers can turn on 2FA; it is required for sellers and anyone who handles money.

- Test: A customer can enrol and sign in with 2FA; a seller account cannot reach payouts without it.
- Phase: Accounts
- Sources: B#58

## AUTH-12 — Same reply whether an email exists (blocker)

Sign-in, sign-up and reset give the same reply and timing whether an email exists.

- Test: A timing test over 50 requests shows no significant difference between known and unknown emails.
- Phase: Accounts
- Refs: API2
- Sources: A§3.1, A§3.6

## AUTH-13 — Password reset safety (blocker)

Reset links are single use, expire in about an hour and die when the password changes.

- Test: A used link and a one-hour-old link are both refused.
- Phase: Accounts
- Refs: A07
- Sources: A§3.16

## AUTH-14 — Email change confirmed from both addresses (blocker)

An email change is confirmed from both the old and the new address and the old address is notified.

- Test: Changing the email without the old-address confirmation leaves it unchanged.
- Phase: Accounts
- Sources: A§3.16

## AUTH-15 — Identity linking only with verified emails (blocker)

Identities are linked only when the provider says the email is verified.

- Test: A social sign-in with an unverified email matching an account does not link to it.
- Phase: Accounts
- Refs: A07
- Sources: A§3.10

## AUTH-16 — No open redirect after sign-in (blocker)

Return addresses after sign-in are relative paths only.

- Test: A return address pointing to another host is ignored.
- Phase: Accounts
- Sources: A§3.1
