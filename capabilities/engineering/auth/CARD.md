# engineering/auth — Sign-in

Sign-in and sessions — OAuth/OIDC logins, sessions or tokens, account linking, refresh tokens, password reset, passkeys, sign-out.

- **Use when:** oauth, oidc, single sign-on, sso, jwt, passkey, passkeys, password reset
- **Activation:** on-demand · priority 50 · context L2
- **Needs:** runtime none; codebase analysis first
- **Loads:** Agylite guide (skill agylite/engineering-auth)
- **Done means:** a wrong state · a reused refresh token and an expired reset link are refused in tests · a protected page is closed after sign-out
- **Related:** engineering/security, engineering/secure-coding, testing/security · **Fallback:** —
