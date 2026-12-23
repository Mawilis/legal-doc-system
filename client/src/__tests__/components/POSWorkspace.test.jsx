/**
 * TITLE: WILSY OS POS Workspace Browser Contract Tests
 * VERSION: v1.10.1-RETAIL-OPERATIONS-SHIFT-LABELS
 * AUTHORITY: POS workspace browser presentation and authenticated API transport contract.
 * EPITOME: Verify assigned-location UX, semantic status text and separation of persisted commercial facts from financial execution.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/POSWorkspace.test.jsx
 * COLLABORATION / OWNERSHIP: POSWorkspace component, EOS POS API and semantic status governance.
 * CERTIFICATION / UPDATE DATE: 2026-12-19
 * CHANGELOG: v1.10.1-RETAIL-OPERATIONS-SHIFT-LABELS verifies the POS operator-facing shift and refund language and keeps the retail operations presentation distinct from the underlying role identifier.
 * CHANGELOG: v1.10.0-RETAIL-OPERATIONS-LANGUAGE-CERT verifies POS operator and procurement capacities are presented as retail operations, not a cashier-only offering; owner presentation and source-authority boundaries remain intact.
 * CHANGELOG: v1.9.0-POS-NO-CASHIER-FINANCIAL-EXECUTION asserts that the cashier UI exposes no direct payment or refund execution action and clearly identifies those as separate Kennel EOS authority. v1.8.1-POS-STATUS-TEST-LABEL-FIX uses the first exact Sale reference control in the successful-command status test, avoiding an ambiguous multi-match query. v1.8.0-POS-ASYNC-CONTRACT-ASSERTIONS asserts stock readback across nested accessible text and verifies disabled commands during unresolved location admission plus successful sale status using a valid catalogue reference. v1.7.1-GS1-BARCODE-UI-ASSERTIONS updates sale contract assertions and form labels to the product-reference barcode lookup. v1.7.0-GS1-BARCODE-SALE-UI-CERT verifies product reference submission.
 * COMPLIANCE: AGENTS.md §16E; WILSY-OS-SEMANTIC-STATUS-COLOUR-MANDATE.md; WCAG 2.2 AA; POPIA section 19; GDPR Article 32.
 * SECURITY / PRIVACY POSTURE: Mock API only; no credentials or external services.
 * TENANT BOUNDARY: No client-selected tenant/principal; assigned locations are server-projected.
 * AUTHORITY BOUNDARY: UI cannot grant POS permission or location assignment.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively owns execution and settlement.
 */
import React from 'react';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import POSWorkspace from '../../components/pos/POSWorkspace.jsx';
import AuthContext from '../../contexts/authContext.jsx';
import api from '../../services/api.js';

vi.mock('../../services/api.js', () => ({
  default: { get: vi.fn(), post: vi.fn() },
}));

