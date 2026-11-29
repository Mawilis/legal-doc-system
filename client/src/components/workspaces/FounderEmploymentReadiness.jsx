/**
 * TITLE: WILSY OS — Founder employment appointment readiness
 * VERSION: v1.3.0-CIPC-INDEPENDENT-REVIEW-STATUS
 * AUTHORITY: Python EOS authorized Organization and Founder headcount sources.
 * EPITOME: An actionable evidence-first view separating Owner designation,
 *   corporate office and employment, without minting an employee or IAM.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/workspaces/FounderEmploymentReadiness.jsx
 * COLLABORATION / OWNERSHIP: OwnerPeopleGovernanceWorkspace, EOS headcount and
 *   Organization registries, future corporate-evidence and employee admission owners.
 * CERTIFICATION / UPDATE DATE: 2026-11-29
 * CHANGELOG: v1.3.0-CIPC-INDEPENDENT-REVIEW-STATUS surfaces independent CIPC documentary reviewer attestation as a distinct restricted evidence state without inventing principal identity verification, current corporate authority or employment admission.
 * CHANGELOG: v1.2.1-CIPC-FILE-INPUT-VALIDATION-COPY provides explicit safe PDF size/type guidance at selection instead of silently ignoring invalid document submissions.
 * CHANGELOG: v1.2.0-FOUNDER-EXACT-POSITION-HEADCOUNT-READINESS requires a single approved Senior Architect position and matching department before showing candidate headcount context; a title match never claims an approved position-to-requisition link or recruitment authority.
 * CHANGELOG: v1.1.0-FOUNDER-PRIVATE-CIPC-DOCUMENT-WORKFLOW adds current-Owner source-verified CIPC document receipts and protected multipart PDF upload, exact session guarding, stable idempotency per selected file, safe KMS/service failures, and no inferred directorship.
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
.founderEmployment__evidence{display:grid;gap:12px;padding:15px;border:1px solid #d2deeb;border-radius:10px}
.founderEmployment__evidence h3{font-size:15px;font-weight:800}
.founderEmployment__upload{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
.founderEmployment__upload label{display:grid;gap:5px;font-size:12px;font-weight:700}
.founderEmployment__upload input,.founderEmployment__upload select{background:#fff;border:1px solid #a0b5d2;padding:10px;border-radius:8px;min-height:43px;color:#193854;-webkit-text-fill-color:#193854}
.founderEmployment__upload button{align-self:end}
@media(max-width:640px){.founderEmployment__upload{grid-template-columns:1fr}}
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
  const evidenceSeq=useRef(0);
  const [evidence,setEvidence]=useState({scope:null,status:'PENDING',items:[],message:''});
  const [documentKind,setDocumentKind]=useState('CIPC_COR14_3');
  const [documentDate,setDocumentDate]=useState('');
  const [documentFile,setDocumentFile]=useState(null);
  const [documentKey,setDocumentKey]=useState('');
  const [upload,setUpload]=useState({status:'IDLE',message:''});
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
  const refreshEvidence=useCallback(async()=>{
    const request=++evidenceSeq.current, currentScope=scope;
    if(!admitted){setEvidence({scope:currentScope,status:'DENIED',items:[],message:'Owner session required.'});return;}
    setEvidence({scope:currentScope,status:'PENDING',items:[],message:''});
    try {
      const response=await api.get('/hr/founder/corporate-evidence',{headers:{'X-Tenant-ID':TENANT}});
      if(request!==evidenceSeq.current||scopeRef.current!==currentScope)return;
      const data=response?.data;
      const valid=data?.schema==='WILSY-FOUNDER-CORPORATE-EVIDENCE/V1'
        && data?.tenant_id===TENANT && data?.source==='EOS_PRIVATE_CORPORATE_EVIDENCE'
        && data.current_director_verified===false && Array.isArray(data.items)
        && data.items.length<=50 && data.items.every(item=>
          typeof item?.evidence_id==='string'
          && ['CIPC_COR14_3','CIPC_CURRENT_DISCLOSURE'].includes(item.document_kind)
          && ['UPLOAD_PENDING','CUSTODIED_PENDING_VERIFICATION','INDEPENDENT_REVIEW_RECORDED'].includes(item.status)
          && item.linked_to_existing_principal===true && item.current_director_verified===false
          && typeof item.independent_review_recorded==='boolean'
          && item.independent_review_recorded===(item.status==='INDEPENDENT_REVIEW_RECORDED')
          && Number.isFinite(Date.parse(item.registered_at)));
      if(!valid)throw Error('CORPORATE_EVIDENCE_CONTRACT_INVALID');
      setEvidence({scope:currentScope,status:'VERIFIED',items:data.items,message:''});
    }catch(error){
      if(request!==evidenceSeq.current||scopeRef.current!==currentScope)return;
      const code=error?.response?.status;
      setEvidence({scope:currentScope,status:code===403?'DENIED':'UNAVAILABLE',items:[],
        message:code===403?'Current Owner capacity lacks separately assigned corporate evidence read authority.'
          :code===404?'Your running EOS has not loaded the corporate evidence route.'
          :'Protected corporate evidence source unavailable or unverified.'});
    }
  },[admitted,scope]);
  useEffect(()=>{void refreshEvidence();return()=>{evidenceSeq.current+=1;}},[refreshEvidence]);
  useEffect(()=>{setDocumentFile(null);setDocumentDate('');setDocumentKey('');setUpload({status:'IDLE',message:''});},[scope]);
  const submitEvidence=async event=>{
    event.preventDefault();
    const currentScope=scope;
    if(evidence.scope!==scope||evidence.status!=='VERIFIED'||upload.status==='PENDING'
       ||!documentFile||documentFile.type!=='application/pdf'||documentFile.size>8*1024*1024
       ||documentFile.size<100||!documentDate||!documentKey)return;
    setUpload({status:'PENDING',message:'Recording encrypted document custody through EOS…'});
    try{
      const form=new FormData();
      form.append('file',documentFile);
      form.append('document_kind',documentKind);
      form.append('claimed_document_date',documentDate);
      const response=await api.post('/hr/founder/corporate-evidence',form,{
        headers:{'X-Tenant-ID':TENANT,'Idempotency-Key':documentKey},
      });
      if(scopeRef.current!==currentScope)return;
      const data=response?.data;
      if(data?.schema!=='WILSY-FOUNDER-CORPORATE-EVIDENCE/V1'
         ||data?.tenant_id!==TENANT
         ||data?.record?.status!=='CUSTODIED_PENDING_VERIFICATION'
         ||data?.record?.current_director_verified!==false)
        throw Error('CORPORATE_EVIDENCE_RECEIPT_INVALID');
      setDocumentFile(null);
      setDocumentDate('');
      setDocumentKey('');
      setUpload({status:'SAVED',message:'PDF stored in protected EOS custody. Current Director verification is still pending.'});
      await refreshEvidence();
    }catch(error){
      if(scopeRef.current!==currentScope)return;
      const status=error?.response?.status;
      setUpload({status:'FAILED',message:status===403
        ?'EOS denied corporate-evidence upload. A separate Owner assignment and Founder designation are required.'
        :status===503?'Encrypted storage or EOS evidence service is unavailable. Verify S3/KMS configuration; no success is claimed.'
        :status===409?'The same upload key conflicts with previously submitted content. Verify the evidence register before trying again.'
        :'The document was not verified as stored. Review the source error before retrying.'});
    }
  };

  const current=read.scope===scope?read:{status:'PENDING',items:[],total:0,hasMore:false,message:''};
  const currentEvidence=evidence.scope===scope?evidence:{status:'PENDING',items:[],message:''};
  if(!admitted)return null;
  const positions=organizationVerified && Array.isArray(organizationRecords)
    ?organizationRecords.filter(item=>item.kind==='POSITION'
      && item.status==='APPROVED' && item.name.trim().toLocaleLowerCase()===APP_TITLE.toLocaleLowerCase()):[];
  const matching=current.status==='VERIFIED' && positions.length===1
    ?current.items.filter(item=>item.status==='APPROVED'
      && item.position_title.trim().toLocaleLowerCase()===APP_TITLE.toLocaleLowerCase()
      && item.department_id===positions[0].department_id):[];
  const positionState=!organizationVerified?'Unverified'
    :positions.length>1?'Multiple positions need review'
    :positions.length===1?'Approved position found':'Position not approved';
  const requisitionState=current.status!=='VERIFIED'?'Unverified'
    :positions.length!==1?'Position not uniquely verified'
    :matching.length?'Title and department match · linkage unverified'
    :current.hasMore?'More records to check':'No matching approved requisition';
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
          <p>Current CIPC directorship needs independent confirmation; historical company registration is not sufficient.</p></div>
        <span className="founderEmployment__status founderEmployment__status--pending">
          {currentEvidence.status==='VERIFIED'&&currentEvidence.items.some(item=>item.status==='INDEPENDENT_REVIEW_RECORDED')
            ?'Independently reviewed · identity proof pending'
            :currentEvidence.status==='VERIFIED'&&currentEvidence.items.some(item=>item.status==='CUSTODIED_PENDING_VERIFICATION')
            ?'Evidence held · verification pending':'Not verified'}
        </span>
      </div>
      <div className="founderEmployment__item">
        <div><h3>Senior Architect · Organization position</h3>
          <p>{positions.length
            ?positions.map(item=>'Approved position '+item.record_id+' · '+(item.department_id||'Department not identified')).join('; ')
            :organizationVerified?'No approved Senior Architect position in current Organization records.':'Organization register not verified.'}</p></div>
        <span className={'founderEmployment__status '+(positions.length===1?'founderEmployment__status--ready':'founderEmployment__status--pending')}>{positionState}</span>
      </div>
      <div className="founderEmployment__item">
        <div><h3>Senior Architect · Headcount</h3>
          <p>{matching.length
            ?matching.map(item=>'Approved requisition '+item.requisition_id).join('; ')
            :current.message||'A separate approved headcount requisition must match this operational role.'}
            {current.hasMore?' Additional pages were not verified.':''}</p></div>
        <span className="founderEmployment__status founderEmployment__status--pending">{requisitionState}</span>
      </div>
      <div className="founderEmployment__item">
        <div><h3>Employment admission</h3>
          <p>Accepted offer, independent corporate/employment authorization, identity binding and employee registration are not yet certified. Candidate intake is not employment.</p></div>
        <span className="founderEmployment__status founderEmployment__status--pending">Not employed by this workflow</span>
      </div>
    </div>
    <section className="founderEmployment__evidence" aria-label="CIPC corporate document custody">
      <div className="founderEmployment__heading">
        <div><h3>Corporate evidence</h3>
          <p className="ownerPeople__meta">Securely register an official CIPC PDF. EOS does not treat uploads as director verification.</p>
        </div>
        <button type="button" className="founderEmployment__button"
          disabled={currentEvidence.status==='PENDING'} onClick={refreshEvidence}>Refresh evidence</button>
      </div>
      {currentEvidence.status==='VERIFIED'?<>
        {currentEvidence.items.length===0&&<p className="ownerPeople__meta">No corporate evidence registered under this principal.</p>}
        {currentEvidence.items.map(item=><div key={item.evidence_id} className="founderEmployment__item">
          <div><strong>{item.document_kind==='CIPC_COR14_3'?'CIPC registration certificate':'CIPC disclosure'}</strong>
            <p>{item.evidence_id} · Document dated {item.claimed_document_date}</p></div>
          <span className="founderEmployment__status founderEmployment__status--pending">
            {item.status==='UPLOAD_PENDING'?'Upload incomplete'
              :item.status==='INDEPENDENT_REVIEW_RECORDED'?'Independent review recorded · identity unverified'
              :'Held · awaiting verification'}
          </span>
        </div>)}
        <form className="founderEmployment__upload" onSubmit={submitEvidence}>
          <label>Document type
            <select value={documentKind} onChange={event=>setDocumentKind(event.target.value)}>
              <option value="CIPC_COR14_3">CIPC registration certificate (CoR14.3)</option>
              <option value="CIPC_CURRENT_DISCLOSURE">Current CIPC company disclosure</option>
            </select>
          </label>
          <label>Document issue date
            <input type="date" required value={documentDate} max={new Date().toISOString().slice(0,10)}
              onChange={event=>setDocumentDate(event.target.value)}/>
          </label>
          <label>Private PDF (8 MB maximum)
            <input type="file" accept="application/pdf,.pdf" required
              onChange={event=>{
                const file=event.target.files?.[0]||null;
                const invalid=file&&(file.type!=='application/pdf'||file.size>8*1024*1024||file.size<100);
                setDocumentFile(invalid?null:file);
                setDocumentKey(file&&!invalid?crypto.randomUUID():'');
                setUpload(invalid
                  ?{status:'FAILED',message:'Select an official PDF between 100 bytes and 8 MB. No document was sent to EOS.'}
                  :{status:'IDLE',message:''});
              }}/>
          </label>
          <button type="submit" className="founderEmployment__button" disabled={
            !documentFile||!documentDate||!documentKey||upload.status==='PENDING'}>
            {upload.status==='PENDING'?'Registering…':'Register encrypted document'}
          </button>
        </form>
      </>:<p role="alert" className="founderEmployment__notice">{currentEvidence.status==='PENDING'
        ?'Verifying the corporate evidence source…':currentEvidence.message}</p>}
      {upload.status!=='IDLE'&&<p className="founderEmployment__notice"
        role={upload.status==='FAILED'?'alert':'status'}>{upload.message}</p>}
    </section>
    <div className="founderEmployment__actions">
      {typeof onEnterHrCapacity==='function'&&<button type="button" className="founderEmployment__button" onClick={onEnterHrCapacity}>
        {!organizationVerified?'Verify Organization in authorized HR'
          :positions.length!==1?'Verify unique Senior Architect position'
          :matching.length===0?'Request Senior Architect headcount'
          :'Verify position-to-requisition linkage'}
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
// VERSION: v1.3.0-CIPC-INDEPENDENT-REVIEW-STATUS
// AUTHORITY BOUNDARY: Current EOS Owner + separate HR and corporate authority.
 // TENANT POSTURE: Canonical WILSY only; no data disclosed across session scopes.
 // FAIL-CLOSED POSTURE: No source is treated as complete without an authorized read.
 // FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 // END OF WILSY OS SOVEREIGN ARTIFACT
