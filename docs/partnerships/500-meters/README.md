# 500 Meters × WILSY OS — Partnership Discovery & Technical Workstream

**Status:** DISCOVERY / MAPPING — NOT A PARTNER AGREEMENT
**Version:** v0.2.0-500METERS-DISCOVERY-UPDATE-20261219  
**Prepared:** 2026-12-19  
**Repository:** `Mawilis/legal-doc-system`  
**Discovery branch:** `eos/500meters-partnership-discovery-20261219`  
**Baseline:** `eos/engineering-local-hr-route-launcher-20261209`  
**Production impact:** None. No deployment, credentials, paid resources, live tenant creation, or external mutations performed.


## Current engineering update — 2026-12-19

The initial discovery notes below are a baseline snapshot. The branch now has a more complete forensic map and a synthetic cashier demonstration runbook; use these as the current technical source of truth:

- [POS, procurement, authority, payment, inventory and offline forensic map](FORENSIC-ROUTE-AUTHORITY-MAP.md)
- [Synthetic POS demonstration runbook](SYNTHETIC-POS-DEMO-RUNBOOK.md)

**POS progress:** the existing authenticated POS router is mounted under `/api/pos`; the existing cashier workspace is now mounted at protected `/pos`. The route relies on existing EOS tenant IAM, active POS product entitlement and current location assignment. HTTP-to-real-Mongo tests exercise sale creation, exact replay, divergent replay rejection, persisted readback and unassigned-location denial. Browser tests cover the cashier workspace, protected route and semantic status text. Check the pull request's latest POS workflow result before treating the current UI revision as certified.

**Procurement / stock finding:** canonical tenant-scoped vendor identity and accounts-payable bill/release primitives exist. A procurement HTTP router, purchase-order model, retail product master and stock movement ledger were not found in the working branch. The existing ProcurementDashboard deliberately fails closed. Do not present it as a live procurement or inventory system.

**Payment finding:** POS tender intent and execution authorization are distinct. Kennel EOS owns execution and authenticated settlement observation. The inspected runtime has no bound POS financial movement provider orchestrator; electronic collection/refund execution remains unavailable and fail-closed.

**Offline finding:** generic IndexedDB telemetry and Deputy device-key storage exist, but no POS sale/tender journal, service-worker offline till or mobile POS implementation was evidenced.

**Pilot classification:** an online synthetic POS demonstration is prepared. A real 500 Meters shop pilot remains gated by partner scope, product and stock authority, procurement workflow, live authenticated browser proof, provider certification, written approval and nonproduction budget. No partner agreement or external integration is claimed.

## 1. Executive opportunity

500 Meters describes itself as a South African township spaza-shop cooperative and retail-enablement network. Its public proposition includes standardised shops, a POS till in every shop, stock visibility, collective buying, distribution/fulfilment infrastructure, training and support. Its public site currently states network ambitions of 20,000 shops, 60 distribution centres, 400 fulfilment centres, 100,000+ jobs and a R500m fundraising target. These are stated targets, not independently verified operating results.

A public report dated 2026-12-18 says 500 Meters launched its first pilot spaza shop at eKoneni, Mdantsane, East London, with the Minister of Trade, Industry and Competition expected to attend. This creates a timely reason to seek a discovery meeting, but does not establish that 500 Meters has selected WILSY or is seeking WILSY investment/partnership.

**Strategic hypothesis:** WILSY could become a sovereign retail operations and POS technology partner, complementing rather than displacing 500 Meters' existing member onboarding, shop network, distribution and supplier relationships.

## 2. External discovery — public evidence

