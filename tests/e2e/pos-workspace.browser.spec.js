/**
 * TITLE: WILSY OS authenticated synthetic POS cashier browser certificate
 * VERSION: v1.12.8-POS-ACTIVE-SHIFT-CASHUP-VISIBILITY
 * AUTHORITY: Canonical EOS authentication, tenant IAM, POS entitlement and location assignment.
 * EPITOME: Exercise the protected /pos workspace with the existing disposable authenticated cashier and prove persisted sale and cash evidence readback.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/e2e/pos-workspace.browser.spec.js
 * COLLABORATION / OWNERSHIP: POS workspace, browser certification runner and EOS POS API.
 * CERTIFICATION / UPDATE DATE: 2026-12-19
 * CHANGELOG: v1.12.8-POS-ACTIVE-SHIFT-CASHUP-VISIBILITY checks the expected drawer balance only after navigating to the Shift & cash-up panel, respecting the compact tabbed workspace visibility contract.
 * CHANGELOG: v1.12.7-POS-EXACT-CHECKOUT-QUANTITY scopes the checkout quantity selector exactly so it cannot match the similarly labelled return-quantity input; cashier journey and business assertions remain unchanged.
 * CHANGELOG: v1.12.5-POS-OPERATOR-SHIFT-LABELS drives the authenticated journey through the neutral Open shift action and POS operator workspace language.
 * CHANGELOG: v1.12.4-RETAIL-OPERATIONS-PRESENTATION-CERT asserts the authenticated POS operator is presented with product-wide retail-operations language, not a cashier-only product description.
 * CHANGELOG: v1.12.3-POS-RETAIL-WORKSPACE-CERT verifies the authenticated POS exposes business overview, checkout, shifts, sale lookup, tender evidence and returns/refunds as distinct retail-operation workspaces.
 * CHANGELOG: v1.12.2-POS-TASK-NAVIGATION-CERT navigates the authenticated browser journey through the dedicated shift, checkout, sale lookup, tender evidence and returns workspaces before interacting with their source-owned controls.
 * CHANGELOG: v1.12.1-POS-READBACK-VISIBILITY asserts the visible non-settlement financial-state readback after retrieving the sale and evidence. v1.12.0-POS-CASHIER-EXECUTION-BOUNDARY verifies no direct payment or refund execution controls are exposed in the authenticated cashier workspace; retains intent-only evidence and Kennel EOS financial execution separation. v1.11.0-POS-RETURN-FIELD-LOCATORS uses the current single return SKU and distinct Return quantity labels in the authenticated browser flow; preserves the authenticated tenant selector when replaying the close command outside the UI request interceptor and asserts that the replay remains scoped to the fixture tenant.  proves over-tender change is excluded from net drawer movement: R3000 received, R500 change returned, R2500 added to expected drawer. v1.8.0-GS1-BARCODE-SNAPSHOT-PROVENANCE proves barcode provenance.
 * HISTORICAL CHANGELOG: v1.0.0-POS-AUTHENTICATED-CASHIER-BROWSER-CERT uses the existing UUID-disposable browser-cert fixture's POS_OPERATOR, ACTIVE POS entitlement and ACTIVE assigned shop; no test-only auth bypass.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: Synthetic disposable tenant and principal only; access token is loaded in browser memory and never logged or persisted to repository.
 * TENANT BOUNDARY: Exact tenant and POS cashier principal are sourced from the fixture state; EOS independently resolves tenant and assigned location.
 * AUTHORITY BOUNDARY: The fixture issues canonical EOS authentication and durable synthetic IAM facts; the browser adds no authority.
 * FINANCIAL AUTHORITY BOUNDARY: Cash evidence only; no electronic payment execution or settlement; Kennel EOS remains exclusive.
 */

import fs from 'node:fs';
import { expect, test } from '@playwright/test';

// The disposable bearer is intentionally excluded from Playwright network traces.
test.use({ trace: 'off' });

