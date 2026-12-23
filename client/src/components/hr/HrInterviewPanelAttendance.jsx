/**
 * TITLE: WILSY OS Assigned Interviewer Attendance Workbench
 * VERSION: v1.2.0-SINGLE-INTERVIEWER-LANGUAGE
 * AUTHORITY: Wilsy OS Core Governance
 * EPITOME: Let only the authenticated assigned interviewer confirm/decline
 *          and report their own participation for a current EOS session.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/hr/HrInterviewPanelAttendance.jsx
 * COLLABORATION / OWNERSHIP: Candidate-bound Hiring interview workspace and hrService.
 * CERTIFICATION / UPDATE DATE: 2026-12-08
 * CHANGELOG: v1.2.0-SINGLE-INTERVIEWER-LANGUAGE uses singular attendance labels for one assigned interviewer while preserving the authenticated own-principal command and exact-revision readback.
 * CHANGELOG: v1.1.0-HR-ATTENDANCE-SEMANTIC-STATUS enables exact-source
 *            personal attendance action with revision/CAS readback.
 * COMPLIANCE: AGENTS.md; POPIA section 19; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: Opaque principal identifiers only; no applicant contact.
 * TENANT BOUNDARY: Exact session/principal/tenant; stale requests rejected.
 * AUTHORITY BOUNDARY: EOS rechecks principal panel membership and IAM.
 *                     Panel confirmation is not candidate RSVP or physical proof.
 * FINANCIAL AUTHORITY BOUNDARY: No payment or offer finance.
 */
import React, {useEffect, useRef, useState} from 'react';
import * as hrService from '../../services/hrService';

const button = {
  minHeight:38, padding:'7px 11px',border:'1px solid #aac0d8',
  borderRadius:8,background:'#fff',color:'#173c70',fontSize:12,fontWeight:750,
};

/**
 * @description Render exact-source assigned interviewer attendance with own-principal actions.
 * @param {Object} props - Exact tenant, candidate, source interview and session.
 * @returns {React.ReactElement|null} Real operational attendance controls.
 */
