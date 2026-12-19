# 500 Meters Partnership — Forensic Route, Authority & Integration Map

**Version:** v0.2.0-500METERS-FORENSIC-MAP-20261219  
**Branch:** `eos/500meters-partnership-discovery-20261219`  
**Baseline:** engineering branch at `8750bc923`, plus discovery artifact `b9b9824`  
**Classification:** FORENSIC DISCOVERY — NOT OPERATIONAL CERTIFICATION  
**Production / live partner effect:** None.

## 1. Findings at a glance

| Work package | Finding | Classification | Gate |
|---|---|---|---|
| POS route -> authorization -> persistence | M9 domain, registry and orchestration exist; the canonical FastAPI composition inspected does not import or mount a POS router. Search did not locate an M9 POS API router. | Emerging canonical backend without demonstrated HTTP wiring | Find router/command entrypoints and prove auth + persistence path before a UI is connected. |
| Procurement / vendors / POs | Client service calls `/procurement/*`, sends `X-Tenant-ID`, broadcasts telemetry and exposes create/update/delete/approve functions. The inspected API composition does not mount a procurement router. Backend authority and route implementation not established. | Client surface / UNKNOWN backend | Trace server routes and legacy Express routes; establish one authoritative EOS path. |
| Inventory / stock ledger | Procurement client exposes inventory operations; RetailDashboard reads an unverified `/api/retail/inventory` projection. No canonical append-only stock movement ledger identified in this pass. | UNKNOWN / REQUIRES FORENSICS | Do not decrement stock on POS finalization until stock event contract and transaction boundary are designed. |
| Product master / barcode | POS line item carries product_id and SKU as strings. No canonical product master, barcode identity registry or price list was established. 500 Meters labels barcode validation as future module on its development site. | Partial identifiers only / UNKNOWN master | Establish product authority and external mapping. |
| Kennel execution / reconciliation | Provider-neutral execution lifecycle, PayShap evidence reconciliation, financial execution reconciliation orchestration and authenticated settlement observation ingestion exist. | Kennel-owned financial capability | POS may create tender intent only. No payment execution without Kennel command authorization; no settlement without authenticated settlement observation and durable correlation. |
| Offline / mobile | Repository search did not identify a dedicated mobile POS app, offline queue, service-worker POS cache or IndexedDB sync protocol. | UNKNOWN / NOT EVIDENCED | No offline claims; design as a separately certified workstream. |
| Synthetic proof | Existing POS sale contracts and real-Mongo integration tests provide a starting point, but no API-to-browser vertical slice is evidenced. | Partial test foundation | Build synthetic-only proof after route and authorization boundary are mapped. |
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

### Route/authority gap

- `tools/eos/api/api_server.py` composition inspected imports and mounts tenant, legal operations, legal acceptance, branding and other legal routers. It does **not** import or mount a POS router.
- Code search did not locate a dedicated POS FastAPI router for M9 sale/tender commands.
- Therefore this pass cannot evidence HTTP authentication, business-role/IAM permission, location membership, request schema, idempotency propagation, caller-owned Mongo transaction, response readback or audit receipts for a POS command.
- The existing registry is a persistence primitive, not an HTTP authorization boundary.
- Do not add a route by merely mounting a new router. First trace existing auth dependencies, command admission patterns, database provider/session ownership, exception mapping, audit evidence and tests.

### Required POS connection matrix

| Layer | Current evidence | Required proof |
|---|---|---|
| Cashier client | RetailDashboard is an analytics projection, not a checkout till | Authenticated cart, scan/search, price, quantity, discounts, tax, cash tender and receipt UX |
| API | No M9 router mount established | Explicit request/response contract and authenticated route |
| Principal / IAM | No POS route guard established | Principal, tenant membership, location membership, cashier permission and device binding |
| Domain | M9 sale/tender/return/refund contracts | Canonical validations, lifecycle transitions and price snapshot semantics |
| Persistence | M9 sale registry | Transaction/session owner, indexes, concurrency, idempotency and readback receipt |
| Stock | No canonical stock ledger established | Atomic/transactionally coordinated sale + stock movement or reliable outbox pattern |
| Audit | Fingerprint/idempotency exist; command audit route not established | Actor/device/location, reason, evidence and immutable command receipt |
| Payments | Tender intent only | Kennel command lifecycle and provider evidence |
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

Repository searches for a dedicated mobile POS, React Native POS, service-worker offline till, IndexedDB queue and offline sync did not return a dedicated POS implementation. This is a bounded search result, not proof that no generic PWA/mobile infrastructure exists.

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
- The RetailDashboard remains unsuitable for a live partner demo until its tenant authority, endpoint ownership, error states, data sources and interactions are replaced or proven.
- All findings must be refreshed against exact branch head before certification.

**Completion rule:** A work package is DONE only when its complete connection matrix is evidenced and its runtime tests pass. A design note or file search is not certification.

**END OF FORENSIC MAP**
