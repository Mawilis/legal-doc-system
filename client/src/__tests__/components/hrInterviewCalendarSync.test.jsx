/**
 * TITLE: WILSY HR21 Governed Interview Calendar Sync React Acceptance
 * VERSION: v1.2.0-HR21-CONTEXT-FENCED-SYNC-CERT
 * AUTHORITY: Wilsy OS Core Governance
 * EPITOME: Certify source-gated calendar synchronization and exact queue readback.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hrInterviewCalendarSync.test.jsx
 * COLLABORATION / OWNERSHIP: HrInterviewCalendarStatus and hrService.
 * CERTIFICATION / UPDATE DATE: 2026-12-01
 * CHANGELOG: v1.2.0-HR21-CONTEXT-FENCED-SYNC-CERT verifies synchronous double-click command exclusion and stale response isolation after interview scope changes.\n * HISTORICAL CHANGELOG: v1.1.0-HR21-PROVIDER-JOB-RACE-READBACK-CERT verifies queued job may advance before source readback without falsely labeling it missing.\n * HISTORICAL CHANGELOG: v1.0.0-HR21-ACTIONABLE-CALENDAR-SYNC-CERT asserts real own-calendar
 *   selection, current revisions, queued readback and fail-closed access denial.
 * COMPLIANCE: AGENTS.md; POPIA section 19; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: Synthetic references; no OAuth tokens or candidate PII.
 * TENANT BOUNDARY: Exact authenticated principal and interview scope.
 * AUTHORITY BOUNDARY: EOS alone admits and persists event intents.
 * FINANCIAL AUTHORITY BOUNDARY: No monetary execution.
 */
import React from 'react';
import {beforeEach,describe,it,expect,vi} from 'vitest';
import {render,screen,fireEvent,waitFor} from '@testing-library/react';
import HrInterviewCalendarStatus from '../../components/hr/HrInterviewCalendarStatus.jsx';
import * as service from '../../services/hrService.js';

vi.mock('../../services/hrService.js',()=>({
  getHiringInterviewCalendarEvents:vi.fn(),
  listHiringCalendarConnections:vi.fn(),
  queueHiringInterviewCalendarEvent:vi.fn(),
}));
const tenant='TENANT-A';
const candidate='CND-A';
const actor='panel-A';
const interviewId='IVS-'+'A'.repeat(32);
const connectionId='CCN-'+'B'.repeat(32);
const interview={tenant_id:tenant,candidate_id:candidate,
  interview_id:interviewId,revision:2,status:'SCHEDULED',
  booking:{panel_principal_ids:[actor]}};
const own={tenant_id:tenant,principal_id:actor,connection_id:connectionId,
  provider:'GOOGLE',calendar_id:'primary',status:'ACTIVE',revision:3};
const queued={tenant_id:tenant,interview_id:interviewId,interview_revision:2,
  job_id:'JCE-A',revision:1,status:'QUEUED',provider:'GOOGLE',
  provider_event_id:null};

beforeEach(()=>{
  vi.clearAllMocks();
  service.getHiringInterviewCalendarEvents.mockResolvedValue({
    scope:'CURRENT_INTERVIEW_EVENT_JOBS',items:[],has_more:false,limit:20,
  });
  service.listHiringCalendarConnections.mockResolvedValue({
    scope:'OWN_CURRENT_TENANT_CALENDARS',items:[own],has_more:false,limit:20,
  });
});

