<!--
TITLE: 500 Meters Partnership — Forensic Route, Authority & Integration Map
VERSION: v0.6.1-500METERS-SOVEREIGN-METADATA-20261219
AUTHORITY: WILSY OS Core Governance; discovery evidence only, no partner or production authority.
EPITOME: Repository-grounded route, authority, persistence, integration and pilot-readiness findings for the 500 Meters POS workstream.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/docs/partnerships/500-meters/FORENSIC-ROUTE-AUTHORITY-MAP.md
COLLABORATION / OWNERSHIP: WILSY OS engineering; findings require exact-head refresh before certification or external reliance.
CERTIFICATION / UPDATE DATE: 2026-12-19
CHANGELOG: v0.6.1-500METERS-SOVEREIGN-METADATA-20261219 adds the mandatory sovereign artifact metadata and explicit evidence/authority boundaries; prior v0.6.0 recorded the POS discovery and implementation decision.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2; WCAG 2.2 AA where client semantics are discussed.
SECURITY / PRIVACY POSTURE: Synthetic-only partnership discovery; no real partner credentials, personal data, payment instructions or production mutations.
TENANT BOUNDARY: Any described tenant/location operations remain explicitly scoped and authorized; synthetic fixtures only.
AUTHORITY BOUNDARY: This document is evidence mapping and proposal context, not IAM, partner, deployment or operational authorization.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively owns financial execution and settlement truth; POS evidence does not imply payment or settlement.
-->
# 500 Meters Partnership — Forensic Route, Authority & Integration Map

**Version:** v0.6.1-500METERS-SOVEREIGN-METADATA-20261219  
**Branch:** `eos/500meters-partnership-discovery-20261219`  
**Baseline:** engineering branch at `8750bc923`, plus discovery artifact `b9b9824`  
**Classification:** FORENSIC DISCOVERY — NOT OPERATIONAL CERTIFICATION  
**Production / live partner effect:** None.

## 1. Findings at a glance

| Work package | Finding | Classification | Gate |
|---|---|---|---|
| POS route -> authorization -> persistence | Existing pos_workspace_router.py is mounted by tools/eos/api/server.py at /api/pos; exact tenant IAM, POS entitlement, active location assignment, transaction and M9 sale/evidence persistence are composed through POSWorkspaceService. | Existing canonical API vertical slice; HTTP/runtime certification incomplete | Add positive/negative HTTP-to-real-Mongo certification and prove runtime readiness/provider binding. |
| Procurement / vendors / POs | The dashboard deliberately fails closed because no verified EOS procurement route exists. Canonical tenant-scoped VendorIdentity and VendorBill/AP domains, registries, approval/release authority and Kennel request issuance exist; no purchase-order or supplier-procurement HTTP route/model was found. | Vendor/AP backend partial; procurement/PO backend absent from canonical API | Preserve vendor/AP; do not treat bills as POs. Build procurement authority only after domain and IAM contracts are approved. |
| Inventory / stock ledger | Procurement client exposes inventory operations; RetailDashboard reads an unverified `/api/retail/inventory` projection. No canonical append-only stock movement ledger identified in this pass. | UNKNOWN / REQUIRES FORENSICS | Do not decrement stock on POS finalization until stock event contract and transaction boundary are designed. |
| Product master / barcode | POS line item carries product_id and SKU as strings. SaaS product catalogue is only WILSY product-entitlement catalogue; productService.js manages roadmaps/releases/research/requirements/prototypes, not retail goods. No retail product master, barcode registry or price list found. | No canonical retail product master | Define product identity, GTIN/barcode alias, pack/unit and price authority with 500 Meters before implementation. |
| Kennel execution / reconciliation | Provider-neutral execution lifecycle, PayShap evidence reconciliation, financial execution reconciliation orchestration and authenticated settlement observation ingestion exist. | Kennel-owned financial capability | POS may create tender intent only. No payment execution without Kennel command authorization; no settlement without authenticated settlement observation and durable correlation. |
| Offline / mobile | Repository search did not identify a dedicated mobile POS app, offline queue, service-worker POS cache or IndexedDB sync protocol. | UNKNOWN / NOT EVIDENCED | No offline claims; design as a separately certified workstream. |
| Synthetic proof | POSWorkspace browser UI, authenticated `/api/pos` router and service are present; HTTP-to-real-Mongo test now proves sale create/replay/readback and location denial. | Online synthetic sale vertical slice certified in CI; product, inventory and payment gaps remain | Demonstrate cash-evidence workflow with synthetic tenant/location/product; do not claim stock or electronic settlement. |
| Pilot readiness | No live 500 Meters integration, API contract, sponsor approval, pilot scope or production POS certification exists. | Discovery only | Partner discovery meeting + written technical scope + approved budget before pilot. |

