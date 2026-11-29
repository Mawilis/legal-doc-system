# WILSY OS — Founder CIPC evidence custody operating contract

VERSION: v1.1.0-CIPC-REVIEW-AND-STAFFING-LINK-RUNBOOK  
AUTHORITY: Python EOS HR16, canonical WILSY company only  
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/docs/runbooks/hr16-founder-cipc-evidence-custody.md  
CERTIFICATION / UPDATE DATE: 2026-11-29  
CHANGELOG: v1.1.0-CIPC-REVIEW-AND-STAFFING-LINK-RUNBOOK documents the exact KMS PUT/GET verification requirement, non-Founder independent CIPC review, dual-authorized Senior Architect staffing link and unresolved real employment gates.  
CHANGELOG: v1.0.0-FOUNDER-CIPC-EVIDENCE-RUNBOOK documents protected source admission, KMS/S3 prerequisites, exact-head acceptance and absent corporate/employment gates.  
COMPLIANCE: AGENTS.md, POPIA section 19, GDPR Article 32, Companies Act section 75.  
SECURITY / PRIVACY POSTURE: Do not copy CIPC PDFs, ID numbers, contact details, access keys, or bucket/key identifiers to CI or source.  
TENANT BOUNDARY: WILSYTENANT-4CD2FZ4O only.  
AUTHORITY BOUNDARY: CIPC evidence custody does not certify current director authority or employment.  
FINANCIAL AUTHORITY BOUNDARY: No payroll, salary authorization or financial execution.

## Immutable source ownership

The API is `/api/hr/founder/corporate-evidence` (GET and multipart POST).
The separate canonical Owner IAM permissions are:

- `platform_employer:corporate_evidence:read`
- `platform_employer:corporate_evidence:upload`

Both require a current exact-tenant authenticated `tenant_owner` capacity, separately governed role assignment, and exactly one ACTIVE institutional `Founder` designation matching the principal. They are not implied by a Founder label, a director record, a file or an HR Manager/Director capacity. They grant no offer, employee or payroll command.

The writer records `UPLOAD_PENDING` in Mongo before private upload. Only an acknowledged S3 SSE-KMS `put_object` plus a verified `get_object` of identical bytes, metadata, expected KMS key, SHA-512 and length may lead to `CUSTODIED_PENDING_VERIFICATION` and one immutable transactional event. Replays require identical file, document date and kind, and return the prior receipt. A provider outage leaves the upload incomplete; the same exact idempotency key and bytes may be retried. Never treat `UPLOAD_PENDING` as uploaded or certified. Auditors must reconcile orphaned private objects and incomplete intents; do not delete without checking event and object custody.

## Required AWS admission (af-south-1)

Configure **in the Python EOS runtime only**, never client or Git:

- `AWS_REGION=af-south-1`
- `WILSY_FOUNDER_CIPC_EVIDENCE_BUCKET`: dedicated private S3 bucket
- `WILSY_FOUNDER_CIPC_EVIDENCE_KMS_KEY_ARN`: region-matched customer-managed KMS key ARN

Provision private S3 with Block Public Access, no public read policy, versioning, tested access logging, appropriate retention/legal hold, object encryption enforced at the bucket policy, lifecycle reconciliation and backup/recovery procedure. Restrict the EOS task role to `s3:PutObject` and `s3:GetObject` only on the corporate-evidence prefix, with the necessary `kms:Encrypt`, `kms:Decrypt` and data-key rights for that configured CMK. S3 GET verification is mandatory before a custody receipt; a missing read/decrypt grant must fail closed. Grant separately authorized operators the minimum read/decrypt privileges; the current HTTP API deliberately provides only redacted receipt reads and no PDF download.

CIPC documents may contain government identification numbers and residential addresses. Do not log raw upload metadata, file bytes or external identifiers. Ensure configured request-body and multipart spool limits, malware scanning, KMS audit logs, retention controls and staff access reviews before a real person's PDF is admitted. The current 8 MiB handler limit alone is not the complete infrastructure admission gate.

## Browser evidence journey

