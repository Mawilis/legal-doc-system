/**
 * TITLE: WILSY OS — Founder Organization Decision Workspace
 * VERSION: v1.10.0-DECISION-FIRST-PENDING-WORKSPACE
 * AUTHORITY: Wilsy OS Core Governance, canonical employer Founder presentation
 * EPITOME: Compact, source-verified Owner decision queue with editable business rationale.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/workspaces/FounderOrganizationApprovals.jsx
 * COLLABORATION / OWNERSHIP: Owner UI; Python EOS organization and context routers
 * CERTIFICATION / UPDATE DATE: 2026-11-29
 * CHANGELOG: v1.10.0-DECISION-FIRST-PENDING-WORKSPACE delivers a compact pending queue above a two-column verified-source and decision-action layout, without changing EOS authorization, acknowledgement, idempotency or readback.
 * CHANGELOG: v1.9.0-SOURCE-VERIFIED-EMPTY-QUEUE replaces the oversized dual-pane zero state with compact live verified counts; inconsistent graph/source records fail closed without concealing pending work. Existing authorization and decisions are unchanged.
 * CHANGELOG: v1.8.1-EXPLICIT-REASON-INSERTION-ONLY forbids automatic text insertion on source selection or Approve outcome toggle: only the operator-activated Use suggested reason button inserts a draft, with acknowledgement remaining separate.
 * CHANGELOG: v1.8.0-SOURCE-VERIFIED-JUSTIFICATION-SUGGESTIONS restores optional auto-generated editable Founder approval justifications for every independently verified submitted organization/activity source record, including Executive Leadership, without implicitly acknowledging or authorizing decisions.
 * CHANGELOG: v1.7.0-HR03-VIEWPORT-AND-SOURCE-ADMISSION eliminates inherited white-on-light text, restores scroll-contained footer, and blocks decisions until graph evidence verifies; an EOS 404 is explicitly reported.
 * CHANGELOG: v1.6.0-HR03-CONTRAST-AND-FOOTER-VIEWPORT adds scoped foreground contrast to approval panels.
 * CHANGELOG: v1.5.0-HR03-EXACT-MY-WORK-APPROVAL-FOCUS resolves only source-verified approval IDs from My Work/Headquarters deep links.
 * CHANGELOG: v1.4.0 adds explicitly acknowledged Founder approval and rejection with independent persisted readback and single-flight dispatch.
 * CHANGELOG: v1.3.0 uses separately authenticated approval graph read and explicit pre-graph reconciliation without inventing an approval outcome.
 * CHANGELOG: v1.2.0 auto-selects the next pending decision, exposes only source-owned review facts and requester reasons, adds safe keyboard navigation, and advances after independent readback; no new approval source, self-rejection permission, or work-graph identity is invented.
 * COMPLIANCE: WCAG 2.2 text contrast targets, POPIA section 19, GDPR Article 32.
 * SECURITY / PRIVACY POSTURE: UI suggestions are not persisted until user submits a separately authorized decision; no client-generated approval truth.
 * TENANT BOUNDARY: Canonical WILSY employer and current Owner presentation; EOS independently rechecks authenticated authorization.
 * AUTHORITY BOUNDARY: No IAM grants, bypass or automatic approvals. Acknowledgement and EOS decision checks preserved.
 * FINANCIAL AUTHORITY BOUNDARY: No payroll, release, execution or settlement commands.
 */
import React, {useCallback, useEffect, useRef, useState} from 'react';
import {useNavigate} from 'react-router-dom';
import {useAuth} from '../../contexts/authContext.jsx';
import {useTenants} from '../../contexts/tenantContext.jsx';
import api from '../../services/api.js';
import {suggestFounderApprovalReason} from './founderApprovalReason.js';