## 2. POS route, authorization and persistence

### What exists

- `tools/eos/saas/domain/pos_commercial.py`: M9 immutable value contracts. `POSSale` binds tenant, location, sale ID, currency, line items, status and idempotency key. Line items include product ID, SKU, quantity, unit price, discount, tax and currency. Money is represented in integer minor units; canonical fingerprint uses SHA3-512.
- POS states are DRAFT, OPEN, COMPLETED_COMMERCIAL and VOIDED.
- Tender types include CASH, CARD, BANK, WALLET, VOUCHER and STORE_CREDIT. `POSTenderIntent` is a request, not payment evidence.
- `POSCashTender` records operator, amount due, cash received and change. It is evidence of cash received recorded by an operator, not electronic settlement.
- `POSReturnIntent` and `POSRefundIntent` represent bounded intentions, not a completed refund.
- `tools/eos/saas/billing/pos_commercial_registry.py`: Mongo collection registry. Unique indexes cover tenant/location/sale and tenant/idempotency. Same-fingerprint replay returns existing sale; divergent sale replay fails. Reads are scoped to tenant + location + sale. Caller supplies collection/session.
- `tools/eos/saas/billing/pos_commercial_orchestration.py`: commercial finalization, tender intent, cash evidence and return/refund intent orchestration.

### HTTP / authority path now verified on the working branch

- tools/eos/api/pos_workspace_router.py defines /pos routes. tools/eos/api/server.py imports it, mounts it once under /api, initializes app.state.pos_workspace_indexes_ready false, provisions its indexes after database connection and sets readiness true only after successful bootstrap. The inspected tools/eos/api/api_server.py is a separate ASGI composition and is not the runtime composition that mounts this POS router; the earlier statement that the canonical runtime did not mount POS was incorrect.
- Exact route guards use RequireTenantAuthorization: pos:sale:read / pos_sale_read, pos:sale:create / pos_sale_create, pos:tender:create / pos_tender_create, pos:cash:record / pos_cash_record, pos:return:create / pos_return_create, pos:refund:create / pos_refund_create, pos:payment:authorize / pos_movement_authorize, and pos:location_assignment:manage / pos_location_assignment_manage.
- tools/eos/auth/permission_namespace.py defines these as exact own-tenant permissions. tools/eos/auth/tenant_authorization.py binds them to exact operations. The unit contract verifies POS_OPERATOR can create sales but cannot manage assignments or authorize payment; location assignment management is reserved to owner-level authority.
- POSWorkspaceService._admit requires an active POS product entitlement and a current ACTIVE location assignment for the authenticated principal, using the same caller-owned transaction. URL location IDs are selectors only; browser-supplied tenant and actor fields are forbidden by request schemas.
- The router owns a majority-write, snapshot-read transaction around sale and commercial evidence commands. It reads back sale/evidence through the canonical registries. Return/refund capacity reservation and evidence writes are transaction-bound.
- tools/eos/api/server.py provisions POS sale, evidence, capacity, location assignment, execution authorization, financial movement and tenant authorization evidence indexes before opening POS route readiness.

### Remaining route/runtime certification gaps

