# WILSY OS HR18 — Forensic Enterprise Offer Lifecycle and Competitive Capability Audit

**Evidence version:** v1.3.0-STAGE9-RECONCILED-EXPIRY-READBACK  
**Authority:** WILSY OS Core Governance · Product architecture / HR18 release-gates  
**Evidence date:** 2026-11-30  
**Audit revision:** v1.3.0 · Adds real-Mongo reconciled sent-offer expiry, candidate invitation revocation, and independent IAM negative certification; remaining exception and production gaps explicit.
**Source governance:** `AGENTS.md`, exact-head production source, official competitor documentation.  
**Source limitations:** Public vendor documentation describes product capabilities, often configurable by edition, tenant and release; it does **not** demonstrate that every advertised capability is enabled in a specific customer tenant. User-provided Oracle Fusion Recruiting 22A screenshot is an older UI reference, not a claim about Oracle's current default layout. Neither screenshots nor frontend builds establish production transactions.

## 1. Verifiable forensic competitor comparison

| Capability | Oracle Fusion Cloud Recruiting — documented | SAP SuccessFactors Recruiting — documented | Workday Recruiting — documented | WILSY HR18 checked source | Gap / release disposition |
|---|---|---|---|---|---|
| Authorized offer register and record actions | 26D Manage Job Offers list supports multiple columns and row actions [O2] | Offers are attached to candidate applications and recruiting flows [S1] | Offer tasks in My Tasks / Recruiting subprocesses [W1][W2] | `client/src/components/hr/HrDashboard.jsx` v2.48.0 includes EOS offer register, record filters, server pagination, per-offer submit/decide/queue | **Source-coded; frontend certified**, not production-browser/tenant certified |
| Offer preparation, terms, approved requisition | Create Job Offer records assignment/salary; user roles decide access [O3][O4] | Offer details can be composed and submitted for approval [S1][S2] | Compensation and offer initiation tasks [W1] | `hiring_lifecycle_router.py` + `hiring_lifecycle_registry.py`, `OfferTerms` in `tools/eos/saas/domain/hiring_lifecycle.py` | **Backend exists**, browser workflow pending positive persisted readback |
| Internal approval/maker-checker | Job offers submitted for approval with role privileges and rejection [O1][O4][O5] | Offer Approval process [S1][S3] | Configurable hiring manager/executive/compensation approval [W1][W2] | Canonical `SUBMITTED` / `APPROVED` / `REJECTED`; EOS permission-scoped commands | **Source-coded**, independent principal negative and maker-checker browser acceptance pending |
| Document rendering, policy terms and protected custody | Offer letters selected before approval in some configured flows [O3] | Offer letter templates and generated documents [S4] | Generate Document step produces terms PDF and supports signing [W1] | `offer_document_renderer.py`, candidate evidence registry, protected review source | **Synthetic test-coded**, live approved legal policy and signer-bound custody not admitted |
| Delivery and independent recipient receipt | Extend / resend action; extend state [O1][O6] | Offer letter sending, online offer notifications [S4][S5] | E-sign / external candidate steps [W1][W2] | SES dispatch outbox, worker, signed event ingestion; `SENT` ≠ `DELIVERED` | **Synthetic certified**, SES verified domain, sender IAM, private event consumer and recipient delivery needed |
| Candidate portal, current version, expiration | Candidate accept/decline, access conditions; configurable expiry response [O1][O7] | Candidate My Offers can show versions, only newest acceptable [S5]; online offer distinct from eSignature [S6] | Candidate Home and configurable offer stages [W2] | `candidate_offer_portal_router.py` candidate-only metadata and POST-body invitation guarded encrypted S3 signed-PDF download, repeated current issuer/session admission | **Synthetic route certified**, no live candidate login/independent identity provider admission or deployed external storage proof |
| Genuine e-signature and response evidence | Candidate can e-sign offer [O1] | Separate DocuSign integration option [S7]; ordinary online offers do **not** intrinsically furnish e-signature [S6] | Workday e-signature or signing partner configurable [W2] | `offer_candidate_signing_custody.py` + `offer_candidate_response_orchestration.py` use signed proof and actual artifact SHA3-512 | **Synthetic certified**; real signer, key custody and candidate binding not admitted |
| Acceptance, decline, idempotent readback | Candidate accept/decline, redraft, withdraw [O1][O4] | Accept/decline online [S5][S8] | Offer decision process [W1] | `offer_candidate_response_command.py`, real Mongo tests verify signed ACCEPT/DECLINE, replay denial | **Private service tested**, public acceptance endpoint intentionally fails closed |
| Revision, resend, withdraw, expiration | Redraft/withdraw/reextend privileges [O4][O6]; expiry restrictions configurable [O7] | Candidate can only accept latest displayed offer version [S5] | Configurable process paths and rework [W1] | Pre-dispatch approved-offer withdrawal now has its own IAM-guarded EOS route, strict reason, revision, tenant and SHA3-512 event/audit readback; outbox/invitation presence denies withdrawal | **Pre-dispatch withdrawal and terminal-receipt expiry source/CI certified**; post-dispatch rescission, amendments, resends, complete expiry operation IAM admission and real browser journey **not certified** |
| Governed batch processing | Oracle batch recruiting actions use scheduled processes [O8]; 26C bulk requisition actions [O9], **not proof** unrestricted bulk offer approval | Configurable high-volume recruiting, but no blanket claim of offer-batch approval from cited pages | Consolidated approval workbooks ease high volume [W1][W3], **not unrestricted bulk sends** | `offer_bulk_preflight.py` + IAM-separated `offer_bulk_preflight_router.py` provide **read-only**, 25-item max, revision-bound, tenant-scoped deterministic preflight; no mutations | **Preflight synthetic-certified**; actual governed per-offer bulk execution, idempotent partial-failure ledger and browser UI **missing** |
| Organizational segmentation / advanced filters | Configurable list filters and role privileges [O2][O10] | Candidate/requisition contexts [S1] | Routing by manager hierarchy and organization [W1] | Authorized EOS offer reads now support exact requisition, position-title, work-location and employment-type source filters | **Partial source facets certified**; department, business unit and hiring manager/recruiter require separately authorized organization registry join |
| Acceptance → onboarding / employee | Recruiting process stages, HR move [O1] | Position Management/Onboarding integration scenarios [S9] | Employment Agreement and downstream onboarding flows [W3] | `offer acceptance` deliberately does **not** admit an employee; separate Founder/employee admission | **Correct separation**, governed employment agreement + admission + proof/persistence/browser certification outstanding |

