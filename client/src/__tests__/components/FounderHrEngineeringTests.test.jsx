/**
 * TITLE: Founder HR engineering test execution UI contract tests.
 * VERSION: v1.0.2-CANONICAL-TEST-PATH
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/FounderHrEngineeringTests.test.jsx
 * AUTHORITY: Wilsy OS Core Governance.
 * EPITOME: Verify isolated HR practice controls and the exact authenticated
 *          API bridge contract without implying production employee admission.
 * COLLABORATION / OWNERSHIP: FounderHrEngineeringTests.jsx and isolated HR test API.
 * CHANGELOG: v1.0.2-CANONICAL-TEST-PATH records the canonical artifact path after the bridge assertion repair.
 * HISTORICAL CHANGELOG: v1.0.1-EXPLICIT-BRIDGE-CONFIG asserts the explicit bridge config argument.
 * SECURITY / PRIVACY POSTURE: Synthetic disposable identities only; no real candidate PII.
 * TENANT BOUNDARY: Isolated synthetic practice company only.
 * AUTHORITY BOUNDARY: No production IAM, employee admission, or provider authority.
 * FINANCIAL AUTHORITY BOUNDARY: No financial execution or payroll authority.
 */
/**
 * TITLE: WILSY Founder HQ Operated HR Practice Company Acceptance
 * VERSION: v1.3.2-503-AUTHORITY-CAUSE-TEST
 * AUTHORITY: UI test doubles only; EOS enforces current Founder IAM.
 * EPITOME: Founder operates a separate-origin real HR application within HQ;
 * source tests remain independent and cannot represent production admission.
 * ABSOLUTE CANONICAL PATH: client/src/__tests__/components/FounderHrEngineeringTests.test.jsx
 * CERTIFICATION / UPDATE DATE: 2026-12-08
 * COMPLIANCE: WCAG 2.2 AA; POPIA section 19.
 * SECURITY: Test tokens are synthetic; no actual browser/evidence service invoked.
 */
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import FounderHrEngineeringTests from '../../components/engineering/FounderHrEngineeringTests.jsx';
import api from '../../services/api.js';

vi.mock('../../services/api.js', () => ({
  default: { get:vi.fn(), post:vi.fn() },
}));

const COMPANY = '/api/engineering/local-tests/hr-company';
const SOURCE = '/api/engineering/local-tests/hr';
const response = (status='IDLE') => ({
  data: {
    catalog:[{id:'hiring-client',label:'Hiring · React UI and consent'}],
    job:{status,results:[],production_certified:false},
    production_certified:false,
  },
});
const stopped = { data:{status:'STOPPED',production_certified:false} };

describe('Founder HQ HR practice company',()=>{
  beforeEach(()=>{
    vi.resetAllMocks();
    api.get.mockImplementation(url => Promise.resolve(url===COMPANY ? stopped : response()));
  });

  it('shows the business lifecycle and rejects denied EOS authority', async()=>{
    api.get.mockRejectedValue({response:{status:403}});
    render(<FounderHrEngineeringTests/>);
    expect(screen.getByRole('heading',{name:'HR test business · Hire to Exit'})).toBeInTheDocument();
    expect(screen.getByText('Hire-to-exit journey · evidence requirements')).toBeInTheDocument();
    expect((await screen.findAllByRole('alert')).length).toBeGreaterThan(0);
    expect(screen.queryByRole('button',{name:'Start HR test business'})).toBeDisabled();
    fireEvent.click(screen.getByText('Automated HR source and browser checks'));
    expect(screen.getByRole('button',{name:'Run HR practice checks'})).toBeDisabled();
    expect(api.post).not.toHaveBeenCalled();
  });

  it('renders stylesheet rules without literal backslash-n artifacts', async()=>{
    render(<FounderHrEngineeringTests/>);
    const style = document.querySelector('[data-engineering-hr-native] style');
    expect(style).toBeTruthy();
    expect(style.textContent).not.toContain(String.raw`\n`);
    expect(style.textContent).toContain('data-engineering-result-state');
  });

  it('explains unmounted development-only HR company router from actual 404', async()=>{
    api.get.mockImplementation(url => url===COMPANY
      ? Promise.reject({response:{status:404,data:{detail:'Not Found'}}})
      : Promise.resolve(response()));
    render(<FounderHrEngineeringTests/>);
    expect(await screen.findByText(/HTTP 404 · Local HR test-business route is not mounted/)).toBeInTheDocument();
    expect(screen.getByRole('button',{name:'Start HR test business'})).toBeDisabled();
    expect(api.post).not.toHaveBeenCalled();
  });

  it('identifies a governed IAM outage on 503 without blaming the HR runner', async()=>{
    api.get.mockImplementation(url => url===COMPANY
      ? Promise.reject({response:{status:503,data:{
          success:false,error_code:'SERVICE_UNAVAILABLE',
          message:'Authorization authority unavailable.',
        }}})
      : Promise.resolve(response()));
    render(<FounderHrEngineeringTests/>);
    expect(await screen.findByText(/Current tenant IAM\/authorization source is unavailable/)).toBeInTheDocument();
    expect(screen.getByText(/EOS code: SERVICE_UNAVAILABLE/)).toBeInTheDocument();
    expect(screen.getByRole('button',{name:'Start HR test business'})).toBeDisabled();
    expect(api.post).not.toHaveBeenCalled();
  });

  it('reports unavailable local runner source only when EOS says so', async()=>{
    api.get.mockImplementation(url => url===COMPANY
      ? Promise.reject({response:{status:503,data:{detail:'ENGINEERING_RUNNER_UNAVAILABLE'}}})
      : Promise.resolve(response()));
    render(<FounderHrEngineeringTests/>);
    expect(await screen.findByText(/local Engineering runner source is missing/)).toBeInTheDocument();
    expect(screen.getByRole('button',{name:'Start HR test business'})).toBeDisabled();
  });

  it('makes HTTP 403 a distinct IAM failure instead of a fake server outage', async()=>{
    api.get.mockImplementation(url => url===COMPANY
      ? Promise.reject({response:{status:403,data:{detail:'TENANT_AUTHORIZATION_DENIED'}}})
      : Promise.resolve(response()));
    render(<FounderHrEngineeringTests/>);
    expect(await screen.findByText(/HTTP 403 · EOS denied Founder or loopback authority/)).toBeInTheDocument();
    expect(screen.getByRole('button',{name:'Start HR test business'})).toBeDisabled();
    expect(api.post).not.toHaveBeenCalled();
  });

  it('executes allowlisted source checks only through authenticated EOS', async()=>{
    api.post.mockResolvedValue({data:{job:{
      id:'ENG-HR-TEST',suite:'HR',status:'RUNNING',
      source_revision:'a'.repeat(40),results:[],production_certified:false,
    },production_certified:false}});
    render(<FounderHrEngineeringTests/>);
    fireEvent.click(screen.getByText('Automated HR source and browser checks'));
    const runButton=await screen.findByRole('button',{name:'Run HR practice checks'});
    await waitFor(()=>expect(runButton).toBeEnabled());
    fireEvent.click(runButton);
    await waitFor(()=>expect(api.post).toHaveBeenCalledWith(SOURCE,{}));
    expect(await screen.findByText(/State: RUNNING/)).toBeInTheDocument();
    expect(screen.getByRole('button',{name:/Practice checks running/})).toBeDisabled();
    expect(screen.getByText(/Production certified: No/)).toBeInTheDocument();
  });

  it('starts the disposable HR business and never sends an arbitrary command', async()=>{
    api.post.mockResolvedValue({data:{status:'STARTING',production_certified:false}});
    render(<FounderHrEngineeringTests/>);
    const start=await screen.findByRole('button',{name:'Start HR test business'});
    await waitFor(()=>expect(start).toBeEnabled());
    fireEvent.click(start);
    await waitFor(()=>expect(api.post).toHaveBeenCalledWith(COMPANY,{},{}));
    expect(await screen.findByText(/Test company: Preparing/)).toBeInTheDocument();
    expect(screen.queryByTitle('Isolated HR practice company - real WILSY People application')).toBeNull();
  });

  it('embeds separate-origin real People UI with synthetic HR Manager role',async()=>{
    const origin='http://127.0.0.1:58881';
    api.get.mockImplementation(url => {
      if(url===COMPANY) return Promise.resolve({data:{
        status:'READY',origin,roles:['hr_manager','hr_director'],production_certified:false,
      }});
      if(url===COMPANY+'/session/hr_manager') return Promise.resolve({data:{
        role:'hr_manager',origin,token:'synthetic-disposable-access-only',production_certified:false,
      }});
      return Promise.resolve(response());
    });
    render(<FounderHrEngineeringTests/>);
    const frame=await screen.findByTitle('Isolated HR practice company - real WILSY People application');
    expect(frame).toHaveAttribute('src',origin+'/__wilsy_hr_practice');
    expect(screen.getByRole('combobox',{name:/Work capacity/})).toHaveValue('hr_manager');
    expect(screen.getByRole('button',{name:'End test business'})).toBeEnabled();
    expect(screen.getByText(/Production certified: No/)).toBeInTheDocument();
  });

  it('shows actual independent failures instead of pretending HR is certified',async()=>{
    const r=response('FAILED');
    r.data.job.results=[
      {suite:'hiring-client',result:'PASSED',evidence_sha3_512:'a'.repeat(128)},
      {suite:'hr-test-business-browser',result:'FAILED',scope:'ISOLATED_HR_BROWSER_ROUTE_SMOKE_ONLY'},
    ];
    api.get.mockImplementation(url=>Promise.resolve(url===COMPANY?stopped:r));
    render(<FounderHrEngineeringTests/>);
    expect(await screen.findByText('Hiring · React UI and consent')).toBeInTheDocument();
    expect(screen.getByLabelText('HR engineering test outcomes')).toBeInTheDocument();
    expect(screen.getByText('FAILED')).toBeInTheDocument();
    expect(api.post).not.toHaveBeenCalled();
  });
});

/* ARTIFACT: client/src/__tests__/components/FounderHrEngineeringTests.test.jsx
 * VERSION: v1.3.2-503-AUTHORITY-CAUSE-TEST
 * TENANT POSTURE: Isolated synthetic actors only.
 * FAIL-CLOSED POSTURE: Missing EOS authorization never launches a business.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */

/* ARTIFACT: client/src/__tests__/components/FounderHrEngineeringTests.test.jsx
 * VERSION: v1.0.2-CANONICAL-TEST-PATH
 * AUTHORITY BOUNDARY: Synthetic HR practice UI only; no employee admission.
 * TENANT POSTURE: Isolated synthetic practice company only.
 * FAIL-CLOSED POSTURE: Failed API calls and missing evidence remain unverified.
 * FINANCIAL EXECUTION AUTHORITY: No financial execution or payroll authority.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