const statePath = process.env.BROWSER_CERT_STATE;
if (!statePath) throw new Error('BROWSER_CERT_STATE_REQUIRED');
const state = JSON.parse(fs.readFileSync(statePath, 'utf8'));
const actor = state.actors?.pos_operator;
if (!actor?.access_token || !actor?.principal_id || !state.tenant_id) {
  throw new Error('POS_SYNTHETIC_CASHIER_FIXTURE_INCOMPLETE');
}
const baseURL = process.env.BROWSER_CERT_BASE_URL || 'http://127.0.0.1:5174';
const expectedLocation = 'browser-cert-store-01';

test('authenticated synthetic cashier completes sale, cash-up and immutable shift closeout', async ({ browser }, testInfo) => {
  const context = await browser.newContext({
    baseURL,
    viewport: { width: 1440, height: 1000 },
  });
  const page = await context.newPage();

  await page.addInitScript(({ accessToken, tenantId, principalId, email }) => {
    localStorage.setItem('wilsy_auth_token', accessToken);
    localStorage.setItem('token', accessToken);
    localStorage.setItem('tenantId', tenantId);
    localStorage.setItem('wilsy_tenant_id', tenantId);
    localStorage.setItem('wilsy_active_tenant', JSON.stringify({ tenantId, id: tenantId }));
    localStorage.setItem('wilsy_sovereign_user', JSON.stringify({ id: principalId, email, tenantId }));
  }, {
    accessToken: actor.access_token,
    tenantId: state.tenant_id,
    principalId: actor.principal_id,
    email: actor.email,
  });

  try {
    const bootstrapPromise = page.waitForResponse((response) => (
      new URL(response.url()).pathname === '/api/auth/workspace-bootstrap'
      && response.request().method() === 'GET'
    ));
    await page.goto('/');
    const bootstrap = await bootstrapPromise;
    expect(bootstrap.status()).toBe(200);
    const locationsPromise = page.waitForResponse((response) => (
      new URL(response.url()).pathname === '/api/pos/locations'
      && response.request().method() === 'GET'
    ));
    await page.goto('/pos');
    await expect(page.getByRole('heading', { name: 'Point of Sale', exact: true })).toBeVisible();
    await expect(page.getByText('Retail operations · Source-authorized by EOS')).toBeVisible();
    await expect(page.getByRole('button', { name: /Authorize and send to Kennel EOS/i })).toHaveCount(0);
    await expect(page.getByRole('button', { name: /Authorize and send refund to Kennel EOS/i })).toHaveCount(0);
    // Attach the observer before navigation so the first authoritative request cannot be missed.
    const locationResponse = await locationsPromise;
    expect(locationResponse.status()).toBe(200);
    const locationBody = await locationResponse.json();
    expect(locationBody.locations.map((item) => item.location_id)).toContain(expectedLocation);
    expect(locationBody.locations.every((item) => item.tenant_id === undefined || item.tenant_id === state.tenant_id)).toBe(true);
    await expect(page.getByRole('combobox', { name: 'Assigned location' })).toHaveValue(expectedLocation);
    for (const workspace of ['Business overview', 'Checkout', 'Shift & cash-up', 'Sale lookup', 'Tender & cash evidence', 'Returns & refunds']) {
      await expect(page.getByRole('tab', { name: workspace })).toBeVisible();
    }
    await page.getByRole('tab', { name: 'Shift & cash-up' }).click();

    const suffix = testInfo.workerIndex + '-' + Date.now();
    const shiftId = 'POS-SHIFT-BROWSER-' + suffix;
    await page.getByLabel('New shift reference').fill(shiftId);
    await page.getByLabel('Opening float (minor units)').fill('50000');
    const openShiftPromise = page.waitForResponse((response) => (
      new URL(response.url()).pathname === `/api/pos/locations/${expectedLocation}/shifts`
      && response.request().method() === 'POST'
    ));
    await page.getByRole('button', { name: 'Open shift', exact: true }).click();
    const openedResponse = await openShiftPromise;
    const openedBody = await openedResponse.json();
    expect(openedResponse.status(), JSON.stringify(openedBody)).toBe(201);
    const openedShift = openedBody;
    expect(openedShift.shift_id).toBe(shiftId);
    expect(openedShift.status).toBe('OPEN');
    expect(openedShift.cashier_principal_id).toBe(actor.principal_id);
    expect(openedShift.expected_drawer_balance_minor).toBe(50000);
    await expect(page.getByText('Expected drawer balance:')).toBeVisible();
    await page.getByRole('tab', { name: 'Checkout' }).click();

    const saleId = await page.locator('[data-pos-sale-reference]').getAttribute('data-pos-sale-reference');
    expect(saleId).toMatch(/^sale_[a-f0-9-]+$/);
    await page.getByLabel('Product ID or barcode').fill('4006381333931');
    await page.getByRole('spinbutton', { name: 'Quantity', exact: true }).fill('2');
    await page.getByRole('button', { name: 'Add item to sale', exact: true }).click();

    const createPromise = page.waitForResponse((response) => (
      new URL(response.url()).pathname === `/api/pos/locations/${expectedLocation}/retail-sales`
      && response.request().method() === 'POST'
    ));
    await page.getByRole('button', { name: 'Complete sale', exact: true }).click();
    const createdResponse = await createPromise;
    expect(createdResponse.status()).toBe(201);
    const submittedSale = createdResponse.request().postDataJSON();
    expect(submittedSale).toEqual({ sale_id: saleId, lines: [{ product_reference: '4006381333931', quantity: 2 }] });
    const created = await createdResponse.json();
    expect(created.tenant_id).toBe(state.tenant_id);
    expect(created.location_id).toBe(expectedLocation);
    expect(created.sale_id).toBe(saleId);
    expect(created.total_minor).toBe(2500);
    expect(created.lines[0].retail_snapshot_json).toBeTruthy();
    const retailSnapshot = JSON.parse(created.lines[0].retail_snapshot_json);
    expect(retailSnapshot.product_id).toBe('synthetic-product-bread-001');
    expect(retailSnapshot.product_reference).toBe('4006381333931');
    expect(created.status).toBe('COMPLETED_COMMERCIAL');

    await page.getByRole('button', { name: 'Refresh stock on hand', exact: true }).click();
    await expect(page.getByText('Current on hand: 98 EACH')).toBeVisible();
    await page.getByRole('tab', { name: 'Sale lookup' }).click();

    const initialReadbackPromise = page.waitForResponse((response) => (
      new URL(response.url()).pathname === `/api/pos/locations/${expectedLocation}/sales/${saleId}`
      && response.request().method() === 'GET'
    ));
    await page.getByRole('button', { name: 'Load sale and evidence', exact: true }).click();
    const initialReadbackResponse = await initialReadbackPromise;
    expect(initialReadbackResponse.status()).toBe(200);
    const initialReadback = await initialReadbackResponse.json();
    expect(initialReadback.sale.sale_id).toBe(saleId);
    expect(initialReadback.sale.total_minor).toBe(2500);
    expect(initialReadback.financial_state).toBe('NOT_ASSERTED_BY_POS');

    await page.getByRole('tab', { name: 'Tender & cash evidence' }).click();
    await page.getByLabel('Cash received (minor units)').fill('3000');
    const cashPromise = page.waitForResponse((response) => (
      new URL(response.url()).pathname === `/api/pos/locations/${expectedLocation}/sales/${saleId}/cash-tenders`
      && response.request().method() === 'POST'
    ));
    await page.getByRole('button', { name: 'Record cash evidence', exact: true }).click();
    const cashResponse = await cashPromise;
    expect(cashResponse.status()).toBe(201);
    const cashEvidence = await cashResponse.json();
    expect(cashEvidence.tenant_id).toBe(state.tenant_id);
    expect(cashEvidence.location_id).toBe(expectedLocation);
    expect(cashEvidence.sale_id).toBe(saleId);
    expect(cashEvidence.evidence_type).toBe('CASH_TENDER');
    expect(cashEvidence.evidence.amount_due_minor).toBe(2500);
    expect(cashEvidence.evidence.cash_received_minor).toBe(3000);
    expect(cashEvidence.evidence.change_due_minor).toBe(500);

    const attachPromise = page.waitForResponse((response) => (
      new URL(response.url()).pathname === `/api/pos/locations/${expectedLocation}/shifts/${shiftId}/cash-evidence`
      && response.request().method() === 'POST'
    ));
    await page.getByRole('button', { name: 'Attach verified cash to active shift', exact: true }).click();
    const attachResponse = await attachPromise;
    expect(attachResponse.status()).toBe(200);
    const shiftAfterCash = await attachResponse.json();
    expect(shiftAfterCash.expected_drawer_balance_minor).toBe(52500);
    expect(shiftAfterCash.cash_entries).toHaveLength(1);

    await page.getByRole('tab', { name: 'Shift & cash-up' }).click();
    await expect(page.getByText(/Expected drawer balance:/)).toBeVisible();
    await page.getByLabel('Closing counted cash (minor units)').fill('52400');
    const closePromise = page.waitForResponse((response) => (
      new URL(response.url()).pathname === `/api/pos/locations/${expectedLocation}/shifts/${shiftId}/close`
      && response.request().method() === 'POST'
    ));
    await page.getByRole('button', { name: 'Close shift & record cash-up', exact: true }).click();
    const closeResponse = await closePromise;
    expect(closeResponse.status()).toBe(200);
    const closedShift = await closeResponse.json();
    expect(closedShift.status).toBe('CLOSED');
    expect(closedShift.expected_drawer_balance_minor).toBe(52500);
    expect(closedShift.closing_counted_cash_minor).toBe(52400);
    expect(closedShift.closing_variance_minor).toBe(-100);
    expect(closedShift.cash_up_fingerprint).toBeTruthy();

    const originalCloseRequest = closeResponse.request();
    const originalCloseHeaders = await originalCloseRequest.allHeaders();
    const replayHeaders = {
      authorization: originalCloseHeaders.authorization,
      'x-tenant-id': originalCloseHeaders['x-tenant-id'],
      'idempotency-key': originalCloseHeaders['idempotency-key'],
    };
    expect(replayHeaders.authorization).toBeTruthy();
    expect(replayHeaders['x-tenant-id']).toBe(state.tenant_id);
    expect(replayHeaders['idempotency-key']).toBe('shift-close:' + shiftId);
    const exactReplayResponse = await page.request.post(originalCloseRequest.url(), {
      data: originalCloseRequest.postDataJSON(),
      headers: replayHeaders,
    });
    expect(exactReplayResponse.status()).toBe(200);
    expect(await exactReplayResponse.json()).toEqual(closedShift);

    const divergentClose = {
      ...originalCloseRequest.postDataJSON(),
      closing_counted_cash_minor: 52399,
    };
    const divergentReplayResponse = await page.request.post(originalCloseRequest.url(), {
      data: divergentClose,
      headers: replayHeaders,
    });
    expect(divergentReplayResponse.status()).toBe(409);
    expect((await divergentReplayResponse.json()).detail).toBe('POS_SHIFT_ALREADY_CLOSED');

    const shiftReadbackPromise = page.waitForResponse((response) => (
      new URL(response.url()).pathname === `/api/pos/locations/${expectedLocation}/shifts/${shiftId}`
      && response.request().method() === 'GET'
    ));
    await page.getByLabel('Retrieve shift by reference').fill(shiftId);
    await page.getByRole('button', { name: 'Retrieve shift & closeout', exact: true }).click();
    const shiftReadbackResponse = await shiftReadbackPromise;
    expect(shiftReadbackResponse.status()).toBe(200);
    const historicalShift = await shiftReadbackResponse.json();
    expect(historicalShift).toEqual(closedShift);
    await expect(page.getByText('Closed shift — read-only closeout')).toBeVisible();
    await expect(page.getByText(/Variance:/)).toContainText('short');
    await expect(page.getByText(/Recorded drawer reconciliation only/)).toBeVisible();

    await page.getByRole('tab', { name: 'Returns & refunds' }).click();
    await page.getByLabel('SKU').fill('SYN-BREAD-001');
    await page.getByLabel('Return quantity').fill('1');
    await page.getByLabel('Reason').fill('Synthetic demonstration return');
    const returnPromise = page.waitForResponse((response) => (
      new URL(response.url()).pathname === `/api/pos/locations/${expectedLocation}/sales/${saleId}/returns`
      && response.request().method() === 'POST'
    ));
    await page.getByRole('button', { name: 'Record return intent', exact: true }).click();
    const returnResponse = await returnPromise;
    expect(returnResponse.status()).toBe(201);
    const returnEvidence = await returnResponse.json();
    expect(returnEvidence.tenant_id).toBe(state.tenant_id);
    expect(returnEvidence.location_id).toBe(expectedLocation);
    expect(returnEvidence.sale_id).toBe(saleId);
    expect(returnEvidence.evidence_type).toBe('RETURN_INTENT');
    expect(returnEvidence.recorded_by_principal_id).toBe(actor.principal_id);

    await page.getByLabel('Amount (minor units)').last().fill('1250');
    await page.getByLabel('Basis').fill('Synthetic demonstration refund intent');
    const refundPromise = page.waitForResponse((response) => (
      new URL(response.url()).pathname === `/api/pos/locations/${expectedLocation}/sales/${saleId}/refund-intents`
      && response.request().method() === 'POST'
    ));
    await page.getByRole('button', { name: 'Record refund intent', exact: true }).click();
    const refundResponse = await refundPromise;
    expect(refundResponse.status()).toBe(201);
    const refundEvidence = await refundResponse.json();
    expect(refundEvidence.tenant_id).toBe(state.tenant_id);
    expect(refundEvidence.location_id).toBe(expectedLocation);
    expect(refundEvidence.sale_id).toBe(saleId);
    expect(refundEvidence.evidence_type).toBe('REFUND_INTENT');
    expect(refundEvidence.recorded_by_principal_id).toBe(actor.principal_id);

    await page.getByRole('tab', { name: 'Sale lookup' }).click();
    const finalReadbackPromise = page.waitForResponse((response) => (
      new URL(response.url()).pathname === `/api/pos/locations/${expectedLocation}/sales/${saleId}`
      && response.request().method() === 'GET'
    ));
    await page.getByRole('button', { name: 'Load sale and evidence', exact: true }).click();
    const finalReadbackResponse = await finalReadbackPromise;
    expect(finalReadbackResponse.status()).toBe(200);
    const finalReadback = await finalReadbackResponse.json();
    expect(finalReadback.sale.sale_id).toBe(saleId);
    expect(finalReadback.financial_state).toBe('NOT_ASSERTED_BY_POS');
    expect(finalReadback.commercial_evidence).toEqual(expect.arrayContaining([
      expect.objectContaining({
        evidence_id: cashEvidence.evidence_id,
        evidence_type: 'CASH_TENDER',
        recorded_by_principal_id: actor.principal_id,
      }),
      expect.objectContaining({ evidence_id: returnEvidence.evidence_id, evidence_type: 'RETURN_INTENT', recorded_by_principal_id: actor.principal_id }),
      expect.objectContaining({ evidence_id: refundEvidence.evidence_id, evidence_type: 'REFUND_INTENT', recorded_by_principal_id: actor.principal_id }),
    ]));
    await expect(page.getByText('Commercial evidence (3)', { exact: true })).toBeVisible();
    await expect(page.getByText('Financial state: not asserted by POS', { exact: true })).toBeVisible();

    await page.screenshot({
      path: testInfo.outputPath('pos-authenticated-synthetic-cashier.png'),
      fullPage: true,
    });
    console.info('[POS-BROWSER-CERT] result=PASS sale=created-and-read-back cash=durable-evidence tenant=synthetic');
  } finally {
    await context.close();
  }
});

/*
 * ARTIFACT: pos-workspace.browser.spec.js
 * VERSION: v1.12.8-POS-ACTIVE-SHIFT-CASHUP-VISIBILITY
 * AUTHORITY BOUNDARY: Canonical EOS authentication and POS IAM; browser presentation only.
 * TENANT POSTURE: Exact UUID-disposable synthetic tenant and cashier; assigned shop comes from EOS.
 * FAIL-CLOSED POSTURE: Bootstrap, location, shift open, sale, cash evidence, drawer arithmetic, close, replay-safe readback and persisted closeout must all succeed.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no electronic execution or settlement.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
