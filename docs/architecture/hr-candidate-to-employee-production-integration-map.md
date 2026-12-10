# WILSY OS — Candidate-to-Employee Production Integration Map

**TITLE:** WILSY OS candidate-to-employee production integration architecture map  
**AUTHORITY:** Architecture and engineering sequencing only; no runtime IAM or provider authority.  
**EPITOME:** Trace candidate identity, principal activation, provider execution, offer acceptance and employee admission gates.  
**ABSOLUTE CANONICAL PATH:** /Users/wilsonkhanyezi/legal-doc-system/docs/architecture/hr-candidate-to-employee-production-integration-map.md  
**COLLABORATION / OWNERSHIP:** EOS HR, Global Principal IAM, identity trust, provider operations and workforce admission.  
**CERTIFICATION / UPDATE DATE:** 2026-12-10.  
**CHANGELOG:** v1.0.3-HR-CANDIDATE-TO-EMPLOYEE-INTEGRATION-MAP records candidate-only activation, maker/checker candidate capacity, KMS-encrypted activation delivery, staged identity verification and separate employer-authorized employee admission.  
**COMPLIANCE:** POPIA section 19; GDPR Article 32.  
**SECURITY / PRIVACY POSTURE:** Fail-closed source map; no identity documents, credentials, tokens or synthetic production claims.  
**FINANCIAL AUTHORITY BOUNDARY:** No financial execution authority is exercised by this document.

**Version:** v1.0.2-HR-CANDIDATE-TO-EMPLOYEE-INTEGRATION-MAP  
**Date:** 2026-12-10  
**Status:** Engineering integration commands and authorities added; exact-head certification pending and live provider evidence gated; not a production-readiness certificate.  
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
| Candidate-only membership and portal admission | `tools/eos/auth/candidate_principal_activation.py`; `tools/eos/auth/tenant_membership_repository.py`; `tools/eos/auth/invited_member_admission.py`; `tools/eos/saas/hr/candidate_enrollment_registry.py`; `tools/eos/saas/hr/candidate_capacity_registry.py`; `tools/eos/saas/hr/offer_candidate_session_admission.py` | Candidate principal and membership start SUSPENDED; activation requires approved current CANDIDATE enrollment, MFA and one-use challenge. Candidate capacity now has its own maker/checker-approved limit and transaction-bound reservation counter. Generic invited-member admission is not used. | Connect production policy controllers, real candidate activation UI/MFA recovery and authenticated SES event reconciliation; propagate revocation to candidate sessions and outbox. |
| MFA activation | `tools/eos/auth/global_principal_mfa_enrollment_service.py`; `tools/eos/auth/global_principal_totp_verifier.py`; `tools/eos/auth/global_principal_mfa_kms_envelope.py`; `tools/eos/auth/candidate_principal_activation.py` | Candidate activation now refuses until credential MFA state is enabled; activation status and candidate membership transition together in a caller-owned transaction. | Connect the authenticated MFA enrollment/session controller and certify KMS/IAM deployment, recovery, replay, rate limits and browser completion with real principal state. |
| SES dispatch and delivery | `tools/eos/saas/hr/candidate_activation_delivery_outbox.py`; `candidate_activation_ses_dispatch_adapter.py`; `tools/eos/saas/hr/offer_ses_dispatch_adapter.py`; `offer_ses_event_ingestion.py`; `offer_ses_queue_consumer.py`; `offer_ses_receipt_runtime.py` | Candidate activation token is KMS-encrypted in a transaction-bound outbox; worker secret release is leased; activation SES adapter requires verified contact/consent/sender/HTTPS URL. Provider acceptance is explicitly not delivery. | Supply real KMS key/IAM and SES sender configuration, recipient contact/consent evidence, worker authorization and authenticated EventBridge/SQS event reconciliation. No live send or delivered status is claimed. |
| Google/Microsoft synchronization | `tools/eos/api/interview_calendar_oauth_router.py`; `interview_calendar_oauth_provider.py`; `interview_calendar_connection_registry.py`; `interview_calendar_event_worker.py`; `interview_calendar_event_outbox.py` | Fixed provider hosts, PKCE, scope checks, server-side connection custody and source-revalidated event worker exist. | Supply verified provider app registrations, secrets/redirect URIs and real consent; prove token encryption/refresh/revocation, webhook or polling currentness, provider write/readback and uncertain-write reconciliation for both providers. |
| Signed offer response | `tools/eos/saas/hr/offer_candidate_response_command.py`; `offer_candidate_response_orchestration.py`; `offer_candidate_signing_custody.py`; `tools/eos/api/candidate_offer_portal_router.py` | Protected review and signed-response orchestration exist; candidate response is distinct from employment admission. | Admit genuine signer and candidate issuer trust, real signed-document custody, portal nonce/session and end-to-end accept/decline evidence. Keep acceptance fail-closed until all evidence is present. |
| Staged identity and employee admission | `tools/eos/saas/hr/staged_employee_identity_binding.py`; `tools/eos/saas/hr/employee_admission_command.py`; `tools/eos/saas/hr/candidate_capacity_registry.py`; `tools/eos/saas/hr/headcount_requisition_registry.py`; `tools/eos/auth/tenant_business_role_repository.py`; `tools/eos/workforce/service/employee_identity_signature_verifier.py` | Staged identity proof is independently checked while no employee record exists, then reverified against current issuer accreditation during admission. Admission composes current WILSY employer IAM (HR Director plus separate PLATFORM_EMPLOYEE_ADMISSION_OFFICER), accepted signed offer, approved matching requisition, current candidate IAM, staged binding and atomic headcount slot; it creates employee + canonical principal binding + tenant_employee business role, then converts candidate capacity in one transaction. | Connect authenticated HTTP controllers and protected employee-profile resolver; provision real employer IAM assignments, identity issuer evidence and capacity policy; certify concurrent real-Mongo admissions and employee IAM readback. Offer acceptance alone still does not admit. |