| Evidence | What it says | Partnership implication | Confidence / caveat |
|---|---|---|---|
| https://500meters.co.za/ | Publicly describes standardised shops, POS in every shop, stock made easy, collective buying, shop-owner registration, partner registration and supplier registration. Lists eNL Mutual Bank and Qalo Ya Afrika in partner categories. | POS, inventory, network operations and supplier integration are directly relevant. | First-party public statements; verify actual operating scope in meeting. |
| https://500meters.co.za/about | Describes a cooperative/retail enablement platform, shop verification, fit-out, POS training, stock sourcing and compliance support. | Potential integration with member/shop lifecycle and field operations. | First-party narrative, not independent assurance. |
| https://development.500meters.co.za/how-it-works | Lists owner profile/application status, document upload, SMS/WhatsApp readiness, geo-mapping, compliance indicators, partner/OEM matching, funding interest, product/manufacturer catalogue readiness, support centre and barcode validation as a future module. | Do not duplicate their member onboarding. Explore APIs/events and define system-of-record boundaries. Barcode validation is explicitly future-facing on this page. | First-party development environment; feature readiness and API availability require confirmation. |
| https://nyakaza.org.za/500-meters-officially-launches-its-first-pilot-spaza-shop-at-ekoneni-mdantsane-east-london/ | Article dated 2026-12-18 reports the first pilot shop launch at eKoneni, Mdantsane. | Immediate pilot-stage discovery may be more useful than a national rollout pitch. | Secondary publication; verify directly with 500 Meters. |
| https://www.dsbd.gov.za/spaza-shop-support-fund-sssf/ | Government programme describes support for stock, infrastructure, POS adoption, business training and compliance, with eligibility requirements. | Potential ecosystem/funding alignment; WILSY should not represent itself as an approved programme provider without confirmation. | Government source; current eligibility and programme status must be checked. |

## 3. Repository discovery — what exists now

### 3.1 Canonical POS commercial domain

**File:** `tools/eos/saas/domain/pos_commercial.py`  
**Classification:** EMERGING CANONICAL — Python EOS commercial domain.

Observed contracts:
- `POSSale` binds `tenant_id`, `location_id`, `sale_id`, currency, line items, status and idempotency key.
- Line items carry product ID, SKU, description, quantity, unit price, discount, tax and currency.
- Integer minor-unit arithmetic and deterministic SHA3-512 sale fingerprint.
- Sale states include DRAFT, OPEN, COMPLETED_COMMERCIAL and VOIDED.
- Tender intent, cash tender evidence, return intent and refund intent types exist.
- No paid, provider-executed or settled fields are part of this domain.

### 3.2 Sale persistence

**File:** `tools/eos/saas/billing/pos_commercial_registry.py`  
**Classification:** EMERGING CANONICAL — durable sale registry.

Observed:
- Unique tenant/location/sale index and tenant/idempotency index.
- Tenant + location + sale scoped reads.
- Same-fingerprint replay returns the stored sale; divergent replay fails.
- Corrupt fingerprint is rejected.
- Caller supplies the collection and optional database session.

### 3.3 POS orchestration

**File:** `tools/eos/saas/billing/pos_commercial_orchestration.py`  
**Classification:** EMERGING CANONICAL — commercial command orchestration.

Observed:
- Finalizes DRAFT/OPEN sales into COMPLETED_COMMERCIAL.
- Creates tender intents only for finalized sales and exact sale amount.
- Records cash-tender evidence and calculates change.
- Creates bounded return/refund intents.
- These operations do not execute electronic payments or assert settlement.

### 3.4 Existing tests

- `tests/unit/test_pos_commercial_registry.py` — currently a small contract-level test surface.
- `tests/integration/test_pos_commercial_real_mongo.py` — six real-Mongo scenarios covering canonical sale, tenant/location isolation, identical replay, divergent replay, return/refund intent and cash/electronic boundary.
- Real-Mongo suite requires `TEST_VENDOR_MONGO_URI`; it raises if absent. No live database test was run during this discovery.

### 3.5 Retail client surface — not currently safe to present as a live product

**File:** `client/src/components/industry/RetailDashboard.jsx`  
**Classification:** CLIENT SURFACE / LEGACY OR UNVERIFIED PROJECTION.

