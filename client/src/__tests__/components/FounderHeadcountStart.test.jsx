/**
 * TITLE: WILSY HR14 Headcount Request Source and Navigation Certification
 * VERSION: v3.3.0-TASK-FIRST-REVIEW-CONTRACT
 * AUTHORITY: WILSY OS Core Governance
 * EPITOME: Test task-first request, verified department picker, user-selected
 *          context help, protected drafts and two-command approval submission.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/FounderHeadcountStart.test.jsx
 * COLLABORATION / OWNERSHIP: EOS organization source, HR create and submit.
 * CERTIFICATION / UPDATE DATE: 2026-11-29
 * CHANGELOG: v3.3.0-TASK-FIRST-REVIEW-CONTRACT protects compact review first-action ordering, visible source facts, preserved EOS version and idempotency behavior.
 * HISTORICAL CHANGELOG: v3.2.2-APPROVED-POSITION-HANDOFF-CERT ensures a position deep link prefills only after exact-tenant approved source readback and never mutates headcount on its own.
 * CHANGELOG: v3.2.1-DECISION-REASON-DRAFT-CERT verifies bracketed evidence instructions cannot be submitted and completed rationale is accepted.
 * CHANGELOG: v3.2.0-HR16-ROLE-CATEGORY-AND-MOCK-RESET replaces retired
 *    draft-only, HR-prefilled assumptions with exact-tenant org choices,
 *    bounded seats, canonical URL, human copy, and two-phase EOS readback.
 * COMPLIANCE: POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: Only synthetic company records and no PII.
 * TENANT BOUNDARY: Exact tenant in all source and mutation calls.
 * AUTHORITY BOUNDARY: No unauthorized checker approval.
 * FINANCIAL AUTHORITY BOUNDARY: No payroll or remuneration mutation.
 */
import React from 'react';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {beforeEach,afterEach,describe,it,expect,vi} from 'vitest';
import {render,screen,fireEvent,waitFor,cleanup} from '@testing-library/react';
import FounderHeadcountStart, {
  HeadcountDraftSubmit,HeadcountIndependentDecision,
  suggestHeadcountJustifications,suggestHeadcountDecisionReasons,containsHeadcountDecisionDraftInstructions,EMPLOYMENT_RELATIONSHIPS,WORKPLACE_SUGGESTIONS,
} from '../../components/hr/FounderHeadcountStart';
import api from '../../services/api';

vi.mock('../../services/api',()=>({default:{get:vi.fn(),post:vi.fn()}}));
// The mounted composer requires the authenticated selected HR Manager capacity;
// synthetic tests cannot bypass the production AuthProvider guard.
vi.mock('../../contexts/authContext',()=>({useAuth:()=>({user:{role:'tenant_hr_manager',tenantId:'WILSYTENANT-4CD2FZ4O'}})}));
const TENANT='WILSYTENANT-4CD2FZ4O';
const SOURCE={
  tenant_id:TENANT,requisition_id:'REQ-0123456789ABCDEF01234567',status:'DRAFT',revision:1,
};
const ORGANIZATION={
  schema:'WILSY-HR-ORGANIZATION-REGISTRY/V1',
  source:'EOS_HR_ORGANIZATION_REGISTRY',tenant_id:TENANT,count:3,
  items:[
    {kind:'DEPARTMENT',status:'APPROVED',record_id:'DEP-EXECUTIVE',name:'Executive Leadership',revision:3},
    {kind:'DEPARTMENT',status:'APPROVED',record_id:'DEP-ENGINEERING',name:'Engineering',revision:3},
    {kind:'POSITION',status:'APPROVED',record_id:'POS-FOUNDER',name:'Founder & Chief Executive Officer',department_id:'DEP-EXECUTIVE',revision:3},
  ],
};
const open=async()=>{
  fireEvent.click(screen.getByRole('button',{name:'Request headcount'}));
  await screen.findByRole('option',{name:'Executive Leadership'});
};
const selectRoleCategory=()=>{
  const choices=screen.getByRole('combobox',{name:'Role category'});
  const category=Array.from(choices.options).find(option=>option.value);
  expect(category).toBeDefined();
  fireEvent.change(choices,{target:{value:category.value}});
};
const fill=async()=>{
  await open();
  selectRoleCategory();
  fireEvent.change(screen.getByRole('combobox',{name:'Position title'}),{target:{value:'HR Director'}});
  fireEvent.change(screen.getByRole('combobox',{name:'Department'}),{target:{value:'DEP-EXECUTIVE'}});
  fireEvent.change(screen.getByRole('combobox',{name:'Work location'}),{target:{value:'Johannesburg, Gauteng, South Africa'}});
  fireEvent.change(screen.getByRole('spinbutton',{name:'Seats'}),{target:{value:'2'}});
  fireEvent.change(screen.getByRole('textbox',{name:'Business justification'}),{target:{value:'Create accountable ownership of HR operations and confirmed staffing needs.'}});
};
beforeEach(()=>{
  window.history.replaceState({},'', '/people/headcount');
  api.get.mockReset();
  api.post.mockReset();
  let replayNonce=0;
  vi.stubGlobal('crypto',{getRandomValues:array=>{array.fill(++replayNonce);return array;}});
  api.get.mockResolvedValue({data:ORGANIZATION});
});
afterEach(()=>{cleanup();vi.unstubAllGlobals();});

