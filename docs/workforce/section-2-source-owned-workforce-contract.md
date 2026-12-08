# WILSY OS §2 — Source-Owned Workforce Execution Contract

TITLE: WILSY OS §2 Full Product Workforce Surface Contract
VERSION: v1.0.0-P0-THIRTEEN-SURFACE-EXECUTION-MAP
AUTHORITY: Existing EOS source modules, IAM, source events and independent forensic readback
EPITOME: Every human action across WILSY becomes executable source-owned EOS work; My Work is only its authorized projection.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/docs/workforce/section-2-source-owned-workforce-contract.md
COLLABORATION / OWNERSHIP: Headquarters, People, Sales, CRM, Billing, POS, Legal, Finance, AI, Analytics, Security, Customer Success and My Work.
CERTIFICATION / UPDATE DATE: 2026-12-04
CHANGELOG: v1.0.0-P0-THIRTEEN-SURFACE-EXECUTION-MAP defines the actual thirteen-surface acceptance gates and separates identified source work from proposed event emitters.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
SECURITY / PRIVACY POSTURE: No customer data, authorization grants, signing, external provider state or invented completion.
TENANT BOUNDARY: Exact tenant and authenticated acting principal, including every source lookup and replay.
AUTHORITY BOUNDARY: Each source owns its command, assignment and event history; My Work cannot grant or mutate source authority.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS alone governs financial execution truth.

## Constitutional execution model

**Workforce is not HR.** Workforce comprises every authorized human operation across the company. A dashboard, registry or count is not a workforce integration. A module qualifies only with durable and independently verified **work_type**, **source event**, **owner/approver edge**, and **source completion event**, with seven evidence gates satisfied.

```text
source business event (never UI inference)
  -> source-owned work emission (unique tenant + source event + work_type)
  -> current entitlement and actor/recipient IAM admission
  -> source-revision / assignment-currentness / source idempotency
  -> My Work principal-indexed projection (read only)
  -> human command at original owning module
  -> immutable source transition and independent completion readback
  -> updated My Work + Headquarters/Approvals projections
```

No cross-module universal task store is authorized. A shared work-type *vocabulary* and indexed projection is not a grant of mutation or a new private todo table.

## Thirteen surfaces: event-to-action acceptance map

The examples below are **required engineering targets** unless specifically identified as existing repository functionality. They are **not** proof of live production execution.

| Surface | Proposed/identified work_type | Source business event to inspect | Owner / decision authority | Completion evidence |
|---|---|---|---|---|
| Headquarters | `ORG_CHANGE_REVIEW` | department, policy or trust-root submission | active authorized Founder/independent checker | governed approve/reject decision readback |
| People / HR | `HR_OFFER_DECISION` | approved requisition -> governed offer submitted | HR Director/authorized independent checker | offer decision and separate legal acceptance evidence |
| My Work / Work | **no independent business work_type** | typed sources from all modules | exact authenticated assignee | original owning source's terminal transition |
| Sales | `SALES_LEAD_FOLLOW_UP` **implemented as source work type** | canonical CRM lead-created event | current lead/task owner | CRM COMPLETE audit actor, timestamp, before/after, SHA3-512 |
| CRM | `CRM_ACCOUNT_ACTION` | activity due/escalation | exact current assigned principal | CRM source work completion audit |
| Billing | `BILLING_DISPUTE_RESOLUTION` | registered dispute on governed invoice | collector/reviewer with current Billing IAM | dispute case resolution source event; financial ledger remains independent |
| POS | `POS_REFUND_APPROVAL` | refund exceeds authorized operator threshold | independently authorized shift supervisor | POS approval/rejection, not assumed bank refund/settlement |
| Legal Ops | `LEGAL_OBLIGATION_REVIEW` | matter deadline or contract review submitted | assigned authorized legal principal | legally governed matter work event with protected evidence |
| Finance | `FINANCE_BUDGET_EXCEPTION` | budget allocation exception submitted | independent financial approver | persisted approval decision only; no inferred payment |
| AI / Intelligence Dock | `AI_ARTIFACT_REVIEW` | generated candidate artifact offered to a human | original work owner | accept/discard and source-bound artifact digest |
| Analytics / Reports | `ANALYTICS_EXCEPTION_INVESTIGATION` | versioned anomaly confirmed by governed source | source-assigned analyst | investigation outcome linked to anomaly revision |
| Security & Risk | `SECURITY_CORRECTIVE_ACTION` | authorized incident triage or access review | independent incident owner/reviewer | corrective-action closure with immutable event and security source reread |
| Customer Success | `CUSTOMER_RETENTION_INTERVENTION` | source-verified churn/renewal risk | current account success owner | retained outcome, escalation or governed closure event |