describe('authenticated POS daily-use workspace', () => {
  beforeEach(() => {
    api.get.mockResolvedValue({ data: { locations: [{ location_id: 'store-01', assignment_id: 'assignment-01', revision: 0, status: 'ACTIVE' }] } });
    api.post.mockResolvedValue({ data: {} });
  });
  it('presents commercial operations without claiming payment settlement', async () => {
    render(<POSWorkspace />);
    await screen.findByRole('option', { name: 'store-01' });
    expect(screen.getByRole('heading', { name: 'Point of Sale' })).toBeTruthy();
    expect(screen.getByRole('heading', { name: 'Create a sale' })).toBeTruthy();
    for (const [tab, headings] of [
      ['Tender & cash evidence', ['Record tender intent', 'Record cash received']],
      ['Returns & refunds', ['Create a return intent', 'Create a refund intent']],
    ]) {
      fireEvent.click(screen.getByRole('tab', { name: tab }));
      for (const heading of headings) {
        expect(screen.getByRole('heading', { name: heading })).toBeTruthy();
      }
    }
    expect(screen.getByText(/Assigned by the authenticated EOS registry/i)).toBeTruthy();
    expect(screen.queryByRole('button', { name: /Authorize and send to Kennel EOS/i })).toBeNull();
    expect(screen.queryByRole('button', { name: /Authorize and send refund to Kennel EOS/i })).toBeNull();
    fireEvent.click(screen.getByRole('tab', { name: 'Tender & cash evidence' }));
    expect(screen.getByText(/Payment authorization and execution require a separate Kennel EOS-authorized workflow/i)).toBeTruthy();
    fireEvent.click(screen.getByRole('tab', { name: 'Returns & refunds' }));
    expect(screen.getByText(/Refund authorization, payout and settlement are not available to the POS operator/i)).toBeTruthy();
  });

  it('shows EOS-backed business activity for the assigned location without claiming financial settlement', async () => {
    api.get.mockImplementation((url) => {
      if (url === '/pos/locations') return Promise.resolve({ data: { locations: [{ location_id: 'store-01', assignment_id: 'assignment-01', revision: 0, status: 'ACTIVE' }] } });
      if (url.endsWith('/commercial-summary')) return Promise.resolve({ data: {
        schema: 'WILSY-POS-COMMERCIAL-SUMMARY/V1',
        counts: { total: 12, COMPLETED_COMMERCIAL: 10, OPEN: 1, DRAFT: 0, VOIDED: 1 },
        authority: { source: 'PYTHON_EOS_POS_SALE_REGISTRY', read_only: true, financial_execution: false, settlement_not_asserted: true },
      } });
      return Promise.reject(new Error('UNEXPECTED_POS_GET'));
    });
    render(<POSWorkspace />);
    await screen.findByRole('option', { name: 'store-01' });
    fireEvent.click(screen.getByRole('tab', { name: 'Business overview' }));
    expect(await screen.findByText('Total sales records')).toBeTruthy();
    expect(screen.getByText('12')).toBeTruthy();
    expect(screen.getByText('Completed commercial')).toBeTruthy();
    expect(screen.getByText(/not revenue, collections or settlement/i)).toBeTruthy();
    expect(api.get).toHaveBeenCalledWith('/pos/locations/store-01/commercial-summary');
  });

  it('creates a sale using only catalogue product identity and quantity', async () => {
    api.post.mockResolvedValue({
      data: { tenant_id: 'tenant-a', sale_id: 'sale-catalogue-01', total_minor: 2500, lines: [] },
    });
    render(<POSWorkspace />);
    await screen.findByRole('option', { name: 'store-01' });
    expect(screen.getByText(/Sale reference · generated automatically/i)).toBeTruthy();
    expect(screen.getByRole('tabpanel', { name: 'Checkout' }).textContent).toMatch(/Sale reference · generated automaticallysale_[0-9a-f-]+/i);
    fireEvent.change(screen.getByLabelText('Product ID or barcode'), {
      target: { value: 'product-001' },
    });
    fireEvent.change(screen.getByLabelText('Quantity', { selector: 'input' }), {
      target: { value: '2' },
    });
    fireEvent.click(screen.getByRole('button', { name: 'Add item to sale' }));
    fireEvent.click(screen.getByRole('button', { name: 'Complete sale' }));
    await waitFor(() => expect(api.post).toHaveBeenCalled());
    const saleCall = api.post.mock.calls.find(([url]) => url.endsWith('/retail-sales'));
    expect(saleCall).toBeTruthy();
    expect(saleCall[1]).toEqual({
      sale_id: expect.stringMatching(/^sale_/),
      lines: [{ product_reference: 'product-001', quantity: 2 }],
    });
    expect(saleCall[1]).not.toHaveProperty('currency');
    expect(saleCall[1].lines[0]).not.toHaveProperty('unit_price_minor');
    expect(saleCall[1].lines[0]).not.toHaveProperty('tax_minor');
  });

  it('refreshes read-only stock on hand for the selected product and location', async () => {
    api.get.mockImplementation((url) => {
      if (url === '/pos/locations') {
        return Promise.resolve({ data: { locations: [{ location_id: 'store-01', assignment_id: 'assignment-01', revision: 2, status: 'ACTIVE' }] } });
      }
      if (url.endsWith('/inventory/product-001')) {
        return Promise.resolve({ data: { tenant_id: 'tenant-a', location_id: 'store-01', product_id: 'product-001', on_hand: 8, unit: 'EACH', version: 2 } });
      }
      return Promise.reject(new Error('UNEXPECTED_POS_GET'));
    });
    render(<POSWorkspace />);
    await screen.findByRole('option', { name: 'store-01' });
    fireEvent.change(screen.getByLabelText('Product ID or barcode'), {
      target: { value: 'product-001' },
    });
    fireEvent.click(screen.getByRole('button', { name: 'Refresh stock on hand' }));
    const stockText = await screen.findByText('Current on hand:');
    expect(stockText.closest('p')?.textContent).toContain('8 EACH');
    expect(api.get).toHaveBeenCalledWith('/pos/locations/store-01/inventory/product-001');
  });

  it('keeps commands unavailable while assigned-location admission is unresolved', () => {
    api.get.mockReturnValue(new Promise(() => {}));
    render(<POSWorkspace />);
    fireEvent.click(screen.getByRole('tab', { name: 'Shift & cash-up' }));
    expect(screen.getByRole('button', { name: 'Open shift' })).toBeDisabled();
    fireEvent.click(screen.getByRole('tab', { name: 'Checkout' }));
    expect(screen.getByRole('button', { name: 'Complete sale' })).toBeDisabled();
    expect(api.post).not.toHaveBeenCalled();
  });
});