Forensic concerns:
- Hard-coded default API base `http://localhost:5050`.
- Sends `X-Tenant-Id` with fallback `MASTER`; this must not become a tenant-authority mechanism.
- Calls `/api/retail/sales`, `/api/retail/products/top`, `/api/retail/inventory`, `/api/retail/alerts`; backend route ownership and exact schemas were not established in this discovery.
- Silently catches individual request failures and substitutes empty arrays/null, which can make unavailable sources look like an empty shop.
- Displays a hard-coded omnichannel value of 72%.
- The alert acknowledgement and product detail actions appear presentational/inert in this component.
- Visual labels such as “Live POS” and “REAL-TIME INVENTORY” exceed the evidence available from this file alone.

**Conclusion:** do not demo this dashboard as live, connected or certified until the API, authorization, source readback, failure semantics and browser behavior are proven. It is a candidate for later replacement/refactoring, not a primary file to change in this discovery delivery.

### 3.6 Procurement and inventory client services

**File:** `client/src/services/procurementService.js`  
Observed client functions include vendor, purchase order, contract, inventory and sourcing-event operations under `/procurement/*`. The service file alone does not prove corresponding EOS routes, authorization, durable persistence, workflow semantics or real supplier integrations. Those need route-to-handler-to-registry tracing before any integration claim.

## 4. Capability matrix

| Capability | WILSY evidence found | 500 Meters public need | Current classification | Next verification |
|---|---|---|---|---|
| Shop / tenant / location structure | POS sale carries tenant and location IDs | Many independently operated shops and network sites | Partial domain contract | Trace tenant/location creation, membership, roles, location registry and limits. |
| Till / sale recording | Sale, lines, finalisation, idempotency and durable registry | POS in each shop | Emerging canonical backend | Trace API routes, auth/IAM, cashier UX, receipt readback and device workflow. |
| Cash tender | Cash evidence and change calculation | Shop cash operations | Domain/orchestration exists | Verify command route, operator authority, cash-up and reconciliation. |
| Card / bank / wallet tender | Tender intent only | Electronic payment acceptance | External capability / Kennel boundary | Identify approved provider adapters and Kennel execution/readback; never infer payment from intent. |
| Product catalogue / SKU | POS line contains product ID and SKU; procurement inventory client exists | Manufacturer catalogue and shop stock | Partial / split surfaces | Find canonical product master, barcode identity, price lists and tenant/network catalogue ownership. |
| Inventory / stock movements | Procurement inventory client; retail UI projection; no canonical POS stock ledger established in this pass | Stock visibility and replenishment | UNKNOWN / REQUIRES FORENSICS | Trace backend models, event ledger, receiving, sale depletion, adjustments, returns and count reconciliation. |
| Purchasing / supplier orders | Procurement client exposes vendor, purchase-order and sourcing operations | Collective buying, distribution and suppliers | Client capability found; backend authority unverified | Trace endpoints, schemas, approval rules, supplier onboarding, fulfilment and receiving. |
| Multi-shop analytics | Retail UI expects sales/inventory/alerts endpoints | Network oversight and shop performance | Projection unverified | Establish authorized aggregate read models with shop-level isolation and network-level delegated scope. |
| Member/shop onboarding | 500 Meters platform already advertises this capability | Owner application, verification and shop setup | External system-of-record candidate | Seek documented API/event contracts; avoid duplicate onboarding. |
| Compliance / documents | WILSY has broader document/governance capabilities; no 500 Meters connector established | Shop compliance and document readiness | Potential integration | Map consent, data-controller roles, retention, access, audit and lawful basis. |
| Notifications | 500 Meters advertises SMS/WhatsApp readiness; WILSY provider readiness not verified here | Owner/shop alerts | External capability / unknown | Define event ownership, opt-in, provider delivery evidence and retry behavior. |
| Offline / device resilience | No verified POS offline sync contract found in this pass | Connectivity variability at shop tills | UNKNOWN / REQUIRES FORENSICS | Discover edge/mobile clients, local queue, conflict handling, device identity and replay certification. |
| Tax / accounting | POS line tax amount exists; no complete tax/accounting mapping established | Trustworthy retailer records | Partial data field only | Verify tax rules, VAT treatment, invoices, ledger posting and reconciliation. |
| Intelligence | Retail dashboard has analytics labels; source data not verified | Sell-through, reorder and network intelligence | Projection / unverified | Build only from canonical sales and stock events with freshness and confidence. |