## Newly verified implementation constraints\n\n- `candidate_principal_activation.py` now consumes `CandidateCapacityRegistry.reserve_candidate_capacity`; the separate policy requires maker/checker approval and the reservation counter is atomically incremented under the tenant limit. No policy means no candidate provisioning.\n- The candidate activation challenge is persisted as a digest and consumed once. `issue_candidate_activation_challenge` now writes the raw token only as KMS ciphertext in `CandidateActivationDeliveryOutbox` in the same transaction; its public receipt contains only an outbox ID. The SES adapter is implemented but live sender/worker credentials and authenticated delivery-event reconciliation remain external gates.\n- `hr_employee_principal_binding_router.py` retains its existing active-employee rule. `staged_employee_identity_binding.py` resolves the new-hire sequencing cycle in a separate non-active staging collection, then admission promotes the verified record into `hr_employee_principal_bindings` only after employee creation in the same transaction.\n- `employee_registry.py` remains read-only. `employee_admission_command.py` is the separate governed employee write owner; it obtains employee PII only from a protected profile resolver, validates it against accepted offer terms, and does not create payroll or banking execution authority.\n\n## Required end-to-end sequence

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
- [x] Candidate principal creation orchestration, candidate-only membership boundary and maker/checker candidate-capacity reservation command (engineering implementation; production policy/evidence still required).
- [x] KMS-encrypted activation outbox and source-bound SES activation adapter (engineering implementation); [ ] real KMS deployment, sender verification, authenticated delivery events, MFA browser journey and recovery proof.
- [ ] Verified sender domain/DNS, SES production configuration, authenticated delivery events and operational reconciliation.
- [ ] Google and Microsoft production app registrations, tenant admin consent, protected credentials, synchronization and revocation proof.
- [ ] Legally approved offer, employer signer authority, candidate signature evidence and immutable artifact custody.
- [x] Separate employer-authorized employee-admission command, staged signed identity boundary, headcount slot reservation and tenant_employee business-role issuance (engineering implementation); [ ] real employer IAM, protected profile source, identity issuer and employee IAM readback.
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

## 2026-12-10 implementation update — staged binding, capacity and admission

