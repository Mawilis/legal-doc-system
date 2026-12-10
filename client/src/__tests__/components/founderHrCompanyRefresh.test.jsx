/**
 * TITLE: WILSY HQ Company Refresh Interaction Regression
 * VERSION: v1.0.1-NORMALIZED-STATUS-TEXT-CERT
 * AUTHORITY: Frontend regression only; EOS remains authority.
 * EPITOME: Exercise visible checking, duplicate prevention, fail-closed errors,
 * and manual recovery of the actual mounted Headquarters HR component.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/founderHrCompanyRefresh.test.jsx
 * COLLABORATION / OWNERSHIP: HQ Engineering and frontend verification.
 * CERTIFICATION / UPDATE DATE: 2026-12-09
 * CHANGELOG: v1.0.1-NORMALIZED-STATUS-TEXT-CERT matches normalized visible status wording; tests pending and recovered status, disabled mutations and no false readiness.
 * COMPLIANCE: AGENTS.md; WCAG 2.2 AA; POPIA section 19.
 * SECURITY / PRIVACY POSTURE: Mock transport only; no real bearer or personal records.
 * TENANT BOUNDARY: Selected source only.
 * AUTHORITY BOUNDARY: Tests do not grant access or certify business state.
 * FINANCIAL AUTHORITY BOUNDARY: None.
 */
import React from 'react';
import {act, fireEvent, render, screen, waitFor} from '@testing-library/react';
import {beforeEach, describe, expect, it, vi} from 'vitest';
import FounderHrEngineeringTests from '../../components/engineering/FounderHrEngineeringTests.jsx';
import api from '../../services/api.js';

vi.mock('../../services/api.js', () => ({
  default:{get:vi.fn(),post:vi.fn()},
}));

const root='/api/engineering/local-tests/hr';
const company=root+'-company';
const response=status=>({data:{status,production_certified:false}});
const deferred=()=>{
  let resolve,reject;
  const promise=new Promise((yes,no)=>{resolve=yes;reject=no;});
  return {promise,resolve,reject};
};

describe('HQ company refresh feedback',()=>{
  let next;
  beforeEach(()=>{
    vi.clearAllMocks();
    next=()=>Promise.resolve(response('STOPPED'));
    api.get.mockImplementation(route=>{
      if(route===root)return Promise.resolve({data:{catalog:[],job:{status:'IDLE'},production_certified:false}});
      if(route===company)return next();
      throw Error('Unexpected route: '+route);
    });
  });

  it('shows pending feedback immediately, prevents another read or mutation, and reports completion',async()=>{
    render(<FounderHrEngineeringTests/>);
    await screen.findByText('Test company: Stopped');
    const pending=deferred();
    next=()=>pending.promise;
    const count=()=>api.get.mock.calls.filter(([route])=>route===company).length;
    const initialCount=count();
    fireEvent.click(screen.getByRole('button',{name:'Refresh company'}));
    const refreshing=screen.getByRole('button',{name:'Refreshing company…'});
    expect(refreshing).toBeDisabled();
    expect(refreshing).toHaveAttribute('aria-busy','true');
    expect(refreshing.querySelector('[data-company-refresh-spinner]')).not.toBeNull();
    expect(screen.getByText(/Checking existing company…/)).toBeVisible();
    expect(screen.getByRole('button',{name:'Start HR test business'})).toBeDisabled();
    fireEvent.click(refreshing);
    await waitFor(()=>expect(count()).toBe(initialCount+1));
    await act(async()=>pending.resolve(response('STOPPED')));
    expect(await screen.findByRole('button',{name:'Refresh company'})).toBeEnabled();
    expect(screen.getByText(/Status checked/)).toBeVisible();
    expect(count()).toBe(initialCount+1);
    expect(api.post).not.toHaveBeenCalled();
  });

  it('shows unavailable as unavailable and lets the user recover by reading, not starting',async()=>{
    render(<FounderHrEngineeringTests/>);
    await screen.findByText('Test company: Stopped');
    next=()=>Promise.reject(Object.assign(Error('network'),{code:'ERR_NETWORK'}));
    fireEvent.click(screen.getByRole('button',{name:'Refresh company'}));
    const failed=await screen.findByText('Test company: Unavailable');
    expect(failed).toHaveAttribute('data-company-tone','danger');
    expect(screen.getByRole('button',{name:'Start HR test business'})).toBeDisabled();
    expect(screen.getByRole('alert')).toHaveTextContent('Transport unavailable');
    next=()=>Promise.resolve(response('STOPPED'));
    fireEvent.click(screen.getByRole('button',{name:'Refresh company'}));
    await screen.findByText('Test company: Stopped');
    expect(screen.queryByRole('alert')).not.toBeInTheDocument();
    expect(api.post).not.toHaveBeenCalled();
  });
});

/* ARTIFACT: client/src/__tests__/components/founderHrCompanyRefresh.test.jsx
 * VERSION: v1.0.1-NORMALIZED-STATUS-TEXT-CERT
 * AUTHORITY BOUNDARY: Mocked frontend regression, not EOS certification.
 * TENANT POSTURE: No actual records.
 * FAIL-CLOSED POSTURE: A failed read cannot enable launch.
 * FINANCIAL EXECUTION AUTHORITY: None.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
