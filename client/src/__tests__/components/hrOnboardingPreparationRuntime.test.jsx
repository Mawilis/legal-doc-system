/**
 * TITLE: WILSY HR11 Non-admission Onboarding Runtime Certificate
 * VERSION: v1.2.0-ONBOARDING-WORK-CONTINUITY-CERT
 * AUTHORITY: WILSY OS Core Governance
 * EPITOME: Verify source-loaded approved offers, idempotent onboarding
 *          preparation, task CAS readback and permanently blocked admission.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hrOnboardingPreparationRuntime.test.jsx
 * COLLABORATION / OWNERSHIP: HrOnboardingPreparationWorkspace and hrService.
 * CERTIFICATION / UPDATE DATE: 2026-11-29
 * CHANGELOG: v1.2.0-ONBOARDING-WORK-CONTINUITY-CERT certifies source-verified zero-offer handoff and blocking IAM admission semantics without inventing an employment grant.\n * HISTORICAL CHANGELOG: v1.1.0-HR11-STRICT-TENANT-OFFER-CERT rejects foreign-tenant offer rows before rendering actionable onboarding preparation.
 * CHANGELOG: v1.0.0-HR11-MOUNTED-ONBOARDING-CERT exercises mounted tasks,
 *            truthful 404/source-unavailable separation and no fake admission.
 * COMPLIANCE: POPIA section 19; GDPR Article 32; WCAG 2.2.
 * SECURITY / PRIVACY POSTURE: Synthetic identifiers; no real applicant PII.
 * TENANT BOUNDARY: Every request is explicit tenant scope.
 * AUTHORITY BOUNDARY: Client tests never represent grant or employment truth.
 * FINANCIAL AUTHORITY BOUNDARY: No financial execution.
 */
import React from 'react';
import {render, screen, fireEvent, waitFor, cleanup} from '@testing-library/react';
import {describe,it,expect,vi,beforeEach,afterEach} from 'vitest';

const mock = vi.hoisted(()=>({
  offers:vi.fn(),read:vi.fn(),create:vi.fn(),confirm:vi.fn(),
}));

vi.mock('../../services/hrService',()=>({
  getHiringOffers:mock.offers,
  getHiringOnboardingPreparation:mock.read,
  createHiringOnboardingPreparation:mock.create,
  confirmHiringOnboardingTask:mock.confirm,
}));

import HrOnboardingPreparationWorkspace from '../../components/hr/HrOnboardingPreparationWorkspace.jsx';

const offer = {
  tenant_id:'TENANT-HR11',offer_id:'OFF-HR11',candidate_id:'CND-HR11',
  revision:3,status:'APPROVED',
};
const page = (items=[offer])=>({
  items,total:items.length,limit:50,offset:0,hasMore:false,
});
const plan = {
  tenant_id:'TENANT-HR11',offer_id:'OFF-HR11',candidate_id:'CND-HR11',
  plan_id:'ONB-'+'A'.repeat(32),revision:1,status:'PREPARATION_ONLY',
  fingerprint:'a'.repeat(128),admission_ready:false,
  tasks:{
    WORKPLACE_READINESS:'PENDING',EQUIPMENT_READINESS:'PENDING',
    ORIENTATION_SCHEDULED:'PENDING',
  },
  admission_gates:{
    CANDIDATE_IDENTITY_PROOF:'BLOCKED',
    SIGNED_OFFER_ACCEPTANCE:'BLOCKED',
    EMPLOYEE_ADMISSION_AUTHORITY:'BLOCKED',
  },
};

beforeEach(()=>{
  mock.offers.mockReset().mockResolvedValue(page());
  mock.read.mockReset();
  mock.create.mockReset();
  mock.confirm.mockReset();
  vi.stubGlobal('crypto',{randomUUID:()=> 'hr11-idempotency-key'});
});

afterEach(()=>{cleanup();vi.unstubAllGlobals();});

