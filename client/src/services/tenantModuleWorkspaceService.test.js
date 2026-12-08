/**
 * TITLE: WILSY OS Tenant Module Workspace API Client Certification
 * VERSION: v1.2.1-P0-BOUND-READ-ASSERTION-CERT
 * AUTHORITY: Existing authenticated EOS module client contract; synthetic Vitest evidence only.
 * EPITOME: Verifies exact tenant module source, assignment and independently audited completion receipts.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/services/tenantModuleWorkspaceService.test.js
 * COLLABORATION / OWNERSHIP: TenantModuleWorkspaceService, Operations and Intelligence EOS source, My Work projection.
 * CERTIFICATION / UPDATE DATE: 2026-12-07
 * CHANGELOG: v1.2.1-P0-BOUND-READ-ASSERTION-CERT supplies an authenticated tenant to all malformed-response test reads while preserving intentionally missing-tenant denials.
 * HISTORICAL CHANGELOG: v1.2.0-P0-CREATION-SOURCE-CERT certifies source-backed task creation identity, tenant, secure idempotency and rejects foreign-tenant or invalid work receipts.
 * HISTORICAL CHANGELOG: v1.1.1-P0-BOUND-WORKSPACE-READ-CERT rejects missing tenant on workspace reads before network and requires the positive fixture to supply its authenticated tenant.
 * HISTORICAL CHANGELOG: v1.1.0-P0-EXACT-TENANT-COMMAND-NEGATIVE-CERT covers missing active tenant, foreign assignment/completion receipts, and empty completion actor evidence.
 * CHANGELOG: v1.2.1-P0-BOUND-READ-ASSERTION-CERT adds complete institutional metadata and sovereign seal to existing synthetic API contract, without changing or skipping assertions.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: Synthetic-only, no real principals, tokens or financial execution.
 * TENANT BOUNDARY: Client test checks exact tenant identity; EOS remains the admission authority.
 * AUTHORITY BOUNDARY: Test client never grants capacity or task completion authority.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */

import { beforeEach, describe, expect, it, vi } from 'vitest';

const { get, post } = vi.hoisted(() => ({
  get: vi.fn(),
  post: vi.fn(),
}));

vi.mock('./api.js', () => ({
  default: { get, post },
}));

import {
  completeTenantModuleWorkItem,
  createTenantModuleWorkItem,
  readTenantModuleWorkspace,
  readTenantModuleEligibleRecipients,
  transitionTenantModuleWorkAssignment,
} from './tenantModuleWorkspaceService.js';

const workspace = {
  schema: 'WILSY-TENANT-MODULE-WORKSPACE/V1',
  tenant_id: 'TENANT-OPS-1',
  product_id: 'OPERATIONS',
  workspace_key: 'OPERATIONS_DASHBOARD',
  entitlement_id: 'tpe-operations',
  entitlement_revision: 2,
  entitlement_fingerprint: 'a'.repeat(128),
  entitlement_state: 'ACTIVE',
  generated_at: '2026-11-06T10:00:00Z',
  items: [{
    schema: 'WILSY-TENANT-MODULE-WORK-ITEM/V1',
    tenant_id: 'TENANT-OPS-1',
    work_item_id: 'tmw-1',
    title: 'Prepare operations plan',
    kind: 'TASK',
    status: 'OPEN',
    priority: 'HIGH',
    due_at: null,
    queue_position: 1,
    is_overdue: false,
    is_due_today: false,
    created_by_principal_id: 'worker-1',
    owner_principal_id: 'worker-1',
    assignment_revision: 0,
  }],
};

