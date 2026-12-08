# WILSY OS - SOVEREIGN CODEX GOVERNANCE CONTRACT

TITLE: WILSY OS Sovereign Codex Governance Contract
EPITOME: Institutional source, authority, lifecycle, semantic status and certification mandate for the whole repository.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/AGENTS.md
COLLABORATION / OWNERSHIP: WILSY OS sovereign repository governance; applies to all business modules and delivery agents.
CERTIFICATION / UPDATE DATE: 2026-12-08
CHANGELOG: v1.4.0-SEMANTIC-STATUS-TEXT-ENFORCEMENT makes the companion status colour/text contract mandatory before any state-bearing UI change; routine statuses must be visible in semantic foreground text, not buried in banners.\nHISTORICAL CHANGELOG: v1.3.0-SEMANTIC-STATUS-OPERATING-CONSTITUTION mandates source-backed accessible state colors, independent mixed truth, compact interaction and exact-head UI tests.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
SECURITY / PRIVACY POSTURE: Fail-closed; no fabricated authority, employee status or evidence verification.
TENANT BOUNDARY: All tenant-scoped sources and mutations remain explicitly authorized.
AUTHORITY BOUNDARY: UI semantics do not alter EOS IAM or maker-checker policies.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.

VERSION: v1.4.0-SEMANTIC-STATUS-TEXT-ENFORCEMENT
AUTHORITY: Wilsy OS Core Governance
SCOPE: Entire repository tree rooted at this file
STATUS: MANDATORY / FAIL-CLOSED
CANONICAL REPOSITORY: /Users/wilsonkhanyezi/legal-doc-system

===============================================================================
1. ABSOLUTE GOVERNANCE RULE
===============================================================================

Every file created, modified, rewritten, certified, migrated, or otherwise
touched by Codex inside this repository is an institutional artifact.

This contract applies automatically.

The user MUST NOT be required to repeat these rules in individual prompts.

Task-specific instructions may add stricter requirements but MUST NOT silently
weaken this contract.

If a requested change conflicts with this contract, Codex MUST identify the
conflict and fail closed.

===============================================================================
2. FORENSIC PREFLIGHT BEFORE ANY FILE CHANGE
===============================================================================

Before authoring or modifying a file, Codex MUST perform bounded relationship
discovery and establish the primary file, dependencies, callers, consumers,
persisted schemas, tests, transaction/session boundaries, tenant-isolation
implications, financial-authority implications, evidence surfaces, and blast
radius.

Codex MUST establish a connection matrix before editing.

===============================================================================
3. ONE PRIMARY FILE PER CERTIFIED DELIVERY
===============================================================================

Unless the user explicitly authorizes otherwise:

- modify exactly ONE primary file per certified delivery;
- related files are READ-ONLY;
- do not opportunistically modify unrelated files;
- do not modify server/manifest.txt;
- do not weaken tests merely to make production behavior pass;
- do not modify production merely to satisfy a defective test.

===============================================================================
4. FULL-FILE AUTHORING CONTRACT
===============================================================================

For a certified Wilsy OS source-file update:

- perform a full-file overwrite;
- preserve verified runtime semantics unless explicitly changing them;
- do not leave partial structural migrations;
- do not leave structural debt;
- do not use fragments unless explicitly authorized;
- do not leave TODO, FIXME, placeholders, or stubs.

Existing structural noncompliance is NOT grandfathered.

===============================================================================
5. MANDATORY SOVEREIGN SOURCE-FILE HEADER
===============================================================================

Every Wilsy OS production source file created or structurally certified MUST
contain a sovereign module header containing, where relevant:

TITLE
VERSION
AUTHORITY
EPITOME
ABSOLUTE CANONICAL PATH
COLLABORATION / OWNERSHIP
CERTIFICATION OR UPDATE DATE
CHANGELOG
COMPLIANCE
SECURITY / PRIVACY POSTURE
TENANT BOUNDARY
AUTHORITY BOUNDARY
FINANCIAL AUTHORITY BOUNDARY

