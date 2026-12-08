/**
 * TITLE: WILSY Candidate Interview Consent Portal UX Tests
 * VERSION: v1.0.0-HR19-CANDIDATE-CONSENT-AUTHENTICATED-UX
 * AUTHORITY: Wilsy OS Core Governance.
 * EPITOME: Verify explicit unchecked candidate opt-in, EOS readback,
 *          denied access and the independently delivered RSVP boundary.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hrCandidateInterviewConsentPortal.test.jsx
 * COLLABORATION / OWNERSHIP: HrCandidateInterviewPortal and candidate EOS routes.
 * CERTIFICATION / UPDATE DATE: 2026-12-08.
 * CHANGELOG: v1.0.0-HR19-CANDIDATE-CONSENT-AUTHENTICATED-UX protects explicit
 *   candidate-only contact choice and source-verified state transitions.
 * COMPLIANCE: AGENTS.md; POPIA section 19; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: Synthetic candidates; no real addresses or tokens.
 * TENANT BOUNDARY: Exact candidate and enrolled tenant assertions.
 * AUTHORITY BOUNDARY: Mocked HTTP cannot grant consent or invitation delivery.
 * FINANCIAL AUTHORITY BOUNDARY: None.
 */
import React from 'react';
import {beforeEach,describe,expect,it,vi} from 'vitest';
import {fireEvent,render,screen,waitFor} from '@testing-library/react';
import HrCandidateInterviewPortal from '../../components/hr/HrCandidateInterviewPortal.jsx';
import api from '../../services/api';

vi.mock('../../services/api',()=>({
  default:{get:vi.fn(),post:vi.fn()},
}));

const tenant='tenant-A';
const candidate='CND-A';
const url=`/hr/hiring/candidate-portal/interviews/candidates/${candidate}/contact-consent`;
const enrollments={tenant_id:tenant,items:[{candidate_id:candidate}]};
const emptyInbox={tenant_id:tenant,candidate_id:candidate,items:[]};
const absent={candidate_id:candidate,status:'NOT_RECORDED',revision:null};
const verified={candidate_id:candidate,status:'OPTED_IN',revision:1,
  consent_reference:'ICS-TEST'};

const mount=()=>render(<HrCandidateInterviewPortal tenantId={tenant}
  principalId="candidate-principal" scopeKey="candidate:tenant-A:1"/>);

describe('candidate interview contact consent',()=>{
  beforeEach(()=>{
    vi.clearAllMocks();
    api.get.mockImplementation(async target=>{
      if(target.endsWith('/interviews/my'))return {data:enrollments};
      if(target.endsWith('/contact-consent'))return {data:absent};
      if(target.endsWith('/invitations'))return {data:emptyInbox};
      throw new Error('Unexpected candidate source');
    });
  });

  it('requires explicit unchecked opt-in, then exact EOS receipt and source readback',async()=>{
    mount();
    const optin=await screen.findByRole('button',{name:'Save my interview contact consent'});
    expect(optin).toBeDisabled();
    const checkbox=screen.getByRole('checkbox',{name:'I agree to interview scheduling contact'});
    expect(checkbox).not.toBeChecked();
    expect(screen.getByText(/separate from offer acceptance, employment and marketing/))
      .toBeInTheDocument();

    api.post.mockResolvedValue({data:verified});
    api.get.mockImplementation(async target=>{
      if(target.endsWith('/interviews/my'))return {data:enrollments};
      if(target.endsWith('/contact-consent'))return {data:verified};
      if(target.endsWith('/invitations'))return {data:emptyInbox};
      throw new Error('Unexpected candidate source');
    });
    fireEvent.click(checkbox);
    expect(optin).toBeEnabled();
    fireEvent.click(optin);
    await waitFor(()=>expect(api.post).toHaveBeenCalledTimes(1));
    expect(api.post.mock.calls[0][0]).toBe(url);
    expect(api.post.mock.calls[0][1]).toEqual({
      consent:true,expected_revision:null,
    });
    expect(api.post.mock.calls[0][2].headers['X-Tenant-ID']).toBe(tenant);
    expect(api.post.mock.calls[0][2].headers['Idempotency-Key']).toBeTruthy();
    expect(await screen.findByText('Your interview contact preference was verified in EOS.'))
      .toBeInTheDocument();
    expect(screen.getByRole('button',{name:'Withdraw interview contact consent'}))
      .toBeInTheDocument();
  });

  it('denied candidate source never exposes consent action',async()=>{
    api.get.mockRejectedValue({response:{status:403}});
    mount();
    expect(await screen.findByRole('alert')).toHaveTextContent(
      'Candidate session not admitted.',
    );
    expect(screen.queryByRole('button',{name:'Save my interview contact consent'}))
      .not.toBeInTheDocument();
    expect(api.post).not.toHaveBeenCalled();
  });

  it('failed EOS opt-in cannot appear as verified consent',async()=>{
    api.post.mockRejectedValue({response:{
      status:409,data:{detail:'INTERVIEW_CONSENT_STALE_REVISION'},
    }});
    mount();
    const optin=await screen.findByRole('button',{name:'Save my interview contact consent'});
    fireEvent.click(screen.getByRole('checkbox',{name:'I agree to interview scheduling contact'}));
    fireEvent.click(optin);
    expect(await screen.findByText('INTERVIEW_CONSENT_STALE_REVISION'))
      .toBeInTheDocument();
    expect(screen.getByText('Interview contact consent is required')).toBeInTheDocument();
    expect(screen.queryByRole('button',{name:'Withdraw interview contact consent'}))
      .not.toBeInTheDocument();
  });

  it('candidate cannot RSVP to a queued or undelivered invitation',async()=>{
    api.get.mockImplementation(async target=>{
      if(target.endsWith('/interviews/my'))return {data:enrollments};
      if(target.endsWith('/contact-consent'))return {data:verified};
      if(target.endsWith('/invitations'))return {data:{
        tenant_id:tenant,candidate_id:candidate,
        items:[{invitation_id:'IVI-TEST',invitation_status:'QUEUED',
          invitation_revision:1,booking:{channel:'VIDEO',interview_type:'STRUCTURED'}}],
      }};
      throw new Error('Unexpected candidate source');
    });
    mount();
    expect(await screen.findByText('Notice queued — not sent')).toBeInTheDocument();
    expect(screen.queryByRole('button',{name:'Confirm attendance'})).not.toBeInTheDocument();
    expect(screen.queryByRole('button',{name:'Decline interview'})).not.toBeInTheDocument();
    expect(api.post).not.toHaveBeenCalled();
  });
});

/* ARTIFACT: client/src/__tests__/components/hrCandidateInterviewConsentPortal.test.jsx
 * VERSION: v1.0.0-HR19-CANDIDATE-CONSENT-AUTHENTICATED-UX
 * AUTHORITY BOUNDARY: Current candidate identity remains EOS-owned; no HR proxy.
 * TENANT POSTURE: Synthetic exact tenant and candidate only.
 * FAIL-CLOSED POSTURE: No consent/RSVP implied without exact source readback.
 * FINANCIAL EXECUTION AUTHORITY: None.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
