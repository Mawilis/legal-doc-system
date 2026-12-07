/**
 * TITLE: WILSY OS Tenant Module Source Client Interaction Certification
 * VERSION: v1.1.2-P0-MULTIWORK-COMPLETE-SELECTOR
 * AUTHORITY: Existing authenticated Operations/Intelligence workspace and EOS client contracts.
 * EPITOME: Verify source-owned tasks, current assignment, completion and entitlement denial in rendered interactions.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/tests/client/TenantModuleWorkspace.test.jsx
 * COLLABORATION / OWNERSHIP: TenantModuleWorkspace JSX, EOS module clients, source readback and authenticated My Work.
 * CERTIFICATION / UPDATE DATE: 2026-12-07
 * CHANGELOG: v1.1.2-P0-MULTIWORK-COMPLETE-SELECTOR selects the existing task's Complete control after independently verified creation adds another task, retaining the expected completion API and tenant assertions.
 * HISTORICAL CHANGELOG: v1.1.1-P0-EXACT-ASSIGNMENT-ASSERTION aligns revoked-assignment expectation with exact tenant argument.
 * HISTORICAL CHANGELOG: v1.1.0-P0-VERIFIED-CREATION-UI-CERT ensures authenticated tenant reaches all commands and verifies source-created task identity before clearing the draft.
 * CHANGELOG: v1.1.2-P0-MULTIWORK-COMPLETE-SELECTOR records metadata for existing source IAM, action and UX assertions without removing or weakening tests.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: Synthetic tenant and work fixtures; no live worker data or permissions.
 * TENANT BOUNDARY: Exact synthetic tenant; EOS owns admission and source mutation.
 * AUTHORITY BOUNDARY: Test neither grants workforce roles nor claims external event execution.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */

import React from 'react';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { beforeEach, describe, expect, it, vi } from 'vitest';

const { readTenantModuleWorkspace, createTenantModuleWorkItem, completeTenantModuleWorkItem, readTenantModuleEligibleRecipients, transitionTenantModuleWorkAssignment, tenantContext } = vi.hoisted(() => ({
  readTenantModuleWorkspace: vi.fn(),
  createTenantModuleWorkItem: vi.fn(),
  completeTenantModuleWorkItem: vi.fn(),
  readTenantModuleEligibleRecipients: vi.fn(),
  transitionTenantModuleWorkAssignment: vi.fn(),
  tenantContext: { activeTenant: { tenantId: 'TENANT-OPS-1', name: 'Test Tenant' } },
}));

vi.mock('../../src/contexts/authContext.jsx', () => ({
  useAuth: () => ({ user: { id: 'principal-module-test', role: 'TENANT_OWNER', tenantId: 'TENANT-OPS-1' }, tenant: { tenantId: 'TENANT-OPS-1' } }),
}));
vi.mock('../../src/contexts/tenantContext.jsx', () => ({
  useTenants: () => tenantContext,
}));
vi.mock('../../src/components/os/WilsyOSDashboardChrome.jsx', () => ({
  default: ({ children }) => <div data-testid="authenticated-os-chrome">{children}</div>,
}));

vi.mock('../../src/services/tenantModuleWorkspaceService.js', () => ({
  readTenantModuleWorkspace,
  createTenantModuleWorkItem,
  completeTenantModuleWorkItem,
  readTenantModuleEligibleRecipients,
  transitionTenantModuleWorkAssignment,
}));

import TenantModuleWorkspace from '../../src/components/os/TenantModuleWorkspace.jsx';