1. Confirm clean exact-head PR certification including `WILSY HR16 Founder Corporate Evidence Certification` (backend, client and production build) and Repository Integrity.
2. Confirm KMS, bucket and assigned permission in the running EOS tenant, without disclosing keys.
3. In Owner capacity open Headquarters → HR & People → Founder appointment readiness.
4. Verify exact Senior Architect Organization approval and approved headcount separately; absence must remain absent.
5. Upload the original CIPC CoR14.3 as *historical* company registration evidence, with its actual issue date. Do not upload to GitHub.
6. Verify EOS returns a single `CUSTODIED_PENDING_VERIFICATION` receipt and displays it after refresh; check duplicate/replay and different-bytes conflict.
7. Verify current directorship remains **unverified**, even after custody, until separately authorized official CIPC disclosure authenticity/standing verification is implemented and certified.
8. Confirm a foreign tenant, inactive Founder, HR Manager/Director capacity or Owner without separately assigned permission is rejected.

## Independently reviewed current CIPC disclosure

A distinct authenticated HR Director with a separately assigned `platform_employer:corporate_evidence:review` capability, different **actual principal** from the Founder, may inspect the independently obtained current official CIPC disclosure. EOS exposes a redacted review queue at `/api/hr/founder/corporate-evidence/review-queue`. Review is registered at `/api/hr/founder/corporate-evidence/{evidence_id}/independent-review` with an attributable official reference, factual reason and idempotency key. The certificate must be custodied as `CIPC_CURRENT_DISCLOSURE` and no more than 30 days old.

This creates the audit state `INDEPENDENT_REVIEW_RECORDED`, **not** `current_director_verified=true`. It is not a trusted official CIPC API response or biometric/government-identity proof. The Founder's own principal switching to HR Director remains prohibited. The reviewer must check the official CIPC source independently, and signing or asserting corporate/employment authority still requires verified legal evidence and identity binding.

## Approved Senior Architect staffing link

The existing separately authorized Owner Organization and Headcount operations compose at `/api/hr/founder/appointment-links`. POST demands one approved Senior Architect `POSITION` record, one approved same-department Senior Architect requisition, current source revisions, effective position capacity and an explicitly acknowledged Owner compensating reason. EOS stores an immutable transactional event, and GET marks stale source revisions as `SOURCE_CHANGED`. A text title match on its own is insufficient. A record of this link is neither employment admission nor an offer or IAM grant. The caller's existing Owner role must still hold both current permissions and unique active Founder designation.

## Employment not yet admitted

Current CIPC evidence alone does not establish whether the named person is currently a director, shareholder or employee. An authorized contemporary CIPC disclosure, privacy-protected person-to-principal identity proof, Senior Architect organizational position and approved requisition are separate prerequisites.

The existing hiring service deliberately rejects offer acceptance before independent candidate proofing; the current employee HTTP source is read-only. No employment entity, IAM grant or payroll activity may be created by the Founder readiness surface or corporate evidence upload. Before legitimate employment admission, separately implement and certify:

- Current CIPC corporate-director verification with auditable independent evidence, including conflict-of-interest disclosures and lawful related-party approval when applicable.
- The source-linked approved Senior Architect Organization position and headcount; title-string equality is not a position-to-requisition relationship.
- Candidate identity binding to the **existing** Global Principal without creating another principal or treating MFA as legal-identity proof.
- Legally authorized employment contract, role/compensation approval, verified acceptance, immutable events and current authorization.
- One employee relation and position assignment created through governed, tenant-isolated admission with exact person/principal/offer links, CAS and replay protections.
- No IAM changes without a separately approved IAM command; payroll input only after verified employment and governed finance setup.

**Exit criterion:** Browser demonstrates authenticated proof → role and headcount → corporate/offer approvals → accepted agreement → admitted employee → verified persisted readback, while Owner capacity and all existing roles remain unchanged. Until then mark **employment not verified**, PR draft.

<!-- ARTIFACT: docs/runbooks/hr16-founder-cipc-evidence-custody.md -->
<!-- VERSION: v1.1.0-CIPC-REVIEW-AND-STAFFING-LINK-RUNBOOK -->
<!-- AUTHORITY BOUNDARY: Separate IAM, identity and employment decisions remain mandatory. -->
<!-- TENANT POSTURE: Canonical WILSY only, no customer grant. -->
<!-- FAIL-CLOSED POSTURE: No document custody or corporate standing inferred from client uploads. -->
<!-- FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively. -->
<!-- END OF WILSY OS SOVEREIGN ARTIFACT -->