describe('assigned location admission', () => {
  beforeEach(() => {
    api.get.mockResolvedValue({ data: { locations: [{ location_id: 'store-01', assignment_id: 'assignment-01', revision: 2, status: 'ACTIVE' }] } });
  });
  it('loads only the server-projected assigned location choices', async () => {
    render(<POSWorkspace />);
    expect(await screen.findByRole('option', { name: 'store-01' })).toBeTruthy();
    expect(api.get).toHaveBeenCalledWith('/pos/locations');
  });
});

describe('source-backed semantic status', () => {
  it('shows missing location assignment as attention text, not a routine alert banner', async () => {
    api.get.mockResolvedValueOnce({ data: { locations: [] } });
    render(<POSWorkspace />);
    const statusText = await screen.findByText(/No active POS location assignment/);
    const status = statusText.closest('[role="status"]');
    expect(status?.getAttribute('data-semantic-status')).toBe('attention');
    expect(status.textContent).toContain('ask your tenant owner to assign a location');
    expect(status.querySelector('strong')?.textContent).toBe('Action needed');
    expect(screen.queryByRole('alert')).toBeNull();
  });

  it('shows source failure as a visible danger status', async () => {
    api.get.mockRejectedValueOnce({
      response: { data: { detail: 'POS_LOCATION_LIST_UNAVAILABLE' } },
    });
    render(<POSWorkspace />);
    const status = await screen.findByText(/POS_LOCATION_LIST_UNAVAILABLE/);
    expect(status.closest('[role="status"]')?.getAttribute('data-semantic-status')).toBe('error');
    expect(screen.queryByRole('alert')).toBeNull();
  });

  it('shows successful command readback as persisted, without implying financial settlement', async () => {
    render(<POSWorkspace />);
    await screen.findByRole('option', { name: 'store-01' });
    fireEvent.change(screen.getByLabelText('Product ID or barcode'), { target: { value: 'product-001' } });
    fireEvent.click(screen.getByRole('button', { name: 'Add item to sale' }));
    fireEvent.click(screen.getByRole('button', { name: 'Complete sale' }));
    const status = await screen.findByText(/Command persisted by EOS/);
    expect(status.closest('[role="status"]')?.getAttribute('data-semantic-status')).toBe('success');
    expect(status.textContent).toContain('does not assert financial execution or settlement');
    expect(screen.queryByRole('alert')).toBeNull();
  });
});


