# WILSY OS — Founder CIPC evidence custody operating contract

VERSION: v1.0.0-FOUNDER-CIPC-EVIDENCE-RUNBOOK  
AUTHORITY: Python EOS HR16, canonical WILSY company only  
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/docs/runbooks/hr16-founder-cipc-evidence-custody.md  
CERTIFICATION / UPDATE DATE: 2026-11-29  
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

The writer records `UPLOAD_PENDING` in Mongo before private upload. Only an acknowledged S3 SSE-KMS `put_object` may lead to `CUSTODIED_PENDING_VERIFICATION` and one immutable transactional event. Replays require identical file, document date and kind, and return the prior receipt. A provider outage leaves the upload incomplete; the same exact idempotency key and bytes may be retried. Never treat `UPLOAD_PENDING` as uploaded or certified. Auditors must reconcile orphaned private objects and incomplete intents; do not delete without checking event and object custody.

## Required AWS admission (af-south-1)

Configure **in the Python EOS runtime only**, never client or Git:

- `AWS_REGION=af-south-1`
- `WILSY_FOUNDER_CIPC_EVIDENCE_BUCKET`: dedicated private S3 bucket
- `WILSY_FOUNDER_CIPC_EVIDENCE_KMS_KEY_ARN`: region-matched customer-managed KMS key ARN

Provision private S3 with Block Public Access, no public read policy, versioning, tested access logging, appropriate retention/legal hold, object encryption enforced at the bucket policy, lifecycle reconciliation and backup/recovery procedure. Restrict the EOS task role to `s3:PutObject` only on the corporate-evidence prefix and `kms:Encrypt`/data-key permission for the configured CMK. Grant separately authorized operators the minimum read/decrypt privileges; the current HTTP API deliberately provides only redacted receipt reads and no PDF download.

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
<!-- VERSION: v1.0.0-FOUNDER-CIPC-EVIDENCE-RUNBOOK -->
<!-- AUTHORITY BOUNDARY: Separate IAM, identity and employment decisions remain mandatory. -->
<!-- TENANT POSTURE: Canonical WILSY only, no customer grant. -->
<!-- FAIL-CLOSED POSTURE: No document custody or corporate standing inferred from client uploads. -->
<!-- FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively. -->
<!-- END OF WILSY OS SOVEREIGN ARTIFACT -->
