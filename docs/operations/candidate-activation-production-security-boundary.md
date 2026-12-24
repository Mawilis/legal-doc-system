# TITLE: WILSY Candidate Activation Production Security Boundary
# VERSION: v1.0.5-CANDIDATE-ACTIVATION-PRODUCTION-SECURITY-BOUNDARY
# AUTHORITY: WILSY EOS Core Governance; source design and evidence register only.
# EPITOME: Record the KMS, IAM, queue, task-runtime, SES and independent issuer gates for candidate activation delivery.
# ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/docs/operations/candidate-activation-production-security-boundary.md
# COLLABORATION / OWNERSHIP: WILSY EOS platform, HR candidate activation, AWS security and operations owners.
# CERTIFICATION / UPDATE DATE: 2026-12-24.
# CHANGELOG: v1.0.5-CANDIDATE-ACTIVATION-PRODUCTION-SECURITY-BOUNDARY wires required notice authority into provisioning, encrypts the complete recipient/challenge/authority envelope, and adds worker pre-send authority revalidation; v1.0.3-CANDIDATE-ACTIVATION-PRODUCTION-SECURITY-BOUNDARY removes Markdown trailing whitespace identified by exact-diff CI; v1.0.2-CANDIDATE-ACTIVATION-PRODUCTION-SECURITY-BOUNDARY records the publisher process and optional task definition, conditional EOS API key injection, and the still-blocked protected contact resolver; v1.0.1-CANDIDATE-ACTIVATION-PRODUCTION-SECURITY-BOUNDARY distinguishes EOS API encryption from publisher transport and documents external evidence boundaries.
# COMPLIANCE: POPIA section 19; GDPR Article 32; AWS IAM/KMS/SQS/SES least privilege.
# SECURITY / PRIVACY POSTURE: No production resources deployed, email sent, candidate activated or personal data copied into queue payloads.
# TENANT BOUNDARY: Candidate activation remains tenant-scoped and EOS-authorized; queue messages carry only tenant and opaque outbox identifiers.
# AUTHORITY BOUNDARY: Infrastructure transport roles do not admit candidates, issue identities, or prove delivery.
# FINANCIAL AUTHORITY BOUNDARY: No financial execution, payment, settlement or accounting authority.
# FAIL-CLOSED POSTURE: Missing production dependencies, independent approvals or provider evidence block deployment and activation.
# Candidate activation production KMS and workload identity boundary

**Status:** source definition added for review; not deployed.
**Scope:** AWS account `121014832643`, region `af-south-1`, WILSY OS identity `wilsyos.co.za`.
**Explicit exclusions:** corporate `wilsy.co.za`, local-development identities, HR20 evidence keys, candidate admission, and email delivery.

## Design

`infra/aws/candidate-activation-kms-roles.yaml` defines:

- A dedicated symmetric KMS key with automatic rotation, a retained deletion posture, and alias `alias/wilsy/production/candidate-activation`.
- A separately supplied key-administrator role. The administrator is not either workload.
- A dedicated outbound dispatch queue and DLQ, separate from the inbound SES event queue, with SSE-SQS, a five-minute visibility timeout, fourteen-day retention and redrive after five receives.
- A publisher ECS task role with SQS `SendMessage` to that dispatch queue and no KMS permission.
- A worker ECS task role with SQS consume/acknowledgement, KMS `Decrypt` only, and SES send permission scoped to the `wilsyos.co.za` identity.
- Purpose restriction on KMS operations through encryption context `purpose=WILSY_CANDIDATE_ACTIVATION`.
- ECS task service trust constrained to the approved AWS account and ECS service ARN namespace.
- The separate `infra/aws/eos-production-ecs-foundation.yaml` can conditionally register an API task definition with the activation KMS key ARN and a one-shot publisher task definition. Neither is launched by CloudFormation.

The outbox implementation supplies additional per-record context (tenant, candidate, principal and challenge digest). The EOS API task role performs KMS Encrypt because the EOS API creates and persists the encrypted outbox record. The publisher role is deliberately SQS SendMessage only; it transports the tenant ID and opaque outbox ID, never challenge material. The worker role performs KMS Decrypt. The KMS/IAM policy enforces the stable purpose key without hard-coding tenant record values into IAM. Application code remains responsible for exact record-level context matching and tenant authorization.

## Runtime integration contract

The existing source foundation defines the production cluster, EOS API task/execution roles and API task definition. The live account inventory still shows only the MWT12 non-production cluster/service and non-production task roles; no production cluster or task runtime is deployed. Do not attach candidate-activation permissions to the non-production task role.

Before creating production task definitions:

1. Confirm the production cluster, VPC/subnets, security groups, durable database connectivity and secrets.
2. Supply a separately governed key-administrator role ARN.
3. Deploy this security-boundary stack only after cfn-lint, cfn-guard, template tests and change-set review pass.
4. The publisher process entrypoint is now source-owned at `tools/eos/saas/hr/candidate_activation_publisher_runtime.py`. It verifies the exact STS role before opening MongoDB and performs one bounded publish pass. Its optional Fargate task definition is source-wired in the production foundation and remains inactive until the exact KMS key, publisher role, queue URL, image digest, secrets and network dependencies are supplied.
5. The worker does not receive or decrypt the applicant-profile KMS key and does not require a caller-supplied profile resolver. The recipient and challenge are delivered only inside the encrypted activation notice envelope. The purpose-specific authorization record binds the recipient digest to a verified contact-source reference; the worker re-reads that record and the sender policy in the same pre-send snapshot transaction. Interview-contact consent is not reused.
6. Deploy the security-boundary stack only after cfn-lint, cfn-guard, template tests, key-administrator verification and change-set review pass. Then update the foundation with the exact activation KMS key ARN, publisher role ARN and queue URL. CloudFormation registers definitions only; it does not launch tasks.
7. Give the ECS execution role only the required image-pull, log and approved MongoDB secret-injection permissions; it receives no KMS data-plane permission. Verify each task's STS identity from inside the actual production task before any provider action.

