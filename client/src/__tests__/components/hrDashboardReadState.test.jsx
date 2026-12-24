/**
 * TITLE: WILSY OS HR Dashboard Read-State Runtime Regressions
 * VERSION: v1.22.11-P0-FORMATTED-DECISION-NOTES-ACCESSIBLE-NAME
 * AUTHORITY: Wilsy OS Core Governance
 * EPITOME: Exercises mounted HR dashboard behavior when EOS invalidates a session,
 *          an exact tenant scope changes during an outstanding read, or a command
 *          acknowledgement cannot be confirmed by current source readback.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hrDashboardReadState.test.jsx
 * COLLABORATION / OWNERSHIP: Runtime regression coverage for HrDashboard.jsx and its authenticated source adapters.
 * CERTIFICATION / UPDATE DATE: 2026-12-09
 * CHANGELOG: v1.22.11-P0-FORMATTED-DECISION-NOTES-ACCESSIBLE-NAME targets the editor's actual accessible textarea label after the Markdown formatting toolbar was introduced; custody and EOS command assertions remain unchanged.
 * CHANGELOG: v1.22.10-P0-SCREENING-DECISION-ACCESSIBLE-NAME locates the required decision textbox by its full accessible label including step guidance; preserves independent custody and command assertions.
 * HISTORICAL CHANGELOG: v1.22.8-P0-CUSTODY-FILENAME-NORMALIZATION-CERT verifies the canonical sanitized evidence upload filename while preserving exact custody readback and objective screening decision prerequisites.
 * HISTORICAL CHANGELOG: v1.22.7-P0-SCREENING-DUAL-PREREQUISITE-CERT requires both independently verified custody and nonblank objective decision notes before screening transition may be enabled; prior note-absent stage remains disabled.
 * HISTORICAL CHANGELOG: v1.22.6-P0-SCREENING-CUSTODY-LABEL-CERT verifies actual applicant-filter empty/clear controls and protected screening 'Document verified' state without inventing EOS custody or changing candidate advancement policy.
 * HISTORICAL CHANGELOG: v1.22.5-P0-ROLE-GATED-SCREENING-UX-CERT exercises the current role-gated screening form: explicit stage choice, stage-specific evidence, objective decision notes, custody upload/readback and EOS transition; no obsolete generic command labels.
 * HISTORICAL CHANGELOG: v1.22.4-P0-ASYNCHRONOUS-CUSTODY-ADMISSION-CERT waits for independently loaded applicant KMS configuration before interacting with protected PII form fields, and keeps backend requisition IDs non-visible in a task-first application queue.
 * HISTORICAL CHANGELOG: v1.22.3-P0-CANDIDATE-ARTICLE-IDENTITY-CERT asserts current accessible source-bound application article identities instead of obsolete visible private ID labels; stage filtering, source custody and readback tests remain intact.
 * HISTORICAL CHANGELOG: v1.22.2-HR20-APPLICANT-READINESS-TEST-CONTRACT adds explicit synthetic readiness-source preflight to mounted candidate intake; no KMS verification, admission or success is fabricated.
 * HISTORICAL CHANGELOG: v1.22.1-HR18-AXIOS-RESPONSE-SHAPE-CERT wraps the source mock in Axios {data} so the mounted direct Offers reader receives the same shape as the real authenticated transport.\n * HISTORICAL CHANGELOG: v1.22.0-HR18-AUTHENTICATED-OFFERS-API-GET proves the mounted Offers workbench dispatches a real authenticated API GET with tenant header and bounded filters instead of only calling a mocked service stub; source failure, absence of fabricated drafts and all independent gates remain guarded.\n * HISTORICAL CHANGELOG: v1.21.0-HR18-RETRY-SCHEDULES-OFFERS-GET certifies the actual Retry sources click schedules Offers alongside Candidates and Headcount, and never enables or submits offer creation during an outage.\n * HISTORICAL CHANGELOG: v1.20.1-HR18-MULTISOURCE-UNAVAILABLE-READBACK accepts source-aware multi-failure labels such as Offers and approved positions, while requiring an accessible red alert, user-facing recovery text and no internal EOS error codes.\n * HISTORICAL CHANGELOG: v1.20.0-HR18-SEMANTIC-FAILURE-STATE-CERT certifies source-unavailable red alert, readable recovery wording and no raw EOS error code; creation remains disabled and existing dialog identity checks remain.\n * HISTORICAL CHANGELOG: v1.19.3-HR18-DIALOG-SCOPED-HEADING-CERT validates the guided form heading within the actual EOS hiring command dialog while preserving the separate page-level offer creation heading.\n * HISTORICAL CHANGELOG: v1.19.2-HR18-EXPLICIT-SOURCE-RETRY-CERT retains a scope-preserving user-initiated offers read retry contract while certifying real picker state.\n * HISTORICAL CHANGELOG: v1.19.1-HR18-OFFER-HEADING-DIALOG-CERT verifies the existing independently labeled Python EOS command dialog and the new Prepare employment offer heading, without weakening command authorization.\n * HISTORICAL CHANGELOG: v1.19.0-HR18-TASK-FIRST-CANDIDATE-PICKER-CERT certifies visible fail-closed offer creation, selection from EOS-verified candidate/approved requisition, and no unsolicited draft mutation.\n * HISTORICAL CHANGELOG: v1.18.2-HR18-OFFER-ROW-PRESENTATION-ASSERTION asserts the full displayed offer-reference label while retaining exact EOS identity verification and compensation non-disclosure.
 * CHANGELOG: v1.18.1-HR16-STABLE-SOURCE-ROW-READBACK certifies mounted protected-profile creation followed by server-issued candidate intake and exact-source fingerprint readback, preserving stable distinct idempotency keys and rejection of legacy write transport.
 * CHANGELOG: v1.18.1-HR16-STABLE-SOURCE-ROW-READBACK mounts the current canonical HR dashboard under MemoryRouter, retaining real navigation hooks and all race, 401, source-readback, and PII-denial regression assertions.
 * CHANGELOG: v1.18.1-HR16-STABLE-SOURCE-ROW-READBACK certifies application-prefixed immutable candidate IDs, the role-first Hiring display and source-bound task-first protected intake labels without introducing manual identities, source mutation, or bypasses.
 * CHANGELOG: v1.18.1-HR16-STABLE-SOURCE-ROW-READBACK preserves the accessibility name of the candidate-create dialog and verifies Screening through the exact application row following EOS mutation/readback, not the retired tabular sentence.
 * CHANGELOG: v1.18.1-HR16-STABLE-SOURCE-ROW-READBACK waits for the current mounted application row and Screening stage together, avoiding stale DOM nodes across the authoritative EOS post-command refresh.
 * CHANGELOG: v1.14.2-HR06-EXPLICIT-STAGE-ROW-LABEL asserts the new human-labeled stage and exact requisition in the evidence-backed candidate transition without weakening revised-state readback.
 * CHANGELOG: v1.14.1-HR06-EARLY-REQUISITION-ADMISSION-FIXTURE installs the synthetic approved-role source before the first Hiring read in fingerprint-denial regression, so the real source-authorization gate is exercised instead of timing out on a disabled button.
 * CHANGELOG: v1.14.0-HR06-HIRING-STAGE-PROJECTION-CERT certifies current-page candidate stage filtering and search with verified-empty-versus-filtered-empty semantics, while preserving protected profile concealment, exact EOS source ID and unmutated state.
 * CHANGELOG: v1.13.0-HR06-ORGANIZATION-SEARCH-AND-DECISION-UX certifies the mounted source-verified Organization filter/search, page-local lifecycle counts, zero-with-filter distinction, clear filters and absence of writes until a governed command is issued.
 * CHANGELOG: v1.12.1-HR06-EXPLICIT-HIRING-RECEIPTS distinguishes primary Hiring lane actions from the actual modal submit, verifies no approved role means no add-candidate permission, and retains exact verified create/idempotent readback while unsupported free-floating offer create is absent.
 * CHANGELOG: v1.12.0-HR06-HIRING-ROLE-PICKER-SOURCE-CERT preserves candidate create, exact readback and idempotent retry while exercising a verified approved-requisition picker instead of free-typed IDs and a generic EOS action button.
 * CHANGELOG: v1.11.0-HR05-DEPARTMENT-AND-ROLE-PRODUCT-CERT also certifies selection of an EOS Legal Operations role reference in the mounted Position form without granting a subscription or staff role.
 * CHANGELOG: v1.10.0-HR05-DEPARTMENT-PRODUCT-SELECTOR-CERT verifies the mounted department draft browses executive, sector and all eight EOS product reference families, prefills CEO office and legal department fields, and emits no unapproved command.
 * CHANGELOG: v1.9.0-HR04-POSITION-DRAFT-MOUNTED-CERT mounts the real HR Organization position form, searches CFO/architecture reference titles, verifies prefilled name/code and approved department while preserving independent EOS creation authority.
 * CHANGELOG: v1.8.2-HIRING-EMPTY-CONTRACT-RECONCILIATION uses current People navigation and canonical workforce provenance; preserves source-readback, custody, 401 and cross-tenant race assertions.
 * CHANGELOG:
 *   v1.14.2-HR06-EXPLICIT-STAGE-ROW-LABEL asserts the real verified-empty Hiring heading instead of deleted prototype copy; preserves all candidate command idempotency, evidence, tenant, session, and source readback journeys.
 *   v1.14.2-HR06-EXPLICIT-STAGE-ROW-LABEL checks the canonical Workforce employee button after the tab's table-to-directory migration; existing candidate command, session invalidation, tenant swap and EOS readback checks are preserved.
 *   v1.7.0-EOS-CANDIDATE-EVIDENCE-LOOP — Certifies streamed candidate evidence custody, exact binary digest/size readback, stage-command gating, and stale-scope evidence response rejection.
 *   v1.6.0-EOS-HIRING-COMMAND-LOOP — Certifies source-owned candidate command acknowledgement, exact tenant readback, stable idempotent retry, and no legacy write path.
 *   v1.5.0-CANONICAL-HIRING-READS — Exercises the Python EOS candidate and offer projections, asserts opaque identity display, and prevents local legacy mutations.
 *   v1.4.0-ACT-DRIVEN-COMPONENT-REGRESSIONS — Wraps synchronous UI actions in Testing Library act-aware events so modal and async command state changes are observed deterministically.
 *   v1.3.0-EOS-WORKFORCE-PROJECTION — Uses the exact EOS workforce response fields so the race and invalidation assertions inspect rows as the live client receives them.
 *   v1.2.0-SHARED-CHROME-READBACK-CONTRACT — Models the shared Chrome callback keys and schedules the source readback outage before the command response resolves.
 *   v1.1.0-HR-SESSION-SCOPE-AND-READBACK — Adds readback-failure feedback coverage alongside the session invalidation and tenant-scope race regressions.
 *   v1.0.0-HR-SESSION-AND-SCOPE-RACES — Adds deterministic mounted-component coverage for session-wide 401 invalidation and late cross-tenant response rejection.
 * COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
 * SECURITY / PRIVACY POSTURE: Uses synthetic identifiers and in-memory responses only; no credentials, network requests, or persisted records.
 * TENANT BOUNDARY: Each render uses an exact synthetic authenticated tenant; old-scope responses must not cross into the new tenant view.
 * AUTHORITY BOUNDARY: Tests client presentation and request sequencing only; Python EOS remains the authorization and HR business-truth authority.
 * FINANCIAL AUTHORITY BOUNDARY: No compensation execution or settlement authority is created or tested.
 */

