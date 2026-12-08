/**
 * TITLE: WILSY Founder HQ HR Engineering Test Execution Acceptance
 * VERSION: v1.1.0-DISPOSABLE-HR-PRACTICE-UX
 * AUTHORITY: Source mocked only; EOS IAM tested independently.
 * CERTIFICATION / UPDATE DATE: 2026-12-08
 */
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import FounderHrEngineeringTests from '../../components/engineering/FounderHrEngineeringTests.jsx';
import api from '../../services/api.js';

vi.mock('../../services/api.js', () => ({
  default: { get:vi.fn(), post:vi.fn() },
}));
const response = (status='IDLE') => ({
  data:{
    catalog:[{id:'hiring-client',label:'Hiring · React UI and consent'}],
    job:{status,results:[],production_certified:false},
    production_certified:false,
  },
});

describe('Founder HQ synthetic HR test control',()=>{
  beforeEach(()=>{vi.resetAllMocks();});
  it('shows the local source gate and never launches without authorization',async()=>{
    api.get.mockRejectedValue({response:{status:403}});
    render(<FounderHrEngineeringTests/>);
    expect(screen.getByRole('heading',{name:'HR practice company · Hire to Exit'})).toBeInTheDocument();
    expect(screen.getByText(/Hire-to-exit business stages/)).toBeInTheDocument();
    expect(await screen.findByRole('alert')).toHaveTextContent(/EOS did not authorize/);
    expect(screen.getByRole('button',{name:'Run HR practice checks'})).toBeDisabled();
    expect(api.post).not.toHaveBeenCalled();
  });
  it('starts only the fixed server HR test action after source readback',async()=>{
    api.get.mockResolvedValue(response());
    api.post.mockResolvedValue({data:{job:{
      id:'ENG-HR-TEST',suite:'HR',status:'RUNNING',
      source_revision:'a'.repeat(40),results:[],production_certified:false,
    },production_certified:false}});
    render(<FounderHrEngineeringTests/>);
    fireEvent.click(await screen.findByRole('button',{name:'Run HR practice checks'}));
    await waitFor(()=>expect(api.post).toHaveBeenCalledWith('/api/engineering/local-tests/hr',{}));
    expect(await screen.findByText(/State: RUNNING/)).toBeInTheDocument();
    expect(screen.getByRole('button',{name:/Practice checks running/})).toBeDisabled();
    expect(screen.getByText(/Production certified: No/)).toBeInTheDocument();
  });
  it('renders actual independent suite results and never invents release approval',async()=>{
    const r=response('FAILED');
    r.data.job.results=[
      {suite:'hiring-client',result:'PASSED',evidence_sha3_512:'a'.repeat(128)},
      {suite:'interview-access',result:'FAILED',evidence_sha3_512:null},
    ];
    api.get.mockResolvedValue(r);
    render(<FounderHrEngineeringTests/>);
    expect(await screen.findByText('Hiring · React UI and consent')).toBeInTheDocument();
    expect(screen.getByLabelText('HR engineering test outcomes')).toBeInTheDocument();
    expect(screen.getByText('FAILED')).toBeInTheDocument();
    expect(screen.getByText(/Production certified: No/)).toBeInTheDocument();
    expect(api.post).not.toHaveBeenCalled();
  });
});
/* ARTIFACT: client/src/__tests__/components/FounderHrEngineeringTests.test.jsx
 * VERSION: v1.1.0-DISPOSABLE-HR-PRACTICE-UX
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
