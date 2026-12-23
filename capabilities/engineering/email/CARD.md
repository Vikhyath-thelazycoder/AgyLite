# engineering/email — Email

Email an app sends — SPF, DKIM and DMARC, transactional and marketing mail, retries without duplicates, bounces, consent.

- **Use when:** transactional email, welcome email, email deliverability, spf, dkim, dmarc, newsletter
- **Activation:** on-demand · priority 50 · context L2
- **Needs:** runtime none; codebase analysis first
- **Loads:** 13 bundled files; entry points: email-best-practices
- **Done means:** a retried send delivers one email · a suppressed address is not mailed · SPF and DKIM pass on a received test message
- **Related:** engineering/backend, engineering/production-readiness · **Fallback:** —