export default function HrInterviewPanelAttendance({
  tenantId, candidateId, principalId, scopeKey, interview,
}) {
  const [records,setRecords] = useState([]);
  const [readState,setReadState] = useState('PENDING');
  const [message,setMessage] = useState('');
  const [reason,setReason] = useState('INTERVIEW_AVAILABILITY_CONFIRMED');
  const [busy,setBusy] = useState(false);
  const fence = useRef(0);
  const key = useRef(null);
  const assigned = Boolean(tenantId && candidateId && principalId && scopeKey
    && interview?.interview_id && interview.booking?.panel_principal_ids?.includes(principalId));
  const singleReviewer=(interview?.booking?.panel_principal_ids||[]).length===1;
  const attendance = records.find(row => row.principal_id===principalId
    && row.interview_revision===interview.revision);

  const refresh = async () => {
    if (!assigned) return;
    const generation=fence.current;
    setReadState('PENDING');
    const result=await hrService.getHiringInterviewPanelAttendance(
      candidateId,interview.interview_id,tenantId,
    );
    if (generation!==fence.current) return;
    if (result.interview_revision!==interview.revision) {
      setReadState('UNAVAILABLE');
      setRecords([]);
      setMessage('Interview revision changed. Refresh the interview source.');
      return;
    }
    setRecords(result.items);
    setReadState('VERIFIED');
  };

  useEffect(()=>{
    const generation=++fence.current;
    setRecords([]);
    setReadState('PENDING');
    setMessage('');
    key.current=null;
    if (assigned) {
      hrService.getHiringInterviewPanelAttendance(
        candidateId,interview.interview_id,tenantId,
      ).then(result=>{
        if (generation!==fence.current) return;
        if (result.interview_revision!==interview.revision) {
          setReadState('UNAVAILABLE');
          setMessage('Interview revision changed. Refresh appointment.');
          return;
        }
        setRecords(result.items);
        setReadState('VERIFIED');
      }).catch(error=>{
        if (generation!==fence.current) return;
        setReadState(error?.response?.status===403?'DENIED':'UNAVAILABLE');
      });
    }
    return ()=>{fence.current+=1;};
  },[assigned,candidateId,tenantId,principalId,scopeKey,interview?.interview_id,interview?.revision]);

  if (!assigned) return null;
  const options = !attendance ? ['CONFIRMED','DECLINED']
    : attendance.status==='CONFIRMED' && interview.status==='IN_PROGRESS'
      ? ['ATTENDED','DECLINED','NO_SHOW']
      : attendance.status==='CONFIRMED' ? ['DECLINED'] : [];

  const act = async target => {
    if (busy||readState!=='VERIFIED'||!reason.trim()) return;
    const generation=fence.current;
    setBusy(true);
    setMessage('');
    try {
      if (!key.current) key.current=crypto.randomUUID();
      const receipt=await hrService.acknowledgeHiringInterviewPanelAttendance(
        candidateId,interview.interview_id,{
          expected_interview_revision:interview.revision,
          expected_attendance_revision:attendance?.revision ?? null,
          status:target,reason_code:reason,
        },tenantId,key.current,
      );
      if (generation!==fence.current) return;
      const verified=await hrService.getHiringInterviewPanelAttendance(
        candidateId,interview.interview_id,tenantId,
      );
      if (generation!==fence.current) return;
      const stored=verified.items.find(row=>row.principal_id===principalId
        && row.status===target && row.revision===receipt?.revision
        && row.interview_revision===interview.revision
        && row.updated_at===receipt.updated_at);
      if (!stored || verified.interview_revision!==interview.revision)
        throw new Error('Panel attendance has not passed EOS readback.');
      setRecords(verified.items);
      setReadState('VERIFIED');
      setMessage(singleReviewer
        ?'My interviewer attendance response persisted in EOS.'
        :'My panel attendance response persisted in EOS.');
      key.current=null;
    } catch(error) {
      if (generation===fence.current) setMessage(
        error?.response?.data?.detail || error?.message || 'Attendance command was not verified.',
      );
    } finally {
      if (generation===fence.current) setBusy(false);
    }
  };

  const attendanceVerified=readState==='VERIFIED'
    && ['CONFIRMED','ATTENDED'].includes(attendance?.status);
  const attendanceException=readState==='DENIED'||readState==='UNAVAILABLE'
    || ['DECLINED','ABSENT'].includes(attendance?.status);
  const attendanceTone=attendanceException
    ? {background:'#fef2f2',border:'#b91c1c',color:'#991b1b'}
    : attendanceVerified
      ? {background:'#ecfdf3',border:'#15803d',color:'#14532d'}
      : {background:'#fffbeb',border:'#a16207',color:'#713f12'};
  return <section aria-label={singleReviewer?'My interviewer attendance':'My interview panel attendance'}
    data-wilsy-panel-attendance-tone={attendanceException?'exception':attendanceVerified?'verified':'action-required'}
    style={{gridColumn:'1 / -1',marginTop:8,padding:12,borderRadius:9,
      border:'1px solid '+attendanceTone.border,background:attendanceTone.background,
      color:attendanceTone.color,WebkitTextFillColor:attendanceTone.color,
      display:'grid',gap:8}}>
    <div style={{display:'flex',gap:10,justifyContent:'space-between',flexWrap:'wrap'}}>
      <strong style={{color:attendanceTone.color,WebkitTextFillColor:attendanceTone.color,
        fontSize:14}}>{singleReviewer?'My interviewer participation':'My panel participation'} · {attendanceException?'Attention required'
        :attendanceVerified?'Verified':'Response needed'}</strong>
      <span style={{fontSize:12,color:attendance?.status==='CONFIRMED'||attendance?.status==='ATTENDED'
        ?'#166534':readState==='DENIED'||readState==='UNAVAILABLE'?'#991b1b':'#92400e'}}>
        {readState==='PENDING'?'Checking own participation…'
          :readState==='DENIED'?'Denied'
          :readState==='UNAVAILABLE'?'Source unavailable'
          :attendance?.status||'Awaiting your reply'}
      </span>
    </div>
    {readState==='VERIFIED'&&options.length>0&&
      <>
        <label style={{fontSize:12,color:'#173c58'}}>Action basis
          <select value={reason} onChange={event=>{setReason(event.target.value);key.current=null;}}
            style={{...button,display:'block',maxWidth:320}}>
            <option value="INTERVIEW_AVAILABILITY_CONFIRMED">Availability confirmed</option>
            <option value="INTERVIEW_UNAVAILABLE">Unavailable for interview</option>
            <option value="INTERVIEW_PARTICIPATED">Participated in session</option>
            <option value="INTERVIEW_ABSENT">Absent from session</option>
          </select>
        </label>
        <div style={{display:'flex',gap:7,flexWrap:'wrap'}}>
          {options.map(status=><button key={status} type="button" style={button}
            disabled={busy} onClick={()=>void act(status)}>
            {status==='CONFIRMED'?'Confirm participation':status==='DECLINED'
              ?'Decline participation':status==='ATTENDED'?'Record my attendance':'Record my absence'}
          </button>)}
        </div>
      </>}
    {message&&<p role="status" style={{fontSize:12,color:'#173c58'}}>{message}</p>}
    {readState==='VERIFIED'&&<button type="button" disabled={busy} style={{...button,justifySelf:'start'}}
      onClick={()=>{void refresh().catch(()=>setReadState('UNAVAILABLE'));}}>Refresh attendance</button>}
    <p style={{fontSize:11,color:'#526780'}}>{singleReviewer
      ?'Only the assigned interviewer can respond from their signed-in identity. This is not the candidate’s RSVP or independent proof of physical presence.'
      :'Only your signed-in panel identity can respond. This is not the candidate’s RSVP or independent proof of physical presence.'}</p>
  </section>;
}

/* ARTIFACT: client/src/components/hr/HrInterviewPanelAttendance.jsx
 * VERSION: v1.1.0-HR-ATTENDANCE-SEMANTIC-STATUS
 * AUTHORITY BOUNDARY: EOS independently authorizes panel self-reply.
 * TENANT POSTURE: Exact authenticated current interview/candidate scope.
 * FAIL-CLOSED POSTURE: No unverified consent, delivery or attendance.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
