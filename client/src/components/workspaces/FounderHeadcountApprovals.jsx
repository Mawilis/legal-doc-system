/**
 * TITLE: WILSY OS — Canonical Founder Headcount Decisions
 * VERSION: v1.3.4-AUTOMATIC-DECISION-EVIDENCE-READBACK
 * AUTHORITY: Python EOS headcount-requisition read and decision IAM exclusively.
 * EPITOME: Source-verified exact-tenant Founder Owner queue for compensating decisions.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/workspaces/FounderHeadcountApprovals.jsx
 * COLLABORATION / OWNERSHIP: Owner global authenticated chrome, HrDashboard independent decision component and EOS registry.
 * CERTIFICATION / UPDATE DATE: 2026-11-29
 * CHANGELOG: v1.3.4-AUTOMATIC-DECISION-EVIDENCE-READBACK checks saved decision evidence automatically on each authorized workspace load, making successful records green and non-actionable without requiring repeated user verification after navigation.
 * CHANGELOG: v1.3.3-TERMINAL-VERIFICATION-CONTROL turns a successful EOS readback into a green disabled Verified control for that record, prevents duplicate requests within the same authorized snapshot, and resets verification only when source state/scope is reloaded.
 * CHANGELOG: v1.3.2-INDEPENDENT-DECISION-READBACK adds explicit read-only comparison of displayed terminal decision evidence against a separately fetched persisted EOS requisition and fails closed on mismatch. Existing records are never rewritten.
 * CHANGELOG: v1.3.1-HISTORY-FIRST-ZERO-PENDING removes the redundant zero-pending notice and presents verified decision history directly beneath a compact source-owned status summary, preserving pending review, evidence, pagination and EOS authority.
 * CHANGELOG: v1.3.0-COMPACT-EXPANDABLE-DECISION-HISTORY renders compact, accessible source-backed decision rows with on-demand detailed evidence; one entry expanded at a time, reset across tenant/session/page changes, and no static audit cards by default.
 * CHANGELOG: v1.2.1 uses an additional authenticated, exact-tenant full-record read only when the older EOS overview omits terminal decision evidence; matches source ID/revision/status and retains fail-closed evidence validation without exposing principal IDs.
 * CHANGELOG: v1.2.0 shows approved and rejected requisitions with EOS-projected decision reference, timestamp, reason and basis after refresh, retaining pagination and verified-only display; terminal evidence is strict-validated before use.
 * CHANGELOG: v1.1.1 secures the nested EOS review action against inherited gold button text while preserving modal behavior and focus visibility.
 * CHANGELOG: v1.1.0 scopes high-contrast light-surface colors and webkit text fills against inherited Headquarters gold selectors, replaces cramped text with structured requisition fields, and preserves EOS verified read/decision gating.
 * CHANGELOG: v1.0.1 distinguishes canonical Founder designation failure, separately assigned Owner IAM denial and stale EOS route, while withholding unverified records.
 * CHANGELOG: v1.0.0 supplies a fail-closed exact-WILSY Owner view of existing headcount requisitions with server-owned maker flags, EOS status, audited compensating acknowledgement and refreshed source readback. No IAM is issued here.
 * COMPLIANCE: WCAG 2.2 AA; POPIA section 19; GDPR Article 32; AGENTS.md.
 * SECURITY / PRIVACY POSTURE: No credential storage; no requester identity, candidate PII, employee admission or synthetic records.
 * TENANT BOUNDARY: Exact canonical WILSY employer and selected EOS Owner session only.
 * AUTHORITY BOUNDARY: Backend independently requires assigned headcount decision permission and validates every compensating decision.
 * FINANCIAL AUTHORITY BOUNDARY: No financial execution, payroll or hiring authorization.
 */
import React, {useCallback, useEffect, useMemo, useRef, useState} from 'react';
import {useNavigate} from 'react-router-dom';
import {useAuth} from '../../contexts/authContext.jsx';
import {useTenants} from '../../contexts/tenantContext.jsx';
import api from '../../services/api.js';
import {HeadcountIndependentDecision} from '../hr/FounderHeadcountStart.jsx';


/*
 * All Founder review text is explicitly inked. The surrounding Headquarters
 * chrome may set golden text and -webkit-text-fill-color on descendants.
 * Scope overrides to this one light-surface application, not global chrome
 * and never recolor the approved status or primary-action semantics.
 */