describe('HR14 task-first requisition',()=>{
  it('does not open an unauthorized editor or submit a command',()=>{
    render(<FounderHeadcountStart tenantId={TENANT} admitted={false}/>);
    expect(screen.getByRole('button',{name:'Request headcount'})).toBeDisabled();
    expect(api.get).not.toHaveBeenCalled();
    expect(api.post).not.toHaveBeenCalled();
  });
  it('prefills a linked Senior Architect requisition only after an approved same-tenant Organization read',async()=>{
    window.history.replaceState({},'', '/people/headcount/new?position=POS-SENIOR-ARCHITECT');
    const registry={...ORGANIZATION,count:4,items:[...ORGANIZATION.items,{
      kind:'POSITION',status:'APPROVED',record_id:'POS-SENIOR-ARCHITECT',
      name:'Senior Architect',department_id:'DEP-ENGINEERING',revision:3,
    }]};
    api.get.mockResolvedValue({data:registry});
    render(<FounderHeadcountStart tenantId={TENANT} admitted/>);
    await waitFor(()=>expect(screen.getByRole('combobox',{name:'Position title'})).toHaveValue('Senior Architect'));
    expect(screen.getByRole('combobox',{name:'Department'})).toHaveValue('DEP-ENGINEERING');
    expect(screen.getByRole('combobox',{name:'Role category'})).toHaveValue('TECH');
    expect(api.get).toHaveBeenCalledWith('/hr/workforce/structure',expect.objectContaining({
      headers:{'X-Tenant-ID':TENANT},
    }));
    expect(api.post).not.toHaveBeenCalled();
  });
  it('does not trust an unapproved position named by an URL query',async()=>{
    window.history.replaceState({},'', '/people/headcount/new?position=POS-SENIOR-ARCHITECT');
    render(<FounderHeadcountStart tenantId={TENANT} admitted/>);
    expect(await screen.findByRole('alert')).toHaveTextContent('not uniquely approved');
    expect(screen.getByRole('combobox',{name:'Position title'})).toHaveValue('');
    expect(api.post).not.toHaveBeenCalled();
  });
  it('opens a human request with approved department choices and no debug copy',async()=>{
    const onRouteChange=vi.fn();
    render(<FounderHeadcountStart tenantId={TENANT} admitted onRouteChange={onRouteChange}/>);
    await open();
    expect(onRouteChange).toHaveBeenCalledWith('/people/headcount/new');
    expect(screen.getByRole('heading',{name:'Request headcount'})).toBeInTheDocument();
    expect(screen.getByRole('combobox',{name:'Department'})).toHaveValue('');
    expect(screen.getByRole('option',{name:'Executive Leadership'})).toBeInTheDocument();
    expect(screen.getByRole('spinbutton',{name:'Seats'})).toHaveValue(1);
    expect(screen.getByRole('button',{name:'Save draft'})).toBeInTheDocument();
    expect(screen.getByRole('button',{name:'Submit for approval'})).toBeInTheDocument();
    expect(screen.queryByText(/offset 0|loaded page|Verified EOS page/)).not.toBeInTheDocument();
    expect(screen.queryByText('Close requisition')).not.toBeInTheDocument();
  });
  it('selects approved position and its department without inventing company data',async()=>{
    render(<FounderHeadcountStart tenantId={TENANT} admitted/>);
    await open();
    selectRoleCategory();
    fireEvent.change(screen.getByRole('combobox',{name:'Approved position'}),{target:{value:'POS-FOUNDER'}});
    expect(screen.getByRole('combobox',{name:'Position title'})).toHaveValue('Founder & Chief Executive Officer');
    expect(screen.getByRole('combobox',{name:'Department'})).toHaveValue('DEP-EXECUTIVE');
  });
  it('saves a 2-seat draft against the exact tenant and department without approving',async()=>{
    api.post.mockResolvedValueOnce({data:SOURCE});
    const refresh=vi.fn().mockResolvedValue(undefined);
    render(<FounderHeadcountStart tenantId={TENANT} admitted onCreated={refresh}/>);
    await fill();
    fireEvent.click(screen.getByRole('button',{name:'Save draft'}));
    await waitFor(()=>expect(refresh).toHaveBeenCalledTimes(1));
    expect(api.post).toHaveBeenCalledTimes(1);
    const [url,body,options]=api.post.mock.calls[0];
    expect(url).toBe('/hr/headcount-requisitions');
    expect(options.headers['X-Tenant-ID']).toBe(TENANT);
    expect(options.headers['Idempotency-Key']).toEqual(expect.any(String));
    expect(body).toMatchObject({position_title:'HR Director',department_id:'DEP-EXECUTIVE',headcount:2});
    expect(body).not.toHaveProperty('approved');
    expect(screen.getByRole('status')).toHaveTextContent('Draft saved');
  });
  it('runs exact create then revision-controlled submit, without checker approval',async()=>{
    api.post.mockResolvedValueOnce({data:SOURCE}).mockResolvedValueOnce({
      data:{...SOURCE,status:'SUBMITTED',revision:2},
    });
    const refresh=vi.fn().mockResolvedValue(undefined);
    render(<FounderHeadcountStart tenantId={TENANT} admitted onCreated={refresh}/>);
    await fill();
    fireEvent.click(screen.getByRole('button',{name:'Submit for approval'}));
    await waitFor(()=>expect(refresh).toHaveBeenCalledTimes(1));
    expect(api.post).toHaveBeenCalledTimes(2);
    expect(api.post.mock.calls[1][0]).toBe('/hr/headcount-requisitions/'+SOURCE.requisition_id+'/submit');
    expect(api.post.mock.calls[1][1]).toEqual({expected_revision:1});
    expect(api.post.mock.calls[1][2].headers['X-Tenant-ID']).toBe(TENANT);
    expect(api.post.mock.calls[1][2].headers['Idempotency-Key']).not.toBe(api.post.mock.calls[0][2].headers['Idempotency-Key']);
    expect(screen.getByRole('status')).toHaveTextContent('submitted for independent approval');
    expect(api.post.mock.calls.some(call=>call[0].includes('/decision'))).toBe(false);
  });
  it('does not call failed submission success; preserves saved draft truth',async()=>{
    api.post.mockResolvedValueOnce({data:SOURCE}).mockRejectedValueOnce({response:{status:503}});
    const refresh=vi.fn().mockResolvedValue(undefined);
    render(<FounderHeadcountStart tenantId={TENANT} admitted onCreated={refresh}/>);
    await fill();
    fireEvent.click(screen.getByRole('button',{name:'Submit for approval'}));
    await waitFor(()=>expect(refresh).toHaveBeenCalledTimes(1));
    expect(api.post).toHaveBeenCalledTimes(2);
    expect(screen.getByRole('status')).toHaveTextContent('Draft saved. Approval submission was not verified');
  });
  it('fails closed when organization registry belongs to another tenant',async()=>{
    api.get.mockResolvedValue({data:{...ORGANIZATION,tenant_id:'OTHER-TENANT'}});
    render(<FounderHeadcountStart tenantId={TENANT} admitted/>);
    fireEvent.click(screen.getByRole('button',{name:'Request headcount'}));
    expect(await screen.findByRole('alert')).toHaveTextContent('Departments could not be loaded');
    expect(screen.getByRole('button',{name:'Submit for approval'})).toBeDisabled();
    expect(api.post).not.toHaveBeenCalled();
  });
  it('shows overlap only for a real matching source record, never an empty offset',async()=>{
    const list={tenantId:TENANT,records:[{id:'REQ-MATCH',title:'HR Director',department:'DEP-EXECUTIVE',status:'APPROVED'}],total:124,offset:0,hasMore:true};
    render(<FounderHeadcountStart tenantId={TENANT} admitted verifiedRequisitions={list}/>);
    await fill();
    expect(screen.getByText('Similar request exists')).toBeInTheDocument();
    expect(screen.queryByText(/offset 0|Verified EOS page/)).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button',{name:'Save draft'}));
    expect(api.post).not.toHaveBeenCalled();
    fireEvent.click(screen.getByRole('checkbox',{name:'Acknowledge reviewed overlapping requisitions'}));
    api.post.mockResolvedValueOnce({data:SOURCE});
    fireEvent.click(screen.getByRole('button',{name:'Save draft'}));
    await waitFor(()=>expect(api.post).toHaveBeenCalledTimes(1));
  });
  it('keeps suggestions user-initiated and does not auto-fill the justification',async()=>{
    render(<FounderHeadcountStart tenantId={TENANT} admitted/>);
    await open();
    fireEvent.change(screen.getByRole('combobox',{name:'Position title'}),{target:{value:'HR Director'}});
    fireEvent.change(screen.getByRole('combobox',{name:'Department'}),{target:{value:'DEP-EXECUTIVE'}});
    fireEvent.change(screen.getByRole('combobox',{name:'Work location'}),{target:{value:'Johannesburg'}});
    const field=screen.getByRole('textbox',{name:'Business justification'});
    expect(field).toHaveValue('');
    const help=screen.getByText('Help me write the justification');
    fireEvent.click(help);
    fireEvent.click(screen.getByRole('button',{name:/Governance and accountability/}));
    expect(field.value).toContain('HR Director');
    expect(api.post).not.toHaveBeenCalled();
  });
  it('preserves global location and employment types in a simple optional control',async()=>{
    render(<FounderHeadcountStart tenantId={TENANT} admitted/>);
    await open();
    expect(EMPLOYMENT_RELATIONSHIPS).toHaveLength(7);
    expect(WORKPLACE_SUGGESTIONS).toContain('Johannesburg, Gauteng, South Africa');
    const workplace=screen.getByRole('combobox',{name:'Work location'});
    fireEvent.change(workplace,{target:{value:'Berlin, Germany — Tenant Office 8'}});
    expect(workplace).toHaveValue('Berlin, Germany — Tenant Office 8');
    expect(api.post).not.toHaveBeenCalled();
  });
  it('keeps existing independent decision and original safe draft suggestions',()=>{
    const suggestions=suggestHeadcountJustifications({
      position_title:'HR Director',department_id:'DEP-EXECUTIVE',
      employment_type:'PERMANENT',work_location:'Johannesburg',
    });
    expect(suggestions).toHaveLength(3);
    expect(suggestions[0].body).not.toContain('funding has been approved');
  });
});

