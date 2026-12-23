---
name: engineering-auth
description: Add or change sign-in - sessions or tokens, Google and other OAuth/OIDC logins, account linking, refresh tokens, password reset, passkeys and second factors, sign-out - with the checks attackers look for.
---

# Sign-in and sessions

1. **Look at the project first.** Find the framework, any auth library or hosted service, the user table and how a request
   is matched to a user today. Extend that. If there is none, use the framework's own auth or a well-maintained library.
   Do not write password hashing, token signing or OAuth parsing yourself.
2. **Choose how a signed-in user is remembered.**

   | The client | Use |
   |---|---|
   | A website and its own backend | A server-side session in a cookie. It can be ended at once |
   | A mobile app, or other companies calling your API | Short-lived access token plus refresh token |
   | Your services calling each other | Client credentials or the platform's workload identity |

   A JWT is not an upgrade over a session: it stays valid until it expires, whatever you do to the account.
3. **Sessions.** At least 128 random bits as the id, stored hashed. Cookie: `HttpOnly`, `Secure`, `SameSite=Lax`, the
   `__Host-` prefix, no token in `localStorage`. Create a new id at sign-in and whenever rights increase. Set an idle limit
   and a total limit. `SameSite` alone is not full CSRF protection: also check `Origin` or use the framework's CSRF token on
   every change, and never change data on GET.
4. **Tokens.** Fix the accepted algorithm in code; never trust the one in the token's header. Check signature, `iss`, `aud`
   and `exp`. An HMAC key needs at least 32 random bytes. Access tokens live 5 to 15 minutes. Refresh tokens are random,
   stored hashed, and replaced at every use. When a replaced one comes back, end the whole chain: someone copied it. Allow
   a few seconds for two tabs refreshing at once.
5. **Sign in with Google, Apple, GitHub and others.**
   - Authorization code flow with PKCE (`S256`). Create `state` per attempt, tie it to this browser, and check it on
     return. For OpenID Connect do the same with `nonce`.
   - Register exact callback addresses for each environment. After sign-in, redirect only to paths on your own site.
   - Check the ID token's signature against the provider's published keys, then `iss`, `aud`, `exp` and `nonce`.
   - Identify the person by provider plus `sub`. An email address can change hands.
   - The client secret stays on the server. Ask for the fewest scopes.
6. **Linking accounts.** An email from a provider that matches an existing account is not proof of ownership. Link by
   itself only when the provider marks the email verified and is trusted for that address, and the existing account has
   verified it too. Otherwise ask the person to sign in the old way first, then link. Never let them remove their last way in.
7. **Passwords.** Argon2id, or what the framework offers (bcrypt reads only the first 72 bytes). At least 8 characters with
   a second factor, 15 without; allow long ones and pasting, reject known leaked passwords, no forced symbols or regular
   changes. Same answer and similar timing for "no such user" and "wrong password".
8. **Reset and email links.** Random, single use, stored hashed, valid up to an hour. Build the link from a configured
   address, not from the request's `Host` header. Say the same thing whether the account exists or not. After a reset end
   all other sessions and tell the user by email.
9. **Second factor and passkeys.** Use a WebAuthn library for passkeys. For app codes accept each code once, encrypt the
   secret, and give recovery codes that are stored hashed. Ask again for proof before changing email, password or factors.
   Recovery must not be weaker than sign-in.
10. **Limits and sign-out.** Limit attempts per account and per address, without letting a stranger lock someone out for
    good. Sign-out ends the session on the server. Offer "sign out everywhere". Log sign-ins, failures and changes, never
    passwords, codes or tokens.

Being signed in is not permission: every query must still check that this user may see this record.

## Report

- The library or service used, and what a session or token looks like.
- How accounts are linked, and what happens to an existing user with the same email.
- What the user must do: create the provider's app, register callback addresses, set secrets.
- Which cases have tests.

## Before you finish

- Tests cover: wrong `state`, expired and reused reset link, reused refresh token, a token with the wrong audience or
  algorithm, and a protected page after sign-out.
- Existing users can still sign in.
- One user cannot read another's data by changing an id.
- No secret is in the client bundle, the repository or a log.
