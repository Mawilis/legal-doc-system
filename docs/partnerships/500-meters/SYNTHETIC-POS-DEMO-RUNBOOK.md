# WILSY OS × 500 Meters — Synthetic POS Demonstration Runbook

**Version:** v1.1.0-500METERS-POS-CASHIER-CERTIFIED  
**Branch:** `eos/500meters-partnership-discovery-20261219`  
**Classification:** INTERNAL ENGINEERING DEMONSTRATION — SYNTHETIC DATA ONLY  
**Production / partner effect:** None.

## Sovereign artifact record

- **Authority:** EOS authentication, tenant IAM, POS entitlement, assigned-location authority and canonical POS registries.
- **Tenant boundary:** The synthetic fixture supplies its tenant and cashier; EOS independently authorizes each request and resolves assigned locations.
- **Financial boundary:** POS records commercial and physical-cash evidence only. Kennel EOS exclusively owns electronic payment execution, refund payout and settlement.
- **Security posture:** No test-only authentication bypass, live customer data, production activation or provider execution.
- **Changelog:** v1.1.0 corrects the earlier manual-entry description and records the authenticated cashier workflow now covered by the exact-head browser certificate, including shift cash-up, closeout replay, return intent and refund intent. It narrows inventory claims to the observed sale stock readback and explicitly preserves unproven inventory and settlement capabilities.

## 1. Demonstration objective

Demonstrate the authenticated online POS cashier journey using a disposable synthetic tenant:

**Authenticate → resolve assigned shop → open shift → create sale → read back sale and stock → record cash tender evidence → attach retained cash to shift → reconcile expected drawer → close shift → replay and retrieve immutable closeout → record return and refund intents → read back commercial evidence.**

The workspace is `/pos`, backed by the authenticated `/api/pos` router and canonical POS registries. The browser does not establish tenant, principal, role, location assignment, price, tax or settlement truth.

## 2. Preconditions

- Use the 500 Meters discovery branch in an isolated local development worktree; do not switch or overwrite the existing HR engineering working tree.
- Use nonproduction API/database configuration only. No paid AWS activation or production deployment.
- Use the disposable synthetic tenant, cashier, shop, product/barcode and generated sale/shift references.
- The synthetic cashier must already have an authenticated EOS session, current POS_OPERATOR authority, an ACTIVE POS entitlement and an ACTIVE location assignment issued through the authorized EOS path.
- Confirm POS startup indexes are ready. If not, stop; the API must fail closed.
- Do not configure or invoke a live payment provider. Do not use live shop, customer or payment data.

## 3. Launch and manual browser acceptance

1. Start the local EOS API and client using the repository's existing nonproduction developer workflow.
2. Sign in through the normal EOS authentication and admission path as the synthetic cashier. Do not create a test-only auth bypass.
3. Open `/pos` in the authenticated application shell.
4. Confirm the assigned-location selector displays the synthetic shop returned by EOS.
5. Open a shift with a unique synthetic reference and an opening float in minor currency units.
6. Create a sale using the synthetic product ID or GS1 barcode and a positive quantity. Price, tax, currency and product snapshot must be resolved by the server-side catalogue/location profile; do not enter or override them in the browser.
7. Read back the sale and compare its sale ID, tenant/location scope, commercial snapshot and total with the command result.
8. Refresh stock on hand and verify the observed quantity change for the synthetic sale. This is not a certification of the full inventory lifecycle.
9. Record a cash tender with cash received greater than or equal to the amount due. Verify amount due, cash received and change due in the returned evidence.
10. Attach that verified cash evidence to the active shift. Confirm the drawer contribution is cash received less change, not gross cash received.
11. Enter the physical closing cash count. Compare it with expected drawer balance and inspect the recorded variance.
12. Close the shift. Retrieve the closed shift and verify the read-only closeout and fingerprint.
13. Replay the exact close command with the original idempotency key and payload; it must return the same closeout. A divergent payload under that key must fail closed.
14. Record a return intent and a refund intent against the synthetic sale. Read back both as distinct commercial evidence facts. Do not interpret either intent as returned stock, an approved refund, a refund payout or settlement.
15. Confirm the final sale readback contains the separate cash, return and refund evidence and that POS financial state remains `NOT_ASSERTED_BY_POS`.

For browser certification, the automated authenticated synthetic cashier workflow exercises this journey against disposable infrastructure. Manual owner/browser acceptance remains a separate step and must be recorded independently; an automated Playwright pass is not evidence that the owner has completed that manual check.

