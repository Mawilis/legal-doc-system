/**
 * TITLE: WILSY OS — Owner People Governance Workspace
 * VERSION: v1.10.2-FOUNDER-DECISION-TO-HR-INTERVIEW
 * AUTHORITY: Python EOS Organization read / approval source; no HR capacity inference.
 * EPITOME: The canonical company Owner can operate on admitted Organization
 *   records without being directed to employee/hiring HR screens that require
 *   a separately selected and authorized HR operating capacity.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/workspaces/OwnerPeopleGovernanceWorkspace.jsx
 * COLLABORATION / OWNERSHIP: Headquarters, Global Principal and EOS Organization registry.
 * CERTIFICATION / UPDATE DATE: 2026-11-28
 * CHANGELOG: v1.10.2-FOUNDER-DECISION-TO-HR-INTERVIEW connects EOS-confirmed Founder interview decisions to secure authorized HR-capacity entry without an illicit capacity switch or automatic interview booking.
 * HISTORICAL CHANGELOG: v1.10.1-GLOBAL-LIGHT-FORM-CONTRAST opts the entire authenticated Owner People workspace into global light-surface form typography and contrast without changing authority, source truth or action routing.
 * HISTORICAL CHANGELOG: v1.10.0-FOUNDER-INTERVIEW-DECISION-WIRING adds an explicitly authorized, fail-closed Founder interview decision desk to Owner People governance, separate from HR Director and candidate/admission paths.
 * HISTORICAL CHANGELOG: v1.9.0-SEMANTIC-OPERATING-STATUS introduces source-driven green verification, amber actionable states and red denial, replacing boxed approval and structure summaries with compact operating rows.\n * HISTORICAL CHANGELOG: v1.8.0-COMPACT-STRUCTURE-ON-DEMAND makes verified organization records searchable on demand in a compact expansion and removes redundant Owner/HR permission prose from the UI; enforcement remains in EOS.\n * HISTORICAL CHANGELOG: v1.7.0-FOUNDER-EMPLOYMENT-READINESS integrates source-verified Founder identity/headcount and existing approved Organization position readiness without conflating corporate office, candidate intake or employment admission.
 * CHANGELOG: v1.6.0-FOUNDER-HEADCOUNT-HQ-HANDOFF exposes the governed Founder headcount decision workflow from Owner People governance through Headquarters' canonical section route without combining HR capacities or broadening tenant IAM.
 * CHANGELOG: v1.5.0-OWNER-SCOPE-CURRENTNESS-FAIL-CLOSED prevents last-session Organization/approval rows from crossing an in-place tenant, principal or selected-capacity change; each read is tagged with its exact authenticated scope and stale responses are rejected.
 * CHANGELOG: v1.4.0-TENANT-SCOPED-OWNER-PEOPLE-GOVERNANCE removes the Founder-only client-side tenant assumption so authenticated paying-tenant Owner reads use their exact tenant ID and independently fail closed through EOS; Founder-only capacity-switch UI is not offered to other tenants.
 * CHANGELOG: v1.3.0-OWNER-TASK-FIRST-PEOPLE-OPERATIONS converts the Owner People landing page to an actionable decision-first operating surface, consolidates navigation into the toolbar, and gives source-verified Organization records live local search without invented HR access.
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
import FounderEmploymentReadiness from './FounderEmploymentReadiness.jsx';
import FounderInterviewCompensatingReview from './FounderInterviewCompensatingReview.jsx';

const FOUNDER_COMPANY_TENANT='WILSYTENANT-4CD2FZ4O';
const css=`
.ownerPeople {padding:clamp(12px,1.5vw,24px);min-width:0;color:#193854;background:#f3f6fb;min-height:100%;box-sizing:border-box}
.ownerPeople * {box-sizing:border-box}
.ownerPeople__inner {max-width:none;margin:0;display:grid;gap:12px}
.ownerPeople__head {display:flex;gap:14px;justify-content:space-between;align-items:center;flex-wrap:wrap}
.ownerPeople h1,.ownerPeople h2,.ownerPeople strong {color:#132f50!important;-webkit-text-fill-color:#132f50!important;text-shadow:none!important;opacity:1!important}
.ownerPeople h1 {margin:0 0 5px;font-size:clamp(22px,2vw,29px);letter-spacing:-.025em}
.ownerPeople h2 {font-size:17px;margin:0}
.ownerPeople p {margin:0;line-height:1.55}
.ownerPeople__meta {font-size:13px;color:#4c6178!important;-webkit-text-fill-color:#4c6178!important}
.ownerPeople__panel {background:#fff;border:1px solid #cbd9e9;border-radius:10px;padding:14px 18px;min-width:0}
.ownerPeople__structure{background:#fff;border:1px solid #cbd9e9;border-radius:10px;padding:13px 17px;min-width:0}
.ownerPeople__structureDetails{border-top:1px solid #e1e9f1;margin-top:12px;padding-top:12px;min-width:0}
.ownerPeople__recordSearch{display:grid;justify-items:start;gap:6px;margin-bottom:8px}
.ownerPeople__recordSearch .ownerPeople__search{width:min(100%,360px)}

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
.ownerPeople__search {min-height:42px;min-width:200px;width:min(100%,340px);border:1px solid #99b0ca;background:#fff;color:#193854;border-radius:8px;padding:9px 12px;font-size:14px}
.ownerPeople__search:focus-visible {outline:3px solid #2865b2;outline-offset:2px}
.ownerPeople__toolbar {display:flex;flex-wrap:wrap;align-items:center;gap:8px}
.ownerPeople__boundary {border-top:1px solid #d4e0ef;padding-top:10px;font-size:12px}

/* Semantic EOS state, not keyword coloring: verified/approved=green,
   submitted/action-needed=amber, denied/failed=red, loading=neutral. */