describe('POS operator shift and cash-up workspace', () => {
  beforeEach(() => {
    api.get.mockImplementation((url) => {
      if (url === '/pos/locations') return Promise.resolve({ data: { locations: [{ location_id: 'store-01', assignment_id: 'assignment-01', revision: 0, status: 'ACTIVE' }] } });
      if (url.endsWith('/shifts/shift-closed-01')) return Promise.resolve({ data: {
        shift_id: 'shift-closed-01', location_id: 'store-01',
        cashier_principal_id: 'synthetic-cashier', currency: 'ZAR',
        status: 'CLOSED', opening_float_minor: 50000,
        expected_drawer_balance_minor: 72000,
        closing_counted_cash_minor: 71500, closing_variance_minor: -500,
        closed_at: '2026-12-19T17:00:00+02:00',
        closed_by_principal_id: 'synthetic-cashier',
        cash_up_fingerprint: 'a'.repeat(128), cash_entries: [],
      } });
      return Promise.resolve({ data: {} });
    });
    api.post.mockResolvedValue({ data: {
      shift_id: 'shift-open-01', location_id: 'store-01',
      cashier_principal_id: 'synthetic-cashier', currency: 'ZAR',
      status: 'OPEN', opening_float_minor: 50000,
      expected_drawer_balance_minor: 50000, cash_entries: [],
    } });
  });

  it('opens a shift with opening float and presents the expected drawer balance', async () => {
    render(<POSWorkspace />);
    await screen.findByRole('option', { name: 'store-01' });
    fireEvent.click(screen.getByRole('tab', { name: 'Shift & cash-up' }));
    fireEvent.change(screen.getByLabelText('Opening float (minor units)'), { target: { value: '50000' } });
    fireEvent.click(screen.getByRole('button', { name: 'Open shift' }));
    expect(await screen.findByText(/Active shift: shift-open-01/)).toBeTruthy();
    expect(screen.getByText(/Expected drawer balance:/)).toBeTruthy();
    expect(api.post).toHaveBeenCalledWith('/pos/locations/store-01/shifts', expect.objectContaining({
      shift_id: expect.any(String), opening_float_minor: 50000,
    }), expect.objectContaining({ headers: expect.objectContaining({ 'Idempotency-Key': expect.any(String) }) }));
    const openPayload = api.post.mock.calls.find(([url]) => url === '/pos/locations/store-01/shifts')?.[1];
    expect(openPayload).not.toHaveProperty('currency');
    expect(openPayload).not.toHaveProperty('opened_at');
  });

  it('formats three-decimal currency minor units without assuming cents', async () => {
    api.post.mockResolvedValueOnce({ data: {
      shift_id: 'shift-open-01', location_id: 'store-01',
      cashier_principal_id: 'synthetic-cashier', currency: 'KWD',
      status: 'OPEN', opening_float_minor: 500,
      expected_drawer_balance_minor: 500, cash_entries: [],
    } });
    render(<POSWorkspace />);
    await screen.findByRole('option', { name: 'store-01' });
    fireEvent.click(screen.getByRole('tab', { name: 'Shift & cash-up' }));
    fireEvent.change(screen.getByLabelText('Opening float (minor units)'), { target: { value: '500' } });
    fireEvent.click(screen.getByRole('button', { name: 'Open shift' }));
    expect(await screen.findByText(/Active shift: shift-open-01/)).toBeTruthy();
    expect(screen.getByText(/Expected drawer balance:/).textContent).toContain('0.500');
  });

  it('formats zero-decimal currency minor units without adding fractional cents', async () => {
    api.post.mockResolvedValueOnce({ data: {
      shift_id: 'shift-open-01', location_id: 'store-01',
      cashier_principal_id: 'synthetic-cashier', currency: 'JPY',
      status: 'OPEN', opening_float_minor: 500,
      expected_drawer_balance_minor: 500, cash_entries: [],
    } });
    render(<POSWorkspace />);
    await screen.findByRole('option', { name: 'store-01' });
    fireEvent.click(screen.getByRole('tab', { name: 'Shift & cash-up' }));
    fireEvent.change(screen.getByLabelText('Opening float (minor units)'), { target: { value: '500' } });
    fireEvent.click(screen.getByRole('button', { name: 'Open shift' }));
    expect(await screen.findByText(/Active shift: shift-open-01/)).toBeTruthy();
    const drawer = screen.getByText(/Expected drawer balance:/).textContent;
    expect(drawer).toContain('500');
    expect(drawer).not.toContain('.00');
  });

  it('retrieves a closed shift as read-only closeout with counted cash and variance', async () => {
    render(<POSWorkspace />);
    await screen.findByRole('option', { name: 'store-01' });
    fireEvent.click(screen.getByRole('tab', { name: 'Shift & cash-up' }));
    fireEvent.change(screen.getByLabelText('Retrieve shift by reference'), { target: { value: 'shift-closed-01' } });
    fireEvent.click(screen.getByRole('button', { name: 'Retrieve shift & closeout' }));
    expect(await screen.findByText('Closed shift — read-only closeout')).toBeTruthy();
    expect(screen.getByText(/Variance:/).textContent).toContain('short');
    expect(screen.getByText(/Recorded drawer reconciliation only/)).toBeTruthy();
    expect(api.get).toHaveBeenCalledWith('/pos/locations/store-01/shifts/shift-closed-01');
  });

  it('labels cash-up as drawer reconciliation and explicitly excludes bank settlement', async () => {
    render(<POSWorkspace />);
    await screen.findByRole('option', { name: 'store-01' });
    fireEvent.click(screen.getByRole('tab', { name: 'Shift & cash-up' }));
    fireEvent.click(screen.getByRole('button', { name: 'Open shift' }));
    expect(await screen.findByText(/Active shift: shift-open-01/)).toBeTruthy();
    expect(screen.getByText(/physical cash count—not bank reconciliation or payment settlement/i)).toBeTruthy();
    expect(screen.getByText(/Card, bank, wallet and refund intents are excluded/i)).toBeTruthy();
  });
});

