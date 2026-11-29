/**
 * TITLE: WILSY OS — Founder employment appointment readiness
 * VERSION: v1.0.1-FOUNDER-NEXT-AUTHORIZED-ACTION
 * AUTHORITY: Python EOS authorized Organization and Founder headcount sources.
 * EPITOME: An actionable evidence-first view separating Owner designation,
 *   corporate office and employment, without minting an employee or IAM.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/workspaces/FounderEmploymentReadiness.jsx
 * COLLABORATION / OWNERSHIP: OwnerPeopleGovernanceWorkspace, EOS headcount and
 *   Organization registries, future corporate-evidence and employee admission owners.
 * CERTIFICATION / UPDATE DATE: 2026-11-29
 * CHANGELOG: v1.0.1-FOUNDER-NEXT-AUTHORIZED-ACTION changes the next HR action according to verified position and headcount state, without executing commands under Owner capacity or treating a role-title match as a linked employee.
 * CHANGELOG: v1.0.0-FOUNDER-POSITION-HEADCOUNT-READINESS provides exact-tenant, authenticated Founder decision readiness,
 *   verified Senior Architect position and headcount checks, precise unavailable
 *   states and next actions; corporate appointment and employment remain unverified.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2.
 * SECURITY / PRIVACY POSTURE: No identification numbers, protected applicant data,
 *   corporate evidence bytes, new principal, or uncontrolled employment record.
 * TENANT BOUNDARY: Canonical WILSY employer only, current selected Owner session.
 * AUTHORITY BOUNDARY: A successful Founder headcount read verifies a currently
 *   authorized EOS Owner/Founder boundary; it does not issue employment authority.
 * FINANCIAL AUTHORITY BOUNDARY: No compensation or financial execution.
 */
import React,{useCallback,useEffect,useRef,useState} from 'react';
import api from '../../services/api.js';

const TENANT='WILSYTENANT-4CD2FZ4O';
const VERSION='WILSY-HEADCOUNT-OVERVIEW/V1';
const APP_TITLE='Senior Architect';
const css=`
.founderEmployment {display:grid;gap:13px;color:#183450!important;-webkit-text-fill-color:#183450!important}
.founderEmployment :is(h2,h3,p,span,strong,dt,dd,label){color:#183450!important;-webkit-text-fill-color:#183450!important;text-transform:none!important;letter-spacing:normal!important}
.founderEmployment__heading{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}
.founderEmployment__heading h2{font-size:18px;font-weight:800;margin:0}
.founderEmployment__list{display:grid;gap:0}
.founderEmployment__item{display:flex;justify-content:space-between;align-items:center;gap:16px;padding:12px 0;border-bottom:1px solid #dfe7f1;flex-wrap:wrap}
.founderEmployment__item:last-child{border-bottom:none}
.founderEmployment__item h3{font-size:14px;font-weight:800;margin:0 0 3px}
.founderEmployment__item p{font-size:12px;line-height:1.5;margin:0;color:#49617c!important;-webkit-text-fill-color:#49617c!important}
.founderEmployment__status{border:1px solid #a3b6cf;padding:4px 9px;border-radius:6px;font-size:11px;font-weight:800;background:#edf2f8}
.founderEmployment__status--ready{border-color:#137655;background:#e7f8f0;color:#086343!important;-webkit-text-fill-color:#086343!important}
.founderEmployment__status--pending{border-color:#b3a17f;background:#f5f1e8}
.founderEmployment__actions{display:flex;gap:9px;flex-wrap:wrap}
.founderEmployment__button{padding:9px 13px;min-height:42px;border:1px solid #9db2d1;border-radius:8px;background:#fff;color:#153c75!important;-webkit-text-fill-color:#153c75!important;font-size:13px;font-weight:750;cursor:pointer}
.founderEmployment__button:focus-visible{outline:3px solid #2563eb;outline-offset:2px}
.founderEmployment__button:disabled{cursor:not-allowed;opacity:.55}
.founderEmployment__notice{padding:12px;background:#f6f9fd;border:1px solid #cbd9e9;border-radius:8px;font-size:12px;line-height:1.6}
`;
const validOverview = data => data?.schema===VERSION && data?.source==='EOS_HEADCOUNT_REQUISITIONS'
  && data?.tenant_id===TENANT && Number.isSafeInteger(data.total) && data.total>=0
  && data.limit===100 && data.offset===0 && typeof data.hasMore==='boolean'
  && Array.isArray(data.items) && data.items.length<=100
  && data.items.every(item=>item && typeof item.position_title==='string'
    && typeof item.department_id==='string' && typeof item.requisition_id==='string'
    && ['DRAFT','SUBMITTED','APPROVED','REJECTED'].includes(item.status)
    && Number.isSafeInteger(item.revision));