import React from 'react';
import { sha3_512 } from 'js-sha3';
import { act, cleanup, fireEvent, render as libraryRender, screen, waitFor, within } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';

// The authenticated HR workspace uses canonical React Router navigation.
// Keep every mounted/rerendered regression under the same Router without
// mocking useNavigate or bypassing the real source, 401, or tenant checks.
const render=(element,options={})=>libraryRender(element,{wrapper:MemoryRouter,...options});
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

const mockState = vi.hoisted(() => ({
  auth: null,
  tenant: null,
  apiGet: vi.fn(),
  candidateRead: vi.fn(),
  offerSend: vi.fn(),
  offerDecision: vi.fn(),
  offerSubmit: vi.fn(),
  offerCreate: vi.fn(),
  candidateTransition: vi.fn(),
  candidateCreate: vi.fn(),
  applicantProfileCreate: vi.fn(),
  applicantReadiness: vi.fn(),
  candidateEvidenceUpload: vi.fn(),
  candidateEvidenceReadback: vi.fn(),
  offerRead: vi.fn(),
  legacyCandidateRead: vi.fn(),
  legacyCandidateCreate: vi.fn(),
  legacyCandidateDelete: vi.fn(),
  jobOpeningRead: vi.fn(),
  jobOpeningCreate: vi.fn(),
}));

vi.mock('../../contexts/authContext', () => ({
  useAuth: () => mockState.auth,
}));

vi.mock('../../contexts/tenantContext', () => ({
  useTenants: () => mockState.tenant,
}));

vi.mock('../../services/api', () => ({
  default: { get: mockState.apiGet },
}));

vi.mock('../../services/hrService', () => {
  const emptyPage = () => Promise.resolve({
    items: [], total: 0, limit: 12, offset: 0, hasMore: false,
  });
  return {
    getRecruitmentCandidates: mockState.legacyCandidateRead,
    getHiringCandidates: mockState.candidateRead,
    getHiringOffers: mockState.offerRead,
    retryHiringOffersSource: vi.fn(),
    createHiringCandidate: mockState.legacyCandidateCreate,
    createHiringApplicantProfile: mockState.applicantProfileCreate,
    getHiringApplicantProfileReadiness: mockState.applicantReadiness,
    intakeHiringCandidate: mockState.candidateCreate,
    uploadHiringCandidateEvidence: mockState.candidateEvidenceUpload,
    readHiringCandidateEvidence: mockState.candidateEvidenceReadback,
    transitionHiringCandidate: mockState.candidateTransition,
    createHiringOffer: mockState.offerCreate,
    submitHiringOffer: mockState.offerSubmit,
    decideHiringOffer: mockState.offerDecision,
    sendHiringOffer: mockState.offerSend,
    getJobOpenings: mockState.jobOpeningRead,
    getPayrollSummary: emptyPage,
    getBenefits: emptyPage,
    getPerformanceReviews: emptyPage,
    getTimeOffRequests: emptyPage,
    createCandidate: mockState.legacyCandidateCreate,
    updateCandidateStage: vi.fn(),
    deleteCandidate: mockState.legacyCandidateDelete,
    createJobOpening: mockState.jobOpeningCreate,
    updateJobOpening: vi.fn(),
    deleteJobOpening: vi.fn(),
    syncPayroll: vi.fn(),
    createBenefit: vi.fn(),
    updateBenefit: vi.fn(),
    deleteBenefit: vi.fn(),
    createPerformanceReview: vi.fn(),
    updatePerformanceReview: vi.fn(),
    deletePerformanceReview: vi.fn(),
    createTimeOffRequest: vi.fn(),
    updateTimeOffRequest: vi.fn(),
    approveTimeOff: vi.fn(),
    denyTimeOff: vi.fn(),
    deleteTimeOffRequest: vi.fn(),
  };
});

