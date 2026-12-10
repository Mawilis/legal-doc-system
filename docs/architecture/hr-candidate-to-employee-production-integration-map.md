# WILSY OS — Candidate-to-Employee Production Integration Map

**TITLE:** WILSY OS candidate-to-employee production integration architecture map  
**AUTHORITY:** Architecture and engineering sequencing only; no runtime IAM or provider authority.  
**EPITOME:** Trace candidate identity, principal activation, provider execution, offer acceptance and employee admission gates.  
**ABSOLUTE CANONICAL PATH:** /Users/wilsonkhanyezi/legal-doc-system/docs/architecture/hr-candidate-to-employee-production-integration-map.md  
**COLLABORATION / OWNERSHIP:** EOS HR, Global Principal IAM, identity trust, provider operations and workforce admission.  
**CERTIFICATION / UPDATE DATE:** 2026-12-10.  
**CHANGELOG:** v1.0.2-HR-CANDIDATE-TO-EMPLOYEE-INTEGRATION-MAP records the candidate-only principal activation implementation, missing canonical capacity/outbox authorities, and the employee-binding staging dependency.  
**COMPLIANCE:** POPIA section 19; GDPR Article 32.  
**SECURITY / PRIVACY POSTURE:** Fail-closed source map; no identity documents, credentials, tokens or synthetic production claims.  
**FINANCIAL AUTHORITY BOUNDARY:** No financial execution authority is exercised by this document.

**Version:** v1.0.2-HR-CANDIDATE-TO-EMPLOYEE-INTEGRATION-MAP  
**Date:** 2026-12-10  
**Status:** Engineering integration map; candidate principal orchestration code added but not certified; not a production-readiness certificate.  
**Branch:** `eos/hr-enrollment-lifecycle-hardening-20261210`  
**Release posture:** Fail closed. No live identity, provider delivery, signed acceptance or employee admission is inferred from synthetic tests.

## Governing invariants

1. Candidate identity proof, global principal existence, credential activation, candidate enrollment, tenant membership, candidate portal session and employee admission are separate authorities.
2. Candidate capacity is tenant-scoped and must not inherit employee, HR, Finance, Owner or platform-admin roles.
3. A signed candidate offer response is an offer lifecycle event, not employee admission, payroll enrollment or IAM issuance.
4. SES `Send`/provider acceptance is not recipient delivery. Only a verified, exact-message provider event may set delivered/bounced/complained truth.
5. Google/Microsoft OAuth tokens are provider credentials, not EOS authorization. Tokens remain server-side and KMS-protected.
6. Production activation requires external source evidence and live provider credentials. Synthetic fixtures and passing CI cannot manufacture that evidence.

## Existing source map and remaining work

