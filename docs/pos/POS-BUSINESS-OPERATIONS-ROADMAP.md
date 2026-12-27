# WILSY OS POS — Business Operations Product Blueprint

**Status:** Product architecture and implementation plan  
**Scope:** Retail-first, extensible to hospitality, wholesale and service businesses  
**Authority:** Python EOS owns tenant, role, location, commercial, inventory and payment decisions.  
**Safety:** No production activation, paid provider, payment execution or live merchant data is implied by this plan.

## Product thesis

POS must be a business operating system, not a cashier-only form. Checkout is one workflow among several. The product should let a business coordinate sales, people, stock, suppliers, customers, locations and management decisions using one governed source of truth.

## Operating personas and workspaces

| Persona | Primary workspace | Intended outcomes |
|---|---|---|
| Business owner / executive | Business overview | Trading health, location comparisons, exceptions, margin and cash visibility |
| Store manager | Store operations | Shift oversight, approvals, exceptions, staffing and location performance |
| Sales associate / POS operator | Checkout | Fast barcode-led basket, customer context, quote/order conversion and receipt |
| Inventory & procurement operator | Stock and purchasing | Reorder proposals, purchase orders, receiving, stock counts and transfers |
| Customer service | Customer and order care | Customer history, order lookup, exchanges, returns and case follow-up |
| Finance / auditor | Reconciliation and audit | Tender evidence, payment settlement references, variance review and immutable audit trail |

A UI role selector must never grant authority. The server must derive the current business role, active IAM assignment, tenant membership, product entitlement and location assignment. The interface may show the workspaces supported by those server-projected capabilities only.

## Core business workflows

### 1. Commerce and checkout
- Search and scan catalogue products; resolve variants, price, tax and availability from EOS.
- Build multi-line baskets, change quantities, remove lines and save/resume carts.
- Generate transaction references automatically; expose them for receipt and lookup, not as required user input.
- Attach an existing or newly captured customer where customer consent and CRM authority permit.
- Support quotes, orders, deposits/lay-bys, account sales and fulfilment only when their domain authorities exist.
- Keep price overrides, discounts, voids and manager overrides behind explicit permission and approval rules.

### 2. Inventory control
- One stock movement ledger for sales, goods receipts, transfers, returns, damage and approved adjustments.
- Location- and warehouse-scoped stock positions with movement history.
- Full and cycle counts with expected-versus-counted variance, independent approval where policy requires it.
- Reorder points and suggested replenishment based on demand and supplier lead times.
- Never treat a return request as a stock receipt. Stock returns require inspected, authorized receipt into a defined disposition.

### 3. Procurement and supplier operations
- Supplier catalogue and terms, draft purchase orders, maker-checker approval, partial goods receipts and supplier returns.
- Every receipt must reference an approved purchase-order line and post inventory movements atomically.
- Separate purchasing creation, approval and receiving permissions.
- Existing WILSY source already contains purchase-order creation, approval, goods receipt and inventory movement services plus a distinct `tenant_pos_procurement_operator` business role. The browser workbench must expose these through server-backed supplier and product selection before claiming procurement is usable end-to-end.

### 4. Customer and loyalty operations
- Consent-aware customer profiles and purchase history shared across approved channels.
- Customer groups, preferences, loyalty earn/redeem, promotions and customer-service notes.
- Minimize personal data and enforce purpose, consent and retention boundaries.
- This is a product gap in the current POS API/UI; do not fake customer records or loyalty balances.

### 5. Workforce and location operations
- Explicit staff-to-location assignment, role-specific workspaces, device/register accountability and shift handover.
- Manager approvals for restricted discounts, voids, price changes, stock adjustments and refunds.
- Track sales attribution and staff performance only from authoritative, auditable events.
- Existing POS role eligibility includes `tenant_pos_operator` and `tenant_pos_procurement_operator`; a practice environment must seed distinct synthetic principals and role assignments before demonstrating both personas.

### 6. Management intelligence
- Sales by period, product, category, staff, channel and location.
- Gross margin and cost-of-goods-sold only when verified cost snapshots and accounting policy are available.
- Stock ageing, sell-through, stock-outs, shrinkage, reorder recommendations and supplier performance.
- Tender reconciliation must distinguish recorded intent, provider execution, settlement and bank reconciliation.
- Current commercial summary is a read-only count of sale states, not revenue or settlement reporting. Expand only from authoritative records.

### 7. Omnichannel and integrations
- Shared order, customer and stock context for in-store, ecommerce, pickup, delivery and ship-from-store.
- Explicit integration contracts for payment providers, accounting, ecommerce, tax and logistics.
- Idempotent event delivery, reconciliation, replay controls and exception queues.
- Offline checkout is a separate high-risk design: encrypted local journal, device identity, bounded offline policy, conflict resolution and audited sync. Do not label the current POS offline-capable.

## Current implementation evidence and gaps

| Capability | Current source evidence | Product status |
|---|---|---|
| Authenticated checkout | EOS retail sale endpoint, catalogue price/tax snapshots, stock deduction | Implemented source path; browser UX being expanded |
| Generated transaction reference | Client now generates a sale reference automatically | Implemented in current work branch |
| Multi-line basket | Client now submits multiple product references and quantities | Implemented in current work branch; exact-head tests pending |
| Business overview | EOS read-only commercial summary counts | Implemented as first overview surface; not financial analytics |
| Shift and cash-up | EOS shift lifecycle and cash evidence | Implemented source path |
| Tender / return / refund intent | Commercial evidence endpoints | Intent only; no implication of payout or settlement |
| Procurement | EOS PO creation, maker-checker approval, goods receipt and stock ledger services | Backend present; integrated browser workflow incomplete |
| Procurement operator | Separate tenant business role and operation eligibility | Policy present; distinct synthetic practice actor and UI journey incomplete |
| Customer profiles / loyalty | No POS customer/loyalty API evidenced in current route | Not implemented |
| Multi-location transfers / cycle counts | No complete POS workflow evidenced in current route | Not implemented |
| Omnichannel orders / fulfillment | No POS order orchestration evidenced in current route | Not implemented |
| Offline-first till | No POS offline journal or conflict protocol evidenced | Not implemented |
| Financial execution | Kennel EOS is separate execution authority | Not claimed by POS |

## Delivery sequence

1. **Checkout usability:** generated sale IDs, multi-line basket, clear item/stock actions, readable joined controls and receipt/lookup continuity.
2. **Practice environment:** run the POS company inside Engineering → Practice environments; keep it isolated from the live tenant and existing HR practice company.
3. **Role-based POS practice:** seed separate synthetic POS operator and procurement operator principals; verify their distinct permissions and location assignments; add manager/owner review only where policy allows.
4. **Procurement browser workflow:** source-backed supplier/product search, draft PO, independent approval, partial receipt and stock readback.
5. **Inventory operations:** stock count, variance approval, transfer and exception handling against immutable movements.
6. **Customer and order operations:** consent-aware customer lookup, order history, quotes/holds and returns/exchanges.
7. **Management intelligence:** authoritative sales, margin, stock, staff and multi-location reporting.
8. **Integrations and offline:** independently designed and certified payment, accounting, ecommerce, delivery and offline workflows.

## Non-negotiable truth boundaries

- Browser selections are not permissions; EOS revalidates every command.
- POS sale completion is commercial record persistence, not proof that funds were collected.
- Tender intent is not payment execution; payment execution and settlement remain independently governed.
- Return/refund intent is not a physical stock return or a refund payout.
- A source test, synthetic practice tenant or successful build is not production certification.
- No capability is advertised as live until its source path, authorization, persistence, audit evidence and browser journey are verified.