vi.mock('../../hooks/useTelemetryFeed', () => ({
  useTelemetryFeed: () => ({ events: [], isSyncing: false, error: null }),
}));

vi.mock('../../components/os/WilsyOSDashboardChrome', async () => {
  const { createElement } = await import('react');
  return {
    default: ({ children, actions, leftRail }) => createElement(
      'div',
      { 'data-testid': 'hr-dashboard-test-shell' },
      createElement('header', null,
        createElement('button', {
          type: 'button',
          onClick: actions?.onLiveSync,
          disabled: Boolean(actions?.isRefreshing),
        }, actions?.liveSyncLabel || 'LIVE SYNC'),
        createElement('button', {
          type: 'button',
          'aria-label': 'Open primary HR command',
          title: actions?.primaryLabel || 'Open HR command',
          onClick: actions?.onPrimaryAction,
          disabled: Boolean(actions?.primaryDisabled),
        }, actions?.primaryLabel || 'Open HR command'),
        leftRail,
      ),
      children,
    ),
  };
});

vi.mock('../../components/shared/WilsyProfilePanel', () => ({
  default: () => null,
  hydrateWilsyProfileRuntime: () => ({
    mode: { selectedMode: 'day', resolvedMode: 'day' },
    theme: { id: 'test', color: '#123456' },
  }),
}));

vi.mock('../../components/account/WilsyAccountCommandCenter', () => ({
  default: () => null,
}));

import HrDashboard from '../../components/hr/HrDashboard.jsx';

const validPage = (name) => ({
  data: {
    source: 'AUTHORISED_HR_EMPLOYEE_REGISTRY',
    items: [{
      employeeId: name,
      displayName: name,
      preferredName: name,
      workEmail: `${name.toLowerCase().replaceAll(' ', '.')}@example.invalid`,
      jobTitle: 'Engineer',
      department: 'Engineering',
      employmentStatus: 'ACTIVE',
    }],
    total: 1,
    limit: 12,
    offset: 0,
    hasMore: false,
  },
});

const emptyPage = { items: [], total: 0, limit: 12, offset: 0, hasMore: false };
const emptySnapshot = {
  data: { summary: {}, sourceStatus: 'SOURCE_VERIFIED', timestamp: '2026-11-12T00:00:00Z' },
};

const deferred = () => {
  let resolve;
  let reject;
  const promise = new Promise((resolvePromise, rejectPromise) => {
    resolve = resolvePromise;
    reject = rejectPromise;
  });
  return { promise, resolve, reject };
};

const setAuthenticatedScope = (tenantId, principalId, sessionGeneration = 1) => {
  mockState.auth = {
    isAuthenticated: true,
    tenantId,
    sessionGeneration,
    user: { id: principalId, email: `${principalId}@example.invalid`, role: 'tenant_hr_manager' },
    logout: vi.fn(),
  };
  mockState.tenant = {
    activeTenant: { tenantId, name: `Synthetic ${tenantId}` },
    authorityMismatch: false,
  };
};

const openLane = async (name) => {
  const nav = await screen.findByRole('navigation', { name: 'People operating functions' });
  fireEvent.click(within(nav).getByRole('button', { name, exact: true }));
};

const admitApprovedRequisition = requisitionId => {
  const previous=mockState.apiGet.getMockImplementation();
  mockState.apiGet.mockImplementation((path,...args)=>{
    if(path==='/hr/headcount-requisitions/overview')return Promise.resolve({data:{
      schema:'WILSY-HEADCOUNT-OVERVIEW/V1',source:'EOS_HEADCOUNT_REQUISITIONS',
      tenant_id:'TENANT-HR-A',
      items:[{requisition_id:requisitionId,position_title:'Synthetic Hiring Position',
        department_id:'DEP-TEST',work_location:'On site',headcount:1,
        revision:3,status:'APPROVED'}],
      total:1,limit:12,offset:0,hasMore:false,
    }});
    return previous(path,...args);
  });
};

const fillProtectedApplicant = async (candidate) => {
  // The user enters PII; EOS issues both identity references.
  fireEvent.change(await screen.findByRole('combobox',{name:/Hiring for/}), {
    target: { value: candidate.requisition_id },
  });
  fireEvent.change(screen.getByLabelText(/How did this person apply/), {
    target: { value: candidate.source },
  });
  fireEvent.change(screen.getByLabelText(/Given name/), {
    target: { value: 'Example' },
  });
  fireEvent.change(screen.getByLabelText(/Family name/), {
    target: { value: 'Applicant' },
  });
  fireEvent.change(screen.getByLabelText(/Email address/), {
    target: { value: 'example.applicant@example.invalid' },
  });
  expect(screen.queryByLabelText(/Candidate record ID/)).not.toBeInTheDocument();
  expect(screen.queryByLabelText(/Protected profile reference/)).not.toBeInTheDocument();
};

const renderDashboard = async () => {
  const view = render(<HrDashboard />);
  await openLane('Workforce');
  return view;
};

afterEach(() => {
  cleanup();
});

beforeEach(() => {
  window.history.replaceState(null, '', '/');
  setAuthenticatedScope('TENANT-HR-A', 'PRINCIPAL-HR-A');
  mockState.apiGet.mockReset();
  mockState.candidateRead.mockReset().mockResolvedValue(emptyPage);
  mockState.offerRead.mockReset().mockResolvedValue(emptyPage);
  mockState.candidateCreate.mockReset();
  mockState.applicantReadiness.mockReset().mockResolvedValue({state:'CONFIGURED_UNVERIFIED'});
  mockState.applicantProfileCreate.mockReset().mockResolvedValue({
    profile_reference: 'applicant-profile://' + 'a'.repeat(32), custody_state: 'ENCRYPTED',
  });
  mockState.candidateEvidenceUpload.mockReset();
  mockState.candidateEvidenceReadback.mockReset();
  mockState.candidateTransition.mockReset();
  mockState.offerCreate.mockReset();
  mockState.offerSubmit.mockReset();
  mockState.offerDecision.mockReset();
  mockState.offerSend.mockReset();
  mockState.legacyCandidateRead.mockReset();
  mockState.legacyCandidateCreate.mockReset();
  mockState.legacyCandidateDelete.mockReset();
  mockState.jobOpeningRead.mockReset().mockResolvedValue(emptyPage);
  mockState.jobOpeningCreate.mockReset().mockResolvedValue({ id: 'synthetic-opening-1' });
  mockState.apiGet.mockImplementation((path, config = {}) => {
    if (path === '/hr/hiring/offers') return mockState.offerRead(config.params?.tenantId, config.params)
      .then(page => ({data:page}));
    if (path === '/hr/workforce/overview') return Promise.resolve({ data: {
      schema: 'WILSY-PEOPLE-WORKFORCE-OVERVIEW/V1', source: 'AUTHORISED_HR_EMPLOYEE_REGISTRY',
      tenant_id: mockState.auth.tenantId, metrics: { active_employees: 1, departments: 1 },
      generated_at: '2026-11-27T00:00:00Z',
    } });
    if (path === '/hr/workforce') return Promise.resolve(validPage('Tenant A Verified Employee'));
    return Promise.reject(Object.assign(new Error('synthetic unavailable source'), { response: { status: 404 } }));
  });
});