A one-line module description is NOT sufficient.

===============================================================================
6. MANDATORY SOVEREIGN END SEAL
===============================================================================

Every Wilsy OS production source file created or structurally certified MUST
end with an explicit non-runtime sovereign artifact seal containing:

ARTIFACT
VERSION
AUTHORITY BOUNDARY
TENANT POSTURE, where relevant
FAIL-CLOSED POSTURE
FINANCIAL EXECUTION AUTHORITY, where relevant
END OF WILSY OS SOVEREIGN ARTIFACT

ABSENCE OF THE END SEAL IS A CERTIFICATION FAILURE.

===============================================================================
7. VERSIONING AND CHANGELOG
===============================================================================

Every certified behavioral or structural change MUST receive an appropriate
semantic version increment.

The sovereign header version, current changelog version, and sovereign end-seal
version MUST agree exactly.

A version mismatch is a certification failure.

===============================================================================
8. PUBLIC API DOCUMENTATION
===============================================================================

Every exported or public class, exception, enum, dataclass, result object,
function, registry method, and service method must have accurate institutional
documentation covering relevant authority, tenant scope, mutation semantics,
idempotency semantics, transaction ownership, fail-closed behavior, and
financial boundary.

===============================================================================
9. FAIL-CLOSED ENGINEERING
===============================================================================

No TODO, FIXME, placeholder, stub, arbitrary exception swallowing, silent
integrity downgrade, invented persisted truth, invented execution truth, or
invented settlement truth.

Structured errors are mandatory at institutional boundaries.

===============================================================================
10. TENANT ISOLATION
===============================================================================

Every persistence lookup, mutation, replay reconciliation, receipt lookup,
authorization lookup, projection, and conflict classification MUST preserve
tenant scope.

Cross-tenant absence MUST NOT disclose another tenant's existence.

Tenant isolation aligns with POPIA section 19, GDPR Article 32, and SOC 2 CC7.2.

===============================================================================
11. FINANCIAL AUTHORITY CONSTITUTION
===============================================================================

APPROVED != RELEASE AUTHORIZED != EXECUTED != SETTLED

Approval is not release authorization.
Release authorization is not execution.
Execution is not settlement.
Settlement is not inferred from authorization or execution attempts.

Kennel EOS is the exclusive financial execution authority.

No non-Kennel component may invent bank execution truth, provider execution
truth, payment destination truth, settlement truth, paid truth, or settled
truth.

===============================================================================
12. ACCOUNTS PAYABLE SEMANTIC CONTRACT
===============================================================================

Canonical AP chain:

Vendor
-> VendorBill
-> Approval
-> Release Authorization
-> Kennel EOS Execution Truth
-> Settlement Allocation

Canonical payable entity: VendorBill
Canonical payable identifier: payable_id

Release authorization is immutable authority or reservation evidence and does
not move money, prove a payment destination, mark paid/settled state, or
decrement settlement/outstanding truth.

===============================================================================
13. CRYPTOGRAPHIC EVIDENCE
===============================================================================

For financial, forensic, command, authorization, and certification evidence:

- SHA3-512 is preferred;
- canonical serialization MUST be deterministic;
- fingerprints MUST cover the defined semantic payload;
- intentionally excluded metadata MUST be documented;
- cryptographic claims MUST NOT exceed implementation truth.

===============================================================================
14. DATABASE AND TRANSACTION CONTRACT
===============================================================================

Financial persistence SHOULD use majority write concern, journaling, majority
read concern, deterministic unique indexes, and caller-owned transaction/session
boundaries where applicable.

Session parameters MUST propagate through all participating reads and writes.

Where MongoDB transient transaction retry is required for correctness, the
WHOLE transaction MUST restart from fresh state.

===============================================================================
15. IDEMPOTENCY
===============================================================================

Where a surface promises durable idempotency:

same idempotency key
+ same canonical command fingerprint
= exact replay

Same idempotency key + different canonical command fingerprint MUST fail closed.

Durable command evidence outranks inference from coincidentally equal state.

===============================================================================
16. TEST GOVERNANCE
===============================================================================

Do not weaken a test merely because a real system produced an unexpected
result.

First classify a failure as production defect, test defect, environment defect,
or contract ambiguity.

Concurrency tests SHOULD use deterministic synchronization primitives rather
than arbitrary sleeps.

Local infrastructure unavailability MUST NOT be represented as passing
certification.

===============================================================================
16A. SOVEREIGN ENTERPRISE OPERATING SYSTEM LIFECYCLE
===============================================================================

Every material feature follows DISCOVER -> MAP -> WIRE -> CLEAN -> CERTIFY ->
OBSERVE -> INTELLIGENCE -> EVOLVE. Discover all implementations, routes,
schemas, clients, tests, integrations and legacy paths; map canonical truth,
authority, lifecycle and projections; wire consumers without duplicate truth;
clean obsolete paths only after replacement is proven. A single-layer change is
not complete.

===============================================================================
16B. SOVEREIGN TRUTH AND CAPABILITY RULE
===============================================================================

WILSY OWNS BUSINESS TRUTH, authority, lifecycle and evidence. External systems
may provide capability, transport, standards compliance or evidence, but never
silently become canonical authorities. Every surface is classified as CANONICAL,
EMERGING CANONICAL, LEGACY / MIGRATION SOURCE, PROJECTION, CLIENT SURFACE,
ADAPTER, EXTERNAL CAPABILITY, EVIDENCE SOURCE, DUPLICATE / OVERLAPPING,
ORPHANED, or UNKNOWN / REQUIRES FORENSICS.

===============================================================================
16C. CAPABILITY MATRIX AND TARGET ARCHITECTURE
===============================================================================

Architecture records MUST distinguish WHAT EXISTS NOW, TARGET SOVEREIGN
ARCHITECTURE, and MIGRATION PATH. Capability matrices MUST cover backend,
client, Kennel EOS, legal/documents, billing/payments/accounting/invoicing,
AP/AR, product/inventory/POS/tax, workforce/CRM/workflow/identity, audit,
intelligence/analytics/notifications, integrations, website/storefront,
CI/governance/observability, mobile/edge/offline, data/search/files/API,
streaming/security, tenant/organization and subscriptions/entitlements.

===============================================================================
16E. SOVEREIGN SEMANTIC STATUS & COMPACT UX MANDATE
===============================================================================

READ-TOGETHER REQUIREMENT: Before creating or altering ANY state-bearing UI,\nread and apply docs/governance/WILSY-OS-SEMANTIC-STATUS-COLOUR-MANDATE.md\nin addition to this AGENTS.md. Its status-text-first, no-routine-banner,\ncomputed-contrast and mixed-truth certification checks are mandatory.\nA change that updates this file but does not comply with the companion\ncontract is NOT certified. This does not grant any EOS authority.\n\nMANDATORY for every present and future WILSY OS surface, including Owner,
Headquarters, People, HR, legal operations, intelligence, billing, and any
new module. A status must convey actual canonical source state—not merely
decorate a noun, date, action, or technical identifier.

1. SUCCESS / VERIFIED / APPROVED / COMPLETED / PERSISTED: accessible GREEN
   text and where useful a check icon. Only after authenticated EOS evidence,
   source readback, or audited record supports the exact claimed completion.
2. ATTENTION / PENDING VERIFICATION / AWAITING REVIEW / ACTION REQUIRED /
   EXPIRING OR OVERDUE: accessible AMBER text with an actionable explanation.
   Pending is never colored green simply because an enclosing source loaded.
3. DENIED / REJECTED / FAILED / BLOCKED / UNAVAILABLE: accessible RED text
   with truthful human-readable failure meaning and next available action.
