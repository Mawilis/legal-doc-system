/**
 * TITLE: WILSY OS Authenticated My Work Execution Queue Tests
 * VERSION: v1.32.3-PAGINATION-LABEL-ID-CERT
 * CHANGELOG: v1.32.3-PAGINATION-LABEL-ID-CERT verifies the stable pagination Rows control receives its explicit foreground despite inherited gold label styling.
 * CHANGELOG: v1.32.2-FOOTER-LABEL-CONTRAST-CERT verifies the pagination Rows label stays muted blue rather than inheriting gold chrome.
 * CHANGELOG: v1.32.1-FOREGROUND-ROW-LOCATOR-CERT targets the rendered row's actual accessible title while retaining the computed filter, detail-heading and action foreground assertions.
 * CHANGELOG: v1.32.0-FOREGROUND-CONTRAST-REGRESSION-CERT checks browser-computed filter-label, task-detail heading and blue-action foreground colours against inherited white-text styling.
 * AUTHORITY: Wilsy OS Core Governance
 * EPITOME: Certifies compact queue rendering, source filters, detail access,
 *          keyboard/focus behavior, source-owned completion and EOS readback.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/MyWorkWorkspace.test.jsx
 * COLLABORATION / OWNERSHIP: MyWorkWorkspace.jsx, shared projection validator,
 *                            EOS My Work and independent source commands.
 * CERTIFICATION / UPDATE DATE: 2026-12-04
 * CHANGELOG: v1.31.0-REFRESH-STATUS-COMPACT-NEXT-ACTION-CERT waits for initial projection refresh to finish before exercising a manual forced refresh, and verifies the retained compact next-action strip.
 * CHANGELOG: v1.29.0-WORKER-READY-WORK-ENTRY-CERT proves every-worker next ready source entry and fail-closed handling of dependency-blocked Projects tasks without command side effects.
 * HISTORICAL CHANGELOG: v1.28.1-UNAMBIGUOUS-STATUS-LANDMARK removed ambiguous status landmark lookup.
 * HISTORICAL CHANGELOG: v1.28.0-BOUNDED-MY-WORK-VERIFY-CERT certified source verification, safe return and deny-by-default work display.
 * HISTORICAL CHANGELOG: v1.27.1-P0-SOURCE-PENDING-ACTION-STATUS asserted pending-action lifecycle without generic HR completion authority.
 * HISTORICAL CHANGELOG: v1.27.0-P0-FOUNDER-EXECUTION-ORDER-CERT checks Owner focus displays source-verified Projects ahead of stale CRM backlog, retains all rows and manual due ordering, preserves CRM direct filter and emits no mutation.
 * HISTORICAL CHANGELOG: v1.26.1-P0-AUTHENTICATED-MODULE-CUSTODY-FIXTURES supplies exact actor and tenant context to evidence-based Operations completion client tests.
 * HISTORICAL CHANGELOG: v1.26.0-P0-MODULE-COMPLETION-EVIDENCE-CLIENT-CERT confirms independent module event+task readback before removing completed source task, retaining notes on missing audit.
 * HISTORICAL CHANGELOG: v1.25.1-P0-COMPACT-CRM-ACTION-ADMISSION-CERT waits for the independently authorized CRM execution control rather than source detail copy in the collapsed workbench, retaining exact completion-audit positive and denial assertions.
 * HISTORICAL CHANGELOG: v1.25.0-P0-CRM-AUDITED-COMPLETION-CLIENT-CERT certifies CRM completion only after authenticated source status, exact actor-bound immutable COMPLETE before/after history and queue reconciliation; absent audit keeps task open with truthful error.
 * HISTORICAL CHANGELOG: v1.24.0-DIRECT-SOURCE-TASK-ACTIONS-CERT verifies an independently EOS-admitted CRM edit is presented immediately in the source-task canvas, without a secondary legacy activity step.
 * CHANGELOG: v1.23.0-INPLACE-WORK-EXECUTION-CERT certifies true in-place task execution without a floating modal, preserves source-owned command readback, dirty-draft guard and focus return.
 * CHANGELOG: v1.22.0-ATTENTION-TASK-ORIGIN-RETURN-CERT ensures CRM work opened from Daily attention closes back to its originating route and reopens Daily attention, never dropping into an unrelated work list.
 * CHANGELOG: v1.21.0-CANONICAL-PROJECT-SOURCE-ROUTING-CERT proves exact source-verified Projects work opens the canonical Projects route and does not mutate work or open the incomplete My Work details.
 * CHANGELOG: v1.20.0-UNIFIED-MODAL-SOURCE-CAPABILITY-CERT verifies the shared Projects/My Work task-modal header, CRM capability gating, and canonical command reconciliation behind independently admitted source actions.
 * CHANGELOG: v1.19.0-SOURCE-NEUTRAL-TASK-DETAIL-CERT certifies the task-first details view with CRM actions and audit under an explicit source tab. Existing CRM update, cancel, status/revision readback regressions continue through the same authorized source-specific controls.
 * CHANGELOG: v1.18.0-INPLACE-WORK-FOCUS-CERT verifies the approved
 *            Projects-style in-place record region and Back-to-work focus
 *            restoration without requiring the retired floating dialog.
 * CHANGELOG: v1.17.2-SOURCE-PROVENANCE-FIXTURE-CERT repairs
 *            the new Operating work fixture to carry exact source evidence
 *            and revision while keeping an explicitly unclassified row
 *            unverified. The production source validator remains strict.
 * CHANGELOG: v1.17.1-SOVEREIGN-AUDIENCE-TEST-CHANGELOG restores
 *            the exact historical compact-toolbar test-version attribution
 *            while preserving source-taxonomy filter regression coverage.
 * CHANGELOG: v1.17.0-GOVERNED-WORK-AUDIENCE-FILTER-CERT verifies
 *            the operational Operating/Platform/Needs classification selector,
 *            visible unclassified items and no implied category or hidden work.
 * CHANGELOG: v1.16.0-COMPACT-EXECUTION-TOOLBAR-CERT confirms
 *            one responsive control region, actionable verified filters,
 *            due-today visibility and no duplicate vertical summary rows.
 * CHANGELOG: v1.16.0-COMPACT-EXECUTION-TOOLBAR-CERT distinguishes
 *            the verified Overdue filter count from per-row overdue badges.
 * CHANGELOG: v1.16.0-COMPACT-EXECUTION-TOOLBAR-CERT proves
 *            successful audited Draft transition removes the active row,
 *            decrements the verified count and exposes saved owner drafts.
 * CHANGELOG: v1.16.0-COMPACT-EXECUTION-TOOLBAR-CERT verifies
 *            modeless desktop dialogue and accessible concurrent queue,
 *            alongside mouse drag and keyboard edge resizing.
 * CHANGELOG: v1.12.0-MOUSE-DRAG-RESIZE-CERT exercises the
 *            desktop mouse fallback via actual down/move/up input and
 *            retains keyboard shrink and authenticated source denial cases.
 * CHANGELOG: v1.11.0-INTERACTIVE-RESIZE-CERT simulates real pointer
 *            resizing and keyboard width reduction, not merely existence
 *            of the workbench resize handle.
 * CHANGELOG: v1.10.0-FLOATING-RESIZE-AND-AUTHORITY-CERT checks
 *            the independent resizable dialog handle and explicit EOS
 *            denied-UPDATE disclosure, without displaying unauthorized
 *            mutation controls or inventing source status.
 * CHANGELOG: v1.9.0-SOURCE-AUDITED-PROGRESS-CERT proves the
 *            In Progress state changes only after source command, persisted
 *            status audit and a fresh authenticated My Work projection.
 * CHANGELOG: v1.8.0-SOURCE-AUDITED-CANCEL-CERT verifies source-owned
 *            cancellation POST, mandatory reason, revision, idempotency,
 *            persisted cancellation event and fresh queue removal.
 * CHANGELOG: v1.7.1-SOURCE-EDIT-DUAL-SURFACE-CERT confirms the
 *            updated title is present in both the verified work row and
 *            source detail without assuming it occurs only once.
 * CHANGELOG: v1.7.0-SOURCE-AUDITED-EDIT-BROWSER-CERT verifies
 *            independently permitted CRM editing with exact PATCH payload,
 *            source/audit/unified readback, and denial when UPDATE is absent.
 *            No in-browser synthetic persistence is accepted.
 * CHANGELOG: v1.6.0-CRM-SOURCE-DETAIL-READBACK-CERT verifies exact source-owned CRM
 *            record details and fails closed for foreign-tenant data without
 *            creating browser audit or lifecycle authority.
 *            v1.5.1-LOCAL-TIMEZONE-VERIFICATION-CERT certifies the exact EOS as_of instant
 *            in the runner's browser-local timezone, retaining a real
 *            timestamp assertion across Johannesburg and UTC environments.
 *            v1.5.0-DENSE-EXECUTION-QUEUE-CERT covers responsive detail drawer
 *            lifecycle, compact row list, filters/order, dirty draft protection,
 *            exact source completion receipts, projection readback and failure.
 *            v1.4.0-HR-SOURCE-NAVIGATION-CERT verifies only EOS-admitted HR
 *            navigation, never client HR action authority.
 * COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
 * SECURITY / PRIVACY POSTURE: Synthetic records and mocked transport only.
 * TENANT BOUNDARY: Projection tenant/principal are checked before display.
 * AUTHORITY BOUNDARY: Only owning source services may complete work.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { MemoryRouter, useLocation } from 'react-router-dom';
import MyWorkWorkspace from '../../components/workspaces/MyWorkWorkspace.jsx';
import api from '../../services/api.js';
import AuthContext from '../../contexts/authContext.jsx';
import { completeLegalWorkItem } from '../../services/legalOperationsService.js';
import { readAttentionSourceActions } from '../../services/attentionFeedClient.js';

vi.mock('../../services/legalOperationsService.js', () => ({
  completeLegalWorkItem: vi.fn(),
}));
vi.mock('../../services/api.js', () => ({ default: { get: vi.fn(), post: vi.fn(), patch: vi.fn() } }));
vi.mock('../../services/attentionFeedClient.js', () => ({ readAttentionSourceActions: vi.fn() }));

const payload = {
  schema: 'WILSY-OS-UNIFIED-MY-WORK/V1',
  tenant_id: 'tenant-a',
  principal_id: 'principal-a',
  as_of: '2026-11-06T10:00:00+00:00',
  summary: {
    active_count: 2,
    overdue_count: 1,
    source_counts: { OPERATIONS: 1, LEGAL: 1 },
  },
  sources_included: ['OPERATIONS', 'LEGAL'],
  authority: { commands_owned_by: 'SOURCE_SERVICES', permits_completion: false },
  items: [
    {
      source: 'OPERATIONS', source_key: 'OPERATIONS:ops-1', work_item_id: 'ops-1',
      title: 'Prepare daily operations report', description: 'Review the verified operating figures.',
      status: 'OPEN', priority: 'HIGH', kind: 'TASK', due_at: '2026-11-05T10:00:00+00:00', is_overdue: true,
    },
    {
      source: 'LEGAL', source_key: 'LEGAL:legal-1', work_item_id: 'legal-1',
      title: 'Review matter evidence', description: '',
      status: 'OPEN', priority: 'NORMAL', kind: 'TASK', due_at: null, is_overdue: false,
    },
  ],
};

const MODULE_COMPLETED_AT = '2026-11-06T11:00:00+00:00';
const moduleCompletionEvidence = (note = 'Reviewed and reconciled.') => ({
  schema: 'WILSY-MODULE-COMPLETION-READBACK/V1',
  verified: true, tenant_id: 'tenant-a', module: 'operations',
  work_item_id: 'ops-1', owner_principal_id: 'principal-a',
  assignment_revision: 0,
  task: {
    tenant_id: 'tenant-a', work_item_id: 'ops-1',
    status: 'COMPLETED', completion_note: note,
    completed_at: MODULE_COMPLETED_AT, updated_at: MODULE_COMPLETED_AT,
  },
  event: {
    tenant_id: 'tenant-a', module: 'operations', work_item_id: 'ops-1',
    actor_principal_id: 'principal-a', owner_principal_id: 'principal-a',
    assignment_revision: 0, operation: 'COMPLETE', before_status: 'OPEN',
    after_status: 'COMPLETED', completion_note: note,
    completed_at: MODULE_COMPLETED_AT,
    after_updated_at: MODULE_COMPLETED_AT,
    fingerprint: 'a'.repeat(128),
  },
});

let testSessionGeneration = 40;
const testAuth = {
  isAuthenticated: true,
  authStage: 'AUTHENTICATED',
  token: 'synthetic-test-token',
  user: { id: 'principal-a', tenantId: 'tenant-a' },
  sessionGeneration: testSessionGeneration,
};
const renderWorkspace = (props = {}) => render(
  <AuthContext.Provider value={testAuth}>
    <MemoryRouter><MyWorkWorkspace {...props} /></MemoryRouter>
  </AuthContext.Provider>,
);
const renderAuthorizedWorkspace = () => render(
  <AuthContext.Provider value={testAuth}>
    <MemoryRouter><MyWorkWorkspace /></MemoryRouter>
  </AuthContext.Provider>,
);
const openRow = async (title, sourceActions = false) => {
  const row = await screen.findByRole('button', { name: new RegExp(title) });
  fireEvent.click(row);
  if (sourceActions) {
    fireEvent.click(await screen.findByRole('button', { name: 'Authorized CRM source actions & history' }));
  }
  return row;
};

beforeEach(() => {
  testSessionGeneration += 1;
  testAuth.sessionGeneration = testSessionGeneration;
  vi.clearAllMocks();
  readAttentionSourceActions.mockResolvedValue({ sourceActions: {}, unavailableSources: [] });
  api.get.mockResolvedValue({ data: payload });
  api.post.mockImplementation(async (path) => ({
    data: { work_item_id: decodeURIComponent(path.split('/').at(-2)), status: 'COMPLETED' },
  }));
  completeLegalWorkItem.mockResolvedValue({ work_item_id: 'legal-1', completion_event_id: 'event-1' });
});

function RouteProbe() {
  const location = useLocation();
  return <output data-testid="current-work-route">{location.pathname + location.search}</output>;
}

describe('attention-origin task return', () => {
  it('returns CRM task closure to its original Daily attention route instead of the My Work queue', async () => {
    const crm = {
      source: 'CRM', source_key: 'CRM:crm-7', work_item_id: 'crm-7',
      title: 'Follow up with customer', description: 'Read-only CRM work',
      status: 'OPEN', priority: 'NORMAL', kind: 'TASK', due_at: null, is_overdue: false,
    };
    api.get.mockResolvedValue({ data: {
      ...payload, items: [crm], sources_included: ['CRM'],
      summary: { active_count: 1, overdue_count: 0, source_counts: { CRM: 1 } },
    } });
    const ReturnProbe = () => {
      const route = useLocation();
      return <output data-testid="attention-return-route">
        {route.pathname + route.search + '|' + String(route.state?.reopenDailyAttention === true)}
      </output>;
    };
    render(<AuthContext.Provider value={{ ...testAuth, user: { id: 'principal-a', tenantId: 'tenant-a' }, sessionGeneration: 30 }}>
      <MemoryRouter initialEntries={[{
        pathname: '/my-work',
        state: { focusWorkItem: 'CRM:crm-7',
          attentionReturn: { pathname: '/headquarters', search: '?section=overview' } },
      }]}>
        <MyWorkWorkspace/>
        <ReturnProbe/>
      </MemoryRouter>
    </AuthContext.Provider>);
    expect(await screen.findByRole('region', { name: 'Task execution: Follow up with customer' })).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: 'Back to Daily attention' }));
    await waitFor(() => expect(screen.getByTestId('attention-return-route')).toHaveTextContent(
      '/headquarters?section=overview|true'));
    expect(screen.queryByRole('region', { name: 'Task execution: Follow up with customer' })).toBeNull();
    expect(api.post).not.toHaveBeenCalled();
    expect(api.patch).not.toHaveBeenCalled();
  });
});

describe('canonical source-owned project task routing', () => {
  it('opens an EOS-admitted Projects task in the Projects workspace instead of the incomplete My Work drawer', async () => {
    const projectId = 'prj-' + 'a'.repeat(48);
    const taskId = 'ptk-' + 'b'.repeat(48);
    const item = {
      source: 'PROJECTS', source_key: 'PROJECTS:' + taskId, work_item_id: taskId,
      project_id: projectId, owner_principal_id: 'principal-a', title: 'Verify engineering milestone',
      description: 'Evidence belongs to Projects', kind: 'TASK',
      status: 'IN_PROGRESS', priority: 'NORMAL', is_overdue: false,
      due_at: null, due_date: '2026-11-27', action_authority: 'SOURCE_SERVICE_ONLY',
      completion_route: null, dependency_total: 0, dependency_remaining: 0,
      dependency_readiness: 'READY',
    };
    api.get.mockResolvedValue({ data: {
      ...payload, items: [item], sources_included: ['PROJECTS'],
      summary: { active_count: 1, overdue_count: 0, source_counts: { PROJECTS: 1 } },
    } });
    render(<AuthContext.Provider value={{ ...testAuth, user: { id: 'principal-a', tenantId: 'tenant-a' }, sessionGeneration: 12 }}>
      <MemoryRouter initialEntries={['/headquarters?section=my-work']}>
        <MyWorkWorkspace />
        <RouteProbe />
      </MemoryRouter>
    </AuthContext.Provider>);
    fireEvent.click(await screen.findByRole('button', { name: /Verify engineering milestone/ }));
    await waitFor(() => expect(screen.getByTestId('current-work-route').textContent).toContain('section=projects'));
    const query = new URLSearchParams(screen.getByTestId('current-work-route').textContent.split('?')[1]);
    expect(query.get('project')).toBe(projectId);
    expect(query.get('task')).toBe(taskId);
    expect(query.get('work')).toBeNull();
    expect(screen.queryByRole('region', { name: /Verify engineering milestone/ })).toBeNull();
    expect(api.post).not.toHaveBeenCalled();
    expect(api.patch).not.toHaveBeenCalled();
  });
});

describe('Founder daily execution opening order', () => {
  it('puts governed Projects before overdue CRM without suppressing the CRM work or changing source custody', async () => {
    const projectId = 'prj-' + 'a'.repeat(48);
    const taskId = 'ptk-' + 'b'.repeat(48);
    const project = {
      source: 'PROJECTS', source_key: 'PROJECTS:' + taskId, work_item_id: taskId,
      project_id: projectId, owner_principal_id: 'principal-a', title: 'Review governed project milestone',
      description: 'Project next action', kind: 'TASK', status: 'IN_PROGRESS',
      priority: 'NORMAL', is_overdue: false, due_at: null, due_date: '2026-12-10',
      action_authority: 'SOURCE_SERVICE_ONLY', completion_route: null,
      dependency_total: 0, dependency_remaining: 0, dependency_readiness: 'READY',
    };
    const crm = {
      ...payload.items[0], source: 'CRM', source_key: 'CRM:crm-overdue',
      work_item_id: 'crm-overdue', title: 'Old CRM follow-up', priority: 'CRITICAL',
    };
    api.get.mockResolvedValue({ data: {
      ...payload, sources_included: ['CRM', 'PROJECTS'], items: [crm, project],
      summary: { active_count: 2, overdue_count: 1, source_counts: { CRM: 1, PROJECTS: 1 } },
    } });
    render(<AuthContext.Provider value={{ ...testAuth,
      user: { id: 'principal-a', tenantId: 'tenant-a', businessRole: 'tenant_owner' },
      sessionGeneration: testSessionGeneration,
    }}><MemoryRouter><MyWorkWorkspace /></MemoryRouter></AuthContext.Provider>);
    await screen.findAllByText('Review governed project milestone');
    const queue = await screen.findByRole('list', { name: 'Authorized work items' });
    const titles = () => Array.from(queue.querySelectorAll('button[aria-label]'))
      .map(button => button.getAttribute('aria-label'));
    expect(titles()[0]).toContain('Review governed project milestone');
    expect(titles()[1]).toContain('Old CRM follow-up');
    expect(screen.queryByText(/CRM remains in the verified queue below/)).toBeNull();
    fireEvent.change(screen.getByRole('combobox', { name: 'Sort' }), {
      target: { value: 'due' },
    });
    expect(titles()[0]).toContain('Old CRM follow-up');
    fireEvent.change(screen.getByRole('combobox', { name: 'Filter by work source' }), {
      target: { value: 'CRM' },
    });
    expect(screen.getByText('Old CRM follow-up')).toBeTruthy();
    expect(queue).not.toHaveTextContent('Review governed project milestone');
    expect(api.post).not.toHaveBeenCalled();
    expect(api.patch).not.toHaveBeenCalled();
  });
});

describe('authenticated My Work execution queue', () => {
  it('keeps current-source verification bounded and offers a return path without exposing unverified tasks', async () => {
    api.get.mockImplementation(() => new Promise(() => {}));
    render(<AuthContext.Provider value={{ ...testAuth }}><MemoryRouter initialEntries={['/my-work']}>
      <MyWorkWorkspace/>
      <RouteProbe/>
    </MemoryRouter></AuthContext.Provider>);
    expect(screen.getByRole('heading', { name: 'Opening your authorized work' })).toBeTruthy();
    expect(screen.getByText('Verifying your authorized work…').closest('[role="status"]')).toBeTruthy();
    expect(screen.queryAllByText('Prepare daily operations report')[0] || null).toBeNull();
    expect(screen.getByRole('main')).toHaveClass('bg-[#f5f7fc]');
    fireEvent.click(screen.getByRole('button', { name: 'Return to Headquarters' }));
    expect(screen.getByTestId('current-work-route')).toHaveTextContent('/headquarters');
    expect(api.post).not.toHaveBeenCalled();
  });

  it('starts a worker from an admitted next source action without inventing completion', async () => {
    renderWorkspace();
    const next = await screen.findByRole('region', { name: 'Next available work' });
    expect(next).toHaveTextContent('Prepare daily operations report');
    fireEvent.click(within(next).getByRole('button', { name: 'Open next action' }));
    expect(await screen.findByRole('region', { name: 'Task execution: Prepare daily operations report' })).toBeTruthy();
    expect(api.post).not.toHaveBeenCalled();
  });

  it('does not offer dependency-blocked Projects work as immediately available', async () => {
    const projectId = 'prj-' + 'a'.repeat(48);
    const taskId = 'ptk-' + 'b'.repeat(48);
    const blocked = {
      source: 'PROJECTS', source_key: 'PROJECTS:' + taskId, work_item_id: taskId,
      project_id: projectId, owner_principal_id: 'principal-a', title: 'Await project prerequisite',
      description: 'One governed predecessor is incomplete', kind: 'TASK',
      status: 'BLOCKED', priority: 'HIGH', is_overdue: false,
      due_at: null, due_date: '2026-11-27', action_authority: 'SOURCE_SERVICE_ONLY',
      completion_route: null, dependency_total: 1, dependency_remaining: 1,
      dependency_readiness: 'WAITING',
    };
    api.get.mockResolvedValue({ data: {
      ...payload, items: [blocked], sources_included: ['PROJECTS'],
      summary: { active_count: 1, overdue_count: 0, source_counts: { PROJECTS: 1 } },
    } });
    renderAuthorizedWorkspace();
    expect(await screen.findByText('Await project prerequisite')).toBeTruthy();
    expect(screen.queryByRole('region', { name: 'Next available work' })).toBeNull();
    expect(screen.getByText('Waiting on 1 predecessor')).toBeTruthy();
    expect(api.post).not.toHaveBeenCalled();
  });

  it('loads the validated EOS projection and renders one compact row per item', async () => {
    renderWorkspace();
    expect(await screen.findByRole('heading', { name: 'My Work' })).toBeTruthy();
    expect(screen.getAllByRole('listitem')).toHaveLength(2);
    expect(screen.getAllByText('Prepare daily operations report')[0]).toBeTruthy();
    expect(screen.getAllByText('Review matter evidence')[0]).toBeTruthy();
    expect(screen.getAllByText('Overdue').length).toBeGreaterThan(0);
    expect(screen.getByRole('button', { name: 'Overdue (1)' })).toBeTruthy();
    expect(screen.getByRole('region', { name: 'My Work controls' })).toBeTruthy();
    expect(screen.queryByRole('region', { name: 'Work queue summary' })).toBeNull();
    expect(screen.queryByRole('region', { name: 'Work status filters' })).toBeNull();
    expect(screen.getByRole('group', { name: 'Work status filters' })).toBeTruthy();
    expect(screen.getByText('Next up')).toBeTruthy();
    const nextAction = screen.getByRole('button', { name: 'Open next action' });
    expect(nextAction).toBeTruthy();
    expect(nextAction).toHaveClass('!text-white');
    expect(nextAction).toHaveStyle({ color: '#ffffff' });
    expect(screen.queryByRole('button', { name: 'Headquarters' })).toBeNull();
    expect(screen.queryByRole('button', { name: 'Open HR & Hiring' })).toBeNull();
    expect(screen.getByText('Due today 0')).toBeTruthy();
    expect(screen.getByText('Filters')).toBeTruthy();
    expect(screen.getByRole('combobox', { name: 'Filter by work source' })).toBeTruthy();
    // The verified source instant is stable; its visible local clock time is
    // determined by the browser environment, not the CI runner's region.
    const verifiedInstant = new Date(payload.as_of);
    expect(verifiedInstant.toISOString()).toBe('2026-11-06T10:00:00.000Z');
    const localVerifiedTime = verifiedInstant.toLocaleString(undefined, {
      dateStyle: 'medium', timeStyle: 'short',
    });
    expect(screen.getAllByText('Verified ' + localVerifiedTime).length).toBeGreaterThan(0);
    expect(api.get).toHaveBeenCalledTimes(1);
    const [path, request] = api.get.mock.calls[0];
    expect(path).toBe('/my-work');
    expect(request.forceNetworkRetry).toBe(true);
    expect(request.signal.aborted).toBe(false);
  });

  it('reads the selected CRM source record under the authenticated tenant', async () => {
    const crmItem = {
      ...payload.items[0], source: 'CRM', source_key: 'CRM:crm-1',
      work_item_id: 'crm-1', title: 'Prepare CRM launch plan', status: 'OPEN',
    };
    const crmProjection = {
      ...payload, items: [crmItem], sources_included: ['CRM'],
      summary: { active_count: 1, overdue_count: 1, source_counts: { CRM: 1 } },
    };
    const sourceRecord = {
      schema: 'WILSY-OWNER-COMMERCIAL-WORK-ITEM/V1',
      tenant_id: 'tenant-a', work_item_id: 'crm-1',
      title: crmItem.title, description: crmItem.description,
      kind: 'TASK', status: 'OPEN', priority: crmItem.priority,
      owner_principal_id: 'principal-a', source_type: null, source_id: null,
      due_at: crmItem.due_at, created_at: '2026-11-01T10:00:00+00:00',
      updated_at: '2026-11-06T10:00:00+00:00',
      completed_at: null, completion_note: null,
    };
    api.get.mockImplementation(async (path) => {
      if (path === '/my-work') return { data: crmProjection };
      if (path === '/crm/owner-workspace/work-items/crm-1') return { data: sourceRecord };
      throw new Error('UNEXPECTED_SOURCE_ROUTE');
    });
    render(
      <AuthContext.Provider value={{ ...testAuth, sessionGeneration: testSessionGeneration, user: {
        id: 'principal-a', tenantId: 'tenant-a',
      } }}>
        <MemoryRouter><MyWorkWorkspace /></MemoryRouter>
      </AuthContext.Provider>,
    );
    readAttentionSourceActions.mockResolvedValue({
      sourceActions: { CRM: ['UPDATE', 'COMPLETE'] }, unavailableSources: [],
    });
    const crmRow = await screen.findByRole('button', { name: /Prepare CRM launch plan/ });
    fireEvent.click(crmRow);
    expect(screen.getByRole('region', { name: 'Task execution: Prepare CRM launch plan' })).toBeTruthy();
    expect(await screen.findByText('Persisted source record verified for this tenant')).toBeTruthy();
    expect(screen.getByRole('region', { name: 'Verified CRM source record' })).toBeTruthy();
    const focus = screen.getByRole('region', { name: 'Task execution: Prepare CRM launch plan' });
    expect(focus).toBeTruthy();
    expect(focus.closest('.wilsy-source-task-focus')).toBeTruthy();
    expect(document.querySelector('main')?.hidden).toBe(true);
    expect(screen.getByRole('region', { name: 'Task execution: Prepare CRM launch plan' })).toBeTruthy();
    expect(screen.queryByRole('separator', { name: 'Resize work details' })).toBeNull();
    expect(screen.getByText('Principal recorded; human-readable name unavailable from this source')).toBeTruthy();
    expect(api.get).toHaveBeenCalledWith(
      '/crm/owner-workspace/work-items/crm-1',
      expect.objectContaining({ forceNetworkRetry: true, signal: expect.anything() }),
    );
  });


  it.each([
    ['verified', false],
    ['missing audit', true],
  ])('requires CRM immutable completion audit readback: %s', async (_label, missingAudit) => {
    const item = {
      ...payload.items[0], source: 'CRM', source_key: 'CRM:crm-complete',
      work_item_id: 'crm-complete', title: 'Audited CRM follow-up',
      status: 'OPEN',
    };
    const original = {
      schema: 'WILSY-OWNER-COMMERCIAL-WORK-ITEM/V1',
      tenant_id: 'tenant-a', work_item_id: item.work_item_id,
      title: item.title, description: item.description,
      kind: 'TASK', status: 'OPEN', priority: 'HIGH',
      owner_principal_id: 'principal-a', source_type: null, source_id: null,
      due_at: item.due_at, created_at: '2026-11-01T10:00:00+00:00',
      updated_at: '2026-11-06T10:00:00+00:00',
      completed_at: null, completion_note: null,
    };
    const after = {
      ...original, status: 'COMPLETED',
      completion_note: 'Verified customer completion',
      updated_at: '2026-11-06T12:00:00+00:00',
      completed_at: '2026-11-06T12:00:00+00:00',
    };
    let completed = false;
    const queue = {
      ...payload, items: [item], sources_included: ['CRM'],
      summary: {active_count:1, overdue_count:1, source_counts:{CRM:1}},
    };
    const emptyQueue = {
      ...queue, items: [],
      summary: {active_count:0, overdue_count:0, source_counts:{CRM:0}},
    };
    api.get.mockImplementation(async (path) => {
      if (path === '/my-work') return { data: completed ? emptyQueue : queue };
      if (path === '/crm/owner-workspace/work-items/crm-complete') {
        return { data: completed ? after : original };
      }
      if (path === '/crm/owner-workspace/work-items/crm-complete/history') {
        return { data: {
          tenant_id: 'tenant-a', work_item_id: 'crm-complete',
          events: completed && !missingAudit ? [{
            tenant_id: 'tenant-a', work_item_id: 'crm-complete',
            operation: 'COMPLETE', actor_principal_id: 'principal-a',
            recorded_at: after.completed_at, before: original, after,
          }] : [],
        } };
      }
      throw new Error('UNEXPECTED_SOURCE_ROUTE');
    });
    api.post.mockImplementation(async (path) => {
      if (path !== '/crm/owner-workspace/work-items/crm-complete/complete') {
        throw new Error('UNEXPECTED_COMMAND_ROUTE');
      }
      completed = true;
      return { data: after };
    });
    readAttentionSourceActions.mockResolvedValue({
      sourceActions: {CRM:['COMPLETE']}, unavailableSources:[],
    });
    render(
      <AuthContext.Provider value={{ ...testAuth,sessionGeneration:4,user:{
        id:'principal-a',tenantId:'tenant-a',
      }}}>
        <MemoryRouter><MyWorkWorkspace /></MemoryRouter>
      </AuthContext.Provider>,
    );
    await openRow('Audited CRM follow-up');
    const completeButton = await screen.findByRole('button', {name:'Complete through CRM'});
    fireEvent.change(screen.getByLabelText('Completion note'), {
      target:{value:'Verified customer completion'},
    });
    fireEvent.click(completeButton);
    await waitFor(() => expect(api.post).toHaveBeenCalledTimes(1));
    await waitFor(() => expect(
      api.get.mock.calls.some(([path]) =>
        path === '/crm/owner-workspace/work-items/crm-complete/history'
      ),
    ).toBe(true));
    if (missingAudit) {
      expect((await screen.findAllByText(/CRM_COMPLETION_AUDIT_READBACK_UNVERIFIED/)).length)
        .toBeGreaterThan(0);
      expect(screen.getByLabelText('Completion note').value)
        .toBe('Verified customer completion');
      expect(screen.getByRole('region', {name:'Task execution: Audited CRM follow-up'}))
        .toBeTruthy();
    } else {
      await waitFor(() => expect(screen.queryByRole('region', {
        name:'Task execution: Audited CRM follow-up',
      })).toBeNull());
      expect(screen.queryByText('Audited CRM follow-up')).toBeNull();
    }
  });


  it('edits a CRM task only after EOS UPDATE admission and verifies source audit and queue', async () => {
    const item = {
      ...payload.items[0], source: 'CRM', source_key: 'CRM:crm-edit-1',
      work_item_id: 'crm-edit-1', title: 'Original CRM task', status: 'OPEN',
    };
    const original = {
      schema: 'WILSY-OWNER-COMMERCIAL-WORK-ITEM/V1',
      tenant_id: 'tenant-a', work_item_id: item.work_item_id,
      title: item.title, description: item.description,
      kind: 'TASK', status: 'OPEN', priority: 'HIGH',
      owner_principal_id: 'principal-a',
      source_type: null, source_id: null, due_at: item.due_at,
      created_at: '2026-11-01T10:00:00+00:00',
      updated_at: '2026-11-06T10:00:00+00:00',
      completed_at: null, completion_note: null,
    };
    const updated = {
      ...original, title: 'Updated CRM task', description: 'Audited change',
      updated_at: '2026-11-06T10:15:00+00:00',
    };
    const initial = {
      ...payload, items: [item], sources_included: ['CRM'],
      summary: { active_count: 1, overdue_count: 1, source_counts: { CRM: 1 } },
    };
    const after = {
      ...initial,
      items: [{ ...item, title: updated.title, description: updated.description }],
    };
    let sourceUpdated = false;
    api.get.mockImplementation(async (path) => {
      if (path === '/my-work') return { data: sourceUpdated ? after : initial };
      if (path === '/crm/owner-workspace/work-items/crm-edit-1') {
        return { data: sourceUpdated ? updated : original };
      }
      if (path === '/crm/owner-workspace/work-items/crm-edit-1/history') {
        return { data: {
          schema: 'WILSY-OWNER-COMMERCIAL-WORK-HISTORY/V1',
          tenant_id: 'tenant-a', work_item_id: 'crm-edit-1',
          events: [{
            actor_principal_id: 'principal-a', recorded_at: updated.updated_at,
            before: original, after: updated,
          }],
        }};
      }
      throw new Error('UNEXPECTED_EDIT_READ');
    });
    readAttentionSourceActions.mockResolvedValue({
      sourceActions: { CRM: ['CREATE', 'UPDATE', 'COMPLETE'] },
      unavailableSources: [],
    });
    api.patch.mockImplementation(async () => {
      sourceUpdated = true;
      return { data: updated };
    });
    render(
      <AuthContext.Provider value={{ ...testAuth, sessionGeneration: 4, user: {
        id: 'principal-a', tenantId: 'tenant-a',
      } }}>
        <MemoryRouter><MyWorkWorkspace /></MemoryRouter>
      </AuthContext.Provider>,
    );
    await openRow('Original CRM task', true);
    await screen.findByText('Persisted source record verified for this tenant');
    fireEvent.click(await screen.findByRole('button', { name: 'Edit CRM task' }));
    fireEvent.change(screen.getByRole('textbox', { name: 'Edit CRM title' }), {
      target: { value: updated.title },
    });
    fireEvent.change(screen.getByRole('textbox', { name: 'Edit CRM description' }), {
      target: { value: updated.description },
    });
    fireEvent.click(screen.getByRole('button', { name: 'Save audited edit' }));
    await waitFor(() => expect(api.patch).toHaveBeenCalledTimes(1));
    const [route, request, options] = api.patch.mock.calls[0];
    expect(route).toBe('/crm/owner-workspace/work-items/crm-edit-1');
    expect(request).toMatchObject({
      title: updated.title, description: updated.description,
      priority: 'HIGH', expected_updated_at: original.updated_at,
    });
    expect(options.headers['Idempotency-Key']).toBeTruthy();
    await waitFor(() => expect(screen.getByText(
      'CRM edit confirmed by source, audit history and fresh My Work.',
    )).toBeTruthy());
    expect(api.get.mock.calls.some(([path]) => path.endsWith('/history'))).toBe(true);
    expect(screen.getAllByText(updated.title).length).toBeGreaterThanOrEqual(1);
  });


  it('cancels only a verified owned CRM task, then verifies history and refreshed queue', async () => {
    const item = {
      ...payload.items[0], source: 'CRM', source_key: 'CRM:crm-cancel-1',
      work_item_id: 'crm-cancel-1', title: 'Withdrawn CRM follow-up', status: 'OPEN',
    };
    const original = {
      schema: 'WILSY-OWNER-COMMERCIAL-WORK-ITEM/V1',
      tenant_id: 'tenant-a', work_item_id: item.work_item_id,
      title: item.title, description: item.description, kind: 'TASK',
      status: 'OPEN', priority: 'HIGH', owner_principal_id: 'principal-a',
      source_type: null, source_id: null, due_at: item.due_at,
      created_at: '2026-11-01T10:00:00+00:00',
      updated_at: '2026-11-06T10:00:00+00:00',
      completed_at: null, completion_note: null,
    };
    const cancelled = {
      ...original, status: 'CANCELLED', updated_at: '2026-11-06T10:20:00+00:00',
    };
    const initial = {
      ...payload, items: [item], sources_included: ['CRM'],
      summary: { active_count: 1, overdue_count: 1, source_counts: { CRM: 1 } },
    };
    const after = {
      ...initial, items: [],
      summary: { active_count: 0, overdue_count: 0, source_counts: { CRM: 0 } },
    };
    let committed = false;
    api.get.mockImplementation(async (path) => {
      if (path === '/my-work') return { data: committed ? after : initial };
      if (path.endsWith('/crm-cancel-1')) return { data: committed ? cancelled : original };
      if (path.endsWith('/crm-cancel-1/history')) {
        return { data: {
          schema: 'WILSY-OWNER-COMMERCIAL-WORK-HISTORY/V1',
          tenant_id: 'tenant-a', work_item_id: 'crm-cancel-1',
          events: [{ operation: 'CANCEL', reason: 'Requirement withdrawn',
            actor_principal_id: 'principal-a', recorded_at: cancelled.updated_at,
            before: original, after: cancelled }],
        } };
      }
      throw new Error('UNEXPECTED_CANCEL_READ');
    });
    readAttentionSourceActions.mockResolvedValue({
      sourceActions: { CRM: ['UPDATE', 'COMPLETE'] }, unavailableSources: [],
    });
    api.post.mockImplementation(async (path) => {
      if (!path.endsWith('/crm-cancel-1/cancel')) throw new Error('UNEXPECTED_CANCEL_POST');
      committed = true;
      return { data: cancelled };
    });
    render(
      <AuthContext.Provider value={{ ...testAuth, sessionGeneration: 4, user: {
        id: 'principal-a', tenantId: 'tenant-a',
      } }}>
        <MemoryRouter><MyWorkWorkspace /></MemoryRouter>
      </AuthContext.Provider>,
    );
    await openRow('Withdrawn CRM follow-up', true);
    await screen.findByText('Persisted source record verified for this tenant');
    fireEvent.click(await screen.findByRole('button', { name: 'Cancel task' }));
    fireEvent.change(screen.getByRole('textbox', { name: 'CRM cancellation reason' }), {
      target: { value: 'Requirement withdrawn' },
    });
    fireEvent.click(screen.getByRole('button', { name: 'Confirm cancellation' }));
    await waitFor(() => expect(api.post).toHaveBeenCalledTimes(1));
    const [url, body, options] = api.post.mock.calls[0];
    expect(url).toBe('/crm/owner-workspace/work-items/crm-cancel-1/cancel');
    expect(body).toEqual({
      reason: 'Requirement withdrawn', expected_updated_at: original.updated_at,
    });
    expect(options.headers['Idempotency-Key']).toBeTruthy();
    await waitFor(() => expect(screen.queryByRole('region', { name: /Task execution:/ })).toBeNull());
    expect(screen.queryByText('Withdrawn CRM follow-up')).toBeNull();
    expect(api.get.mock.calls.some(([path]) => path.endsWith('/history'))).toBe(true);
  });


  it('persists In Progress through source, status audit and refreshed active queue', async () => {
    const item = {
      ...payload.items[0], source: 'CRM', source_key: 'CRM:crm-progress',
      work_item_id: 'crm-progress', title: 'Production follow-up',
      status: 'OPEN',
    };
    const original = {
      schema: 'WILSY-OWNER-COMMERCIAL-WORK-ITEM/V1',
      tenant_id: 'tenant-a', work_item_id: 'crm-progress',
      title: item.title, description: item.description, kind: 'TASK',
      status: 'OPEN', priority: 'HIGH', owner_principal_id: 'principal-a',
      source_type: null, source_id: null, due_at: item.due_at,
      created_at: '2026-11-01T10:00:00+00:00',
      updated_at: '2026-11-06T10:00:00+00:00',
      completed_at: null, completion_note: null,
    };
    const progressed = {
      ...original, status: 'IN_PROGRESS',
      updated_at: '2026-11-06T10:20:00+00:00',
    };
    const initial = {
      ...payload, items: [item], sources_included: ['CRM'],
      summary: { active_count: 1, overdue_count: 1, source_counts: { CRM: 1 } },
    };
    let committed = false;
    api.get.mockImplementation(async (path) => {
      if (path === '/my-work') return { data: committed ? {
        ...initial, items: [{ ...item, status: 'IN_PROGRESS' }],
      } : initial };
      if (path === '/crm/owner-workspace/work-items/crm-progress') {
        return { data: committed ? progressed : original };
      }
      if (path.endsWith('/crm-progress/history')) return { data: {
        schema: 'WILSY-OWNER-COMMERCIAL-WORK-HISTORY/V1',
        tenant_id: 'tenant-a', work_item_id: 'crm-progress',
        events: [{ operation: 'STATUS', actor_principal_id: 'principal-a',
          before: original, after: progressed, recorded_at: progressed.updated_at }],
      } };
      throw new Error('UNEXPECTED_PROGRESS_READ');
    });
    readAttentionSourceActions.mockResolvedValue({
      sourceActions: { CRM: ['UPDATE'] }, unavailableSources: [],
    });
    api.post.mockImplementation(async (path) => {
      if (!path.endsWith('/crm-progress/status')) throw new Error('UNEXPECTED_PROGRESS_POST');
      committed = true;
      return { data: progressed };
    });
    render(
      <AuthContext.Provider value={{ ...testAuth, sessionGeneration: 4, user: {
        id: 'principal-a', tenantId: 'tenant-a',
      } }}>
        <MemoryRouter><MyWorkWorkspace /></MemoryRouter>
      </AuthContext.Provider>,
    );
    await openRow('Production follow-up', true);
    await screen.findByText('Persisted source record verified for this tenant');
    const select = await screen.findByRole('combobox', { name: 'CRM work status' });
    fireEvent.change(select, { target: { value: 'IN_PROGRESS' } });
    fireEvent.click(screen.getByRole('button', { name: 'Update status' }));
    await waitFor(() => expect(api.post).toHaveBeenCalledWith(
      '/crm/owner-workspace/work-items/crm-progress/status',
      { status: 'IN_PROGRESS', expected_updated_at: original.updated_at },
      expect.objectContaining({ headers: { 'Idempotency-Key': expect.any(String) } }),
    ));
    await waitFor(() => expect(screen.getAllByText('In Progress').length).toBeGreaterThan(0));
    expect(api.get.mock.calls.some(([path]) => path.endsWith('/history'))).toBe(true);
  });


  it('saves an active CRM task as Draft only after source, audit and queue removal', async () => {
    const item = {
      ...payload.items[0], source: 'CRM', source_key: 'CRM:draft-transition',
      work_item_id: 'draft-transition', title: 'Draft candidate task', status: 'OPEN',
    };
    const source = {
      schema: 'WILSY-OWNER-COMMERCIAL-WORK-ITEM/V1', tenant_id: 'tenant-a',
      work_item_id: 'draft-transition', title: item.title,
      description: item.description, kind: 'TASK', priority: item.priority,
      status: 'OPEN', owner_principal_id: 'principal-a',
      due_at: item.due_at, source_type: null, source_id: null,
      created_at: '2026-11-01T10:00:00+00:00',
      updated_at: '2026-11-06T10:00:00+00:00',
      completed_at: null, completion_note: null,
    };
    const draft = { ...source, status: 'DRAFT', updated_at: '2026-11-06T10:20:00+00:00' };
    const projection = {
      ...payload, items: [item], sources_included: ['CRM'],
      summary: { active_count: 1, overdue_count: 1, source_counts: { CRM: 1 } },
    };
    let saved = false;
    api.get.mockImplementation(async (path) => {
      if (path === '/my-work') return { data: saved
        ? { ...projection, items: [],
          summary: { active_count: 0, overdue_count: 0, source_counts: { CRM: 0 } } }
        : projection };
      if (path === '/crm/owner-workspace/work-items/draft-transition') {
        return { data: saved ? draft : source };
      }
      if (path.endsWith('/draft-transition/history')) return { data: {
        schema: 'WILSY-OWNER-COMMERCIAL-WORK-HISTORY/V1',
        tenant_id: 'tenant-a', work_item_id: 'draft-transition',
        events: [{ operation: 'STATUS', actor_principal_id: 'principal-a',
          before: source, after: draft, recorded_at: draft.updated_at }],
      } };
      throw new Error('UNEXPECTED_DRAFT_READ');
    });
    readAttentionSourceActions.mockResolvedValue({
      sourceActions: { CRM: ['UPDATE'] }, unavailableSources: [],
    });
    api.post.mockImplementation(async (path) => {
      if (path !== '/crm/owner-workspace/work-items/draft-transition/status') {
        throw new Error('UNEXPECTED_DRAFT_POST');
      }
      saved = true;
      return { data: draft };
    });
    render(
      <AuthContext.Provider value={{ ...testAuth, sessionGeneration: 4, user: {
        id: 'principal-a', tenantId: 'tenant-a',
      } }}>
        <MemoryRouter><MyWorkWorkspace /></MemoryRouter>
      </AuthContext.Provider>,
    );
    await openRow('Draft candidate task', true);
    await screen.findByText('Persisted source record verified for this tenant');
    fireEvent.change(await screen.findByRole('combobox', { name: 'CRM work status' }), {
      target: { value: 'DRAFT' },
    });
    fireEvent.click(screen.getByRole('button', { name: 'Update status' }));
    await waitFor(() => expect(api.post).toHaveBeenCalledWith(
      '/crm/owner-workspace/work-items/draft-transition/status',
      { status: 'DRAFT', expected_updated_at: source.updated_at },
      expect.objectContaining({ headers: { 'Idempotency-Key': expect.any(String) } }),
    ));
    await waitFor(() => expect(screen.queryByText('Draft candidate task')).toBeNull());
    expect(screen.getByText('0 active')).toBeTruthy();
    expect(screen.getByRole('button', { name: /Saved drafts · View/i })).toBeTruthy();
  });

  it('never exposes CRM edit when current EOS source permission is absent', async () => {
    const item = {
      ...payload.items[0], source: 'CRM', source_key: 'CRM:crm-denied',
      work_item_id: 'crm-denied', title: 'Read-only CRM task',
    };
    const projection = {
      ...payload, items: [item], sources_included: ['CRM'],
      summary: { active_count: 1, overdue_count: 1, source_counts: { CRM: 1 } },
    };
    const source = {
      schema: 'WILSY-OWNER-COMMERCIAL-WORK-ITEM/V1',
      tenant_id: 'tenant-a', work_item_id: 'crm-denied',
      title: item.title, description: item.description, status: 'OPEN',
      priority: item.priority, kind: 'TASK', owner_principal_id: 'principal-a',
      created_at: '2026-11-01T10:00:00Z',
      updated_at: '2026-11-06T10:00:00Z',
      due_at: item.due_at, source_type: null, source_id: null,
      completed_at: null, completion_note: null,
    };
    api.get.mockImplementation(async (path) => {
      if (path === '/my-work') return { data: projection };
      if (path === '/crm/owner-workspace/work-items/crm-denied') return { data: source };
      throw new Error('UNEXPECTED_SOURCE_READ');
    });
    render(
      <AuthContext.Provider value={{ ...testAuth, sessionGeneration: 4, user: {
        id: 'principal-a', tenantId: 'tenant-a',
      } }}>
        <MemoryRouter><MyWorkWorkspace /></MemoryRouter>
      </AuthContext.Provider>,
    );
    await openRow('Read-only CRM task');
    expect(await screen.findByText(/Current task source independently verified by EOS/)).toBeTruthy();
    await waitFor(() => expect(readAttentionSourceActions).toHaveBeenCalled());
    expect(screen.queryByRole('button', { name: 'Authorized CRM source actions & history' })).toBeNull();
    expect(screen.queryByRole('combobox', { name: 'CRM work status' })).toBeNull();
    expect(screen.queryByRole('button', { name: 'Edit CRM task' })).toBeNull();
    expect(api.patch).not.toHaveBeenCalled();
  });

  it('rejects CRM source detail from another tenant without showing it as verified', async () => {
    const crmItem = {
      ...payload.items[0], source: 'CRM', source_key: 'CRM:crm-2',
      work_item_id: 'crm-2', title: 'Review tenant CRM work', status: 'OPEN',
    };
    const crmProjection = {
      ...payload, items: [crmItem], sources_included: ['CRM'],
      summary: { active_count: 1, overdue_count: 1, source_counts: { CRM: 1 } },
    };
    api.get.mockImplementation(async (path) => {
      if (path === '/my-work') return { data: crmProjection };
      if (path === '/crm/owner-workspace/work-items/crm-2') return { data: {
        schema: 'WILSY-OWNER-COMMERCIAL-WORK-ITEM/V1',
        tenant_id: 'foreign-tenant', work_item_id: 'crm-2',
        title: crmItem.title, description: '', status: 'OPEN',
        owner_principal_id: 'foreign-principal',
        created_at: '2026-11-01T10:00:00Z',
        updated_at: '2026-11-06T10:00:00Z',
        completed_at: null, completion_note: null,
      } };
      throw new Error('UNEXPECTED_SOURCE_ROUTE');
    });
    render(
      <AuthContext.Provider value={{ ...testAuth, sessionGeneration: 4, user: {
        id: 'principal-a', tenantId: 'tenant-a',
      } }}>
        <MemoryRouter><MyWorkWorkspace /></MemoryRouter>
      </AuthContext.Provider>,
    );
    await openRow('Review tenant CRM work');
    expect(await screen.findByRole('alert')).toHaveTextContent('CRM_DETAIL_SOURCE_OR_SCOPE_MISMATCH');
    expect(screen.queryByText('Persisted source record verified for this tenant')).toBeNull();
    expect(screen.queryByText('foreign-principal')).toBeNull();
  });

  it('renders ten authorized tasks as rows and offers only admitted sources with counts', async () => {
    const many = Array.from({ length: 10 }, (_, index) => ({
      ...payload.items[1], source: 'LEGAL', work_item_id: `legal-${index}`,
      source_key: `LEGAL:legal-${index}`, title: `Verified task ${index}`,
    }));
    api.get.mockResolvedValueOnce({ data: {
      ...payload, items: many,
      summary: { active_count: 10, overdue_count: 0, source_counts: { LEGAL: 10 } },
      sources_included: ['LEGAL'],
    } });
    renderWorkspace();
    expect(await screen.findAllByRole('listitem')).toHaveLength(10);
    const sourceFilter = screen.getByRole('combobox', { name: 'Filter by work source' });
    expect(sourceFilter).toHaveValue('ALL');
    expect(screen.getByRole('option', { name: 'Legal (10)' })).toBeTruthy();
    expect(screen.queryByRole('button', { name: /CRM/ })).toBeNull();
    expect(screen.queryByRole('button', { name: /HR & Hiring/ })).toBeNull();
  });

  it('filters source-verified work purpose and keeps unclassified visible', async () => {
    api.get.mockResolvedValueOnce({ data: {
      ...payload,
      items: [
        { ...payload.items[0], audience: 'OPERATING',
          audience_evidence_ref: 'synthetic-operations-source-audit-3',
          audience_source_revision: 3, critical_gate: false },
        { ...payload.items[1], audience: 'UNCLASSIFIED',
          audience_evidence_ref: null,
          audience_source_revision: null, critical_gate: false },
      ],
    } });
    renderWorkspace();
    await screen.findAllByText('Prepare daily operations report');
    const purpose = screen.getByRole('combobox', { name: 'Filter by verified work purpose' });
    expect(purpose).toHaveValue('ALL');
    expect(screen.getByRole('option', { name: 'Operating (1)' })).toBeTruthy();
    expect(screen.getByRole('option', { name: 'Needs classification (1)' })).toBeTruthy();
    fireEvent.change(purpose, { target: { value: 'OPERATING' } });
    expect(screen.getAllByText('Prepare daily operations report')[0]).toBeTruthy();
    expect(screen.queryAllByText('Review matter evidence')[0] || null).toBeNull();
    fireEvent.change(purpose, { target: { value: 'UNCLASSIFIED' } });
    expect(screen.getAllByText('Review matter evidence')[0]).toBeTruthy();
    expect(screen.queryAllByText('Prepare daily operations report')[0] || null).toBeNull();
    fireEvent.change(purpose, { target: { value: 'ALL' } });
    expect(screen.getAllByRole('listitem')).toHaveLength(2);
    expect(api.post).not.toHaveBeenCalled();
  });

  it('filters admitted source rows and search results from the validated projection', async () => {
    renderWorkspace();
    await screen.findAllByText('Prepare daily operations report');
    const sourceFilter = screen.getByRole('combobox', { name: 'Filter by work source' });
    fireEvent.change(sourceFilter, { target: { value: 'LEGAL' } });
    expect(screen.queryAllByText('Prepare daily operations report')[0] || null).toBeNull();
    expect(screen.getAllByText('Review matter evidence')[0]).toBeTruthy();
    fireEvent.change(sourceFilter, { target: { value: 'ALL' } });
    fireEvent.change(screen.getByRole('searchbox', { name: 'Search authorized work' }), {
      target: { value: 'verified operating' },
    });
    expect(screen.getAllByText('Prepare daily operations report')[0]).toBeTruthy();
    expect(screen.queryAllByText('Review matter evidence')[0] || null).toBeNull();
  });

  it('sorts overdue first, then the chosen due/priority order with stable row identity', async () => {
    const rows = [
      { ...payload.items[1], source: 'CRM', work_item_id: 'z', source_key: 'CRM:z', title: 'No deadline' },
      { ...payload.items[1], source: 'CRM', work_item_id: 'b', source_key: 'CRM:b', title: 'Later normal', priority: 'NORMAL', due_at: '2026-11-08T10:00:00+00:00' },
      { ...payload.items[1], source: 'CRM', work_item_id: 'a', source_key: 'CRM:a', title: 'Earlier low', priority: 'LOW', due_at: '2026-11-07T10:00:00+00:00' },
      { ...payload.items[1], source: 'CRM', work_item_id: 'c', source_key: 'CRM:c', title: 'Overdue high', priority: 'HIGH', due_at: '2026-11-05T10:00:00+00:00', is_overdue: true },
    ];
    api.get.mockResolvedValueOnce({ data: {
      ...payload, items: rows,
      summary: { active_count: 4, overdue_count: 1, source_counts: { CRM: 4 } },
      sources_included: ['CRM'],
    } });
    renderWorkspace();
    await screen.findByText('Overdue high');
    const titles = () => [...document.querySelectorAll('[role="listitem"] .truncate')].map((el) => el.textContent);
    expect(titles()).toEqual(['Overdue high', 'Earlier low', 'Later normal', 'No deadline']);
    fireEvent.change(screen.getByLabelText('Sort'), { target: { value: 'priority' } });
    expect(titles()).toEqual(['Overdue high', 'Later normal', 'No deadline', 'Earlier low']);
  });

  it('replaces the queue with a source-backed full-canvas operating view and restores queue focus on close', async () => {
    renderWorkspace();
    const row = await openRow('Prepare daily operations report');
    expect(screen.getByRole('region', { name: 'Task execution: Prepare daily operations report' })).toBeTruthy();
    expect(screen.getByText('Review the verified operating figures.')).toBeTruthy();
    const operating = screen.getByRole('region', { name: 'Task execution: Prepare daily operations report' });
    expect(operating.getAttribute('aria-modal')).toBeNull();
    expect(operating.closest('[data-workspace-mode="SOURCE_TASK"]')).toBeTruthy();
    expect(operating.closest('.fixed.inset-0')).toBeNull();
    expect(screen.getByLabelText('Completion note')).toBeTruthy();
    expect(row.isConnected).toBe(true);
    fireEvent.click(screen.getByRole('button', { name: 'Back to work' }));
    await waitFor(() => expect(document.activeElement).toBe(row));
    expect(screen.queryByRole('region', { name: 'Task execution: Prepare daily operations report' })).toBeNull();
  });

  it('protects a dirty completion note when Escape requests close', async () => {
    renderWorkspace();
    await openRow('Prepare daily operations report');
    const note = screen.getByLabelText('Completion note');
    fireEvent.change(note, { target: { value: 'Draft note retained until explicit discard.' } });
    fireEvent.keyDown(document, { key: 'Escape' });
    expect(screen.getByText('Discard the unsent completion note or evidence?')).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: 'Keep editing' }));
    expect(screen.getByLabelText('Completion note').value).toBe('Draft note retained until explicit discard.');
    fireEvent.keyDown(document, { key: 'Escape' });
    fireEvent.click(screen.getByRole('button', { name: 'Discard and close' }));
    await waitFor(() => expect(screen.queryByRole('region', { name: 'Task execution: Prepare daily operations report' })).toBeNull());
  });

  it('paginates the verified queue at 10 or 15 rows and preserves the active filters', async () => {
    const rows = Array.from({ length: 17 }, (_, index) => ({
      ...payload.items[1],
      work_item_id: 'legal-page-' + String(index + 1).padStart(2, '0'),
      source_key: 'LEGAL:legal-page-' + String(index + 1).padStart(2, '0'),
      title: 'Pagination work ' + String(index + 1).padStart(2, '0'),
    }));
    api.get.mockResolvedValueOnce({ data: {
      ...payload,
      items: rows,
      summary: { active_count: 17, overdue_count: 0, source_counts: { LEGAL: 17 } },
      sources_included: ['LEGAL'],
    } });
    renderWorkspace();
    const queueRegion = await screen.findByRole('region', { name: 'Authorized work queue' });
    const queue = await within(queueRegion).findByRole('list', { name: 'Authorized work items' });
    expect(within(queue).getAllByText('Pagination work 01')).toHaveLength(1);
    fireEvent.click(screen.getByText('Filters'));
    fireEvent.change(screen.getByLabelText('Filter by work source'), { target: { value: 'LEGAL' } });
    expect(screen.getByText('1–10 of 17 · 17 total')).toBeTruthy();
    expect(screen.getByText('Pagination work 10')).toBeTruthy();
    expect(screen.queryByText('Pagination work 11')).toBeNull();

    fireEvent.click(screen.getByRole('button', { name: 'Next' }));
    expect(screen.getByText('11–17 of 17 · 17 total')).toBeTruthy();
    expect(screen.getByText('Pagination work 11')).toBeTruthy();
    expect(screen.queryByText('Pagination work 10')).toBeNull();

    fireEvent.change(screen.getByLabelText('Items per page'), { target: { value: '15' } });
    expect(screen.getByText('1–15 of 17 · 17 total')).toBeTruthy();
    expect(screen.getByText('Pagination work 15')).toBeTruthy();
    expect(screen.queryByText('Pagination work 16')).toBeNull();

    fireEvent.click(screen.getByRole('button', { name: 'Next' }));
    expect(screen.getByText('16–17 of 17 · 17 total')).toBeTruthy();
    fireEvent.change(screen.getByLabelText('Items per page'), { target: { value: '10' } });
    expect(screen.getByText('1–10 of 17 · 17 total')).toBeTruthy();
  });

  it('submits one source command, confirms the receipt, refreshes and reflects authoritative readback', async () => {
    api.get
      .mockResolvedValueOnce({ data: payload })
      .mockResolvedValueOnce({ data: moduleCompletionEvidence() })
      .mockResolvedValueOnce({ data: {
        ...payload,
        items: [payload.items[1]],
        summary: { active_count: 1, overdue_count: 0, source_counts: { OPERATIONS: 0, LEGAL: 1 } },
      } });
    api.post.mockResolvedValueOnce({ data: {
      work_item_id: 'ops-1', status: 'COMPLETED',
      completed_at: MODULE_COMPLETED_AT,
    } });
    renderAuthorizedWorkspace();
    await openRow('Prepare daily operations report');
    fireEvent.change(screen.getByLabelText('Completion note'), { target: { value: 'Reviewed and reconciled.' } });
    fireEvent.click(screen.getByRole('button', { name: 'Complete through Operations' }));
    await waitFor(() => expect(api.post).toHaveBeenCalledTimes(1));
    expect(api.post).toHaveBeenCalledWith(
      '/tenant-modules/operations/workspace/work-items/ops-1/complete',
      { completion_note: 'Reviewed and reconciled.' },
    );
    await waitFor(() => expect(screen.queryByRole('region', { name: /Task execution:/ })).toBeNull());
    expect(screen.queryAllByText('Prepare daily operations report')[0] || null).toBeNull();
    expect(screen.getByText(/1\s+active/i)).toBeTruthy();
    expect(api.get).toHaveBeenCalledTimes(3);
    expect(api.get).toHaveBeenCalledWith(
      '/tenant-modules/operations/workspace/work-items/ops-1/completion-evidence',
      { forceNetworkRetry: true },
    );
  });

  it('rejects missing immutable Operations completion evidence and retains draft', async () => {
    api.get.mockResolvedValueOnce({ data: payload })
      .mockResolvedValueOnce({ data: { verified: false } });
    api.post.mockResolvedValueOnce({ data: {
      work_item_id: 'ops-1', status: 'COMPLETED',
      completed_at: MODULE_COMPLETED_AT,
    } });
    renderAuthorizedWorkspace();
    await openRow('Prepare daily operations report');
    fireEvent.change(screen.getByLabelText('Completion note'), {
      target: { value: 'Retain pending audited readback.' },
    });
    fireEvent.click(screen.getByRole('button', { name: 'Complete through Operations' }));
    expect((await screen.findAllByText(/MODULE_COMPLETION_AUDIT_READBACK_UNVERIFIED/)).length)
      .toBeGreaterThan(0);
    expect(screen.getByLabelText('Completion note').value)
      .toBe('Retain pending audited readback.');
    expect(api.get).toHaveBeenCalledTimes(2);
  });

  it('keeps the work and draft visible after a source command failure', async () => {
    api.post.mockRejectedValueOnce({ response: { status: 403, data: { detail: 'WORK_ITEM_COMPLETION_DENIED' } } });
    renderWorkspace();
    await openRow('Prepare daily operations report');
    const note = screen.getByLabelText('Completion note');
    fireEvent.change(note, { target: { value: 'Retain this note after denial.' } });
    fireEvent.click(screen.getByRole('button', { name: 'Complete through Operations' }));
    expect((await screen.findAllByText(/WORK_ITEM_COMPLETION_DENIED/)).length).toBeGreaterThan(0);
    expect(screen.getByLabelText('Completion note').value).toBe('Retain this note after denial.');
    expect(screen.getAllByText('Prepare daily operations report').length).toBeGreaterThan(0);
    expect(api.post).toHaveBeenCalledTimes(1);
    expect(api.get).toHaveBeenCalledTimes(1);
  });

  it('does not close the detail when fresh EOS readback still contains the active row', async () => {
    api.get.mockImplementation(async (path) => ({
      data: path.includes('/completion-evidence')
        ? moduleCompletionEvidence('Source reports completed.')
        : payload,
    }));
    api.post.mockResolvedValueOnce({ data: {
      work_item_id: 'ops-1', status: 'COMPLETED',
      completed_at: MODULE_COMPLETED_AT,
    } });
    renderAuthorizedWorkspace();
    await openRow('Prepare daily operations report');
    fireEvent.change(screen.getByLabelText('Completion note'), { target: { value: 'Source reports completed.' } });
    fireEvent.click(screen.getByRole('button', { name: 'Complete through Operations' }));
    expect((await screen.findAllByText(/WORK_ITEM_COMPLETION_NOT_REFLECTED/)).length).toBeGreaterThan(0);
    expect(screen.getByRole('region', { name: 'Task execution: Prepare daily operations report' })).toBeTruthy();
    expect(screen.getAllByText('Prepare daily operations report').length).toBeGreaterThan(0);
  });

  it('routes Legal completion through the evidence-bound source client', async () => {
    renderWorkspace();
    await openRow('Review matter evidence');
    fireEvent.change(screen.getByLabelText('Legal completion evidence reference'), {
      target: { value: 'evidence:verified-source:legal-1' },
    });
    fireEvent.change(screen.getByLabelText('Legal completion evidence fingerprint'), {
      target: { value: 'a'.repeat(128) },
    });
    fireEvent.click(screen.getByRole('button', { name: 'Complete through Legal' }));
    await waitFor(() => expect(completeLegalWorkItem).toHaveBeenCalledWith({
      workItemId: 'legal-1',
      completionEvidenceReference: 'evidence:verified-source:legal-1',
      completionEvidenceFingerprint: 'a'.repeat(128),
    }));
    expect(api.post).not.toHaveBeenCalled();
  });

  it('routes an admitted HR approval to its exact approval record without a generic action', async () => {
    const approvalId = 'apw_' + 'a'.repeat(40);
    api.get.mockResolvedValueOnce({ data: {
      ...payload,
      items: [{
        source: 'HR', source_key: 'HR:approval:' + approvalId,
        work_item_id: 'approval:' + approvalId, approval_request_id: approvalId,
        title: 'Independently decide employment offer', status: 'PENDING_ACTION', priority: 'HIGH',
        kind: 'APPROVAL', due_at: null, is_overdue: false,
      }],
      summary: { active_count: 1, overdue_count: 0, source_counts: { HR: 1 } },
      sources_included: ['HR'],
    } });
    render(<AuthContext.Provider value={{ ...testAuth }}>
      <MemoryRouter initialEntries={['/my-work']}>
        <MyWorkWorkspace />
        <RouteProbe />
      </MemoryRouter>
    </AuthContext.Provider>);
    fireEvent.click(await screen.findByRole('button', { name: /Independently decide employment offer/ }));
    await waitFor(() => expect(screen.getByTestId('current-work-route').textContent)
      .toBe('/headquarters/organization-approvals?approval=' + approvalId));
    expect(api.post).not.toHaveBeenCalled();
  });

  it('fails closed on invalid source coverage and on an unavailable initial read', async () => {
    api.get.mockResolvedValueOnce({ data: {
      ...payload, summary: { ...payload.summary, source_counts: { OPERATIONS: 2, LEGAL: 0 } },
    } });
    renderWorkspace();
    expect(await screen.findByRole('alert')).toBeTruthy();
    expect(screen.getByText('ATTENTION_SOURCE_COVERAGE_INVALID')).toBeTruthy();
    expect(screen.queryAllByText('Prepare daily operations report')[0] || null).toBeNull();
  });

  it('keeps refresh status text visibly readable and the next-action strip compact', async () => {
    renderWorkspace();
    await screen.findByRole('heading', { name: 'My Work' });
    await screen.findByRole('region', { name: 'Next available work' });
    await screen.findByRole('button', { name: 'Refresh My Work' });
    let resolveRefresh;
    api.get.mockImplementationOnce(() => new Promise((resolve) => { resolveRefresh = resolve; }));
    fireEvent.click(screen.getByRole('button', { name: 'Refresh My Work' }));
    const status = await screen.findByRole('status');
    const message = within(status).getByText('Refreshing EOS projection; the displayed rows are the last verified snapshot.');
    expect(message).toBeTruthy();
    expect(message).toHaveAttribute('data-my-work-refresh-message');
    expect(status).toHaveAttribute('data-my-work-refresh-status');
    const nextAction = screen.getByRole('region', { name: 'Next available work' });
    expect(nextAction.querySelector('.flex-row')).toBeTruthy();
    expect(within(nextAction).getByRole('button', { name: 'Open next action' })).toBeTruthy();
    await act(async () => resolveRefresh({ data: payload }));
    await waitFor(() => expect(screen.queryByRole('status')).toBeNull());
    expect(api.get).toHaveBeenCalledTimes(2);
  });

  it('keeps filter labels, task headings and blue actions readable under inherited white-text styles', async () => {
    renderWorkspace();
    await screen.findByRole('heading', { name: 'My Work' });
    const controls = screen.getByRole('region', { name: 'My Work controls' });
    const sourceLabel = within(controls).getByText('Source').closest('label');
    expect(window.getComputedStyle(sourceLabel).color).toBe('rgb(71, 85, 105)');

    const nextAction = await screen.findByRole('region', { name: 'Next available work' });
    const actionButton = within(nextAction).getByRole('button', { name: 'Open next action' });
    expect(window.getComputedStyle(actionButton).color).toBe('rgb(255, 255, 255)');
    const rowsLabel = screen.getByText('Rows').closest('label');
    expect(window.getComputedStyle(rowsLabel).color).toBe('rgb(82, 103, 135)');

    fireEvent.click(screen.getByRole('button', {
      name: /Prepare daily operations report/,
    }));
    const taskRegion = await screen.findByRole('region', {
      name: 'Task execution: Prepare daily operations report',
    });
    const detailHeading = within(taskRegion).getByRole('heading', { name: 'Task description' });
    expect(window.getComputedStyle(detailHeading).color).toBe('rgb(15, 39, 73)');
  });

});

/*
 * ARTIFACT: MyWorkWorkspace.test.jsx
 * VERSION: v1.32.3-PAGINATION-LABEL-ID-CERT
 * AUTHORITY BOUNDARY: Deterministic client projection and source command evidence only.
 * TENANT POSTURE: Synthetic exact-tenant work projections.
 * FAIL-CLOSED POSTURE: Invalid source metadata and failed commands never invent state.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * CHANGELOG: v1.32.0-FOREGROUND-CONTRAST-REGRESSION-CERT checks browser-computed filter-label, task-detail heading and blue-action foreground colours against inherited white-text styling.
 * CHANGELOG: v1.30.0-REFRESH-STATUS-COMPACT-NEXT-ACTION-CERT proves refresh message text is independently visible during a pending refresh and Next up uses a compact horizontal layout.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