## 4. What the current automated certificate proves

At commit `6bdd027ddd052e193d1a45f80c9d637779bf6879`, the POS authenticated workspace and evidence certification workflow completed successfully:

- Workflow: [POS authenticated workspace and evidence certification](https://github.com/Mawilis/legal-doc-system/actions/runs/50539672690)
- Browser result: one authenticated synthetic cashier browser test passed with zero failures.
- EOS bootstrap and assigned synthetic location resolved for the authenticated fixture.
- Shift opening, server-priced catalogue sale, sale readback and stock-on-hand readback completed.
- Cash tender evidence persisted; cash change was excluded from the shift's retained-cash contribution.
- Expected drawer, physical closing count, variance and closed-shift fingerprint were returned.
- Exact close replay returned the same closeout; divergent replay was rejected; historical closeout readback matched.
- Return intent and refund intent were recorded separately and appeared in final commercial-evidence readback.
- POS did not assert payment execution or settlement.

The same exact-head check also passed repository integrity and engineering isolated verification. These results certify the stated synthetic workflow only; they do not certify every repository workflow or the whole retail platform.

## 5. What it does not prove

- Complete product information management, supplier onboarding, purchase orders, goods receipt, stock counts, transfers, shrinkage, returns disposition, inventory valuation or multi-location replenishment.
- Barcode scanner hardware certification, offline/mobile till, local sale journal, offline authorization permits or conflict-safe synchronization.
- Card, bank, wallet, PayShap, provider refund execution, payout, reconciliation or settlement.
- Production security certification, real shop readiness, shop connectivity, terminal/device certification, operational support or partner API integration.
- 500 Meters partnership, sponsor approval, API access, commercial agreement or live shop pilot.
- Global tax, fiscal receipt, consumer protection, privacy and retail regulatory compliance across jurisdictions.

A recorded sale, cash tender, return intent or refund intent is not payment execution or settlement. A sale stock readback does not establish the complete inventory lifecycle.

## 6. Stop conditions

Stop and retain the error evidence if:
- the authenticated EOS session or assigned location cannot be resolved;
- POS startup indexes are not ready;
- entitlement or location authority is missing or stale;
- tenant/location/principal scope differs from the synthetic fixture;
- catalogue price/tax/currency is browser-controlled;
- sale, cash, shift or evidence readback differs from the command;
- an exact replay creates a duplicate or a divergent replay is accepted;
- expected drawer arithmetic includes change returned to the customer;
- a closed shift can be mutated through its historical read surface;
- the UI presents pending/unavailable data as zero or successful;
- a tender, return or refund intent is presented as executed, paid or settled;
- any electronic execution control attempts a provider call.

## 7. Evidence pack

Record:
- exact branch and commit SHA;
- POS certification workflow URL, run ID and conclusion;
- browser screenshot from the synthetic route;
- synthetic tenant/location/cashier fixture references (never secrets or bearer tokens);
- sale and shift references, cash evidence ID and final commercial-evidence readback;
- expected drawer, counted cash, variance and closeout fingerprint;
- exact and divergent replay outcomes;
- manual owner/browser acceptance separately from automated certification;
- known gaps from Section 5.

Keep screenshots free of real personal information and credentials.

## 8. Path to a controlled partner pilot

A live pilot requires joint discovery and written agreement on shop identity, product/SKU/barcode authority, price/tax rules, supplier and purchase-order lifecycle, goods receipt, inventory controls, return disposition, support, data protection, hosting, connectivity, success metrics and budget. Electronic payments and refunds require separate Kennel EOS provider certification and explicit authorization. No live shop should be enrolled before those gates are approved.

**Current classification:** Authenticated synthetic online cashier workflow is automated-certified. Owner browser acceptance and the broader retail capabilities above remain separate gates. A controlled live-shop pilot is not authorized or certified.

---
**ARTIFACT:** SYNTHETIC-POS-DEMO-RUNBOOK.md  
**VERSION:** v1.1.0-500METERS-POS-CASHIER-CERTIFIED  
**AUTHORITY BOUNDARY:** Describes synthetic POS evidence only; does not grant business, IAM or financial execution authority.  
**TENANT POSTURE:** Synthetic disposable tenant and EOS-authorized cashier/location only.  
**FAIL-CLOSED POSTURE:** Any scope, replay, evidence or authority mismatch stops the demonstration.  
**FINANCIAL EXECUTION AUTHORITY:** Kennel EOS exclusively.  
**END OF WILSY OS SOVEREIGN ARTIFACT**