/*
 * ARTIFACT: POSWorkspace.test.jsx
 * VERSION: v1.10.1-RETAIL-OPERATIONS-SHIFT-LABELS
 * AUTHORITY BOUNDARY: Synthetic presentation tests only; EOS retains all command authorization.
 * TENANT POSTURE: No browser-created tenant or principal identity.
 * FAIL-CLOSED POSTURE: Shift readback and closeout are source-backed; closed history is presented read-only.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no settlement or bank reconciliation is asserted.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */


describe('POS presentation contrast and action spacing', () => {
  it('forces a dark readable title and keeps Create and Refresh buttons adjacent', () => {
    const source = readFileSync(
      resolve(process.cwd(), 'src/components/pos/POSWorkspace.jsx'),
      'utf8',
    );
    expect(source).toContain('[data-pos-workspace="true"] header h1 { color:#102a4c !important;');
    expect(source).toContain('[data-pos-workspace="true"] .pos-sale-actions { display:inline-flex; flex-wrap:nowrap; align-items:stretch; gap:0;');
    expect(source).toContain('[data-pos-workspace="true"] .pos-sale-actions button { min-height:42px; margin:0 !important; border-radius:0 !important;');
    expect(source).toContain('[data-pos-workspace="true"] .pos-sale-actions button + button { border-left:1px solid rgba(255,255,255,.45) !important; }');
  });
});