const operationsSnapshot = {
  tenantId: 'TENANT-OPS-1',
  productId: 'OPERATIONS',
  workspaceKey: 'OPERATIONS_DASHBOARD',
  entitlement: { id: 'tpe-operations', revision: 2, fingerprint: 'b'.repeat(128), state: 'ACTIVE' },
  generatedAt: '2026-11-06T10:00:00Z',
  items: [{
    schema: 'WILSY-TENANT-MODULE-WORK-ITEM/V1',
    tenant_id: 'TENANT-OPS-1',
    work_item_id: 'tmw-ops-1',
    title: 'Publish operations runbook',
    kind: 'TASK',
    status: 'OPEN',
    priority: 'HIGH',
    due_at: null,
    queue_position: 1,
    is_overdue: false,
    is_due_today: false,
    owner_principal_id: 'principal-module-test',
    created_by_principal_id: 'principal-module-test',
    assignment_revision: 0,
  }],
};

describe('independent tenant module daily-use workspace', () => {
  beforeEach(() => {
    tenantContext.activeTenant = { tenantId: 'TENANT-OPS-1', name: 'Test Tenant' };
    readTenantModuleWorkspace.mockReset();
    createTenantModuleWorkItem.mockReset();
    completeTenantModuleWorkItem.mockReset();
    readTenantModuleEligibleRecipients.mockReset();
    transitionTenantModuleWorkAssignment.mockReset();
    readTenantModuleEligibleRecipients.mockResolvedValue({
      schema: 'WILSY-MODULE-ELIGIBLE-RECIPIENTS/V1',
      module: 'operations', tenant_id: 'TENANT-OPS-1',
      items: [{ principal_id: 'worker-two', admission: 'CURRENT' }],
      next_cursor: null,
    });
    transitionTenantModuleWorkAssignment.mockResolvedValue({
      revision: 1, status: 'ACTIVE', assignee_principal_id: 'worker-two',
    });
    vi.stubGlobal('crypto', { randomUUID: () => 'certified-assignment-command' });
    readTenantModuleWorkspace.mockResolvedValue(operationsSnapshot);
    createTenantModuleWorkItem.mockResolvedValue({ work_item_id: 'tmw-ops-2', tenant_id: 'TENANT-OPS-1', status: 'OPEN', created_by_principal_id: 'principal-module-test' });
    completeTenantModuleWorkItem.mockResolvedValue({ status: 'COMPLETED' });
  });

  it('loads Operations from its own product API and exposes keyboard-accessible task controls', async () => {
    render(<TenantModuleWorkspace moduleId="OPERATIONS" />);
    expect(await screen.findByText('Publish operations runbook')).toBeInTheDocument();
    expect(readTenantModuleWorkspace).toHaveBeenCalledWith('OPERATIONS', 'TENANT-OPS-1');
    expect(screen.getByRole('button', { name: 'Refresh EOS' })).toBeInTheDocument();
    const titleField = screen.getByLabelText('Action title');
    expect(titleField).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Create action' })).toBeDisabled();
    fireEvent.change(titleField, { target: { value: 'Create first operations action' } });
    expect(screen.getByRole('button', { name: 'Create action' })).toBeEnabled();
  });

  it('creates and completes work only through the Operations EOS commands', async () => {
    readTenantModuleWorkspace.mockResolvedValueOnce(operationsSnapshot).mockResolvedValueOnce({
      ...operationsSnapshot, items: [...operationsSnapshot.items, {
        ...operationsSnapshot.items[0], work_item_id: 'tmw-ops-2',
      }],
    });
    render(<TenantModuleWorkspace moduleId="OPERATIONS" />);
    await screen.findByText('Publish operations runbook');
    fireEvent.change(screen.getByLabelText('Action title'), { target: { value: 'Review operating procedure' } });
    fireEvent.click(screen.getByRole('button', { name: 'Create action' }));
    await waitFor(() => expect(createTenantModuleWorkItem).toHaveBeenCalledWith('OPERATIONS', expect.objectContaining({
      title: 'Review operating procedure',
      kind: 'TASK',
    }), expect.any(String), 'TENANT-OPS-1'));
    fireEvent.click((await screen.findAllByRole('button', { name: 'Complete' }))[0]);
    await waitFor(() => expect(completeTenantModuleWorkItem).toHaveBeenCalledWith(
      'OPERATIONS', 'tmw-ops-1', expect.any(String), 'TENANT-OPS-1',
    ));
  });

  it('keeps the work draft and reports an unverified creation if the new source ID is absent from the queue', async () => {
    render(<TenantModuleWorkspace moduleId="OPERATIONS" />);
    await screen.findByText('Publish operations runbook');
    fireEvent.change(screen.getByLabelText('Action title'), {
      target: { value: 'Review an actual operational exception' },
    });
    fireEvent.click(screen.getByRole('button', { name: 'Create action' }));
    expect(await screen.findByRole('alert')).toHaveTextContent('MODULE_CREATE_SOURCE_READBACK_PENDING');
    expect(screen.getByLabelText('Action title')).toHaveValue('Review an actual operational exception');
    expect(screen.queryByText('EOS verified the new source task')).not.toBeInTheDocument();
  });

  it('assigns from source-admitted worker selector and verifies actual revision readback', async () => {
    readTenantModuleWorkspace.mockResolvedValueOnce(operationsSnapshot)
      .mockResolvedValueOnce({
        ...operationsSnapshot, items: [{
          ...operationsSnapshot.items[0],
          owner_principal_id: 'worker-two', assignment_revision: 1,
        }],
      });
    render(<TenantModuleWorkspace moduleId="OPERATIONS" />);
    await screen.findByText('Publish operations runbook');
    fireEvent.click(screen.getByRole('button', { name: 'Manage assignment' }));
    expect(await screen.findByRole('option', { name: /worker-two/ })).toBeInTheDocument();
    fireEvent.change(screen.getByLabelText('Current eligible worker'), {
      target: { value: 'worker-two' },
    });
    fireEvent.change(screen.getByLabelText('Assignment decision reason'), {
      target: { value: 'Assign verified daily operating work' },
    });
    fireEvent.click(screen.getByRole('button', { name: 'Assign worker' }));
    await waitFor(() => expect(transitionTenantModuleWorkAssignment).toHaveBeenCalledWith(
      'OPERATIONS', 'tmw-ops-1', 'assign',
      expect.objectContaining({
        expected_revision: 0,
        expected_assignee_principal_id: null,
        recipient_principal_id: 'worker-two',
      }),
      expect.any(String), 'TENANT-OPS-1',
    ));
    expect(await screen.findByText(/EOS verifies the new task owner and assignment revision/))
      .toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Complete' })).toBeDisabled();
  });

  it('revokes a worker assignment and never claims success without source readback', async () => {
    const assigned = {
      ...operationsSnapshot,
      items: [{ ...operationsSnapshot.items[0],
        owner_principal_id: 'worker-two', assignment_revision: 1 }],
    };
    readTenantModuleWorkspace.mockResolvedValueOnce(assigned)
      .mockResolvedValueOnce({
        ...assigned,
        items: [{ ...assigned.items[0],
          owner_principal_id: null, assignment_revision: 2 }],
      });
    transitionTenantModuleWorkAssignment.mockResolvedValueOnce({
      status: 'REVOKED', revision: 2, assignee_principal_id: null,
    });
    render(<TenantModuleWorkspace moduleId="OPERATIONS" />);
    await screen.findByText('Publish operations runbook');
    fireEvent.click(screen.getByRole('button', { name: 'Manage assignment' }));
    fireEvent.change(screen.getByLabelText('Assignment decision reason'), {
      target: { value: 'Revoke after active workforce responsibility change' },
    });
    fireEvent.click(screen.getByRole('button', { name: 'Revoke assignment' }));
    await waitFor(() => expect(transitionTenantModuleWorkAssignment).toHaveBeenCalledWith(
      'OPERATIONS', 'tmw-ops-1', 'revoke',
      expect.objectContaining({
        expected_revision: 1, expected_assignee_principal_id: 'worker-two',
        recipient_principal_id: null,
      }), expect.any(String), 'TENANT-OPS-1',
    ));
    expect(await screen.findByText(/task remains open for governed reassignment/)).toBeInTheDocument();
    expect(screen.getByText(/Unassigned · needs reassignment/)).toBeInTheDocument();
  });

  it('retains the assignment form when EOS does not confirm new ownership', async () => {
    render(<TenantModuleWorkspace moduleId="OPERATIONS" />);
    await screen.findByText('Publish operations runbook');
    fireEvent.click(screen.getByRole('button', { name: 'Manage assignment' }));
    await screen.findByRole('option', { name: /worker-two/ });
    fireEvent.change(screen.getByLabelText('Current eligible worker'), {
      target: { value: 'worker-two' },
    });
    fireEvent.change(screen.getByLabelText('Assignment decision reason'), {
      target: { value: 'Assign daily duty to admitted worker' },
    });
    fireEvent.click(screen.getByRole('button', { name: 'Assign worker' }));
    expect(await screen.findByRole('alert')).toHaveTextContent(
      'MODULE_ASSIGNMENT_SOURCE_READBACK_PENDING',
    );
    expect(screen.getByLabelText('Assignment decision reason')).toHaveValue(
      'Assign daily duty to admitted worker',
    );
  });

  it('refreshes from EOS and re-reads on workspace re-entry', async () => {
    const { unmount } = render(<TenantModuleWorkspace moduleId="OPERATIONS" />);
    expect(await screen.findByText('Publish operations runbook')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Refresh EOS' }));
    await waitFor(() => expect(readTenantModuleWorkspace).toHaveBeenCalledTimes(2));
    unmount();
    render(<TenantModuleWorkspace moduleId="OPERATIONS" />);
    expect(await screen.findByText('Publish operations runbook')).toBeInTheDocument();
    await waitFor(() => expect(readTenantModuleWorkspace).toHaveBeenCalledTimes(3));
  });

  it('creates and completes Intelligence work only through its own EOS queue', async () => {
    const intelligenceSnapshot = {
      ...operationsSnapshot,
      productId: 'INTELLIGENCE',
      workspaceKey: 'INTELLIGENCE_DASHBOARD',
      items: [{
        ...operationsSnapshot.items[0],
        work_item_id: 'tmw-intel-1',
        title: 'Validate quarterly insight',
      }],
    };
    readTenantModuleWorkspace.mockResolvedValueOnce(intelligenceSnapshot).mockResolvedValueOnce({
      ...intelligenceSnapshot, items: [...intelligenceSnapshot.items, {
        ...intelligenceSnapshot.items[0], work_item_id: 'tmw-ops-2',
        title: 'Review decision evidence',
      }],
    });
    render(<TenantModuleWorkspace moduleId="INTELLIGENCE" />);
    expect(await screen.findByText('Validate quarterly insight')).toBeInTheDocument();
    fireEvent.change(screen.getByLabelText('Action title'), { target: { value: 'Review decision evidence' } });
    fireEvent.click(screen.getByRole('button', { name: 'Create action' }));
    await waitFor(() => expect(createTenantModuleWorkItem).toHaveBeenCalledWith('INTELLIGENCE', expect.objectContaining({
      title: 'Review decision evidence',
      kind: 'TASK',
    }), expect.any(String), 'TENANT-OPS-1'));
    fireEvent.click((await screen.findAllByRole('button', { name: 'Complete' }))[0]);
    await waitFor(() => expect(completeTenantModuleWorkItem).toHaveBeenCalledWith(
      'INTELLIGENCE', 'tmw-intel-1', expect.any(String), 'TENANT-OPS-1',
    ));
  });

  it('does not leak Operations work when switching to Intelligence within the same tenant', async () => {
    const { rerender } = render(<TenantModuleWorkspace moduleId="OPERATIONS" />);
    expect(await screen.findByText('Publish operations runbook')).toBeInTheDocument();
    const next = {
      ...operationsSnapshot, productId: 'INTELLIGENCE',
      workspaceKey: 'INTELLIGENCE_DASHBOARD',
      items: [{ ...operationsSnapshot.items[0],
        work_item_id: 'intel-source-1', title: 'Prepare verified insight' }],
    };
    readTenantModuleWorkspace.mockResolvedValue(next);
    rerender(<TenantModuleWorkspace moduleId="INTELLIGENCE" />);
    await waitFor(() => expect(readTenantModuleWorkspace).toHaveBeenLastCalledWith(
      'INTELLIGENCE', 'TENANT-OPS-1',
    ));
    expect(screen.queryByText('Publish operations runbook')).not.toBeInTheDocument();
    expect(await screen.findByText('Prepare verified insight')).toBeInTheDocument();
  });

  it('never displays the previous tenant queue after active tenant changes', async () => {
    const { rerender } = render(<TenantModuleWorkspace moduleId="OPERATIONS" />);
    expect(await screen.findByText('Publish operations runbook')).toBeInTheDocument();
    tenantContext.activeTenant = { tenantId: 'TENANT-OPS-2', name: 'Second Tenant' };
    readTenantModuleWorkspace.mockRejectedValue(new Error('TENANT_MODULE_WORKSPACE_RESPONSE_INVALID'));
    rerender(<TenantModuleWorkspace moduleId="OPERATIONS" />);
    await waitFor(() => expect(readTenantModuleWorkspace).toHaveBeenLastCalledWith('OPERATIONS', 'TENANT-OPS-2'));
    expect(screen.queryByText('Publish operations runbook')).not.toBeInTheDocument();
    expect(await screen.findByRole('alert')).toHaveTextContent('valid module workspace');
  });

  it('explains unavailable and expired-session states without exposing cached tasks', async () => {
    readTenantModuleWorkspace.mockRejectedValue({ response: { status: 503 } });
    const { unmount } = render(<TenantModuleWorkspace moduleId="INTELLIGENCE" />);
    expect(await screen.findByRole('alert')).toHaveTextContent('service or entitlement authority is unavailable');
    expect(screen.queryByText('Publish operations runbook')).not.toBeInTheDocument();
    unmount();

    readTenantModuleWorkspace.mockRejectedValue({ response: { status: 401 } });
    render(<TenantModuleWorkspace moduleId="INTELLIGENCE" />);
    expect(await screen.findByRole('alert')).toHaveTextContent('authenticated session is unavailable');
  });

  it('preserves visible keyboard focus and responsive queue/form layouts', () => {
    const css = readFileSync(
      resolve(process.cwd(), 'src/components/os/TenantModuleWorkspace.module.css'),
      'utf8',
    );
    expect(css).toContain(':focus-visible');
    expect(css).toContain('@media (max-width: 900px)');
    expect(css).toContain('@media (max-width: 620px)');
    expect(css).toContain('.queueItem { flex-direction: column; }');
  });

  it('does not display cached/sample work when the module is denied or unavailable', async () => {
    readTenantModuleWorkspace.mockRejectedValue({ response: { status: 403 } });
    render(<TenantModuleWorkspace moduleId="INTELLIGENCE" />);
    expect(await screen.findByRole('alert')).toHaveTextContent('not currently admitted');
    expect(screen.queryByText('Publish operations runbook')).not.toBeInTheDocument();
    expect(readTenantModuleWorkspace).toHaveBeenCalledWith('INTELLIGENCE', 'TENANT-OPS-1');
  });
});

/*
 * ARTIFACT: client/tests/client/TenantModuleWorkspace.test.jsx
 * VERSION: v1.1.2-P0-MULTIWORK-COMPLETE-SELECTOR
 * AUTHORITY BOUNDARY: Synthetic UI test only; EOS retains authorization and source writes.
 * TENANT POSTURE: Exact tenant, no fallback or cross-principal leakage.
 * FAIL-CLOSED POSTURE: Denied/unavailable modules show no cached source actions.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 */
// END OF WILSY OS SOVEREIGN ARTIFACT