## 5. Target partnership architecture — hypothesis, not deployed design

1. **500 Meters member and shop platform** remains authoritative for cooperative membership, owner application, shop verification, network admission and its own funding/partner processes.
2. **WILSY EOS** owns WILSY-side tenant, location, product, sale, inventory movement, procurement workflow and audit truth only where the parties explicitly agree WILSY is the system of record.
3. **Shop till / device client** authenticates a specific shop, location, device and operator; it never chooses its own tenant authority.
4. **POS sale lifecycle:** cart -> authorized sale finalization -> immutable sale evidence -> stock movement event -> receipt projection. Tender intent is separate from provider execution and settlement.
5. **Inventory ledger:** receipts, sales depletion, returns, adjustments, counts and transfers are append-only, idempotent, tenant/location scoped and reconcilable.
6. **Collective procurement:** network demand aggregation -> supplier catalogue/price agreement -> purchase order -> approval -> supplier fulfilment -> goods receipt -> shop allocation. Buying-group authority and each shop's liability must be explicit.
7. **Kennel EOS** remains the exclusive financial execution authority. WILSY POS must never label a tender as paid or settled without independent execution/settlement evidence.
8. **Integration boundary:** use documented APIs/events and explicit source-of-truth mapping. No scraping, shared credentials, direct database coupling or silent replication.
9. **Network reporting:** 500 Meters receives only contractually authorized aggregate/shop-level data; each shop's data remains isolated from other shop owners.
10. **Offline mode** is a separate design and certification gate; no claim of offline capability until conflict, duplicate replay, device loss and reconnection are tested.

## 6. Discovery questions for 500 Meters

### Product and operating model
- What POS product/device/software is currently deployed at eKoneni and who owns its support?
- Is the POS standardized across pilot shops or still being selected?
- Which party owns product catalogue, barcode/SKU, pricing, promotions, tax and till configuration?
- How are sales, cash-ups, refunds, stock receipts, shrinkage and stock counts reconciled today?
- What connectivity, power, device and offline constraints do shop operators face?

### Network and procurement
- Does 500 Meters operate a central warehouse/distribution system or partner with independent wholesalers?
- How are collective orders aggregated, approved, funded and allocated to shops?
- Who owns supplier onboarding, catalogue quality, price negotiation, delivery evidence and disputes?
- Are purchase orders issued centrally, by cooperative, or by each shop?

### Technology and integration
- Is there an API, webhook, event bus, sandbox or partner integration pack?
- Which platform is the authoritative record for member, owner, shop, location and compliance status?
- What are current data formats and identifiers for shops, products, suppliers and transactions?
- What are the data-sharing, POPIA, consent, retention, security and incident-response requirements?
- What is the existing provider/partner roadmap for payments, banking, SMS/WhatsApp and devices?

### Commercial and partnership
- Are they seeking a POS vendor, a software implementation partner, a systems integrator, a joint venture, or a strategic technology partner?
- Is there an approved pilot budget and procurement process?
- What are the pilot shops, decision-makers, target date, success measures and service expectations?
- What is the intended commercial model: per-shop subscription, device + software, transaction fee, implementation fee, revenue share or strategic equity?
- Who are the technical sponsor, operational owner, procurement authority and investment decision-makers?

## 7. Proposed staged engagement

