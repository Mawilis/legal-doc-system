/**
 * TITLE: WILSY HR21 interview Google Calendar event queue transport
 * VERSION: v1.0.0-HR21-EXPLICIT-EVENT-QUEUE
 * AUTHORITY: Wilsy OS Core Governance
 * EPITOME: Verify the exact-revision Google event queue request and source receipt.
 * SECURITY / PRIVACY POSTURE: Synthetic identifiers only; no OAuth tokens or network.
 * TENANT BOUNDARY: Exact tenant header and source-bound connection.
 * AUTHORITY BOUNDARY: Queue receipt is not provider event verification or invitation delivery.
 */
import {afterEach,describe,it,expect,vi} from 'vitest';
import api from '../../services/api.js';
import {queueHiringInterviewCalendarEvent} from '../../services/hrService.js';

const tenant='TENANT-A';
const candidate='CND-A';
const interview='IVS-'+'A'.repeat(32);
const connection={tenant_id:tenant,principal_id:'principal-A',
  connection_id:'CCN-'+'B'.repeat(32),provider:'GOOGLE',
  status:'ACTIVE',revision:3,calendar_id:'primary'};
const receipt={tenant_id:tenant,job_id:'CJ-'+'C'.repeat(32),
  interview_id:interview,interview_revision:7,connection_id:connection.connection_id,
  connection_revision:3,provider:'GOOGLE',action:'CREATE',
  status:'QUEUED',revision:1};

afterEach(()=>vi.restoreAllMocks());

describe('HR21 Google Calendar event queue transport',()=>{
  it('posts exact interview and active own-connection revisions with idempotency and verifies queued receipt',async()=>{
    const post=vi.spyOn(api,'post').mockResolvedValue({data:receipt});
    const key='hr21-'+'A'.repeat(32)+'-7';
    await expect(queueHiringInterviewCalendarEvent(
      candidate,interview,7,connection,tenant,key,
    )).resolves.toEqual(receipt);
    expect(post).toHaveBeenCalledWith(
      `/hr/hiring/candidates/${candidate}/interviews/${interview}/calendar-events`,
      {expected_interview_revision:7,connection_id:connection.connection_id,
        connection_revision:3},
      {headers:{'X-Tenant-ID':tenant,'Idempotency-Key':key}},
    );
  });

  it('fails closed when the own connection is not active Google consent',async()=>{
    const post=vi.spyOn(api,'post');
    await expect(queueHiringInterviewCalendarEvent(
      candidate,interview,7,{...connection,status:'REVOKED'},tenant,
      'hr21-'+'A'.repeat(32)+'-7',
    )).rejects.toMatchObject({code:'HR_CALENDAR_EVENT_QUEUE_INVALID'});
    expect(post).not.toHaveBeenCalled();
  });

  it('rejects a response that does not prove the exact queued source revision',async()=>{
    vi.spyOn(api,'post').mockResolvedValue({data:{...receipt,interview_revision:6}});
    await expect(queueHiringInterviewCalendarEvent(
      candidate,interview,7,connection,tenant,'hr21-'+'A'.repeat(32)+'-7',
    )).rejects.toMatchObject({code:'HR_CALENDAR_EVENT_QUEUE_UNVERIFIED'});
  });
});
