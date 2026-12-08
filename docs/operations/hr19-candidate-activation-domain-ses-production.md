# WILSY OS — Candidate Activation Domain and SES Production Gate

TITLE: WILSY OS Candidate Activation Domain and SES Production Gate
VERSION: v1.0.0-HR19-WILSYOS-DOMAIN-AUTHORITY
AUTHORITY: Wilsy OS Core Governance
EPITOME: A company-owned domain is not automatically a SaaS candidate-portal identity. Production candidate onboarding must use an independently owned, verified SaaS domain and a complete sender/receipt chain.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/docs/operations/hr19-candidate-activation-domain-ses-production.md
COLLABORATION / OWNERSHIP: Domain registrant, DNS operator, AWS SES sender policy, Candidate Portal identity, HR19 source-of-truth, Security
CERTIFICATION / UPDATE DATE: 2026-12-08
CHANGELOG: v1.0.0-HR19-WILSYOS-DOMAIN-AUTHORITY records explicit domain separation and live AWS baseline, required DNS proofs, denied sender posture and token-custody boundaries.
COMPLIANCE: AGENTS.md; WILSY-OS-SEMANTIC-STATUS-COLOUR-MANDATE; POPIA sections 11, 19; GDPR Article 32
SECURITY / PRIVACY POSTURE: No unverified domain registration or SES acceptance claims. Never store bearer tokens in logs or a query string through browser analytics.
TENANT BOUNDARY: Each tenant owns its recruiting records; company branded tenant sender configuration requires distinct domain evidence and approval.
AUTHORITY BOUNDARY: No source code may substitute for domain control, registrar consent, SES account permission or candidate contact verification.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.

## Domain authority

- `wilsy.co.za`: Wilsy (Pty) Ltd corporate web/mail identity. **Not** the default sender identity for WILSY OS portal activation.
- `wilsyos.co.za`: intended WILSY OS SaaS domain. **Not certified registered, controlled or delegated**. Do not configure it as `LIVE_VERIFIED` until external registry and DNS proof exists.
- `app.wilsyos.co.za`: intended production portal origin, not a provisioned site.
- `notifications@wilsyos.co.za`: intended SES sender, not an active mailbox or verified sender.
- Paying tenants: custom, independently verified sender domains or appropriately approved platform sender identities; never silently assume their access to the corporate Wilsy domain.

## AWS baseline observed 2026-12-08 (af-south-1)

Read-only AWS SESv2 and Route53 API checks:
- SES production sending: `ProductionAccessEnabled=false`
- SES identity list: only `wilsy.co.za`, with `VerificationStatus=FAILED` and sending disabled
- Route 53 hosted zones: none in connected account
- No SES `wilsyos.co.za` sender identity observed

A missing AWS Route 53 zone does **not** prove a domain is unregistered; DNS may be delegated elsewhere. A DNS TXT record alone does not prove registrant entitlement. Only the registrant's independent evidence authorizes production use.

## Sequential production controls

1. Authorized domain owner obtains `wilsyos.co.za` from an accredited registrar and verifies registration and registrant entitlement via the appropriate .za registry, together with effective NS delegation.
2. Owner selects authoritative DNS provider (Route 53 or external). If Route 53, create hosted zone **only after** proof of ownership; confirm registrar's NS matches. Domain registration is not included in this code delivery.
3. Authorized AWS SES administrator requests `wilsyos.co.za` email identity verification in **af-south-1** and installs the **actual SES-issued** DKIM records. Never invent DKIM/verification values.
4. Publish appropriate SPF policy, DMARC policy and custom MAIL FROM/MX/TXT configuration as required. Configure email feedback destinations, bounce/complaint handling and sender suppression.
5. Prove `GetEmailIdentity` reports verified-for-sending and current DKIM success; prove `GetAccount.ProductionAccessEnabled=true` after approved SES production access request.
6. Create an independently managed SES configuration set and trusted event destinations; verify immutable recipient deliverability receipts, not merely API `MessageId`.
7. Authorize a platform-only sender `notifications@wilsyos.co.za`, an HTTPS portal host under the controlled domain, and an independently constrained worker IAM role. No tenant or portal host may self-assert `LIVE_VERIFIED`.
8. For each candidate, verify the existing protected contact source, lawful recruitment onboarding communication basis, exact active application and current HR onboarding request. Obtain maker-checker identity approval; do not equate an activation token with that approval.
9. Issue one short-lived single-use activation challenge using source-bound digest custody; deliver only via the independently verified sender worker. Activation receipt and interview contact opt-in remain separate.
10. Complete authenticated candidate identity enrollment; then show notice, capture and independently read back candidate consent, queue interview invitation, establish SES provider acceptance, consume delivery receipt, and process candidate RSVP separately.

## Developer and QA acceptance

- No `wilsy.co.za` sender identity in platform activation policy.
- An access work request is not an email; issued token is not provider acceptance; provider acceptance is not delivered.
- A redeemed token is not a candidate principal, membership, role, session or consent.
- Invalid, expired, replayed, revoked, cross-tenant or stale-revision challenges fail closed.
- Preserve mandatory semantic foreground statuses: AMBER required/missing, RED blocked, PURPLE progress, GREEN independently verified, neutral identifiers.
- Source-only/unit CI is not equivalent to deployed AWS DNS/SES tests, real candidate authentication or authorized browser acceptance.

## Current release boundary

The HR19 challenge custody code provides a safe, testable foundation. It is **not** wired to the protected-recipient issuance worker, credential registration, email delivery, or portal activation endpoint. The platform domain, DNS and SES production sender are **not** operationally certified. The draft PR must stay open until these requirements are met.

---

ARTIFACT: docs/operations/hr19-candidate-activation-domain-ses-production.md
VERSION: v1.0.0-HR19-WILSYOS-DOMAIN-AUTHORITY
AUTHORITY BOUNDARY: External domain, SES, IAM and candidate approval remain independently governed.
TENANT POSTURE: Tenant and candidate isolation are mandatory.
FAIL-CLOSED POSTURE: Unverified sender cannot send and no activation is represented as complete.
FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
END OF WILSY OS SOVEREIGN ARTIFACT