- `tools/eos/saas/hr/staged_employee_identity_binding.py` provides a non-employee staging collection. It binds the exact tenant, candidate, employee and candidate principal; re-reads the protected identity receipt and independently current issuer accreditation; verifies the pinned Ed25519 proof; and records a maker/checker verification receipt. It does not insert an employee or grant IAM. The legacy active-employee binding route remains unchanged.
- `tools/eos/saas/hr/candidate_capacity_registry.py` is a separate tenant candidate-portal capacity authority. A maker proposes a limit and a different checker approves/rejects it. Reservations atomically increment the approved limit in the caller transaction; exact replay is idempotent; conversion on employee admission releases the candidate seat. It is not a substitute for requisition headcount.
- `tools/eos/api/candidate_capacity_router.py` exposes the separate WILSY-only capacity maker/checker commands through canonical platform-employer IAM.
- `tools/eos/api/candidate_principal_activation_router.py` now composes issuer-proof verification, protected-profile email resolution, suspended principal/candidate membership creation, capacity reservation, encrypted activation outbox insertion, candidate-selected password setup, KMS-backed TOTP enrollment and candidate proof-of-possession activation. It is mounted in `tools/eos/api/server.py`; enrollment and provisioning remain separate maker/checker steps.
- `tools/eos/saas/hr/candidate_activation_ses_dispatch_adapter.py`, `candidate_activation_ses_worker.py` and `candidate_activation_sqs_publisher.py` provide the private outbox-to-SQS-to-SES transport boundary. The worker verifies its assumed AWS role and requires an injected protected-source resolver for current contact, consent, sender policy and HTTPS activation host. It persists only provider acceptance and acknowledges SQS only after EOS commit. The matching `candidate_activation_ses_event_ingestion.py` and `candidate_activation_ses_event_consumer.py` verify AWS account/region/assumed role, configuration-set and correlation tags, exact provider MessageId, and sender/recipient hashes before recording Delivery/Bounce/Complaint state; SQS is acknowledged only after the EOS receipt transaction commits.

- `tools/eos/saas/hr/candidate_activation_delivery_outbox.py` encrypts one-use activation tokens using AWS KMS with tenant/candidate/principal/digest encryption context. The challenge collection stores only the digest. Outbox provider acceptance is explicitly not recipient delivery; SES delivery/bounce/complaint reconciliation remains a separate provider-evidence requirement.
- `tools/eos/auth/candidate_principal_activation.py` now requires an injected encrypted outbox authority when issuing a challenge and returns only its outbox identifier, never the raw token.
- `tools/eos/saas/hr/employer_employee_admission.py` is a separate caller-owned transaction command. It requires a current signed ACCEPTED offer, approved requisition, verified staged identity binding, current candidate principal/membership/enrollment, an exact employer-entered employee record matching offer compensation and employment terms, a remaining requisition slot, and candidate-capacity conversion. It creates the employee and only the zero-permission `EMPLOYEE` role assignment, then records an immutable admission event.
- `tools/eos/api/employer_employee_admission_router.py` exposes admission only under the dedicated `platform_employer:employee_admission:create` permission and exact canonical WILSY tenant. It is mounted in `tools/eos/api/server.py`.
- The single-purpose `PLATFORM_EMPLOYEE_ADMISSION_OFFICER` role remains separately assignable. HR Manager/HR Director have distinct candidate-capacity proposal/decision grants. No assignment is created by these role definitions.

### Remaining production gates

- The new staged binding and admission modules still require targeted unit and replica-set integration tests, exact-head CI certification and security review.
- Candidate principal creation still needs a public enrollment controller that verifies a new-principal issuer proof, creates the suspended principal/credential/candidate-only membership and reserves capacity in one transaction. Existing candidate enrollment endpoints require an already active principal and are not that controller.
- MFA enrollment and activation need a candidate-specific authenticated journey; the existing activation command requires MFA already enabled while principal and membership remain suspended.
- The KMS outbox now has publisher, worker, SES transport and event-reconciliation code, but production deployment still needs actual assumed-role trust policies, SQS queues/DLQs, EventBridge rule/target wiring, KMS grants, verified SES sender/configuration set, and a production protected contact/consent/sender resolver. Synthetic event tests do not establish live AWS delivery or sender verification. No recipient-delivery claim is made.
- Candidate identity evidence staging must be exercised against real issuer trust/accreditation receipts and real signed proof; synthetic unit fixtures cannot certify issuer production.
- Admission requires employer-supplied employee source fields; the command deliberately does not infer legal name, addresses, payroll data or personal information from offer acceptance.
- No employee role grants HR, payroll, finance, administration or platform privileges. Any future employee self-service grants require a separately reviewed least-privilege permission design.

END OF WILSY OS SOVEREIGN ARTIFACT
-->
