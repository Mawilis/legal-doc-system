/**
 * TITLE: WILSY OS Sales Daily Execution Source Authority Tests
 * VERSION: v2.3.0-P0-ATOMIC-SALES-LEAD-INTAKE-CLIENT-CERT
 * AUTHORITY: Client contract tests; EOS remains sole durable work source.
 * EPITOME: Fail closed without real sources; source lead → CRM My Work →
 *          exact completion audit and independent readback.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/SalesDashboardAuthorityBoundary.test.jsx
 * COLLABORATION / OWNERSHIP: SalesDashboard and owner CRM source service.
 * CERTIFICATION / UPDATE DATE: 2026-12-04
 * CHANGELOG: v2.3.0-P0-ATOMIC-SALES-LEAD-INTAKE-CLIENT-CERT exercises governed new-lead form and independent personal work receipt before success.
 * HISTORICAL CHANGELOG: v2.2.0-P0-SALES-COMPLETION-AUDIT-SUCCESS-CERT requires signed-off persisted CRM completion audit evidence before seller UI reports the action closed.
 * HISTORICAL CHANGELOG: v2.1.0-P0-STRICT-SELLER-PRINCIPAL-READBACK exercises strict personal Sales work service, exact principal agreement and fail-closed cross-tenant readback.
 * HISTORICAL CHANGELOG: v2.0.0-P0-SALES-DAILY-EXECUTION-ACCEPTANCE replaces legacy static
 *            screen expectation with executable source owner work assertions.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
 * SECURITY / PRIVACY POSTURE: Synthetic fixtures, no live customer data.
 * TENANT BOUNDARY: Tenant scope must agree across independently read sources.
 * AUTHORITY BOUNDARY: Source commands do not invent Sales authority.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';

const mocks = vi.hoisted(() => ({
  readActionableSalesLeads: vi.fn(),
  emitSalesLeadFollowUp: vi.fn(),
  intakeSalesLeadWithFollowUp: vi.fn(),
  readSalesLeadWorkEmission: vi.fn(),
  readPersonalSalesWork: vi.fn(),
  completeOwnerCommercialWorkItem: vi.fn(),
}));
vi.mock('../../services/ownerCommercialWorkspaceService.js', () => mocks);
import SalesDashboard from '../../components/sales/SalesDashboard.jsx';

const lead = {
  lead_id: 'lead-a', company_name: 'Synthetic Account',
  status: 'NEW', priority: 'HIGH', due_at: '2026-12-05T10:00:00+00:00',
  work_item_id: null, emitted: false,
};
const item = {
  work_item_id: 'owk-a', tenant_id: 'tenant-a',
  source_type: 'CRM_LEAD', source_id: 'lead-a',
  title: 'Follow up on assigned Sales lead',
  priority: 'HIGH', status: 'OPEN',
  due_at: '2026-12-05T10:00:00+00:00',
  is_overdue: false, is_due_today: false,
};
const work = items => ({ tenantId: 'tenant-a', principalId: 'worker-a', items });
const leads = items => ({
  tenantId: 'tenant-a', principalId: 'worker-a',
  items, hasMore: false,
});

beforeEach(() => {
  Object.values(mocks).forEach(mock => mock.mockReset());
  mocks.readActionableSalesLeads.mockResolvedValue(leads([lead]));
  mocks.readPersonalSalesWork.mockResolvedValue(work([]));
});

afterEach(() => cleanup());

describe('SalesDashboard exact source daily execution', () => {
  it('fails closed with no fabricated lead or pipeline metrics on denied EOS', async () => {
    mocks.readActionableSalesLeads.mockRejectedValueOnce({
      response: { status: 403 },
    });
    render(<SalesDashboard />);
    expect(await screen.findByRole('alert')).toHaveTextContent(
      'not admitted to Sales/CRM work',
    );
    expect(screen.queryByText('Synthetic Account')).not.toBeInTheDocument();
    expect(screen.queryByText(/pipeline\s*0|commissions\s*0/i))
      .not.toBeInTheDocument();
  });

  it('materializes a selected real source lead then verifies My Work', async () => {
    mocks.emitSalesLeadFollowUp.mockResolvedValue({
      schema: 'WILSY-SALES-LEAD-WORK-EMISSION/V1',
      work_item_id: 'owk-a', lead_id: 'lead-a', work_type: 'SALES_LEAD_FOLLOW_UP',
      source_verified: true,
    });
    mocks.readSalesLeadWorkEmission.mockResolvedValue({
      schema: 'WILSY-SALES-LEAD-WORK-EMISSION/V1',
      work_item_id: 'owk-a', lead_id: 'lead-a',
      owner_principal_id: 'worker-a', work_status: 'OPEN',
      source_verified: true,
    });
    mocks.readActionableSalesLeads.mockResolvedValueOnce(leads([lead]))
      .mockResolvedValueOnce(leads([{ ...lead, work_item_id: 'owk-a', emitted: true }]));
    mocks.readPersonalSalesWork.mockResolvedValueOnce(work([]))
      .mockResolvedValueOnce(work([item]));
    render(<SalesDashboard />);
    expect(await screen.findByText('Synthetic Account')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Create my follow-up' }));
    await waitFor(() => expect(mocks.emitSalesLeadFollowUp).toHaveBeenCalledWith('lead-a'));
    expect(await screen.findByText(/EOS verified the lead follow-up/))
      .toBeInTheDocument();
    expect(screen.getByText('Follow up on assigned Sales lead')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Source work emitted' })).toBeDisabled();
  });

  it('registers a canonical lead and only reports success after owner work readback', async () => {
    const originalUuid = globalThis.crypto?.randomUUID;
    const secureKey = '00000000-0000-4000-8000-000000000001';
    if (globalThis.crypto) {
      vi.spyOn(globalThis.crypto, 'randomUUID').mockReturnValue(secureKey);
    }
    mocks.intakeSalesLeadWithFollowUp.mockResolvedValue({
      schema: 'WILSY-SALES-LEAD-ATOMIC-INTAKE/V1',
      lead_id: 'new-lead', work_item_id: 'new-work',
      source_verified: true, replayed: false,
    });
    mocks.readSalesLeadWorkEmission.mockResolvedValue({
      work_item_id: 'new-work', owner_principal_id: 'worker-a', work_status: 'OPEN',
    });
    mocks.readPersonalSalesWork.mockResolvedValueOnce(work([]))
      .mockResolvedValueOnce(work([{ ...item, source_id: 'new-lead', work_item_id: 'new-work' }]));
    render(<SalesDashboard />);
    expect(await screen.findByText('Synthetic Account')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Register lead' }));
    fireEvent.change(screen.getByLabelText('Contact name'), {
      target: { value: 'Synthetic Contact' },
    });
    fireEvent.change(screen.getByLabelText('Company'), {
      target: { value: 'Synthetic Organisation' },
    });
    fireEvent.change(screen.getByLabelText('Email address'), {
      target: { value: 'lead@example.invalid' },
    });
    fireEvent.change(screen.getByLabelText('Recorded processing basis'), {
      target: { value: 'CONSENT' },
    });
    fireEvent.change(screen.getByLabelText('Follow-up deadline'), {
      target: { value: '2026-12-06T10:30' },
    });
    fireEvent.click(screen.getByRole('button', { name: 'Create and verify follow-up' }));
    await waitFor(() => expect(mocks.intakeSalesLeadWithFollowUp).toHaveBeenCalledTimes(1));
    expect(mocks.intakeSalesLeadWithFollowUp.mock.calls[0][0]).toMatchObject({
      full_name: 'Synthetic Contact', company_name: 'Synthetic Organisation',
      consent_basis: 'CONSENT', email: 'lead@example.invalid',
    });
    expect(await screen.findByText(/EOS verified the new lead and assigned follow-up/))
      .toBeInTheDocument();
    expect(screen.getByText('Follow up on assigned Sales lead')).toBeInTheDocument();
    vi.restoreAllMocks();
  });

  it('requires an outcome then checks completion and queue removal', async () => {
    mocks.readPersonalSalesWork.mockResolvedValueOnce(work([item]))
      .mockResolvedValueOnce(work([]));
    mocks.readSalesLeadWorkEmission.mockResolvedValue({
      schema: 'WILSY-SALES-LEAD-WORK-EMISSION/V1',
      lead_id: 'lead-a', work_item_id: 'owk-a', work_status: 'COMPLETED',
      completion_note_present: true, source_verified: true,
      completion_audit_verified: true,
      completion_audit_fingerprint: 'a'.repeat(128),
    });
    mocks.completeOwnerCommercialWorkItem.mockResolvedValue({ status: 'COMPLETED' });
    render(<SalesDashboard />);
    expect(await screen.findByText('Follow up on assigned Sales lead')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Verify and complete in EOS' }));
    expect(screen.getByRole('alert')).toHaveTextContent('at least 8 characters');
    expect(mocks.completeOwnerCommercialWorkItem).not.toHaveBeenCalled();
    fireEvent.change(screen.getByLabelText('Recorded customer action and outcome'), {
      target: { value: 'Reached prospect; arranged review.' },
    });
    fireEvent.click(screen.getByRole('button', { name: 'Verify and complete in EOS' }));
    await waitFor(() => expect(mocks.completeOwnerCommercialWorkItem)
      .toHaveBeenCalledWith('owk-a', 'Reached prospect; arranged review.'));
    expect(await screen.findByText(/EOS verified the completed follow-up/))
      .toBeInTheDocument();
    expect(screen.queryByText('Follow up on assigned Sales lead')).not.toBeInTheDocument();
  });

  it('denies false command success without independent source readback', async () => {
    mocks.emitSalesLeadFollowUp.mockResolvedValue({
      lead_id: 'lead-a', work_item_id: 'owk-a', work_type: 'SALES_LEAD_FOLLOW_UP',
      source_verified: true, schema: 'WILSY-SALES-LEAD-WORK-EMISSION/V1',
    });
    mocks.readSalesLeadWorkEmission.mockResolvedValue({
      work_item_id: 'different-work', owner_principal_id: 'worker-a',
      work_status: 'OPEN',
    });
    render(<SalesDashboard />);
    expect(await screen.findByText('Synthetic Account')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Create my follow-up' }));
    expect(await screen.findByRole('alert')).toHaveTextContent(
      'SALES_WORK_SOURCE_READBACK_DIVERGED',
    );
    expect(screen.queryByText(/EOS verified the lead follow-up/))
      .not.toBeInTheDocument();
  });

  it('refuses same-tenant cross-principal Sales work readback', async () => {
    mocks.readPersonalSalesWork.mockResolvedValue(
      { tenantId: 'tenant-a', principalId: 'other-worker', items: [item] },
    );
    render(<SalesDashboard />);
    expect(await screen.findByRole('alert')).toHaveTextContent(
      'No simulated leads or tasks are displayed',
    );
    expect(screen.queryByText('Follow up on assigned Sales lead')).not.toBeInTheDocument();
  });

  it('refuses cross-tenant readback regardless of source item count', async () => {
    mocks.readPersonalSalesWork.mockResolvedValue(
      { tenantId: 'foreign-tenant', items: [item] },
    );
    render(<SalesDashboard />);
    expect(await screen.findByRole('alert')).toHaveTextContent(
      'No simulated leads or tasks are displayed',
    );
    expect(screen.queryByText('Synthetic Account')).not.toBeInTheDocument();
  });
});

/*
 * ARTIFACT: SalesDashboardAuthorityBoundary.test.jsx
 * VERSION: v2.3.0-P0-ATOMIC-SALES-LEAD-INTAKE-CLIENT-CERT
 * AUTHORITY BOUNDARY: UI tests are synthetic; live browser admission pending.
 * TENANT POSTURE: Exact authenticated tenant, owner and work readbacks.
 * FAIL-CLOSED POSTURE: EOS denial cannot become fake active sales success.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */