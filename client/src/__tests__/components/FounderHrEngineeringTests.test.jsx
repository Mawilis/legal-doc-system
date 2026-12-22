/**
 * TITLE: WILSY Founder HQ Operated HR Practice Company Acceptance
 * VERSION: v1.13.0-RECOVERY-SEMANTIC-RECEIPT-CERT
 * AUTHORITY: UI test doubles only; EOS enforces current Founder IAM.
 * EPITOME: Founder operates a separate-origin real HR application within HQ;
 * source tests remain independent and cannot represent production admission.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/FounderHrEngineeringTests.test.jsx
 * COLLABORATION / OWNERSHIP: Engineering verification and client tests.
 * SECURITY / PRIVACY POSTURE: Mock API and synthetic data only.
 * TENANT BOUNDARY: No real tenant or production operations.
 * AUTHORITY BOUNDARY: Test assertions grant no EOS authority.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 * CERTIFICATION / UPDATE DATE: 2026-12-16
 * CHANGELOG: v1.11.0-CANONICAL-CLIENT-ROUTES aligns test transport doubles with the axios `/api` base URL so Engineering local-test paths cannot regress to `/api/api`.
 * CHANGELOG: v1.13.0-RECOVERY-SEMANTIC-RECEIPT-CERT verifies success/attention tones and removal of obsolete approval form.
 * HISTORICAL CHANGELOG: v1.12.0-RECOVERY-FAILURE-ACCESS-CERT verifies persistent recovery visibility, bounded failure and retry, exact-source approval gating and explicit Founder decision submission.
 * HISTORICAL CHANGELOG: v1.10.0-MANUAL-REFRESH-READBACK-CERT verifies pending, validated readback, failure and independence from practice readiness for both refresh controls.
 * HISTORICAL CHANGELOG: v1.9.1-SOURCE-DIRTY-RECOVERY-CERT verifies exact source-integrity recovery guidance and no false active-session claim.
 * HISTORICAL CHANGELOG: v1.9.0-COMPACT-PRACTICE-UI-CERT verifies sentence-case runtime labels, equal minimum control heights, restored default and collapsed secondary evidence while retaining independent EOS denial and lifecycle assertions.
 * HISTORICAL CHANGELOG: v1.8.0-PLATFORM-GIT-UI-CERT verifies exact local/public Git observation and focused practice surface without claiming execution authority.
 * HISTORICAL CHANGELOG: v1.7.0-PLATFORM-VERIFICATION-CATALOGUE proves non-HR selection through the platform endpoint.
 * HISTORICAL CHANGELOG: v1.6.1-RESULT-SCOPE-CERT scopes the original failure assertion to the actual evidence results rather than the now-visible scenario catalogue option.
 * HISTORICAL CHANGELOG: v1.6.0-VERIFIED-PRACTICE-PROFILES verifies selection of the fixed persistent profile and the exact selected-suite request.
 * CHANGELOG: v1.9.0-COMPACT-PRACTICE-UI-CERT covers safe diagnostic text and idempotent status reconciliation.
 * COMPLIANCE: WCAG 2.2 AA; POPIA section 19.
 * SECURITY: Test tokens are synthetic; no actual browser/evidence service invoked.
 */
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { render, screen, fireEvent, waitFor, within } from '@testing-library/react';
import FounderHrEngineeringTests from '../../components/engineering/FounderHrEngineeringTests.jsx';
import api from '../../services/api.js';

vi.mock('../../services/api.js', () => ({
  default: { get:vi.fn(), post:vi.fn() },
}));

const COMPANY = '/engineering/local-tests/hr-company';
const SOURCE = '/engineering/local-tests/hr';
const RECOVERY_PATH = COMPANY+'/applicant-profile-recovery';
const expectNoPracticeMutation = () => expect(api.post.mock.calls.every(([url,body]) =>
  url===RECOVERY_PATH && Object.keys(body||{}).length===0)).toBe(true);
