/**
 * TITLE: WILSY HR18 Finance My Work decision component certification.
 * VERSION: v1.2.0-HR18-PERSISTED-FINANCE-DECISION-READBACK-CERT
 * AUTHORITY: WILSY OS Core Governance.
 * EPITOME: Real task-first React form tests for Finance decision admission,
 *          revision preservation, source readback and missing-budget denial.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hrFinanceMyWorkDecision.test.jsx
 * COLLABORATION / OWNERSHIP: HrFinanceMyWorkDecision source actions.
 * CERTIFICATION / UPDATE DATE: 2026-12-01.
 * CHANGELOG: v1.2.0-HR18-PERSISTED-FINANCE-DECISION-READBACK-CERT enforces source-persisted Finance actor, revision, decision status and reason digest readback before verified completion.
 * HISTORICAL CHANGELOG: v1.1.0-HR18-UNFUNDED-REJECTION-CERT verifies unfunded offers allow rejection but never approval.
 * HISTORICAL CHANGELOG: v1.0.0-HR18-FINANCE-UX-READBACK introduces verified Finance review
 *    render, decision/refresh reconciliation and fail-closed missing-budget tests.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
 * SECURITY / PRIVACY POSTURE: Synthetic records, mock transport, no candidate PII.
 * TENANT BOUNDARY: All mock pages use exact tenant identity and revisions.
 * AUTHORITY BOUNDARY: Client never self-authorizes decisions.
 * FINANCIAL AUTHORITY BOUNDARY: No payment or settlement.
 */
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';

import HrFinanceMyWorkDecision from '../../components/workspaces/HrFinanceMyWorkDecision.jsx';
import api from '../../services/api.js';

vi.mock('../../services/api.js', () => ({
  default: { get: vi.fn(), post: vi.fn() },
}));

const tenant = 'synthetic-tenant';
const task = {
  source: 'HR', source_key: 'HR:FINANCE:BUDGET:FBUD-1',
  work_item_id: 'FINANCE:BUDGET:FBUD-1', kind: 'HR_FINANCE_BUDGET_DECISION',
  priority: 'HIGH', revision: 1,
};
const budget = {
  work_item_id: task.work_item_id, kind: task.kind,
  status: 'PENDING_ACTION', priority: task.priority,
  revision: 1, allocation_id: 'FBUD-1', currency: 'ZAR',
  due_at: '2026-12-20T10:00:00+00:00',
};
const page = items => ({
  tenant_id: tenant, source: 'EOS_OFFER_FINANCE_AUTHORITY',
  total: items.length, limit: 100, offset: 0,
  hasMore: false, items,
});

describe('HR18 Finance review workbench', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('approves current budget only after reason and verifies two EOS sources', async () => {
    const onVerified = vi.fn().mockResolvedValue(true);
    api.get.mockResolvedValueOnce({ data: page([budget]) })
      .mockResolvedValueOnce({ data: page([budget]) })
      .mockResolvedValueOnce({ data: {
        tenant_id: tenant, allocation_id: 'FBUD-1',
        source: 'EOS_OFFER_FINANCE_APPROVED_ALLOCATION',
        revision: 2, decision_by_principal_id: 'finance-principal',
        status: 'APPROVED', decision_reason_sha3_512: 'a'.repeat(128),
      } })
      .mockResolvedValueOnce({ data: page([]) });
    api.post.mockResolvedValue({ data: {
      allocation_id: 'FBUD-1', status: 'APPROVED', revision: 2,
    } });
    render(<HrFinanceMyWorkDecision
      task={task} tenantId={tenant} principalId="finance-principal"
      scopeKey="principal-finance-capacity" onVerified={onVerified} />);
    await screen.findByText('Finance decision');
    await waitFor(() => expect(screen.getByRole('button', { name: 'Approve' })).toBeDisabled());
    fireEvent.change(screen.getByLabelText('Finance decision reason'), {
      target: { value: 'Independent verified hiring budget is within our delegated authority.' },
    });
    fireEvent.click(screen.getByRole('button', { name: 'Approve' }));
    await waitFor(() => expect(api.post).toHaveBeenCalledWith(
      '/hr/hiring/finance/budgets/FBUD-1/decision',
      { expected_revision: 1, approved: true,
        reason: 'Independent verified hiring budget is within our delegated authority.' },
      { headers: { 'X-Tenant-ID': tenant } },
    ));
    await waitFor(() => expect(api.get).toHaveBeenCalledWith(
      '/hr/hiring/finance/budgets/FBUD-1',
      { headers: { 'X-Tenant-ID': tenant }, forceNetworkRetry: true },
    ));
    await waitFor(() => expect(onVerified).toHaveBeenCalledTimes(1));
  });

  it('blocks offer approval without source-approved allocation', async () => {
    const work = { ...task, work_item_id: 'FINANCE:OFFER:OFFER-1',
      source_key: 'HR:FINANCE:OFFER:OFFER-1', kind: 'HR_FINANCE_OFFER_REVIEW', revision: 2 };
    api.get.mockResolvedValue({ data: page([{
      work_item_id: work.work_item_id, kind: work.kind,
      status: 'PENDING_ACTION', priority: work.priority,
      revision: 2, allocation_id: null,
      due_at: '2026-12-20T10:00:00+00:00',
    }]) });
    render(<HrFinanceMyWorkDecision
      task={work} tenantId={tenant} principalId="finance-principal"
      scopeKey="principal-finance-capacity" onVerified={vi.fn()} />);
    await screen.findByText(/A current approved budget allocation is required/);
    fireEvent.change(screen.getByLabelText('Finance decision reason'), {
      target: { value: 'Finance evidence is insufficient for approval.' },
    });
    expect(screen.getByRole('button', { name: 'Approve' })).toBeDisabled();
    expect(screen.getByRole('button', { name: 'Reject' })).toBeEnabled();
    expect(api.post).not.toHaveBeenCalled();
  });

  it('rejects unverified wrong-tenant Finance queue without offering commands', async () => {
    api.get.mockResolvedValue({ data: { ...page([budget]), tenant_id: 'foreign-tenant' } });
    render(<HrFinanceMyWorkDecision task={task} tenantId={tenant}
      principalId="finance-principal" scopeKey="principal-finance-capacity"
      onVerified={vi.fn()} />);
    await screen.findByRole('alert');
    expect(api.post).not.toHaveBeenCalled();
    expect(screen.queryByRole('button', { name: 'Approve' })).not.toBeInTheDocument();
  });
});

/*
 * ARTIFACT: client/src/__tests__/components/hrFinanceMyWorkDecision.test.jsx
 * VERSION: v1.2.0-HR18-PERSISTED-FINANCE-DECISION-READBACK-CERT
 * AUTHORITY BOUNDARY: Form tests do not bypass EOS IAM.
 * TENANT POSTURE: Wrong tenant denies.
 * FAIL-CLOSED POSTURE: Missing funding or source readback never approves.
 * FINANCIAL EXECUTION AUTHORITY: None.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