### 1.1 Primary-source evidence register

**Oracle**  
[O1] [Job Offer Life Cycle](https://docs.oracle.com/en/cloud/saas/talent-management/faush/job-offer-life-cycle.html) — offer created, submitted, extended, accepted/declined, including e-signature or recorded response.  
[O2] [26D Recruiting list sticky headers and row actions](https://docs.oracle.com/en/cloud/saas/readiness/hcm/26d/recr-26d/26D-recruiting-wn-f52460.htm) — Manage Job Offers record rows and actions.  
[O3] [Create a Job Offer](https://docs.oracle.com/en/cloud/saas/talent-management/faush/create-a-job-offer.html) — assignment, salary and offer letter requirements depending on configuration.  
[O4] [Job Offer Actions and Privileges](https://docs.oracle.com/en/cloud/saas/talent-management/faush/job-offer-actions-and-privileges.html) — create, approval, extend, redraft, withdraw and specific role boundaries.  
[O5] [Approve a Job Offer](https://docs.oracle.com/en/cloud/saas/talent-management/faush/approve-a-job-offer.html) — approval and rejection routing.  
[O6] [Oracle Job Offers REST](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-recruitinguijoboffers-get.html) — source-defined actions including extend/resend.  
[O7] [Offer expiration controls](https://docs.oracle.com/en/cloud/saas/readiness/hcm/25b/recr-25b/25B-recruiting-wn-f37436.htm).  
[O8] [Scheduled Recruiting Processes](https://docs.oracle.com/en/cloud/saas/talent-management/farqa/which-scheduled-processes-are-used-in-recruiting.html) — Perform Batch Recruiting Actions is documented, but do not extrapolate unrestricted offer mass approvals.  
[O9] [26C Bulk Job Requisition Actions](https://docs.oracle.com/en/cloud/saas/readiness/hcm/26c/recr-26c/26C-recruiting-wn-f47368.htm) — requisition list scope only.  
[O10] [Recruiting Roles](https://docs.oracle.com/en/cloud/saas/talent-management/faimh/recruiting-roles.html).

**SAP**  
[S1] [Job Offers in SAP SuccessFactors](https://help.sap.com/docs/SAP_SUCCESSFACTORS_RECRUITING/8477193265ea4172a1dda118505ca631/ed931c23d881430a948e706e20c0156d.html) — offer details, internal approval, letter/contract and candidate decision.  
[S2] [Prepare Offer Details and Trigger Offer Approval](https://help.sap.com/docs/successfactors-recruiting/recruiting-with-integration-to-position-management-and-onboarding-test-script/prepare-offer-details-and-trigger-offer-approval?version=2411).  
[S3] [Enable Offer Approvals](https://help.sap.com/docs/successfactors-recruiting/setting-up-and-maintaining-sap-successfactors-recruiting/enabling-offer-approvals).  
[S4] [Job Offer Letters](https://help.sap.com/docs/successfactors-recruiting/setting-up-and-maintaining-sap-successfactors-recruiting/job-offer-letters) — letter templates and candidate response channels.  
[S5] [Applicant Experience for Online Offers](https://help.sap.com/docs/SAP_SUCCESSFACTORS_RECRUITING/8477193265ea4172a1dda118505ca631/d35e5407aadb4caaa431c90bb1878fde.html) — newest-offer-version constraint.  
[S6] [Configure Online Offers](https://help.sap.com/docs/successfactors-recruiting/setting-up-and-maintaining-sap-successfactors-recruiting/configuring-online-offers-in-manage-recruiting-settings) — online offer alone does not entail e-signature.  
[S7] [Configure Online Offers with eSignature](https://help.sap.com/docs/SAP_SUCCESSFACTORS_RECRUITING/8477193265ea4172a1dda118505ca631/02072fc9d7254084aff3c04ef305dc57.html) — separately enabled DocuSign integration.  
[S8] [Accept Online Offer](https://help.sap.com/docs/successfactors-recruiting/recruiting-in-sap-successfactors-test-script/accept-online-offer).  
[S9] [Offer acceptance with Position Management and Employee Central](https://help.sap.com/docs/successfactors-recruiting/recruiting-with-integration-to-position-management-and-employee-central-test-script/accept-online-offer?locale=en-US&state=PRODUCTION&version=2405).

**Workday**  
[W1] [Offer Business Process Guidelines](https://doc.workday.com/admin-guide/en-us/manage-workday/business-processes/business-processes-guidelines/offer-business-process-guidelines.html) — compensation, approval, generated documents, e-signature and consolidation.  
[W2] [Recruiting Subprocesses](https://doc.workday.com/workday-education/en-us/course-manuals/recruiting-for-administrators/recruiting-subprocesses.html?toc=8) — offer and candidate stage, recruitment tasks and e-signature partners.  
[W3] [Setup Considerations: Offers](https://doc.workday.com/admin-guide/en-us/human-capital-management/recruiting/offers/gxl1589210137955.html) — consolidated offer workbooks and subsequent agreement steps.  
[W4] [Set Up Recruiting Workflow](https://doc.workday.com/admin-guide/en-us/human-capital-management/recruiting/recruiting-setup/san1412355600558.html).

## 2. WILSY operating lifecycle — institutionally required, not all implemented

1. **Demand and authority:** EOS approved department/position, exact headcount slot, requisition, capacity and tenant membership. No offer for unapproved staffing intent.
2. **Candidate record and evidence:** protected applicant identity/custody, consent, independent scorecards, verified selected stage, controlled candidate-to-requisition binding.
3. **Offer draft:** exact approved position and legal jurisdiction, compensation band/policy, start date, work arrangement, expiry, company/employee identities and controlled version. Financial amount is employment terms only, never a payment or payroll instruction.
4. **Internal decision:** submit -> an independent EOS maker-checker approve/reject with mandatory reason and persisted decision; Founder compensating path only if independently governed, never automatic Owner fallback.
5. **Document:** legal-template approval/version, employer signature, encrypted immutable document, SHA3-512, controlled preview, legal obligations and evidence association.
6. **Delivery:** create transactional SEND intent, queue, dedicated worker, provider acceptance, private authenticated receipt, delivered state, bounce, complaint, retry and dead-letter. `SENT` is NOT `DELIVERED`.
7. **Candidate account:** independent candidate identity trust, enrollment, active authenticated session, exact tenant/principal/candidate/offer/version, invitation revocation/expiry and latest signed document.
8. **Candidate decision:** independent signing provider, protected immutable artifact and proof, signed ACCEPT/DECLINE, transactionally persisted decision, replay and stale-revision denial; no unauthenticated public acceptance.
9. **Exceptions:** amend/redraft, change of terms, rejection, rescind/withdraw, resubmit, resend after provider error, expiration, complaint and portal revocation; all decisions event-sourced and role/tenant-scoped.
10. **Post-acceptance:** separately approved employment agreement and signed evidence, authorized onboarding and employee admission, HR/owner IAM decisions independently governed. **Acceptance is never employee creation**.
11. **Operations:** server-side bounded search, role/department/location facets from authorized organization registry, individualized action queues, documented outcome counts, audit trail, automation only after independent governance.
12. **Enterprise resilience:** cross-tenant isolation, exact-head real-Mongo transactions, replay, outbox faults, compromised signer/revocation, two-tenant browser journeys, WCAG 2.2 AA, high-volume pagination, privacy retention and disaster recovery.

### Canonical state truth

`Selected → Draft → Submitted → Approved/Rejected → Signed document custody → Dispatch queued → Provider accepted → Recipient delivered → Candidate accepted/declined → Separate employment agreement/admission`. Exceptions may branch at each permitted transition; this is a **conceptual operating graph**, not a claim that EOS has implemented all arrows or that statuses carry the same names. `PROVIDER_ACCEPTED` is not delivery, `ACCEPTED` is not `EMPLOYED`, and `APPROVED` is not employer or employee signature.

## 3. Source-to-service connection matrix

| Function | Source of truth | Current consumer | Risk / negative gate |
|---|---|---|---|
| Candidate and offer revisions | `hiring_lifecycle_registry.py` + `hiring_lifecycle.py` | `hiring_lifecycle_router.py`, `hrService.js`, `HrDashboard.jsx` | Source read only by tenant-authorized principal; no fabricated candidate |
| Approved job requirements | EOS requisition and headcount registry | Hiring screen / offer create | No independent approved staffing => do not create |
| Signing custody | `offer_candidate_signing_custody.py` | `offer_candidate_response_orchestration.py` | No signer issuer/approval or immutable bytes => deny |
| Candidate enrollment | `offer_candidate_session_admission.py` | `candidate_offer_portal_router.py`, private response orchestration | HR or Owner capacity cannot masquerade as candidate |
| Outbox and SES evidence | `offer_delivery_outbox.py`, `offer_dispatch_worker.py`, `offer_ses_event_ingestion.py` | Offer status projection | Queued/provider accepted != delivered |
| Browser offer register | `HrDashboard.jsx`, `hrService.js` | Exact authorized EOS offer list | No raw PII or invented organizational labels |
| New bulk-processing boundary | **To be admitted** | Server-only preflight and separately authorized per-offer command | Never directly batch-write offers or skip maker-checker |
| Organization facet indexes | Approved EOS organization registry | Future server-side authorized filter API | Never trust client-supplied business-unit/department labels |

## 3A. Exact-head WILSY implementation evidence — 2026-11-30

**Certified source commit:** `6261ba4ec9b16a5f044f707075b706975abbebef`, branch `eos/hr18-offer-to-acceptance-hardening-20261130`. These checks establish synthetic and repository certification only.

- [HR18 Offer Delivery Foundation CI #46501450172](https://github.com/Mawilis/legal-doc-system/actions/runs/46501450172) — **SUCCESS: 145 Python/real-Mongo tests**, 4 existing deprecation warnings; includes new separate IAM bulk HTTP preflight, encrypted candidate PDF negative cases and exact-source organization-related offer facets. CloudFormation validation successful.
- [HR18 Offers Task-First UX CI #46501450588](https://github.com/Mawilis/legal-doc-system/actions/runs/46501450588) — **SUCCESS**, frontend regression and production Vite build.
- [Repository Integrity #46501450082](https://github.com/Mawilis/legal-doc-system/actions/runs/46501450082) — **SUCCESS**.
- [Daily Execution Client #46501450116](https://github.com/Mawilis/legal-doc-system/actions/runs/46501450116) — not yet asserted green at this evidence capture; separate check.

**Certified new source boundaries:**

1. `offer_bulk_preflight.py` and `offer_bulk_preflight_router.py`: one caller-owned transaction checks up to 25 exact offer IDs and revisions, state, expiry, signer-role independence and tenant scope; canonical SHA3-512 digest, `execution_authorized=false`, no writes. Three routes require their own independent submit, decision or dispatch IAM capabilities. **No bulk execution enabled.**
2. `hiring_lifecycle_registry.py`, `hiring_lifecycle_router.py`, `hrService.js`, `HrDashboard.jsx`: EOS exact persisted requisition, position-title, employment-type and work-location filters with real-Mongo tenant isolation. No asserted department, recruiter or manager facets without approved source joins.
3. `candidate_offer_portal_router.py`: candidate-only protected POST `/hr/hiring/candidate-portal/offers/{offer_id}/document` after full enrolled principal/issuer/invitation/offer revision admission. Protected S3 object read requires exact KMS, immutable version/provider metadata and SHA3-512. Re-admits candidate after object read to reject intervening revocation. PDF bytes returned with no-store headers; **not a public storage URL, signing service or candidate acceptance**.

**Unmet live release requirements:** `wilsyos.co.za` remains unregistered; no verified SES sender/private event consumer, external signed candidate identity enrollment/signing-provider keys, real candidate acceptance, batch execution outcome ledger, approved organization-role join or authenticated two-tenant human/browser evidence. PR #474 must remain draft.

## 3B. Stage 9 approved pre-dispatch withdrawal — exact-head evidence

**Source-certified SHA:** `03e0ebe9b2aed68bf4b787f9ff9c6ce06fa84c12` on the isolated HR18 draft branch.

**Independent EOS exception boundary:**
- `tools/eos/saas/hr/offer_pre_dispatch_withdrawal.py` v1.0.1: only an `APPROVED` source offer with independent approval, exact expected revision, no `sent_at`, no delivery outbox of any state and no candidate invitation of any revision may become `WITHDRAWN`. Actor, reason and source revision determine an immutable SHA3-512 command fingerprint; a caller-owned Mongo transaction persists both canonical offer/event and an exact-tenant reason audit. Same-key replay requires matching stored event **and** reason audit.
- `tools/eos/api/offer_pre_dispatch_withdrawal_router.py` v1.0.1: `POST /hr/hiring/offers/{offer_id}/withdraw` requires the **new separate** EOS `hr:hiring_offer:withdraw` (or independently granted platform employer equivalent) capacity. Absence of permission remains **403**; a successful request is not a proof of provider cancellation, candidate employment or IAM assignment. Input may only provide expected revision and a documented reason, plus idempotency request header. Unauthorized tenant/principal injection is denied.
- `tests/integration/test_hr18_offer_pre_dispatch_withdrawal_real_mongo.py` v1.0.2: verifies real Mongo committed canonical `WITHDRAWN` and reason audit; exact replay with UTC BSON timestamp normalization; foreign-tenant absence, stale revision, divergent reason/key, duplicate withdrawal, undispatched-only and portal invitation denial.
- `tests/unit/test_hr18_offer_pre_dispatch_withdrawal_http.py` v1.0.0: synthetic HTTP verifies dedicated IAM dependency, forbidden tenant/principal/delivery-state body injection, missing reason, bad revision and provider-intent conflict. The synthetic dependency override is **not** a real permission grant.

**Exact-head certification:** [HR18 Foundation #46505801544](https://github.com/Mawilis/legal-doc-system/actions/runs/46505801544) — **SUCCESS, 166 tests passed**, 4 existing warnings; [Offers frontend #46505801751](https://github.com/Mawilis/legal-doc-system/actions/runs/46505801751) and [Repository Integrity #46505801642](https://github.com/Mawilis/legal-doc-system/actions/runs/46505801642) both **SUCCESS**; infrastructure-template validation also succeeded.

**Scope and negative truth:** This is **one** Stage 9 command, not the whole exception lifecycle. Sent/provider-accepted/delivered offers cannot use it; a separate rescission protocol must coordinate the outbox, confirmed recipient delivery, candidate portal and legal/identity evidence. Redrafting terms must use new approved revisions, preserve prior custody and safely revoke previous invitations; resending must never blindly retry an uncertain provider outcome. Expiration requires a guarded expiry command, outbox reconciliation and invitation revocation. The withdraw permission is not assumed to exist in IAM until independently admitted. No live HR18 browser acceptance has been obtained.

## 3C. Stage 9 reconciled sent-offer expiry — exact-head evidence

**Source-certified SHA:** `328a96b35186f3fda2e4d4b0188c409d130538f7` on the isolated HR18 draft branch.

**Exact contract:** Only a canonical `SENT` offer at or after its actual `offer.terms.expires_at` is eligible. The original dispatch outbox must match the tenant, candidate, offer fingerprint and source revision, with a reconciled terminal outcome (`DELIVERED`, `BOUNCED`, `COMPLAINED`, or `DEAD_LETTER`). `PENDING_DISPATCH`, `IN_FLIGHT`, `PROVIDER_ACCEPTED`, `RETRY_DUE` and `DELIVERY_UNCERTAIN` are **not** terminal delivery proof and must fail closed.

- `offer_reconciled_expiration.py` v1.0.0: single caller-owned Mongo transaction checks exact terminal source, revokes any current active invitation for that offer revision, writes canonical `EXPIRED` revision/event and stores an immutable tenant-scoped SHA3-512 expiry command audit. Exact replay requires matching event **and** audit. A prior recipient receipt remains historical truth: `recipient_delivery_recalled=false`. No candidate acceptance, employee admission or IAM mutation.
- `offer_reconciled_expiration_router.py` v1.0.0: `POST /hr/hiring/offers/{offer_id}/expire` requires new **independent** `hr:hiring_offer:expire` permission (or explicitly assigned platform equivalent). It cannot inherit send/checker/Owner authority; browser cannot forge provider state or actor/tenant. Absence of the new independently approved permission must remain 403.
- `tests/integration/test_hr18_offer_reconciled_expiration_real_mongo.py` v1.0.0: real-Mongo expiry and portal revocation, immutable event/audit, UTC BSON replay, mismatched source revision, foreign-tenant absence, premature expiration and uncertain transport refusal.
- `tests/unit/test_hr18_offer_reconciled_expiration_http.py` v1.0.0: separate IAM denial and forbidden browser-supplied tenant/identity/provider assertions; negative 409 for unresolved provider outcome.

**Exact-head certification:** [HR18 real-Mongo/SES Foundation #46506655281](https://github.com/Mawilis/legal-doc-system/actions/runs/46506655281) **SUCCESS — 189 tests passed**, 4 existing warnings; [Offers frontend #46506655621](https://github.com/Mawilis/legal-doc-system/actions/runs/46506655621) **SUCCESS**; [Repository Integrity #46506655624](https://github.com/Mawilis/legal-doc-system/actions/runs/46506655624) **SUCCESS**.

**Not yet certified:** These are internally synthetic tests; terminal provider states are simulated, not sourced from a deployed authenticated SES receipt. The original sender identity and live candidate identity provider remain unadmitted. Stage 9 still needs independently governed amendment/redraft and resend with versioned custody, safe post-provider rescission/reconciliation and real two-tenant browser negative journeys. No bulk mutations or employment IAM are inferred.

## 4. Release gates and evidence definitions

| Gate | Verification | Acceptance criterion |
|---|---|---|
| G01 | Existing exact-head CI, server + client + repository integrity | Green checks on same SHA, no skipped fixture or compile-only tests |
| G02 | Live multi-tenant offer browser | Two independent tenant principals; no foreign candidate/offer leakage; route/refresh and responsive UI |
| G03 | Source-authorized organization facets | Exact server-side filters with approved department/position/manager sources; no mislabeled PII |
| G04 | Governed bulk offers | Bounded server-backed request, preview snapshot, independent capacity, per-record expected revision and idempotency, all outcomes reported, replay and partial failure tested |
| G05 | Approved legal templates/custody | Real approved legal policy and jurisdiction; protected PDF readback with verified digest |
| G06 | SES transport | Registered **`wilsyos.co.za`** when funded, verified DKIM, admitted SES sender/worker/receipt queue and private authenticated delivery event |
| G07 | Candidate identity and signature | Live issuer approval, distinct current candidate principal, signed immutable response evidence, replay, revocation and expiry denials |
| G08 | Separate employee admission | EOS accepts only independent employment agreement / admission authority; never from offer state |
| G09 | Accessibility/continuity | WCAG 2.2 AA contrast, keyboard navigation, 320px reflow, focus, route persistence, unified footer |
| G10 | Governance rollout | PR reviewed and merged only after all required production gates, rollback/backup and operator evidence |

**Business/domain constraint:** `wilsy.co.za` belongs to Wilsy corporate business, not the SaaS sender identity. `wilsyos.co.za` is the intended SaaS domain and unregistered due to funds. Synthetic development must never assert domain proof, send real candidate email or buy/deploy infrastructure.

## 5. Evidentiary verdict

- **Verified by primary source** means official vendor documents explicitly describe a feature, not a cross-vendor capability score or screenshot alone.
- **Present in WILSY code** means source inspected, not proof that the deployed environment admits it.
- **Synthetic CI certified** means tests passed for described inputs and infrastructure, never external provider activation.
- **Live browser / production certified** requires operator-observed exact tenant/session, persisted EOS readback and release-gate evidence; currently **NOT CERTIFIED**.
- The **full lifecycle is not yet complete**. Closing this gap requires further governed backend work, not a visual claim of parity.

---
**ARTIFACT:** docs/research/hr18-enterprise-offer-lifecycle-competitive-forensic-audit.md  
**VERSION:** v1.3.0-STAGE9-RECONCILED-EXPIRY-READBACK  
**AUTHORITY BOUNDARY:** Research and readiness mapping cannot issue institutional approvals, candidate credentials or employment offers.  
**TENANT POSTURE:** No actual tenant PII or customer candidate records used.  
**FAIL-CLOSED POSTURE:** Gaps stay open until real independently authorized evidence.  
**FINANCIAL EXECUTION AUTHORITY:** None.  
**END OF WILSY OS SOVEREIGN ARTIFACT**