- Existing tests/unit/test_pos_workspace_router.py verifies route declarations, forbidden browser-owned authority fields, exact permission bindings and startup readiness fail-closed behavior. It does not issue HTTP requests through the router.
- Existing service tests cover missing transaction/dependencies and invalid cash translation. Real-Mongo tests separately cover sale replay/isolation, location assignment, commercial evidence, capacity and financial execution. A positive HTTP-to-real-Mongo vertical test now exists and is included in the POS CI workflow. It injects the result of the separately governed IAM dependency; it is not a full live token-to-IAM-to-browser certificate.
- The execution endpoints require request.app.state.pos_financial_movement_orchestrator. The inspected tools/eos/api/server.py contains no assignment to that state key. As inspected, electronic collection/refund execution therefore remains unavailable and correctly fails closed with KENNEL_FINANCIAL_MOVEMENT_PROVIDER_UNBOUND; do not create a fake production provider binding.
- Provider execution occurs after the POS authorization transaction commits because Kennel's movement orchestrator rejects an active Mongo transaction. Execution truth and settlement truth remain distinct; the settlement observation chain remains separate.
- client/src/components/pos/POSWorkspace.jsx is the actual POS cashier workspace; it calls the `/pos/locations` and `/pos/locations/{location}/sales` routes and exposes sale, cash, tender, return and refund-intent commands. The UI tests exercise rendering, location selection and pre-command location guard. The separate RetailDashboard remains an unverified analytics surface and must not be used as the POS till.

The existing registry is a persistence primitive; the authenticated router and POSWorkspaceService compose it with current IAM, product entitlement and location authority. Do not create a duplicate route. The next implementation is an HTTP-to-real-Mongo certificate and explicit runtime-provider-unbound readiness evidence, not a second API.

### Required POS connection matrix

| Layer | Current evidence | Required proof |
|---|---|---|
| Cashier client | client/src/components/pos/POSWorkspace.jsx is an authenticated-location POS workspace with sale create/read, cash evidence, tender/return/refund intent. Product/SKU entry is manual; no barcode/product master or stock UI. RetailDashboard remains a separate unverified analytics surface. | Browser-level authenticated flow using a real signed-in session; synthetic-only data, visible idempotency and durable readback |
| API | /api/pos is mounted in tools/eos/api/server.py; 11 location/sale/tender/cash/return/refund/execute route declarations exist | Positive/negative HTTP requests against real persistence; verify exact response/error semantics |
| Principal / IAM | Exact RequireTenantAuthorization permission-operation pairs; current principal/membership/role; separate POS location assignment | HTTP-level denial/allow tests against current IAM stores; device binding remains unimplemented/not evidenced |
| Domain | M9 sale/tender/return/refund contracts | Canonical validations, lifecycle transitions and price snapshot semantics |
| Persistence | Majority/snapshot transaction, startup indexes, M9 sale registry, commercial evidence and capacity registries | HTTP-to-real-Mongo readback, rollback and concurrent duplicate command certificate |
| Stock | No canonical stock ledger established | Atomic/transactionally coordinated sale + stock movement or reliable outbox pattern |
| Audit | Fingerprint/idempotency exist; command audit route not established | Actor/device/location, reason, evidence and immutable command receipt |
| Payments | POS execution authorization and Kennel bridge exist; runtime orchestrator binding absent in inspected server | Synthetic provider injection in isolated tests; production provider only after approved credentials and runtime certification |
| Reporting | RetailDashboard reads legacy/unverified endpoints | Read models from canonical sale and stock ledgers with freshness/source metadata |

## 3. Procurement and supplier operations

### Client contract observed

`client/src/services/procurementService.js` uses the shared `api` client and calls:
- `/procurement/vendors` — list, create, update, delete.
- `/procurement/purchase-orders` — list, create, update, delete and approve.
- The service also contains contract, inventory and sourcing-event methods; inspect the full endpoint inventory before selecting a migration target.
- Generic list helper passes `tenantId` as a query parameter and `X-Tenant-ID` header.
- Generic mutation helpers send the same tenant header.
- The service emits telemetry events and catches/logs API failures.

### Forensic concern

A browser-supplied tenant header/query value is context, not proof of tenant membership or permission. The service alone cannot authorize a vendor/PO operation. The server must derive principal and tenant scope from authenticated EOS context, validate location/organization scope, and reject client tenant substitution.

The inspected `api_server.py` did not mount a procurement router. No authoritative FastAPI procurement router, handler, schema, registry or durable transaction was verified in this pass. A legacy Express or other route may exist; it must be traced before concluding no backend exists.

### Required supplier/PO lifecycle

Supplier application -> identity/verification -> catalogue and price agreement -> purchase requisition -> maker/checker approval -> purchase order -> supplier acknowledgement -> fulfilment / delivery evidence -> goods receipt -> stock movement -> invoice / vendor bill -> AP approval and Kennel-controlled release/execution/settlement.

Do not collapse PO approval into payment authorization. A purchase order is not an invoice, payment instruction or settlement.