| Capability | Existing source to extend | Current engineering boundary | Remaining production work |
|---|---|---|---|
| Trusted candidate identity | `tools/eos/saas/hr/candidate_enrollment_identity_attestation.py`; `tools/eos/api/hr_employee_identity_issuer_trust_router.py` | Ed25519 proof is bound to tenant, candidate, protected profile, principal, issuer and approved key; issuer accreditation is rechecked by the enrollment controller. | Admit a genuinely accredited issuer, verify its legal authority and keys independently, provision protected evidence custody, and execute a real candidate proof journey. |
| Candidate principal and credential | `tools/eos/auth/candidate_principal_activation.py`; `tools/eos/auth/principal_authority_provisioning.py`; `tools/eos/auth/principal_credential_repository.py`; `tools/eos/api/candidate_enrollment_router.py` | Candidate-only orchestration now creates a SUSPENDED principal, credential and SUSPENDED membership from an exact verified-identity result and a pending CANDIDATE enrollment. Activation requires approved/current enrollment, MFA enabled, and a one-use challenge; principal and membership CAS occur in one caller-owned transaction. | Implement and connect a canonical `reserve_candidate_capacity` authority (none was found in current tenant/candidate policy sources), encrypted activation delivery outbox, issuer verification adapter and real activation/MFA browser journey. The command deliberately refuses if the capacity reservation port is absent. |
| Candidate-only membership and portal admission | `tools/eos/auth/candidate_principal_activation.py`; `tools/eos/auth/tenant_membership_repository.py`; `tools/eos/auth/invited_member_admission.py`; `tools/eos/saas/hr/candidate_enrollment_registry.py`; `tools/eos/saas/hr/offer_candidate_session_admission.py` | Candidate membership is inserted SUSPENDED with no RoleAssignment. Only the candidate activation command can CAS it ACTIVE after MFA and approved current CANDIDATE enrollment. Generic invited-member admission creates delegated roles and is not used. | Connect the durable tenant-scoped candidate capacity reservation, encrypted challenge outbox, and revocation propagation. No generic employee role is inherited. |
| MFA activation | `tools/eos/auth/global_principal_mfa_enrollment_service.py`; `tools/eos/auth/global_principal_totp_verifier.py`; `tools/eos/auth/global_principal_mfa_kms_envelope.py` | Transactional first-time TOTP enrollment and KMS envelope support exist. | Wire activation to candidate-only principal status and authenticated one-time challenge; certify KMS/IAM deployment, recovery, replay, rate limits and browser completion with real principal state. |
| SES dispatch and delivery | `tools/eos/saas/hr/offer_ses_dispatch_adapter.py`; `offer_ses_event_ingestion.py`; `offer_ses_queue_consumer.py`; `offer_ses_receipt_runtime.py`; `offer_delivery_outbox.py` | Source contains provider submission, exact assumed-role/event-envelope checks and durable delivery-state transitions. | Verify the legally controlled sender identity and DNS, provision least-privilege sender and EventBridge/SQS roles, configure SES event destinations, exercise real provider delivery/bounce/complaint, and reconcile uncertain submissions and dead letters. |
| Google/Microsoft synchronization | `tools/eos/api/interview_calendar_oauth_router.py`; `interview_calendar_oauth_provider.py`; `interview_calendar_connection_registry.py`; `interview_calendar_event_worker.py`; `interview_calendar_event_outbox.py` | Fixed provider hosts, PKCE, scope checks, server-side connection custody and source-revalidated event worker exist. | Supply verified provider app registrations, secrets/redirect URIs and real consent; prove token encryption/refresh/revocation, webhook or polling currentness, provider write/readback and uncertain-write reconciliation for both providers. |
| Signed offer response | `tools/eos/saas/hr/offer_candidate_response_command.py`; `offer_candidate_response_orchestration.py`; `offer_candidate_signing_custody.py`; `tools/eos/api/candidate_offer_portal_router.py` | Protected review and signed-response orchestration exist; candidate response is distinct from employment admission. | Admit genuine signer and candidate issuer trust, real signed-document custody, portal nonce/session and end-to-end accept/decline evidence. Keep acceptance fail-closed until all evidence is present. |
| Employee admission | `tools/eos/api/hr_employee_principal_binding_router.py`; `tools/eos/saas/hr/employee_relation_service.py`; `employee_relation_registry.py`; `tools/eos/workforce/service/employee_identity_signature_verifier.py` | Employee identity binding and employee relation persistence exist as separate authorities. | Add/verify an explicit, independently authorized employee-admission command that consumes an accepted signed offer plus employer authority, creates the employee relation and employee IAM in one governed, auditable workflow. Offer acceptance alone must never trigger it. |

## Newly verified implementation constraints\n\n- `candidate_principal_activation.py` is an engineering command seam, not yet production wired. Its capacity adapter must implement a durable reservation in the caller transaction; a simple count-only callback is insufficient under concurrent admissions.\n- The candidate activation challenge is persisted as a digest and can be consumed once. The raw token is returned only to an internal caller, which must persist it into an encrypted delivery outbox in the same transaction. The SES candidate activation dispatch/outbox adapter is not yet implemented.\n- `hr_employee_principal_binding_router.py` checks `employees.isActive == true` before proposal and verification. It cannot currently verify a new hire's identity before employee activation. This is an architectural cycle that must be resolved before the separate employee-admission command can be safely wired.\n- `employee_registry.py` is read-only. The employee write authority must be a new, explicitly governed admission owner; do not silently add writes to the directory facade.\n\n## Required end-to-end sequence

1. Verify candidate source/profile and trusted issuer accreditation.
2. Create a candidate-scoped global principal under explicit initial-status evidence; do not create employee membership or employee roles.
3. Issue a candidate activation challenge; activate credentials only after the required proof and one-time challenge succeed.
4. Complete MFA enrollment and session transition; enforce recovery and revocation semantics.
5. Create candidate-only tenant membership/capacity and independently approved candidate enrollment.
6. Admit only that candidate principal to the protected offer portal and exact offer revision.
7. Verify employer signature, candidate identity proof, candidate signature and immutable signed-document custody.
8. Record accepted offer. Do not create employee records or employee IAM in this step.
9. Run a separate employer-authorized employee-admission command, checking offer currentness, signed acceptance, tenant, position/headcount, identity binding, and independent maker/checker evidence.
10. Provision employee relation and employee capacity only after admission; persist audit and readback. Any failed step aborts the governing transaction or leaves a durable, explicitly uncertain state for reconciliation.

## Certification matrix

Existing relevant suites include:

- Candidate enrollment: `tests/unit/test_candidate_enrollment_identity_attestation.py`, `test_candidate_enrollment_policy_registry.py`, `test_candidate_enrollment_registry_lifecycle.py`, `test_candidate_enrollment_router.py`, and `tests/integration/test_candidate_enrollment_registry_real_mongo.py`.
- Principal/MFA: `tests/unit/test_global_principal_mfa_enrollment_service.py`, `tests/integration/test_global_principal_mfa_enrollment_mongo.py`, and `.github/workflows/global-principal-membership-certification.yml`.
- SES: `tests/unit/test_hr18_offer_ses_dispatch_adapter.py`, `test_hr18_offer_ses_queue_consumer.py`, `test_hr18_offer_ses_receipt_runtime.py`, and `tests/integration/test_hr18_offer_receipt_route_real_mongo.py`.
- Calendar: `tests/unit/test_hr21_calendar_oauth_provider.py`, `test_hr21_calendar_oauth_router.py`, `tests/integration/test_hr21_calendar_connection_real_mongo.py`, and `test_hr21_calendar_worker_real_mongo.py`.
- Candidate response and employee identity: `tests/integration/test_hr18_offer_candidate_response_real_mongo.py`, `tests/integration/test_hr18_candidate_signing_custody_real_mongo.py`, and `tests/integration/test_hr_employee_principal_binding_issuer_real_mongo.py`.

Required new certification is not limited to happy paths: wrong tenant/principal, self-approval, stale issuer accreditation, duplicate/replayed activation, candidate-to-employee role escalation, expired/revoked enrollment, MFA recovery, SES spoofed/out-of-order/duplicate events, uncertain provider submission, OAuth state/PKCE replay, token revocation, provider readback mismatch, stale offer revision, invalid signature, concurrent employee admission and rollback must all be denied or reconciled explicitly.

## External production evidence checklist

- [ ] Accredited identity issuer agreement, key custody, accreditation currentness and witnessed live proof.
- [ ] Candidate principal creation, durable candidate-capacity reservation, candidate-only membership and IAM evidence from protected production sources.
- [ ] Encrypted activation outbox, real activation and MFA completion with KMS-backed factor storage and recovery proof.
- [ ] Verified sender domain/DNS, SES production configuration, authenticated delivery events and operational reconciliation.
- [ ] Google and Microsoft production app registrations, tenant admin consent, protected credentials, synchronization and revocation proof.
- [ ] Legally approved offer, employer signer authority, candidate signature evidence and immutable artifact custody.
- [ ] Separate employee-admission authorization, employee relation, identity binding, position/headcount and IAM readback.
- [ ] Authenticated browser acceptance across desktop/mobile, persistence after refresh, negative authorization and audit evidence.

## Release decision

Keep PR #501 a draft and all production-facing gates fail-closed until the exact current PR head passes all required CI and authenticated browser/real-Mongo acceptance, and every external evidence item applicable to the release is verified. A code-complete integration is not a live-provider certification. Do not merge, deploy, send real messages, create real candidate/employee accounts, or admit staff as a side effect of this map.

<!--
ARTIFACT: docs/architecture/hr-candidate-to-employee-production-integration-map.md
VERSION: v1.0.2-HR-CANDIDATE-TO-EMPLOYEE-INTEGRATION-MAP
AUTHORITY BOUNDARY: Architecture and release sequencing only; execution remains in source-owned EOS authorities.
TENANT POSTURE: Exact tenant, principal and source boundaries remain mandatory.
FAIL-CLOSED POSTURE: No synthetic evidence substitutes for live issuer, provider, signature or admission proof.
FINANCIAL AUTHORITY BOUNDARY: No financial execution authority is granted.
FINANCIAL EXECUTION AUTHORITY: None.
END OF WILSY OS SOVEREIGN ARTIFACT
-->