describe('semantic status contrast', () => {
  const theme = readFileSync(
    resolve(process.cwd(), 'src/styles/tokens/wilsy-theme-authority.css'),
    'utf8',
  );
  const luminance = (hex) => {
    const channels = hex.match(/[0-9a-f]{2}/gi).map((part) => parseInt(part, 16) / 255);
    const linear = channels.map((value) => (
      value <= 0.04045 ? value / 12.92 : ((value + 0.055) / 1.055) ** 2.4
    ));
    return (0.2126 * linear[0]) + (0.7152 * linear[1]) + (0.0722 * linear[2]);
  };
  const contrast = (foreground, background) => {
    const a = luminance(foreground);
    const b = luminance(background);
    return (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
  };

  it('uses shared inverse semantic foreground tokens with WCAG AA contrast on the dark application shell', () => {
    const tokens = [
      '--wilsy-status-success-text-inverse',
      '--wilsy-status-attention-text-inverse',
      '--wilsy-status-danger-text-inverse',
      '--wilsy-status-progress-text-inverse',
      '--wilsy-status-neutral-text-inverse',
    ];
    const component = readFileSync(
      resolve(process.cwd(), 'src/components/pos/POSWorkspace.jsx'),
      'utf8',
    );
    for (const token of tokens) {
      const value = theme.match(new RegExp(token + ':\\s*(#[0-9a-f]{6})', 'i'))?.[1];
      expect(value, token).toBeTruthy();
      expect(component).toContain('var(' + token);
      expect(contrast(value, '#000000')).toBeGreaterThanOrEqual(4.5);
      expect(contrast(value, '#020306')).toBeGreaterThanOrEqual(4.5);
    }
    const lightTokens = [
      '--wilsy-status-success-text',
      '--wilsy-status-attention-text',
      '--wilsy-status-danger-text',
      '--wilsy-status-progress-text',
      '--wilsy-status-neutral-text',
    ];
    for (const token of lightTokens) {
      expect(component).toContain('var(' + token);
    }
    expect(component).toContain('[data-pos-workspace="true"] ::selection');
    expect(component).toContain('background:#173b67 !important; color:#ffffff !important;');
    expect(component).toContain('data-pos-status-surface="light"');
  });
  it('presents the business-owner workspace from the authenticated EOS business role', async () => {
    render(<AuthContext.Provider value={{ userRole: 'tenant_owner' }}><POSWorkspace /></AuthContext.Provider>);
    await screen.findByRole('option', { name: 'store-01' });
    expect(screen.getByText('Business owner operations · Source-authorized by EOS')).toBeTruthy();
    expect(screen.getByRole('tab', { name: 'Business overview' }).getAttribute('aria-selected')).toBe('true');
  });

  it('presents POS operator and procurement capacities as retail operations', async () => {
    render(<AuthContext.Provider value={{ userRole: 'tenant_pos_operator' }}><POSWorkspace /></AuthContext.Provider>);
    await screen.findByRole('option', { name: 'store-01' });
    expect(screen.getByText('Retail operations · Source-authorized by EOS')).toBeTruthy();
    expect(screen.queryByText(/Cashier operations/)).not.toBeInTheDocument();
    expect(screen.getByRole('tab', { name: 'Checkout' }).getAttribute('aria-selected')).toBe('true');
  });

  it('identifies procurement and inventory as part of the POS retail operations workspace', async () => {
    render(<AuthContext.Provider value={{ userRole: 'tenant_pos_procurement_operator' }}><POSWorkspace /></AuthContext.Provider>);
    await screen.findByRole('option', { name: 'store-01' });
    expect(screen.getByText('Retail operations · Procurement & inventory · Source-authorized by EOS')).toBeTruthy();
  });

});

/*
 * ARTIFACT: POSWorkspace.test.jsx
 * VERSION: v1.10.0-RETAIL-OPERATIONS-LANGUAGE-CERT
 * AUTHORITY BOUNDARY: Synthetic browser contract tests only; EOS retains authorization and business truth.
 * TENANT POSTURE: No browser-created tenant or principal identity; synthetic assigned-location fixtures only.
 * FAIL-CLOSED POSTURE: Missing location, failed source, divergent replay and unauthorized access must never appear as success.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; POS tests assert cash evidence and drawer reconciliation only.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