## 4. Product master and inventory

### Current evidence
- M9 POS line items reference `product_id` and `sku`, but do not prove a canonical product registry.
- Procurement service has inventory operations, but client methods do not prove backend persistence.
- RetailDashboard reads `/api/retail/inventory` and displays “REAL-TIME INVENTORY”, but this source is not verified.
- 500 Meters development site lists barcode validation as a future module, not as an available API.

### Target stock event vocabulary (proposed, not implemented)
- OPENING_BALANCE
- GOODS_RECEIVED
- SALE_DEPLETION
- CUSTOMER_RETURN
- SUPPLIER_RETURN
- STOCK_ADJUSTMENT (reason + authorized actor)
- STOCK_COUNT_VARIANCE
- LOCATION_TRANSFER_OUT / LOCATION_TRANSFER_IN
- DAMAGE_OR_EXPIRY

Every movement should bind tenant, shop/location, product, quantity and unit, source document/command, actor/device, occurred/recorded timestamps, reason where required, idempotency key and immutable evidence fingerprint. Corrections should be compensating events, not silent edits. Available stock is a derived projection; it is not the ledger itself.

### Required decisions
- Who owns global manufacturer GTIN/barcode identity, network SKU and each shop's local SKU?
- Which party owns product description, unit-of-measure, pack size, tax classification, price and promotional rules?
- Can one manufacturer product map to multiple pack variants and shop-specific selling units?
- Is stock held by a shop, 500 Meters distribution centre, supplier/consignment location or in transit?
- Who bears shrinkage, expiry, damage and transfer variance?
- How do we reconcile sales, returns, physical counts, supplier invoices and cash-up?

## 5. Kennel payment execution and reconciliation

### Existing authority chain

- `tools/eos/kennel/domain/financial_execution_lifecycle.py`: immutable provider-neutral attempt states PREPARED, TRANSMISSION_STARTED, TRANSMITTED, ACCEPTED, PENDING, AMBIGUOUS, CONFIRMED_EXECUTED, CONFIRMED_FAILED and CANCELLED. Ambiguous outcomes are not blindly retryable; finalization requires reconciliation evidence.
- `tools/eos/kennel/providers/payshap_reconciliation.py`: correlates tenant, provider reference and command; authenticated execution evidence is required to confirm execution. Conflicts and unknown/pending states do not finalize.
- `tools/eos/kennel/orchestration/financial_execution_reconciliation.py`: reconciliation orchestration over financial execution attempt/command registries.
- `tools/eos/kennel/domain/financial_settlement_observation.py` and `authenticated_settlement_observation_ingestion.py`: authenticated, tenant-scoped settlement observations correlated to durable execution truth. Ingestion requires an active caller-owned transaction and verifies provider, execution reference, currency, destination and amount bounds.
- `tools/eos/kennel/providers/payshap_reconciliation.py` explicitly classifies evidence only; it does not initiate provider requests or mutate execution/settlement truth.

### POS integration rule
POS creates a tender intent and displays a pending state. Kennel alone accepts an authorized financial execution command, invokes a provider adapter and records execution truth. A separate authenticated provider settlement observation is required for settlement truth. The cashier must not see “Paid” merely because the tender intent was created, a request was sent, provider accepted it, or an execution attempt is pending.

### Not yet established in this pass
- Exact live PayShap provider transport wiring, current credentials/accreditation and production readiness.
- Exact card/acquirer and wallet adapters available for retail POS.
- Terminal/device pairing and provider callback/webhook routing for shop tills.
- Cash-up and settlement reconciliation read model for individual shop and network.
- Whether provider fees, reversals, partial settlement and chargebacks are represented in a complete retailer accounting flow.

No payment provider was contacted; no payment or settlement was executed.

## 6. Offline / mobile till discovery

The complete branch Git tree contains no service-worker, Workbox, React Native, Capacitor, Cordova, IndexedDB POS journal or offline POS till artifact. Code search found IndexedDB only for a generic telemetry event queue and Deputy device-key storage; neither stores/replays commercial POS sales or tenders. This is a bounded search result, not proof that no unindexed generic browser capability exists.

