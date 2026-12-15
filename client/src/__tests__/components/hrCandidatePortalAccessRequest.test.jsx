/**
 * TITLE: WILSY OS Candidate Portal Access Request UX Certification
 * VERSION: v1.2.0-CANDIDATE-WORKFLOW-CERT
 * CHANGELOG: v1.2.0-CANDIDATE-WORKFLOW-CERT Distinguishes verified requests from unverified activation delivery.
 * AUTHORITY: Wilsy OS Core Governance
 * EPITOME: Guard source-backed HR access setup request and semantic text
 *          without claiming candidate signup, delivery or contact consent.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hrCandidatePortalAccessRequest.test.jsx
 * COLLABORATION / OWNERSHIP: HrInterviewInvitationStatus, hrService EOS adapters.
 * CERTIFICATION / UPDATE DATE: 2026-12-15
 * HISTORICAL CHANGELOG: v1.1.0-ACCESS-FIRST-STATE-CERT verifies portal admission is presented ahead of consent, no inaccessible queue CTA is rendered until admission, and creator-only request remains source authorized.
 * CHANGELOG: v1.0.0-HR19-REQUEST-NO-FAKE-EMAIL certifies missing access,
 *          request-only EOS readback and operator authority.
 * COMPLIANCE: AGENTS.md; Semantic Status Colour Mandate; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: Synthetic candidate and interview only.
 * TENANT BOUNDARY: Exact scoped request assertions.
 * AUTHORITY BOUNDARY: HR never grants consent or issues a candidate credential.
 * FINANCIAL AUTHORITY BOUNDARY: None.
 */
import React from 'react';
import {beforeEach,describe,expect,it,vi} from 'vitest';
import {act,fireEvent,render,screen,waitFor} from '@testing-library/react';
import HrCandidateEnrollment from '../../components/hr/HrCandidateEnrollment.jsx';
import HrInterviewInvitationStatus from '../../components/hr/HrInterviewInvitationStatus.jsx';
import * as hrService from '../../services/hrService';

vi.mock('../../services/hrService',()=>({
  getHiringInterviewInvitation:vi.fn(),
  getHiringInterviewInvitationReadiness:vi.fn(),
  getHiringCandidatePortalAccess:vi.fn(),
  getHiringCandidateEnrollment:vi.fn(),
  requestHiringCandidatePortalAccess:vi.fn(),
  queueHiringInterviewInvitation:vi.fn(),
}));

const receiptId='CPA-'+'A'.repeat(32);
const scope={tenantId:'tenant-A',candidateId:'CND-TEST',
  principalId:'hr-manager',scopeKey:'hr-manager:tenant-A:1',
  interview:{interview_id:'IVS-TEST',revision:2,status:'SCHEDULED',
    created_by_principal_id:'hr-manager'}};
const pending={tenant_id:'tenant-A',candidate_id:'CND-TEST',
  interview_id:'IVS-TEST',interview_revision:2,
  request_status:'NOT_REQUESTED',enrollment_status:'NOT_VERIFIED',
  activation_delivery_status:'NOT_VERIFIED',
  activation_delivery_verified:false,can_request:true,request_id:null};
const requested={...pending,request_status:'REQUESTED',request_id:receiptId,can_request:false};

const setup=()=>{
  hrService.getHiringInterviewInvitation.mockResolvedValue({
    status:'NOT_QUEUED',interview_revision:2,
  });
  hrService.getHiringInterviewInvitationReadiness.mockResolvedValue({
    status:'CANDIDATE_CONSENT_REQUIRED',interview_revision:2,
    can_queue:false,
  });
  hrService.getHiringCandidatePortalAccess.mockResolvedValue(pending);
  hrService.getHiringCandidateEnrollment.mockResolvedValue({step:'PROPOSAL',revision:0,authorized:true});
};

