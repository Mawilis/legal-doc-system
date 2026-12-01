/**
 * TITLE: WILSY OS Task-First Interview Operations Workspace
 * VERSION: v1.11.0-HR20-ACTIONABLE-STANDARDS-READINESS
 * AUTHORITY: Wilsy OS Core Governance
 * EPITOME: Schedule, inspect and manage source-backed interview sessions within
 *          the authenticated Hiring candidate journey; never invent booking truth.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/hr/HrInterviewOperationsWorkspace.jsx
 * COLLABORATION / OWNERSHIP: HrDashboard candidate rows and hrService adapters.
 * CERTIFICATION / UPDATE DATE: 2026-12-01
 * CHANGELOG: v1.11.0-HR20-ACTIONABLE-STANDARDS-READINESS links absent approved interview standards to the governed standards workspace instead of leaving a dead-end scheduler.
 * HISTORICAL CHANGELOG: v1.10.0-HR20-SESSION-FIRST-INTERVIEW-WORKFLOW auto-opens the scheduler when authoritative interview history is empty, and exposes round scoring only after an actual in-progress assigned session.
 * HISTORICAL CHANGELOG: v1.9.0-HR19-APPROVED-COMPETENCY-BOOKING derives interview competencies exclusively from the frozen approved assessment rather than operator-entered codes.
 * HISTORICAL CHANGELOG: v1.8.0-HR19-TIMEZONE-DURATION-SCHEDULER adds duration shortcuts and shows the browser-local scheduling timezone.
 * HISTORICAL CHANGELOG: v1.7.0-HR19-FROZEN-BOOKING-PLAN-SCHEDULE requires a frozen approved plan and source readback.
 * HISTORICAL CHANGELOG: v1.6.0-HR19-CONSENTED-INVITE-QUEUE-UI mounts exact-revision invitation intent and source-truth receipt status without implying email delivery.\n * HISTORICAL CHANGELOG: v1.5.0-HR19-SELF-PANEL-ATTENDANCE-MOUNT embeds self-attested panel confirmation and participation with direct EOS readback, no candidate RSVP claims.\n * HISTORICAL CHANGELOG: v1.4.0-HR19-AUTHORIZED-PANEL-COMPOSER supports source-verified panel principal inputs, non-authorizing suggestions and safely prefilled reschedules.\n * HISTORICAL CHANGELOG: v1.3.0-HR19-SOURCE-PREFILLED-RESCHEDULE prepopulates rescheduling from exact persisted interview booking, retaining user-local time.\n * HISTORICAL CHANGELOG: v1.2.0-HR19-CONFIRMATION-TRUTH labels operator-entered confirmation as internal and never presents it as candidate RSVP.\n * HISTORICAL CHANGELOG: v1.1.0-HR19-SCOPE-SAFE-READBACK rejects stale async pages after tenant/session or candidate switching and discards action keys across distinct commands.\n * HISTORICAL CHANGELOG: v1.0.0-HR19-INTERVIEW-OPERATIONS-WORKSPACE creates an accessible
 *            candidate-bound appointment composer and revision-checked action
 *            register with exact EOS readback, source errors and scope resets.
 * COMPLIANCE: AGENTS.md; POPIA section 19; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: No applicant PII, notes, provider credential,
 *                            notification receipt or invented selection outcome.
 * TENANT BOUNDARY: Every read/command binds the current exact tenant/candidate.
 * AUTHORITY BOUNDARY: UI submits commands; Python EOS authenticates actor,
 *                     candidate, approved requisition and interview lifecycle.
 * FINANCIAL AUTHORITY BOUNDARY: No FTE/offer approval, payment or settlement.
 */
import React, { useEffect, useRef, useState } from 'react';
import * as hrService from '../../services/hrService';
import HrInterviewPanelAttendance from './HrInterviewPanelAttendance.jsx';
import HrInterviewInvitationStatus from './HrInterviewInvitationStatus.jsx';