describe('tenant module workspace API contract', () => {
  beforeEach(() => {
    get.mockReset();
    post.mockReset();
  });

  it('accepts only the exact product, workspace, active entitlement and tenant-bound items', async () => {
    get.mockResolvedValue({ data: workspace });
    const result = await readTenantModuleWorkspace('OPERATIONS', 'TENANT-OPS-1');
    expect(get).toHaveBeenCalledWith('/tenant-modules/operations/workspace', expect.any(Object));
    expect(result.productId).toBe('OPERATIONS');
    expect(result.entitlement).toEqual({
      id: 'tpe-operations',
      revision: 2,
      fingerprint: 'a'.repeat(128),
      state: 'ACTIVE',
    });
    expect(result.items[0].tenant_id).toBe('TENANT-OPS-1');
  });

  it('refuses an unbound tenant before issuing an authenticated workspace read', async () => {
    await expect(readTenantModuleWorkspace('OPERATIONS')).rejects.toThrow(
      'TENANT_MODULE_WORKSPACE_TENANT_REQUIRED',
    );
    await expect(readTenantModuleWorkspace('OPERATIONS', ' ')).rejects.toThrow(
      'TENANT_MODULE_WORKSPACE_TENANT_REQUIRED',
    );
    expect(get).not.toHaveBeenCalled();
  });

  it('rejects a valid server response for a different active tenant', async () => {
    get.mockResolvedValue({ data: workspace });
    await expect(readTenantModuleWorkspace('OPERATIONS', 'OTHER-TENANT')).rejects.toThrow(
      'TENANT_MODULE_WORKSPACE_RESPONSE_INVALID',
    );
  });

  it('denies an absent or corrupted source owner and revision', async () => {
    get.mockResolvedValueOnce({ data: { ...workspace, items: [{
      ...workspace.items[0], assignment_revision: undefined,
    }] } });
    await expect(readTenantModuleWorkspace('OPERATIONS', 'TENANT-OPS-1'))
      .rejects.toThrow('TENANT_MODULE_WORKSPACE_RESPONSE_INVALID');
    get.mockResolvedValueOnce({ data: { ...workspace, items: [{
      ...workspace.items[0], owner_principal_id: 'another-worker',
    }] } });
    await expect(readTenantModuleWorkspace('OPERATIONS', 'TENANT-OPS-1'))
      .rejects.toThrow('TENANT_MODULE_WORKSPACE_RESPONSE_INVALID');
  });

  it('rejects an item whose tenant differs from the authenticated workspace tenant', async () => {
    get.mockResolvedValue({
      data: { ...workspace, items: [{ ...workspace.items[0], tenant_id: 'OTHER-TENANT' }] },
    });
    await expect(readTenantModuleWorkspace('OPERATIONS', 'TENANT-OPS-1')).rejects.toThrow(
      'TENANT_MODULE_WORKSPACE_RESPONSE_INVALID',
    );
  });

  it('rejects an inactive entitlement and a mismatched module product', async () => {
    get.mockResolvedValue({ data: { ...workspace, entitlement_state: 'SUSPENDED' } });
    await expect(readTenantModuleWorkspace('OPERATIONS', 'TENANT-OPS-1')).rejects.toThrow(
      'TENANT_MODULE_WORKSPACE_RESPONSE_INVALID',
    );
    get.mockResolvedValue({ data: { ...workspace, product_id: 'INTELLIGENCE' } });
    await expect(readTenantModuleWorkspace('OPERATIONS', 'TENANT-OPS-1')).rejects.toThrow(
      'TENANT_MODULE_WORKSPACE_RESPONSE_INVALID',
    );
  });

  it('sends stable command identity and fixed module routes', async () => {
    post.mockResolvedValue({ data: {
      tenant_id: 'TENANT-OPS-1', work_item_id: 'tmw_' + 'a'.repeat(32),
      status: 'OPEN', created_by_principal_id: 'worker-1',
    } });
    await createTenantModuleWorkItem(
      'INTELLIGENCE', { title: 'Review insight' }, 'stable-intel-key', 'TENANT-OPS-1',
    );
    expect(post).toHaveBeenCalledWith(
      '/tenant-modules/intelligence/workspace/work-items',
      { title: 'Review insight' },
      expect.objectContaining({ headers: { 'Idempotency-Key': 'stable-intel-key' } }),
    );
    post.mockResolvedValueOnce({ data: {
      tenant_id: 'TENANT-OPS-1', work_item_id: 'tmw-2',
      status: 'COMPLETED', completed_at: '2026-12-03T14:00:00+00:00',
    } });
    get.mockResolvedValueOnce({ data: {
      schema: 'WILSY-MODULE-COMPLETION-READBACK/V1',
      verified: true, tenant_id: 'TENANT-OPS-1', module: 'intelligence',
      work_item_id: 'tmw-2', owner_principal_id: 'worker-1', assignment_revision: 1,
      task: { tenant_id: 'TENANT-OPS-1', work_item_id: 'tmw-2',
        status: 'COMPLETED', completion_note: 'Insight reviewed',
        completed_at: '2026-12-03T14:00:00+00:00',
        updated_at: '2026-12-03T14:00:00+00:00' },
      event: { tenant_id: 'TENANT-OPS-1', module: 'intelligence',
        work_item_id: 'tmw-2', actor_principal_id: 'worker-1',
        owner_principal_id: 'worker-1', assignment_revision: 1,
        operation: 'COMPLETE', completion_note: 'Insight reviewed',
        completed_at: '2026-12-03T14:00:00+00:00',
        after_updated_at: '2026-12-03T14:00:00+00:00',
        fingerprint: 'c'.repeat(128) },
    } });
    const completion = await completeTenantModuleWorkItem('INTELLIGENCE', 'tmw-2', 'Insight reviewed', 'TENANT-OPS-1');
    expect(completion.evidence_verified).toBe(true);
    expect(get).toHaveBeenCalledWith(
      '/tenant-modules/intelligence/workspace/work-items/tmw-2/completion-evidence',
      expect.objectContaining({ forceNetworkRetry: true }),
    );
    expect(post).toHaveBeenLastCalledWith(
      '/tenant-modules/intelligence/workspace/work-items/tmw-2/complete',
      { completion_note: 'Insight reviewed' },
      expect.any(Object),
    );
  });
  it('rejects missing creation tenant and insecure idempotency before POST', async () => {
    await expect(createTenantModuleWorkItem(
      'OPERATIONS', { title: 'Review' }, 'stable-key', '',
    )).rejects.toThrow('MODULE_CREATE_TENANT_REQUIRED');
    await expect(createTenantModuleWorkItem(
      'OPERATIONS', { title: 'Review' }, '', 'TENANT-OPS-1',
    )).rejects.toThrow('MODULE_CREATE_IDEMPOTENCY_REQUIRED');
    expect(post).not.toHaveBeenCalled();
  });

  it('rejects a foreign-tenant or missing-source-identity creation receipt', async () => {
    post.mockResolvedValueOnce({ data: {
      tenant_id: 'OTHER-TENANT', work_item_id: 'tmw_' + 'a'.repeat(32),
      status: 'OPEN', created_by_principal_id: 'worker-1',
    } });
    await expect(createTenantModuleWorkItem(
      'OPERATIONS', { title: 'Review' }, 'stable-key', 'TENANT-OPS-1',
    )).rejects.toThrow('MODULE_CREATE_RECEIPT_INVALID');
    post.mockResolvedValueOnce({ data: {
      tenant_id: 'TENANT-OPS-1', work_item_id: 'tmw-unsafe',
      status: 'OPEN', created_by_principal_id: 'worker-1',
    } });
    await expect(createTenantModuleWorkItem(
      'OPERATIONS', { title: 'Review' }, 'stable-key', 'TENANT-OPS-1',
    )).rejects.toThrow('MODULE_CREATE_RECEIPT_INVALID');
  });

  it('limits recipient choices to source-admitted workers for exact tenant and module', async () => {
    get.mockResolvedValue({ data: {
      schema: 'WILSY-MODULE-ELIGIBLE-RECIPIENTS/V1',
      module: 'operations', tenant_id: 'TENANT-OPS-1',
      items: [{ principal_id: 'worker-2', admission: 'CURRENT' }],
      next_cursor: null,
    } });
    const result = await readTenantModuleEligibleRecipients('OPERATIONS', 'TENANT-OPS-1');
    expect(result.items[0].principal_id).toBe('worker-2');
    expect(get).toHaveBeenCalledWith(
      '/tenant-modules/operations/workspace/eligible-recipients',
      expect.objectContaining({ forceNetworkRetry: true }),
    );
    get.mockResolvedValue({ data: { ...result, tenant_id: 'OTHER-TENANT' } });
    await expect(readTenantModuleEligibleRecipients('OPERATIONS', 'TENANT-OPS-1'))
      .rejects.toThrow('MODULE_RECIPIENT_SOURCE_INVALID');
  });

  it('requires exact owner revision and matching assignment command receipt', async () => {
    post.mockResolvedValue({ data: {
      tenant_id: 'TENANT-OPS-1', module: 'operations', work_item_id: 'tmw-1',
      revision: 3, status: 'ACTIVE', assignee_principal_id: 'worker-3',
    } });
    const command = {
      expected_revision: 2, expected_assignee_principal_id: null,
      recipient_principal_id: 'worker-3', reason: 'Recover revoked operational task',
    };
    const receipt = await transitionTenantModuleWorkAssignment(
      'OPERATIONS', 'tmw-1', 'reassign', command, 'stable-recovery-command', 'TENANT-OPS-1',
    );
    expect(receipt.revision).toBe(3);
    expect(post).toHaveBeenCalledWith(
      '/tenant-modules/operations/workspace/work-items/tmw-1/reassign',
      command, expect.objectContaining({
        headers: { 'Idempotency-Key': 'stable-recovery-command' },
      }),
    );
    post.mockResolvedValue({ data: { ...receipt, revision: 2 } });
    await expect(transitionTenantModuleWorkAssignment(
      'OPERATIONS', 'tmw-1', 'reassign', command, 'stable-recovery-command', 'TENANT-OPS-1',
    )).rejects.toThrow('MODULE_ASSIGNMENT_RECEIPT_INVALID');
  });

  it('fails closed before issuing a command without an exact active tenant', async () => {
    const command = { expected_revision: 0, recipient_principal_id: 'worker-2', reason: 'Delegated work' };
    await expect(transitionTenantModuleWorkAssignment(
      'OPERATIONS', 'tmw-1', 'assign', command, 'stable-key', '',
    )).rejects.toThrow('MODULE_ASSIGNMENT_TENANT_REQUIRED');
    await expect(completeTenantModuleWorkItem(
      'OPERATIONS', 'tmw-1', 'Work completed', '',
    )).rejects.toThrow('MODULE_COMPLETION_TENANT_REQUIRED');
    expect(post).not.toHaveBeenCalled();
  });

  it('rejects a foreign-tenant assignment receipt without accepting a transferred owner', async () => {
    post.mockResolvedValue({ data: {
      tenant_id: 'OTHER-TENANT', module: 'operations', work_item_id: 'tmw-1',
      revision: 1, status: 'ACTIVE', assignee_principal_id: 'worker-2',
    } });
    await expect(transitionTenantModuleWorkAssignment(
      'OPERATIONS', 'tmw-1', 'assign',
      { expected_revision: 0, recipient_principal_id: 'worker-2', reason: 'Governed assignment' },
      'stable-key', 'TENANT-OPS-1',
    )).rejects.toThrow('MODULE_ASSIGNMENT_RECEIPT_SCOPE_INVALID');
  });

  it('rejects a foreign-tenant completion receipt before trusting the audit readback', async () => {
    post.mockResolvedValue({ data: {
      tenant_id: 'OTHER-TENANT', work_item_id: 'tmw-1',
      status: 'COMPLETED', completed_at: '2026-12-07T05:00:00Z',
    } });
    await expect(completeTenantModuleWorkItem(
      'OPERATIONS', 'tmw-1', 'Evidence complete', 'TENANT-OPS-1',
    )).rejects.toThrow('MODULE_COMPLETION_RECEIPT_INVALID');
    expect(get).not.toHaveBeenCalled();
  });

  it('rejects missing identity in completion audit despite a matching receipt', async () => {
    post.mockResolvedValue({ data: {
      tenant_id: 'TENANT-OPS-1', work_item_id: 'tmw-1',
      status: 'COMPLETED', completed_at: '2026-12-07T05:00:00Z',
    } });
    get.mockResolvedValue({ data: {
      schema: 'WILSY-MODULE-COMPLETION-READBACK/V1', verified: true,
      module: 'operations', work_item_id: 'tmw-1', tenant_id: 'TENANT-OPS-1',
      owner_principal_id: '', assignment_revision: 1,
      task: { tenant_id: 'TENANT-OPS-1', work_item_id: 'tmw-1', status: 'COMPLETED',
        completed_at: '2026-12-07T05:00:00Z', completion_note: 'Evidence complete',
        updated_at: '2026-12-07T05:00:00Z' },
      event: { tenant_id: 'TENANT-OPS-1', work_item_id: 'tmw-1',
        module: 'operations', operation: 'COMPLETE',
        owner_principal_id: '', actor_principal_id: '', assignment_revision: 1,
        completed_at: '2026-12-07T05:00:00Z', after_updated_at: '2026-12-07T05:00:00Z',
        completion_note: 'Evidence complete', fingerprint: 'c'.repeat(128) },
    } });
    await expect(completeTenantModuleWorkItem(
      'OPERATIONS', 'tmw-1', 'Evidence complete', 'TENANT-OPS-1',
    )).rejects.toThrow('MODULE_COMPLETION_AUDIT_READBACK_UNVERIFIED');
  });

  it('never claims completion when independently persisted audit is unavailable', async () => {
    post.mockResolvedValueOnce({ data: {
      tenant_id: 'TENANT-OPS-1', work_item_id: 'tmw-1', status: 'COMPLETED',
      completed_at: '2026-12-03T14:00:00+00:00',
    } });
    get.mockResolvedValueOnce({ data: { verified: false } });
    await expect(completeTenantModuleWorkItem('OPERATIONS', 'tmw-1', 'Done with evidence', 'TENANT-OPS-1'))
      .rejects.toThrow('MODULE_COMPLETION_AUDIT_READBACK_UNVERIFIED');
  });

});

/*
 * ARTIFACT: client/src/services/tenantModuleWorkspaceService.test.js
 * VERSION: v1.2.1-P0-BOUND-READ-ASSERTION-CERT
 * AUTHORITY BOUNDARY: Only synthetic assertions; EOS retains all module mutations and IAM.
 * TENANT POSTURE: No cross-tenant fallback or source grants.
 * FAIL-CLOSED POSTURE: Incorrect source receipt/audit rejects completion.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 */
// END OF WILSY OS SOVEREIGN ARTIFACT