describe('HR11 authenticated non-admission onboarding preparation',()=>{
  it('distinguishes verified empty authorized offers from source failure',async()=>{
    mock.offers.mockResolvedValueOnce(page([]));
    const view=render(<HrOnboardingPreparationWorkspace tenantId="TENANT-HR11" scopeKey="SCOPE-1"/>);
    expect(await screen.findByText(/No approved or sent offers are available/)).toBeInTheDocument();
    expect(screen.getByText(/0 total offers/)).toBeInTheDocument();
    view.unmount();
    mock.offers.mockRejectedValueOnce({response:{status:503}});
    render(<HrOnboardingPreparationWorkspace tenantId="TENANT-HR11" scopeKey="SCOPE-2"/>);
    expect(await screen.findByText(/authorized offer source is unavailable/)).toBeInTheDocument();
    expect(screen.queryByText(/0 total offers/)).not.toBeInTheDocument();
  });

  it('routes verified empty onboarding to hiring and offers without admitting a worker',async()=>{
    mock.offers.mockResolvedValueOnce(page([]));
    const hiring=vi.fn(), offers=vi.fn();
    render(<HrOnboardingPreparationWorkspace tenantId="TENANT-HR11" scopeKey="SCOPE-1"
      onOpenHiring={hiring} onOpenOffers={offers}/>);
    expect(await screen.findByText(/No approved or sent offers are available/))
      .toHaveAttribute('data-wilsy-status-family','attention');
    fireEvent.click(screen.getByRole('button',{name:'Continue candidate interviews'}));
    fireEvent.click(screen.getByRole('button',{name:'Open governed offers'}));
    expect(hiring).toHaveBeenCalledTimes(1);
    expect(offers).toHaveBeenCalledTimes(1);
    expect(mock.create).not.toHaveBeenCalled();
    expect(screen.queryByText(/Employee admitted/)).not.toBeInTheDocument();
  });

  it('keeps Wilsy employer and paying tenant onboarding isolated with identical admission gates',async()=>{
    const employer='WILSYTENANT-4CD2FZ4O';
    const company='TENANT-CUSTOMER';
    mock.offers.mockResolvedValueOnce({
      ...page([{...offer,tenant_id:company}]),
      items:[{...offer,tenant_id:company}],
    });
    const first=render(<HrOnboardingPreparationWorkspace tenantId={employer}
      scopeKey="owner:wilsy:current"/>);
    expect(await screen.findByText(/No approved or sent offers are available/))
      .toHaveAttribute('data-wilsy-status-family','attention');
    expect(screen.queryByRole('button',{name:'Open preparation'})).not.toBeInTheDocument();
    first.unmount();
    mock.offers.mockResolvedValueOnce(page([{...offer,tenant_id:company}]));
    render(<HrOnboardingPreparationWorkspace tenantId={company} scopeKey="manager:customer:current"/>);
    expect(await screen.findByRole('button',{name:'Open preparation'}))
      .toBeInTheDocument();
    expect(mock.create).not.toHaveBeenCalled();
    expect(screen.queryByText(/Employee admitted/)).not.toBeInTheDocument();
  });

  it('never renders a foreign-tenant offer as actionable preparation',async()=>{
    mock.offers.mockResolvedValueOnce(page([{...offer,tenant_id:'TENANT-OTHER'}]));
    render(<HrOnboardingPreparationWorkspace tenantId="TENANT-HR11" scopeKey="SCOPE-1"/>);
    expect(await screen.findByText(/No approved or sent offers are available/)).toBeInTheDocument();
    expect(screen.queryByRole('button',{name:'Open preparation'})).not.toBeInTheDocument();
    expect(mock.create).not.toHaveBeenCalled();
  });

  it('creates a preparation plan, verifies readback and never unblocks employment',async()=>{
    mock.read.mockRejectedValueOnce({response:{status:404}})
      .mockResolvedValueOnce(plan);
    mock.create.mockResolvedValue(plan);
    render(<HrOnboardingPreparationWorkspace tenantId="TENANT-HR11" scopeKey="SCOPE-1"/>);
    fireEvent.click(await screen.findByRole('button',{name:'Open preparation'}));
    fireEvent.click(await screen.findByRole('button',{name:'Start preparation'}));
    expect(await screen.findByText(/Preparation plan persisted and verified/)).toBeInTheDocument();
    expect(mock.create).toHaveBeenCalledWith('OFF-HR11',3,'TENANT-HR11','hr11-idempotency-key');
    expect(mock.read).toHaveBeenCalledTimes(2);
    expect(screen.getByText(/Preparation only · Plan revision 1/)).toBeInTheDocument();
    expect(screen.getAllByText(/Blocked — independent verification required/)).toHaveLength(3);
    expect(screen.queryByText(/Employee admitted/)).not.toBeInTheDocument();
  });

  it('records one operational attestation only after a verified plan',async()=>{
    const completed={
      ...plan,revision:2,fingerprint:'b'.repeat(128),
      tasks:{...plan.tasks,EQUIPMENT_READINESS:'CONFIRMED'},
    };
    mock.read.mockResolvedValueOnce(plan).mockResolvedValueOnce(completed);
    mock.confirm.mockResolvedValue(completed);
    render(<HrOnboardingPreparationWorkspace tenantId="TENANT-HR11" scopeKey="SCOPE-1"/>);
    fireEvent.click(await screen.findByRole('button',{name:'Open preparation'}));
    expect(await screen.findByText(/Verified preparation record/)).toBeInTheDocument();
    fireEvent.change(screen.getByRole('combobox',{name:'Preparation task'}),{
      target:{value:'EQUIPMENT_READINESS'},
    });
    fireEvent.change(screen.getByRole('textbox',{name:'Operator attestation reason'}),{
      target:{value:'Ready for assigned workspace'},
    });
    fireEvent.click(screen.getByRole('button',{name:'Confirm preparation task'}));
    expect(await screen.findByText(/Operational task persisted and verified/)).toBeInTheDocument();
    expect(mock.confirm).toHaveBeenCalledWith(
      'OFF-HR11','EQUIPMENT_READINESS',1,'Ready for assigned workspace',
      'TENANT-HR11','hr11-idempotency-key',
    );
    expect(screen.getByText(/Preparation only · Plan revision 2/)).toBeInTheDocument();
    expect(screen.getAllByText(/Blocked — independent verification required/)).toHaveLength(3);
  });

  it('never reports success when a source receipt disagrees with durable state',async()=>{
    mock.read.mockRejectedValueOnce({response:{status:404}})
      .mockResolvedValueOnce({...plan,fingerprint:'f'.repeat(128)});
    mock.create.mockResolvedValue(plan);
    render(<HrOnboardingPreparationWorkspace tenantId="TENANT-HR11" scopeKey="SCOPE-1"/>);
    fireEvent.click(await screen.findByRole('button',{name:'Open preparation'}));
    fireEvent.click(await screen.findByRole('button',{name:'Start preparation'}));
    expect(await screen.findByText(/source-verified preparation result is unavailable/)).toBeInTheDocument();
    expect(screen.queryByText(/Preparation plan persisted and verified/)).not.toBeInTheDocument();
  });
});

/*
 * ARTIFACT: client/src/__tests__/components/hrOnboardingPreparationRuntime.test.jsx
 * VERSION: v1.2.0-ONBOARDING-WORK-CONTINUITY-CERT
 * AUTHORITY BOUNDARY: Mounted UI only; EOS controls all mutations.
 * TENANT POSTURE: Synthetic exact-tenant source and fresh scope.
 * FAIL-CLOSED POSTURE: Unverified receipts and source failures withhold success.
 * FINANCIAL EXECUTION AUTHORITY: None.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
