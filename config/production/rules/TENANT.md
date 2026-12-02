<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# TENANT — Teams

Applies — not applicable: static-site, content-site, ecommerce, mobile-app, cli-or-library, browser-extension; with facet b2b: web-app, marketplace, api-service.
Not applicable when: no teams or organisations; recheck if workspaces.

## TENANT-01 — Tenant isolation (blocker)

Every row has a tenant ID, row security or a query scope by tenant and cross-tenant tests.

- Test: The cross-tenant suite reads nothing of another tenant.
- Phase: Accounts
- Refs: A01
- Sources: C:general, A§3.2

## TENANT-02 — Invitations (blocker)

Invitations are expiring single-use links with the role chosen by the inviter and seat limits enforced on the server.

- Test: A used or expired invite is refused; a seat over the limit is refused.
- Phase: Accounts
- Sources: C:general

## TENANT-03 — SSO through a maintained library

SAML or OIDC SSO only through a maintained library or provider, tested for signature wrapping.

- Test: A signature-wrapping test assertion is refused.
- Phase: Accounts
- Sources: C:general, A§3.10

## TENANT-04 — B2B extras

Audit log export, a data residency answer and a DPA customers can sign; SCIM if asked.

- Test: Each item exists or is marked not offered.
- Phase: Load test and launch
- Sources: C:general

## TENANT-05 — Uptime promise

An uptime promise (or "no SLA") is written and the status page is linked.

- Test: The terms state it and link the status page.
- Phase: Load test and launch
- Sources: C:general, A§4.5
