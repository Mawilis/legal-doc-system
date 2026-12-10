/**
 * TITLE: WILSY HR21 calendar enrollment React acceptance certification
 * VERSION: v1.1.0-GOOGLE-CALLBACK-SESSION-CERT
 * AUTHORITY: Wilsy OS Core Governance
 * EPITOME: Verify own-principal calendar connection work and EOS denial handling.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hrCalendarConnectionEnrollment.test.jsx
 * COLLABORATION / OWNERSHIP: HrCalendarConnectionEnrollment and hrService.
 * CERTIFICATION / UPDATE DATE: 2026-12-01
 * CHANGELOG: v1.0.0-HR21-CALENDAR-ENROLLMENT-UI-CERT tests source read, 403
 *   handling and authenticated revision-fenced disconnection without OAuth tokens.
 * COMPLIANCE: AGENTS.md; WCAG 2.2 AA; POPIA section 19.
 * SECURITY / PRIVACY POSTURE: Synthetic IDs only, no real credentials.
 * TENANT BOUNDARY: Exact authenticated tenant/principal passed to transport.
 * AUTHORITY BOUNDARY: Client cannot grant calendar or HR permissions.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import React from 'react';
import {describe,it,beforeEach,expect,vi} from 'vitest';
import {render,screen,fireEvent,waitFor} from '@testing-library/react';
import HrCalendarConnectionEnrollment from '../../components/hr/HrCalendarConnectionEnrollment.jsx';
import * as service from '../../services/hrService.js';

vi.mock('../../services/hrService.js',()=>({
  beginHiringCalendarAuthorization:vi.fn(),
  completeHiringCalendarAuthorization:vi.fn(),
  listHiringCalendarConnections:vi.fn(),
  revokeHiringCalendarConnection:vi.fn(),
}));

const tenant='TENANT-A';
const actor='principal-A';
const connection={tenant_id:tenant,principal_id:actor,
  connection_id:'CCN-'+'A'.repeat(32),provider:'GOOGLE',
  status:'ACTIVE',revision:1,calendar_id:'primary'};

beforeEach(()=>{
  vi.clearAllMocks();
  window.history.replaceState({},'','/people/overview');
  sessionStorage.clear();
  service.listHiringCalendarConnections.mockResolvedValue({
    scope:'OWN_CURRENT_TENANT_CALENDARS',items:[],limit:20,has_more:false,
  });
});

describe('HR21 calendar enrollment source truth',()=>{
  it('shows verified empty own-principal connections without claiming provider sync',async()=>{
    render(<HrCalendarConnectionEnrollment tenantId={tenant} principalId={actor}/>);
    expect(await screen.findByText(/No active calendar connection verified/))
      .toBeInTheDocument();
    expect(service.listHiringCalendarConnections).toHaveBeenCalledWith(tenant,actor);
    expect(screen.getByText(/Connection consent is not proof of a synchronized event/))
      .toBeInTheDocument();
    expect(screen.getByRole('button',{name:'Connect Google Calendar'}))
      .toBeEnabled();
    expect(screen.getByRole('button',{name:'Microsoft Outlook (deferred)'}))
      .toBeDisabled();
  });

  it('consumes callback state once and completes under the same authenticated WILSY session',async()=>{
    const state='s'.repeat(64),verifier='v'.repeat(64),code='synthetic-google-code';
    sessionStorage.setItem('wilsy.hr21.calendar.oauth.pkce.v1',JSON.stringify({
      tenantId:tenant,principalId:actor,provider:'GOOGLE',state,verifier,
    }));
    window.history.replaceState({},'','/people/overview?state='+state+'&code='+code+'&scope=calendar');
    service.completeHiringCalendarAuthorization.mockResolvedValue(connection);
    service.listHiringCalendarConnections.mockResolvedValue({
      scope:'OWN_CURRENT_TENANT_CALENDARS',items:[connection],limit:20,has_more:false,
    });
    render(<HrCalendarConnectionEnrollment tenantId={tenant} principalId={actor}/>);
    await waitFor(()=>expect(service.completeHiringCalendarAuthorization)
      .toHaveBeenCalledWith('GOOGLE',state,code,verifier,tenant,actor));
    expect(window.location.search).toBe('');
    expect(sessionStorage.getItem('wilsy.hr21.calendar.oauth.pkce.v1')).toBeNull();
    expect(await screen.findByText(/Google Calendar · Connected/)).toBeInTheDocument();
  });

  it('rejects callback state bound to a different tenant without exchanging the code',async()=>{
    sessionStorage.setItem('wilsy.hr21.calendar.oauth.pkce.v1',JSON.stringify({
      tenantId:'TENANT-OTHER',principalId:actor,provider:'GOOGLE',
      state:'s'.repeat(64),verifier:'v'.repeat(64),
    }));
    window.history.replaceState({},'','/people/overview?state='+'s'.repeat(64)+'&code=synthetic-google-code');
    render(<HrCalendarConnectionEnrollment tenantId={tenant} principalId={actor}/>);
    expect(await screen.findByText(/did not match your active WILSY session/)).toBeInTheDocument();
    expect(service.completeHiringCalendarAuthorization).not.toHaveBeenCalled();
    expect(window.location.search).toBe('');
  });

  it('never turns an EOS 403 into an empty calendar register',async()=>{
    service.listHiringCalendarConnections.mockRejectedValue({response:{status:403}});
    render(<HrCalendarConnectionEnrollment tenantId={tenant} principalId={actor}/>);
    expect(await screen.findByText(/EOS denied calendar enrollment/))
      .toBeInTheDocument();
    expect(screen.queryByText(/No active calendar connection verified/))
      .not.toBeInTheDocument();
  });

  it('revokes a real source connection with a revision and verifies new readback',async()=>{
    service.listHiringCalendarConnections
      .mockResolvedValueOnce({items:[connection],limit:20,has_more:false})
      .mockResolvedValueOnce({items:[],limit:20,has_more:false});
    service.revokeHiringCalendarConnection.mockResolvedValue({
      ...connection,status:'REVOKED',revision:2,
    });
    render(<HrCalendarConnectionEnrollment tenantId={tenant} principalId={actor}/>);
    expect(await screen.findByText(/Google Calendar · Connected/))
      .toBeInTheDocument();
    fireEvent.click(screen.getByRole('button',{name:'Disconnect'}));
    await waitFor(()=>expect(service.revokeHiringCalendarConnection)
      .toHaveBeenCalledWith(connection.connection_id,1,tenant,actor));
    expect(await screen.findByText(/No active calendar connection verified/))
      .toBeInTheDocument();
  });
});

/* ARTIFACT: client/src/__tests__/components/hrCalendarConnectionEnrollment.test.jsx
 * VERSION: v1.0.0-HR21-CALENDAR-ENROLLMENT-UI-CERT
 * AUTHORITY BOUNDARY: Only real EOS source and capacity affect state.
 * TENANT POSTURE: Current principal and tenant verified in transport calls.
 * FAIL-CLOSED POSTURE: Denials and outages never synthesize success.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
