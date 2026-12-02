/**
 * TITLE: WILSY HR21 calendar enrollment React acceptance certification
 * VERSION: v1.4.0-HR21-SINGLE-CALENDAR-STATUS-CERT
 * AUTHORITY: Wilsy OS Core Governance
 * EPITOME: Verify own-principal calendar connection work and EOS denial handling.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hrCalendarConnectionEnrollment.test.jsx
 * COLLABORATION / OWNERSHIP: HrCalendarConnectionEnrollment and hrService.
 * CERTIFICATION / UPDATE DATE: 2026-12-01
 * CHANGELOG: v1.4.0-HR21-SINGLE-CALENDAR-STATUS-CERT verifies the single calendar status contains the function label without an unreadable duplicate heading.\n * HISTORICAL CHANGELOG: v1.3.1-HR21-CALENDAR-RENDERED-ERROR-CERT ensures exact denial appears once in expanded control, with no duplicate alert line and stable compact hooks.\n * HISTORICAL CHANGELOG: v1.3.0-HR21-CALENDAR-HEADER-UTILITY-CERT checks collapsed navigation, on-demand provider options and source-backed denied and connected states.\n * HISTORICAL CHANGELOG: v1.2.0-HR21-SEMANTIC-COMPACT-COPY-CERT locks in legible compact consent summary and actionable failed status without implying provider delivery.\n * HISTORICAL CHANGELOG: v1.1.0-HR21-RESTART-SAFE-CALLBACK-CERT exercises one-use provider callbacks across React StrictMode effect restart and source identity mismatch denial.\n * HISTORICAL CHANGELOG: v1.0.0-HR21-CALENDAR-ENROLLMENT-UI-CERT tests source read, 403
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
    expect(await screen.findByText('Calendar · Not connected')).toBeInTheDocument();
    expect(service.listHiringCalendarConnections).toHaveBeenCalledWith(tenant,actor);
    expect(screen.getByText('Calendar · Not connected')).toBeInTheDocument();
    expect(screen.queryByText(/^Calendar$/)).not.toBeInTheDocument();
    expect(screen.queryByText(/Interview invitations and candidate responses/))
      .not.toBeInTheDocument();
    expect(screen.queryByRole('button',{name:'Connect Google Calendar'}))
      .not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button',{name:/^Connect/}));
    expect(screen.getByRole('button',{name:'Connect Google Calendar'}))
      .toBeEnabled();
    expect(screen.getByRole('button',{name:'Connect Microsoft Outlook'}))
      .toBeEnabled();
    expect(screen.queryByText(/Interview invitations and candidate responses/))
      .not.toBeInTheDocument();
  });

  it('never turns an EOS 403 into an empty calendar register',async()=>{
    service.listHiringCalendarConnections.mockRejectedValue({response:{status:403}});
    render(<HrCalendarConnectionEnrollment tenantId={tenant} principalId={actor}/>);
    expect(await screen.findByText('Calendar · Not verified'))
      .toBeInTheDocument();
    expect(screen.queryByRole('alert')).not.toBeInTheDocument();
    expect(document.querySelector('.hr21-calendar-menu')).toBeNull();
    fireEvent.click(screen.getByRole('button',{name:/^Connect/}));
    expect(screen.getByRole('alert')).toHaveTextContent(/EOS denied calendar enrollment/);
    expect(document.querySelectorAll('.hr21-calendar-menu')).toHaveLength(1);
    expect(screen.queryByText(/No active calendar connection verified/))
      .not.toBeInTheDocument();
  });

  it('consumes a matching OAuth code exactly once under StrictMode effect replay',async()=>{
    const state='S'.repeat(50),verifier='V'.repeat(64);
    sessionStorage.setItem('wilsy.hr21.calendar.oauth.pkce.v1',JSON.stringify({
      tenantId:tenant,principalId:actor,provider:'GOOGLE',state,verifier,
    }));
    window.history.replaceState({},'','/people/overview?state='+state+'&code=provider-code-1');
    service.completeHiringCalendarAuthorization.mockResolvedValue(connection);
    service.listHiringCalendarConnections.mockResolvedValue({
      scope:'OWN_CURRENT_TENANT_CALENDARS',items:[connection],
      limit:20,has_more:false,
    });
    render(<React.StrictMode>
      <HrCalendarConnectionEnrollment tenantId={tenant} principalId={actor}/>
    </React.StrictMode>);
    expect(await screen.findByText('Calendar · Google connected')).toBeInTheDocument();
    expect(service.completeHiringCalendarAuthorization).toHaveBeenCalledTimes(1);
    expect(service.completeHiringCalendarAuthorization).toHaveBeenCalledWith(
      'GOOGLE',state,'provider-code-1',verifier,tenant,actor);
    expect(window.location.search).toBe('');
    expect(sessionStorage.getItem('wilsy.hr21.calendar.oauth.pkce.v1')).toBeNull();
  });

  it('denies a callback for another authenticated principal without exchanging a code',async()=>{
    const state='S'.repeat(50);
    sessionStorage.setItem('wilsy.hr21.calendar.oauth.pkce.v1',JSON.stringify({
      tenantId:tenant,principalId:'another-principal',provider:'GOOGLE',
      state,verifier:'V'.repeat(64),
    }));
    window.history.replaceState({},'','/people/overview?state='+state+'&code=provider-code-2');
    render(<HrCalendarConnectionEnrollment tenantId={tenant} principalId={actor}/>);
    expect(await screen.findByText('Calendar · Not verified')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button',{name:/^Connect/}));
    expect(screen.getByText(/did not match your active WILSY session/))
      .toBeInTheDocument();
    expect(service.completeHiringCalendarAuthorization).not.toHaveBeenCalled();
    expect(window.location.search).toBe('');
  });

  it('revokes a real source connection with a revision and verifies new readback',async()=>{
    service.listHiringCalendarConnections
      .mockResolvedValueOnce({items:[connection],limit:20,has_more:false})
      .mockResolvedValueOnce({items:[],limit:20,has_more:false});
    service.revokeHiringCalendarConnection.mockResolvedValue({
      ...connection,status:'REVOKED',revision:2,
    });
    render(<HrCalendarConnectionEnrollment tenantId={tenant} principalId={actor}/>);
    expect(await screen.findByText('Calendar · Google connected')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button',{name:/^Manage/}));
    expect(screen.getByText(/Google Calendar · Connected/)).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button',{name:'Disconnect'}));
    await waitFor(()=>expect(service.revokeHiringCalendarConnection)
      .toHaveBeenCalledWith(connection.connection_id,1,tenant,actor));
    expect(await screen.findByText('Calendar · Not connected')).toBeInTheDocument();
  });
});

/* ARTIFACT: client/src/__tests__/components/hrCalendarConnectionEnrollment.test.jsx
 * VERSION: v1.4.0-HR21-SINGLE-CALENDAR-STATUS-CERT
 * AUTHORITY BOUNDARY: Only real EOS source and capacity affect state.
 * TENANT POSTURE: Current principal and tenant verified in transport calls.
 * FAIL-CLOSED POSTURE: Denials and outages never synthesize success.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
