/**
 * WILSY OS — Founder Organization Approvals
 * VERSION: v1.0.0-HR03-FOUNDER-APPROVAL-ENTRY
 * Owner-only presentation for canonical WILSY employer, never an IAM grant.
 * EOS remains authoritative for exact-tenant read, decision and readback.
 */
import React, {useCallback, useEffect, useRef, useState} from 'react';
import {useNavigate} from 'react-router-dom';
import {useAuth} from '../../contexts/authContext.jsx';
import {useTenants} from '../../contexts/tenantContext.jsx';
import api from '../../services/api.js';

const TENANT = 'WILSYTENANT-4CD2FZ4O';
const card = {background:'#fff',border:'1px solid #cbd8e7',borderRadius:10,padding:'16px 18px'};
const button = {minHeight:42,borderRadius:8,border:'1px solid #8fa8c6',background:'#fff',color:'#173c70',padding:'9px 14px',fontWeight:700,cursor:'pointer'};
const primary = {...button,background:'#173c70',color:'#fff',borderColor:'#173c70'};
const text = {color:'#193854',fontSize:14,lineHeight:1.5};
const fail = (error) => error?.response?.status === 403 ? 'PERMISSION_DENIED' :
  error?.response?.status === 401 ? 'AUTHENTICATION_REQUIRED' :
  error?.response?.status === 503 ? 'SOURCE_UNAVAILABLE' :
  error?.response?.status ? 'HTTP_' + error.response.status : 'SOURCE_UNAVAILABLE';
const registryValid = (d) => d?.schema === 'WILSY-HR-ORGANIZATION-REGISTRY/V1'
  && d.source === 'EOS_HR_ORGANIZATION_REGISTRY' && d.tenant_id === TENANT
  && Array.isArray(d.items) && Number.isSafeInteger(d.count) && d.count === d.items.length
  && d.items.length <= 200 && d.items.every(item =>
    ['DEPARTMENT','POSITION'].includes(item?.kind)
    && ['DRAFT','SUBMITTED','APPROVED','REJECTED','RETIRED'].includes(item?.status)
    && typeof item?.record_id === 'string' && typeof item?.name === 'string'
    && Number.isSafeInteger(item?.revision));
const activityValid = (d) => d?.schema === 'WILSY-HR-BUSINESS-ACTIVITY-CONTEXT/V1'
  && d.source === 'EOS_APPROVED_TENANT_BUSINESS_ACTIVITIES'
  && d.tenant_id === TENANT && ['APPROVED','UNCONFIGURED'].includes(d.status)
  && Array.isArray(d.activity_ids) && Array.isArray(d.proposals)
  && d.proposals.length <= 100 && d.proposals.every(p =>
    typeof p?.proposal_id === 'string' && Number.isSafeInteger(p?.revision));