const FOUNDER_HEADCOUNT_STYLES = `
.founderHeadcount { background:#f5f7fb; color:#142947 !important; -webkit-text-fill-color:#142947 !important; font-family:inherit; }
.founderHeadcount :is(h1,h2,h3,p,dt,dd,small,strong,label) {color:#142947 !important;-webkit-text-fill-color:#142947 !important;}
.founderHeadcount .fh-muted {color:#465d7b !important;-webkit-text-fill-color:#465d7b !important;}
.founderHeadcount .fh-page {max-width:1152px;margin:0 auto;display:grid;gap:18px;}
.founderHeadcount .fh-header {display:flex;align-items:flex-start;justify-content:space-between;gap:20px;flex-wrap:wrap;}
.founderHeadcount .fh-eyebrow {font-size:12px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;}
.founderHeadcount .fh-title {font-size:clamp(24px,2.2vw,32px);line-height:1.2;letter-spacing:-.025em;font-weight:800;margin:6px 0 8px;}
.founderHeadcount .fh-description {max-width:740px;line-height:1.6;font-size:14px;margin:0;}
.founderHeadcount .fh-panel {border:1px solid #cbd7e6;background:#fff;border-radius:14px;box-shadow:0 2px 12px #1027440a;overflow:hidden;}
.founderHeadcount .fh-panel-header {padding:18px 20px;display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap;border-bottom:1px solid #dce5f0;}
.founderHeadcount .fh-panel-heading {font-size:18px;font-weight:800;line-height:1.35;margin:0;}
.founderHeadcount .fh-panel-body {padding:18px 20px;display:grid;gap:14px;}
.founderHeadcount .fh-request {display:grid;grid-template-columns:minmax(0,1fr) auto;gap:22px;align-items:center;border:1px solid #ccd8e8;background:#fff;border-radius:12px;padding:18px;}
.founderHeadcount .fh-request-heading {display:flex;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:7px;}
.founderHeadcount .fh-request-title {font-size:18px;font-weight:800;line-height:1.3;margin:0;}
.founderHeadcount .fh-reference {font-size:12px;overflow-wrap:anywhere;margin:0 0 12px;}
.founderHeadcount .fh-fields {display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;}
.founderHeadcount .fh-field dt {font-size:11px;font-weight:800;letter-spacing:.05em;text-transform:uppercase;margin-bottom:4px;}
.founderHeadcount .fh-field dd {font-size:13px;line-height:1.4;font-weight:650;margin:0;overflow-wrap:anywhere;}
.founderHeadcount .fh-action {align-self:center;}
.founderHeadcount .fh-action button {background:#153e75 !important;color:#fff !important;-webkit-text-fill-color:#fff !important;border:1px solid #153e75 !important;border-radius:9px;padding:10px 16px;min-height:44px;min-width:142px;font-weight:800;}
.founderHeadcount .fh-action button:hover {background:#0d2b54 !important;border-color:#0d2b54 !important;}
.founderHeadcount .fh-action button:focus-visible {outline:3px solid #2563eb;outline-offset:3px;}
.founderHeadcount .fh-action button:disabled {opacity:.65;cursor:not-allowed;}

.founderHeadcount .fh-action > div {align-items:stretch;}
.founderHeadcount .fh-button {min-height:42px;padding:9px 14px;border:1px solid #9bb2d3;border-radius:9px;background:#fff !important;color:#173d77 !important;-webkit-text-fill-color:#173d77 !important;font-size:13px;font-weight:750;white-space:normal;line-height:1.3;}
.founderHeadcount .fh-button:hover {background:#eaf2fe !important;border-color:#315b96;}
.founderHeadcount .fh-button:focus-visible {outline:3px solid #2563eb;outline-offset:3px;}
.founderHeadcount .fh-button:disabled {opacity:.65;cursor:not-allowed;background:#f3f5f8 !important;color:#52627a !important;-webkit-text-fill-color:#52627a !important;}
.founderHeadcount .fh-button--verified,
.founderHeadcount .fh-button--verified:disabled {background:#e4f6eb !important;border-color:#16805a !important;color:#09623e !important;-webkit-text-fill-color:#09623e !important;opacity:1 !important;cursor:default;}

.founderHeadcount .fh-decision-approved {background:#047857 !important;color:#fff !important;-webkit-text-fill-color:#fff !important;border:1px solid #047857;border-radius:6px;padding:4px 9px;font-size:11px;font-weight:800;letter-spacing:normal;}
.founderHeadcount .fh-decision-rejected {background:#b91c1c !important;color:#fff !important;-webkit-text-fill-color:#fff !important;border:1px solid #b91c1c;border-radius:6px;padding:4px 9px;font-size:11px;font-weight:800;letter-spacing:normal;}
.founderHeadcount .fh-history-item {border:1px solid #ccd8e8;border-radius:10px;background:#fff;overflow:hidden;}
.founderHeadcount .fh-history-trigger {display:flex;align-items:center;gap:14px;width:100%;min-height:60px;padding:12px 16px;border:0;background:#fff !important;text-align:left;cursor:pointer;color:#142947 !important;-webkit-text-fill-color:#142947 !important;text-transform:none !important;letter-spacing:normal !important;}
.founderHeadcount .fh-history-trigger:hover {background:#f3f7fc !important;}
.founderHeadcount .fh-history-trigger:focus-visible {outline:3px solid #2563eb;outline-offset:-3px;}
.founderHeadcount .fh-history-primary {display:flex;align-items:center;gap:10px;flex-wrap:wrap;min-width:0;flex:1;}
.founderHeadcount .fh-history-title {font-size:15px;font-weight:750;color:#142947 !important;-webkit-text-fill-color:#142947 !important;}
.founderHeadcount .fh-history-date {font-size:13px;white-space:nowrap;}
.founderHeadcount .fh-history-chevron {font-size:20px;line-height:1;font-weight:600;min-width:18px;text-align:center;color:#465d7b !important;-webkit-text-fill-color:#465d7b !important;}
.founderHeadcount .fh-history-detail {padding:16px 18px 20px;border-top:1px solid #d5dfeb;display:grid;gap:16px;}
@media (max-width:480px){.founderHeadcount .fh-history-trigger {flex-wrap:wrap;gap:9px;padding:12px;}.founderHeadcount .fh-history-date {margin-left:0;}.founderHeadcount .fh-history-detail {padding:14px;}}
.founderHeadcount .fh-evidence {border-top:1px solid #d5dfeb;margin-top:12px;padding-top:12px;display:grid;gap:9px;}
.founderHeadcount .fh-panel-body--history {gap:10px;padding-top:12px;}
.founderHeadcount .fh-panel-body--history .fh-evidence {border-top:0;margin-top:0;padding-top:0;}
.founderHeadcount .fh-evidence-reason {border:1px solid #d5dfeb;background:#f8fafc;border-radius:8px;padding:12px;font-size:13px;line-height:1.6;white-space:pre-wrap;overflow-wrap:anywhere;}
.founderHeadcount .fh-decision-approved::selection, .founderHeadcount .fh-decision-rejected::selection {background:#34465b;color:#fff;}
.founderHeadcount .fh-status {display:inline-flex;align-items:center;border:1px solid #9a3c06;border-radius:6px;background:#b45309 !important;color:#fff !important;-webkit-text-fill-color:#fff !important;padding:4px 9px;font-size:11px;font-weight:800;letter-spacing:.03em;}
.founderHeadcount .fh-founder-note {margin:12px 0 0;font-size:12px;font-weight:650;line-height:1.55;}
.founderHeadcount .fh-pagination {display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;padding-top:5px;}
.founderHeadcount .fh-notice {border:1px solid #e7adad;border-radius:10px;background:#fff4f4;padding:16px;color:#761e1e !important;-webkit-text-fill-color:#761e1e !important;font-weight:700;}
.founderHeadcount .fh-notice * {color:#761e1e !important;-webkit-text-fill-color:#761e1e !important;}
@media (max-width:760px){.founderHeadcount .fh-request {grid-template-columns:1fr;}.founderHeadcount .fh-fields{grid-template-columns:1fr 1fr;}.founderHeadcount .fh-action{justify-self:start;}}
@media (max-width:480px){.founderHeadcount .fh-fields{grid-template-columns:1fr;}.founderHeadcount .fh-header{gap:10px;}.founderHeadcount .fh-panel-header{padding:14px;}.founderHeadcount .fh-panel-body{padding:14px;}.founderHeadcount .fh-request{padding:14px;}}
`;