const ink = '#153654';
const field = {
  minHeight: 40, padding: '8px 10px', border: '1px solid #a9bdd3',
  borderRadius: 8, background: '#fff', color: ink, width: '100%',
};
const button = {
  minHeight: 40, padding: '9px 12px', borderRadius: 8,
  border: '1px solid #b0c5dc', background: '#fff', color: '#143b6a',
  fontSize: 13, fontWeight: 750, cursor: 'pointer',
};
const tones = {
  DRAFT: ['#e2e8f0', '#334155'],
  SCHEDULED: ['#dbeafe', '#1e40af'],
  CONFIRMED: ['#dcfce7', '#166534'],
  IN_PROGRESS: ['#fef3c7', '#92400e'],
  COMPLETED: ['#dcfce7', '#166534'],
  CANCELLED: ['#fee2e2', '#991b1b'],
  NO_SHOW: ['#fee2e2', '#991b1b'],
};
const initialForm = {
  interview_type: 'STRUCTURED', channel: 'VIDEO', location_reference: '',
  starts_at: '', ends_at: '', assessment_plan_id:'', panel_principals: '', competency_codes: 'role_competence,problem_solving,communication,professional_conduct',
};

const localDateTime = value => {
  const parsed = new Date(value);
  if (Number.isNaN(parsed.getTime())) return '';
  return new Date(parsed.getTime() - parsed.getTimezoneOffset() * 60000)
    .toISOString().slice(0, 16);
};

const scheduleDurations = [30, 45, 60, 90];
const browserTimeZone = Intl.DateTimeFormat().resolvedOptions().timeZone || 'Browser local time';

/**
 * @description Derive a local end timestamp from a selected scheduling duration.
 *   This does not assert candidate availability, invitation delivery or acceptance.
 * @param {string} start - Operator-supplied browser-local start.
 * @param {number} minutes - Chosen preset duration.
 * @returns {string} Browser-local datetime string, or empty if invalid.
 */
function endForDuration(start, minutes) {
  if (!start || !scheduleDurations.includes(minutes)) return '';
  const parsed = new Date(start);
  return Number.isNaN(parsed.getTime()) ? '' :
    localDateTime(new Date(parsed.getTime() + minutes * 60000));
}

const validReceipt = (record, tenantId, candidateId, interviewId) =>
  record?.tenant_id === tenantId && record?.candidate_id === candidateId
  && record?.interview_id === interviewId
  && /^IVS-[A-F0-9]{32}$/.test(interviewId || '')
  && Number.isSafeInteger(record.revision) && record.revision > 0;

/**
 * @description Render a candidate-specific real interview scheduling and
 *              state workspace; source mutations are never inferred locally.
 * @param {{tenantId:string,principalId:string,scopeKey:string,
 *   candidate:object,onRecordScorecard?:()=>void,onOpenStandards?:()=>void}} props - Authenticated authority and verified candidate.
 * @returns {React.ReactElement} Bounded, accessible interview work surface.
 */