4. INFORMATIONAL / FUTURE DATE / ID / NEUTRAL CONTEXT: high-contrast BLUE
   or standard neutral text. Never mark a planned start date as achieved
   employment. An overdue date switches to AMBER; completed or cancelled
   historical dates remain context, not a success claim.
5. LOADING / RECONCILING: neutral text plus an observable progress state;
   never imply success before a persisted source and required audit agree.
6. MIXED STATES MUST BE SEPARATED. For example, encrypted evidence custody
   can be GREEN while director verification remains AMBER. "Source verified"
   proves successful source access and must not imply the content was approved.
7. COLORS ARE SEMANTIC TOKENS, NOT KEYWORD SEARCH/REPLACEMENT. Derive tones
   from explicit canonical statuses and task/date logic, independently from
   API HTTP 200 or a parent readiness summary. Never fabricate state.
8. WCAG 2.2 AA contrast, text status words, accessible symbols/roles and
   visible focus are required. Color alone must never convey meaning.
   Do not use faded gold on white, low-opacity status text, or subtle colors
   that make pending/verified visually indistinguishable.
9. TASK-FIRST DENSITY: compact inline state and actions, stable typography
   and button size, progressive disclosure for details and audit identifiers.
   No oversized static cards, duplicate success banners, long repeated
   internal authorization disclaimers, or dashboard-sized feedback for
   a single completed command.
10. CERTIFICATION: every state-bearing frontend change MUST test a verified
    positive case, a pending/action case, a failed/denied case where relevant,
    mixed success/pending semantics, and no regression in tenant, capacity,
    data integrity, or audit boundaries. Exact-head build and browser
    acceptance must confirm the rendered colors and density.

This mandate is a permanent UI acceptance rule, not permission to change
EOS data, skip independent verification, or combine Owner and HR authority.

===============================================================================
17. REQUIRED VERIFICATION
===============================================================================

After every file modification, Codex MUST run all relevant available checks.

For Python surfaces, this normally includes:

1. python3 -m py_compile;
2. Pyright;
3. directly relevant unit tests;
4. directly relevant integration tests when infrastructure is available;
5. git diff --check;
6. git status --short.

Codex MUST state exactly which checks did not run and why.

===============================================================================
18. STRUCTURAL SELF-AUDIT BEFORE COMPLETION
===============================================================================

BEFORE claiming completion, Codex MUST re-open the FINAL primary file and
inspect the actual resulting artifact.

Codex MUST NOT rely on memory of what it intended to write.

Verify all relevant sovereign header fields, current public API documentation,
absence of TODO/FIXME/placeholders/stubs, presence of the sovereign end seal,
exact version agreement between header/changelog/seal, and absence of unrelated
file modifications.

IF ANY REQUIRED ITEM FAILS:

DO NOT CLAIM COMPLETION.

Correct the primary file and rerun verification.

===============================================================================
19. CERTIFICATION SCORING
===============================================================================

A Wilsy OS artifact may receive 10/10 ONLY when every relevant requirement is
satisfied.

Any known gap limits the artifact to at most 9/10.

Static checks alone do not constitute operational certification.
Unit tests alone do not constitute real-database certification.
A failed or partially executed CI job MUST NOT be represented as sealed
operational evidence.

===============================================================================
20. REQUIRED COMPLETION REPORT
===============================================================================

Every certified modification report MUST include the primary artifact,
previous version -> new version, relationship and blast-radius findings,
behavioral change, structural/governance change, authority boundaries,
security and tenant implications, verification evidence, checks not run,
exact changed files, certification scores, remaining failure conditions, and
this table:

| | Action | File / surface | Why (blast radius) | Priority | Done? |
|---|---|---|---|---|---|

===============================================================================
21. ABSOLUTE COMPLETION CONDITION
===============================================================================

Working code is NOT sufficient.
Passing tests are NOT sufficient.

A Wilsy OS artifact is complete only when BOTH are true:

1. runtime contract passes;
2. sovereign artifact contract passes.

Codex MUST dynamically apply this contract without requiring the user to
repeat it.

===============================================================================
16D. CONSTITUTIONAL COMMERCE, INTELLIGENCE, AND PARITY LOCKS
===============================================================================

SALE != PAYMENT. CART != SALE AUTHORIZED != SALE RECORDED != TENDER EXECUTED
!= SETTLED != ACCOUNTED.

OBSERVED FACT != DERIVED SIGNAL != AI INFERENCE != RECOMMENDATION
!= AUTHORIZATION != EXECUTION.

BACKEND / CLIENT PARITY is mandatory: canonical backend truth, persistence,
API, client projection, permissions, audit/evidence, observability, and
Intelligence Dock visibility must be traced for every user-facing domain.

The Wilsy OS Storefront is the public entrance to the sovereign operating
system. It is a public projection, not canonical tenant, pricing, subscription,
entitlement, payment, settlement, or accounting truth.

Wilsy OS Intelligence Dock grows in parallel with every sovereign domain.

===============================================================================
LEGAL OPERATIONS & PROCESS SERVICE CONSTITUTION
===============================================================================

Legal Operations work must evaluate tenant, organization/law firm, client,
matter/case, district/jurisdiction, sheriff office, deputy, instruction,
process document, custody, attempt, service execution, return, tariff,
quotation, billing eligibility, invoice, courier, notifications, mobile/edge,
evidence, Storefront, Intelligence Dock, Kennel EOS, settlement boundary, and
backend/client parity.

INSTRUCTION != DOCUMENT REGISTERED != DOCUMENT RECEIVED != ALLOCATED TO DEPUTY
!= SERVICE ATTEMPTED != SERVICE COMPLETED != RETURN GENERATED != INVOICE GENERATED
!= PAYMENT EXECUTED != SETTLED.
ATTEMPT != SERVICE. SERVICE COMPLETED != RETURN GENERATED.
RETURN GENERATED != TAX INVOICE. INVOICE GENERATED != PAYMENT EXECUTED.
PAYMENT EXECUTED != SETTLED.
DOCUMENT REGISTERED != DOCUMENT IN OFFICE != DOCUMENT WITH DEPUTY
!= DOCUMENT RETURNED TO CLIENT.

LegalInstruction is not proof of service; registration is not receipt; receipt
is not allocation; allocation is not attempt; attempt is not successful service;
completion is not automatically a return; a return is not a tax invoice; an
invoice is not provider execution; provider execution is not settlement.
Courier status and mobile location are evidence, not self-authenticating legal
truth. AI drafting is not certified service evidence.

Legal-service changes require backend/client/mobile parity across canonical
domain, persistence, API, law-firm and sheriff/deputy clients, permissions,
district authority, evidence, notifications, billing, Kennel boundary,
observability, Intelligence Dock, and Storefront representation.

===============================================================================
WILSY OS SOVEREIGN GOVERNANCE SEAL
===============================================================================

CONTRACT: WILSY OS - SOVEREIGN CODEX GOVERNANCE CONTRACT
VERSION: v1.4.0-SEMANTIC-STATUS-TEXT-ENFORCEMENT
SCOPE: Entire repository tree
POSTURE: FAIL-CLOSED
FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively
STRUCTURAL MANDATE: HEADER + VERSION + CHANGELOG + END SEAL REQUIRED
END OF WILSY OS SOVEREIGN GOVERNANCE CONTRACT

# ARTIFACT: AGENTS.md
# VERSION: v1.4.0-SEMANTIC-STATUS-TEXT-ENFORCEMENT
# AUTHORITY BOUNDARY: Repository-wide governance cannot grant IAM or invent EOS business state.
# TENANT POSTURE: Strict tenant authorization and source evidence required.
# FAIL-CLOSED POSTURE: Contradictory or unverified status claims fail acceptance.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