const TENANT='WILSYTENANT-4CD2FZ4O';
const PAGE_SIZE=25;
const verified = (value,offset) => value?.schema==='WILSY-HEADCOUNT-OVERVIEW/V1'
  && value?.source==='EOS_HEADCOUNT_REQUISITIONS'
  && value?.tenant_id===TENANT
  && value.limit===PAGE_SIZE && value.offset===offset
  && Number.isSafeInteger(value.total) && value.total>=0
  && typeof value.hasMore==='boolean'
  && Array.isArray(value.items) && value.items.length<=PAGE_SIZE
  && value.items.every(item=>item && /^REQ-[A-F0-9]{24}$/.test(item.requisition_id)
    && typeof item.position_title==='string'
    && typeof item.department_id==='string'
    && Number.isSafeInteger(item.revision) && item.revision>=1
    && Number.isSafeInteger(item.headcount) && item.headcount>=1
    && typeof item.current_principal_is_maker==='boolean'
    && ['DRAFT','SUBMITTED','APPROVED','REJECTED'].includes(item.status)
    && (['APPROVED','REJECTED'].includes(item.status)
      ? item.decision_evidence !== null
        && typeof item.decision_evidence==='object'
        && typeof item.decision_evidence.decision_id==='string'
        && item.decision_evidence.decision_id.length>0
        && item.decision_evidence.decision === (item.status==='APPROVED'?'APPROVE':'REJECT')
        && typeof item.decision_evidence.reason==='string'
        && item.decision_evidence.reason.trim().length>0
        && typeof item.decision_evidence.decided_at==='string'
        && Number.isFinite(Date.parse(item.decision_evidence.decided_at))
        && (item.decision_evidence.decision_basis === null
          || item.decision_evidence.decision_basis === 'WILSY_CANONICAL_OWNER_HEADCOUNT_COMPENSATING_REVIEW_V1')
      : item.decision_evidence === null));