**Status of the table:** A proposed name is not an implemented permission, persisted event or production achievement. The Sales lead creation/follow-up emission path exists in PR #480; source-native module workflows must be inspected and individually certified before claiming the other rows are executable.

## Mandatory engineering interrogation per module

1. **What work_type was actually persisted?** Identify canonical source model, identity, unique index and source revision.
2. **Which persisted domain event emitted it?** Identify source event ID, version, idempotency coordinate, atomic transaction or durable outbox.
3. **Who is currently authorized to act?** Prove exact tenant, active worker/approver capacity, product entitlement, revocation/currentness and effective assignment lineage.
4. **Which source transition completes it?** Show actor, action reason, source CAS, immutable before/after audit and independent authenticated readback.

Missing any answer means **NOT WORKFORCE INTEGRATED**. A UI button, generic task label, seed, mock or independently unverified screenshot cannot fill the gap.

## Seven forensic acceptance gates

All applicable source-owning flows must prove, for the **same exact tenant, principal, business model, work ID and source revision**:

1. `AUTHENTICATED_TENANT_WORKFORCE`
2. `EFFECTIVE_CAPACITY_IAM`
3. `CANONICAL_EOS_WORK`
4. `OWNER_EXECUTE_EVIDENCE_SUBMIT`
5. `INDEPENDENT_GOVERNED_DECISION`
6. `PERSISTED_OUTCOME_AUDIT`
7. `REVOCATION_FREEZE_HISTORY`

Four independently sourced records are mandatory: `DOMAIN_EMISSION_EVENT` (`WORK_EMITTED`), `CANONICAL_WORK_ITEM` (`COMPLETED`), `AUTHENTICATED_OWNER_EDGE` (`OWNER_ASSIGNED`), `AUTHORITATIVE_COMPLETION_EVENT` (`WORK_COMPLETED`). Source events must have nonregressing revisions and gate readbacks must postdate actual completion.

The existing **pure contract** at `tools/eos/workspaces/domain/workforce_module_emission_contract.py` rejects malformed/incomplete attestations; it does **not**, by itself, fetch a real authenticated MongoDB source snapshot or certify 13 surfaces. Live source execution and independent evidence retrieval are additional release responsibilities.

## Source-native execution priorities

**P0 source ingress:** Audit every Lead create/import/webhook/API path. The new atomic Sales intake route is not proof that older Node intake paths emit work. Never silently issue an ungoverned second write after lead persistence.

**P0 Billing / POS / Security:** Locate canonical original domain events, decision policy, actual IAM and durable source completion. Build distinct transactional emitters and tests behind those exact authorities; do not call CRM work_create to impersonate a Billing/POS/Security decision.

**P1 Analytics / Customer Success:** Introduce confirmed, versioned exception/retention events, owner assignment, outcome commands and independent readback. AI suggestions may only attach proposed artifacts to authorized existing `work_id` until a human accepts or discards them.

**Universal projection:** Principal-indexed source reads before limit, consistent queues across HQ and My Work, no foreign assignment leakage, no invented terminal events, source CAS for any command and revoked worker denial.

**Release:** Exact-head CI and no-skips; live transactional Mongo; signed/immutable source evidence where applicable; authenticated deployed browser under real capacities; external-provider delivery/acknowledgment only where independently observed. Keep draft until accepted.

## Certification classification

- **SOURCE_COMMITTED** means GitHub contains code, not that tests passed.
- **EXACT_HEAD_TESTED** means a reported success for the current commit, not deployment.
- **AUTHENTICATED_SOURCE_ACCEPTED** means real principal, real source and persisted outcome were independently read back.
- **PRODUCTION_CERTIFIED** requires all relevant current-source, runtime, provider and forensic gates.

No optimistic status promotion from a previous head or another module.

---
ARTIFACT: docs/workforce/section-2-source-owned-workforce-contract.md
VERSION: v1.0.0-P0-THIRTEEN-SURFACE-EXECUTION-MAP
AUTHORITY BOUNDARY: Planning/acceptance document only; never grants source authority.
TENANT POSTURE: Exact authenticated tenant and principal required on execution.
FAIL-CLOSED POSTURE: Missing work/emission/owner/completion/evidence means not integrated.
FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
END OF WILSY OS SOVEREIGN ARTIFACT
