/**
 * TITLE: WILSY OS authenticated synthetic POS cashier browser certificate
 * VERSION: v1.1.0-POS-RETURN-REFUND-INTENT-BROWSER-CERT
 * AUTHORITY: Canonical EOS authentication, tenant IAM, POS entitlement and location assignment.
 * EPITOME: Exercise the protected /pos workspace with the existing disposable authenticated cashier and prove persisted sale and cash evidence readback.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/e2e/pos-workspace.browser.spec.js
 * COLLABORATION / OWNERSHIP: POS workspace, browser certification runner and EOS POS API.
 * CERTIFICATION / UPDATE DATE: 2026-12-19
 * CHANGELOG: v1.1.0-POS-RETURN-REFUND-INTENT-BROWSER-CERT exercises bounded return and refund intent creation and persisted readback without invoking financial execution.\n * HISTORICAL CHANGELOG: v1.0.1-POS-BROWSER-EVIDENCE-REDACTION disables trace capture for the synthetic bearer-bearing browser context; screenshot evidence remains available without persisting Authorization headers.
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

test('authenticated synthetic cashier records a sale, cash evidence, return intent and refund intent', async ({ browser }, testInfo) => {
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
    // Attach the observer before navigation so the first authoritative request cannot be missed.
    const locationResponse = await locationsPromise;
    expect(locationResponse.status()).toBe(200);
    const locationBody = await locationResponse.json();
    expect(locationBody.locations.map((item) => item.location_id)).toContain(expectedLocation);
    expect(locationBody.locations.every((item) => item.tenant_id === undefined || item.tenant_id === state.tenant_id)).toBe(true);
    await expect(page.getByRole('combobox', { name: 'Assigned location' })).toHaveValue(expectedLocation);

    const suffix = testInfo.workerIndex + '-' + Date.now();
    const saleId = 'POS-BROWSER-' + suffix;
    await page.getByLabel('Sale reference').first().fill(saleId);
    await page.getByLabel('Product ID').fill('synthetic-product-bread-001');
    await page.getByLabel('SKU').first().fill('SYN-BREAD-001');
    await page.getByLabel('Description').fill('Synthetic bread loaf');
    await page.getByLabel('Quantity').first().fill('2');
    await page.getByLabel('Unit price (minor units)').fill('1250');
    await page.getByLabel('Discount (minor units)').fill('0');
    await page.getByLabel('Tax (minor units)').fill('0');

    const createPromise = page.waitForResponse((response) => (
      new URL(response.url()).pathname === `/api/pos/locations/${expectedLocation}/sales`
      && response.request().method() === 'POST'
    ));
    await page.getByRole('button', { name: 'Create and record sale', exact: true }).click();
    const createdResponse = await createPromise;
    expect(createdResponse.status()).toBe(201);
    const created = await createdResponse.json();
    expect(created.tenant_id).toBe(state.tenant_id);
    expect(created.location_id).toBe(expectedLocation);
    expect(created.sale_id).toBe(saleId);
    expect(created.total_minor).toBe(2500);
    expect(created.status).toBe('COMPLETED_COMMERCIAL');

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

    await page.getByLabel('Cash received (minor units)').fill('2500');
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
    expect(cashEvidence.evidence.cash_received_minor).toBe(2500);

    await page.getByLabel('SKU').nth(1).fill('SYN-BREAD-001');
    await page.getByLabel('Quantity').nth(1).fill('1');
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
    await expect(page.getByText(/Command persisted by EOS/)).toBeVisible();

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
 * VERSION: v1.1.0-POS-RETURN-REFUND-INTENT-BROWSER-CERT
 * AUTHORITY BOUNDARY: Canonical EOS authentication and POS IAM; browser presentation only.
 * TENANT POSTURE: Exact UUID-disposable synthetic tenant and cashier; assigned shop comes from EOS.
 * FAIL-CLOSED POSTURE: Bootstrap, location, create, cash and persisted readback must all succeed.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no electronic execution or settlement.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