### Required offline design before any claim
- Device enrolment and revocation; shop/location/operator binding.
- Local encrypted queue with no long-lived reusable bearer token.
- Signed/verified price and product catalogue snapshot with freshness/expiry.
- Monotonic local command IDs and durable idempotency keys.
- Offline sales and cash evidence separated from electronic tender (electronic payment must not be represented as completed offline).
- Conflict resolution for price changes, product deactivation, stock availability and duplicate sync.
- Secure device clock handling and explicit occurred_at vs received_at.
- Sync receipts, retry classification, lost-device response and remote revocation.
- Reconciliation between local receipt, server sale, stock movement and cash-up.
- Fail closed for stale price, expired device authorization, unknown product, ambiguous duplicate or prohibited operation.

This should be a later independent vertical slice after online POS is authorized and certified.

## 7. Synthetic shop proof — design

No real 500 Meters data or identifiers. Use synthetic organization `synthetic-500m-network`, shop `synthetic-shop-001`, location `synthetic-location-001`, operator `synthetic-cashier-001`, device `synthetic-till-001`, and synthetic SKU/product fixtures only in isolated tests.

### Proof sequence
1. Provision synthetic tenant, location, cashier and device using existing certified tenant test fixtures and authorization contracts; never trust a tenant header alone.
2. Load a synthetic catalogue snapshot with SKU, barcode alias, unit, pack size, currency, tax category and version.
3. Record a cart and finalize one sale through an authenticated EOS route once its route contract exists.
4. Assert exact persisted sale readback, tenant/location scope, fingerprint, idempotent replay and divergent replay rejection.
5. Assert no inventory movement until an authorized stock movement contract exists; once implemented, prove exactly one SALE_DEPLETION movement under the same transaction/outbox guarantee.
6. Create cash tender evidence and cash-up record; separately create a CARD/BANK tender intent without calling a provider.
7. Prove the electronic tender remains PENDING / NOT EXECUTED; no paid/settled display.
8. Exercise return/refund intents without executing a refund.
9. Assert audit receipt, actor/device, location, event correlation and source timestamps.
10. Run cross-tenant and cross-location denial, concurrency, duplicate request, rollback and real-Mongo suites where test infrastructure is explicitly configured.
11. Browser proof on local synthetic data only; record screenshots and exact commit/test evidence.

### Acceptance criteria
- 100% tenant/location isolation on tested commands.
- Identical command replay produces one durable sale; divergent replay rejects.
- No duplicate stock movement under retry/concurrency.
- Sale, tender intent, execution and settlement remain separate states.
- No external provider calls or real personal data.
- API errors are visible; unavailable data cannot be presented as zero stock/zero sales.
- All read projections disclose source and freshness.

## 8. Partnership pilot proposal — gated

**Pilot concept:** one agreed 500 Meters shop, or a small cohort selected by their operations team, after written technical and commercial approval. Start with one online till + stock-receipt + stock-depletion + cash-up workflow; include electronic tender only after a separate Kennel provider certification.

### Workstreams
1. Shop/tenant/location and operator identity mapping.
2. Product/SKU/barcode and price catalogue mapping.
3. Online till, sale and receipt.
4. Stock ledger and goods receiving.
5. Cash-up and operational dashboard.
6. Optional provider tender execution, after approved financial integration.
7. Shop support, training and incident operations.

### Jointly agreed metrics
- Till availability and transaction completion rate.
- Sale receipt readback latency.
- Sale-to-stock movement reconciliation.
- Stock count variance and stockout rate.
- Cash-up variance.
- Goods receipt / supplier fulfilment accuracy.
- Operator training completion and adoption.
- Cost per shop, support response and recovery time.

Do not pre-set target values until baseline and shop conditions are measured.

## 9. Immediate engineering sequence

1. Finish route discovery across FastAPI and legacy Express server trees, including router mounts and database providers.
2. Trace each procurement endpoint from client call to route, auth dependency, handler, model/registry, transaction, audit and tests.
3. Locate canonical product/location and stock models; inspect all references to inventory movement and product IDs.
4. Inspect Kennel provider adapters, execution command authorization, provider transport, webhook/callback ingestion and settlement registries/tests.
5. Inspect generic PWA/mobile infrastructure; report clearly if no POS offline support exists.
6. Create test-only synthetic fixture and test vertical slice only after route/authorization design is known.
7. Build an investor/partner demonstration using only certified capabilities and synthetic data.

## 10. Evidence and limitations

