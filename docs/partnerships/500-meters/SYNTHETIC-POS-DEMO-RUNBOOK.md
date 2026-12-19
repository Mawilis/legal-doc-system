# WILSY OS × 500 Meters — Synthetic POS Demonstration Runbook

**Version:** v1.0.0-500METERS-SYNTHETIC-POS-DEMO-20261219  
**Branch:** `eos/500meters-partnership-discovery-20261219`  
**Classification:** INTERNAL ENGINEERING DEMONSTRATION — SYNTHETIC DATA ONLY  
**Production / partner effect:** None.

## 1. Demonstration objective

Demonstrate that WILSY OS can authenticate a cashier, resolve an EOS-assigned shop location, record a commercial sale, retrieve persisted sale evidence, record cash evidence and create bounded return/refund intents—without claiming stock movement, electronic payment execution or settlement.

The demonstration uses the authenticated POS workspace at `/pos`, backed by the existing `/api/pos` router and M9 commercial registry.

## 2. Preconditions

- Use the 500 Meters discovery branch in an isolated local development worktree; do not switch or overwrite the existing HR engineering working tree.
- Use nonproduction API/database configuration only. No paid AWS activation or production deployment.
- Use a synthetic tenant, synthetic cashier identity, synthetic location, synthetic product/SKU and synthetic sale references.
- The synthetic cashier must already have an authenticated EOS session, current POS_OPERATOR authority, an ACTIVE POS product entitlement and an ACTIVE location assignment issued by an authorized owner. Browser-supplied tenant/principal/location values are not authority.
- Confirm POS workspace startup indexes are ready. If not, stop; the API must fail closed.
- No live payment provider is configured in the inspected runtime. Do not press the electronic execution controls.

## 3. Launch and run

1. Start the local EOS API and client using the repository's existing nonproduction developer workflow.
2. Sign in as the synthetic POS cashier using the normal EOS authentication and legal-admission path. Do not create a test-only auth bypass.
3. Open `/pos` in the authenticated application shell.
4. Confirm the assigned-location selector displays only the synthetic shop location returned by EOS.
5. Enter a synthetic product ID, SKU, description, quantity, unit price, tax and discount. This build has manual product entry; there is no canonical retail product master or barcode lookup.
6. Create the sale. Confirm the UI shows the persisted command state and the API returns the sale record.
7. Retrieve the same sale. Compare sale ID, tenant/location scope, line details, currency and total against the persisted API readback.
8. Record cash received for the exact due amount. Confirm a separate cash evidence record is returned.
9. Record a CARD/BANK tender intent only if useful to demonstrate the distinction between tender intent and payment execution. Do not execute it.
10. Create a return intent and refund intent without executing a refund.
11. Attempt an unassigned location only in the automated test harness; confirm the server rejects it. Never probe a real tenant's location IDs.
12. Repeat the identical sale command in the automated real-Mongo certificate and confirm one durable sale; change the payload under the same identity and confirm conflict rejection.

## 4. What the demonstration proves

- Authenticated application route exists at `/pos`; it is inside the protected app shell.
- EOS returns the cashier's assigned locations.
- POS route checks exact tenant permission, active POS entitlement and active location assignment.
- Sale creation is transactionally persisted and read back through the canonical registry.
- Exact replay is idempotent; divergent replay rejects.
- Cash evidence, tender intent, return intent and refund intent are separate commercial facts.
- The browser cannot establish tenant or principal identity.
- POS does not assert payment execution or settlement.

## 5. What it does not prove

- No supplier onboarding, product master, barcode scanning, stock movement, purchase order, goods receipt, stock count, shrinkage or inventory valuation.
- No offline/mobile till, local sale journal, offline authorization permit or sync/reconciliation.
- No live card, bank, wallet, PayShap, refund or settlement.
- No production security certification, real shop readiness, shop connectivity, terminal/device certification or partner API integration.
- No 500 Meters partnership, sponsor approval, API access or live shop pilot.

## 6. Stop conditions

Stop the demonstration and retain the error evidence if:
- the assigned location cannot be resolved;
- POS startup indexes are not ready;
- entitlement or location authority is missing or stale;
- tenant/location scope differs from the synthetic fixture;
- a sale readback differs from the command;
- an identical replay creates a duplicate;
- a divergent replay is accepted;
- the UI presents pending or unavailable data as zero/empty success;
- a tender intent is presented as paid/settled;
- any electronic execution control attempts a provider call.

## 7. Evidence pack

Record:
- exact branch and commit SHA;
- POS certification workflow run URL and conclusion;
- authenticated route screenshot at `/pos`;
- synthetic tenant/location/cashier fixture references (never secrets);
- sale request idempotency key, sale ID and persisted readback;
- cash evidence ID;
- replay and denied-location test results;
- known gaps from Section 5.

Keep screenshots free of real personal information and credentials.

## 8. Path from demonstration to controlled partner pilot

A live pilot requires a joint 500 Meters discovery and written agreement on shop identity, product/SKU/barcode authority, price/tax rules, supplier and purchase-order lifecycle, goods receipt, stock movement, support, data protection, hosting, connectivity, success metrics and budget. Electronic payments require separate Kennel provider certification and explicit authorization. No live shop should be enrolled before those gates are approved.

**Current classification:** Synthetic online POS demonstration is prepared. Controlled live-shop pilot is not yet authorized or certified.
