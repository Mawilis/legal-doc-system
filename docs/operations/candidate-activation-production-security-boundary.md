# TITLE: WILSY Candidate Activation Production Security Boundary
# VERSION: v1.0.1-CANDIDATE-ACTIVATION-PRODUCTION-SECURITY-BOUNDARY
# AUTHORITY: WILSY EOS Core Governance; source design and evidence register only.
# EPITOME: Record the KMS, IAM, queue, task-runtime, SES and independent issuer gates for candidate activation delivery.
# ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/docs/operations/candidate-activation-production-security-boundary.md
# COLLABORATION / OWNERSHIP: WILSY EOS platform, HR candidate activation, AWS security and operations owners.
# CERTIFICATION / UPDATE DATE: 2026-12-24.
# CHANGELOG: v1.0.1-CANDIDATE-ACTIVATION-PRODUCTION-SECURITY-BOUNDARY distinguishes EOS API encryption from publisher transport, records the production task-entrypoint gate, and documents exact external evidence boundaries.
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
- A dedicated outbound dispatch queue and DLQ, separate from the inbound SES event queue, with SSE-SQS, a five-minute visibility timeout, fourteen-day retention and redrive after five receives.\n- A publisher ECS task role with SQS `SendMessage` to that dispatch queue and no KMS permission.
- A worker ECS task role with SQS consume/acknowledgement, KMS `Decrypt` only, and SES send permission scoped to the `wilsyos.co.za` identity.
- Purpose restriction on KMS operations through encryption context `purpose=WILSY_CANDIDATE_ACTIVATION`.
- ECS task service trust constrained to the approved AWS account and ECS service ARN namespace.
- No ECS service, task definition, task launch, email send, or candidate activation.

The outbox implementation supplies additional per-record context (tenant, candidate, principal and challenge digest). The EOS API task role performs KMS Encrypt because the EOS API creates and persists the encrypted outbox record. The publisher role is deliberately SQS SendMessage only; it transports the tenant ID and opaque outbox ID, never challenge material. The worker role performs KMS Decrypt. The KMS/IAM policy enforces the stable purpose key without hard-coding tenant record values into IAM. Application code remains responsible for exact record-level context matching and tenant authorization.

## Runtime integration contract

The existing source foundation `infra/aws/eos-production-ecs-foundation.yaml` defines the production cluster and separate general EOS API task/execution roles, but the live account inventory currently shows only the MWT12 non-production cluster/service and non-production task roles. Do not attach candidate-activation permissions to the non-production task role.

Before creating production task definitions:

1. Confirm the production cluster, VPC/subnets, security groups, durable database connectivity and secrets.
2. Supply a separately governed key-administrator role ARN.
3. Deploy this security-boundary stack only after cfn-lint, cfn-guard, template tests and change-set review pass.
4. Implement and test explicit publisher and worker process entrypoints first. The current repository exposes Python worker/publisher classes but no verified production container command/entrypoint contract. Do not invent a `python -m` command or register task definitions until that is source-owned and tested.\n5. Create separate publisher and worker task definitions referencing the exact role ARNs output by this stack.
6. Give the ECS execution role only the required image-pull, log and explicitly approved secret-injection permissions; it receives no KMS data-plane permission.
7. Verify each task's STS identity from inside the actual production task before any provider action.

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
| Source KMS/role/dispatch queue template | Added; duplicate block removed; CloudFormation syntax validation pending rerun |
| Source boundary tests | Added; CI pending |
| Production deployment | Not deployed |
| Production ECS task runtime | Not present; worker/publisher process entrypoints still need source implementation |
| Dedicated key administrator ARN | Not supplied/verified |
| EventBridge-to-SQS synthetic receipt | Not proven |
| SES public DNS verification | Pending domain purchase |
| SES production sending access | Disabled |
| Independent issuer accreditation | External evidence required |

This document is a source design and evidence register, not proof of deployed resources or production certification.


<!-- ARTIFACT: docs/operations/candidate-activation-production-security-boundary.md
VERSION: v1.0.1-CANDIDATE-ACTIVATION-PRODUCTION-SECURITY-BOUNDARY
AUTHORITY BOUNDARY: Source design and evidence register only; no deployment authority.
TENANT POSTURE: Tenant authorization remains EOS-owned; no candidate or employee state is changed.
FAIL-CLOSED POSTURE: Production deployment and delivery remain blocked pending independent evidence.
FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS remains exclusive.
END OF WILSY OS SOVEREIGN ARTIFACT -->
