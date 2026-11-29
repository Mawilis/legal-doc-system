/**
 * TITLE: WILSY OS First HR Leadership Headcount Browser Contract
 * VERSION: v2.3.2-HR13-EMPLOYMENT-LABEL-CERT
 * AUTHORITY: Synthetic Axios transport; no production EOS or staff records.
 * EPITOME: Verify exact tenant, safe draft creation, readback distinctions,
 *          denied source entry and adverse server provenance.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/FounderHeadcountStart.test.jsx
 * COLLABORATION / OWNERSHIP: FounderHeadcountStart and Python EOS Headcount router.
 * CERTIFICATION / UPDATE DATE: 2026-11-27
 * CHANGELOG: v2.3.2-HR13-EMPLOYMENT-LABEL-CERT validates human-readable fixed term label emitted by expanded employment category catalogue instead of obsolete hyphenated wording.
 * CHANGELOG: v2.3.1-HR13-ROLE-FIRST-TEST-REPAIR updates the context-suggestion test to enter role and department explicitly before the workplace, preserving the no-assumed-role guarantee.
 * CHANGELOG: v2.3.0-HR13-ENTERPRISE-INPUT-CERT checks unassumed role/department, non-HR job references, seven employment types, location suggestions, user-entered global sites, and contextual justification; retains EOS tenant and maker-checker assertions.
 * CHANGELOG: v2.2.1-HR12-INDEPENDENT-STATUS-REGIONS targets source-denied command feedback by its actual text instead of assuming there can be only one accessible status region in the composer's independent live source context.
 * CHANGELOG: v2.2.0-HR12-OVERLAP-REVIEW-CERT requires an explicit authorized overlap acknowledgement when a verified same-role department requisition exists on the loaded page, and never converts paged absence into full-employer certainty.
 * CHANGELOG: v2.1.1-HR12-ACCESSIBLE-COMBOBOX-CERT recognizes the native accessible combobox role assigned to a datalist-enabled role title input; production remains unchanged.
 * CHANGELOG: v2.1.0-HR12-STALE-SUGGESTION-CERT exercises fail-closed stale draft context when title/location changes, explicit review before EOS transmission and accepted-form reset.
 * CHANGELOG: v2.0.0-HR12-CONTEXT-SUGGESTION-CERT verifies visible context-specific business case suggestions, explicit insertion only, user edits, non-HR roles and exact EOS draft payload; existing independent maker/checker tests remain intact.
 * CHANGELOG: v1.2.0-INDEPENDENT-REVIEW-DECISION-CERT verifies authorized and rejected independent-review commands with source-only maker/checker enforcement and exact tenant boundaries.
 * CHANGELOG: v1.1.0-FIRST-LEADERSHIP-SUBMIT-CERT certifies exact-tenant revision-safe draft submission, independent review messaging and denial.
 * CHANGELOG: v1.0.0-FIRST-LEADERSHIP-REPLAY-CERT covers governed draft creation
 *            without any inferred approval, admission or cross-tenant scope.
 * COMPLIANCE: POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: Synthetic and credential-free.
 * TENANT BOUNDARY: Exact approved tenant header and response identity.
 * AUTHORITY BOUNDARY: DRAFT request only; no employee, offer or IAM authority.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import FounderHeadcountStart, { HeadcountDraftSubmit, HeadcountIndependentDecision, suggestHeadcountJustifications, EMPLOYMENT_RELATIONSHIPS, WORKPLACE_SUGGESTIONS } from '../../components/hr/FounderHeadcountStart';
import api from '../../services/api';

vi.mock('../../services/api', () => ({
  default: { post: vi.fn() },
}));

const TENANT = 'WILSYTENANT-4CD2FZ4O';
const SOURCE = {
  tenant_id: TENANT,
  requisition_id: 'REQ-0123456789ABCDEF01234567',
  status: 'DRAFT',
};

const fillForm = () => {
  fireEvent.click(screen.getByRole('button', { name: 'Create headcount request' }));
  fireEvent.change(screen.getByRole('combobox', { name: 'Position title' }), {
    target: { value: 'HR Director' },
  });
  fireEvent.change(screen.getByRole('textbox', { name: 'Department identifier' }), {
    target: { value: 'HR' },
  });
  fireEvent.change(screen.getByRole('combobox', { name: 'Work location' }), {
    target: { value: 'Johannesburg' },
  });
  fireEvent.change(screen.getByRole('textbox', { name: 'Business justification' }), {
    target: { value: 'Establish the first independent HR leadership position' },
  });
};
beforeEach(() => vi.clearAllMocks());

describe('First HR leadership headcount EOS command', () => {
  it('denies request entry when the current source was not verified', () => {
    render(<FounderHeadcountStart tenantId={TENANT} admitted={false}/>);
    expect(screen.getByRole('button', { name: 'Create headcount request' })).toBeDisabled();
    expect(api.post).not.toHaveBeenCalled();
  });

  it('does not prefill business justification or contact EOS merely by opening the composer', () => {
    render(<FounderHeadcountStart tenantId={TENANT} admitted />);
    fireEvent.click(screen.getByRole('button', { name: 'Create headcount request' }));
    const field=screen.getByRole('textbox',{name:'Business justification'});
    expect(field).toHaveValue('');
    expect(screen.getByRole('region',{name:'Suggested justifications'})).toBeVisible();
    expect(screen.getByText(/Complete the position, department and work location/)).toBeVisible();
    expect(api.post).not.toHaveBeenCalled();
  });

  it('starts with no assumed role, department or business justification',()=>{
    render(<FounderHeadcountStart tenantId={TENANT} admitted/>);
    fireEvent.click(screen.getByRole('button',{name:'Create headcount request'}));
    expect(screen.getByRole('combobox',{name:'Position title'})).toHaveValue('');
    expect(screen.getByRole('textbox',{name:'Department identifier'})).toHaveValue('');
    expect(screen.getByRole('textbox',{name:'Business justification'})).toHaveValue('');
    expect(api.post).not.toHaveBeenCalled();
  });

  it('shows employment categories and employer-neutral workplace suggestions without automatic selection',()=>{
    render(<FounderHeadcountStart tenantId={TENANT} admitted/>);
    fireEvent.click(screen.getByRole('button',{name:'Create headcount request'}));
    const employment=screen.getByRole('combobox',{name:'Employment type'});
    expect(EMPLOYMENT_RELATIONSHIPS.map(item=>item.value)).toEqual([
      'PERMANENT','FIXED_TERM','TEMPORARY','SEASONAL','INTERNSHIP','APPRENTICESHIP','CASUAL',
    ]);
    for(const {label} of EMPLOYMENT_RELATIONSHIPS)expect(screen.getByRole('option',{name:label})).toBeInTheDocument();
    expect(WORKPLACE_SUGGESTIONS).toContain('Johannesburg, Gauteng, South Africa');
    const workplace=screen.getByRole('combobox',{name:'Work location'});
    expect(workplace).toHaveValue('');
    fireEvent.change(workplace,{target:{value:'Berlin, Germany — Tenant Office 8'}});
    expect(workplace).toHaveValue('Berlin, Germany — Tenant Office 8');
    fireEvent.change(employment,{target:{value:'APPRENTICESHIP'}});
    expect(screen.getByText(/Structured occupational training/)).toBeVisible();
    expect(api.post).not.toHaveBeenCalled();
  });

  it('offers three role-aware alternatives only after relevant context and never inserts without a click',()=>{
    render(<FounderHeadcountStart tenantId={TENANT} admitted />);
    fireEvent.click(screen.getByRole('button', { name: 'Create headcount request' }));
    fireEvent.change(screen.getByRole('combobox',{name:'Position title'}),{target:{value:'HR Director'}});
    fireEvent.change(screen.getByRole('textbox',{name:'Department identifier'}),{target:{value:'HR'}});
    fireEvent.change(screen.getByRole('combobox',{name:'Work location'}),{target:{value:'Johannesburg'}});
    const field=screen.getByRole('textbox',{name:'Business justification'});
    expect(field).toHaveValue('');
    expect(screen.getByText('Governance and accountability')).toBeVisible();
    expect(screen.getByText('Operational capacity')).toBeVisible();
    expect(screen.getByText('Capability and continuity')).toBeVisible();
    expect(screen.getAllByRole('button',{name:'Use this draft'})).toHaveLength(3);
    expect(api.post).not.toHaveBeenCalled();
    fireEvent.click(screen.getAllByRole('button',{name:'Use this draft'})[0]);
    expect(field.value).toContain('HR Director');
    expect(field.value).toContain('Johannesburg');
    expect(field.value).toContain('funding authority');
    fireEvent.change(field,{target:{value:'The hiring manager confirms the budget and documented coverage gap.'}});
    expect(field).toHaveValue('The hiring manager confirms the budget and documented coverage gap.');
    expect(api.post).not.toHaveBeenCalled();
  });

  it('blocks stale context-derived justification until the operator reviews it', async()=>{
    api.post.mockResolvedValueOnce({data:SOURCE});
    render(<FounderHeadcountStart tenantId={TENANT} admitted />);
    fireEvent.click(screen.getByRole('button',{name:'Create headcount request'}));
    fireEvent.change(screen.getByRole('combobox',{name:'Position title'}),{target:{value:'HR Director'}});
    fireEvent.change(screen.getByRole('textbox',{name:'Department identifier'}),{target:{value:'HR'}});
    fireEvent.change(screen.getByRole('combobox',{name:'Work location'}),{target:{value:'Johannesburg'}});
    fireEvent.click(screen.getAllByRole('button',{name:'Use this draft'})[0]);
    const field=screen.getByRole('textbox',{name:'Business justification'});
    expect(field.value).toContain('Johannesburg');
    fireEvent.change(screen.getByRole('combobox',{name:'Work location'}),{target:{value:'Cape Town'}});
    expect(screen.getByRole('alert')).toHaveTextContent('Role context changed');
    fireEvent.click(screen.getByRole('button',{name:'Submit draft to EOS'}));
    expect(api.post).not.toHaveBeenCalled();
    fireEvent.click(screen.getAllByRole('button',{name:'Use this draft'})[0]);
    expect(field.value).toContain('Cape Town');
    fireEvent.click(screen.getByRole('button',{name:'Submit draft to EOS'}));
    await waitFor(()=>expect(api.post).toHaveBeenCalledTimes(1));
    expect(api.post.mock.calls[0][1].business_justification).toContain('Cape Town');
  });

  it('uses source-verified headcount records to flag overlaps before creating another request',async()=>{
    api.post.mockResolvedValueOnce({data:SOURCE});
    const context={tenantId:TENANT,records:[{
      id:'REQ-AAAAAAAAAAAAAAAAAAAAAAAA',title:'HR Director',
      department:'HR',status:'APPROVED',
    }],total:122,offset:0,hasMore:true};
    render(<FounderHeadcountStart tenantId={TENANT} admitted verifiedRequisitions={context}/>);
    fillForm();
    expect(screen.getByText(/1 possible overlapping requisition on this verified page/)).toBeVisible();
    expect(screen.getByText(/More source pages exist; this is not a full-employer duplicate check/)).toBeVisible();
    fireEvent.click(screen.getByRole('button',{name:'Submit draft to EOS'}));
    expect(api.post).not.toHaveBeenCalled();
    expect(screen.getByRole('status')).toHaveTextContent('acknowledge the potential overlap');
    fireEvent.click(screen.getByRole('checkbox',{name:'Acknowledge reviewed overlapping requisitions'}));
    fireEvent.click(screen.getByRole('button',{name:'Submit draft to EOS'}));
    await waitFor(()=>expect(api.post).toHaveBeenCalledTimes(1));
    expect(api.post.mock.calls[0][1].position_title).toBe('HR Director');
  });

  it('does not infer duplicate counts or source records from an unverified tenant',()=>{
    render(<FounderHeadcountStart tenantId={TENANT} admitted verifiedRequisitions={{
      tenantId:'OTHER-TENANT',records:[{id:'REQ-SECRET',title:'HR Director',department:'HR',status:'APPROVED'}],
      total:1,offset:0,hasMore:false,
    }}/>);
    fireEvent.click(screen.getByRole('button',{name:'Create headcount request'}));
    expect(screen.queryByText(/REQ-SECRET/)).not.toBeInTheDocument();
    expect(screen.getByText(/Headcount context is not source-verified/)).toBeVisible();
  });

  it('supports enterprise roles beyond the four previous hardcoded HR choices',()=>{
    render(<FounderHeadcountStart tenantId={TENANT} admitted />);
    fireEvent.click(screen.getByRole('button', {name:'Create headcount request'}));
    fireEvent.change(screen.getByRole('combobox',{name:'Position title'}),{target:{value:'Regional Compliance Officer'}});
    fireEvent.change(screen.getByRole('textbox',{name:'Department identifier'}),{target:{value:'COMPLIANCE'}});
    fireEvent.change(screen.getByRole('combobox',{name:'Work location'}),{target:{value:'Cape Town'}});
    const choice=suggestHeadcountJustifications({
      position_title:'Regional Compliance Officer',
      department_id:'COMPLIANCE',
      work_location:'Cape Town',
      employment_type:'FIXED_TERM',
    });
    expect(choice).toHaveLength(3);
    expect(choice[0].body).toContain('Regional Compliance Officer');
    expect(choice[0].body).toContain('COMPLIANCE');
    expect(choice[0].body).toContain('fixed term');
    expect(choice[0].body).toContain('Cape Town');
    expect(screen.getByRole('textbox',{name:'Business justification'})).toHaveValue('');
    expect(api.post).not.toHaveBeenCalled();
  });

  it('does not present an invented staffing gap or funded budget as a verified fact',()=>{
    const choices=suggestHeadcountJustifications({
      position_title:'HR Director', department_id:'HR',
      work_location:'Johannesburg', employment_type:'PERMANENT',
    });
    expect(choices).toHaveLength(3);
    for(const item of choices){
      expect(item.body).toMatch(/before approval|before making the staffing decision|business case should/i);
      expect(item.body).not.toMatch(/funding has been approved|shortage has been verified|vacancy is funded/i);
    }
  });

  it('creates a single DRAFT under exact current tenant, then refreshes source', async () => {
    api.post.mockResolvedValueOnce({ data: SOURCE });
    const refresh = vi.fn().mockResolvedValue(undefined);
    render(<FounderHeadcountStart tenantId={TENANT} admitted onCreated={refresh}/>);
    fillForm();
    fireEvent.click(screen.getByRole('button', { name: 'Submit draft to EOS' }));
    await waitFor(() => expect(refresh).toHaveBeenCalledTimes(1));
    expect(api.post).toHaveBeenCalledTimes(1);
    const [path, body, config] = api.post.mock.calls[0];
    expect(path).toBe('/hr/headcount-requisitions');
    expect(config.headers['X-Tenant-ID']).toBe(TENANT);
    expect(config.headers['Idempotency-Key']).toEqual(expect.any(String));
    expect(body).toMatchObject({
      position_title: 'HR Director', department_id: 'HR',
      headcount: 1, work_location: 'Johannesburg',
    });
    expect(body).not.toHaveProperty('approved');
    expect(body).not.toHaveProperty('employee_id');
    expect(screen.getByRole('status')).toHaveTextContent('Approval has not been granted');
  });

  it('rejects foreign tenant or false approval response without success', async () => {
    api.post.mockResolvedValueOnce({ data: { ...SOURCE, tenant_id: 'foreign' } });
    const refresh = vi.fn();
    render(<FounderHeadcountStart tenantId={TENANT} admitted onCreated={refresh}/>);
    fillForm();
    fireEvent.click(screen.getByRole('button', { name: 'Submit draft to EOS' }));
    expect(await screen.findByText(/EOS did not verify the draft:/)).toBeVisible();
    expect(refresh).not.toHaveBeenCalled();
  });

  it('distinguishes accepted draft from unavailable subsequent list readback', async () => {
    api.post.mockResolvedValueOnce({ data: SOURCE });
    const refresh = vi.fn().mockRejectedValue(new Error('source timeout'));
    render(<FounderHeadcountStart tenantId={TENANT} admitted onCreated={refresh}/>);
    fillForm();
    fireEvent.click(screen.getByRole('button', { name: 'Submit draft to EOS' }));
    expect(await screen.findByText(/accepted the draft, but fresh list readback is unavailable/)).toBeVisible();
    expect(api.post).toHaveBeenCalledTimes(1);
  });

  it('does not claim approval if EOS rejected the command', async () => {
    api.post.mockRejectedValueOnce({ response: { status: 403, data: { detail: 'IAM_DENIED' } } });
    render(<FounderHeadcountStart tenantId={TENANT} admitted />);
    fillForm();
    fireEvent.click(screen.getByRole('button', { name: 'Submit draft to EOS' }));
    expect(await screen.findByText(/IAM_DENIED/)).toBeVisible();
    expect(screen.queryByText(/Draft requisition accepted/)).not.toBeInTheDocument();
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

describe('First HR independent headcount decision', () => {
  const record = { id: SOURCE.requisition_id, status: 'SUBMITTED', revision: 2 };

  it('records a separately authorized decision only after EOS verifies source truth', async () => {
    api.post.mockResolvedValueOnce({ data: { ...SOURCE, status: 'APPROVED' } });
    const refreshed = vi.fn().mockResolvedValue();
    render(<HeadcountIndependentDecision tenantId={TENANT} admitted requisition={record} onDecided={refreshed}/>);
    fireEvent.click(screen.getByRole('button', { name: 'Independent decision' }));
    fireEvent.change(screen.getByRole('textbox', { name: 'Independent decision reason' }), {
      target: { value: 'Independently verified opening approval' },
    });
    fireEvent.click(screen.getByRole('button', { name: 'Record decision through EOS' }));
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

  it('reflects maker-checker denial without pretending approval', async () => {
    api.post.mockRejectedValueOnce({ response: { status: 409, data: { detail: 'HEADCOUNT_SELF_APPROVAL_DENIED' } } });
    render(<HeadcountIndependentDecision tenantId={TENANT} admitted requisition={record}/>);
    fireEvent.click(screen.getByRole('button', { name: 'Independent decision' }));
    fireEvent.change(screen.getByRole('textbox', { name: 'Independent decision reason' }), {
      target: { value: 'Founder initial appointment' },
    });
    fireEvent.click(screen.getByRole('button', { name: 'Record decision through EOS' }));
    expect(await screen.findByText(/HEADCOUNT_SELF_APPROVAL_DENIED/)).toBeVisible();
    expect(screen.queryByText(/recorded the independent decision/)).not.toBeInTheDocument();
  });

  it('does not expose a submit action for unverified authority', () => {
    render(<HeadcountIndependentDecision tenantId={TENANT} admitted={false} requisition={record}/>);
    expect(screen.getByRole('button', { name: 'Independent decision' })).toBeDisabled();
    expect(api.post).not.toHaveBeenCalled();
  });
});

/* ARTIFACT: client/src/__tests__/components/FounderHeadcountStart.test.jsx
 * VERSION: v2.3.2-HR13-EMPLOYMENT-LABEL-CERT
 * AUTHORITY BOUNDARY: Synthetic browser UI/transport tests only.
 * TENANT POSTURE: Exact tenant scoped request and response.
 * FAIL-CLOSED POSTURE: Unverified, denied and foreign source results never succeed.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