describe('HR candidate access onboarding work',()=>{
  beforeEach(()=>{
    vi.clearAllMocks();
    setup();
  });

  it('prioritizes missing portal access before consent without inventing activation',async()=>{
    render(<HrInterviewInvitationStatus {...scope}/>);
    expect(await screen.findByRole('button',{name:'Request portal access setup'}))
      .toBeEnabled();
    expect(screen.getByText('Candidate portal access required')).toHaveAttribute(
      'data-wilsy-status-family','attention',
    );
    expect(screen.getByText('Candidate portal access not established'))
      .toHaveAttribute('data-wilsy-status-family','attention');
    expect(screen.getByText('Activation email not verified'))
      .toHaveAttribute('data-wilsy-status-family','attention');
    expect(screen.getByText(/Request portal access setup to begin candidate enrollment/))
      .toBeInTheDocument();
    expect(screen.queryByRole('button',{name:/Queue invitation/}))
      .not.toBeInTheDocument();
    expect(hrService.queueHiringInterviewInvitation).not.toHaveBeenCalled();
  });

  it('records only a source-verified access request, not a sent invitation',async()=>{
    hrService.requestHiringCandidatePortalAccess.mockResolvedValue({
      request_id:receiptId,status:'REQUESTED',
    });
    hrService.getHiringCandidatePortalAccess
      .mockResolvedValueOnce(pending).mockResolvedValueOnce(requested);
    render(<HrInterviewInvitationStatus {...scope}/>);
    fireEvent.click(await screen.findByRole('button',{name:'Request portal access setup'}));
    expect(await screen.findByText('Portal access setup requested'))
      .toHaveAttribute('data-wilsy-status-family','success');
    expect(screen.getByText('Open enrollment workflow')).toBeVisible();
    expect(screen.getByText('Activation email not verified'))
      .toHaveAttribute('data-wilsy-status-family','attention');
    expect(screen.queryByRole('button',{name:'Request portal access setup'}))
      .not.toBeInTheDocument();
    expect(hrService.requestHiringCandidatePortalAccess).toHaveBeenCalledTimes(1);
    expect(hrService.queueHiringInterviewInvitation).not.toHaveBeenCalled();
  });

  it('ignores a retired enrollment read after the reviewer starts a decision',async()=>{
    let release;
    const first=new Promise(resolve=>{release=resolve;});
    const review={step:'REVIEW',revision:1,authorized:true};
    hrService.getHiringCandidateEnrollment.mockReturnValueOnce(first).mockResolvedValueOnce(review);
    render(<React.StrictMode><HrCandidateEnrollment tenantId={scope.tenantId}
      candidateId={scope.candidateId} expectedStep="REVIEW"/></React.StrictMode>);
    const decision=await screen.findByRole('combobox');
    fireEvent.change(decision,{target:{value:'APPROVE'}});
    expect(screen.getByLabelText(/Valid until/)).toBeVisible();
    await act(async()=>{release(review);await first;});
    expect(decision).toHaveValue('APPROVE');
    expect(screen.getByLabelText(/Valid until/)).toBeVisible();
  });

  it('cannot request setup as a non-creator principal',async()=>{
    render(<HrInterviewInvitationStatus {...scope} principalId="unrelated-manager"/>);
    expect(await screen.findByRole('button',{name:'Request portal access setup'}))
      .toBeDisabled();
    expect(screen.queryByRole('button',{name:/Queue invitation/}))
      .not.toBeInTheDocument();
    expect(hrService.requestHiringCandidatePortalAccess).not.toHaveBeenCalled();
  });

  it('denied access source cannot offer onboarding or queue actions',async()=>{
    hrService.getHiringCandidatePortalAccess.mockRejectedValue({
      response:{status:403},
    });
    render(<HrInterviewInvitationStatus {...scope}/>);
    expect(await screen.findByText('Invitation access denied'))
      .toHaveAttribute('data-wilsy-status-family','danger');
    expect(screen.queryByRole('button',{name:'Request portal access setup'}))
      .not.toBeInTheDocument();
    expect(hrService.requestHiringCandidatePortalAccess).not.toHaveBeenCalled();
  });
});

/* ARTIFACT: client/src/__tests__/components/hrCandidatePortalAccessRequest.test.jsx
 * VERSION: v1.2.0-CANDIDATE-WORKFLOW-CERT
 * AUTHORITY BOUNDARY: No candidate account, consent or provider delivery can be mocked as live.
 * TENANT POSTURE: Synthetic exact tenant and interview.
 * FAIL-CLOSED POSTURE: Only exact EOS request readback is claimed.
 * FINANCIAL EXECUTION AUTHORITY: None.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