/**
 * Compatibility with an authenticated EOS that still serves the older bounded
 * overview contract. The canonical full-record endpoint is used only when
 * terminal evidence is missing; records are cross-checked against the overview
 * row and reduced to the same narrow display fields. Never manufacture a
 * decision from status alone or expose principal IDs in the UI.
 */
export const hydrateHeadcountDecisionEvidence = (overview, register) => {
  if (register?.schema !== 'WILSY-HEADCOUNT-REQUISITIONS/V1'
      || register?.tenant_id !== TENANT || !Array.isArray(register?.items)) {
    throw new Error('HEADCOUNT_DECISION_SOURCE_MISMATCH');
  }
  const records = new Map();
  for (const record of register.items) {
    if (!record || record.tenant_id !== TENANT
        || !/^REQ-[A-F0-9]{24}$/.test(record.requisition_id)
        || records.has(record.requisition_id)) {
      throw new Error('HEADCOUNT_DECISION_SOURCE_MISMATCH');
    }
    records.set(record.requisition_id, record);
  }
  return {...overview, items:overview.items.map(item=>{
    if (!['APPROVED','REJECTED'].includes(item.status)
        || item.decision_evidence !== undefined) return item;
    const record=records.get(item.requisition_id);
    if (!record || record.status!==item.status || record.revision!==item.revision
        || record.position_title!==item.position_title
        || record.department_id!==item.department_id
        || record.work_location!==item.work_location
        || record.headcount!==item.headcount
        || typeof record.fingerprint!=='string'
        || !/^[a-f0-9]{128}$/i.test(record.fingerprint)) {
      throw new Error('HEADCOUNT_DECISION_SOURCE_MISMATCH');
    }
    const approval=record.approval;
    if (!approval || typeof approval!=='object' || Array.isArray(approval)) {
      throw new Error('HEADCOUNT_DECISION_SOURCE_MISMATCH');
    }
    return {...item, decision_evidence:{
      decision_id:approval.decision_id,
      decision:approval.decision,
      reason:approval.reason,
      decided_at:approval.decided_at,
      decision_basis:approval.decision_basis ?? null,
    }};
  })};
};