describe('First HR headcount independent-review submission', () => {
  const requisition = {
    id: SOURCE.requisition_id,
    title: 'HR Director',
    status: 'DRAFT',
    revision: 1,
  };

  it('sends exact revision without making an independent decision', async () => {
    api.post.mockResolvedValueOnce({ data: { ...SOURCE, status: 'SUBMITTED' } });
    const refreshed = vi.fn().mockResolvedValue(undefined);
    render(<HeadcountDraftSubmit tenantId={TENANT} admitted requisition={requisition} onSubmitted={refreshed} />);
    fireEvent.click(screen.getByRole('button', { name: 'Submit for review' }));
    await waitFor(() => expect(refreshed).toHaveBeenCalledTimes(1));
    const [path, body, config] = api.post.mock.calls[0];
    expect(path).toBe('/hr/headcount-requisitions/' + SOURCE.requisition_id + '/submit');
    expect(body).toEqual({ expected_revision: 1 });
    expect(config.headers['X-Tenant-ID']).toBe(TENANT);
    expect(config.headers['Idempotency-Key']).toEqual(expect.any(String));
    expect(screen.getByRole('status')).toHaveTextContent('independent decision remains outstanding');
  });

  it('does not submit when EOS read authority is unverified', () => {
    render(<HeadcountDraftSubmit tenantId={TENANT} admitted={false} requisition={requisition} />);
    expect(screen.getByRole('button', { name: 'Submit for review' })).toBeDisabled();
    expect(api.post).not.toHaveBeenCalled();
  });

  it('does not claim acceptance for a foreign or decided response', async () => {
    api.post.mockResolvedValueOnce({ data: { ...SOURCE, tenant_id: 'foreign', status: 'APPROVED' } });
    render(<HeadcountDraftSubmit tenantId={TENANT} admitted requisition={requisition} />);
    fireEvent.click(screen.getByRole('button', { name: 'Submit for review' }));
    expect(await screen.findByText(/Submission unverified/)).toBeVisible();
  });

  it('rejects invalid revisions without contacting EOS', () => {
    render(<HeadcountDraftSubmit tenantId={TENANT} admitted requisition={{ ...requisition, revision: 0 }} />);
    fireEvent.click(screen.getByRole('button', { name: 'Submit for review' }));
    expect(api.post).not.toHaveBeenCalled();
  });
});