export default function HrInterviewOperationsWorkspace({
  tenantId, principalId, scopeKey, candidate, onRecordScorecard, onOpenStandards,
}) {
  const [expanded, setExpanded] = useState(false);
  const [records, setRecords] = useState([]);
  const [plans, setPlans] = useState([]);
  const [status, setStatus] = useState('PENDING');
  const [message, setMessage] = useState('');
  const [form, setForm] = useState(initialForm);
  const [busy, setBusy] = useState(false);
  const [activeId, setActiveId] = useState('');
  const [reason, setReason] = useState('');
  const [editMode, setEditMode] = useState(false);
  const fence = useRef(0);
  const commandKey = useRef(null);

  const candidateId = candidate?.candidate_id;
  const allowed = Boolean(tenantId && principalId && scopeKey && candidateId
    && candidate.stage === 'INTERVIEW' && Number.isSafeInteger(candidate.revision)
    && candidate.revision > 0 && candidate.requisition_id);

  useEffect(() => {
    const generation = ++fence.current;
    setRecords([]);
    setPlans([]);
    setMessage('');
    setStatus(allowed ? 'PENDING' : 'BLOCKED');
    setActiveId('');
    setExpanded(false);
    setEditMode(false);
    setForm({...initialForm, panel_principals: principalId || ''});
    commandKey.current = null;
    if (!allowed) return undefined;
    Promise.all([
      hrService.getHiringInterviewSessions(candidateId, tenantId),
      hrService.getHiringInterviewPlans(candidate.requisition_id, tenantId),
    ]).then(([page, plans]) => {
        if (generation !== fence.current) return;
        setRecords(page.items);
        setExpanded(page.items.length===0);
        setPlans(plans.filter(plan => plan.status==='APPROVED'
          && plan.requisition_id===candidate.requisition_id));
        setStatus('VERIFIED');
      })
      .catch(error => {
        if (generation !== fence.current) return;
        setStatus(error?.response?.status === 403 ? 'DENIED' : 'UNAVAILABLE');
        setMessage(error?.response?.status === 403
          ? 'Interview access denied by EOS.'
          : 'Interview register unavailable. No appointment status is inferred.');
      });
    return () => { fence.current += 1; };
  }, [allowed, candidateId, candidate?.revision, tenantId, principalId, scopeKey]);

  const reload = async () => {
    const generation = fence.current;
    const page = await hrService.getHiringInterviewSessions(candidateId, tenantId);
    if (generation !== fence.current) return;
    setRecords(page.items);
    setStatus('VERIFIED');
  };

  const booking = () => {
    const currentPlan=plans.find(row=>row.plan_id===form.assessment_plan_id);
    if(!currentPlan || currentPlan.status!=='APPROVED'){
      throw new Error('Choose an independently approved job assessment plan before booking.');
    }
    const codes = Array.isArray(currentPlan.criteria)
      ? currentPlan.criteria.map(row => row.code) : [];
    if (!codes.length || codes.some(code => typeof code!=='string' || !code.trim())
        || new Set(codes).size !== codes.length) {
      throw new Error('The approved assessment plan has no valid competency definitions.');
    }
    const panel = form.panel_principals.split(',').map(value => value.trim()).filter(Boolean);
    if (!panel.length || panel.length > 12 || panel.length !== new Set(panel).size) {
      throw new Error('Choose 1–12 distinct authorized interviewer principal IDs.');
    }
    if (!form.starts_at || !form.ends_at || !form.location_reference.trim()) {
      throw new Error('Complete the interview date, location and competencies.');
    }
    const start = new Date(form.starts_at);
    const end = new Date(form.ends_at);
    if (Number.isNaN(start.getTime()) || Number.isNaN(end.getTime()) || end <= start) {
      throw new Error('Choose a valid interview start and end.');
    }
    if (start <= new Date()) {
      throw new Error('Choose a future interview start time.');
    }
    return {
      interview_type: form.interview_type, channel: form.channel,
      location_reference: form.location_reference.trim(),
      starts_at: start.toISOString(), ends_at: end.toISOString(),
      panel_principal_ids: panel, competency_codes: codes,
      assessment_plan_id: currentPlan.plan_id,
      assessment_plan_fingerprint: currentPlan.rubric_fingerprint,
    };
  };

  const create = async event => {
    event.preventDefault();
    if (!allowed || busy) return;
    const generation = fence.current;
    setBusy(true);
    setMessage('');
    try {
      if (!commandKey.current) commandKey.current = crypto.randomUUID();
      const proposed = {
        requisition_id: candidate.requisition_id,
        expected_candidate_revision: candidate.revision,
        booking: booking(),
      };
      const saved = await hrService.createHiringInterviewSession(
        candidateId, proposed, tenantId, commandKey.current,
      );
      if (generation !== fence.current) return;
      if (!validReceipt(saved, tenantId, candidateId, saved?.interview_id)) {
        throw new Error('Interview creation receipt did not match this candidate.');
      }
      const proven = await hrService.getHiringInterviewSession(
        candidateId, saved.interview_id, tenantId,
      );
      if (generation !== fence.current) return;
      if (!validReceipt(proven, tenantId, candidateId, saved.interview_id)
          || proven.revision !== saved.revision || proven.status !== 'DRAFT') {
        throw new Error('Interview source readback did not verify the draft.');
      }
      await reload();
      if (generation !== fence.current) return;
      setExpanded(false);
      commandKey.current = null;
      setMessage('Interview draft created and verified in EOS. It is not yet scheduled or sent.');
    } catch (error) {
      if (generation === fence.current) setMessage(
        error?.response?.data?.detail || error?.message || 'Interview command failed.',
      );
    } finally {
      if (generation === fence.current) setBusy(false);
    }
  };

  const transition = async (record, target) => {
    if (busy || !reason.trim() || !validReceipt(record, tenantId, candidateId, record.interview_id)) {
      setMessage('Choose a current interview and enter an action reason.');
      return;
    }
    const generation = fence.current;
    setBusy(true);
    setMessage('');
    try {
      if (!commandKey.current) commandKey.current = crypto.randomUUID();
      const payload = {
        expected_revision: record.revision, target_status: target,
        reason_code: reason.trim(),
        ...(editMode ? {replacement_booking: booking()} : {}),
      };
      const saved = await hrService.transitionHiringInterviewSession(
        candidateId, record.interview_id, payload, tenantId, commandKey.current,
      );
      if (generation !== fence.current) return;
      const proven = await hrService.getHiringInterviewSession(
        candidateId, record.interview_id, tenantId,
      );
      if (generation !== fence.current) return;
      if (!validReceipt(proven, tenantId, candidateId, record.interview_id)
          || proven.revision !== saved?.revision || proven.status !== target) {
        throw new Error('Interview state readback did not verify the command.');
      }
      await reload();
      if (generation !== fence.current) return;
      setReason('');
      setActiveId('');
      setEditMode(false);
      commandKey.current = null;
      setMessage('Interview state verified by exact EOS readback. Invitation delivery remains separate.');
    } catch (error) {
      if (generation === fence.current) setMessage(
        error?.response?.data?.detail || error?.message || 'Interview command failed.',
      );
    } finally {
      if (generation === fence.current) setBusy(false);
    }
  };

  const formFields = (
    <div style={{display:'grid',gridTemplateColumns:'repeat(auto-fit,minmax(200px,1fr))',gap:12}}>
      <label style={{fontSize:13,color:ink}}>Approved interview assessment plan *
        <select required style={field} value={form.assessment_plan_id}
          onChange={e=>{
            const approved=plans.find(plan=>plan.plan_id===e.target.value);
            setForm(v=>({...v,assessment_plan_id:approved?.plan_id||'',
              competency_codes:approved?.criteria?.map(c=>c.code).join(',')||''}));
            commandKey.current=null;
          }}>
          <option value="">Choose independently approved role standard</option>
          {plans.map(plan=><option key={plan.plan_id} value={plan.plan_id}>
            Version {plan.plan_version} · {plan.plan_id}
          </option>)}
        </select>
        {plans.length===0&&<small style={{display:'block',color:'#9a6118'}}>
          Prepare and independently approve the role's interview standards before booking.
        </small>}
      </label>
      <label style={{fontSize:13,color:ink}}>Interview type
        <select style={field} value={form.interview_type}
          onChange={e => setForm(v => ({...v,interview_type:e.target.value}))}>
          <option value="STRUCTURED">Structured interview</option>
          <option value="TECHNICAL">Technical assessment</option>
          <option value="PANEL">Panel interview (single authorized reviewer)</option>
        </select>
      </label>
      <label style={{fontSize:13,color:ink}}>Format
        <select style={field} value={form.channel}
          onChange={e => setForm(v => ({...v,channel:e.target.value}))}>
          <option value="VIDEO">Video</option><option value="PHONE">Phone</option>
          <option value="ONSITE">On-site</option>
        </select>
      </label>
      <div style={{display:'grid',gap:6}}>
        <label htmlFor="wilsy-interview-start" style={{fontSize:13,color:ink}}>Start · {browserTimeZone}</label>
        <input id="wilsy-interview-start" required type="datetime-local" style={field}
          value={form.starts_at}
          onChange={e => {
            const start=e.target.value;
            setForm(v => {
              const priorStart=new Date(v.starts_at);
              const priorEnd=new Date(v.ends_at);
              const previousMinutes=v.starts_at&&v.ends_at
                ? Math.round((priorEnd.getTime()-priorStart.getTime())/60000) : 60;
              const minutes=scheduleDurations.includes(previousMinutes)?previousMinutes:60;
              return {...v,starts_at:start,ends_at:endForDuration(start,minutes)};
            });
            commandKey.current=null;
          }}/>
      </div>
      <div style={{display:'grid',gap:6}}>
        <label htmlFor="wilsy-interview-end" style={{fontSize:13,color:ink}}>End · {browserTimeZone}</label>
        <input id="wilsy-interview-end" required type="datetime-local" style={field}
          value={form.ends_at}
          onChange={e => {setForm(v => ({...v,ends_at:e.target.value}));commandKey.current=null;}}/>
        <div role="group" aria-label="Interview duration" style={{display:'flex',gap:5,flexWrap:'wrap'}}>
          {scheduleDurations.map(minutes=><button type="button" key={minutes}
            disabled={!form.starts_at || busy} style={{...button,minHeight:32,padding:'5px 9px'}}
            onClick={()=>{
              setForm(v=>({...v,ends_at:endForDuration(v.starts_at,minutes)}));
              commandKey.current=null;
            }}>{minutes} min</button>)}
        </div>
      </div>
      <label style={{fontSize:13,color:ink}}>Location or meeting reference (not a secret URL)
        <input required maxLength={180} style={field} value={form.location_reference}
          onChange={e => setForm(v => ({...v,location_reference:e.target.value}))}
          placeholder="Office / approved meeting reference"/>
      </label>
      <label style={{fontSize:13,color:ink}}>Authorized interviewer principal IDs
        <input required style={field} value={form.panel_principals}
          onChange={e => {setForm(v => ({...v,panel_principals:e.target.value}));commandKey.current=null;}}
          placeholder="Principal ID, separated by commas"/>
        <small style={{display:'block',color:'#526780'}}>Each interviewer must have active tenant membership, matching HR capacity and an independently held IAM grant. This field grants no access.</small>
      </label>
      <div style={{display:'grid',gap:5,fontSize:13,color:ink}}>
        <strong style={{color:ink}}>Assessment competencies</strong>
        <span style={{fontSize:13,color:'#405a73'}}>
          {plans.find(plan=>plan.plan_id===form.assessment_plan_id)?.criteria
            ?.map(item=>item.code.replaceAll('_',' ')).join(' · ')
            || 'Choose an approved assessment plan to load the competencies.'}
        </span>
      </div>
    </div>
  );

  if (!allowed) return null;

  return (
    <section aria-label="Interview operations"
      style={{gridColumn:'1 / -1',border:'1px solid #bfd0e2',borderRadius:10,
        padding:14,background:'#f8fbff',display:'grid',gap:12,color:ink}}>
      <div style={{display:'flex',alignItems:'center',justifyContent:'space-between',gap:12,flexWrap:'wrap'}}>
        <div>
          <h3 style={{fontSize:15,fontWeight:800,color:ink}}>Interview operations</h3>
          <p style={{fontSize:12,color:'#4a6078'}}>Book the session, confirm participation, conduct it and then record the outcome. Entering the Interview stage does not create a booking.</p>
        </div>
        <div style={{display:'flex',gap:8,flexWrap:'wrap'}}>
          <button type="button" style={button} disabled={busy}
            onClick={() => {setExpanded(v=>!v);setEditMode(false);setActiveId('');commandKey.current=null;}}>
            {expanded ? 'Close scheduler' : 'Create interview'}
          </button>
          <button type="button" style={button} disabled={busy}
            onClick={() => {setStatus('PENDING');reload().catch(()=>{setStatus('UNAVAILABLE');setMessage('Interview read unavailable.');});}}>
            Refresh interviews
          </button>
        </div>
      </div>
      {status === 'PENDING' && <p role="status">Checking interview register…</p>}
      {status === 'DENIED' && <p role="alert" style={{color:'#991b1b'}}>Interview access denied.</p>}
      {status === 'UNAVAILABLE' && <p role="alert" style={{color:'#991b1b'}}>Interview source unavailable.</p>}
      {message && <p role="status" style={{padding:10,borderRadius:7,background:'#e8eff8',color:'#193653'}}>{message}</p>}
      {expanded && <form onSubmit={create} style={{display:'grid',gap:12}}>
        {formFields}
        <p style={{fontSize:12,color:'#526780'}}>EOS independently verifies each assigned reviewer against current tenant membership, capacity and IAM authority. Booking does not send an invitation.</p>
        <button type="submit" disabled={busy || status !== 'VERIFIED'}
          style={{...button,background:'#173c70',color:'#fff',justifySelf:'start'}}>
          {busy ? 'Saving…' : 'Save interview draft'}
        </button>
      </form>}
      {status === 'VERIFIED' && plans.length===0 && <div role="status" style={{display:'flex',alignItems:'center',gap:9,flexWrap:'wrap',padding:'9px 12px',border:'1px solid #e3c895',borderRadius:8,background:'#fff7e6',color:'#81510c',fontSize:13}}>
          <span>Approved interview standards are required before a booking can be saved.</span>
          {typeof onOpenStandards==='function' && <button type="button" onClick={onOpenStandards}
            style={{...button,minHeight:36,background:'#fff',color:'#153654'}}>Open role interview standards</button>}
        </div>}
       {status === 'VERIFIED' && records.length === 0 &&
        <p role="status" style={{fontSize:13,color:'#92400e',fontWeight:700}}>No interview has been initiated. Complete the scheduler above to save the first governed interview draft.</p>}
      {status === 'VERIFIED' && records.map(record => {
        const pair = tones[record.status] || ['#e2e8f0','#334155'];
        const choices = {
          DRAFT:['SCHEDULED','CANCELLED'],
          SCHEDULED:['CONFIRMED','NO_SHOW','CANCELLED'],
          CONFIRMED:['IN_PROGRESS','NO_SHOW','CANCELLED'],
          IN_PROGRESS:['COMPLETED','CANCELLED'],
        }[record.status] || [];
        return <article key={record.interview_id}
          style={{border:'1px solid #cedbe9',padding:12,borderRadius:8,background:'#fff'}}>
          <div style={{display:'flex',justifyContent:'space-between',gap:8,flexWrap:'wrap'}}>
            <div style={{display:'grid',gap:4}}>
              <strong style={{fontSize:13,color:ink}}>{record.booking?.interview_type || 'Interview'}</strong>
              <span style={{fontSize:12,color:'#526780'}}>
                {new Date(record.booking.starts_at).toLocaleString()} · {record.booking.channel}
              </span>
              <small style={{color:'#526780'}}>Ref {record.interview_id} · Revision {record.revision}</small>
            </div>
            <span style={{background:pair[0],color:pair[1],padding:'5px 9px',
              borderRadius:7,fontWeight:750,fontSize:12,height:'fit-content'}}>
              {record.status === 'CONFIRMED' ? 'Internally confirmed' : record.status.replaceAll('_',' ')}
            </span>
          </div>
          {choices.length > 0 && <div style={{marginTop:10,display:'flex',gap:8,flexWrap:'wrap'}}>
            <button type="button" style={button} disabled={busy}
              onClick={() => {setActiveId(v=>v===record.interview_id?'':record.interview_id);
                setForm({
                  interview_type: record.booking.interview_type || 'STRUCTURED',
                  assessment_plan_id: record.booking.assessment_plan_id || '',
                  channel: record.booking.channel || 'VIDEO',
                  location_reference: record.booking.location_reference || '',
                  starts_at: localDateTime(record.booking.starts_at),
                  ends_at: localDateTime(record.booking.ends_at),
                  panel_principals: Array.isArray(record.booking.panel_principal_ids)
                    ? record.booking.panel_principal_ids.join(',') : '',
                  competency_codes: Array.isArray(record.booking.competency_codes)
                    ? record.booking.competency_codes.join(',') : '',
                });
                setEditMode(false);setReason('');commandKey.current=null;}}>
              Manage interview
            </button>
          </div>}
          {record.status === 'SCHEDULED'&&
            <HrInterviewInvitationStatus key={'invitation:'+record.interview_id+':'+record.revision}
              tenantId={tenantId} candidateId={candidateId}
              principalId={principalId} scopeKey={scopeKey} interview={record}/>}
          {record.status==='IN_PROGRESS' && record.booking?.panel_principal_ids?.includes(principalId)
            && typeof onRecordScorecard==='function' &&
            <button type="button" onClick={onRecordScorecard} style={{...button,marginTop:10}}>
              Record interview scorecard
            </button>}
           {record.booking?.panel_principal_ids?.includes(principalId)
            && ['SCHEDULED','CONFIRMED','IN_PROGRESS'].includes(record.status) &&
            <HrInterviewPanelAttendance key={record.interview_id+':'+record.revision}
              tenantId={tenantId} candidateId={candidateId} principalId={principalId}
              scopeKey={scopeKey} interview={record}/>}
          {activeId === record.interview_id && <div style={{marginTop:12,display:'grid',gap:10}}>
            <label style={{fontSize:12,color:ink}}>Action reason
              <input required maxLength={120} style={field} value={reason}
                onChange={e => {setReason(e.target.value);commandKey.current=null;}}/>
            </label>
            {(record.status==='SCHEDULED'||record.status==='CONFIRMED') &&
              <label style={{display:'flex',alignItems:'center',gap:7,fontSize:12,color:ink}}>
                <input type="checkbox" checked={editMode}
                  onChange={e=>{setEditMode(e.target.checked);commandKey.current=null;}}/>
                Reschedule this interview
              </label>}
            {editMode && formFields}
            <div style={{display:'flex',gap:8,flexWrap:'wrap'}}>
              {(editMode ? [record.status] : choices).map(next =>
                <button key={next} type="button" style={button}
                  disabled={busy || !reason.trim()} onClick={()=>transition(record,next)}>
                  {editMode ? 'Save reschedule' : next === 'CONFIRMED' ? 'Record internal confirmation' : next.replaceAll('_',' ')}
                </button>)}
            </div>
          </div>}
        </article>;
      })}
      <p style={{fontSize:11,color:'#526780'}}>
        A scheduled interview is not proof of invitation delivery. Interview scores,
        selection, offer approval and employment remain independent governed commands.
      </p>
    </section>
  );
}

/* ARTIFACT: client/src/components/hr/HrInterviewOperationsWorkspace.jsx
 * VERSION: v1.11.0-HR20-ACTIONABLE-STANDARDS-READINESS
 * AUTHORITY BOUNDARY: Client commands are independently reauthorized by EOS.
 * TENANT POSTURE: Authenticated exact-tenant scope and candidate readback.
 * FAIL-CLOSED POSTURE: No fake candidates, invitations, attendance or selection.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
