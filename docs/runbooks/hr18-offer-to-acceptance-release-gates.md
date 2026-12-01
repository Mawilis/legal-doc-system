# WILSY OS HR18 — Offer-to-Acceptance release gates

**Version:** v1.2.0-HR18-FINANCE-RELEASE-GATE-EVIDENCE
**Canonical path:** `docs/runbooks/hr18-offer-to-acceptance-release-gates.md`
**Authority:** WILSY OS / Kennel EOS.
**Date:** 2026-12-01.
**Tenant rule:** Headquarters and every paying tenant remain separately authorized, source-verified and audited.
**Change:** Explicitly separate corporate and platform domains, forbid sender fallback, and preserve offline synthetic HR18 certification without domain procurement.

## 2026-12-01 P0 Finance delivery and remaining release gates

**Repository branch:** `eos/hr18-offer-to-acceptance-hardening-20261130` — [draft PR #474](https://github.com/Mawilis/legal-doc-system/pull/474). The earlier 2026-11-30 release-gate constraints below remain authoritative.

**Implemented source boundaries:** A distinct Owner budget-preparation permission, separately assignable Finance controller approval/review capacity, exact-tenant Finance delegation, approved compensation policy, offer cost calculation in minor units, independent decision evidence, transaction-bound budget and FTE reservation, active-budget-and-delegation dispatch checks, transactional withdrawal/expiry release, and source-owned Finance My Work actions with persisted decision and queue readback. Finance cost reservation is an encumbrance, not payment. No role assignment or budget approval is fabricated for the real company.

**Test scope:** Synthetic real-Mongo budget and offer decisions; concurrent double-commit denial; wrong tenant/principal, absent allocation, missing/revoked delegation, expired policy, salary band and exhausted FTE; Finance readback; anonymous HTTP denial; My Work Finance visibility and source-bound action test. A green run on an earlier commit does not certify later changes; the latest GitHub Actions exact-head verdict controls source-level acceptance. Follow the exact `WILSY Headquarters Candidate and Offer Lifecycle` run and other affected workflows for this PR head.

**Authority evidence still required:** Genuine corporate and paying-tenant budget source, appropriately assigned independent Finance principal, lawful delegated mandate and company-controlled salary policies, each in EOS protected evidence custody. A budget document string or self-declared Owner status is not proof of approval.

**Operational Finance exception gates:** This code does not yet demonstrate production deadline notifications/escalations across all channels, automated stale reservations reconciliation with checked source truth, or operator-certified live cross-tenant real-browser My Work decisions. Do not infer complete P0 productivity from a source-level queue and approval form.

**Live legal and candidate gates:** Signed employer offer requires approved jurisdiction-specific legal terms and independently verified source evidence, signature custody, live verified sender identity, provider delivery and identity-bound candidate action. Candidate acceptance endpoint remains 503 until genuine trusted identity and signing proof is admitted. Employee admission is a separate audited command and is not executed by an accepted offer.

**AWS SES verified on 2026-12-01 (af-south-1):** `wilsy.co.za` identity is `PENDING`; SES `ProductionAccessEnabled=false` and `SendingEnabled=true`. This is not a verified provider sender, cannot demonstrate delivery and must not be substituted for an unregistered platform domain. No outbound message or configuration mutation was performed during the check.

**Final verdict:** Engineering implementation is not a production admission. Keep PR draft until latest-head CI, authenticated two-tenant, distinct-principal real Mongo and rendered browser proof, genuine Finance authority and legal/provider evidence all pass. No live employment, email delivery, money settlement or user admission is claimed.

---

## Status: development foundation, not a production release

The HR18 branch introduces source-owned delivery and document components but **does not certify an actually delivered or accepted employment offer**. No production deployment, sending identity, candidate portal, candidate-proof issuer or live signature service is implied by a passing synthetic CI run.

| Boundary | In-code source | Release gate |
|---|---|---|
| Exact-tenant offer lifecycle, maker-checker and immutable transitions | `tools/eos/api/hiring_lifecycle_router.py` and `tools/eos/saas/hr/hiring_lifecycle_registry.py` | Existing authenticated Headcount, Hiring and Offer tests plus live distinct-maker/checker browser readback |
| Transactionally queued dispatch intent | `tools/eos/saas/hr/offer_delivery_outbox.py` | Same MongoDB transaction as `OFFER_SENT`; no independent email-delivered claim |
| Exact IAM delivery worker | `tools/eos/saas/hr/offer_dispatch_worker.py` | Dedicated assumed IAM role; protected source resolver, signed offer evidence, current consent and secure portal must be live |
| SES submission | `tools/eos/saas/hr/offer_ses_dispatch_adapter.py` | Verify tenant-owned sender/domain, SES region/configuration set, protected recipient consent, current secure invitation, retries, queues, monitored failures and delivery quotas |
| SES receipt readback | `tools/eos/saas/hr/offer_ses_event_ingestion.py` | Private authenticated EventBridge/SQS consumer role, account/region/message ID/correlation checks, duplicate/out-of-order event certification |
| Offer document particulars | `tools/eos/saas/hr/offer_document_renderer.py` | Approved tenant/country policy and real legally reviewed particulars, jurisdiction-specific legal review, exact revision, encrypted versioned custody and PDF integrity readback |
| Candidate proof | `tools/eos/saas/hr/offer_candidate_identity_attestation.py` | Exact trusted issuer key, independent identity subject binding from protected records, candidate principal admission, signed terms and portal nonce |
| Candidate accept / decline | Existing `POST /offers/{offer_id}/accept` | **Currently 503, fail closed.** Do not enable until genuine candidate principal and signature/consent source is verified end-to-end and negative authorization tests pass |
| Employer and candidate access | EOS IAM, tenant entitlement, source registries | Headquarters + at least one distinct paying tenant, two principals and wrong-tenant/capacity/revision/session denial tests |
| Accessible browser process | `client/src/components/hr/HrDashboard.jsx` | WCAG 2.2 AA rendered contrast, keyboard focus, 200%-400% zoom, screen-reader labels and mobile/desktop acceptance |

## Authoritative domain and procurement boundary (Founder directive, 2026-11-30)

| Domain | Institutional purpose | Current authorization |
|---|---|---|
| `wilsy.co.za` | Wilsy (Pty) Ltd business/corporate correspondence | Existing corporate domain; **not** WILSY OS platform sending authority |
| `wilsyos.co.za` | Intended WILSY OS SaaS platform, including eventual tenant-service notices | **Unregistered** due to funding constraints; no DNS control, SES verification, or sender rights may be presumed |
| `example.test` and equivalent reserved synthetic names | CI and isolated engineering test evidence only | No real DNS, mailbox, outbound message, production portal or identity verification |

SES identity `wilsy.co.za` was registered in the AWS account solely as a pending verification challenge before this domain distinction was confirmed. It remains **unverified**, must not receive WILSY OS DKIM/DNS changes or be used for platform HR18 dispatch without separate corporate-source authorization. The registration itself is not proof of ownership or sending permission.

Platform configuration must require an explicitly verified identity and an independently admitted tenant sender policy. **Never fall back** from missing `wilsyos.co.za` to `wilsy.co.za`, a guessed employee mailbox, a demo domain, or a default provider identity. Domain registration and live DNS control are externally gated and **not prerequisites** for developing transactional outbox, private SES event handling, protected candidate review, cryptographic identity verification or synthetic certification. No runtime may claim `LIVE_VERIFIED` for an unregistered or unverified platform domain.

## Shipping sequence

1. **No fake delivery:** A sender-side `OFFER_SENT` event must have `delivery_state=PENDING_DISPATCH`; provider MessageId results in `PROVIDER_ACCEPTED`, **not** delivered. Only an authenticated, exact-message SES Delivery event can set `DELIVERED`. Legacy SENT without outbox is `DELIVERY_UNPROVEN_LEGACY`.
2. **No ambiguous resend:** Timeout after SES could mean the message was accepted. Record `DELIVERY_UNCERTAIN` for reconciliation; retry only proven pre-provider failures, capped at five attempts. Invalid/expired portal or missing source means no provider call.
3. **Protected document:** Generate unsigned offer only from an approved exact-tenant jurisdiction policy and complete legally required terms. Store under protected versioned encrypted custody, verify exact source hash, sign under an admitted employer identity and retain delivery document revision.
4. **Trusted candidate:** The candidate may accept or decline only after signed authenticated candidate identity proof binds *candidate, principal, tenant, offer, revision, signed document digest and expiry*. Mere email possession or Founder declaration is not that proof.
5. **Offer completion is not employment admission:** Never create employee, HR directory record, payroll or IAM capacity from a successful offer response.
6. **Global release:** Negative tests for two tenants, roles, concurrent edits, duplicates, stale revisions, malformed/late events, missing policy, expired offers, inaccessible CSS, and privacy redaction are release-blocking.
7. **Operational deployment:** Provision independent SES role(s), sender/domain DKIM, private event queue, SES configuration set and event destinations, protected candidate-portal issuer/trust, IAM/configuration as code; observe delivery lag, bounce/complaint, dead-letter/reconciliation queue, KMS and audit alerts. A live candidate-facing browser journey with persist-after-refresh readback is mandatory.

## Certification evidence

- HR18 synthetic CI: `.github/workflows/hr18-offer-to-acceptance-cert.yml`
- Existing Hiring tenant/IAM/HTTP CI: `.github/workflows/headquarters-hiring-candidate-offer.yml`
- Real-Mongo state/queue/worker/receipt tests: `tests/integration/test_hr18_offer_*_real_mongo.py`
- PDF, identity proof and SES source negative tests: `tests/unit/test_hr18_*.py`
- Frontend contrast/action/canonical query assertions: `client/src/__tests__/components/hrHiringContrast.test.js`
- A passed CI means only its named assertions passed; **it does not certify AWS SES live delivery, real signer identity, legal suitability across countries or WCAG rendered browser acceptance**.

## Required source evidence before enabling actual dispatch

- A legally controlled tenant SES sending identity, DNS verification and current SES configuration (not a speculative address).
- Existing verified exact-candidate protected profile/contact consent, delivered document custody and approved policy; private candidate portal `LIVE_VERIFIED` with signed, expiring, one-time access token.
- Separately deployed exact AWS worker roles for sending and provider events, queue authorization and authenticated source loader; no browser IAM fallback.
- Actual provider acceptance, provider Delivery/Bounce/Complaint receipt and persisted EOS readback in a test environment before any live user communication.

**Boundary decision:** Keep the PR draft and the acceptance endpoint fail-closed until every required source exists. Do not create a fake candidate, send a real email from tests, manufacture an issuer trust root or mark employment admitted.

<!--
ARTIFACT: docs/runbooks/hr18-offer-to-acceptance-release-gates.md
VERSION: v1.2.0-HR18-FINANCE-RELEASE-GATE-EVIDENCE
AUTHORITY BOUNDARY: Test and deployment gates only; EOS owns permissions and execution.
TENANT POSTURE: Every source and outcome stays exact-tenant.
FAIL-CLOSED POSTURE: No delivery or employment claim without evidence.
FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
END OF WILSY OS SOVEREIGN ARTIFACT
-->
