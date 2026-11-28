/**
 * TITLE: WILSY OS — Owner People Governance Workspace
 * VERSION: v1.2.0-OWNER-VERIFIED-APPROVAL-INBOX
 * AUTHORITY: Python EOS Organization read / approval source; no HR capacity inference.
 * EPITOME: The canonical company Owner can operate on admitted Organization
 *   records without being directed to employee/hiring HR screens that require
 *   a separately selected and authorized HR operating capacity.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/workspaces/OwnerPeopleGovernanceWorkspace.jsx
 * COLLABORATION / OWNERSHIP: Headquarters, Global Principal and EOS Organization registry.
 * CERTIFICATION / UPDATE DATE: 2026-11-28
 * CHANGELOG: v1.2.0-OWNER-VERIFIED-APPROVAL-INBOX reads the independently authorized EOS approval graph, displays pending source-bound work and exact decision navigation; denied/unavailable remain explicit and no decision is made by the view.
 * CHANGELOG: v1.1.0-OWNER-ACTIONABLE-PEOPLE-HANDOFF connects Owner People governance to full My Work execution and the existing HR capacity switch, without synthesizing sensitive HR permissions or source facts.
 * CHANGELOG: v1.0.0-EXACT-OWNER-PEOPLE-SOURCE separates Owner governing work from HR operating records.
 * COMPLIANCE: AGENTS.md, POPIA section 19, GDPR Article 32.
 * SECURITY / PRIVACY POSTURE: No employee records, offer content or MFA tokens.
 * TENANT BOUNDARY: Current authenticated canonical WILSY company session only.
 * AUTHORITY BOUNDARY: EOS independently admits Organization read and decisions.
 * FINANCIAL AUTHORITY BOUNDARY: No payroll or financial execution.
 */
import React, {useCallback, useEffect, useRef, useState} from 'react';
import {useNavigate} from 'react-router-dom';
import api from '../../services/api.js';

const CANONICAL_TENANT='WILSYTENANT-4CD2FZ4O';
const css=`
.ownerPeople {padding:clamp(16px,2.4vw,32px);min-width:0;color:#193854;background:#f3f6fb;min-height:100%;box-sizing:border-box}
.ownerPeople * {box-sizing:border-box}
.ownerPeople__inner {max-width:1240px;margin:auto;display:grid;gap:18px}
.ownerPeople__head {display:flex;gap:14px;justify-content:space-between;align-items:center;flex-wrap:wrap}
.ownerPeople h1,.ownerPeople h2,.ownerPeople strong {color:#132f50!important;-webkit-text-fill-color:#132f50!important;text-shadow:none!important;opacity:1!important}
.ownerPeople h1 {margin:0 0 5px;font-size:clamp(22px,2vw,29px);letter-spacing:-.025em}
.ownerPeople h2 {font-size:17px;margin:0}
.ownerPeople p {margin:0;line-height:1.55}
.ownerPeople__meta {font-size:13px;color:#4c6178!important;-webkit-text-fill-color:#4c6178!important}
.ownerPeople__panel {background:#fff;border:1px solid #cbd9e9;border-radius:12px;padding:18px;min-width:0}
.ownerPeople__actions {display:flex;gap:9px;flex-wrap:wrap;align-items:center}
.ownerPeople__button {background:#fff;border:1px solid #99b0ca;color:#173c70!important;-webkit-text-fill-color:#173c70!important;border-radius:8px;min-height:42px;padding:10px 14px;font-weight:700;cursor:pointer}
.ownerPeople__button:focus-visible {outline:3px solid #2865b2;outline-offset:2px}
.ownerPeople__button:disabled {opacity:.55;cursor:not-allowed}
.ownerPeople__button--primary {background:#173c70;color:white!important;-webkit-text-fill-color:white!important;border-color:#173c70}
.ownerPeople__row {display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px;padding:13px 0;border-bottom:1px solid #e1e9f1}
.ownerPeople__row:last-child {border-bottom:0}
.ownerPeople__row > div {min-width:0;overflow-wrap:anywhere}
.ownerPeople__status {font-size:12px;font-weight:700;padding:4px 8px;border-radius:6px;background:#eaf1fb;color:#173c70!important;-webkit-text-fill-color:#173c70!important}
.ownerPeople__notice {border:1px solid #e2b5ab;background:#fff6f4;color:#6f2626!important;-webkit-text-fill-color:#6f2626!important;border-radius:9px;padding:15px}
.ownerPeople__notice strong {color:#7c2929!important;-webkit-text-fill-color:#7c2929!important}
`;