export default function FounderHeadcountApprovals({embedded=false,onReturnToHeadquarters}={}){
  const auth=useAuth()||{};
  const {activeTenant}=useTenants();
  const navigate=useNavigate();
  const user=auth.user||{};
  const activeTenantId=activeTenant?.tenantId||activeTenant?.tenant_id||activeTenant?.id;
  const allowed=user.role==='tenant_owner' && user.tenantId===TENANT
    && auth.tenantId===TENANT && activeTenantId===TENANT
    && typeof user.id==='string' && !!user.id;
  const scope=[user.id,user.role,user.tenantId,auth.sessionGeneration,activeTenantId].join('|');
  const scopeRef=useRef(scope);
  scopeRef.current=scope;
  const [state,setState]=useState({status:'PENDING',items:[],total:0,hasMore:false,error:''});
  const [offset,setOffset]=useState(0);
  const [expandedDecisionId,setExpandedDecisionId]=useState(null);
  const [evidenceChecks,setEvidenceChecks]=useState({});
  const evidenceInFlight=useRef(new Set());
  const evidenceSerial=useRef(0);
  const load=useCallback(async()=>{
    // A previous verification never certifies a subsequently refreshed snapshot.
    evidenceSerial.current+=1;
    evidenceInFlight.current.clear();
    setEvidenceChecks({});
    const requestedScope=scope;
    if(!allowed){setState({status:'DENIED',items:[],total:0,hasMore:false,error:'OWNER_SESSION_REQUIRED'});return;}
    setState(previous=>({...previous,status:'PENDING',error:''}));
    try{
      const result=await api.get('/hr/headcount-requisitions/overview',{
        params:{limit:PAGE_SIZE,offset},headers:{'X-Tenant-ID':TENANT}
      });
      if(scopeRef.current!==requestedScope)return;
      const original=result?.data;
      const needsEvidence=original?.schema==='WILSY-HEADCOUNT-OVERVIEW/V1'
        && original?.tenant_id===TENANT && Array.isArray(original.items)
        && original.items.some(item=>['APPROVED','REJECTED'].includes(item?.status)
          && item.decision_evidence===undefined);
      let authoritative=original;
      if (needsEvidence) {
        // The older EOS overview omitted decision details. An independent
        // exact-tenant authorized read supplies persisted evidence, not UI
        // reconstruction or a fabricated success message.
        const register=await api.get('/hr/headcount-requisitions',{
          headers:{'X-Tenant-ID':TENANT},
        });
        if(scopeRef.current!==requestedScope)return;
        authoritative=hydrateHeadcountDecisionEvidence(original,register?.data);
      }
      if(!verified(authoritative,offset))throw new Error('HEADCOUNT_OVERVIEW_CONTRACT_INVALID');
      setState({status:'VERIFIED',items:authoritative.items,total:authoritative.total,hasMore:authoritative.hasMore,error:''});
    }catch(error){
      if(scopeRef.current!==requestedScope)return;
      const detail=error?.response?.data?.detail;
      const reason=typeof detail==='string' ? detail
        :typeof detail?.error_code==='string' ? detail.error_code
        :typeof error?.response?.data?.error_code==='string' ? error.response.data.error_code
        :null;
      const code=error?.response?.status===403
        ? reason==='HEADCOUNT_FOUNDER_DESIGNATION_REQUIRED'
          ? 'HEADCOUNT_FOUNDER_DESIGNATION_REQUIRED'
          : 'HEADCOUNT_OWNER_READ_PERMISSION_DENIED'
        :error?.response?.status===401?'OWNER_SESSION_INVALID'
        :error?.response?.status===404?'HEADCOUNT_OWNER_ROUTE_UNAVAILABLE'
        :error?.message==='HEADCOUNT_OVERVIEW_CONTRACT_INVALID'?'HEADCOUNT_OVERVIEW_CONTRACT_INVALID'
        :error?.message==='HEADCOUNT_DECISION_SOURCE_MISMATCH'?'HEADCOUNT_DECISION_SOURCE_MISMATCH'
        :'HEADCOUNT_SOURCE_UNAVAILABLE';
      setState({status:'ERROR',items:[],total:0,hasMore:false,error:code});
    }
  },[allowed,scope,offset]);
  useEffect(()=>{load();},[load]);
  const submitted=useMemo(()=>state.items.filter(item=>item.status==='SUBMITTED'),[state.items]);
  const decided=useMemo(()=>state.items.filter(item=>item.status==='APPROVED'||item.status==='REJECTED'),[state.items]);
  // A selected record must always belong to the current verified employer page.
  const visibleExpandedId=state.status==='VERIFIED' && decided.some(item=>item.requisition_id===expandedDecisionId)
    ? expandedDecisionId : null;
  useEffect(()=>{evidenceSerial.current+=1;evidenceInFlight.current.clear();setEvidenceChecks({});setExpandedDecisionId(null);},[scope,offset]);
  const verifyPersistedDecision=async item=>{
    if(state.status!=='VERIFIED' || evidenceInFlight.current.has(item.requisition_id) ||
       ['PENDING','VERIFIED'].includes(evidenceChecks[item.requisition_id]?.status))return;
    evidenceInFlight.current.add(item.requisition_id);
    const sequence=evidenceSerial.current;
    const requestedScope=scopeRef.current;
    const requestedOffset=offset;
    setEvidenceChecks(previous=>({...previous,[item.requisition_id]:{status:'PENDING',message:'Checking the persisted EOS requisition…'}}));
    try{
      const response=await api.get('/hr/headcount-requisitions',{headers:{'X-Tenant-ID':TENANT}});
      if(sequence!==evidenceSerial.current || requestedScope!==scopeRef.current || requestedOffset!==offset)return;
      const register=response?.data;
      if(register?.schema!=='WILSY-HEADCOUNT-REQUISITIONS/V1' ||
        register?.tenant_id!==TENANT || !Array.isArray(register.items))throw new Error('REGISTER_UNVERIFIED');
      const matches=register.items.filter(record=>record?.requisition_id===item.requisition_id);
      if(matches.length!==1)throw new Error('RECORD_UNVERIFIED');
      const record=matches[0], approval=record.approval, evidence=item.decision_evidence;
      if(record.tenant_id!==TENANT || record.status!==item.status ||
        record.revision!==item.revision || record.position_title!==item.position_title ||
        record.department_id!==item.department_id || record.work_location!==item.work_location ||
        record.headcount!==item.headcount || typeof record.fingerprint!=='string' ||
        !/^[a-f0-9]{128}$/i.test(record.fingerprint) || !approval ||
        approval.decision_id!==evidence.decision_id || approval.decision!==evidence.decision ||
        approval.reason!==evidence.reason || approval.decided_at!==evidence.decided_at ||
        (approval.decision_basis??null)!==(evidence.decision_basis??null))
        throw new Error('DECISION_EVIDENCE_MISMATCH');
      setEvidenceChecks(previous=>({...previous,[item.requisition_id]:{status:'VERIFIED',message:'Persisted EOS record matches this decision reference, revision, reason, timestamp and basis.'}}));
    }catch(error){
      if(sequence!==evidenceSerial.current || requestedScope!==scopeRef.current || requestedOffset!==offset)return;
      setEvidenceChecks(previous=>({...previous,[item.requisition_id]:{status:'FAILED',
        message:'Independent EOS readback could not verify this decision. No record was changed.'}}));
    }finally{
      if(sequence===evidenceSerial.current) evidenceInFlight.current.delete(item.requisition_id);
    }
  };
  // Navigation remounts this workspace. A successful readback must be obtained
  // automatically from EOS, never reconstructed from previous browser state.
  // One authenticated register read verifies all terminal records on this page.
  useEffect(()=>{
    if(!allowed || state.status!=='VERIFIED')return undefined;
    const terminal=state.items.filter(item=>item.status==='APPROVED'||item.status==='REJECTED');
    if(!terminal.length)return undefined;
    const sequence=evidenceSerial.current;
    const requestedScope=scopeRef.current;
    let current=true;
    for(const item of terminal)evidenceInFlight.current.add(item.requisition_id);
    setEvidenceChecks(previous=>{
      const next={...previous};
      for(const item of terminal)next[item.requisition_id]={
        status:'PENDING',message:'Checking the persisted EOS requisition…',
      };
      return next;
    });
    api.get('/hr/headcount-requisitions',{headers:{'X-Tenant-ID':TENANT}})
      .then(response=>{
        if(!current||sequence!==evidenceSerial.current||requestedScope!==scopeRef.current)return;
        const register=response?.data;
        if(register?.schema!=='WILSY-HEADCOUNT-REQUISITIONS/V1' ||
          register?.tenant_id!==TENANT || !Array.isArray(register.items))throw new Error('REGISTER_UNVERIFIED');
        const outcomes={};
        for(const item of terminal){
          const matches=register.items.filter(record=>record?.requisition_id===item.requisition_id);
          const record=matches.length===1?matches[0]:null;
          const approval=record?.approval,evidence=item.decision_evidence;
          const matchesEvidence=record && record.tenant_id===TENANT &&
            record.status===item.status && record.revision===item.revision &&
            record.position_title===item.position_title && record.department_id===item.department_id &&
            record.work_location===item.work_location && record.headcount===item.headcount &&
            typeof record.fingerprint==='string' && /^[a-f0-9]{128}$/i.test(record.fingerprint) &&
            approval && approval.decision_id===evidence.decision_id &&
            approval.decision===evidence.decision && approval.reason===evidence.reason &&
            approval.decided_at===evidence.decided_at &&
            (approval.decision_basis??null)===(evidence.decision_basis??null);
          outcomes[item.requisition_id]=matchesEvidence
            ? {status:'VERIFIED',message:'Persisted EOS record matches this decision reference, revision, reason, timestamp and basis.'}
            : {status:'FAILED',message:'Independent EOS readback could not verify this decision. No record was changed.'};
        }
        setEvidenceChecks(previous=>({...previous,...outcomes}));
      })
      .catch(()=>{
        if(!current||sequence!==evidenceSerial.current||requestedScope!==scopeRef.current)return;
        setEvidenceChecks(previous=>{
          const next={...previous};
          for(const item of terminal)next[item.requisition_id]={
            status:'FAILED',message:'Independent EOS readback could not verify this decision. No record was changed.',
          };
          return next;
        });
      })
      .finally(()=>{
        if(current&&sequence===evidenceSerial.current)
          for(const item of terminal)evidenceInFlight.current.delete(item.requisition_id);
      });
    return ()=>{current=false;};
  },[allowed,state,scope,offset]);
  if(!allowed)return <main className="p-6 text-slate-900" role="alert">Canonical WILSY Owner session required. No requisition data was disclosed.</main>;
  return <main className="founderHeadcount min-h-[65vh] p-4 sm:p-7" data-testid="founder-headcount-decisions">
    <style>{FOUNDER_HEADCOUNT_STYLES}</style>
    <div className="fh-page">
      <header className="fh-header">
        <div>
          <p className="fh-eyebrow fh-muted">People / Wilsy employer</p>
          <h1 className="fh-title">Founder headcount decisions</h1>
          <p className="fh-description fh-muted">Review submitted requisitions and record an accountable Founder decision. A compensating Founder review is not independent approval.</p>
        </div>
        <button type="button" onClick={()=>{if(embedded&&typeof onReturnToHeadquarters==='function'){onReturnToHeadquarters();return;}navigate(new URLSearchParams(window.location.search).get('returnTo')==='people-governance'?'/headquarters?section=hr-workspace':'/headquarters');}} className="fh-button">{embedded||new URLSearchParams(window.location.search).get('returnTo')==='people-governance'?'Back to People Governance':'Back to Headquarters'}</button>
      </header>
      <section className="fh-panel" aria-label="Authorized headcount review">
        <div className="fh-panel-header">
          <h2 className="fh-panel-heading">{state.status==='VERIFIED' && submitted.length===0?'Headcount activity':'Awaiting Founder decision'}</h2>
          <button type="button" disabled={state.status==='PENDING'} onClick={load}
            className="fh-button">Refresh requests</button>
        </div>
        {state.status==='PENDING'&&<p role="status" className="mt-4 text-sm text-slate-700">Checking current EOS headcount authority…</p>}
        {state.status==='ERROR'&&<p role="alert" className="mt-4 rounded-lg border border-red-300 bg-red-50 p-4 text-sm font-semibold text-red-950">{state.error==='HEADCOUNT_FOUNDER_DESIGNATION_REQUIRED'
          ?'EOS did not verify the unique active Founder designation for this principal and employer. The Owner session alone does not establish Founder status. No records were disclosed.'
          :state.error==='HEADCOUNT_OWNER_READ_PERMISSION_DENIED'
            ?'EOS denied headcount read for your selected Owner session. The running EOS may be outdated, or the current Owner role assignment may lack headcount read authority. Revalidate the EOS process and current IAM assignment; this page cannot issue permissions.'
          :state.error==='HEADCOUNT_OWNER_ROUTE_UNAVAILABLE'
            ?'The running Python EOS has no canonical headcount overview endpoint. Restart the updated backend from the exact HR14 branch; refreshing the browser cannot update server routes.'
          :state.error==='OWNER_SESSION_INVALID'?'Owner session expired. Sign in again to revalidate EOS authority.'
          :state.error==='HEADCOUNT_OVERVIEW_CONTRACT_INVALID'
            ?'The running EOS returned a headcount overview that does not match the authorized display contract. Restart the updated Python EOS process and refresh this page. No unverified decision was displayed.'
          :state.error==='HEADCOUNT_DECISION_SOURCE_MISMATCH'
            ?'The headcount overview and persisted requisition evidence did not match. No decision has been inferred. Verify the Python EOS version and retry the authorized read.'
          :'EOS did not verify the headcount register. No requisitions have been represented as empty. Diagnostic: '+state.error}</p>}
        {state.status==='VERIFIED'&&<div className={submitted.length===0?'fh-panel-body fh-panel-body--history':'fh-panel-body'}>
          <p className="fh-muted text-sm" role="status">{submitted.length===0
            ? `No decisions awaiting on this verified page · ${state.total} total requisitions`
            : `${submitted.length} awaiting a decision on this page · ${state.total} total requisitions`}</p>
          {submitted.map(item=><article key={item.requisition_id} className="fh-request">
            <div className="min-w-0">
                <div className="fh-request-heading"><h3 className="fh-request-title">{item.position_title}</h3><span className="fh-status">SUBMITTED</span></div>
                <p className="fh-reference fh-muted">{item.requisition_id}</p>
                <dl className="fh-fields"><div className="fh-field"><dt>Department</dt><dd>{item.department_id}</dd></div><div className="fh-field"><dt>Work location</dt><dd>{item.work_location}</dd></div><div className="fh-field"><dt>Requested seats</dt><dd>{item.headcount}</dd></div></dl>
                <p className="fh-founder-note fh-muted">{item.current_principal_is_maker?'Founder acknowledgement required before deciding':'EOS will verify independent reviewer eligibility'}</p>
              </div>
              <div className="fh-action"><HeadcountIndependentDecision tenantId={TENANT} admitted={true} founderOwnerMode={true}
                requisition={{id:item.requisition_id,title:item.position_title,department:item.department_id,location:item.work_location,
                  headcount:item.headcount,revision:item.revision,status:item.status,current_principal_is_maker:item.current_principal_is_maker}}
                onDecided={load}/></div>
          </article>)}
          <section aria-label="Decision history" className="fh-evidence">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h2 className="fh-panel-heading">Decision history</h2>
              <p className="fh-muted text-sm">{decided.length} decided requisition(s) on this verified page</p>
            </div>
            {decided.length===0&&<p className="fh-muted text-sm">No recorded approvals or rejections on this page.</p>}
            {decided.map(item=>{
              const expanded=visibleExpandedId===item.requisition_id;
              const detailId='founder-decision-'+item.requisition_id;
              return <article key={item.requisition_id} className="fh-history-item">
                <button type="button" className="fh-history-trigger"
                  aria-expanded={expanded} aria-controls={detailId}
                  onClick={()=>setExpandedDecisionId(expanded?null:item.requisition_id)}>
                  <span className="fh-history-primary">
                    <span className="fh-history-title">{item.position_title}</span>
                    <span className={item.status==='APPROVED'?'fh-decision-approved':'fh-decision-rejected'}>
                      {item.status==='APPROVED'?'Approved':'Rejected'}
                    </span>
                  </span>
                  <span className="fh-history-date fh-muted">
                    <time dateTime={item.decision_evidence.decided_at}>
                      {new Date(item.decision_evidence.decided_at).toLocaleDateString()}
                    </time>
                  </span>
                  <span className="fh-history-chevron" aria-hidden="true">{expanded?'−':'+'}</span>
                </button>
                {expanded && <div id={detailId} className="fh-history-detail">
                  <p className="fh-reference fh-muted">{item.requisition_id}</p>
                  <dl className="fh-fields">
                    <div className="fh-field"><dt>Department</dt><dd>{item.department_id}</dd></div>
                    <div className="fh-field"><dt>Work location</dt><dd>{item.work_location}</dd></div>
                    <div className="fh-field"><dt>Requested seats</dt><dd>{item.headcount}</dd></div>
                    <div className="fh-field">
                      <dt>Decision recorded</dt>
                      <dd><time dateTime={item.decision_evidence.decided_at}>
                        {new Date(item.decision_evidence.decided_at).toLocaleString()}
                      </time></dd>
                    </div>
                    <div className="fh-field"><dt>Decision reference</dt><dd>{item.decision_evidence.decision_id}</dd></div>
                    <div className="fh-field"><dt>Decision basis</dt>
                      <dd>{item.decision_evidence.decision_basis==='WILSY_CANONICAL_OWNER_HEADCOUNT_COMPENSATING_REVIEW_V1'
                        ? 'Founder compensating review' : 'Independent review'}</dd>
                    </div>
                  </dl>
                  <div>
                    <p className="fh-muted text-xs font-bold">Recorded decision reason</p>
                    <p className="fh-evidence-reason">{item.decision_evidence.reason}</p>
                    {/\[[^\]\r\n]{8,300}\]/.test(item.decision_evidence.reason) &&
                      <p role="note" className="mt-2 text-sm font-semibold text-amber-900">Historical decision contains unfinished drafting instructions. The original EOS audit reason is preserved unchanged; future decisions require completed wording.</p>}
                  </div>
                  <div className="flex flex-wrap items-center gap-3">
                    {evidenceChecks[item.requisition_id]?.status==='FAILED'
                      ? <button type="button" className="fh-button"
                          onClick={()=>void verifyPersistedDecision(item)}>Retry EOS verification</button>
                      : <button type="button"
                          className={evidenceChecks[item.requisition_id]?.status==='VERIFIED'?'fh-button fh-button--verified':'fh-button'}
                          disabled aria-label={evidenceChecks[item.requisition_id]?.status==='VERIFIED'?'Verified against saved EOS record':'Checking saved EOS record'}>
                          {evidenceChecks[item.requisition_id]?.status==='VERIFIED'?'✓ Verified':'Verifying…'}
                        </button>}
                    {evidenceChecks[item.requisition_id]?.status &&
                      <p role={evidenceChecks[item.requisition_id].status==='FAILED'?'alert':'status'} className="fh-muted text-sm">{evidenceChecks[item.requisition_id].message}</p>}
                  </div>
                </div>}
              </article>;
            })}
</section>
          <div className="fh-pagination">
            <button type="button" disabled={offset===0} onClick={()=>setOffset(v=>Math.max(0,v-PAGE_SIZE))}
              className="fh-button">Previous</button>
            <span className="text-xs font-semibold text-slate-700">Records {offset+1}–{Math.min(offset+PAGE_SIZE,state.total)} of {state.total}</span>
            <button type="button" disabled={!state.hasMore} onClick={()=>setOffset(v=>v+PAGE_SIZE)}
              className="fh-button">Next</button>
          </div>
        </div>}
      </section>
    </div>
  </main>;
}

// ARTIFACT: client/src/components/workspaces/FounderHeadcountApprovals.jsx
// VERSION: v1.3.4-AUTOMATIC-DECISION-EVIDENCE-READBACK
// AUTHORITY BOUNDARY: EOS-assigned Owner headcount read and decision IAM; no grant.
// TENANT POSTURE: Canonical WILSY only, session scoped.
// FAIL-CLOSED POSTURE: Unverified reads and command outcomes are never treated as successes.
// FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
// END OF WILSY OS SOVEREIGN ARTIFACT