.ownerPeople__verified{color:#126346!important;-webkit-text-fill-color:#126346!important;font-weight:700}
.ownerPeople__verified strong{color:#126346!important;-webkit-text-fill-color:#126346!important}
.ownerPeople__attention{color:#945200!important;-webkit-text-fill-color:#945200!important;font-weight:700}
.ownerPeople__attention strong{color:#945200!important;-webkit-text-fill-color:#945200!important}
.ownerPeople__failure{color:#a12a30!important;-webkit-text-fill-color:#a12a30!important;font-weight:700}
.ownerPeople__failure strong{color:#a12a30!important;-webkit-text-fill-color:#a12a30!important}
.ownerPeople__muted{color:#4c6178!important;-webkit-text-fill-color:#4c6178!important}
.ownerPeople__verifiedLine{display:flex;align-items:center;gap:9px;flex-wrap:wrap;font-size:13px;line-height:1.5}
.ownerPeople__verifiedMark{display:inline-flex;align-items:center;justify-content:center;width:18px;height:18px;flex:0 0 18px;border-radius:50%;background:#d9efe4;color:#126346;font-size:12px;font-weight:850}
.ownerPeople__workSection{display:grid;gap:11px;padding:13px 0;border-top:1px solid #cfdae7;min-width:0}
.ownerPeople__workSection>.ownerPeople__head{gap:12px}
.ownerPeople__workSection .ownerPeople__row{padding:12px 0}
.ownerPeople__workSection .ownerPeople__button{min-height:39px}
.ownerPeople__workTitle{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap}
.ownerPeople__workTitle h2{font-size:16px}
.ownerPeople__status[data-status="APPROVED"]{background:#e3f4ea;color:#126346!important;-webkit-text-fill-color:#126346!important}
.ownerPeople__status[data-status="SUBMITTED"]{background:#fff1d6;color:#8a5100!important;-webkit-text-fill-color:#8a5100!important}
.ownerPeople__status[data-status="REJECTED"],.ownerPeople__status[data-status="RETIRED"]{background:#fde7e7;color:#922a34!important;-webkit-text-fill-color:#922a34!important}
.ownerPeople__status[data-status="DRAFT"]{background:#eaf1fb;color:#244869!important;-webkit-text-fill-color:#244869!important}
@media(max-width:700px){.ownerPeople__workSection>.ownerPeople__head{align-items:flex-start}.ownerPeople__workSection .ownerPeople__button{min-height:42px}}

`;

export default function OwnerPeopleGovernanceWorkspace({
  tenantId, principalId, operatingCapacity, sessionScope, onEnterHrCapacity,
}) {
  const navigate=useNavigate();
  // Tenant identity is supplied by the authenticated Headquarters parent;
  // neither a browser tenant ID nor this component grants EOS access.
  const permitted=typeof tenantId==='string' && tenantId.trim().length>0
    && operatingCapacity==='tenant_owner'
    && typeof principalId==='string' && principalId.length>0
    && typeof sessionScope==='string' && sessionScope.length>0;
  const scopeKey=JSON.stringify([tenantId,principalId,operatingCapacity,sessionScope]);
  const [source,setSource]=useState({status:'PENDING',items:[],message:'',scope:null});
  const [structureQuery,setStructureQuery]=useState('');
  const [structureExpanded,setStructureExpanded]=useState(false);
  const [approvals,setApprovals]=useState({status:'PENDING',items:[],message:'',scope:null});
  const approvalSequence=useRef(0);
  const sequence=useRef(0);
  const scopeRef=useRef(scopeKey);
  scopeRef.current=scopeKey;
  useEffect(()=>{setStructureQuery('');setStructureExpanded(false);},[scopeKey]);
  const refresh=useCallback(async()=>{
    const request=++sequence.current;
    const capturedScope=scopeRef.current;
    if(!permitted){setSource({scope:capturedScope,status:'DENIED',items:[],message:'Owner session or company scope not verified.'});return;}
    setSource({scope:capturedScope,status:'PENDING',items:[],message:''});
    try {
      const result=await api.get('/hr/workforce/structure',{headers:{'X-Tenant-ID':tenantId}});
      if(request!==sequence.current||capturedScope!==scopeRef.current)return;
      const data=result?.data;
      const valid=data?.schema==='WILSY-HR-ORGANIZATION-REGISTRY/V1'
        && data?.source==='EOS_HR_ORGANIZATION_REGISTRY'
        && data?.tenant_id===tenantId && Array.isArray(data.items)
        && Number.isSafeInteger(data.count) && data.count===data.items.length
        && data.items.every(item=>['DEPARTMENT','POSITION'].includes(item?.kind)
          && ['DRAFT','SUBMITTED','APPROVED','REJECTED','RETIRED'].includes(item?.status)
          && typeof item?.name==='string' && typeof item?.record_id==='string'
          && Number.isSafeInteger(item?.revision));
      if(!valid){setSource({scope:capturedScope,status:'INVALID',items:[],message:'Organization source response could not be verified.'});return;}
      setSource({scope:capturedScope,status:'VERIFIED',items:data.items,message:''});
    } catch(error) {
      if(request!==sequence.current||capturedScope!==scopeRef.current)return;
      const status=error?.response?.status;
      setSource({scope:capturedScope,status:status===403?'DENIED':status===401?'AUTHENTICATION_REQUIRED':'UNAVAILABLE',
        items:[],message:status===403?'EOS has not admitted Organization read permission for this Owner session.':
          status===401?'Your current Owner session requires authentication.':
          'The Organization source is unavailable; no record count is inferred.'});
    }
  },[permitted,scopeKey,tenantId]);
  useEffect(()=>{void refresh();return()=>{sequence.current+=1;}},[refresh]);
  const refreshApprovals=useCallback(async()=>{
    const request=++approvalSequence.current;
    const capturedScope=scopeRef.current;
    if(!permitted){setApprovals({scope:capturedScope,status:'DENIED',items:[],message:'Owner session or company scope not verified.'});return;}
    setApprovals({scope:capturedScope,status:'PENDING',items:[],message:''});
    try {
      const response=await api.get('/hr/approval-work-graph',{headers:{'X-Tenant-ID':tenantId}});
      if(request!==approvalSequence.current||capturedScope!==scopeRef.current)return;
      const data=response?.data;
      const valid=data?.schema==='WILSY-HR-APPROVAL-WORK-GRAPH/V1'
        && data?.source==='EOS_HR_APPROVAL_WORK_GRAPH'
        && data?.tenant_id===tenantId
        && Array.isArray(data.items) && Number.isSafeInteger(data.count)
        && data.count===data.items.length && data.count<=100
        && data.items.every(item=>item && /^apw_[a-f0-9]{40}$/.test(item.approval_id||'')
          && ['DEPARTMENT','POSITION','BUSINESS_ACTIVITY'].includes(item.kind)
          && item.status==='PENDING' && Number.isSafeInteger(item.revision)
          && typeof item.title==='string' && typeof item.summary==='string'
          && item.work_id==='approval:'+item.approval_id);
      if(!valid){setApprovals({scope:capturedScope,status:'INVALID',items:[],message:'EOS approval graph response failed verification.'});return;}
      setApprovals({scope:capturedScope,status:'VERIFIED',items:data.items,message:''});
    } catch(error) {
      if(request!==approvalSequence.current||capturedScope!==scopeRef.current)return;
      const status=error?.response?.status;
      setApprovals({scope:capturedScope,status:status===403?'DENIED':status===401?'AUTHENTICATION_REQUIRED':'UNAVAILABLE',items:[],
        message:status===403?'EOS has not authorized approval work for this Owner session.':
          status===401?'Your Owner session must be reauthenticated.':
          'The approval source is unavailable. No pending-work count is inferred.'});
    }
  },[permitted,scopeKey,tenantId]);
  useEffect(()=>{void refreshApprovals();return()=>{approvalSequence.current+=1;}},[refreshApprovals]);
  // A prior tenant's resolved rows are never presented while a newly
  // selected authentication/capacity scope is still being checked by EOS.
  const currentSource=source.scope===scopeKey?source:{status:'PENDING',items:[],message:''};
  const currentApprovals=approvals.scope===scopeKey?approvals:{status:'PENDING',items:[],message:''};
  const rows=currentSource.status==='VERIFIED'?currentSource.items:[];
  const visibleRows=rows.filter(row=>[row.name,row.kind,row.record_id,row.status]
    .some(value=>typeof value==='string'&&value.toLocaleLowerCase().includes(structureQuery.trim().toLocaleLowerCase())));
  return <section className="ownerPeople" data-wilsy-surface="light" aria-label="Owner People governance" data-testid="owner-people-governance">
    <style>{css}</style>
    <div className="ownerPeople__inner">
      <header className="ownerPeople__head">
        <div><p className="ownerPeople__meta">HEADQUARTERS / PEOPLE GOVERNANCE</p>
          <h1>People governance</h1>
          <p className="ownerPeople__meta">Organization decisions and company structure under your verified Owner capacity.</p>
        </div>
        <div className="ownerPeople__toolbar" aria-label="Owner People actions">
          <button type="button" className="ownerPeople__button" onClick={()=>navigate('/headquarters')}>Return to Headquarters</button>
          <button type="button" className="ownerPeople__button ownerPeople__button--primary" onClick={()=>navigate('/my-work')}>Open My Work</button>
          <button type="button" className="ownerPeople__button" onClick={()=>navigate('/headquarters/organization-approvals?returnTo=people-governance')}>Review organization decisions</button>
          {tenantId===FOUNDER_COMPANY_TENANT && operatingCapacity==='tenant_owner' &&
            <button type="button" className="ownerPeople__button" onClick={()=>navigate('/headquarters?section=hiring&returnTo=people-governance')}>Founder headcount decisions</button>}
          {tenantId===FOUNDER_COMPANY_TENANT && typeof onEnterHrCapacity==='function' &&
            <button type="button" className="ownerPeople__button" onClick={onEnterHrCapacity}>Enter authorized HR capacity</button>}
          <button type="button" className="ownerPeople__button" onClick={()=>{void refresh();void refreshApprovals();}} disabled={!permitted||currentSource.status==='PENDING'||currentApprovals.status==='PENDING'}>Refresh People sources</button>
        </div>
      </header>
      {currentSource.status!=='VERIFIED'&&<div role={currentSource.status==='PENDING'?'status':'alert'} className={currentSource.status==='PENDING'?'ownerPeople__panel':'ownerPeople__notice'}>
        <strong>{currentSource.status==='PENDING'?'Verifying the EOS Organization source':'Organization source not verified'}</strong>
        <p>{currentSource.message||'Checking your current Owner authorization and source records.'}</p>
      </div>}
      {tenantId===FOUNDER_COMPANY_TENANT && permitted && operatingCapacity==='tenant_owner' &&
        <FounderInterviewCompensatingReview tenantId={tenantId} principalId={principalId}
          operatingCapacity={operatingCapacity} sessionScope={sessionScope}
          onEnterHrCapacity={onEnterHrCapacity}/>}
      {tenantId===FOUNDER_COMPANY_TENANT && permitted && <FounderEmploymentReadiness
        tenantId={tenantId} principalId={principalId} operatingCapacity={operatingCapacity}
        sessionScope={sessionScope} organizationVerified={currentSource.status==='VERIFIED'}
        organizationRecords={rows} onEnterHrCapacity={onEnterHrCapacity}
        onOpenHeadcount={()=>navigate('/headquarters?section=hiring&returnTo=people-governance')}/>}
      <section className="ownerPeople__workSection" aria-label="Owner pending organization approval work">
        <div className="ownerPeople__head">
          <div className="ownerPeople__workTitle"><h2>Organization decisions</h2>
            {currentApprovals.status==='VERIFIED'&&currentApprovals.items.length>0&&
              <span className="ownerPeople__attention" role="status">{currentApprovals.items.length} awaiting review</span>}</div>
          <button type="button" className="ownerPeople__button" disabled={!permitted||currentApprovals.status==='PENDING'} onClick={()=>void refreshApprovals()}>Refresh decisions</button>
        </div>
        {currentApprovals.status==='VERIFIED' ? (currentApprovals.items.length ? (
          <div role="list" aria-label="Verified pending organization decisions">
            {currentApprovals.items.map(item=><div role="listitem" className="ownerPeople__row" key={item.approval_id}>
              <div><strong>{item.title}</strong><p className="ownerPeople__meta">{item.kind.replaceAll('_',' ')} · Revision {item.revision}</p></div>
              <button type="button" className="ownerPeople__button ownerPeople__button--primary"
                onClick={()=>navigate('/headquarters/organization-approvals?approval='+encodeURIComponent(item.approval_id)+'&returnTo=people-governance')}>Review decision</button>
            </div>)}
          </div>
        ) : <p className="ownerPeople__verifiedLine" role="status">
          <span className="ownerPeople__verifiedMark" aria-hidden="true">✓</span>
          <span className="ownerPeople__verified">No pending decisions</span>
          <span className="ownerPeople__muted">· Confirmed by EOS</span>
        </p>)
          : <p role={currentApprovals.status==='PENDING'?'status':'alert'} className={currentApprovals.status==='PENDING'?'ownerPeople__muted':'ownerPeople__failure'}>
            {currentApprovals.status==='PENDING'?'Verifying current approval authority and pending requests…':currentApprovals.message}</p>}
      </section>
      {currentSource.status==='VERIFIED'&&<section className="ownerPeople__workSection" aria-label="Source-verified organization structure">
        <div className="ownerPeople__head">
          <div className="ownerPeople__workTitle">
            <h2>Company departments and positions</h2>
            <span className="ownerPeople__verifiedLine" role="status">
              <span className="ownerPeople__verifiedMark" aria-hidden="true">✓</span>
              <span className="ownerPeople__verified">{rows.length} EOS-verified records</span>
            </span>
          </div>
          <button type="button" className="ownerPeople__button"
            aria-expanded={structureExpanded} aria-controls="ownerPeopleOrganizationRecords"
            onClick={()=>setStructureExpanded(open=>!open)}>
            {structureExpanded?'Close records':rows.length?'Browse records':'View records'}
          </button>
        </div>
        {structureExpanded&&<div id="ownerPeopleOrganizationRecords" className="ownerPeople__structureDetails">
          {rows.length>0&&<label className="ownerPeople__meta ownerPeople__recordSearch">
            Search verified records
            <input className="ownerPeople__search" type="search" value={structureQuery}
              onChange={event=>setStructureQuery(event.target.value)}
              placeholder="Name, kind, status or ID" aria-label="Search authorized organization records"/>
          </label>}
          {rows.length===0&&<p className="ownerPeople__verifiedLine" role="status"><span className="ownerPeople__muted">No Organization records in the authorized EOS source.</span></p>}
          {rows.length>0&&visibleRows.length===0&&<p role="status" className="ownerPeople__meta">No verified Organization records match this search.</p>}
          {visibleRows.map(row=><div className="ownerPeople__row" key={row.kind+':'+row.record_id}>
            <div><strong>{row.name}</strong><p className="ownerPeople__meta">{row.kind==='DEPARTMENT'?'Department':'Position'} · {row.record_id} · Revision {row.revision}</p></div>
            <div className="ownerPeople__actions">
              <span className="ownerPeople__status" data-status={row.status}>{row.status}</span>
              {row.status==='SUBMITTED'&&<button type="button" className="ownerPeople__button" onClick={()=>navigate('/headquarters/organization-approvals?returnTo=people-governance')}>Review decision</button>}
            </div>
          </div>)}
        </div>}
      </section>}
    </div>
  </section>;
}

/*
 * ARTIFACT: client/src/components/workspaces/OwnerPeopleGovernanceWorkspace.jsx
 * VERSION: v1.10.2-FOUNDER-DECISION-TO-HR-INTERVIEW
 * AUTHORITY BOUNDARY: Reads are admitted by EOS, no implied employee access.
 * TENANT POSTURE: Exact current canonical company only.
 * FAIL-CLOSED POSTURE: Denied or unavailable does not become verified zero.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