| Stage | Deliverable | Exit evidence | Cost posture |
|---|---|---|---|
| 0 — Secure discovery meeting | Leadership/technology/operations meeting and mutual NDA if required | Named sponsors, problem statement, agreed next step | No spend |
| 1 — Technical discovery | Current-state map of POS, stock, supplier, member and data flows | API documents, sample schemas, ownership matrix, pilot constraints | No deployment; time-boxed |
| 2 — Sandbox proof | Synthetic shop, catalogue, sales and stock events | Authenticated integration tests, tenant isolation, idempotency, audit and readback | Local/synthetic first |
| 3 — Controlled pilot | One agreed pilot shop or small cohort | Signed scope, support model, training, rollback, measured outcomes | Only after budget and written approval |
| 4 — Network scale | Repeatable deployment and operations playbook | Unit economics, reliability, security, reconciliation and support evidence | Separately approved investment |

Suggested pilot measures: till transaction success rate; sale-to-stock reconciliation; stockout rate; inventory variance; cash-up variance; time to receive stock; supplier fulfilment accuracy; till availability; support response time; shop-owner adoption; cost per shop; and gross-margin visibility. Targets must be set jointly after baseline measurement, not invented in advance.

## 8. Immediate WILSY engineering workstream

**Do next, in order:**
1. Trace every POS API route -> handler -> schema -> authorization -> registry -> tests.
2. Trace procurement vendor, purchase-order, inventory and sourcing routes to actual backend ownership and persistence.
3. Locate canonical product catalogue, stock ledger, location registry, user/device identity, cash-up and receipt surfaces.
4. Audit Kennel payment adapter/readback boundaries; do not alter payment execution.
5. Inspect mobile/edge/offline capability and test evidence.
6. Create a synthetic 500 Meters-like shop tenant fixture only after existing tenant test patterns and isolation tests are mapped.
7. Design an adapter contract and event mapping without connecting to or writing into 500 Meters systems.
8. Only after a real sponsor supplies integration documentation and written scope, implement one vertical slice on a dedicated branch with one primary source file per certified delivery.

## 9. Explicit non-claims and stop conditions

- No partnership, investor interest, endorsement, contract, exclusivity or meeting is confirmed.
- No 500 Meters credentials, API access, private documents or member data were accessed.
- No production or live 500 Meters system was connected.
- The existing RetailDashboard is not proven to be live or production-ready.
- Procurement client functions do not prove backend workflow completion.
- POS commercial sale persistence does not prove a complete till, inventory ledger, offline sync, tax/accounting integration or payment processing.
- No paid resources, infrastructure, devices, external messages or production records were created or changed.
- Do not use 500 Meters name/logo as a customer endorsement or publish an integration claim without written permission.
- Do not request or ingest real shop-owner/customer personal information during discovery; use synthetic fixtures until lawful purpose, roles, consent and security controls are agreed.

## 10. Repository governance and delivery

This workstream follows root `AGENTS.md`, including:
- DISCOVER -> MAP -> WIRE -> CLEAN -> CERTIFY -> OBSERVE -> INTELLIGENCE -> EVOLVE.
- One primary file per certified delivery.
- Explicit capability classifications and current-vs-target-vs-migration distinction.
- Tenant isolation, exact source truth and fail-closed semantics.
- Kennel EOS exclusive financial execution.
- Required tests, exact-head verification, self-audit and completion report.
- Semantic status mandate read together with `docs/governance/WILSY-OS-SEMANTIC-STATUS-COLOUR-MANDATE.md` before any state-bearing UI change.

**This README is the initial opportunity-discovery artifact. The forensic map and runbook carry the current engineering evidence; no live external integration or partner agreement is claimed.**

---
**Artifact:** `docs/partnerships/500-meters/README.md`  
**Version:** v0.2.0-500METERS-DISCOVERY-UPDATE-20261219  
**Authority boundary:** Discovery and proposed integration architecture only; no external or financial authority.  
**Tenant posture:** Synthetic-only until explicit partner scope, lawful basis and tenant contract exist.  
**Fail-closed posture:** Unknown routes, credentials, source state and partner permissions remain unverified.  
**Financial execution authority:** Kennel EOS exclusively.  
**END OF WILSY OS SOVEREIGN ARTIFACT**