- This map was assembled by reading the repository files on the discovery branch and searching repository code.
- No local Python compilation, Pyright, pytest, frontend build, MongoDB integration, browser test or live provider test was run through GitHub file access.
- No deployment, production change, paid resource, partner API, live shop, payment or external message was created.
- The exact route-to-handler-to-registry map for procurement and POS remains open; API composition evidence only shows the inspected canonical app does not mount a POS/procurement router.
- Search is bounded and can miss dynamically registered, legacy, plugin or separately mounted services. Continue direct tree/route tracing before a definitive absence claim.
- The RetailDashboard remains unsuitable for a live partner demo until its tenant authority, endpoint ownership, error states, data sources and interactions are replaced or proven. The separate POSWorkspace is the correct demonstration surface, but only the online sale/cash-evidence path is ready for a synthetic demo; product catalogue, stock movement, offline mode and provider execution are not.
- All findings must be refreshed against exact branch head before certification.

**Completion rule:** A work package is DONE only when its complete connection matrix is evidenced and its runtime tests pass. A design note or file search is not certification.

**END OF FORENSIC MAP — HISTORICAL SECTION MARKER**

## 11. POS vertical slice — implementation decision

Do not create a second POS router or duplicate IAM vocabulary. The current branch already contains the route, service, exact permission-operation bindings, POS entitlement check, location assignment authority, transaction orchestration and registry composition.

Next certified deliveries, one primary file per delivery:
1. Implemented: tests/integration/test_pos_workspace_http_real_mongo.py uses a real writable replica set, synthetic active POS entitlement and location assignment, and HTTP create/replay/readback. It proves identical replay, divergent replay rejection, persisted readback and denial at an unassigned location. The test injects the already-admitted IAM context, so it does not independently certify token authentication or IAM issuance. Cross-tenant HTTP denial, transaction rollback and concurrent HTTP commands remain additional certification.
2. Add/verify HTTP command tests for tender intent and cash evidence; assert no payment/settlement state appears.
3. Add explicit test-only Kennel provider injection for execution bridge certification; never bind a fake provider in production server.py.
4. Decide whether an approved real provider adapter and current operator/device execution authority can be made available. Until then the runtime provider remains unbound and execution endpoints remain 503.

CI observation at commit 806f3e8c4d5f591a83867aae618d89e7ea59e8cc: GitHub Actions reported WILSY Repository Integrity success and Deputy device provenance certification success. The latter's job ran Deputy-specific checks, not POS tests. These workflow results do not certify the POS HTTP path. No local pytest, Pyright, compile, frontend build, browser test or real-Mongo POS HTTP certificate was executed by this discovery task.
## 12. Procurement, supplier, purchase-order and inventory backend findings

### Procurement UI and API boundary