const response = (status='IDLE') => ({
  data: {
    catalog:[{id:'hiring-client',label:'Hiring · React UI and consent'}],
    job:{status,results:[],production_certified:false},
    production_certified:false,
  },
});
const stopped = { data:{status:'STOPPED',production_certified:false} };
const recoveryProposal = {data:{
  schema:'WILSY-HR-APPLICANT-CUSTODY-RECOVERY/V1',status:'ORIGINAL_CUSTODY_UNAVAILABLE',
  production_certified:false,source_binding_verified:true,custody_failure_code:'APPLICANT_ISOLATED_KEY_UNAVAILABLE',
  original:{tenant_id:'browser-tenant-'+'a'.repeat(32),database_name:'wilsy_l8_8m_r3_engineering_ac76fab9213f0b8ac5ac',
    candidate_id:'CND-'+'A'.repeat(32),candidate_stage:'INTERVIEW',candidate_revision:3,
    ciphertext_sha3_512:'f'.repeat(128),decryption_verified:false},
}};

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
    expectNoPracticeMutation();
  });

  it('keeps failed recovery proposal visible with bounded EOS guidance and retry',async()=>{
    api.post.mockRejectedValueOnce({response:{status:503,data:{detail:'ENGINEERING_SYNTHETIC_RECOVERY_SOURCE_UNAVAILABLE'}}});
    render(<FounderHrEngineeringTests/>);
    const section=await screen.findByTestId('applicant-custody-recovery');
    expect(section).toBeInTheDocument();
    expect(within(section).getByText('Applicant custody recovery · open only when needed')).toBeVisible();
    expect(section.tagName.toLowerCase()).toBe('details');
    expect(section.open).toBe(false);
    expect(await screen.findByTestId('applicant-recovery-error')).toHaveTextContent('EOS code: ENGINEERING_SYNTHETIC_RECOVERY_SOURCE_UNAVAILABLE');
    expect(screen.getByTestId('refresh-applicant-recovery')).toBeEnabled();
    api.post.mockResolvedValueOnce(recoveryProposal);
    fireEvent.click(screen.getByTestId('refresh-applicant-recovery'));
    expect(await screen.findByTestId('applicant-recovery-custody-failure')).toHaveTextContent('APPLICANT_ISOLATED_KEY_UNAVAILABLE');
    expect(screen.getByTestId('approve-applicant-custody-recovery')).toBeDisabled();
  });

  it('enables recovery only after exact source binding, required fields and reason are present',async()=>{
    api.post.mockImplementation((url,body)=>{
      if(url===COMPANY+'/applicant-profile-recovery'&&Object.keys(body||{}).length===0)return Promise.resolve(recoveryProposal);
      if(url===COMPANY+'/applicant-profile-recovery'&&body?.decision==='APPROVE')return Promise.resolve({data:{
        status:'SYNTHETIC_REPLACEMENT_AND_REBIND_VERIFIED',production_certified:false,
        replacement_created:true,candidate_rebound:true,replacement_profile_reference:'PROFILE-SYNTHETIC-1',
        candidate_revision_after:4,interview_reconciliation_required:true,
      }});
      return Promise.resolve(response());
    });
    render(<FounderHrEngineeringTests/>);
    const approve=await screen.findByTestId('approve-applicant-custody-recovery');
    expect(approve).toBeDisabled();
    fireEvent.change(screen.getByLabelText('Synthetic given name *'),{target:{value:'Synthetic'}});
    fireEvent.change(screen.getByLabelText('Synthetic family name *'),{target:{value:'Candidate'}});
    fireEvent.change(screen.getByLabelText('Synthetic email *'),{target:{value:'synthetic@example.invalid'}});
    fireEvent.change(screen.getByLabelText('Founder recovery reason *'),{target:{value:'Authorized isolated practice recovery.'}});
    expect(approve).toBeEnabled();
    fireEvent.click(approve);
    await waitFor(()=>expect(api.post).toHaveBeenCalledWith(COMPANY+'/applicant-profile-recovery',expect.objectContaining({
      decision:'APPROVE',expected_candidate_revision:3,expected_custody_fingerprint:'f'.repeat(128),
      reason:'Authorized isolated practice recovery.',
    })));
    const recoveryDisclosure=screen.getByTestId('applicant-custody-recovery');
    fireEvent.click(within(recoveryDisclosure).getByText('Applicant custody recovery · open only when needed'));
    const receipt=await screen.findByText(/New encrypted synthetic profile and candidate rebind verified/);
    expect(receipt).toBeVisible();
    expect(receipt).toHaveAttribute('data-recovery-tone','success');
    expect(screen.getByText('Synthetic replacement verified')).toHaveAttribute('data-recovery-tone','success');
    expect(screen.getByText(/Interview reconciliation is required/)).toHaveAttribute('data-recovery-tone','attention');
    expect(screen.queryByTestId('approve-applicant-custody-recovery')).toBeNull();
    expect(screen.queryByLabelText('Synthetic given name *')).toBeNull();
  });

  it('never enables approval for an unverified or cross-database proposal',async()=>{
    api.post.mockResolvedValueOnce({data:{...recoveryProposal.data,source_binding_verified:false,
      original:{...recoveryProposal.data.original,database_name:'unrelated-database'}}});
    render(<FounderHrEngineeringTests/>);
    expect(await screen.findByTestId('applicant-recovery-error')).toHaveTextContent('ENGINEERING_RECOVERY_SOURCE_UNVERIFIED');
    const recoveryDisclosure=screen.getByTestId('applicant-custody-recovery');
    expect(recoveryDisclosure).toBeInTheDocument();
    expect(within(recoveryDisclosure).getByText('Applicant custody recovery · open only when needed')).toBeVisible();
    expect(screen.queryByTestId('approve-applicant-custody-recovery')).toBeNull();
    expect(screen.getByTestId('refresh-applicant-recovery')).toBeEnabled();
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
    expectNoPracticeMutation();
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
    expectNoPracticeMutation();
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
    expectNoPracticeMutation();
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

  it('observes exact Git source and preserves practice profile when changing work areas',async()=>{
    const props={allComponents:true,tenantId:'TENANT-A',principalId:'OWNER-A'};
    const git={data:{schema:'WILSY-LOCAL-ENGINEERING-GIT/V1',tenant_id:props.tenantId,
      principal_id:props.principalId,repository:'Mawilis/legal-doc-system',execution_authorized:false,
      production_certified:false,local:{head_sha:'a'.repeat(40),branch:'eos/test',tracked_clean:true},
      public_github:{state:'OBSERVED',remote_head_sha:'a'.repeat(40),runs:[{id:12,name:'CI',
        head_sha:'a'.repeat(40),status:'completed',conclusion:'success'}],observed_at:'2026-12-14T00:00:00Z'}}};
    api.get.mockImplementation(url=>Promise.resolve(url===COMPANY?stopped:url.endsWith('/git')?git:response()));
    const view=render(<FounderHrEngineeringTests {...props} area="practice"/>);
    const profile=await screen.findByLabelText('Practice environment');
    await waitFor(()=>expect(profile).toBeEnabled());
    fireEvent.change(profile,{target:{value:'durable'}});
    view.rerender(<FounderHrEngineeringTests {...props} area="verification"/>);
    expect(screen.queryByRole('heading',{name:'HR test business · Hire to Exit'})).toBeNull();
    fireEvent.click(screen.getByRole('button',{name:'Inspect Git & CI'}));
    expect(await screen.findByText('Tracked files clean')).toBeTruthy();
    expect(screen.getByRole('link',{name:'CI'})).toHaveAttribute('href','https://github.com/Mawilis/legal-doc-system/actions/runs/12');
    view.rerender(<FounderHrEngineeringTests {...props} area="practice"/>);
    expect(screen.getByLabelText('Practice environment')).toHaveValue('durable');
    expectNoPracticeMutation();
  });

  it('executes a non-HR component from the platform catalogue', async()=>{
    const platform='/engineering/local-tests/verification';
    const result=response();
    result.data.catalog=[{id:'pos-operations',label:'Point of sale',kind:'SOURCE'}];
    api.get.mockImplementation(url=>Promise.resolve(url===COMPANY?stopped:result));
    api.post.mockResolvedValue({data:{job:{id:'ENG-PLATFORM-TEST',suite:'pos-operations',
      status:'RUNNING',results:[],production_certified:false},production_certified:false}});
    render(<FounderHrEngineeringTests allComponents/>);
    const select=await screen.findByRole('combobox',{name:'Verification scenario'});
    await waitFor(()=>expect(select).toBeEnabled());
    fireEvent.change(select,{target:{value:'pos-operations'}});
    fireEvent.click(screen.getByRole('button',{name:'Run selected check'}));
    await waitFor(()=>expect(api.post).toHaveBeenCalledWith(platform+'?suite=pos-operations',{}));
    expect(api.get).toHaveBeenCalledWith(platform);
  });

  it('runs only the selected source verification check', async()=>{
    api.post.mockResolvedValue({data:{job:{id:'ENG-HR-SELECTED',suite:'hiring-client',
      status:'RUNNING',source_revision:'a'.repeat(40),results:[],production_certified:false},
      production_certified:false}});
    render(<FounderHrEngineeringTests/>);
    fireEvent.click(screen.getByText('Automated HR source and browser checks'));
    const select=await screen.findByRole('combobox',{name:'Verification scenario'});
    await waitFor(()=>expect(select).toBeEnabled());
    fireEvent.change(select,{target:{value:'hiring-client'}});
    fireEvent.click(screen.getByRole('button',{name:'Run selected check'}));
    await waitFor(()=>expect(api.post).toHaveBeenCalledWith(SOURCE+'?suite=hiring-client',{}));
    expect(await screen.findByText(/State: RUNNING/)).toBeInTheDocument();
  });

  it('shows manual company refresh pending, verified readback and failure independently of runtime status',async()=>{
    render(<FounderHrEngineeringTests allComponents area="practice"/>);
    await screen.findByText('Test company: Stopped');
    let resolveRead;
    api.get.mockImplementationOnce(()=>new Promise(resolve=>{resolveRead=resolve;}));
    fireEvent.click(screen.getByRole('button',{name:'Refresh company'}));
    expect(screen.getByRole('button',{name:'Refreshing company…'})).toBeDisabled();
    expect(screen.getByText('Reading company state…')).toBeVisible();
    resolveRead({data:{status:'FAILED',failure_code:'HR_STORAGE_STOPPED',production_certified:false}});
    expect(await screen.findByText('Company state refreshed')).toBeVisible();
    expect(screen.getByText('Test company: Failed')).toBeVisible();
    api.get.mockRejectedValueOnce({response:{status:503}});
    fireEvent.click(screen.getByRole('button',{name:'Refresh company'}));
    expect(await screen.findByText('Refresh failed')).toBeVisible();
    expect(screen.queryByText('Company state refreshed')).toBeNull();
    expectNoPracticeMutation();
  });

  it('shows source refresh pending and only confirms a verified evidence response',async()=>{
    render(<FounderHrEngineeringTests/>);
    fireEvent.click(screen.getByText('Automated HR source and browser checks'));
    await waitFor(()=>expect(screen.getByRole('button',{name:'Run HR practice checks'})).toBeEnabled());
    let resolveRead;
    api.get.mockImplementationOnce(()=>new Promise(resolve=>{resolveRead=resolve;}));
    fireEvent.click(screen.getByRole('button',{name:'Refresh tests'}));
    expect(screen.getByRole('button',{name:'Refreshing tests…'})).toBeDisabled();
    expect(screen.getByText('Reading test evidence…')).toBeVisible();
    resolveRead(response());
    expect(await screen.findByText('Test evidence refreshed')).toBeVisible();
    api.get.mockResolvedValueOnce({data:{production_certified:true}});
    fireEvent.click(screen.getByRole('button',{name:'Refresh tests'}));
    expect(await screen.findByText('Refresh failed')).toBeVisible();
    expect(screen.queryByText('Test evidence refreshed')).toBeNull();
    expectNoPracticeMutation();
  });

  it('keeps the restored environment action-first and secondary evidence collapsed',async()=>{
    render(<FounderHrEngineeringTests allComponents area="practice"/>);
    const status=await screen.findByText('Test company: Stopped');
    expect(status).toHaveAttribute('data-engineering-result-state','STOPPED');
    expect(status.closest('[role="status"]')).toBeTruthy();
    const profile=screen.getByRole('combobox',{name:'Practice environment'});
    expect(profile).toHaveValue('restored');
    expect(profile).toBeEnabled();
    const start=screen.getByRole('button',{name:'Start HR test business'});
    const refresh=screen.getByRole('button',{name:'Refresh company'});
    expect(start).toBeEnabled();
    expect(start.style.minHeight).toBe(profile.style.minHeight);
    expect(refresh.style.minHeight).toBe(profile.style.minHeight);
    expect(screen.queryByText('End the runtime before switching environments.')).toBeNull();
    const evidence=screen.getByText('Hire-to-exit journey · evidence requirements').closest('details');
    expect(evidence).not.toHaveAttribute('open');
    expectNoPracticeMutation();
  });

  it('starts the disposable HR business and never sends an arbitrary command', async()=>{
    api.post.mockResolvedValue({data:{status:'STARTING',production_certified:false}});
    render(<FounderHrEngineeringTests/>);
    const start=await screen.findByRole('button',{name:'Start HR test business'});
    await waitFor(()=>expect(start).toBeEnabled());
    fireEvent.click(start);
    await waitFor(()=>expect(api.post).toHaveBeenCalledWith(COMPANY,{}));
    expect(await screen.findByText(/Test company: Starting/)).toBeInTheDocument();
    expect(screen.queryByTitle('Isolated HR practice company - real WILSY People application')).toBeNull();
  });

  it('selects the fixed persistent practice environment without accepting a database URI',async()=>{
    api.post.mockResolvedValue({data:{status:'STARTING',profile:'durable',production_certified:false}});
    render(<FounderHrEngineeringTests/>);
    const select=await screen.findByRole('combobox',{name:'Practice environment'});
    await waitFor(()=>expect(select).toBeEnabled());
    fireEvent.change(select,{target:{value:'durable'}});
    fireEvent.click(screen.getByRole('button',{name:'Start HR test business'}));
    await waitFor(()=>expect(api.post).toHaveBeenCalledWith(COMPANY+'?profile=durable',{}));
    expect(await screen.findByText(/Test company: Starting/)).toBeInTheDocument();
    expect(select).toBeDisabled();
  });

  it('shows a specific storage recovery action without exposing arbitrary logs',async()=>{
    api.get.mockImplementation(url=>Promise.resolve(url===COMPANY?{data:{
      status:'FAILED',failure_code:'HR_STORAGE_STOPPED',exit_code:2,
      raw_log:'never show this confidential log',production_certified:false,
    }}:response()));
    render(<FounderHrEngineeringTests/>);
    expect(await screen.findByText(/durable Mongo container is stopped/)).toBeInTheDocument();
    expect(screen.queryByText(/confidential log/)).toBeNull();
    expect(screen.getByRole('button',{name:'Start HR test business'})).toBeEnabled();
  });

  it('reports uncommitted source as the actual startup blocker while preserving business continuity',async()=>{
    api.post.mockRejectedValue({response:{status:409,data:{detail:'ENGINEERING_SOURCE_TRACKED_CHANGES'}}});
    render(<FounderHrEngineeringTests/>);
    const start=await screen.findByRole('button',{name:'Start HR test business'});
    await waitFor(()=>expect(start).toBeEnabled());fireEvent.click(start);
    expect(await screen.findByText(/Source changes are not committed/)).toBeInTheDocument();
    expect(screen.queryByText(/session already exists/)).toBeNull();
    expect(api.post).toHaveBeenCalledWith(COMPANY,{});
  });

  it('accepts an idempotent stopping response to start instead of reporting a false error',async()=>{
    api.post.mockResolvedValue({data:{status:'STOPPING',production_certified:false}});
    render(<FounderHrEngineeringTests/>);
    const start=await screen.findByRole('button',{name:'Start HR test business'});
    await waitFor(()=>expect(start).toBeEnabled());
    fireEvent.click(start);
    expect(await screen.findByText(/Test company: Stopping/)).toBeInTheDocument();
    expect(screen.queryByText(/EOS did not confirm an isolated/)).toBeNull();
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
    const outcomes=await screen.findByLabelText('HR engineering test outcomes');
    expect(within(outcomes).getByText('Hiring · React UI and consent')).toBeInTheDocument();
    expect(within(outcomes).getByText('PASSED')).toBeInTheDocument();
    expect(within(outcomes).getByText('FAILED')).toBeInTheDocument();
    expectNoPracticeMutation();
  });
});

/* ARTIFACT: client/src/__tests__/components/FounderHrEngineeringTests.test.jsx
 * VERSION: v1.13.0-RECOVERY-SEMANTIC-RECEIPT-CERT
 * AUTHORITY BOUNDARY: Mocked client, no execution authority.
 * TENANT POSTURE: Isolated synthetic actors only.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * FAIL-CLOSED POSTURE: Missing EOS authorization never launches a business.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