## Purpose-specific notice authority

The source now includes `tools/eos/saas/hr/candidate_activation_notice_authority.py`, a read-only resolver for two separately versioned, tenant-bound records:

- An authorization whose purpose is exactly `CANDIDATE_ACCOUNT_ACTIVATION`, bound to tenant, candidate, principal and protected profile reference. It requires a recorded legal-basis value, evidence reference, authorizing actor, validity interval and non-revoked ACTIVE state. This registry does not select or infer the legal basis.
- A sender policy requiring an explicitly recorded sender address, SES identity ARN, configuration set, activation hostname, approval evidence, verified identity and verified approval, plus its own validity interval and revocation state. The implementation accepts only the WILSY OS `wilsyos.co.za` identity boundary; it does not create a sender record or invent a sender address.

The accompanying synthetic unit tests cover missing source, revoked/expired/mismatched authorization, and inactive/unverified/expired or domain-mismatched sender policy. They do not establish that a production authorization or sender policy exists.

**Source integration now exists; exact-head certification remains pending.** The provisioning request requires authorization and sender-policy IDs plus versions, and the API resolves them against current tenant/candidate/principal/profile bindings before provisioning. It reads the protected profile under the existing API authority and passes the recipient with the resolved authority into the challenge issuance transaction. The outbox KMS-encrypts one envelope containing recipient, challenge, profile reference, authorization and sender-policy references/versions, legal-basis evidence reference, sender identity, configuration set and activation hostname.

The worker decrypts only this envelope with the dedicated candidate-activation key; it has no applicant-profile key permission and does not read/decrypt the protected applicant profile. Immediately before SES, it re-resolves current authorization and sender policy and compares the injected current contact-source verification with the encrypted recipient and authority bindings. Missing, revoked, expired, tenant/candidate/principal/profile/policy mismatch or sender verification failure exits before the SES adapter is called. Interview-contact consent is not reused as activation authorization.

The source does not create legal-basis or sender-policy records. Production sending remains denied until independently governed authorization and sender-policy records exist, SES identity/DKIM and production access are verified, and an explicitly authorized test recipient is approved.

## Queue and event route

The existing inbound SES event queue/configuration-set/EventBridge route is configured in AWS. It is deliberately separate from the new outbound activation dispatch queue and DLQ defined by this template. A synthetic EventBridge probe has not produced a confirmed SQS receipt. Required test sequence remains:

1. Publish a synthetic EventBridge event matching the exact SES event pattern.
2. Read the exact queue and confirm one matching message arrives.
3. Verify message attributes and event type without treating the synthetic event as a real SES delivery.
4. Verify DLQ redrive with a dedicated disposable test message and controlled receive count.
5. Confirm queue policy denies principals other than the exact EventBridge rule.
6. Record event correlation and idempotency readback; do not change candidate or employee state from a provider event alone.

## SES delivery gate

The SES identity `wilsyos.co.za` is associated with the candidate-activation configuration set, but public DNS verification is pending and SES production sending access is disabled. No email may be sent until both gates are independently verified and an explicitly authorized test recipient is supplied.

## Issuer accreditation boundary

A database trust record or a self-issued WILSY record is not independent accreditation. Close this gate only with independently verifiable issuer evidence: legal issuer identity, accreditation/authorization register or regulator evidence, current validity and scope, verification source, and a recorded independent verification result. If the issuer is not on a public register, obtain verifiable primary evidence directly from the issuing authority and record the verification method. Do not fabricate an issuer, credential, status, or accreditation result.

## Current evidence

| Gate | State |
|---|---|
| Source KMS/role/dispatch queue template | Added; single canonical template; AWS CloudFormation ValidateTemplate passed |
| Source boundary tests | Added/updated; exact-head CI pending |
| Production deployment | Not deployed |
| Publisher process entrypoint | Added; not yet executed in ECS |
| Publisher task definition | Conditionally wired in source; not registered in AWS |
| Purpose-specific authorization/sender-policy resolver | Wired into API and worker pre-send path; synthetic tests added; exact-head CI pending |\n| Encrypted recipient/notice envelope | Source implemented; complete envelope KMS-encrypted in outbox; exact-head tests pending |\n| Worker pre-send authority revalidation | Source implemented; exact-head tests pending; no production SES call authorized |\n| Worker process entrypoint | Outstanding; worker class resolves recipient/contact binding from the encrypted envelope and current authorization record, with no applicant-profile decrypt access |
| Dedicated key administrator ARN | Not supplied/verified |
| EventBridge-to-SQS synthetic receipt | Not proven |
| SES public DNS verification | Pending domain purchase |
| SES production sending access | Disabled |
| Independent issuer accreditation | External evidence required |

This document is a source design and evidence register, not proof of deployed resources or production certification.


<!-- ARTIFACT: docs/operations/candidate-activation-production-security-boundary.md
VERSION: v1.0.4-CANDIDATE-ACTIVATION-PRODUCTION-SECURITY-BOUNDARY
AUTHORITY BOUNDARY: Source design and evidence register only; no deployment authority.
TENANT POSTURE: Tenant authorization remains EOS-owned; no candidate or employee state is changed.
FAIL-CLOSED POSTURE: Production deployment and delivery remain blocked pending independent evidence.
FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS remains exclusive.
END OF WILSY OS SOVEREIGN ARTIFACT -->