describe('HR21 source-backed calendar sync action',()=>{
  const mount=(record=interview)=>render(<HrInterviewCalendarStatus
    tenantId={tenant} candidateId={candidate} principalId={actor}
    scopeKey={tenant+':'+actor} interview={record}/>);

  it('queues only from own verified calendar and requires EOS job readback',async()=>{
    service.queueHiringInterviewCalendarEvent.mockResolvedValue(queued);
    service.getHiringInterviewCalendarEvents
      .mockResolvedValueOnce({scope:'CURRENT_INTERVIEW_EVENT_JOBS',
        items:[],has_more:false,limit:20})
      .mockResolvedValueOnce({scope:'CURRENT_INTERVIEW_EVENT_JOBS',
        items:[queued],has_more:false,limit:20});
    mount();
    const action=await screen.findByRole('button',{name:'Synchronize interview calendar'});
    fireEvent.click(action);
    expect(await screen.findByText(/Calendar synchronization recorded in EOS/))
      .toBeInTheDocument();
    expect(await screen.findByText('Awaiting provider sync')).toBeInTheDocument();
    expect(service.queueHiringInterviewCalendarEvent).toHaveBeenCalledTimes(1);
    expect(service.queueHiringInterviewCalendarEvent).toHaveBeenCalledWith(
      candidate,interviewId,{
        expected_interview_revision:2,
        connection_id:connectionId,connection_revision:3,
      },tenant,expect.stringMatching(/^hr21-calendar-[a-f0-9]{32}$/));
    expect(screen.queryByText('Calendar event verified')).not.toBeInTheDocument();
    expect(screen.queryByRole('button',{name:'Synchronize interview calendar'}))
      .not.toBeInTheDocument();
  });

  it('accepts a legitimately advanced job only after authoritative source readback',async()=>{
    const verified={...queued,status:'PROVIDER_VERIFIED',provider_event_id:'event-A',revision:3};
    service.queueHiringInterviewCalendarEvent.mockResolvedValue(queued);
    service.getHiringInterviewCalendarEvents
      .mockResolvedValueOnce({scope:'CURRENT_INTERVIEW_EVENT_JOBS',
        items:[],has_more:false,limit:20})
      .mockResolvedValueOnce({scope:'CURRENT_INTERVIEW_EVENT_JOBS',
        items:[verified],has_more:false,limit:20});
    mount();
    fireEvent.click(await screen.findByRole('button',{name:'Synchronize interview calendar'}));
    expect(await screen.findByText('Calendar event verified')).toBeInTheDocument();
    expect(screen.getByText(/Calendar synchronization recorded in EOS/))
      .toBeInTheDocument();
    expect(screen.getByText(/Provider event verification does not establish candidate invitation/))
      .toBeInTheDocument();
  });

  it('never represents an unverified queue receipt as successful',async()=>{
    service.queueHiringInterviewCalendarEvent.mockResolvedValue(queued);
    service.getHiringInterviewCalendarEvents
      .mockResolvedValueOnce({scope:'CURRENT_INTERVIEW_EVENT_JOBS',
        items:[],has_more:false,limit:20})
      .mockResolvedValueOnce({scope:'CURRENT_INTERVIEW_EVENT_JOBS',
        items:[],has_more:false,limit:20});
    mount();
    fireEvent.click(await screen.findByRole('button',{name:'Synchronize interview calendar'}));
    expect(await screen.findByText(/could not be verified/)).toBeInTheDocument();
    expect(screen.queryByText('Awaiting provider sync')).not.toBeInTheDocument();
  });


  it('does not dispatch twice on synchronous repeated clicks',async()=>{
    let release;
    service.queueHiringInterviewCalendarEvent.mockImplementation(
      ()=>new Promise(resolve=>{release=resolve;}));
    const view=mount();
    const action=await screen.findByRole('button',{name:'Synchronize interview calendar'});
    fireEvent.click(action);
    fireEvent.click(action);
    expect(service.queueHiringInterviewCalendarEvent).toHaveBeenCalledTimes(1);
    release(queued);
    await waitFor(()=>expect(service.getHiringInterviewCalendarEvents)
      .toHaveBeenCalledTimes(2));
    view.unmount();
  });

  it('ignores a calendar receipt from an interview that has changed',async()=>{
    let release;
    service.queueHiringInterviewCalendarEvent.mockImplementation(
      ()=>new Promise(resolve=>{release=resolve;}));
    const view=mount();
    fireEvent.click(await screen.findByRole('button',{name:'Synchronize interview calendar'}));
    view.rerender(<HrInterviewCalendarStatus
      tenantId={tenant} candidateId={candidate} principalId={actor}
      scopeKey={tenant+':'+actor} interview={{...interview,revision:3}}/>);
    await waitFor(()=>expect(screen.getByText(/No calendar provider event is recorded/))
      .toBeInTheDocument());
    release(queued);
    await waitFor(()=>expect(screen.queryByText(/Calendar synchronization recorded in EOS/))
      .not.toBeInTheDocument());
    expect(service.queueHiringInterviewCalendarEvent).toHaveBeenCalledTimes(1);
    view.unmount();
  });

  it('denies synchronization for an unassigned principal or unverified connection',async()=>{
    const other={...interview,booking:{panel_principal_ids:['someone-else']}};
    const view=mount(other);
    expect(await screen.findByText(/No calendar provider event is recorded/))
      .toBeInTheDocument();
    expect(screen.queryByRole('button',{name:'Synchronize interview calendar'}))
      .not.toBeInTheDocument();
    expect(service.listHiringCalendarConnections).not.toHaveBeenCalled();
    view.unmount();
    service.listHiringCalendarConnections.mockRejectedValue({response:{status:403}});
    mount();
    expect(await screen.findByText(/EOS denied calendar connection access/))
      .toBeInTheDocument();
    expect(service.queueHiringInterviewCalendarEvent).not.toHaveBeenCalled();
  });
});

/* ARTIFACT: client/src/__tests__/components/hrInterviewCalendarSync.test.jsx
 * VERSION: v1.2.0-HR21-CONTEXT-FENCED-SYNC-CERT
 * AUTHORITY BOUNDARY: EOS source gates queued synchronization; no provider delivery inference.
 * TENANT POSTURE: Authenticated exact-tenant and panel principal.
 * FAIL-CLOSED POSTURE: No unverified readback or denied connection can queue.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