describe('mounted HR dashboard read-state boundaries', () => {
  it('filters the real authorized Organization register by position, department, and query without mutating EOS',async()=>{
    window.history.replaceState(null,'','/people/workforce/organization');
    mockState.apiGet.mockImplementation(path=>{
      if(path==='/hr/workforce/structure')return Promise.resolve({data:{
        schema:'WILSY-HR-ORGANIZATION-REGISTRY/V1',source:'EOS_HR_ORGANIZATION_REGISTRY',
        tenant_id:'TENANT-HR-A',count:3,items:[
          {kind:'DEPARTMENT',record_id:'DEP-EXECUTIVE',name:'Executive Leadership',status:'APPROVED',revision:3},
          {kind:'DEPARTMENT',record_id:'DEP-OPERATIONS',name:'Infrastructure & Operations',status:'APPROVED',revision:3},
          {kind:'POSITION',record_id:'POS-CEO',name:'Chief Executive Officer',status:'SUBMITTED',revision:2,
            department_id:'DEP-EXECUTIVE',capacity:1},
        ],
      }});
      if(path==='/hr/workforce/overview')return Promise.resolve({data:{
        schema:'WILSY-PEOPLE-WORKFORCE-OVERVIEW/V1',
        source:'AUTHORISED_HR_EMPLOYEE_REGISTRY',tenant_id:'TENANT-HR-A',
        metrics:{active_employees:1,departments:2},generated_at:'2026-11-29T00:00:00Z',
      }});
      if(path==='/hr/workforce')return Promise.resolve(validPage('HR Certificate Employee'));
      return Promise.reject({response:{status:404}});
    });
    render(<HrDashboard/>);
    expect(await screen.findByText('Executive Leadership')).toBeInTheDocument();
    expect(screen.getByText(/2 departments · 1 positions · 1 submitted for decision/)).toBeInTheDocument();
    const search=screen.getByRole('searchbox',{name:'Find organization records'});
    const filter=screen.getByRole('combobox',{name:'Organization record filter'});
    fireEvent.change(filter,{target:{value:'POSITION'}});
    expect(screen.getByText('Chief Executive Officer')).toBeInTheDocument();
    expect(screen.queryByText('Executive Leadership')).not.toBeInTheDocument();
    fireEvent.change(filter,{target:{value:'ALL'}});
    fireEvent.change(search,{target:{value:'nonexistent-title'}});
    expect(screen.getByRole('status')).toHaveTextContent('No verified organization records match these filters');
    fireEvent.click(screen.getByRole('button',{name:'Clear filters'}));
    expect(screen.getByText('Infrastructure & Operations')).toBeInTheDocument();
    expect(mockState.apiGet).toHaveBeenCalledWith('/hr/workforce/structure',expect.anything());
    expect(mockState.candidateCreate).not.toHaveBeenCalled();
  });


  it('discovers a Founder executive office, then separately browses EOS Legal product departments without creating tenant records', async () => {
    window.history.replaceState(null, '', '/people/workforce/organization');
    mockState.apiGet.mockImplementation(path => {
      if (path === '/hr/workforce/structure') return Promise.resolve({data:{
        schema:'WILSY-HR-ORGANIZATION-REGISTRY/V1',
        source:'EOS_HR_ORGANIZATION_REGISTRY',
        tenant_id:'TENANT-HR-A',count:1,
        items:[{kind:'DEPARTMENT',status:'APPROVED',record_id:'DEP-OPS',
          name:'Infrastructure & Operations',revision:3}],
      }});
      if (path === '/hr/workforce/overview') return Promise.resolve({data:{
        schema:'WILSY-PEOPLE-WORKFORCE-OVERVIEW/V1',source:'AUTHORISED_HR_EMPLOYEE_REGISTRY',
        tenant_id:'TENANT-HR-A',metrics:{active_employees:1,departments:1},
        generated_at:'2026-11-27T00:00:00Z',
      }});
      if (path === '/hr/workforce') return Promise.resolve(validPage('HR Certificate Employee'));
      return Promise.reject(Object.assign(new Error('synthetic unavailable source'),{response:{status:404}}));
    });
    render(<HrDashboard/>);
    fireEvent.click(await screen.findByRole('button',{name:'Create department'}));
    const sector=screen.getByRole('combobox',{name:'Browse department business sectors'});
    expect(sector.value).toBe('executive');
    const departments=screen.getByRole('combobox',{name:'Select a department reference'});
    fireEvent.change(departments,{target:{value:'Office of the Chief Executive Officer'}});
    expect(screen.getByPlaceholderText('Enter your department name').value)
      .toBe('Office of the Chief Executive Officer');
    expect(document.querySelector('#wilsy-organization-record-code').value)
      .toBe('DEP-OFFICE-OF-THE-CHIEF-EXECUTIVE-OFFICER');
    const product=screen.getByRole('combobox',{name:'Browse WILSY product department references'});
    fireEvent.change(product,{target:{value:'LEGAL_OPERATIONS'}});
    const search=screen.getByRole('searchbox',{name:'Search enterprise department references'});
    fireEvent.change(search,{target:{value:'evidence'}});
    expect(screen.getByRole('combobox',{name:'Select a department reference'}))
      .toHaveTextContent('Legal Evidence Management');
    fireEvent.change(departments,{target:{value:'Legal Evidence Management'}});
    expect(screen.getByPlaceholderText('Enter your department name').value)
      .toBe('Legal Evidence Management');
    expect(document.querySelector('#wilsy-organization-record-code').value)
      .toBe('DEP-LEGAL-EVIDENCE-MANAGEMENT');
    expect(screen.getByText(/not your tenant's active subscriptions/)).toBeInTheDocument();
  });

  it('selects a searched CFO profile within the real governed position draft without creating an employee', async () => {
    window.history.replaceState(null, '', '/people/workforce/organization');
    mockState.apiGet.mockImplementation(path => {
      if (path === '/hr/workforce/structure') return Promise.resolve({data:{
        schema:'WILSY-HR-ORGANIZATION-REGISTRY/V1',
        source:'EOS_HR_ORGANIZATION_REGISTRY',
        tenant_id:'TENANT-HR-A',count:1,
        items:[{kind:'DEPARTMENT',status:'APPROVED',record_id:'DEP-EXECUTIVE',
          name:'Executive',revision:3}],
      }});
      if (path === '/hr/workforce/overview') return Promise.resolve({data:{
        schema:'WILSY-PEOPLE-WORKFORCE-OVERVIEW/V1',source:'AUTHORISED_HR_EMPLOYEE_REGISTRY',
        tenant_id:'TENANT-HR-A',metrics:{active_employees:1,departments:1},
        generated_at:'2026-11-27T00:00:00Z',
      }});
      if (path === '/hr/workforce') return Promise.resolve(validPage('HR Certificate Employee'));
      return Promise.reject(Object.assign(new Error('synthetic unavailable source'),{response:{status:404}}));
    });
    render(<HrDashboard/>);
    fireEvent.click(await screen.findByRole('button',{name:'Create position'}));
    const search=screen.getByRole('searchbox',{name:'Search job title references'});
    fireEvent.change(search,{target:{value:'cfo'}});
    const select=screen.getByRole('combobox',{name:'Select a position title reference'});
    fireEvent.change(select,{target:{value:'Chief Financial Officer'}});
    expect(screen.getByPlaceholderText('Enter the position title').value).toBe('Chief Financial Officer');
    expect(document.querySelector('#wilsy-organization-record-code').value)
      .toBe('POS-CHIEF-FINANCIAL-OFFICER');
    expect(screen.getByRole('combobox',{name:/Approved department code/})).toHaveTextContent('Executive');
    expect(screen.getByText(/Founder\/shareholder status, corporate offices/)).toBeInTheDocument();
    const product=screen.getByRole('combobox',{name:'Browse WILSY product position titles'});
    fireEvent.change(product,{target:{value:'LEGAL_OPERATIONS'}});
    fireEvent.change(search,{target:{value:'legal operations director'}});
    fireEvent.change(select,{target:{value:'Legal Operations Director'}});
    expect(screen.getByPlaceholderText('Enter the position title').value).toBe('Legal Operations Director');
    expect(document.querySelector('#wilsy-organization-record-code').value)
      .toBe('POS-LEGAL-OPERATIONS-DIRECTOR');
    expect(mockState.apiGet).toHaveBeenCalledWith('/hr/workforce/structure',expect.anything());
    // Selection only composes a proposal; no person, appointment or grant is created.
  });

  it('renders canonical candidate and offer pages without exposing profile references or legacy write controls', async () => {
    mockState.candidateRead.mockResolvedValue({
      items: [{
        tenant_id: 'TENANT-HR-A', candidate_id: 'CAN-EOS-2026-01',
        requisition_id: 'REQ-EOS-2026-01', candidate_profile_reference: 'PROFILE-PRIVATE-REF',
        source: 'CAREERS_PORTAL', stage: 'APPLIED', revision: 1, fingerprint: 'a'.repeat(128),
      }],
      total: 1, limit: 12, offset: 0, hasMore: false,
    });
    mockState.offerRead.mockResolvedValue({
      items: [{
        tenant_id: 'TENANT-HR-A', offer_id: 'OFFER-EOS-2026-01',
        candidate_id: 'CAN-EOS-2026-01', requisition_id: 'REQ-EOS-2026-01',
        status: 'DRAFT', revision: 1, fingerprint: 'b'.repeat(128), terms: { gross_compensation_minor: 123456789 },
      }],
      total: 1, limit: 12, offset: 0, hasMore: false,
    });

    await renderDashboard();
    expect(await screen.findByRole('button', { name: /Tenant A Verified Employee/ })).toBeInTheDocument();
    await openLane('Hiring');
    expect(await screen.findByRole('article',{name:'Application CAN-EOS-2026-01'})).toBeInTheDocument();
    expect(screen.queryByText(/REQ-EOS-2026-01/)).not.toBeInTheDocument();
    expect(screen.queryByText('PROFILE-PRIVATE-REF')).not.toBeInTheDocument();
    const stageFilter=screen.getByRole('combobox',{name:'Filter candidate stage'});
    fireEvent.change(stageFilter,{target:{value:'INTERVIEW'}});
    expect(screen.queryByRole('article',{name:'Application CAN-EOS-2026-01'})).not.toBeInTheDocument();
    expect(screen.getByText('No matching applications on this page')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button',{name:'Clear filters'}));
    expect(screen.getByRole('article',{name:'Application CAN-EOS-2026-01'})).toBeInTheDocument();
    expect(screen.getAllByRole('button', { name: 'Add candidate', exact: true })[0]).toBeDisabled();
    expect(screen.getByRole('button', { name: 'Begin screening' })).toBeInTheDocument();
    expect(mockState.candidateRead).toHaveBeenCalledWith('TENANT-HR-A', expect.objectContaining({ limit: 12, offset: 0 }));

    await openLane('Offers');
    expect(await screen.findByText('Offer OFFER-EOS-2026-01')).toBeInTheDocument();
    expect(screen.queryByText('123456789')).not.toBeInTheDocument();
    expect(screen.getByTestId('offer-prepare-primary')).toBeDisabled();
    expect(screen.getByTestId('offer-candidate-picker')).toBeDisabled();
    expect(mockState.apiGet).toHaveBeenCalledWith('/hr/hiring/offers',expect.objectContaining({
      headers:{'X-Tenant-ID':'TENANT-HR-A'}, disableSourceBackoff:true,
      params:expect.objectContaining({tenantId:'TENANT-HR-A',limit:12,offset:0}),
    }));
    expect(mockState.legacyCandidateRead).not.toHaveBeenCalled();
    expect(mockState.legacyCandidateCreate).not.toHaveBeenCalled();
    expect(mockState.legacyCandidateDelete).not.toHaveBeenCalled();
  });

  it('keeps offer creation visible but locked on unavailable source, never issuing a command', async () => {
    mockState.offerRead.mockRejectedValue(Object.assign(new Error('network offline'), {code:'ERR_NETWORK'}));
    await renderDashboard();
    await openLane('Offers');
    const prepare=await screen.findByTestId('offer-prepare-primary');
    const unavailable=await screen.findByTestId('offer-source-status');
    await waitFor(()=>expect(unavailable).toHaveAttribute('data-tone','unavailable'));
    expect(unavailable).toHaveAttribute('role','alert');
    expect(within(unavailable).getByText('Offer preparation unavailable')).toBeInTheDocument();
    expect(within(unavailable).getByText(/Offers.*could not be loaded/)).toBeInTheDocument();
    expect(screen.queryByText(/HR_SOURCE_UNAVAILABLE|EOS:/)).not.toBeInTheDocument();
    expect(prepare).toBeDisabled();
    expect(screen.getByTestId('offer-candidate-picker')).toBeDisabled();
    expect(screen.queryByRole('group',{name:'Offer status filters'})).not.toBeInTheDocument();
    expect(mockState.offerCreate).not.toHaveBeenCalled();
  });

  it('clicking Retry sources schedules an Offers GET as well as candidate and requisition reads', async () => {
    mockState.offerRead.mockRejectedValue(
      Object.assign(new Error('source unavailable'), {response:{status:503}})
    );
    await renderDashboard();
    await openLane('Offers');
    const retry=await screen.findByRole('button',{name:'Retry sources'});
    await waitFor(()=>expect(mockState.offerRead).toHaveBeenCalled());
    const offersBefore=mockState.apiGet.mock.calls.filter(([path])=>path==='/hr/hiring/offers').length;
    const candidatesBefore=mockState.candidateRead.mock.calls.length;
    const overviewBefore=mockState.apiGet.mock.calls.filter(([path])=>
      path==='/hr/headcount-requisitions/overview').length;
    fireEvent.click(retry);
    await waitFor(()=>{
      expect(mockState.apiGet.mock.calls.filter(([path])=>path==='/hr/hiring/offers').length).toBeGreaterThan(offersBefore);
      expect(mockState.candidateRead.mock.calls.length).toBeGreaterThan(candidatesBefore);
      expect(mockState.apiGet.mock.calls.filter(([path])=>
        path==='/hr/headcount-requisitions/overview').length).toBeGreaterThan(overviewBefore);
    });
    expect(mockState.apiGet).toHaveBeenCalledWith('/hr/hiring/offers',
      expect.objectContaining({
        headers:{'X-Tenant-ID':'TENANT-HR-A'}, disableSourceBackoff:true,
        params:expect.objectContaining({tenantId:'TENANT-HR-A',limit:12,offset:0}),
      }));
    expect(screen.getByTestId('offer-prepare-primary')).toBeDisabled();
    expect(mockState.offerCreate).not.toHaveBeenCalled();
  });

  it('shows selected candidate and approved position before opening governed offer terms', async () => {
    admitApprovedRequisition('REQ-OFFER-GUIDED');
    mockState.candidateRead.mockResolvedValue({
      items:[{tenant_id:'TENANT-HR-A',candidate_id:'CAN-OFFER-GUIDED',
        requisition_id:'REQ-OFFER-GUIDED',source:'CAREERS_PORTAL',
        stage:'SELECTED',revision:5,fingerprint:'d'.repeat(128)}],
      total:1,limit:12,offset:0,hasMore:false,
    });
    await renderDashboard();
    await openLane('Offers');
    const picker=await screen.findByTestId('offer-candidate-picker');
    await waitFor(()=>expect(picker).toBeEnabled());
    const prepare=screen.getByTestId('offer-prepare-primary');
    expect(prepare).toBeDisabled();
    expect(within(picker).getByRole('option',{name:/Synthetic Hiring Position.*CAN-OFFER-GUIDED/})).toBeInTheDocument();
    fireEvent.change(picker,{target:{value:'CAN-OFFER-GUIDED'}});
    expect(screen.getByTestId('offer-approved-position')).toHaveTextContent('Synthetic Hiring Position');
    expect(prepare).toBeEnabled();
    fireEvent.click(prepare);
    expect(await screen.findByRole('dialog', {name:'Python EOS hiring command'})).toBeInTheDocument();
    expect(within(screen.getByRole('dialog',{name:'Python EOS hiring command'})).getByRole('heading',{name:'Prepare employment offer'})).toBeInTheDocument();
    expect(mockState.offerCreate).not.toHaveBeenCalled();
  });

  it('requires matching EOS custody readback before enabling a candidate stage transition', async () => {
    admitApprovedRequisition('REQ-APPROVED-UI-1');
    const candidate = {
      tenant_id: 'TENANT-HR-A', candidate_id: 'CAN-EVIDENCE-UI-1',
      requisition_id: 'REQ-APPROVED-UI-1', stage: 'APPLIED', revision: 1,
      fingerprint: 'a'.repeat(128),
    };
    const digest = sha3_512('candidate profile bytes');
    const file = new File(['candidate profile bytes'], 'founder-candidate-profile.pdf', { type: 'application/pdf' });
    file.arrayBuffer = vi.fn().mockResolvedValue(new TextEncoder().encode('candidate profile bytes').buffer);
    const evidenceId = 'EVD-fixed-uuid';
    const evidenceVersionId = 'VER-fixed-uuid';
    const reference = `candidate-evidence://${evidenceId}/${evidenceVersionId}`;
    const updatedCandidate = { ...candidate, stage: 'SCREENING', revision: 2, fingerprint: 'b'.repeat(128) };
    mockState.candidateRead
      .mockResolvedValue({ items: [candidate], total: 1, limit: 12, offset: 0, hasMore: false });
    mockState.candidateEvidenceUpload.mockResolvedValueOnce({
      status: 'CUSTODY_REGISTERED', custody_registered: true,
      candidate_id: candidate.candidate_id, evidence_id: evidenceId,
      evidence_version_id: evidenceVersionId, byte_length: file.size,
      content_digest_sha3_512: digest,
    });
    const readbackBlob = new Blob(['candidate profile bytes']);
    readbackBlob.arrayBuffer = vi.fn().mockResolvedValue(new TextEncoder().encode('candidate profile bytes').buffer);
    mockState.candidateEvidenceReadback.mockResolvedValueOnce({
      blob: readbackBlob, contentDigestSha3_512: digest, contentLength: file.size,
    });
    mockState.candidateTransition.mockImplementationOnce(async () => {
      mockState.candidateRead.mockResolvedValue({ items: [updatedCandidate], total: 1, limit: 12, offset: 0, hasMore: false });
      return { ...updatedCandidate, tenant_id: 'TENANT-HR-A' };
    });
    vi.stubGlobal('crypto', { randomUUID: () => 'fixed-uuid' });

    try {
      await renderDashboard();
      expect(await screen.findByRole('button', { name: /Tenant A Verified Employee/ })).toBeInTheDocument();
      await openLane('Hiring');
      expect(await screen.findByRole('article',{name:'Application '+candidate.candidate_id})).toBeInTheDocument();
      fireEvent.click(screen.getByRole('button', { name: 'Begin screening' }));
      fireEvent.click(screen.getByRole('radio', { name: 'Start screening' }));
      const runCommand = screen.getByRole('button', { name: 'Start screening' });
      expect(runCommand).toBeDisabled();
      fireEvent.change(screen.getByLabelText('Application document *'), { target: { files: [file] } });
      fireEvent.click(screen.getByRole('button', { name: 'Upload and verify evidence' }));

      const evidence = screen.getByLabelText('Required protected application evidence');
      expect(await within(evidence).findByText('EOS evidence verified', { exact: true })).toBeInTheDocument();
      expect(within(evidence).getByText(/SHA3-512 integrity matched/)).toBeInTheDocument();
      expect(mockState.candidateTransition).not.toHaveBeenCalled();
      // Verified custody alone must NOT enable a business decision:
      // objective decision notes remain an independent mandatory input.
      expect(runCommand).toBeDisabled();
      expect(mockState.candidateEvidenceUpload).toHaveBeenCalledWith(
        candidate.candidate_id, evidenceId, evidenceVersionId, file,
        { mediaType: 'application/pdf', originalFilename: 'candidate-profile.pdf', evidenceKind: 'CANDIDATE_PROFILE' },
        'TENANT-HR-A',
      );
      expect(mockState.candidateEvidenceReadback).toHaveBeenCalledWith(
        candidate.candidate_id, evidenceId, evidenceVersionId, 'TENANT-HR-A',
      );
      fireEvent.change(screen.getByRole('textbox', { name: /Decision notes \*/ }), { target: { value: 'Reviewed candidate profile' } });
      expect(runCommand).toBeEnabled();
      fireEvent.click(runCommand);
      await waitFor(()=>{
        const application=screen.getByRole('article',{name:'Application '+candidate.candidate_id});
        expect(application).toBeInTheDocument();
        expect(within(application).getByText('Screening')).toBeInTheDocument();
      });
      expect(mockState.candidateTransition).toHaveBeenCalledWith(candidate.candidate_id, {
        expected_revision: 1,
        target_stage: 'SCREENING',
        reason: 'Reviewed candidate profile',
        evidence_reference: reference,
        evidence_fingerprint: digest,
      }, 'TENANT-HR-A', expect.any(String));
    } finally {
      vi.unstubAllGlobals();
    }
  });

  it('ignores late candidate evidence upload results after authenticated tenant scope changes', async () => {
    const pendingUpload = deferred();
    admitApprovedRequisition('REQ-APPROVED-RACE-1');
    const candidate = {
      tenant_id: 'TENANT-HR-A', candidate_id: 'CAN-EVIDENCE-RACE-1',
      requisition_id: 'REQ-APPROVED-RACE-1', stage: 'APPLIED', revision: 1,
      fingerprint: 'c'.repeat(128),
    };
    mockState.candidateRead.mockResolvedValue({
      items: [candidate], total: 1, limit: 12, offset: 0, hasMore: false,
    });
    mockState.candidateEvidenceUpload.mockReturnValueOnce(pendingUpload.promise);
    vi.stubGlobal('crypto', { randomUUID: () => 'race-uuid' });

    try {
      const view = await renderDashboard();
      expect(await screen.findByRole('button', { name: /Tenant A Verified Employee/ })).toBeInTheDocument();
      await openLane('Hiring');
      expect(await screen.findByRole('article',{name:'Application '+candidate.candidate_id})).toBeInTheDocument();
      fireEvent.click(screen.getByRole('button', { name: 'Begin screening' }));
      fireEvent.click(screen.getByRole('radio', { name: 'Start screening' }));
      const file = new File(['late evidence'], 'profile.pdf', { type: 'application/pdf' });
      file.arrayBuffer = vi.fn().mockResolvedValue(new TextEncoder().encode('late evidence').buffer);
      fireEvent.change(screen.getByLabelText('Application document *'), { target: { files: [file] } });
      fireEvent.click(screen.getByRole('button', { name: 'Upload and verify evidence' }));
      await waitFor(() => expect(mockState.candidateEvidenceUpload).toHaveBeenCalled());

      setAuthenticatedScope('TENANT-HR-B', 'PRINCIPAL-HR-B', 2);
      view.rerender(<HrDashboard />);
      await act(async () => {
        pendingUpload.resolve({
          status: 'CUSTODY_REGISTERED', custody_registered: true,
          candidate_id: candidate.candidate_id, evidence_id: 'EVD-race-uuid',
          evidence_version_id: 'VER-race-uuid', byte_length: file.size,
          content_digest_sha3_512: sha3_512('late evidence'),
        });
        await pendingUpload.promise;
      });

      expect(screen.queryByRole('dialog', { name: 'Python EOS hiring command' })).not.toBeInTheDocument();
      expect(screen.queryByText(/candidate-evidence/)).not.toBeInTheDocument();
      expect(mockState.candidateEvidenceReadback).not.toHaveBeenCalled();
      expect(mockState.candidateTransition).not.toHaveBeenCalled();
    } finally {
      vi.unstubAllGlobals();
    }
  });

  it('creates a candidate through the canonical EOS route and requires exact durable readback', async () => {
    admitApprovedRequisition('REQ-EOS-APPROVED-1');
    const candidate = {
      tenant_id: 'TENANT-HR-A', candidate_id: 'CAN-EOS-CREATE-1',
      requisition_id: 'REQ-EOS-APPROVED-1',
      candidate_profile_reference: 'applicant-profile://' + 'a'.repeat(32),
      source: 'CAREERS_PORTAL', stage: 'APPLIED', revision: 1,
      fingerprint: 'c'.repeat(128),
    };
    mockState.candidateRead.mockResolvedValue(emptyPage);
    mockState.candidateCreate.mockImplementationOnce(async () => {
      mockState.candidateRead.mockResolvedValue({ items: [candidate], total: 1, limit: 12, offset: 0, hasMore: false });
      return candidate;
    });
    vi.stubGlobal('crypto', { randomUUID: () => 'candidate-command-key-1' });

    try {
      await renderDashboard();
      expect(await screen.findByRole('button', { name: /Tenant A Verified Employee/ })).toBeInTheDocument();
      await openLane('Hiring');
      expect(await screen.findByRole('heading', { name: 'No candidates yet' })).toBeInTheDocument();
      await waitFor(()=>expect(screen.getAllByRole('button',{name:'Add candidate',exact:true})[0]).toBeEnabled());
      fireEvent.click(screen.getAllByRole('button', { name: 'Add candidate', exact: true })[0]);
      await fillProtectedApplicant(candidate);
      fireEvent.click(within(screen.getByRole('dialog',{name:'Add candidate'})).getByRole('button',{name:'Add candidate',exact:true}));

      expect(await screen.findByRole('article',{name:'Application '+candidate.candidate_id})).toBeInTheDocument();
      expect(mockState.applicantProfileCreate).toHaveBeenCalledWith({
        requisition_id: candidate.requisition_id,
        legal_given_name: 'Example', legal_family_name: 'Applicant',
        contact_email: 'example.applicant@example.invalid',
      }, 'TENANT-HR-A', 'candidate-command-key-1:profile');
      expect(mockState.candidateCreate).toHaveBeenCalledWith({
        requisition_id: candidate.requisition_id,
        candidate_profile_reference: candidate.candidate_profile_reference,
        source: candidate.source,
      }, 'TENANT-HR-A', 'candidate-command-key-1:candidate');
      expect(mockState.legacyCandidateCreate).not.toHaveBeenCalled();
      expect(mockState.candidateRead.mock.calls.length).toBeGreaterThanOrEqual(2);
      expect(mockState.legacyCandidateCreate).not.toHaveBeenCalled();
    } finally {
      vi.unstubAllGlobals();
    }
  });

  it('keeps an acknowledged candidate command unverified and reuses its idempotency key until readback succeeds', async () => {
    admitApprovedRequisition('REQ-EOS-APPROVED-2');
    const candidate = {
      tenant_id: 'TENANT-HR-A', candidate_id: 'CAN-EOS-RETRY-1',
      requisition_id: 'REQ-EOS-APPROVED-2',
      candidate_profile_reference: 'applicant-profile://' + 'a'.repeat(32),
      source: 'CAREERS_PORTAL', stage: 'APPLIED', revision: 1,
      fingerprint: 'd'.repeat(128),
    };
    const readbackFailure = Object.assign(new Error('synthetic source timeout'), { response: { status: 503 } });
    mockState.candidateRead.mockResolvedValue(emptyPage);
    mockState.candidateCreate.mockImplementationOnce(async () => {
      mockState.candidateRead.mockRejectedValueOnce(readbackFailure);
      return candidate;
    }).mockImplementationOnce(async () => {
      mockState.candidateRead.mockResolvedValue({ items: [candidate], total: 1, limit: 12, offset: 0, hasMore: false });
      return candidate;
    });
    vi.stubGlobal('crypto', { randomUUID: () => 'candidate-command-key-retry' });

    try {
      await renderDashboard();
      expect(await screen.findByRole('button', { name: /Tenant A Verified Employee/ })).toBeInTheDocument();
      await openLane('Hiring');
      expect(await screen.findByRole('heading', { name: 'No candidates yet' })).toBeInTheDocument();
      await waitFor(()=>expect(screen.getAllByRole('button',{name:'Add candidate',exact:true})[0]).toBeEnabled());
      fireEvent.click(screen.getAllByRole('button', { name: 'Add candidate', exact: true })[0]);
      await fillProtectedApplicant(candidate);
      fireEvent.click(within(screen.getByRole('dialog',{name:'Add candidate'})).getByRole('button',{name:'Add candidate',exact:true}));
      expect(await screen.findByText(/tenant-scoped durable readback is unavailable/i)).toBeInTheDocument();
      expect(screen.queryByRole('article',{name:'Application '+candidate.candidate_id})).not.toBeInTheDocument();

      fireEvent.click(within(screen.getByRole('dialog',{name:'Add candidate'})).getByRole('button',{name:'Add candidate',exact:true}));
      expect(await screen.findByRole('article',{name:'Application '+candidate.candidate_id})).toBeInTheDocument();
      expect(mockState.candidateCreate).toHaveBeenCalledTimes(2);
      expect(mockState.applicantProfileCreate).toHaveBeenCalledTimes(2);
      expect(mockState.candidateCreate).toHaveBeenNthCalledWith(
        1, expect.any(Object), 'TENANT-HR-A', 'candidate-command-key-retry:candidate',
      );
      expect(mockState.candidateCreate).toHaveBeenNthCalledWith(
        2, expect.any(Object), 'TENANT-HR-A', 'candidate-command-key-retry:candidate',
      );
    } finally {
      vi.unstubAllGlobals();
    }
  });

  it('clears retained rows and rejects pending source reads when any current-scope read returns 401', async () => {
    const pendingCandidate = deferred();
    let workforceReads = 0;
    let rejectWorkforce = false;

    mockState.apiGet.mockImplementation((path) => {
      if (path === '/hr/workforce/overview') return Promise.resolve({ data: {
      schema: 'WILSY-PEOPLE-WORKFORCE-OVERVIEW/V1', source: 'AUTHORISED_HR_EMPLOYEE_REGISTRY',
      tenant_id: mockState.auth.tenantId, metrics: { active_employees: 1, departments: 1 },
      generated_at: '2026-11-27T00:00:00Z',
    } });
      if (path === '/hr/workforce') {
        workforceReads += 1;
        if (!rejectWorkforce) return Promise.resolve(validPage('Tenant A Verified Employee'));
        const error = new Error('synthetic expired session');
        error.response = { status: 401 };
        return Promise.reject(error);
      }
      return Promise.reject(Object.assign(new Error('synthetic unavailable source'), { response: { status: 404 } }));
    });

    await renderDashboard();
    expect(await screen.findByRole('button', { name: /Tenant A Verified Employee/ })).toBeInTheDocument();

    rejectWorkforce = true;
    mockState.candidateRead.mockReturnValue(pendingCandidate.promise);
    await openLane('Hiring');
    await waitFor(() => expect(mockState.candidateRead).toHaveBeenCalled());
    await openLane('Overview');
    expect(await screen.findByRole('heading', { name: 'Authentication required' })).toBeInTheDocument();
    expect(screen.queryByText('Tenant A Verified Employee')).not.toBeInTheDocument();

    await act(async () => {
      pendingCandidate.resolve({
        items: [{ candidate_id: 'LATE-CANDIDATE-A', stage: 'APPLIED' }],
        total: 1,
        limit: 12,
        offset: 0,
        hasMore: false,
      });
      await pendingCandidate.promise;
    });

    expect(screen.queryByText('LATE-CANDIDATE-A')).not.toBeInTheDocument();
    expect(screen.getByRole('heading', { name: 'Authentication required' })).toBeInTheDocument();
  });

  it('rejects a late tenant A response after the mounted dashboard moves to tenant B', async () => {
    const tenantARead = deferred();
    let tenantAStarted = false;
    mockState.apiGet.mockImplementation((path, config = {}) => {
      if (path === '/hr/workforce/overview') return Promise.resolve({ data: {
      schema: 'WILSY-PEOPLE-WORKFORCE-OVERVIEW/V1', source: 'AUTHORISED_HR_EMPLOYEE_REGISTRY',
      tenant_id: mockState.auth.tenantId, metrics: { active_employees: 1, departments: 1 },
      generated_at: '2026-11-27T00:00:00Z',
    } });
      if (path === '/hr/workforce' && config.headers?.['X-Tenant-ID'] === 'TENANT-HR-A') {
        tenantAStarted = true;
        return tenantARead.promise;
      }
      if (path === '/hr/workforce' && config.headers?.['X-Tenant-ID'] === 'TENANT-HR-B') {
        return Promise.resolve(validPage('Tenant B Verified Employee'));
      }
      return Promise.reject(Object.assign(new Error('synthetic unavailable source'), { response: { status: 404 } }));
    });

    const view = render(<HrDashboard />);
    await waitFor(() => expect(tenantAStarted).toBe(true));

    setAuthenticatedScope('TENANT-HR-B', 'PRINCIPAL-HR-B', 2);
    view.rerender(<HrDashboard />);
    await openLane('Workforce');
    expect(await screen.findByRole('button', { name: /Tenant B Verified Employee/ })).toBeInTheDocument();

    await act(async () => {
      tenantARead.resolve(validPage('Tenant A Late Employee'));
      await tenantARead.promise;
    });

    expect(screen.getByRole('button', { name: /Tenant B Verified Employee/ })).toBeInTheDocument();
    expect(screen.queryByText('Tenant A Late Employee')).not.toBeInTheDocument();
    expect(mockState.apiGet).toHaveBeenCalledWith('/hr/workforce', expect.objectContaining({
      headers: { 'X-Tenant-ID': 'TENANT-HR-B' },
    }));
  });

  it('rejects an acknowledged candidate when current readback has a different fingerprint', async () => {
    admitApprovedRequisition('REQ-ACK-MISMATCH');
    await renderDashboard();
    expect(await screen.findByRole('button', { name: /Tenant A Verified Employee/ })).toBeInTheDocument();
    await openLane('Hiring');
    expect(await screen.findByRole('heading', { name: 'No candidates yet' })).toBeInTheDocument();
    const candidate = {
      tenant_id: 'TENANT-HR-A', candidate_id: 'CAN-ACK-MISMATCH',
      requisition_id: 'REQ-ACK-MISMATCH', candidate_profile_reference: 'applicant-profile://' + 'a'.repeat(32),
      source: 'CAREERS_PORTAL', stage: 'APPLIED', revision: 1, fingerprint: 'e'.repeat(128),
    };
    mockState.candidateCreate.mockImplementationOnce(async () => {
      mockState.candidateRead.mockResolvedValue({ items: [{ ...candidate, fingerprint: 'f'.repeat(128) }],
        total: 1, limit: 12, offset: 0, hasMore: false });
      return candidate;
    });
    await waitFor(()=>expect(screen.getAllByRole('button',{name:'Add candidate',exact:true})[0]).toBeEnabled());
    fireEvent.click(screen.getAllByRole('button', { name: 'Add candidate', exact: true })[0]);
    await fillProtectedApplicant(candidate);
    fireEvent.click(within(screen.getByRole('dialog',{name:'Add candidate'})).getByRole('button',{name:'Add candidate',exact:true}));
    expect(await screen.findByText(/current source page does not prove the exact identity/)).toHaveTextContent('No success is claimed.');
    expect(screen.queryByText(/is confirmed by the current tenant-scoped EOS readback/)).not.toBeInTheDocument();
    expect(mockState.legacyCandidateCreate).not.toHaveBeenCalled();
  });
});

/**
 * ARTIFACT: client/src/__tests__/components/hrDashboardReadState.test.jsx
 * VERSION: v1.22.10-P0-SCREENING-DECISION-ACCESSIBLE-NAME
 * AUTHORITY BOUNDARY: Mounted UI behavior only; Python EOS owns source and authorization truth.
 * TENANT POSTURE: Synthetic exact tenant/principal scopes; no cross-tenant source data is persisted.
 * FAIL-CLOSED POSTURE: A 401 clears retained HR rows, superseded tenant responses are ignored, and failed readback is not reported as verified success.
 * FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS remains exclusive.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