describe('HR headcount review task-first UX contract', () => {
  it('keeps a source-backed request summary available without burying the required decision', () => {
    const source=readFileSync(resolve(process.cwd(),'src/components/hr/FounderHeadcountStart.jsx'),'utf8');
    expect(source).toContain('data-testid="headcount-review-facts"');
    const start=source.indexOf('data-testid="headcount-review-facts"');
    const decision=source.indexOf('Your decision',start);
    const reason=source.indexOf('Reason for approval',decision);
    const optional=source.indexOf('Suggest a decision reason',reason);
    expect(start).toBeGreaterThan(0);
    expect(decision).toBeGreaterThan(start);
    expect(reason).toBeGreaterThan(decision);
    expect(optional).toBeGreaterThan(reason);
    expect(source).toContain('scrollPaddingBottom:88');
    expect(source).toContain('form="wilsy-headcount-decision-form"');
    expect(source).toContain('expected_revision: requisition.revision, decision, reason: reason.trim()');
    expect(source).toContain("'Idempotency-Key': keyRef.current");
  });
});

describe('First HR independent headcount decision', () => {
  const record = { id: SOURCE.requisition_id, status: 'SUBMITTED', revision: 2 };

  it('records a separately authorized decision only after EOS verifies source truth', async () => {
    api.post.mockResolvedValueOnce({ data: { ...SOURCE, status: 'APPROVED' } });
    const refreshed = vi.fn().mockResolvedValue();
    render(<HeadcountIndependentDecision tenantId={TENANT} admitted requisition={record} onDecided={refreshed}/>);
    fireEvent.click(screen.getByRole('button', { name: 'Review decision' }));
    fireEvent.change(screen.getByRole('textbox', { name: 'Reason for approval' }), {
      target: { value: 'Independently verified opening approval' },
    });
    fireEvent.click(screen.getByRole('button', { name: 'Approve requisition' }));
    await waitFor(() => expect(refreshed).toHaveBeenCalledOnce());
    const [path, payload, config] = api.post.mock.calls[0];
    expect(path).toBe('/hr/headcount-requisitions/' + SOURCE.requisition_id + '/decision');
    expect(payload).toEqual({
      expected_revision: 2, decision: 'APPROVE',
      reason: 'Independently verified opening approval',
    });
    expect(config.headers['X-Tenant-ID']).toBe(TENANT);
    expect(config.headers['Idempotency-Key']).toEqual(expect.any(String));
  });

  it('requires removal of unresolved instructions before accepting a suggested reason', async () => {
    const complete={...record,title:'HR Director',department:'DEP-EXECUTIVE',location:'Johannesburg',headcount:1};
    const suggestion=suggestHeadcountDecisionReasons(complete,'APPROVE')[0].body;
    expect(containsHeadcountDecisionDraftInstructions(suggestion)).toBe(true);
    expect(containsHeadcountDecisionDraftInstructions('Approved because signed workload evidence was reviewed.')).toBe(false);
    render(<HeadcountIndependentDecision tenantId={TENANT} admitted requisition={complete}/>);
    fireEvent.click(screen.getByRole('button',{name:'Review decision'}));
    fireEvent.click(screen.getByRole('button',{name:'Suggest a decision reason'}));
    fireEvent.click(screen.getByRole('button',{name:/Business need/}));
    expect(screen.getByRole('alert')).toHaveTextContent('Complete the bracketed evidence prompts');
    expect(screen.getByRole('button',{name:'Approve requisition'})).toBeDisabled();
    expect(api.post).not.toHaveBeenCalled();
    fireEvent.change(screen.getByRole('textbox',{name:'Reason for approval'}),{
      target:{value:'Approval recommended following verification of business need and recorded resourcing review.'},
    });
    expect(screen.getByRole('button',{name:'Approve requisition'})).toBeEnabled();
  });

  it('reflects maker-checker denial without pretending approval', async () => {
    api.post.mockRejectedValueOnce({ response: { status: 422, data: { detail: 'REQUISITION_MAKER_CHECKER_VIOLATION' } } });
    render(<HeadcountIndependentDecision tenantId={TENANT} admitted requisition={record}/>);
    fireEvent.click(screen.getByRole('button', { name: 'Review decision' }));
    fireEvent.change(screen.getByRole('textbox', { name: 'Reason for approval' }), {
      target: { value: 'Founder initial appointment' },
    });
    fireEvent.click(screen.getByRole('button', { name: 'Approve requisition' }));
    expect(await screen.findByText(/Independent review required\. This requisition was created by the current principal/)).toBeVisible();
    expect(screen.queryByText(/recorded the independent decision/)).not.toBeInTheDocument();
  });

  it('does not expose a submit action for unverified authority', () => {
    render(<HeadcountIndependentDecision tenantId={TENANT} admitted={false} requisition={record}/>);
    expect(screen.getByRole('button', { name: 'Review decision' })).toBeDisabled();
    expect(api.post).not.toHaveBeenCalled();
  });
});

/* ARTIFACT: client/src/__tests__/components/FounderHeadcountStart.test.jsx
 * VERSION: v3.3.0-TASK-FIRST-REVIEW-CONTRACT
 * AUTHORITY BOUNDARY: Synthetic browser UI/transport tests only.
 * TENANT POSTURE: Exact tenant scoped request and response.
 * FAIL-CLOSED POSTURE: Unverified, denied and foreign source results never succeed.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