export default function FounderEmploymentReadiness({
  tenantId, principalId, operatingCapacity, sessionScope, organizationRecords,
  organizationVerified, onEnterHrCapacity, onOpenHeadcount,
}){
  const scope=JSON.stringify([tenantId,principalId,operatingCapacity,sessionScope]);
  const scopeRef=useRef(scope);
  scopeRef.current=scope;
  const seq=useRef(0);
  const admitted=tenantId===TENANT && operatingCapacity==='tenant_owner'
    && typeof principalId==='string' && principalId.length>0
    && typeof sessionScope==='string' && sessionScope.length>0;
  const [read,setRead]=useState({scope:null,status:'PENDING',items:[],total:0,hasMore:false,message:''});
  const refresh=useCallback(async()=>{
    const id=++seq.current,requested=scope;
    if(!admitted){setRead({scope:requested,status:'DENIED',items:[],total:0,hasMore:false,message:'Current canonical Owner session is required.'});return;}
    setRead({scope:requested,status:'PENDING',items:[],total:0,hasMore:false,message:''});
    try{
      const response=await api.get('/hr/headcount-requisitions/overview',{
        params:{limit:100,offset:0},headers:{'X-Tenant-ID':TENANT}
      });
      if(id!==seq.current||scopeRef.current!==requested)return;
      const body=response?.data;
      if(!validOverview(body))throw new Error('FOUNDER_HEADCOUNT_SOURCE_CONTRACT_INVALID');
      setRead({scope:requested,status:'VERIFIED',items:body.items,total:body.total,hasMore:body.hasMore,message:''});
    }catch(error){
      if(id!==seq.current||scopeRef.current!==requested)return;
      const status=error?.response?.status;
      setRead({scope:requested,status:status===403?'DENIED':'UNAVAILABLE',
        items:[],total:0,hasMore:false,
        message:status===403?'EOS has not admitted Founder headcount read for this session.':
          'Headcount readiness could not be verified against the current EOS source.'});
    }
  },[scope,admitted]);
  useEffect(()=>{void refresh();return()=>{seq.current+=1;}},[refresh]);
  const current=read.scope===scope?read:{status:'PENDING',items:[],total:0,hasMore:false,message:''};
  if(!admitted)return null;
  const positions=organizationVerified && Array.isArray(organizationRecords)
    ?organizationRecords.filter(item=>item.kind==='POSITION'
      && item.status==='APPROVED' && item.name.trim().toLocaleLowerCase()===APP_TITLE.toLocaleLowerCase()):[];
  const matching=current.status==='VERIFIED' ?current.items.filter(item=>item.status==='APPROVED'
    && item.position_title.trim().toLocaleLowerCase()===APP_TITLE.toLocaleLowerCase()):[];
  const positionState=!organizationVerified?'Unverified':positions.length?'Approved position found':'Position not approved';
  const requisitionState=current.status!=='VERIFIED'?'Unverified'
    :matching.length?'Approved requisition found':current.hasMore?'More records to check':'No approved requisition';
  return <section className="ownerPeople__panel founderEmployment" aria-label="Founder employment readiness">
    <style>{css}</style>
    <header className="founderEmployment__heading">
      <div>
        <h2>Founder appointment readiness</h2>
        <p className="ownerPeople__meta">One existing principal. Separate company office and employment authority.</p>
      </div>
      <button type="button" className="founderEmployment__button" onClick={refresh}
        disabled={current.status==='PENDING'}>Verify current sources</button>
    </header>
    <div className="founderEmployment__list">
      <div className="founderEmployment__item">
        <div><h3>Institutional Founder / Tenant Owner</h3>
          <p>{current.status==='VERIFIED'
            ?'Current Owner session admitted by EOS Founder headcount read.'
            :'Founder designation and headcount read must be independently verified.'}</p></div>
        <span className={'founderEmployment__status '+(current.status==='VERIFIED'?'founderEmployment__status--ready':'founderEmployment__status--pending')}>
          {current.status==='VERIFIED'?'EOS admitted':current.status==='PENDING'?'Verifying':'Not verified'}
        </span>
      </div>
      <div className="founderEmployment__item">
        <div><h3>Corporate Director</h3>
          <p>Company registration certificate and current CIPC director confirmation need restricted EOS evidence custody and identity binding.</p></div>
        <span className="founderEmployment__status founderEmployment__status--pending">Evidence not linked</span>
      </div>
      <div className="founderEmployment__item">
        <div><h3>Senior Architect · Organization position</h3>
          <p>{positions.length
            ?positions.map(item=>'Approved position '+item.record_id+' · '+(item.department_id||'Department not identified')).join('; ')
            :organizationVerified?'No approved Senior Architect position in current Organization records.':'Organization register not verified.'}</p></div>
        <span className={'founderEmployment__status '+(positions.length?'founderEmployment__status--ready':'founderEmployment__status--pending')}>{positionState}</span>
      </div>
      <div className="founderEmployment__item">
        <div><h3>Senior Architect · Headcount</h3>
          <p>{matching.length
            ?matching.map(item=>'Approved requisition '+item.requisition_id).join('; ')
            :current.message||'A separate approved headcount requisition must match this operational role.'}
            {current.hasMore?' Additional pages were not verified.':''}</p></div>
        <span className={'founderEmployment__status '+(matching.length?'founderEmployment__status--ready':'founderEmployment__status--pending')}>{requisitionState}</span>
      </div>
      <div className="founderEmployment__item">
        <div><h3>Employment admission</h3>
          <p>Accepted offer, independent corporate/employment authorization, identity binding and employee registration are not yet certified. Candidate intake is not employment.</p></div>
        <span className="founderEmployment__status founderEmployment__status--pending">Not employed by this workflow</span>
      </div>
    </div>
    <div className="founderEmployment__actions">
      {typeof onEnterHrCapacity==='function'&&<button type="button" className="founderEmployment__button" onClick={onEnterHrCapacity}>
        {!organizationVerified?'Verify Organization in authorized HR'
          :positions.length===0?'Prepare Senior Architect position'
          :matching.length===0?'Request Senior Architect headcount'
          :'Continue governed Senior Architect recruitment'}
      </button>}
      {typeof onOpenHeadcount==='function'&&<button type="button" className="founderEmployment__button" onClick={onOpenHeadcount}>Review headcount</button>}
    </div>
    <p className="founderEmployment__notice" role="status">
      This view checks source readiness; it does not create a person, claim current directorship,
      sign an offer, issue payroll or grant IAM. A role-name match alone is not a verified
      position-to-headcount binding. The CIPC file supplied outside EOS must be registered in
      a protected evidence service before a corporate appointment can be certified.
    </p>
  </section>;
}

// ARTIFACT: client/src/components/workspaces/FounderEmploymentReadiness.jsx
// VERSION: v1.0.1-FOUNDER-NEXT-AUTHORIZED-ACTION
// AUTHORITY BOUNDARY: Current EOS Owner + separate HR and corporate authority.
 // TENANT POSTURE: Canonical WILSY only; no data disclosed across session scopes.
 // FAIL-CLOSED POSTURE: No source is treated as complete without an authorized read.
 // FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 // END OF WILSY OS SOVEREIGN ARTIFACT