- client/src/services/procurementService.js exposes browser calls for vendors, purchase orders, contracts, inventory and sourcing under /procurement/* and supplies X-Tenant-ID/query tenant values. Those are client request parameters, not proof of server-side authority.
- client/src/components/procurement/ProcurementDashboard.jsx is intentionally fail-closed. It states that Python EOS does not expose a verified procurement route and persistence contract in this build; it sends no request and does not convert missing source data into an empty list or zero balance. Preserve this behavior. Its authority-boundary test explicitly protects the no-command/no-fabricated-data posture.
- The complete tools/eos/api directory on this branch contains no procurement, vendor, purchase-order, product-master or inventory router. The runtime server composition does not mount a procurement router. The repository's recursive Git tree contains no purchase-order model/registry, inventory model, stock movement ledger, barcode registry or retail product master path.
- client/src/services/productService.js is a product-management workspace for roadmaps, releases, user research, requirements and prototypes. It is not the retail product catalogue. tools/eos/saas/entitlement/product_catalogue.py is the WILSY SaaS module entitlement catalogue, not shop goods.

### What canonical backend does exist

- tools/eos/saas/domain/vendor.py defines immutable tenant-local VendorIdentity. It excludes payment destinations, bank/card credentials and settlement state. Vendor revisions use tenant-scoped expected-revision predicates.
- tools/eos/saas/billing/vendor_registry.py persists vendor identity in the vendors collection, with tenant/vendor uniqueness, revision CAS, idempotency receipts and a durable audit-intent delivery boundary. It is a vendor identity registry, not a supplier onboarding/qualification or purchase-order workflow.
- tools/eos/saas/domain/vendor_bill.py defines VendorBill accounts-payable obligation truth: vendor/payable identity, invoice/source reference, currency, gross/outstanding amounts, issue/due dates, obligation state and approval projection state. It is an AP bill, not a purchase order or goods receipt.
- tools/eos/saas/billing/vendor_bill_registry.py persists tenant-scoped bills, checks that the vendor belongs to the same tenant, supports durable command receipts, expected-revision updates and approval projection. It explicitly states that it does not execute or settle payment.
- tools/eos/saas/domain/vendor_bill_command.py and vendor_bill_command_registry.py provide durable AP command identity and idempotency/sequence receipts.
- tools/eos/saas/billing/vendor_bill_release_orchestrator.py obtains a bounded release authorization against an approved effective financial approval result. Its own contract states that it creates release evidence only and never executes money.
- VendorBillFinancialExecutionRequest issuance creates a request bound to the release authorization and opaque payment-destination reference. The subsequent execution remains in Kennel EOS; no retail supplier payment route was found.
- Real-Mongo integration suites exist for vendor registry, vendor bill registry, vendor bill command registry, vendor bill release authorization registry and vendor bill release orchestration. These certify underlying AP/vendor primitives, not a procurement HTTP interface.

### Missing lifecycle links for 500 Meters

Supplier application/verification -> supplier catalogue and commercial terms -> purchase requisition -> maker/checker PO approval -> purchase order -> supplier acknowledgement -> fulfilment -> goods receipt -> stock movement -> invoice/AP bill -> approval -> Kennel release/execution -> settlement reconciliation.

Only vendor identity and invoice/AP bill stages have canonical data primitives. Supplier qualification, catalogue/price agreement, requisition, purchase order, goods receipt and stock movement are not established as canonical EOS records on this branch. Do not infer that a VendorBill can stand in for a PO.

### Next procurement engineering decision

Do not wire the existing ProcurementDashboard to /procurement/* until a server-owned route and command contract exists. The next safe design is a separate procurement bounded context that reuses VendorIdentity and Kennel AP without duplicating them, and defines supplier application, requisition/PO, goods receipt and stock events with exact tenant/location IAM and caller-owned transactions. Its financial release path must hand off to Kennel only after independent approval evidence.
## 13. Offline/mobile and demonstrable POS workspace

### Existing browser capabilities (not a till offline mode)

- client/src/utils/telemetryHelper.js contains an IndexedDB-backed queue named WilsyTelemetryDB/pendingEvents, with an in-memory fallback and exponential-backoff batch sender. This is telemetry delivery, not a commercial sale/tender command journal. It does not prove offline sale capture, offline payment, stock reservations or later financial reconciliation.
- client/src/services/legalOperationsService.js contains IndexedDB use for Deputy device-key storage. That is device identity/key custody, not a POS offline transaction queue.
- No service-worker registration, Workbox asset, PWA offline cache, native mobile app, barcode scanning integration or POS-specific offline event sync was found in the complete branch tree/code search.

### Correct demo surface

Use the protected /pos route in client/src/App.jsx, which mounts client/src/components/pos/POSWorkspace.jsx—not RetailDashboard.jsx. The component retrieves assigned locations from /pos/locations, then submits sale and commercial evidence commands to the authenticated POS API. It does not allow the browser to select tenant or principal identity. Its current UI allows manual product ID/SKU/description and monetary line fields; it has no canonical catalogue lookup, barcode scanner, stock availability or goods-receipt interface. Routine status feedback was converted to compact semantic foreground text using the shared light/dark status tokens; missing assignment is attention, source failure is danger and a persisted command is success without a paid/settled claim.

### Synthetic demonstration sequence

1. Use an isolated synthetic tenant with active POS entitlement and an owner-issued ACTIVE location assignment for the demo cashier. Do not use MASTER, a production tenant or a real shop.
2. Sign in through the existing EOS identity path and open the POSWorkspace route in the local development client. Do not create a demo-only auth bypass.
3. Confirm the UI loads only the authenticated principal's assigned locations.
4. Create a synthetic sale using a synthetic SKU/product ID, then retrieve it and show the persisted sale ID, line items, total and fingerprint.
5. Record cash tender evidence for the exact amount; show the resulting commercial evidence and do not call it bank settlement.
6. Create a non-executed card/bank tender intent to demonstrate the boundary. Do not press electronic execution while the runtime provider orchestrator is unbound.
7. Create a return intent and refund intent without executing the refund.
8. Demonstrate idempotent replay and divergent replay rejection through the automated real-Mongo certificate; browser UI should surface the conflict clearly.
9. Show that an unassigned location is denied and that missing source data never becomes a zero balance.
10. Capture the exact branch commit, CI run URLs, synthetic fixture IDs, browser screenshots and known limitations in the pilot evidence pack.

### Pilot readiness classification

**Demonstrable now in CI:** protected /pos route contract, POS API/service contract, location authority, sale persistence/replay/readback, UI component tests, semantic status text, cash/tender/return/refund intent boundaries.

**Not yet a partner-ready live pilot:** actual authenticated browser session on the local app has not been independently certified; no retail product master/barcode, stock ledger, purchase-order/goods-receipt lifecycle, offline POS queue or bound payment provider exists. A controlled shop pilot needs these gaps scoped and accepted by 500 Meters, with written approval and a nonproduction deployment budget.
## 14. Protected cashier route and semantic status delivery

- client/src/App.jsx now mounts POSWorkspace at protected /pos inside the authenticated application shell. It admits only an authenticated user session outside system-services sessions; it does not create or infer POS permissions. EOS location listing and command endpoints remain the sole authority and reject unauthorized users.
- /pos is included in the application's authenticated protected-path admission list so direct refresh/deep-link does not redirect it to the home route.
- POSWorkspace routine feedback is no longer rendered as a banner. It uses a compact live status line with shared semantic foreground tokens: neutral guidance, blue loading/progress, amber missing location, red source/command failure and green persisted command. Execution evidence remains separate from settlement and is not styled as a settled/paid claim.
- Browser tests now assert the protected route contract, missing-location attention state, source-failure danger state and persisted-command success state. The POS workflow includes these tests and the HTTP-to-real-Mongo test.
- These are component/source contract tests, not a full authenticated browser journey against a running local API. The latter remains a demonstration gate.
## 15. Exact-head certification evidence

At branch code commit ea9049567923f8d2d70c14e6da54fa79f4e1d7f3 and the documentation-only PR head ffc3c6059122fe82c74debe0779b19eba2867184, GitHub Actions completed the POS authenticated workspace and evidence certification successfully:

- POS client: 2 test files, 10 tests passed. This includes the POS workspace UI, protected /pos route contract, attention/success/error states and shared inverse semantic-token contrast checks.
- POS Python: 89 tests passed, including the HTTP-to-real-Mongo create/replay/readback and unassigned-location denial test, existing tenant/location isolation, replay, evidence, return/refund capacity and concurrency tests.
- POS authority compilation and an isolated writable Mongo replica set initialized successfully.
- Repository integrity passed at the current PR head.
- HR19 Interview Operations, HR16 Founder Corporate Evidence, Headquarters Source Wiring, Authenticated Six-Module Workspace Journey and Deputy device provenance certification also passed at the current PR head. These runs confirm the adjacent existing workflows were not broken by the protected /pos route addition.
- EOS Daily Work Durable Journey and WILSY Daily Execution Client certification were still running when this evidence section was authored; no result is claimed for them until their workflow conclusions are complete.

**Scope of this certificate:** synthetic tests and CI-only ephemeral Mongo. The integration test injects an already-admitted tenant authorization context, so it does not independently certify the end-user token -> IAM issuance -> real browser session chain. A local authenticated browser demonstration is still a runbook gate. No live shop, external provider, production tenant or partner API was used.

---

ARTIFACT: docs/partnerships/500-meters/FORENSIC-ROUTE-AUTHORITY-MAP.md
VERSION: v0.6.1-500METERS-SOVEREIGN-METADATA-20261219
AUTHORITY BOUNDARY: Discovery evidence only; no partner, IAM, deployment or production authority.
TENANT POSTURE: Tenant/location findings are scoped; synthetic fixtures only.
FAIL-CLOSED POSTURE: Bounded findings are not proof of absence; exact-head refresh and runtime evidence are required.
FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no payment execution or settlement truth is asserted.
END OF WILSY OS SOVEREIGN ARTIFACT