export default function FounderOrganizationApprovals() {
  const navigate=useNavigate();
  const auth=useAuth() || {};
  const {activeTenant,authorityMismatch}=useTenants();
  const user=auth.user || {};
  const selectedTenant=activeTenant?.tenantId || activeTenant?.tenant_id || activeTenant?.id;
  const permitted=auth.isAuthenticated === true && !authorityMismatch
    && auth.tenantId === TENANT && selectedTenant === TENANT
    && user.role === 'tenant_owner' && typeof user.id === 'string' && !!user.id;
  const [sources,setSources]=useState({status:'PENDING',structure:null,activity:null,errors:[]});
  const [selected,setSelected]=useState(null);
  const [reason,setReason]=useState('');
  const [ack,setAck]=useState(false);
  const [command,setCommand]=useState({status:'IDLE',message:''});
  const keys=useRef(new Map());
  const scope=String(user.id || '')+'|'+String(auth.sessionGeneration ?? '')+'|'+String(auth.tenantId || '');
  const scopeRef=useRef(scope);
  scopeRef.current=scope;
  const serial=useRef(0);
  const headers={'X-Tenant-ID':TENANT};
  const load=useCallback(async () => {
    if(!permitted) {setSources({status:'DENIED',structure:null,activity:null,errors:['OWNER_SESSION_REQUIRED']});return null;}
    const sequence=++serial.current, currentScope=scopeRef.current;
    setSources({status:'PENDING',structure:null,activity:null,errors:[]});
    const results=await Promise.allSettled([
      api.get('/hr/workforce/structure',{headers}),
      api.get('/hr/workforce/structure/context',{headers}),
    ]);
    if(sequence !== serial.current || currentScope !== scopeRef.current) return null;
    const structure=results[0].status === 'fulfilled' && registryValid(results[0].value?.data) ? results[0].value.data : null;
    const activity=results[1].status === 'fulfilled' && activityValid(results[1].value?.data) ? results[1].value.data : null;
    const errors=[];
    if(!structure) errors.push('Department registry: '+(results[0].status === 'rejected' ? fail(results[0].reason) : 'INVALID_EOS_RESPONSE'));
    if(!activity) errors.push('Business activities: '+(results[1].status === 'rejected' ? fail(results[1].reason) : 'INVALID_EOS_RESPONSE'));
    setSources({status:errors.length?'PARTIAL':'VERIFIED',structure,activity,errors});
    return {structure,activity};
  },[permitted,scope]);
  useEffect(()=>{keys.current.clear();setSelected(null);setReason('');setAck(false);setCommand({status:'IDLE',message:''});void load();return()=>{serial.current+=1;};},[load]);
  const rows=[
    ...(sources.structure?.items || []).filter(item=>item.status === 'SUBMITTED').map(item=>({
      key:'org:'+item.kind+':'+item.record_id,
      kind:'organization',label:item.name,detail:(item.kind === 'DEPARTMENT' ? 'Department' : 'Position')+' · '+item.record_id,
      status:item.status,revision:item.revision,recordId:item.record_id,recordKind:item.kind,
      maker:item.current_principal_is_maker === true,
    })),
    ...(sources.activity?.proposals || []).filter(item=>item.status === 'SUBMITTED').map(item=>({
      key:'activity:'+item.proposal_id,kind:'activity',label:'Business activity proposal',
      detail:item.activity_ids.join(', '),status:item.status,revision:item.revision,
      proposalId:item.proposal_id,maker:item.current_principal_is_maker === true,
    })),
  ];
  const approve=async () => {
    if(!permitted || command.status === 'PENDING' || !selected ||
      !ack || reason.trim().length < 20 || reason.trim().length > 2000) return;
    const row=rows.find(item=>item.key===selected);
    if(!row) {setCommand({status:'UNVERIFIED',message:'Selection no longer appears in verified EOS source. Refresh.'});return;}
    const path=row.kind === 'organization'
      ? '/hr/workforce/structure/'+(row.recordKind === 'POSITION'?'positions':'departments')+'/'+encodeURIComponent(row.recordId)+'/decision'
      : '/hr/workforce/structure/context/proposals/'+encodeURIComponent(row.proposalId)+'/decision';
    const payload={expected_revision:row.revision,decision:'APPROVE',reason:reason.trim(),
      founder_override_acknowledged:true};
    const fingerprint=JSON.stringify({scope,path,payload});
    const key=keys.current.get(fingerprint) || crypto.randomUUID();
    keys.current.set(fingerprint,key);
    const currentScope=scopeRef.current;
    setCommand({status:'PENDING',message:'EOS is verifying the decision and source readback.'});
    try {
      const response=await api.post(path,payload,{headers:{...headers,'Idempotency-Key':key}});
      if(currentScope!==scopeRef.current) return;
      const returned=row.kind==='organization' ? response?.data?.record : response?.data?.proposal;
      const expectedSchema=row.kind==='organization'
        ? 'WILSY-HR-ORGANIZATION-COMMAND/V1' : 'WILSY-HR-BUSINESS-ACTIVITY-COMMAND/V1';
      if(response?.data?.schema!==expectedSchema || response.data.tenant_id!==TENANT ||
        returned?.status!=='APPROVED' || returned?.revision!==row.revision+1)
        throw Error('UNVERIFIED_DECISION_RESPONSE');
      const readback=await api.get(row.kind==='organization'?'/hr/workforce/structure':'/hr/workforce/structure/context',{headers});
      if(currentScope!==scopeRef.current) return;
      const body=readback?.data;
      const verified=row.kind==='organization'
        ? registryValid(body) && body.items.some(item=>item.record_id===row.recordId &&
          item.kind===row.recordKind && item.status==='APPROVED' && item.revision===returned.revision)
        : activityValid(body) && body.proposals.some(item=>item.proposal_id===row.proposalId &&
          item.status==='APPROVED' && item.revision===returned.revision &&
          item.activity_ids.every(id=>body.activity_ids.includes(id)));
      if(!verified) throw Error('EOS_READBACK_NOT_VERIFIED');
      keys.current.delete(fingerprint);
      setSelected(null);setReason('');setAck(false);
      setCommand({status:'VERIFIED',message:'Approved by EOS. Revision '+returned.revision+' independently verified after readback.'});
      await load();
    } catch(error) {
      if(currentScope!==scopeRef.current) return;
      setCommand({status:'FAILED',message:fail(error)==='PERMISSION_DENIED'
        ? 'EOS denied the Owner decision permission. The existing IAM grant must be verified; no approval occurred.'
        : error?.response?.status===409
          ? 'Proposal revision changed or conflicted. Refresh the verified queue before a new decision.'
          : 'EOS approval or persisted readback is not verified. Do not claim approval.'});
    }
  };
  return <main style={{minHeight:'calc(100vh - 160px)',background:'#f4f7fb',color:'#142b49',padding:'clamp(16px,3vw,36px)'}}>
    <div style={{maxWidth:1120,margin:'0 auto',display:'grid',gap:15}}>
      <header style={{display:'flex',justifyContent:'space-between',alignItems:'center',flexWrap:'wrap',gap:12}}>
        <div><h1 style={{fontSize:26,fontWeight:750,margin:'0 0 6px'}}>Founder organization approvals</h1>
          <p style={{...text,margin:0}}>WILSY company · Source-verified department and activity decisions</p></div>
        <div style={{display:'flex',gap:9}}>
          <button style={button} onClick={()=>navigate('/headquarters')}>Back to Headquarters</button>
          <button style={button} onClick={()=>void load()} disabled={!permitted||sources.status==='PENDING'}>Refresh decisions</button>
        </div>
      </header>
      {!permitted ? <section role="alert" style={card}>Owner session or exact employer tenant could not be verified. No records are shown.</section> :
        <>
          {sources.errors.length>0 && <section role="alert" style={card}>
            <strong>EOS source verification incomplete.</strong>
            {sources.errors.map(error=><p key={error} style={text}>{error}</p>)}
            <p style={text}>Missing sources are not treated as empty queues or permissions.</p>
          </section>}
          {sources.status==='PENDING' && <p role="status" style={text}>Checking authorized EOS approval sources…</p>}
          {sources.status!=='PENDING' && sources.status!=='DENIED' && <section aria-label="Pending Organization decisions" style={card}>
            <h2 style={{fontSize:18,margin:'0 0 12px'}}>Pending decisions · {rows.length} verified</h2>
            {!rows.length && sources.status==='VERIFIED' && <p style={text}>No submitted department or business activity decisions are pending in EOS.</p>}
            {!rows.length && sources.status!=='VERIFIED' && <p style={text}>The complete approval queue cannot yet be verified.</p>}
            <div style={{display:'grid',gap:9}}>
              {rows.map(row=><div key={row.key} style={{display:'flex',justifyContent:'space-between',gap:12,flexWrap:'wrap',alignItems:'center',padding:'12px',border:'1px solid #d8e4ef',borderRadius:8}}>
                <div><strong>{row.label}</strong><div style={{fontSize:13,color:'#435a75'}}>{row.detail} · SUBMITTED · Revision {row.revision}</div></div>
                <button type="button" style={button} onClick={()=>{setSelected(row.key);setReason('');setAck(false);setCommand({status:'IDLE',message:''});}}>Review approval</button>
              </div>)}
            </div>
          </section>}
          {selected && rows.some(row=>row.key===selected) && <section aria-label="Founder decision form" style={card}>
            <h2 style={{fontSize:18,margin:'0 0 10px'}}>Approve {rows.find(row=>row.key===selected)?.label}</h2>
            <p style={text}>This is a documented Founder compensating decision, not an independent checker review. EOS must separately authorize it.</p>
            <label style={{display:'grid',gap:7,fontWeight:700,color:'#142b49'}}>Approval justification (20–2000 characters)
              <textarea rows={4} maxLength={2000} value={reason} onChange={event=>setReason(event.target.value)}
                style={{width:'100%',borderRadius:7,border:'1px solid #91a8c3',padding:12,color:'#142b49',background:'#fff',fontSize:14}}/>
            </label>
            <label style={{display:'flex',gap:10,margin:'14px 0',fontWeight:600,color:'#142b49',lineHeight:1.5}}>
              <input type="checkbox" checked={ack} onChange={event=>setAck(event.target.checked)}/>
              I acknowledge this exceptional Founder approval and its audit responsibility.
            </label>
            <div style={{display:'flex',gap:10,flexWrap:'wrap'}}>
              <button type="button" style={primary} disabled={!ack||reason.trim().length<20||command.status==='PENDING'} onClick={()=>void approve()}>Approve through EOS</button>
              <button type="button" style={button} onClick={()=>{setSelected(null);setAck(false);setReason('');}}>Cancel</button>
            </div>
          </section>}
          {command.status!=='IDLE' && <section role="status" aria-live="polite" style={card}>
            <strong>{command.status==='VERIFIED'?'Decision verified':command.status==='PENDING'?'Verifying decision':'Decision not verified'}</strong>
            <p style={{...text,margin:'5px 0 0'}}>{command.message}</p>
          </section>}
        </>}
    </div>
  </main>;
}
