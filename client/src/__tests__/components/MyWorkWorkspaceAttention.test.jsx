/**
 * TITLE: WILSY OS Source-owned My Work Attention Handoff Tests
 * VERSION: v1.10.0-UNFOCUSED-ATTENTION-FRESH-READ
 * AUTHORITY: Wilsy OS Core Governance
 * EPITOME: Verifies that Daily Attention and Headquarters focus only exact
 *          work keys admitted by fresh EOS projection and retain session scope.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/MyWorkWorkspaceAttention.test.jsx
 * COLLABORATION / OWNERSHIP: MyWorkWorkspace.jsx, shared projection validator,
 *                            EOS /api/my-work and source-owned completion routes.
 * CERTIFICATION / UPDATE DATE: 2026-11-26
 * CHANGELOG: v1.10.0-UNFOCUSED-ATTENTION-FRESH-READ verifies the Daily Attention full-queue handoff forces a fresh exact-session EOS projection even when no task key is selected.
 * CHANGELOG: v1.9.4-DUPLICATE-TITLE-ROW-ASSERTIONS targets the unique accessible queue row in session and tenant switch assertions where Next up and the queue intentionally repeat task titles.
 * CHANGELOG: v1.9.2-CURRENT-SESSION-STALE-READ-ASSERTIONS selects the exact accessible task row when Next up repeats the same title; tenant, session and late-read assertions remain intact.
 * CHANGELOG: v1.9.0-ISOLATED-SESSION-READ-SEQUENCE isolates every test from the coordinator's short-lived exact-session cache and waits on the rendered task row where Next up intentionally repeats its title; tenant and read-sequence assertions remain intact.
 * CHANGELOG: v1.8.0-AUTHENTICATED-SESSION-FIXTURE supplies the exact authenticated AuthContext required by the shared EOS projection reader in every route-handoff test; production scope validation remains unchanged.
 * CHANGELOG: v1.7.0-INPLACE-TASK-ATTENTION-HANDOFF-CERT requires exact-source in-place task execution instead of the retired dialog, preserving focus, foreign-source denial and late-result suppression.
 * CHANGELOG: v1.6.0-CANONICAL-TASK-DIALOG-HANDOFF-CERT verifies exact-source Attention handoff through the shared Projects-style task dialog, preserving focus, foreign-source denial and late-result suppression.
 * CHANGELOG: v1.5.0-INPLACE-FOCUS-HANDOFF-CERT certifies selected
 *            source-owned task regions in the in-place Projects-style
 *            workspace, including route handoff, scope and draft isolation.
 * CHANGELOG: v1.4.0-QUEUE-DETAIL-HANDOFF-CERT validates compact queue row
 *            highlighting, focused detail handoff, current session isolation,
 *            route refresh and dirty draft clearing when authority scope changes.
 *            v1.3.0-SHARED-PROJECTION-FOCUS-HANDOFF certified source-key handoff
 *            and session-generation invalidation before the queue refactor.
 * COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
 * SECURITY / PRIVACY POSTURE: Synthetic exact-scope records and mocked reads only.
 * TENANT BOUNDARY: Route state never inserts unauthorized work.
 * AUTHORITY BOUNDARY: Source-owned completion endpoints remain exclusive.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter, useNavigate } from 'react-router-dom';
import AuthContext from '../../contexts/authContext.jsx';
import api from '../../services/api.js';
import MyWorkWorkspace from '../../components/workspaces/MyWorkWorkspace.jsx';

vi.mock('../../services/api.js', () => ({ default: { get: vi.fn(), post: vi.fn() } }));
vi.mock('../../services/legalOperationsService.js', () => ({ completeLegalWorkItem: vi.fn() }));

const item = {
  source: 'OPERATIONS', source_key: 'OPERATIONS:WORK-1', work_item_id: 'WORK-1',
  kind: 'TASK', title: 'Confirm dispatch evidence', description: 'Source-generated work',
  status: 'OPEN', priority: 'HIGH', is_overdue: false, due_at: null,
};
const payload = {
  schema: 'WILSY-OS-UNIFIED-MY-WORK/V1', tenant_id: 'tenant-a', principal_id: 'principal-a',
  as_of: '2026-11-09T06:00:00+00:00', items: [item],
  summary: { active_count: 1, overdue_count: 0, source_counts: { OPERATIONS: 1 } },
  sources_included: ['OPERATIONS'],
  authority: { commands_owned_by: 'SOURCE_SERVICES', permits_completion: false },
};
const selectedRow = () => document.querySelector('[role="listitem"] > button');
let syntheticSessionGeneration = 100;
const authenticatedAuth = {
  user: {
    id: 'principal-a', tenantId: 'tenant-a', role: 'TENANT_OWNER',
    businessRole: 'tenant_owner', membershipRevision: 4, businessRoleRevision: 9,
  },
  token: 'synthetic-authenticated-session-token',
  sessionGeneration: 100,
  isAuthenticated: true,
  authStage: 'AUTHENTICATED',
};
const renderAuthenticated = (ui, options) => render(
  <AuthContext.Provider value={authenticatedAuth}>{ui}</AuthContext.Provider>,
  options,
);

const renderWithFocus = (focusWorkItem) => renderAuthenticated(
  <MemoryRouter initialEntries={[{ pathname: '/my-work', state: { focusWorkItem } }]}>
    <MyWorkWorkspace />
  </MemoryRouter>,
);
function NavigationHarness({state = { focusWorkItem: item.source_key }, label = 'Open attention item'}) {
  const navigate = useNavigate();
  return <><button onClick={() => navigate('/my-work', { state })}>{label}</button><MyWorkWorkspace /></>;
}

beforeEach(() => {
  syntheticSessionGeneration += 1;
  authenticatedAuth.sessionGeneration = syntheticSessionGeneration;
  vi.clearAllMocks();
  api.get.mockResolvedValue({ data: payload });
  api.post.mockResolvedValue({ data: { work_item_id: item.work_item_id, status: 'COMPLETED' } });
});

describe('Daily Attention and Headquarters My Work handoff', () => {
  it('opens only the EOS-admitted work selected by route state', async () => {
    renderWithFocus(item.source_key);
    await screen.findByRole('region', { name: 'Task execution: ' + item.title });
    expect(screen.queryByRole('dialog')).toBeNull();
    expect(document.querySelector('[data-workspace-mode="SOURCE_TASK"]')).toBeTruthy();
    expect(selectedRow().closest('article').className).toContain('ring-2');
    await waitFor(() => expect(document.activeElement).toBe(screen.getByRole('button', { name: 'Back to work' })));
    expect(api.get).toHaveBeenCalledTimes(1);
    expect(api.post).not.toHaveBeenCalled();
  });

  it('opens the exact verified source key supplied by Headquarters', async () => {
    renderAuthenticated(<MemoryRouter><MyWorkWorkspace focusWorkItem={item.source_key} /></MemoryRouter>);
    await screen.findByRole('region', { name: 'Task execution: ' + item.title });
    expect(selectedRow().closest('article').className).toContain('ring-2');
    expect(api.post).not.toHaveBeenCalled();
  });

  it('does not create or highlight a record from a forged route key', async () => {
    renderWithFocus('OPERATIONS:NOT-AUTHORISED');
    await waitFor(() => expect(selectedRow()).toBeTruthy());
    expect(selectedRow().getAttribute('aria-pressed')).toBe('false');
    expect(screen.queryByText('NOT-AUTHORISED')).toBeNull();
    expect(screen.queryByRole('region', { name: 'Task execution: ' + item.title })).toBeNull();
    expect(api.post).not.toHaveBeenCalled();
  });

  it('re-reads EOS when Attention hands off newly arrived work on the same route', async () => {
    api.get.mockResolvedValueOnce({ data: {
      ...payload, items: [], summary: { active_count: 0, overdue_count: 0, source_counts: { OPERATIONS: 0 } },
    } }).mockResolvedValueOnce({ data: payload });
    renderAuthenticated(<MemoryRouter initialEntries={['/my-work']}><NavigationHarness /></MemoryRouter>);
    await screen.findByText('No active work in admitted sources');
    fireEvent.click(screen.getByRole('button', { name: 'Open attention item' }));
    await screen.findByRole('region', { name: 'Task execution: ' + item.title });
    expect(api.get).toHaveBeenCalledTimes(2);
  });

  it('forces a fresh EOS read when Daily Attention opens the full queue without a selected item', async () => {
    api.get.mockResolvedValueOnce({ data: {
      ...payload, items: [], summary: { active_count: 0, overdue_count: 0, source_counts: { OPERATIONS: 0 } },
    } }).mockResolvedValueOnce({ data: payload });
    renderAuthenticated(<MemoryRouter initialEntries={['/my-work']}><NavigationHarness state={{ refreshMyWork: true }} label="Open full My Work queue" /></MemoryRouter>);
    await screen.findByText('No active work in admitted sources');
    fireEvent.click(screen.getByRole('button', { name: 'Open full My Work queue' }));
    await screen.findByRole('button', { name: /Confirm dispatch evidence, Operations, HIGH, Open/ });
    expect(api.get).toHaveBeenCalledTimes(2);
  });

  it('rejects a late prior route read after the new source readback', async () => {
    let resolveOld;
    api.get.mockImplementationOnce(() => new Promise((resolve) => { resolveOld = resolve; }))
      .mockResolvedValueOnce({ data: payload });
    renderAuthenticated(<MemoryRouter initialEntries={['/my-work']}><NavigationHarness /></MemoryRouter>);
    await waitFor(() => expect(api.get).toHaveBeenCalledTimes(1));
    fireEvent.click(screen.getByRole('button', { name: 'Open attention item' }));
    await screen.findByRole('region', { name: 'Task execution: ' + item.title });
    await act(async () => resolveOld({ data: { ...payload, items: [{ ...item, title: 'Obsolete source snapshot' }] } }));
    expect(screen.queryByText('Obsolete source snapshot')).toBeNull();
    expect(screen.getByRole('region', { name: 'Task execution: ' + item.title })).toBeTruthy();
  });

  it('suppresses a prior projection read after session generation changes', async () => {
    const user = { id: 'principal-a', tenantId: 'tenant-a', role: 'TENANT_OWNER', businessRole: 'tenant_owner', membershipRevision: 4, businessRoleRevision: 9 };
    let oldRequestConfig;
    let resolveOld;
    api.get.mockImplementationOnce((_path, config) => {
      oldRequestConfig = config;
      return new Promise((resolve) => { resolveOld = resolve; });
    }).mockResolvedValueOnce({ data: { ...payload, items: [{ ...item, title: 'Current session work' }] } });
    const harness = (sessionGeneration) => <AuthContext.Provider value={{ ...authenticatedAuth, user, sessionGeneration }}><MemoryRouter><MyWorkWorkspace /></MemoryRouter></AuthContext.Provider>;
    const { rerender } = render(harness(authenticatedAuth.sessionGeneration));
    await waitFor(() => expect(api.get).toHaveBeenCalledTimes(1));
    rerender(harness(authenticatedAuth.sessionGeneration + 1));
    await waitFor(() => expect(selectedRow()).toBeTruthy());
    expect(screen.getByRole('button', { name: /Current session work/ })).toBeTruthy();
    expect(oldRequestConfig.signal.aborted).toBe(false);
    await act(async () => resolveOld({ data: { ...payload, items: [{ ...item, title: 'Obsolete session work' }] } }));
    expect(screen.queryByText('Obsolete session work')).toBeNull();
    expect(selectedRow()?.textContent).toContain('Current session work');
  });

  it('clears an unsent completion note and drawer when same-principal capacity changes', async () => {
    const userA = { id: 'principal-a', tenantId: 'tenant-a', role: 'TENANT_OWNER', businessRole: 'tenant_owner', membershipRevision: 4, businessRoleRevision: 9 };
    const userB = { ...userA, businessRole: 'tenant_partner', businessRoleRevision: 10 };
    api.get.mockResolvedValueOnce({ data: payload }).mockResolvedValueOnce({ data: {
      ...payload, items: [{ ...item, title: 'Revised capacity task' }],
    } });
    const harness = (user) => <AuthContext.Provider value={{ ...authenticatedAuth, user }}><MemoryRouter><MyWorkWorkspace /></MemoryRouter></AuthContext.Provider>;
    const { rerender } = render(harness(userA));
    await waitFor(() => expect(selectedRow()).toBeTruthy());
    fireEvent.click(selectedRow());
    fireEvent.change(screen.getByLabelText('Completion note'), { target: { value: 'Private draft from former capacity' } });
    rerender(harness(userB));
    expect(screen.queryByText(item.title)).toBeNull();
    await waitFor(() => expect(selectedRow()).toBeTruthy());
    expect(screen.getByRole('button', { name: /Revised capacity task/ })).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: /Revised capacity task/ }));
    expect(screen.getByLabelText('Completion note').value).toBe('');
    expect(api.get).toHaveBeenCalledTimes(2);
    expect(api.post).not.toHaveBeenCalled();
  });

  it('clears prior tenant rows and drafts after authenticated tenant scope changes', async () => {
    const userA = { id: 'principal-a', tenantId: 'tenant-a', role: 'TENANT_OWNER', businessRole: 'tenant_owner' };
    const userB = { id: 'principal-b', tenantId: 'tenant-b', role: 'TENANT_OWNER', businessRole: 'tenant_partner' };
    const other = { ...item, source_key: 'OPERATIONS:WORK-B', work_item_id: 'WORK-B', title: 'Second tenant task' };
    api.get.mockResolvedValueOnce({ data: payload }).mockResolvedValueOnce({ data: {
      ...payload, tenant_id: userB.tenantId, principal_id: userB.id, items: [other],
    } });
    const harness = (user) => <AuthContext.Provider value={{ ...authenticatedAuth, user }}><MemoryRouter><MyWorkWorkspace /></MemoryRouter></AuthContext.Provider>;
    const { rerender } = render(harness(userA));
    await waitFor(() => expect(selectedRow()?.textContent).toContain(item.title));
    fireEvent.click(selectedRow());
    fireEvent.change(screen.getByLabelText('Completion note'), { target: { value: 'Prior tenant private draft' } });
    rerender(harness(userB));
    expect(screen.queryByText(item.title)).toBeNull();
    await waitFor(() => expect(selectedRow()?.textContent).toContain('Second tenant task'));
    fireEvent.click(selectedRow());
    expect(screen.getByLabelText('Completion note').value).toBe('');
    expect(api.post).not.toHaveBeenCalled();
  });

  it('fails closed when the server projection tenant differs from AuthContext', async () => {
    const user = { id: 'principal-a', tenantId: 'tenant-a' };
    api.get.mockResolvedValueOnce({ data: { ...payload, tenant_id: 'tenant-b' } });
    render(<AuthContext.Provider value={{ ...authenticatedAuth, user }}><MemoryRouter><MyWorkWorkspace /></MemoryRouter></AuthContext.Provider>);
    await screen.findByRole('alert');
    expect(screen.getByText('MY_WORK_SCOPE_MISMATCH')).toBeTruthy();
    expect(screen.queryByText(item.title)).toBeNull();
    expect(api.post).not.toHaveBeenCalled();
  });
});

/*
 * ARTIFACT: MyWorkWorkspaceAttention.test.jsx
 * VERSION: v1.10.0-UNFOCUSED-ATTENTION-FRESH-READ
 * AUTHORITY BOUNDARY: Authenticated projection handoff; source owns commands.
 * TENANT POSTURE: Only current exact-scope EOS rows may be focused.
 * FAIL-CLOSED POSTURE: Forged, stale and foreign route records are not displayed.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