export default function OwnerPeopleGovernanceWorkspace({
  tenantId, principalId, operatingCapacity, sessionScope, onEnterHrCapacity,
}) {
  const navigate=useNavigate();
  const permitted=tenantId===CANONICAL_TENANT && operatingCapacity==='tenant_owner'
    && typeof principalId==='string' && principalId.length>0
    && typeof sessionScope==='string' && sessionScope.length>0;
  const [source,setSource]=useState({status:'PENDING',items:[],message:''});
  const [approvals,setApprovals]=useState({status:'PENDING',items:[],message:''});
  const approvalSequence=useRef(0);
  const sequence=useRef(0);
  const scopeRef=useRef(sessionScope);
  scopeRef.current=sessionScope;
  const refresh=useCallback(async()=>{
    const request=++sequence.current;
    const capturedScope=scopeRef.current;
    if(!permitted){setSource({status:'DENIED',items:[],message:'Owner session or company scope not verified.'});return;}
    setSource({status:'PENDING',items:[],message:''});
    try {
      const result=await api.get('/hr/workforce/structure',{headers:{'X-Tenant-ID':CANONICAL_TENANT}});
      if(request!==sequence.current||capturedScope!==scopeRef.current)return;
      const data=result?.data;
      const valid=data?.schema==='WILSY-HR-ORGANIZATION-REGISTRY/V1'
        && data?.source==='EOS_HR_ORGANIZATION_REGISTRY'
        && data?.tenant_id===CANONICAL_TENANT && Array.isArray(data.items)
        && Number.isSafeInteger(data.count) && data.count===data.items.length
        && data.items.every(item=>['DEPARTMENT','POSITION'].includes(item?.kind)
          && ['DRAFT','SUBMITTED','APPROVED','REJECTED','RETIRED'].includes(item?.status)
          && typeof item?.name==='string' && typeof item?.record_id==='string'
          && Number.isSafeInteger(item?.revision));
      if(!valid){setSource({status:'INVALID',items:[],message:'Organization source response could not be verified.'});return;}
      setSource({status:'VERIFIED',items:data.items,message:''});
    } catch(error) {
      if(request!==sequence.current||capturedScope!==scopeRef.current)return;
      const status=error?.response?.status;
      setSource({status:status===403?'DENIED':status===401?'AUTHENTICATION_REQUIRED':'UNAVAILABLE',
        items:[],message:status===403?'EOS has not admitted Organization read permission for this Owner session.':
          status===401?'Your current Owner session requires authentication.':
          'The Organization source is unavailable; no record count is inferred.'});
    }
  },[permitted,sessionScope]);
  useEffect(()=>{void refresh();return()=>{sequence.current+=1;}},[refresh]);
  const refreshApprovals=useCallback(async()=>{
    const request=++approvalSequence.current;
    const capturedScope=scopeRef.current;
    if(!permitted){setApprovals({status:'DENIED',items:[],message:'Owner session or company scope not verified.'});return;}
    setApprovals({status:'PENDING',items:[],message:''});
    try {
      const response=await api.get('/hr/approval-work-graph',{headers:{'X-Tenant-ID':CANONICAL_TENANT}});
      if(request!==approvalSequence.current||capturedScope!==scopeRef.current)return;
      const data=response?.data;
      const valid=data?.schema==='WILSY-HR-APPROVAL-WORK-GRAPH/V1'
        && data?.source==='EOS_HR_APPROVAL_WORK_GRAPH'
        && data?.tenant_id===CANONICAL_TENANT
        && Array.isArray(data.items) && Number.isSafeInteger(data.count)
        && data.count===data.items.length && data.count<=100
        && data.items.every(item=>item && /^apw_[a-f0-9]{40}$/.test(item.approval_id||'')
          && ['DEPARTMENT','POSITION','BUSINESS_ACTIVITY'].includes(item.kind)
          && item.status==='PENDING' && Number.isSafeInteger(item.revision)
          && typeof item.title==='string' && typeof item.summary==='string'
          && item.work_id==='approval:'+item.approval_id);
      if(!valid){setApprovals({status:'INVALID',items:[],message:'EOS approval graph response failed verification.'});return;}
      setApprovals({status:'VERIFIED',items:data.items,message:''});
    } catch(error) {
      if(request!==approvalSequence.current||capturedScope!==scopeRef.current)return;
      const status=error?.response?.status;
      setApprovals({status:status===403?'DENIED':status===401?'AUTHENTICATION_REQUIRED':'UNAVAILABLE',items:[],
        message:status===403?'EOS has not authorized approval work for this Owner session.':
          status===401?'Your Owner session must be reauthenticated.':
          'The approval source is unavailable. No pending-work count is inferred.'});
    }
  },[permitted,sessionScope]);
  useEffect(()=>{void refreshApprovals();return()=>{approvalSequence.current+=1;}},[refreshApprovals]);
  const rows=source.status==='VERIFIED'?source.items:[];
  return <section className="ownerPeople" aria-label="Owner People governance" data-testid="owner-people-governance">
    <style>{css}</style>
    <div className="ownerPeople__inner">
      <header className="ownerPeople__head">
        <div><p className="ownerPeople__meta">HEADQUARTERS / PEOPLE GOVERNANCE</p>
          <h1>People governance</h1>
          <p className="ownerPeople__meta">Organization decisions and company structure under your verified Owner capacity.</p>
        </div>
        <div className="ownerPeople__actions">
          <button type="button" className="ownerPeople__button" onClick={()=>void refresh()} disabled={!permitted||source.status==='PENDING'}>Refresh organization</button>
          <button type="button" className="ownerPeople__button ownerPeople__button--primary" onClick={()=>navigate('/headquarters/organization-approvals')}>Open organization approvals</button>
        </div>
      </header>
      {source.status!=='VERIFIED'&&<div role={source.status==='PENDING'?'status':'alert'} className={source.status==='PENDING'?'ownerPeople__panel':'ownerPeople__notice'}>
        <strong>{source.status==='PENDING'?'Verifying the EOS Organization source':'Organization source not verified'}</strong>
        <p>{source.message||'Checking your current Owner authorization and source records.'}</p>
      </div>}
      {source.status==='VERIFIED'&&<section className="ownerPeople__panel" aria-label="Source-verified organization structure">
        <div className="ownerPeople__head"><h2>Company departments and positions</h2>
          <span className="ownerPeople__meta">{rows.length} EOS-verified records</span></div>
        {rows.length===0&&<p className="ownerPeople__meta" style={{marginTop:14}}>No Organization records exist in the authorized source.</p>}
        {rows.map(row=><div className="ownerPeople__row" key={row.kind+':'+row.record_id}>
          <div><strong>{row.name}</strong><p className="ownerPeople__meta">{row.kind==='DEPARTMENT'?'Department':'Position'} · {row.record_id} · Revision {row.revision}</p></div>
          <div className="ownerPeople__actions">
            <span className="ownerPeople__status">{row.status}</span>
            {row.status==='SUBMITTED'&&<button type="button" className="ownerPeople__button" onClick={()=>navigate('/headquarters/organization-approvals')}>Review decision</button>}
          </div>
        </div>)}
      </section>}
      <section className="ownerPeople__panel" aria-label="Owner pending organization approval work">
        <div className="ownerPeople__head">
          <div><h2>Organization decisions requiring action</h2>
            <p className="ownerPeople__meta">Independently admitted requests from the Python EOS approval graph; decisions remain in their owning service.</p></div>
          <button type="button" className="ownerPeople__button" disabled={!permitted||approvals.status==='PENDING'} onClick={()=>void refreshApprovals()}>Refresh decisions</button>
        </div>
        {approvals.status==='VERIFIED' ? (approvals.items.length ? (
          <div role="list" aria-label="Verified pending organization decisions">
            {approvals.items.map(item=><div role="listitem" className="ownerPeople__row" key={item.approval_id}>
              <div><strong>{item.title}</strong><p className="ownerPeople__meta">{item.kind.replaceAll('_',' ')} · Revision {item.revision}</p></div>
              <button type="button" className="ownerPeople__button ownerPeople__button--primary"
                onClick={()=>navigate('/headquarters/organization-approvals?approval='+encodeURIComponent(item.approval_id))}>Review decision</button>
            </div>)}
          </div>
        ) : <p className="ownerPeople__meta" style={{marginTop:12}}>EOS verified no pending requests in the admitted Owner approval graph.</p>)
          : <p role={approvals.status==='PENDING'?'status':'alert'} className="ownerPeople__meta" style={{marginTop:12}}>
            {approvals.status==='PENDING'?'Verifying current approval authority and pending requests…':approvals.message}</p>}
      </section>
      <section className="ownerPeople__panel" aria-label="People operational actions">
        <div className="ownerPeople__head">
          <div><h2>Continue People operations</h2>
            <p className="ownerPeople__meta">Open your source-verified work or switch into a separately authorized HR capacity to execute employee, hiring and staffing commands.</p>
          </div>
          <div className="ownerPeople__actions">
            <button type="button" className="ownerPeople__button ownerPeople__button--primary" onClick={()=>navigate('/my-work')}>Open My Work</button>
            <button type="button" className="ownerPeople__button" onClick={()=>navigate('/headquarters/organization-approvals')}>Review organization decisions</button>
            <button type="button" className="ownerPeople__button" onClick={onEnterHrCapacity}>Enter authorized HR capacity</button>
          </div>
        </div>
        <p className="ownerPeople__meta" style={{marginTop:12}}>Employee files, offers, headcount and payroll remain protected by independent EOS source permissions. This Owner view neither creates grants nor infers unavailable HR counts.</p>
      </section>
    </div>
  </section>;
}

/*
 * ARTIFACT: client/src/components/workspaces/OwnerPeopleGovernanceWorkspace.jsx
 * VERSION: v1.2.0-OWNER-VERIFIED-APPROVAL-INBOX
 * AUTHORITY BOUNDARY: Reads are admitted by EOS, no implied employee access.
 * TENANT POSTURE: Exact current canonical company only.
 * FAIL-CLOSED POSTURE: Denied or unavailable does not become verified zero.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