const TENANT = 'WILSYTENANT-4CD2FZ4O';
const WORKSPACE_STYLES = `
.founderApproval { min-height: 100%; min-width: 0; background: #f3f6fb; color: #142b49; padding: clamp(18px, 2.5vw, 34px); }
.founderApproval * { box-sizing: border-box; }
.founderApproval__container { max-width: 1260px; min-width: 0; margin: 0 auto; display: grid; gap: 20px; }
.founderApproval__top { display: flex; align-items: center; justify-content: space-between; gap: 16px; flex-wrap: wrap; }
.founderApproval__eyebrow { color: #435b77; font-size: 12px; font-weight: 750; letter-spacing: .025em; }
.founderApproval h1 { font-size: clamp(23px, 2vw, 29px); font-weight: 760; letter-spacing: -.035em; line-height: 1.15; margin: 5px 0 7px; color: #102945; }
.founderApproval h2 { font-size: 17px; line-height: 1.3; font-weight: 730; margin: 0; color: #142b49; }
.founderApproval p { line-height: 1.55; }
.founderApproval__subtle { color: #52677f; font-size: 13px; margin: 0; }
.founderApproval__toolbar { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }
.founderApproval__btn { display: inline-flex; align-items: center; justify-content: center; border: 1px solid #adc0d6; background: #fff; color: #173c70; min-height: 40px; border-radius: 9px; font-size: 13px; font-weight: 700; padding: 9px 14px; cursor: pointer; text-align: center; }
.founderApproval__btn:hover:not(:disabled) { background: #eaf2fb; }
.founderApproval__btn:focus-visible, .founderApproval input:focus-visible, .founderApproval textarea:focus-visible { outline: 3px solid #2e69bc; outline-offset: 2px; }
.founderApproval__btn:disabled { cursor: not-allowed; opacity: .65; }
.founderApproval__btn--primary { background: #173c70; border-color: #173c70; color: #fff; }
.founderApproval__btn--primary:hover:not(:disabled) { background: #102f5c; }
.founderApproval__columns { display: grid; grid-template-columns: minmax(0,1fr); gap: 12px; align-items: start; }
.founderApproval__panel { background: #fff; border: 1px solid #cbd9e9; border-radius: 12px; box-shadow: 0 1px 2px rgba(21, 49, 84, .035); overflow: hidden; min-width: 0; }
.founderApproval__panelHead { border-bottom: 1px solid #e0e8f2; padding: 12px 17px; display: flex; align-items: center; justify-content: space-between; gap: 10px; }
.founderApproval__panelBody { padding: 13px 17px; }
.founderApproval__count { font-size: 12px; font-weight: 750; color: #173c70; padding: 5px 9px; background: #eaf1fa; border-radius: 7px; }
.founderApproval__recordList { display: grid; grid-template-columns: repeat(auto-fit,minmax(min(100%,275px),1fr)); gap: 8px; }
.founderApproval__record { width: 100%; display: grid; gap: 3px; text-align: left; padding: 11px 13px; border: 1px solid #d5e0ed; border-radius: 9px; background: #fff; color: #142b49; cursor: pointer; }
.founderApproval__record:hover { background: #f5f8fd; }
.founderApproval__record[aria-pressed="true"] { border-color: #2c5c95; background: #eff5fd; box-shadow: inset 3px 0 0 #1b508c; }
.founderApproval__record strong { font-size: 14px; line-height: 1.35; }
.founderApproval__recordMeta { font-size: 12px; color: #4c6178; line-height: 1.55; overflow-wrap: anywhere; }
.founderApproval__recordTop { display: flex; gap: 8px; align-items: center; justify-content: space-between; }
.founderApproval__status { font-size: 11px; font-weight: 750; color: #174778; background: #e8f2ff; border: 1px solid #b7d0ee; padding: 3px 7px; border-radius: 6px; }
.founderApproval__decision { display: grid; grid-template-columns: minmax(0,.9fr) minmax(0,1.1fr); gap: 20px; align-items: start; }
.founderApproval__decisionSource,.founderApproval__decisionForm { display: grid; gap: 12px; min-width: 0; align-content: start; }
.founderApproval__decisionNote { color: #415774; font-size: 12px; line-height: 1.5; margin: 0; }
.founderApproval__verifiedFacts { background: #f8fafd; border: 1px solid #dce6f1; border-radius: 9px; padding: 13px 15px; }
.founderApproval__decision .founderApproval__textarea { min-height: 110px; }
.founderApproval__actions .founderApproval__btn[aria-pressed="true"] { background: #e6f0fc; border-color: #28588f; color: #173c70; box-shadow: inset 0 0 0 1px #28588f; }
.founderApproval__choice { display: flex; gap: 8px; justify-content: space-between; flex-wrap: wrap; align-items: center; }
.founderApproval__label { display: block; color: #173652; font-size: 13px; font-weight: 720; line-height: 1.4; }
.founderApproval__textarea { border: 1px solid #a7bdd5; border-radius: 9px; color: #142b49; font-size: 14px; line-height: 1.6; background: #fff; width: 100%; min-height: 158px; padding: 13px; resize: vertical; margin-top: 8px; }
.founderApproval__ack { display: flex; align-items: flex-start; gap: 10px; border: 1px solid #d5e1ee; border-radius: 9px; padding: 12px; background: #f5f8fc; color: #193854; font-size: 13px; font-weight: 550; line-height: 1.55; cursor: pointer; }
.founderApproval__ack input { width: 17px; height: 17px; margin: 1px 0 0; flex-shrink: 0; accent-color: #173c70; }
.founderApproval__hint { color: #52677f; font-size: 12px; }
.founderApproval__divider { height: 1px; background: #e1e9f2; }
.founderApproval__notice { background: #f5f8fc; padding: 14px 17px; border: 1px solid #d7e2ee; border-radius: 10px; color: #193854; }
.founderApproval__notice[data-tone="error"] { border-color: #d8aaa4; background: #fff6f5; }
.founderApproval__notice[data-tone="success"] { border-color: #a5cfbc; background: #f1f9f5; }
.founderApproval__placeholder { display: grid; justify-items: start; align-content: center; gap: 10px; min-height: 280px; }
.founderApproval__empty { padding: clamp(22px, 3vw, 36px); display: grid; gap: 21px; max-width: 970px; }
.founderApproval__emptyHeading { display: flex; gap: 15px; align-items: flex-start; }
.founderApproval__emptyHeading h2 { margin: 0 0 7px; font-size: 19px; }
.founderApproval__emptyMark { width: 34px; height: 34px; flex: 0 0 34px; display: inline-grid; place-items: center; color: #155e4a; background: #e4f4ed; border: 1px solid #b7dbcb; border-radius: 50%; font-size: 19px; font-weight: 800; }
.founderApproval__emptySources { display: flex; flex-wrap: wrap; column-gap: 23px; row-gap: 9px; border-top: 1px solid #e0e8f2; padding-top: 16px; color: #445d79; font-size: 13px; }
.founderApproval__emptySources strong { color: #132f50; font-variant-numeric: tabular-nums; }
.founderApproval__actions { display: flex; gap: 9px; flex-wrap: wrap; align-items: center; }
/* The legacy global chrome applies white text to headings and strong tags.
   Scoped, explicit text-fill and specificity prevent that inheritance. */
html body .founderApproval,
html body .founderApproval .founderApproval__top,
html body .founderApproval .founderApproval__panel,
html body .founderApproval .founderApproval__panelBody,
html body .founderApproval .founderApproval__panelHead,
html body .founderApproval .founderApproval__decision,
html body .founderApproval .founderApproval__notice {
  color: #18324e !important;
  -webkit-text-fill-color: #18324e !important;
}
html body .founderApproval h1,
html body .founderApproval h2,
html body .founderApproval strong,
html body .founderApproval .founderApproval__record strong,
html body .founderApproval .founderApproval__notice strong,
html body .founderApproval .founderApproval__placeholder strong,
html body .founderApproval .founderApproval__label {
  color: #132f50 !important;
  -webkit-text-fill-color: #132f50 !important;
  opacity: 1 !important;
  text-shadow: none !important;
}
html body .founderApproval .founderApproval__eyebrow,
html body .founderApproval .founderApproval__recordMeta,
html body .founderApproval .founderApproval__hint,
html body .founderApproval .founderApproval__subtle {
  color: #445d79 !important;
  -webkit-text-fill-color: #445d79 !important;
  opacity: 1 !important;
}
html body .founderApproval .founderApproval__record {
  color: #18324e !important;
  -webkit-text-fill-color: #18324e !important;
}
html body .founderApproval .founderApproval__btn:not(.founderApproval__btn--primary) {
  color: #173c70 !important;
  -webkit-text-fill-color: #173c70 !important;
}
html body .founderApproval .founderApproval__btn--primary {
  color: #ffffff !important;
  -webkit-text-fill-color: #ffffff !important;
}
html body .founderApproval .founderApproval__status {
  color: #174778 !important;
  -webkit-text-fill-color: #174778 !important;
}
html body .founderApproval .founderApproval__textarea {
  color: #142b49 !important;
  -webkit-text-fill-color: #142b49 !important;
  background: #ffffff !important;
}
html body .founderApproval .founderApproval__notice[data-tone="error"] strong {
  color: #842d2d !important;
  -webkit-text-fill-color: #842d2d !important;
}
.founderApproval__decision { min-width: 0; }
.founderApproval__decision > *, .founderApproval__notice > * { min-width: 0; overflow-wrap: anywhere; }
.founderApproval__panelBody, .founderApproval__panelHead { min-width: 0; }

@media (max-width: 820px) { .founderApproval__columns,.founderApproval__decision { grid-template-columns: 1fr; } .founderApproval__placeholder { min-height: 140px; } }
@media (max-width: 520px) { .founderApproval { padding: 14px; } .founderApproval__panelHead, .founderApproval__panelBody { padding: 14px; } .founderApproval__toolbar, .founderApproval__toolbar .founderApproval__btn { width: 100%; } .founderApproval__actions .founderApproval__btn { flex: 1; } }
`;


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
  const [sources,setSources]=useState({status:'PENDING',structure:null,activity:null,graph:null,errors:[]});
  const [linkState,setLinkState]=useState({status:'IDLE',message:''});
  const [selected,setSelected]=useState(null);
  const [reason,setReason]=useState('');
  const [ack,setAck]=useState(false);
  const [decisionMode,setDecisionMode]=useState('APPROVE');
  const commandInFlight=useRef(false);
  const [command,setCommand]=useState({status:'IDLE',message:''});
  const keys=useRef(new Map());
  const scope=String(user.id || '')+'|'+String(auth.sessionGeneration ?? '')+'|'+String(auth.tenantId || '');
  const scopeRef=useRef(scope);
  scopeRef.current=scope;
  const serial=useRef(0);
  const headers={'X-Tenant-ID':TENANT};
  const load=useCallback(async () => {
    if(!permitted) {setSources({status:'DENIED',structure:null,activity:null,graph:null,errors:['OWNER_SESSION_REQUIRED']});return null;}
    const sequence=++serial.current, currentScope=scopeRef.current;
    setSources({status:'PENDING',structure:null,activity:null,graph:null,errors:[]});
    const results=await Promise.allSettled([
      api.get('/hr/workforce/structure',{headers}),
      api.get('/hr/workforce/structure/context',{headers}),
      api.get('/hr/approval-work-graph',{headers}),
    ]);
    if(sequence !== serial.current || currentScope !== scopeRef.current) return null;
    const structure=results[0].status === 'fulfilled' && registryValid(results[0].value?.data) ? results[0].value.data : null;
    const activity=results[1].status === 'fulfilled' && activityValid(results[1].value?.data) ? results[1].value.data : null;
    const graphBody=results[2].status === 'fulfilled' ? results[2].value?.data : null;
    const graph=graphBody?.schema === 'WILSY-HR-APPROVAL-WORK-GRAPH/V1'
      && graphBody?.source === 'EOS_HR_APPROVAL_WORK_GRAPH'
      && graphBody?.tenant_id === TENANT && Array.isArray(graphBody?.items)
      && Number.isSafeInteger(graphBody?.count)
      && graphBody.count === graphBody.items.length ? graphBody : null;
    const errors=[];
    if(!structure) errors.push('Department registry: '+(results[0].status === 'rejected' ? fail(results[0].reason) : 'INVALID_EOS_RESPONSE'));
    if(!activity) errors.push('Business activities: '+(results[1].status === 'rejected' ? fail(results[1].reason) : 'INVALID_EOS_RESPONSE'));
    if(!graph) errors.push('Approval work graph: '+(results[2].status === 'rejected' ? fail(results[2].reason) : 'INVALID_EOS_RESPONSE'));
    // A graph that still has pending work cannot be presented as "all clear"
    // when the current authoritative sources contain no matching submission.
    // Require source/graph agreement rather than hiding stranded work.
    if(structure && activity && graph) {
      const submitted=new Set([
        ...structure.items.filter(item=>item.status==='SUBMITTED')
          .map(item=>'org:'+item.kind+':'+item.record_id),
        ...activity.proposals.filter(item=>item.status==='SUBMITTED')
          .map(item=>'activity:'+item.proposal_id),
      ]);
      if(graph.items.some(item=>!submitted.has(
        item.kind==='BUSINESS_ACTIVITY'?'activity:'+item.subject_ref:
          'org:'+item.kind+':'+item.subject_ref
      ))) errors.push('Approval work graph: SOURCE_GRAPH_MISMATCH');
    }
    // Focus only a real submitted record returned by an authenticated EOS source.
    // Retain the current decision when still pending; otherwise advance to the
    // next source-owned item. No browser-created approval request is invented.
    const candidateKeys=[
      ...(structure?.items || []).filter(item=>item.status==='SUBMITTED')
        .map(item=>'org:'+item.kind+':'+item.record_id),
      ...(activity?.proposals || []).filter(item=>item.status==='SUBMITTED')
        .map(item=>'activity:'+item.proposal_id),
    ];
    const requestedApprovalId=new URLSearchParams(window.location.search).get('approval');
    const exactLinked=typeof requestedApprovalId==='string' && /^apw_[a-f0-9]{40}$/.test(requestedApprovalId)
      ? graph?.items.find(item=>item.approval_id===requestedApprovalId)
      : null;
    const requestedKey=exactLinked
      ? exactLinked.kind==='BUSINESS_ACTIVITY'
        ? 'activity:'+exactLinked.subject_ref
        : 'org:'+exactLinked.kind+':'+exactLinked.subject_ref
      : null;
    setSelected(previous=>candidateKeys.includes(previous)?previous:
      requestedKey && candidateKeys.includes(requestedKey)?requestedKey:
      (candidateKeys[0]||null));
    setSources({status:errors.length?'PARTIAL':'VERIFIED',structure,activity,graph,errors});
    return {structure,activity};
  },[permitted,scope]);
  useEffect(()=>{keys.current.clear();setSelected(null);setReason('');setAck(false);setDecisionMode('APPROVE');setCommand({status:'IDLE',message:''});void load();return()=>{serial.current+=1;};},[load]);
  const rows=[
    ...(sources.structure?.items || []).filter(item=>item.status === 'SUBMITTED').map(item=>({
      key:'org:'+item.kind+':'+item.record_id,
      kind:'organization',label:item.name,detail:(item.kind === 'DEPARTMENT' ? 'Department' : 'Position')+' · '+item.record_id,
      status:item.status,revision:item.revision,recordId:item.record_id,recordKind:item.kind,
      maker:item.current_principal_is_maker === true,
      parent:item.parent_id || null,department:item.department_id || null,
      effectiveFrom:item.effective_from || null,capacity:item.capacity ?? null,
      // Department registry does not currently disclose source justification.
      sourceReason:null,
    })),
    ...(sources.activity?.proposals || []).filter(item=>item.status === 'SUBMITTED').map(item=>({
      key:'activity:'+item.proposal_id,kind:'activity',label:'Business activity proposal',
      detail:item.activity_ids.join(', '),status:item.status,revision:item.revision,
      proposalId:item.proposal_id,maker:item.current_principal_is_maker === true,
      sourceReason:typeof item.reason==='string'?item.reason:null,
      activityIds:Array.isArray(item.activity_ids)?item.activity_ids:[],
    })),
  ];
  // J/K navigates the verified queue. Shortcuts must never submit or approve
  // a business command and must yield to text entry and other editable controls.
  useEffect(()=>{
    const onKey=(event)=>{
      if(event.altKey||event.ctrlKey||event.metaKey||event.shiftKey||event.defaultPrevented) return;
      const target=event.target;
      if(target?.closest?.('input, textarea, select, [contenteditable="true"]')) return;
      if(target?.closest?.('button') && !target?.closest?.('.founderApproval__record')) return;
      if(event.key!=='j'&&event.key!=='k') return;
      if(!rows.length || command.status==='PENDING') return;
      event.preventDefault();
      const current=Math.max(0,rows.findIndex(item=>item.key===selected));
      const next=(current+(event.key==='j'?1:-1)+rows.length)%rows.length;
      setSelected(rows[next].key);
      setReason('');setAck(false);setDecisionMode('APPROVE');
      document.querySelectorAll('.founderApproval__record')[next]?.focus();
    };
    window.addEventListener('keydown',onKey);
    return()=>window.removeEventListener('keydown',onKey);
  },[rows,selected,command.status]);

  // Existing 2026-11-28 proposals predate the canonical approval graph.
  // This explicit command adopts the already submitted source-owned records,
  // without advancing, authorizing, or approving them.
  const reconcile=async () => {
    if(!permitted || linkState.status==='PENDING' || command.status==='PENDING') return;
    setLinkState({status:'PENDING',message:'Linking existing submitted decisions to My Work.'});
    try {
      const result=await api.post('/hr/approval-work-graph/reconcile',{},
        {headers:{...headers,'Idempotency-Key':crypto.randomUUID()}});
      if(result?.data?.schema!=='WILSY-HR-APPROVAL-RECONCILIATION/V1' ||
        result.data.tenant_id!==TENANT) throw Error('GRAPH_RECONCILIATION_UNVERIFIED');
      setLinkState({status:'VERIFIED',message:'Existing submitted decisions reconciled: '+result.data.created+'.'});
      await load();
    } catch(error) {
      setLinkState({status:'FAILED',message:fail(error)==='PERMISSION_DENIED'
        ? 'EOS requires separately authorized Owner decision permission to reconcile.'
        : 'Existing approval-work linkage could not be verified. No approval occurred.'});
    }
  };

  const decide=async (decision) => {
    if(!permitted || sources.status !== 'VERIFIED' || !sources.graph ||
      !graphLinkedKeys.has(selected) || command.status === 'PENDING' || commandInFlight.current ||
      !['APPROVE','REJECT'].includes(decision) || !selected ||
      !ack || reason.trim().length < 20 || reason.trim().length > 2000) return;
    const row=rows.find(item=>item.key===selected);
    if(!row) {setCommand({status:'UNVERIFIED',message:'Selection no longer appears in verified EOS source. Refresh.'});return;}
    const path=row.kind === 'organization'
      ? '/hr/workforce/structure/'+(row.recordKind === 'POSITION'?'positions':'departments')+'/'+encodeURIComponent(row.recordId)+'/decision'
      : '/hr/workforce/structure/context/proposals/'+encodeURIComponent(row.proposalId)+'/decision';
    const payload={expected_revision:row.revision,decision,reason:reason.trim(),
      founder_override_acknowledged:true};
    const fingerprint=JSON.stringify({scope,path,payload});
    const key=keys.current.get(fingerprint) || crypto.randomUUID();
    keys.current.set(fingerprint,key);
    const currentScope=scopeRef.current;
    commandInFlight.current=true;
    setCommand({status:'PENDING',message:'Verifying your decision and its saved record.'});
    try {
      const response=await api.post(path,payload,{headers:{...headers,'Idempotency-Key':key}});
      if(currentScope!==scopeRef.current) return;
      const returned=row.kind==='organization' ? response?.data?.record : response?.data?.proposal;
      const expectedSchema=row.kind==='organization'
        ? 'WILSY-HR-ORGANIZATION-COMMAND/V1' : 'WILSY-HR-BUSINESS-ACTIVITY-COMMAND/V1';
      const expectedStatus=decision==='APPROVE'?'APPROVED':'REJECTED';
      if(response?.data?.schema!==expectedSchema || response.data.tenant_id!==TENANT ||
        returned?.status!==expectedStatus || returned?.revision!==row.revision+1)
        throw Error('UNVERIFIED_DECISION_RESPONSE');
      const readback=await api.get(row.kind==='organization'?'/hr/workforce/structure':'/hr/workforce/structure/context',{headers});
      if(currentScope!==scopeRef.current) return;
      const body=readback?.data;
      const verified=row.kind==='organization'
        ? registryValid(body) && body.items.some(item=>item.record_id===row.recordId &&
          item.kind===row.recordKind && item.status===expectedStatus && item.revision===returned.revision)
        : activityValid(body) && body.proposals.some(item=>item.proposal_id===row.proposalId &&
          item.status===expectedStatus && item.revision===returned.revision &&
          (decision==='REJECT' || item.activity_ids.every(id=>body.activity_ids.includes(id))));
      if(!verified) throw Error('EOS_READBACK_NOT_VERIFIED');
      keys.current.delete(fingerprint);
      setReason('');setAck(false);
      setCommand({status:'VERIFIED',message:(decision==='APPROVE'?'Approved':'Rejected')+' · Revision '+returned.revision+' verified against the saved record.'});
      await load();
    } catch(error) {
      if(currentScope!==scopeRef.current) return;
      setCommand({status:'FAILED',message:fail(error)==='PERMISSION_DENIED'
        ? 'EOS denied the Owner decision permission. The existing IAM grant must be verified; no approval occurred.'
        : error?.response?.status===409
          ? 'Proposal revision changed or conflicted. Refresh the verified queue before a new decision.'
          : 'The decision or persisted readback is not verified. Do not claim success.'});
    } finally {
      commandInFlight.current=false;
    }
  };
  const graphLinkedKeys=new Set((sources.graph?.items || []).map(item=>
    item.kind==='BUSINESS_ACTIVITY'?'activity:'+item.subject_ref:
      'org:'+item.kind+':'+item.subject_ref));
  const unlinkedRows=rows.filter(row=>!graphLinkedKeys.has(row.key));
  const activeRow = rows.find(item => item.key === selected);
  // The selected row is source-verified through the authenticated registry/graph.
  // Computing a suggested reason never writes the reason field. The user must
  // explicitly click Use suggested reason; it never acknowledges or submits.
  const suggestedReason = activeRow && sources.status==='VERIFIED' && graphLinkedKeys.has(activeRow.key)
    ? suggestFounderApprovalReason(activeRow) : '';
  const isReasonValid = reason.trim().length >= 20 && reason.trim().length <= 2000;
  const canApprove = Boolean(activeRow && sources.status === 'VERIFIED' && sources.graph && graphLinkedKeys.has(activeRow.key) && ack && isReasonValid && command.status !== 'PENDING' && permitted);
  return <main className="founderApproval">
    <style>{WORKSPACE_STYLES}</style>
    <div className="founderApproval__container">
      <header className="founderApproval__top">
        <div>
          <div className="founderApproval__eyebrow">HEADQUARTERS / GOVERNED DECISIONS</div>
          <h1>Organization approvals</h1>
          <p className="founderApproval__subtle">Decisions that need your approval, with verified context and a recorded reason.</p>
        </div>
        <div className="founderApproval__toolbar">
          <button className="founderApproval__btn" type="button" onClick={()=>navigate(new URLSearchParams(window.location.search).get('returnTo')==='people-governance'?'/headquarters?section=hr-workspace':'/headquarters')}>{new URLSearchParams(window.location.search).get('returnTo')==='people-governance'?'Back to People Governance':'Back to Headquarters'}</button>
          <button className="founderApproval__btn" type="button" onClick={()=>void load()} disabled={!permitted || sources.status==='PENDING' || command.status==='PENDING'}>Refresh queue</button>
        </div>
      </header>
      {!permitted ? <section className="founderApproval__notice" data-tone="error" role="alert">
        <strong>Owner authorization not established</strong>
        <p className="founderApproval__subtle">WILSY Owner and current company tenant must both be verified before decisions are shown.</p>
      </section> : <>
        {sources.errors.length>0 && <section className="founderApproval__notice" data-tone="error" role="alert">
          <strong>One or more EOS approval sources could not be verified.</strong>
          {sources.errors.map(error=><p key={error} className="founderApproval__subtle">{error}</p>)}
          <p className="founderApproval__subtle">Decisions are disabled until every source and approval-work identity is verified.</p>
          {sources.errors.some(error=>error.includes('Approval work graph: HTTP_404')) &&
            <p className="founderApproval__subtle">The running Python EOS does not serve the approval work graph route. Restart the existing EOS process with the updated branch, then refresh this queue. Do not start a second backend.</p>}
        </section>}
        {command.status !== 'IDLE' && <section className="founderApproval__notice" data-tone={command.status==='VERIFIED'?'success':command.status==='PENDING'?'neutral':'error'} role="status" aria-live="polite">
          <strong>{command.status==='VERIFIED'?'Decision verified by EOS':command.status==='PENDING'?'Checking EOS decision…':'Decision not verified'}</strong>
          <p className="founderApproval__subtle">{command.message}</p>
        </section>}
        {sources.graph && unlinkedRows.length>0 && <section className="founderApproval__notice" role="status">
          <strong>{unlinkedRows.length} submitted decision(s) predate the shared approval work graph</strong>
          <p className="founderApproval__subtle">Link these source-verified records once so the same durable identities can appear in My Work. This does not approve them.</p>
          <button type="button" className="founderApproval__btn"
            disabled={linkState.status==='PENDING'||command.status==='PENDING'}
            style={{marginTop:10}} onClick={()=>void reconcile()}>
            {linkState.status==='PENDING'?'Linking…':'Link existing decisions to My Work'}
          </button>
          {linkState.status!=='IDLE' && <p className="founderApproval__subtle">{linkState.message}</p>}
        </section>}
        {sources.status==='VERIFIED' && rows.length===0
          ? <section className="founderApproval__panel founderApproval__empty" aria-label="Verified empty Organization approval queue" role="status">
              <div className="founderApproval__emptyHeading">
                <span className="founderApproval__emptyMark" aria-hidden="true">✓</span>
                <div>
                  <h2>No Organization decisions awaiting you</h2>
                  <p className="founderApproval__subtle">Your authorized Organization, business-activity and approval-work sources agree: there are no submitted proposals awaiting a decision.</p>
                </div>
              </div>
              <div className="founderApproval__emptySources" aria-label="Current verified source summary">
                <span><strong>{sources.structure?.items.filter(item=>item.kind==='DEPARTMENT'&&item.status==='APPROVED').length ?? 0}</strong> approved departments</span>
                <span><strong>{sources.structure?.items.filter(item=>item.kind==='POSITION'&&item.status==='APPROVED').length ?? 0}</strong> approved positions</span>
                <span><strong>{sources.graph?.count ?? 0}</strong> pending approval-work records</span>
              </div>
              <div className="founderApproval__actions">
                <button type="button" className="founderApproval__btn founderApproval__btn--primary" onClick={()=>navigate(new URLSearchParams(window.location.search).get('returnTo')==='people-governance'?'/headquarters?section=hr-workspace':'/headquarters')}>{new URLSearchParams(window.location.search).get('returnTo')==='people-governance'?'Back to People Governance':'Return to Headquarters'}</button>
              </div>
            </section>
          : <div className="founderApproval__columns">
          <section className="founderApproval__panel" aria-label="Pending Organization decisions">
            <div className="founderApproval__panelHead">
              <h2>Pending decisions</h2>
              <span className="founderApproval__count">{sources.status==='PENDING'?'Loading':sources.status==='VERIFIED'?rows.length+' pending':rows.length+' known'}</span>
            </div>
            <div className="founderApproval__panelBody">
              {sources.status==='PENDING' && <p className="founderApproval__subtle" role="status">Reading authorized EOS sources…</p>}
              {sources.status!=='PENDING' && !rows.length && <p className="founderApproval__subtle">
                {sources.status==='VERIFIED'?'No decisions waiting for you. Newly submitted Organization proposals will appear here.':'The complete queue is not verified.'}
              </p>}
              {rows.length>1 && <p className="founderApproval__hint" style={{margin:'0 0 12px'}}>Use J / K to move between decisions when you are not typing.</p>}
              <div className="founderApproval__recordList">
                {rows.map((row)=> <button type="button" className="founderApproval__record" key={row.key}
                  disabled={command.status==='PENDING'} aria-pressed={selected===row.key}
                  onClick={()=>{setSelected(row.key);setReason('');setAck(false);setDecisionMode('APPROVE');setCommand({status:'IDLE',message:''});}}>
                  <span className="founderApproval__recordTop">
                    <strong>{row.label}</strong>
                    <span className="founderApproval__status">Submitted</span>
                  </span>
                  <span className="founderApproval__recordMeta">{row.kind==='activity'?'Business activity':row.recordKind==='POSITION'?'Position':'Department'} · Rev {row.revision} · {row.kind==='activity'?row.detail:row.recordId}</span>
                  {sources.graph && !graphLinkedKeys.has(row.key) && <span className="founderApproval__recordMeta">Approval-work linkage required</span>}
                  {row.sourceReason && <span className="founderApproval__recordMeta">{row.sourceReason.length>110?row.sourceReason.slice(0,107)+'…':row.sourceReason}</span>}
                </button>)}
              </div>
            </div>
          </section>
          <section className="founderApproval__panel" aria-label="Founder decision workspace">
            <div className="founderApproval__panelHead">
              <h2>{activeRow?'Review selected proposal':'Review a proposal'}</h2>
              {activeRow && <span className="founderApproval__count">Revision {activeRow.revision}</span>}
            </div>
            <div className="founderApproval__panelBody">
              {!activeRow && <div className="founderApproval__placeholder">
                <strong>{sources.status==='PENDING'?'Verifying approval sources':sources.status==='VERIFIED'&&rows.length===0?'You’re clear — no decisions waiting':'Review source status'}</strong>
                <p className="founderApproval__subtle">{sources.status==='VERIFIED'&&rows.length===0?'When a new organization proposal is submitted, it will appear in this queue.':sources.status==='PENDING'?'Loading the current authorized approval queue.':'No review can be opened without a verified submitted record.'}</p>
              </div>}
              {activeRow && <div className="founderApproval__decision">
                <div className="founderApproval__decisionSource">
                <div>
                  <span className="founderApproval__eyebrow">{activeRow.kind==='activity'?'BUSINESS ACTIVITY':'ORGANIZATION STRUCTURE'}</span>
                  <h2 style={{fontSize:21,margin:'6px 0'}}>{activeRow.label}</h2>
                  <p className="founderApproval__subtle">{activeRow.detail} · Submitted · Revision {activeRow.revision}</p>
                </div>
                <div className="founderApproval__verifiedFacts">
                  <strong>Verified proposal details</strong>
                  {activeRow.sourceReason
                    ? <p className="founderApproval__subtle" style={{marginTop:5,whiteSpace:'pre-wrap'}}>{activeRow.sourceReason}</p>
                    : <p className="founderApproval__subtle" style={{marginTop:5}}>Original request justification unavailable from EOS. Review the verified fields below.</p>}
                  <div style={{display:'grid',gridTemplateColumns:'repeat(auto-fit,minmax(135px,1fr))',gap:11,marginTop:11,fontSize:13}}>
                    {activeRow.kind==='organization' && <>
                      <div><strong>Code</strong><div>{activeRow.recordId}</div></div>
                      <div><strong>Parent</strong><div>{activeRow.parent || 'Top level'}</div></div>
                      {activeRow.department && <div><strong>Department</strong><div>{activeRow.department}</div></div>}
                      {activeRow.effectiveFrom && <div><strong>Effective from</strong><div>{activeRow.effectiveFrom}</div></div>}
                      {activeRow.capacity!=null && <div><strong>Position capacity</strong><div>{activeRow.capacity}</div></div>}
                    </>}
                    {activeRow.kind==='activity' && <div><strong>Selected activities</strong><div>{activeRow.activityIds.join(', ')}</div></div>}
                  </div>
                </div>
                </div>
                <div className="founderApproval__decisionForm">
                  <p className="founderApproval__decisionNote"><strong>Founder compensating review.</strong> Not independent checker approval; EOS must authorize Owner capacity and record the reason.</p>
                  <div className="founderApproval__actions" role="group" aria-label="Decision outcome">
                    <button type="button" className="founderApproval__btn" aria-pressed={decisionMode==='REJECT'}
                      disabled={command.status==='PENDING'} onClick={()=>{setDecisionMode('REJECT');setReason('');setAck(false);}}>Reject</button>
                    <button type="button" className="founderApproval__btn" aria-pressed={decisionMode==='APPROVE'}
                      disabled={command.status==='PENDING'} onClick={()=>{setDecisionMode('APPROVE');setReason('');setAck(false);}}>Approve</button>
                  </div>
                <div>
                  <div className="founderApproval__choice">
                    <label className="founderApproval__label" htmlFor="founder-approval-reason">{decisionMode==='APPROVE'?'Approval justification':'Rejection justification'}</label>
                    {decisionMode==='APPROVE' && suggestedReason &&
                      <button type="button" className="founderApproval__btn"
                        onClick={()=>{setReason(suggestedReason);setAck(false);}}>
                        Use suggested reason
                      </button>}
                  </div>
                  <textarea id="founder-approval-reason" className="founderApproval__textarea" rows={5}
                    maxLength={2000} value={reason} onChange={event=>setReason(event.target.value)}
                    placeholder={decisionMode==='APPROVE'?'Explain the business need and evidence supporting approval.':'Explain the specific reasons and evidence for rejection.'} />
                  <p className="founderApproval__hint" style={{margin:'5px 0 0'}}>Record your verified reasons; suggestions do not establish evidence or approve anything. {reason.trim().length}/2000 characters; minimum 20.</p>
                </div>
                <div className="founderApproval__divider"/>
                <label className="founderApproval__ack">
                  <input type="checkbox" checked={ack} onChange={event=>setAck(event.target.checked)}/>
                  <span>I acknowledge that I am making an exceptional Founder decision, not an independent checker approval, and accept responsibility for the EOS audit evidence.</span>
                </label>
                {(!sources.graph || !graphLinkedKeys.has(activeRow.key) || sources.status!=='VERIFIED') &&
                  <p className="founderApproval__hint" role="status">Decision unavailable: verify the EOS approval work graph and link this submitted record before approving or rejecting.</p>}
                <div className="founderApproval__actions">
                  <button type="button" className="founderApproval__btn founderApproval__btn--primary"
                    disabled={!canApprove} onClick={()=>void decide(decisionMode)}>{decisionMode==='APPROVE'?'Confirm approval':'Confirm rejection'}</button>
                  <button type="button" className="founderApproval__btn" disabled={command.status==='PENDING'} onClick={()=>{setReason('');setAck(false);}}>Clear justification</button>
                </div>
                <p className="founderApproval__hint" style={{margin:0}}>The selected outcome is confirmed only after EOS verifies the decision and persisted source record. Both outcomes require a reason and explicit Founder acknowledgement.</p>
                </div>
              </div>}
            </div>
          </section>
        </div>}
      </>}
    </div>
  </main>;
}

/*
 * ARTIFACT: client/src/components/workspaces/FounderOrganizationApprovals.jsx
 * VERSION: v1.10.0-DECISION-FIRST-PENDING-WORKSPACE
 * AUTHORITY BOUNDARY: Owner-only presentation; EOS authenticates, authorizes, decides and records.
 * TENANT POSTURE: Canonical WILSY company only; current tenant validated on every server operation.
 * FAIL-CLOSED POSTURE: Missing data/authorization never becomes approval or empty verified source.
 * FINANCIAL EXECUTION AUTHORITY: None. Kennel EOS exclusively owns financial execution.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
