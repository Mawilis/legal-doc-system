/**
 * TITLE: WILSY OS governed interview standards workbench
 * VERSION: v1.16.0-COMPACT-APPROVAL-HANDOFF
 * AUTHORITY: WILSY OS Core Governance
 * EPITOME: Productive role-question preparation, maker submission and independent
 *   HR Director plan decisions visible even before any candidate is admitted.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/hr/HrInterviewPlanWorkbench.jsx
 * COLLABORATION / OWNERSHIP: Hiring Interview workspace and HR plan transport.
 * CERTIFICATION / UPDATE DATE: 2026-12-15
 * CHANGELOG: v1.16.0-COMPACT-APPROVAL-HANDOFF consolidates approval truth into one compact sentence-case card, keeps independent decisions amber and collapses only after exact EOS decision readback.
 * HISTORICAL CHANGELOG: v1.15.1-INTERVIEW-PREPARATION-SEMANTIC-DRAFT paints saved drafts amber as outstanding preparation.
 * HISTORICAL CHANGELOG: v1.15.0-INTERVIEW-PREPARATION-COMPACT-QUEUE keeps the actionable queue visible while standards are open, presents compact expandable competencies, exposes role/department names, and keeps unsaved preparation and save actions visible without changing EOS plan authority.
 * HISTORICAL CHANGELOG: v1.14.4-FOCUSED-ASSESSMENT-PREPARATION compacts rubric controls and emits verified plan refresh.
 * HISTORICAL CHANGELOG: v1.14.3-APPROVED-STANDARD-NO-REPREPARATION hides the primary assessment preparation command when an approved plan already exists for the exact selected role; retains independent maker-checker authority and approved source evidence.
 * HISTORICAL CHANGELOG: v1.14.2-SAME-PRINCIPAL-DIRECTOR-TRUTH binds the verified candidate requisition to interview standards and distinguishes amber blocked reviewer handoff from Manager action; no authorization changes.
 * CHANGELOG: v1.14.3-APPROVED-STANDARD-NO-REPREPARATION explicitly reports same-principal Director ineligibility in the handoff and opened plan without enabling a decision, and preserves independent EOS authority.
 * HISTORICAL CHANGELOG: v1.14.0-HR-DIRECTOR-EXACT-PLAN-DEEPLINK opens only an actually fetched current SUBMITTED plan referenced by Director Overview; no URL alone can introduce authority or source state.\n * HISTORICAL CHANGELOG: v1.13.0-HR-DIRECTOR-APPROVED-REQUISITION-DEEPLINK accepts Director Overview requisition deep link only when it matches current authorized approved role options, preserving source read and maker-checker.\n * HISTORICAL CHANGELOG: v1.12.0-HR20-SOURCE-BOUND-APPROVAL-HANDOFF maps EOS SUBMITTED to a purple pending handoff with capacity-aware HR Director decision and status refresh, maps approved readback to a green scheduling signal, and replaces generic completed-decision copy with explicit next actions. Maker-checker is unchanged.
 * HISTORICAL CHANGELOG: v1.11.0-HR20-NO-GOLD-TYPOGRAPHY-GUARD removes redundant instructional microcopy, forbids amber/gold UI palette in interview standards, and scopes normal-case readable small-copy typography against inherited uppercase/large styles.
 * HISTORICAL CHANGELOG: v1.10.1-HR20-REASON-LENGTH-BOUND bounds the role-aware reason strings within the existing 120-character EOS decision reason contract without changing the API.
 * HISTORICAL CHANGELOG: v1.10.0-HR20-ROLE-AWARE-REASON-SUGGESTIONS replaces inherited pale-gold plan metadata with readable navy and gives draft-makers three role-aware editable submission reasons plus an explicit Other option; all reasons remain intentional user selections and EOS remains authoritative.
 * HISTORICAL CHANGELOG: v1.9.1-HR20-DARK-TEXT-LIGHT-PURPLE-ACTION keeps primary approval action dark-purple ink on a light-purple background and readable dark ink when disabled.
 * HISTORICAL CHANGELOG: v1.9.0-HR20-APPROVAL-ACTION-FIRST-ACCESSIBLE surfaces the draft submission or checker action before rubric details, collapses long source IDs and per-competency anchors, and enforces readable button/text states without altering EOS maker-checker.
 * HISTORICAL CHANGELOG: v1.8.0-HR20-COMPACT-STANDARDS-TASK-STRIP makes interview standards a concise, functional inline role-picker strip rather than a full-width static header, preserving governed preparation and decisions.
 * HISTORICAL CHANGELOG: v1.7.0-HR20-AUTOLINK-APPROVED-REQUISITION removes manual source-reference entry and binds approved requisition evidence server-side; no independent job-analysis approval is inferred.
 * HISTORICAL CHANGELOG: v1.6.0-HR20-ONE-STEP-TEMPLATE-PREPARATION loads editable drafts on preparation/family choice, removes duplicate load buttons, and links only source-backed job-analysis references.
 * HISTORICAL CHANGELOG: v1.5.0-HR20-CALIBRATED-RATING-EDITOR distinguishes anchor preparation from candidate scoring with compact, accessible rating descriptions.
 * HISTORICAL CHANGELOG: v1.4.0-HR20-GLOBAL-INTERVIEW-LIBRARY integrates a searchable occupational-family template catalogue with selected-role recommendations, detached draft adoption and unchanged EOS approvals.
 * HISTORICAL CHANGELOG: v1.3.0-HR19-ROLE-TEMPLATE-PRODUCTIVITY adds editable, non-authoritative job-specific interview templates, readable form text, percentage weights and a task-focused composer.
 * HISTORICAL CHANGELOG: v1.2.1-HR19-EMPTY-PLAN-JSX-CLOSURE closes conditional empty-plan JSX before mapping plan rows, restoring valid React syntax.
 * HISTORICAL CHANGELOG: v1.2.0-HR19-ACTIONABLE-PENDING-CONTRAST fixes legacy text-fill and provides amber actionable missing-plan guidance.
 * HISTORICAL CHANGELOG: v1.1.1-HR19-JSX-PARSE-REPAIR removes unmatched JSX expression brace after pending source status.
 * HISTORICAL CHANGELOG: v1.1.0-HR19-READABLE-TASK-FIRST-STANDARDS restores strong contrast, removes permanent disclaimer and surfaces next actions.
 * HISTORICAL CHANGELOG: v1.0.0-HR19-INTERVIEW-PLAN-OPERATIONS implements actual job-based
 *   source plan preparation, independently approved status/readback and role history.
 * COMPLIANCE: AGENTS.md; POPIA section 19; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: No candidate PII or notes; no claimed rubric approval.
 * TENANT BOUNDARY: Scoped role, tenant and signed-in capacity, all server rechecked.
 * AUTHORITY BOUNDARY: Maker/checker distinct EOS routes; no inferred IAM grants.
 * FINANCIAL AUTHORITY BOUNDARY: No candidate acceptance or financial execution.
 */
import React,{useEffect,useRef,useState} from 'react';
import * as hrService from '../../services/hrService';
import {listInterviewTemplates,recommendInterviewTemplate,createInterviewTemplateDraft} from './interviewTemplateLibrary.js';

const categories=[
  ['role_competence','Role competence'],
  ['problem_solving','Problem solving'],
  ['communication','Communication'],
  ['professional_conduct','Professional conduct'],
];
const ink='#143452';
const subtle='#49617b';
const control={
  minHeight:42,border:'1px solid #aabfd8',borderRadius:8,
  background:'#fff',color:ink,padding:'9px 11px',width:'100%',
  fontSize:13,
};
const action={
  minHeight:42,padding:'9px 13px',fontSize:13,fontWeight:750,
  border:'1px solid #acc0d8',borderRadius:8,
  background:'#fff',color:'#173c70',cursor:'pointer',
};
const paint={
  DRAFT:['#fff7ed','#854d0e'],SUBMITTED:['#ffedd5','#854d0e'],
  APPROVED:['#dcfce7','#166534'],REJECTED:['#fee2e2','#991b1b'],
};
/**
 * @description Generate three role-aware reviewer suggestions, never a factual
 * claim of completed review. User selection is explicit and remains editable.
 * @param {string} title - Approved requisition title (not an applicant attribute).
 * @returns {string[]} Three bounded, neutral submission reasons.
 */
export const suggestInterviewStandardSubmissionReasons=(title='')=>{
  const normalized=String(title).toLocaleLowerCase();
  const role=normalized.includes('architect')?'architecture':
    /engineer|develop|software|technical|it /.test(normalized)?'technical':
    /sales|account|business development/.test(normalized)?'commercial':
    /finance|accountant|audit/.test(normalized)?'financial':
    /hr|people|recruit|talent/.test(normalized)?'people':
    /operation|logistics|supply/.test(normalized)?'operations':'role';
  const contexts={
    architecture:['architecture decisions and control trade-offs','solution reliability and operational risk','stakeholder communication and design accountability'],
    technical:['technical competence and quality controls','problem diagnosis and verified delivery','collaboration and maintainable engineering'],
    commercial:['customer outcomes and ethical selling','commercial judgement and pipeline discipline','cross-functional customer communication'],
    financial:['financial controls and accountable reporting','risk assessment and evidence-based decisions','professional judgement and compliance'],
    people:['fair, job-related candidate evaluation','people policy and employment compliance','stakeholder communication and confidentiality'],
    operations:['service continuity and process improvement','operational incident response and control','cross-team execution and measurable outcomes'],
    role:['role-related capability and work outcomes','problem solving and professional judgement','communication and accountable conduct'],
  };
  const [one,two,three]=contexts[role];
  return [
    'Submit scoring anchors for independent review of '+one+'.',
    'Request HR Director validation of role-based criteria for '+two+'.',
    'Seek independent confirmation that the assessment fairly evaluates '+three+'.',
  ];
};
const emptyCriteria=()=>categories.map(([code])=>({
  code,question:'',anchors:{'1':'','3':'','5':''},weight_basis_points:2500,
}));

/**
 * @description Resolve a source-backed human role label without making a raw
 * requisition identifier the primary user-facing value.
 * @param {object|null} role - Current EOS-approved requisition projection.
 * @param {Record<string,string>} departmentNames - Exact tenant department map.
 * @returns {string} Human-readable role and department label.
 */
export const formatInterviewRoleLabel=(role,departmentNames={})=>{
  if(!role)return 'Approved position';
  const title=role.title||role.position_title||'Approved position';
  const department=departmentNames[role.department]
    ||departmentNames[role.department_id]
    ||role.department_name
    ||role.departmentName
    ||(role.department && !/^DEPT[-_]/i.test(String(role.department)) ? role.department : null)
    ||'Department unavailable';
  return `${title} · ${department}`;
};

/**
 * @description Accept only a complete source-supplied role rubric when one is
 * present on a governed requisition projection. Generic catalogue starters are
 * otherwise clearly labelled as editable preparation, never as job analysis.
 * @param {object|null} role - Current source-owned approved role.
 * @returns {{criteria:Array,label:string}|null} Detached source rubric or null.
 */
const sourceRoleDraft=(role)=>{
  const source=role?.interview_plan||role?.interviewPlan||role?.job_analysis;
  const rows=Array.isArray(source?.criteria)?source.criteria:
    Array.isArray(role?.interview_criteria)?role.interview_criteria:null;
  if(!rows||rows.length!==categories.length)return null;
  const criteria=categories.map(([code])=>{
    const row=rows.find(item=>item?.code===code);
    if(!row||typeof row.question!=='string'||!row.question.trim()
      ||!row.anchors||!['1','3','5'].every(mark=>typeof row.anchors[mark]==='string'))return null;
    return {code,question:row.question.trim(),anchors:{'1':row.anchors['1'].trim(),'3':row.anchors['3'].trim(),'5':row.anchors['5'].trim()},weight_basis_points:Number(row.weight_basis_points)||2500};
  });
  if(criteria.some(row=>!row)||criteria.reduce((sum,row)=>sum+row.weight_basis_points,0)!==10000)return null;
  return {criteria,label:source?.label||'Approved role source rubric'};
};

/**
 * @description Show task-first source-issued interview assessment policies.
 * @param {{tenantId:string,scopeKey:string,principalId:string,
 *   capacity:string,approvedRoles:Array}} props - Exact authenticated HR context.
 * @returns {React.ReactElement} Accessible sourced plan preparation and decisions.
 */
export default function HrInterviewPlanWorkbench({
  tenantId,scopeKey,principalId,capacity,approvedRoles=[],departmentNames={},focusedRequisitionId=null,onEditorActiveChange,onPlansChanged,
}) {
  const [roleId,setRoleId]=useState('');
  const [plans,setPlans]=useState([]);
  const [status,setStatus]=useState('SELECT_ROLE');
  const [busy,setBusy]=useState(false);
  const [message,setMessage]=useState('');
  const [expanded,setExpanded]=useState(false);
  const [libraryOpen,setLibraryOpen]=useState(false);
  useEffect(()=>{onEditorActiveChange?.(expanded);return ()=>onEditorActiveChange?.(false);},[expanded,onEditorActiveChange]);
  const [selected,setSelected]=useState('');
  const [criteria,setCriteria]=useState(emptyCriteria);
  const [templateNotice,setTemplateNotice]=useState('');
  const [templateId,setTemplateId]=useState('general');
  const [templateSearch,setTemplateSearch]=useState('');
  const [decisionReason,setDecisionReason]=useState('');
  const [reasonMode,setReasonMode]=useState('');
  const [decisionAction,setDecisionAction]=useState('APPROVE');
  const operationKey=useRef(null);
  const fence=useRef(0);
  const approved=approvedRoles.filter(row=>row?.id&&row?.status==='APPROVED');
  const isMaker=capacity==='tenant_hr_manager';
  const isChecker=capacity==='tenant_hr_director';
  const canIndependentlyDecide=plan=>isChecker&&plan.created_by_principal_id!==principalId;
  const role=approved.find(row=>row.id===roleId);
  const roleLabel=formatInterviewRoleLabel(role,departmentNames);
  const current=plans.find(row=>row.plan_id===selected);
  const approvedPlans=plans.filter(row=>row.status==='APPROVED');
  const submittedPlans=plans.filter(row=>row.status==='SUBMITTED');
  const templates=listInterviewTemplates();
  const recommendedTemplateId=recommendInterviewTemplate(role?.title);
  const submissionSuggestions=suggestInterviewStandardSubmissionReasons(role?.title);
  const applyStarter=(key)=>{
    const sourceDraft=sourceRoleDraft(role);
    const draft=sourceDraft||createInterviewTemplateDraft(key);
    if(!draft||!isMaker||!role||busy)return;
    setCriteria(draft.criteria);
    setTemplateId(draft.id||key);
    setLibraryOpen(false);
    setTemplateNotice(sourceDraft
      ? 'Unsaved preparation · '+draft.label+' is supplied by the approved role source. Review the position-specific questions and anchors, then save for EOS readback.'
      : 'Unsaved preparation · '+draft.label+' is an editable occupational starter. No governed position-specific question set was supplied by this requisition; verify every question and anchor against the approved role before saving.');
    operationKey.current=null;
  };
  const availableTemplates=templates.filter(item=>item.id===templateId || !templateSearch.trim()
    || item.label.toLocaleLowerCase().includes(templateSearch.trim().toLocaleLowerCase())
    || item.id.toLocaleLowerCase().includes(templateSearch.trim().toLocaleLowerCase()));

  useEffect(()=>{
    fence.current+=1;
    setRoleId('');
    setPlans([]);
    setSelected('');
    setDecisionReason('');setReasonMode('');
    setStatus('SELECT_ROLE');
    setExpanded(false);
    setMessage('');
    setCriteria(emptyCriteria());
    setTemplateNotice('');
    setTemplateId('general');
    setTemplateSearch('');
    operationKey.current=null;
  },[tenantId,scopeKey,principalId,capacity]);

  useEffect(()=>{
    // A director's Overview may supply a requisition pointer, but it is
    // selected only after current authorized approvedRoles contains it.
    // URL parameters never grant approval, tenant scope or checker authority.
    const urlRole=new URLSearchParams(window.location.search).get('requisitionId');
    const requested=focusedRequisitionId||urlRole;
    if(!requested || !approvedRoles.some(option=>option.id===requested))return;
    setRoleId(current=>current===requested?current:requested);
  },[approvedRoles,tenantId,scopeKey,principalId,capacity,focusedRequisitionId]);

  useEffect(()=>{
    const generation=++fence.current;
    setPlans([]);
    setMessage('');
    setSelected('');
    setDecisionReason('');setReasonMode('');
    setExpanded(false);
    setCriteria(emptyCriteria());
    setTemplateNotice('');
    setTemplateId(recommendInterviewTemplate(role?.title));
    setTemplateSearch('');
    operationKey.current=null;
    if(!roleId||!role||!tenantId){
      setStatus('SELECT_ROLE');
      return ()=>{fence.current+=1;};
    }
    setStatus('PENDING');
    hrService.getHiringInterviewPlans(roleId,tenantId).then(rows=>{
      if(generation!==fence.current)return;
      setPlans(rows);
      const params=new URLSearchParams(window.location.search);
      const requestedPlan=params.get('planId');
      const requestedRole=params.get('requisitionId');
      if(requestedRole===roleId && requestedPlan &&
        rows.some(plan=>plan.plan_id===requestedPlan && ['DRAFT','SUBMITTED','APPROVED'].includes(plan.status))) {
        setSelected(requestedPlan);
      }
      setStatus('VERIFIED');
      if(params.get('prepare')==='1'&&requestedRole===roleId&&isMaker&&!rows.some(p=>['DRAFT','SUBMITTED','APPROVED'].includes(p.status))){applyStarter(recommendedTemplateId);setExpanded(true);}
    }).catch(error=>{
      if(generation!==fence.current)return;
      setStatus(error?.response?.status===403?'DENIED':'UNAVAILABLE');
    });
    return ()=>{fence.current+=1;};
  },[roleId,role?.id,tenantId,scopeKey]);

  const refresh=async ()=>{
    const generation=fence.current;
    const rows=await hrService.getHiringInterviewPlans(roleId,tenantId);
    if(generation!==fence.current)return;
    setPlans(rows);
    setStatus('VERIFIED');
    onPlansChanged?.();
    return rows;
  };
  const patch=(index,field,value,anchor)=>{
    setCriteria(previous=>previous.map((row,i)=>i!==index?row:anchor
      ? {...row,anchors:{...row.anchors,[anchor]:value}}
      : {...row,[field]:value}));
    operationKey.current=null;
  };

  const nextVersion=plans.reduce((v,row)=>Math.max(v,Number(row.plan_version)||0),0)+1;
  const submit=async event=>{
    event.preventDefault();
    if(busy||!isMaker||status!=='VERIFIED'||!role)return;
    const generation=fence.current;
    const payload={
      plan_version:nextVersion,
      criteria:criteria.map(row=>({
        code:row.code,question:row.question.trim(),
        anchors:Object.fromEntries(Object.entries(row.anchors).map(([k,v])=>[k,v.trim()])),
        weight_basis_points:Number(row.weight_basis_points),
      })),
    };
    if(payload.criteria.reduce((v,x)=>v+x.weight_basis_points,0)!==10000){
      setMessage('Weights must total 100%. No plan was submitted.');
      return;
    }
    setBusy(true);setMessage('');
    try{
      if(!operationKey.current)operationKey.current=crypto.randomUUID();
      const created=await hrService.createHiringInterviewPlan(
        roleId,payload,tenantId,operationKey.current,
      );
      if(generation!==fence.current)return;
      const rows=await refresh();
      if(generation!==fence.current)return;
      const verified=rows?.find(row=>row.plan_id===created?.plan_id
        &&row.revision===created.revision&&row.rubric_fingerprint===created.rubric_fingerprint
        &&row.job_analysis_reference===created.job_analysis_reference
        &&row.job_analysis_reference?.startsWith('approved-requisition://')
        &&row.status==='DRAFT');
      if(!verified)throw new Error('Assessment plan source readback did not verify.');
      setSelected(created.plan_id);
      setDecisionReason('');setReasonMode('');
      setExpanded(false);
      operationKey.current=null;
      setMessage('');
    }catch(error){
      if(generation===fence.current)setMessage(
        error?.response?.data?.detail||error?.message||'Assessment standard not saved.',
      );
    }finally{if(generation===fence.current)setBusy(false);}
  };
  const transition=async (row,actionName)=>{
    if(busy||status!=='VERIFIED'||!decisionReason.trim())return;
    const generation=fence.current;
    setBusy(true);setMessage('');
    try{
      if(!operationKey.current)operationKey.current=crypto.randomUUID();
      const saved=await hrService.transitionHiringInterviewPlan(
        roleId,row.plan_id,{
          expected_revision:row.revision,
          action:actionName,reason_code:decisionReason.trim(),
        },tenantId,operationKey.current,
      );
      if(generation!==fence.current)return;
      const rows=await refresh();
      if(generation!==fence.current)return;
      const nextStatus=actionName==='SUBMIT'?'SUBMITTED':
        actionName==='APPROVE'?'APPROVED':'REJECTED';
      if(!rows?.some(source=>source.plan_id===row.plan_id
        &&source.revision===saved.revision &&source.status===nextStatus
        &&source.rubric_fingerprint===row.rubric_fingerprint)){
        throw new Error('Assessment plan decision readback did not match EOS.');
      }
      setDecisionReason('');setReasonMode('');
      operationKey.current=null;
      // The source card owns persisted state; do not duplicate it in a banner.
      if(nextStatus==='APPROVED')setSelected('');
      setMessage('');
    }catch(error){
      if(generation===fence.current)setMessage(
        error?.response?.data?.detail||error?.message||'Plan decision not recorded.',
      );
    }finally{if(generation===fence.current)setBusy(false);}
  };

  return <section className="wilsyInterviewStandards" aria-label="Interview standards" style={{
    display:'grid',gap:8,padding:'10px 14px',
    background:'#f8fbff',borderBottom:'1px solid #d5e0ed',color:ink,
  }}>
    <style>{`
      .wilsyInterviewStandards { --wilsy-plan-attention-text:#854d0e; --wilsy-plan-success-text:#166534; color: #143452 !important; }
      .wilsyInterviewStandards h3,
      .wilsyInterviewStandards label,
      .wilsyInterviewStandards strong,
      .wilsyInterviewStandards legend { color: #143452 !important; -webkit-text-fill-color: #143452 !important; text-transform: none !important; letter-spacing: normal !important; }
      .wilsyInterviewStandards form label, .wilsyInterviewStandards form label * { color: #143452 !important; -webkit-text-fill-color: #143452 !important; text-transform: none !important; letter-spacing: normal !important; opacity: 1 !important; }
      .wilsyInterviewStandards form input::placeholder, .wilsyInterviewStandards form textarea::placeholder { color: #526780 !important; -webkit-text-fill-color: #526780 !important; opacity: 1 !important; }
      .wilsyInterviewStandards select,
      .wilsyInterviewStandards input,
      .wilsyInterviewStandards textarea { color: #143452 !important; background-color: #fff !important; text-transform: none !important; letter-spacing: normal !important; }
      .wilsyInterviewStandards select option { color: #143452 !important; background-color: #fff !important; }
      .wilsyInterviewStandards button { text-transform: none !important; letter-spacing: normal !important; }
      .wilsyInterviewStandards form textarea {font-size:12px !important;font-weight:450 !important;line-height:1.5 !important;}
      .wilsyInterviewStandards form summary {font-size:13px;color:#173c70 !important;-webkit-text-fill-color:#173c70 !important;font-weight:700;cursor:pointer;}
      .wilsyInterviewStandards form summary:focus-visible {outline:3px solid #2563eb;outline-offset:3px;}
      .wilsyInterviewStandards .wilsyAnchorGuide {font-size:12px;color:#435b76 !important;-webkit-text-fill-color:#435b76 !important;font-weight:450 !important;}
      .wilsyInterviewStandards form label .wilsyAnchorLevel[data-score="1"] {color:#991b1b !important;-webkit-text-fill-color:#991b1b !important;}
      .wilsyInterviewStandards form label .wilsyAnchorLevel[data-score="3"] {color:#5b21b6 !important;-webkit-text-fill-color:#5b21b6 !important;}
      .wilsyInterviewStandards form label .wilsyAnchorLevel[data-score="5"] {color:#166534 !important;-webkit-text-fill-color:#166534 !important;}
      .wilsyInterviewStandards .wilsyPlanPrimaryAction:not(:disabled) { background:#ede9fe !important; color:#4c1d95 !important; -webkit-text-fill-color:#4c1d95 !important; border:1px solid #8b5cf6 !important; }
      .wilsyInterviewStandards .wilsyPlanPrimaryAction:disabled { background:#e5e7eb !important; color:#334155 !important; -webkit-text-fill-color:#334155 !important; opacity:1 !important; cursor:not-allowed; }
      .wilsyInterviewStandards .wilsyPlanNextAction :is(label,input,summary,strong,span) { text-transform:none !important; letter-spacing:normal !important; }
      .wilsyInterviewStandards .wilsyPlanNextAction input { background:#fff !important; color:#173451 !important; -webkit-text-fill-color:#173451 !important; }
      .wilsyInterviewStandards .wilsyPlanEvidenceDetails summary { color:#173c70 !important; -webkit-text-fill-color:#173c70 !important; }
      .wilsyInterviewStandards .wilsyPlanEvidenceDetails p { color:#334155 !important; -webkit-text-fill-color:#334155 !important; }
      .wilsyInterviewStandards .wilsyPlanRevision { color:#405975 !important; -webkit-text-fill-color:#405975 !important; text-transform:none !important; letter-spacing:normal !important; opacity:1 !important; }
      .wilsyInterviewStandards .wilsyReasonSuggestion {color:#243b53 !important; -webkit-text-fill-color:#243b53 !important; opacity:1 !important; text-transform:none !important; letter-spacing:normal !important; }
      .wilsyInterviewStandards .wilsyReasonSuggestion[aria-pressed=true] {background:#ede9fe !important;border-color:#7c3aed !important;}
      .wilsyInterviewStandards .wilsyReasonSuggestion:focus-visible {outline:3px solid #2563eb !important;outline-offset:2px !important;}
      /* Scoped text contract: never inherit giant, spaced-out uppercase helper text. */
      .wilsyInterviewStandards .wilsyPlanNextAction :is(p,small,label,span),
      .wilsyInterviewStandards .wilsyPlanNextAction [role="group"] :is(small,button) {
        text-transform:none !important;letter-spacing:normal !important;
        font-size:12px !important;line-height:1.45 !important;font-weight:500 !important;
        color:#334155 !important;-webkit-text-fill-color:#334155 !important;
        opacity:1 !important;text-shadow:none !important;
      }
      .wilsyInterviewStandards .wilsyPlanNextAction .wilsyReasonSuggestion {
        font-size:12px !important;font-weight:650 !important;line-height:1.45 !important;
        color:#243b53 !important;-webkit-text-fill-color:#243b53 !important;
      }
      .wilsyInterviewStandards .wilsyPlanNextAction .wilsyDecisionRequired,
      .wilsyInterviewStandards .wilsyStandardHandoff .wilsyDecisionRequired {
        color:var(--wilsy-plan-attention-text) !important;-webkit-text-fill-color:var(--wilsy-plan-attention-text) !important;
      }
      .wilsyInterviewStandards .wilsyPlanState {text-transform:none !important;letter-spacing:normal !important;opacity:1 !important;-webkit-text-fill-color:currentColor !important;}
      .wilsyInterviewStandards .wilsyPlanNextAction .wilsyPlanPrimaryAction {
        font-size:13px !important;font-weight:750 !important;
      }
      .wilsyInterviewStandards :is(button,summary,input,select):focus-visible { outline:3px solid #2563eb !important; outline-offset:3px !important; }
      .wilsyInterviewStandards .wilsyStandardsContext { color: #405a73 !important; -webkit-text-fill-color: #405a73 !important; text-transform: none !important; letter-spacing: normal !important; }
      .wilsyInterviewStandards .wilsyStandardRoleLabel { color: #143452 !important; -webkit-text-fill-color: #143452 !important; opacity: 1 !important; }
      .wilsyInterviewStandards .wilsyStandardAttention, .wilsyInterviewStandards .wilsyStandardAttention * { color: #854d0e !important; -webkit-text-fill-color: #854d0e !important; text-transform: none !important; letter-spacing: normal !important; }
      .wilsyInterviewStandards .wilsyStandardAttention { background: #fff7ed !important; border: 1px solid #f3bf80 !important; }
      .wilsyInterviewStandards .wilsyCompetencyRow { border: 1px solid #c6d7e9; border-radius: 8px; background: #fff; scroll-margin-top: 96px; }
      .wilsyInterviewStandards form :is(input,textarea,select) { scroll-margin-top: 96px; }
      .wilsyInterviewStandards .wilsyCompetencyRow > summary { display:flex; align-items:center; justify-content:space-between; gap:8px; padding:10px 11px; list-style-position:inside; }
      .wilsyInterviewStandards .wilsyCompetencyRow[open] > summary { border-bottom:1px solid #dbe5ef; background:#f8fbff; border-radius:8px 8px 0 0; }
      .wilsyInterviewStandards .wilsyCompetencyBody { display:grid; gap:8px; padding:9px 10px 10px; }
      .wilsyInterviewStandards .wilsyPlanSaveBar { position:sticky; top:8px; z-index:3; display:flex; align-items:center; justify-content:space-between; gap:10px; flex-wrap:wrap; padding:8px 10px; background:#fff7ed; border:1px solid #f3bf80; border-radius:8px; box-shadow:0 2px 8px rgba(20,52,82,.08); scroll-margin-top:96px; }
      .wilsyInterviewStandards .wilsyPlanSaveBar [role="status"] { color:#854d0e !important; -webkit-text-fill-color:#854d0e !important; font-size:12px; font-weight:700; }
      .wilsyInterviewStandards .wilsyStandardApproved { color: #166534 !important; -webkit-text-fill-color: #166534 !important; }
      .wilsyInterviewStandards .wilsyStandardHandoff :is(strong,span) {
        text-transform:none !important;letter-spacing:normal !important;
        line-height:1.45 !important;opacity:1 !important;
      }
      .wilsyInterviewStandards .wilsyStandardHandoff .wilsyHandoffPending {
        color:#854d0e !important;-webkit-text-fill-color:#854d0e !important;
        background:#ffedd5 !important;
      }
    `}</style>
    <div style={{display:'flex',alignItems:'end',gap:12,flexWrap:'wrap'}}>
      <div style={{display:'grid',gap:2,minWidth:155,flex:'0 1 210px'}}>
        <h3 style={{fontSize:14,fontWeight:800,color:ink,margin:0}}>Interview standards</h3>
        <span className="wilsyStandardsContext" style={{fontSize:12,color:subtle}}>Role-specific scoring authority</span>
      </div>
      <label style={{display:'grid',gap:4,fontSize:12,fontWeight:750,
        flex:'1 1 290px',maxWidth:480,minWidth:220,color:ink}}>
        <span className="wilsyStandardRoleLabel" style={{color:ink,WebkitTextFillColor:ink}}>Approved role</span>
        <select aria-label="Approved role for interview standards" style={{...control,minHeight:38,padding:'7px 10px'}}
          value={roleId} onChange={e=>setRoleId(e.target.value)}>
        <option value="">Choose an approved role</option>
          {approved.map(row=><option key={row.id} value={row.id}>
            {formatInterviewRoleLabel(row,departmentNames)}
          </option>)}
        </select>
      </label>
      {isMaker&&role&&status==='VERIFIED'&&submittedPlans.length===0&&approvedPlans.length===0&&!plans.some(p=>p.status==='DRAFT')&&<button type="button"
        style={{...action,background:'#173c70',color:'#fff',minHeight:38}}
        onClick={()=>{
          if(!expanded)applyStarter(recommendedTemplateId);
          setExpanded(v=>!v);setSelected('');operationKey.current=null;
        }}>
        {expanded?'Close preparation':'Prepare assessment plan'}
      </button>}
    </div>
    {approved.length===0&&<p role="status" style={{fontSize:13,color:'#5b21b6'}}>
      An approved requisition is required before creating an interview standard.
    </p>}
    {status==='PENDING'&&<p role="status" style={{fontSize:13,color:subtle}}>Loading role interview standards…</p>}
    {['DENIED','UNAVAILABLE'].includes(status)&&<p role="alert" style={{fontSize:12,fontWeight:700,color:'#a12424'}}>
      Interview plan source {status==='DENIED'?'access denied':'unavailable'}. No approved plan is inferred.
    </p>}
    {message&&<p role={/not saved|failed|error|could not|must total|did not verify/i.test(message)?'alert':'status'} style={{fontSize:12,padding:10,borderRadius:7,
      color:/not saved|failed|error|could not|must total|did not verify/i.test(message)?'#991b1b':'#166534',
      background:/not saved|failed|error|could not|must total|did not verify/i.test(message)?'#fff1f2':'#f0fdf4',
      border:'1px solid '+(/not saved|failed|error|could not|must total|did not verify/i.test(message)?'#fecdd3':'#86efac')}}>{message}</p>}
    {status==='VERIFIED'&&role&&submittedPlans.length>0&&
      <div role="region" aria-label="Interview standard approval handoff" className="wilsyStandardHandoff"
        style={{display:'flex',gap:12,alignItems:'center',justifyContent:'space-between',
          flexWrap:'wrap',padding:'4px 0',background:'transparent'}}>
        <div style={{display:'grid',gap:3,flex:'1 1 360px'}}>
          <strong className="wilsyDecisionRequired" style={{fontSize:13,color:'#854d0e',WebkitTextFillColor:'#854d0e'}}>
            {submittedPlans.some(canIndependentlyDecide)?'Your next action · Review submitted interview standard':
              isChecker?'Blocked · This Director principal submitted the plan':'Waiting for an independent HR Director decision'}
          </strong>
          <span style={{fontSize:13,color:'#334155',WebkitTextFillColor:'#334155'}}>
            {submittedPlans.some(canIndependentlyDecide)
              ? 'Review the submitted assessment and record an independent decision before booking.'
              : isChecker
                ? 'This signed-in Director principal is also the assessment maker. EOS prohibits self-approval; another independently authorized principal must decide. This capacity switch does not resolve the blocker.'
                : 'Manager submission complete. Scheduling is blocked until a distinct authorized reviewer approves or rejects the plan. Switching capacity does not bypass the same-principal rule.'}
          </span>
        </div>
        <div style={{display:'flex',gap:8,alignItems:'center',flexWrap:'wrap'}}>
          {submittedPlans.some(canIndependentlyDecide)&&<button type="button" style={{...action,background:'#ffedd5',
            color:'#4c1d95',WebkitTextFillColor:'#4c1d95'}}
            onClick={()=>{setSelected(submittedPlans.find(canIndependentlyDecide).plan_id);setDecisionReason('');
              setReasonMode('');operationKey.current=null;}}>
            Review and decide
          </button>}
          <button type="button" style={action} disabled={busy}
            onClick={()=>refresh().catch(()=>setStatus('UNAVAILABLE'))}>
            Check approval status
          </button>
        </div>
      </div>}
    {expanded&&isMaker&&status==='VERIFIED'&&<form onSubmit={submit}
      style={{display:'grid',gap:9,border:'1px solid #b9cbe0',
        borderRadius:10,background:'#fff',padding:14}}>
      <div style={{display:'flex',justifyContent:'space-between',gap:10,flexWrap:'wrap',alignItems:'center'}}>
        <strong>Prepare {roleLabel} · Version {nextVersion}</strong>
        <span style={{fontSize:12,color:subtle}}>Draft → Submit → Independent decision</span>
      </div>
      <div className="wilsyPlanSaveBar" aria-label="Interview plan draft action">
        <span role="status">Unsaved draft · Total weight: {(criteria.reduce((v,row)=>v+(Number(row.weight_basis_points)||0),0)/100).toFixed(0)}%</span>
        <button type="submit" disabled={busy}
          style={{...action,background:'#173c70',color:'#fff',justifySelf:'start'}}>
          {busy?'Saving…':'Save interview plan draft'}
        </button>
      </div>
      <details open={libraryOpen} onToggle={e=>setLibraryOpen(e.currentTarget.open)} aria-label="Interview assessment template library">
        <summary style={{cursor:'pointer',fontSize:13,fontWeight:700,color:ink}}>Interview library · {templates.find(item=>item.id===templateId)?.label||'Choose template'}</summary>
        <span style={{fontSize:12,color:subtle}}>Recommended for {role?.title||'selected role'}: {templates.find(item=>item.id===recommendedTemplateId)?.label}. Review before use.</span>
        <div style={{display:'grid',gridTemplateColumns:'repeat(auto-fit,minmax(220px,1fr))',gap:9}}>
          <label style={{display:'grid',gap:4,fontSize:13,color:ink}}>
            Find a template
            <input type="search" style={control} aria-label="Search occupational interview templates"
              placeholder="Search sector or job family" value={templateSearch}
              onChange={event=>setTemplateSearch(event.target.value)}/>
          </label>
          <label style={{display:'grid',gap:4,fontSize:13,color:ink}}>
            Template family
            <select aria-label="Interview template library" style={control}
              value={templateId} onChange={event=>applyStarter(event.target.value)}>
              {availableTemplates.map(item=><option key={item.id} value={item.id}>{item.label}</option>)}
            </select>
          </label>
        </div>
        {templateId!==recommendedTemplateId&&<p role="status" style={{fontSize:12,color:'#854d0e',WebkitTextFillColor:'#854d0e',background:'#fff7ed',border:'1px solid #f3bf80',padding:'7px 9px',borderRadius:6}}>Preparation attention · Different job family selected. Confirm this assessment fits the approved role before loading.</p>}
        <p style={{fontSize:12,color:subtle,margin:0}}>Choosing a family fills an editable draft immediately. Nothing persists until Save interview plan draft and verified EOS readback.</p>
      </details>
      {templateNotice&&<p role="status" className="wilsyStandardAttention" style={{color:'#854d0e',WebkitTextFillColor:'#854d0e',background:'#fff7ed',border:'1px solid #f3bf80',padding:'8px 10px',borderRadius:8,fontSize:12,fontWeight:650}}>{templateNotice}</p>}
      <div aria-label="Rating anchor explanation" style={{display:'grid',gap:8,padding:'10px 12px',border:'1px solid #c6d8e9',borderRadius:8,background:'#f8fbff'}}>
        <strong style={{fontSize:13,color:ink}}>Prepare the rating guide — do not score candidates here</strong>
        <p className="wilsyAnchorGuide" style={{margin:0}}>HR defines observable examples for 1, 3 and 5. During the actual interview, the assigned reviewer chooses a score from 1–5 using evidence; 2 and 4 are intermediate levels.</p>
        <div style={{display:'flex',gap:8,flexWrap:'wrap'}}>
          {[['1','Below expectations','#991b1b','#fff1f2'],['3','Meets expectations','#5b21b6','#f5f3ff'],['5','Exceptional evidence','#166534','#f0fdf4']].map(([number,label,color,bg])=><span key={number} style={{padding:'6px 9px',borderRadius:8,background:bg,border:'1px solid '+color,color,WebkitTextFillColor:color,fontSize:12,fontWeight:650}}>{number}/5 · {label}</span>)}
        </div>
      </div>
      <div role="status" aria-label="Approved role source" style={{display:'flex',alignItems:'center',gap:9,flexWrap:'wrap',border:'1px solid #bad7c8',background:'#f0fdf4',borderRadius:8,padding:'8px 10px'}}>
        <strong style={{fontSize:12,color:'#166534',WebkitTextFillColor:'#166534'}}>Approved requisition linked automatically</strong>
        <span style={{fontSize:12,color:'#435b76'}}>{roleLabel}</span>
        <details style={{fontSize:11,color:'#173c70'}}><summary style={{cursor:'pointer',fontWeight:650}}>Source requisition reference</summary><code>{roleId}</code></details>
        <span style={{fontSize:12,color:'#435b76'}}>EOS freezes its actual approved revision and fingerprint when saving. This is requisition evidence, not separate job-analysis approval.</span>
      </div>
      {criteria.map((criterion,index)=><details key={criterion.code} className="wilsyCompetencyRow">
        <summary aria-label={categories[index][1]+' competency'}>
          <strong>{categories[index][1]}</strong>
          <span style={{display:'flex',gap:7,alignItems:'center',flexWrap:'wrap',fontSize:12,fontWeight:650}}>
            <span style={{color:criterion.question.trim().length>=20?'#166534':'#854d0e'}}>{criterion.question.trim().length>=20?'Question ready':'Question required'}</span>
            <span>Weight {criterion.weight_basis_points/100}%</span>
          </span>
        </summary>
        <fieldset className="wilsyCompetencyBody" style={{border:0,minWidth:0,margin:0}}>
          <legend style={{position:'absolute',width:1,height:1,overflow:'hidden',clip:'rect(0 0 0 0)',clipPath:'inset(50%)',whiteSpace:'nowrap'}}>{categories[index][1]} competency fields</legend>
        <label style={{display:'grid',gap:5,fontSize:12,color:ink}}>Role-related question *
          <textarea required minLength={20} maxLength={600} rows={2} style={{...control,fontSize:12,fontWeight:450,lineHeight:1.4,minHeight:44}}
            placeholder="Enter a job-related interview question"
            value={criterion.question}
            onChange={e=>patch(index,'question',e.target.value)}/>
        </label>
        <details style={{gridColumn:'1 / -1',gridRow:2,border:'1px solid #d7e2ed',borderRadius:6,padding:'5px 8px',background:'#f8fbff'}}>
          <summary>Review and edit rating anchors · 1 below · 3 meets · 5 exceptional</summary>
          <p className="wilsyAnchorGuide" style={{margin:'8px 0'}}>These describe job-related benchmarks, not candidate scores. Confirm them against the actual role.</p>
          <div style={{display:'grid',gridTemplateColumns:'repeat(auto-fit,minmax(220px,1fr))',gap:9}}>
            {[['1','Below expectations','#991b1b','#fff1f2'],['3','Meets expectations','#5b21b6','#f5f3ff'],['5','Exceptional evidence','#166534','#f0fdf4']].map(([key,label,tone,tint])=>
              <label key={key} style={{display:'grid',gap:5,fontSize:12,color:ink,padding:9,background:tint,borderRadius:8,border:'1px solid '+tone}}>
                <span className="wilsyAnchorLevel" data-score={key} style={{color:tone,WebkitTextFillColor:tone,fontWeight:750}}>{key}/5 · {label} *</span>
                <textarea required minLength={12} maxLength={350} rows={3}
                  aria-label={categories[index][1]+' score '+key+' anchor'}
                  onInvalid={event=>event.currentTarget.closest('details')?.setAttribute('open','')}
                  style={{...control,fontSize:12,fontWeight:450,lineHeight:1.5,minHeight:82}}
                  placeholder="Observable job-related behaviour"
                  value={criterion.anchors[key]}
                  onChange={e=>patch(index,'anchors',e.target.value,key)}/>
              </label>)}
          </div>
        </details>
        <label style={{gridColumn:2,gridRow:1,alignSelf:'start',display:'grid',gap:4,fontSize:12,color:ink,maxWidth:100}}>
          Weight (%) *
          <input type="number" required min={1} max={97} step={1}
            style={control} value={criterion.weight_basis_points/100}
            onChange={e=>patch(index,'weight_basis_points',Number(e.target.value)*100)}/>
        </label>
        </fieldset>
      </details>)}
      <p style={{fontSize:12,color:subtle}}>
        Total weight: {(criteria.reduce((v,row)=>v+(Number(row.weight_basis_points)||0),0)/100).toFixed(0)}%.
        Questions and anchors cannot be changed after approval; prepare a new version instead.
      </p>
    </form>}
    {!expanded&&status==='VERIFIED'&&role&&<div style={{display:'grid',gap:8}}>
      <div style={{display:'flex',justifyContent:'space-between',alignItems:'center'}}>
        <strong style={{fontSize:13}}>Role assessment plans · {plans.length}</strong>
        <button type="button" style={action} disabled={busy}
          onClick={()=>refresh().catch(()=>setStatus('UNAVAILABLE'))}>Refresh plans</button>
      </div>
      {plans.length===0&&<div className="wilsyStandardAttention" role="status" aria-live="polite"
        style={{fontSize:13,color:'#854d0e',padding:'11px 13px',borderRadius:8,display:'grid',gap:5}}>
        <strong>Action required · Interview assessment plan missing</strong>
        <span>{isMaker
          ? 'Next: select Prepare assessment plan, enter the role questions and score anchors, save the draft, then submit it for independent HR Director approval.'
          : isChecker
            ? 'Next: an independently authorized HR Manager must create and submit this role’s assessment plan. Return here as HR Director, refresh plans, review the questions and record your independent decision.'
            : 'Next: an authorized HR Manager must submit the assessment plan, then an independent HR Director must approve it before booking.'}</span>
      </div>}
      {plans.map(row=>{
        const tone=paint[row.status]||paint.DRAFT;
        return <article key={row.plan_id} data-testid="interview-assessment-card" data-plan-state={row.status} style={{
          border:'1px solid #c6d8e9',borderRadius:9,padding:row.status==='APPROVED'?10:12,
          background:'#fff',display:'grid',gap:8,
        }}>
          <div style={{display:'flex',alignItems:'center',justifyContent:'space-between',gap:10,flexWrap:'wrap'}}>
            <div style={{display:'grid',gap:3}}>
              <strong style={{fontSize:13,color:ink}}>Assessment plan v{row.plan_version}</strong>
              <small className="wilsyPlanRevision" style={{fontSize:12,color:'#405975',WebkitTextFillColor:'#405975'}}>Revision {row.revision} · {row.criteria.length} job-related competencies</small>
            </div>
            <span className="wilsyPlanState" style={{background:tone[0],color:tone[1],WebkitTextFillColor:tone[1],padding:'5px 9px',borderRadius:7,
              fontSize:12,fontWeight:800}}>{{DRAFT:'Draft',SUBMITTED:'Submitted',APPROVED:'Approved',REJECTED:'Rejected',RETIRED:'Retired'}[row.status]||'State unavailable'}</span>
            {row.status==='APPROVED'&&<button type="button" style={action} aria-expanded={selected===row.plan_id}
              onClick={()=>setSelected(v=>v===row.plan_id?'':row.plan_id)}>
              {selected===row.plan_id?'Close assessment':'View approved assessment'}
            </button>}
          </div>
          {row.status!=='APPROVED'&&<div style={{display:'flex',gap:8,flexWrap:'wrap'}}>
            <button type="button" style={action} onClick={()=>{
              setSelected(v=>v===row.plan_id?'':row.plan_id);
              setDecisionReason('');setReasonMode('');operationKey.current=null;
            }}>
              {selected===row.plan_id?'Close plan':'Open plan actions'}
            </button>
          </div>}
          {selected===row.plan_id&&<>
            {row.status==='SUBMITTED'&&isChecker&&row.created_by_principal_id===principalId&&
              <div role="status" style={{padding:'10px 12px',background:'#fff7ed',border:'1px solid #f3bf80',borderRadius:8,color:'#854d0e',fontSize:13,fontWeight:650}}>
                No decision permitted for this principal. The plan is submitted, but the current Director identity is its original maker. Review the evidence below; an independently authorized reviewer must record approval or rejection before scheduling.
              </div>}
            {((row.status==='DRAFT'&&isMaker&&row.created_by_principal_id===principalId)
              ||(row.status==='SUBMITTED'&&isChecker&&row.created_by_principal_id!==principalId))&&
              <div className="wilsyPlanNextAction" role="region" aria-label="Assessment plan next action"
                style={{display:'grid',gap:10,padding:'13px',border:'1px solid #c4b5fd',
                  borderRadius:9,background:'#f5f3ff'}}>
                <div style={{display:'grid',gap:3}}>
                  <strong className="wilsyDecisionRequired" style={{fontSize:14,color:'#854d0e',WebkitTextFillColor:'#854d0e'}}>
                    {row.status==='DRAFT'?'Next action · Submit for independent approval':'Next action · Independent decision'}
                  </strong>
                  <span style={{fontSize:12,color:'#344054'}}>
                    {row.status==='DRAFT'
                      ? 'The assessment draft is saved. Enter a business reason and submit it to the HR Director for independent review.'
                      : 'Review the approved-role scoring criteria before recording a separate checker decision.'}
                  </span>
                </div>
                <div style={{display:'flex',alignItems:'end',gap:10,flexWrap:'wrap'}}>
                  <div style={{display:'grid',gap:8,flex:'1 1 360px',minWidth:230}}>
                    {row.status==='DRAFT'&&<div role="group" aria-label="Suggested submission reasons"
                      style={{display:'grid',gap:7}}>
                      <strong style={{fontSize:13,color:'#173451',WebkitTextFillColor:'#173451'}}>
                        Suggested reasons for {role?.title||'this role'}
                      </strong>
                      <div style={{display:'grid',gridTemplateColumns:'repeat(auto-fit,minmax(225px,1fr))',gap:7}}>
                        {submissionSuggestions.map((suggestion,index)=><button
                          type="button" key={suggestion} className="wilsyReasonSuggestion"
                          aria-pressed={reasonMode==='suggestion-'+index}
                          style={{padding:'9px 11px',textAlign:'left',minHeight:48,fontSize:12,fontWeight:650,
                            border:'1px solid '+(reasonMode==='suggestion-'+index?'#7c3aed':'#b7c5db'),
                            background:reasonMode==='suggestion-'+index?'#ede9fe':'#fff',
                            color:'#243b53',WebkitTextFillColor:'#243b53',borderRadius:8}}
                          onClick={()=>{setReasonMode('suggestion-'+index);setDecisionReason(suggestion);
                            operationKey.current=null;}}>{index+1}. {suggestion}</button>)}
                        <button type="button" className="wilsyReasonSuggestion"
                          aria-pressed={reasonMode==='other'}
                          style={{padding:'9px 11px',textAlign:'left',minHeight:48,fontSize:12,
                            border:'1px solid '+(reasonMode==='other'?'#7c3aed':'#b7c5db'),
                            background:reasonMode==='other'?'#ede9fe':'#fff',
                            color:'#243b53',WebkitTextFillColor:'#243b53',borderRadius:8}}
                          onClick={()=>{setReasonMode('other');setDecisionReason('');operationKey.current=null;}}>
                          Other · Write your own reason
                        </button>
                      </div>
                      
                    </div>}
                    <label style={{display:'grid',gap:5,fontSize:13,color:ink}}>
                      {row.status==='DRAFT'?'Submission reason':'Decision reason'} *
                      <input aria-label={row.status==='DRAFT'?'Submission reason':'Decision reason'}
                        style={control} value={decisionReason} minLength={4} maxLength={120} required
                        onChange={e=>{setDecisionReason(e.target.value);
                          setReasonMode(current=>current==='other'?'other':'edited');
                          operationKey.current=null;}}
                        placeholder={row.status==='DRAFT'?'Select a suggestion or enter another reason'
                          :'Record the evidence-based reason for this decision'}/>
                    </label>
                  </div>
                  {row.status==='SUBMITTED'&&<label style={{display:'grid',gap:5,fontSize:13,color:ink}}>
                    Independent decision
                    <select style={control} value={decisionAction}
                      onChange={e=>{setDecisionAction(e.target.value);operationKey.current=null;}}>
                      <option value="APPROVE">Approve standard</option>
                      <option value="REJECT">Reject standard</option>
                    </select>
                  </label>}
                  <button type="button" className="wilsyPlanPrimaryAction"
                    style={{...action,background:'#ede9fe',color:'#4c1d95',WebkitTextFillColor:'#4c1d95',
                      justifySelf:'start',minHeight:44}}
                    disabled={busy||decisionReason.trim().length<4}
                    onClick={()=>{void transition(row,row.status==='DRAFT'?'SUBMIT':decisionAction);}}>
                    {busy?'Recording…':row.status==='DRAFT'?'Submit for approval':'Record independent decision'}
                  </button>
                </div>
              </div>}
            <details className="wilsyPlanEvidenceDetails"
              style={{border:'1px solid #d5e2ef',borderRadius:9,padding:'10px 12px'}}>
              <summary style={{cursor:'pointer',color:'#173c70',fontSize:13,fontWeight:750}}>
                Review role questions, scoring anchors and source evidence · {row.criteria.length} competencies
              </summary>
              <div style={{display:'grid',gap:8,marginTop:12}}>
                <details style={{fontSize:12,color:'#405a73',overflowWrap:'anywhere'}}>
                  <summary style={{cursor:'pointer',fontWeight:700,color:'#173c70'}}>Source and audit reference</summary>
                  <p style={{overflowWrap:'anywhere'}}>Job-analysis evidence: {row.job_analysis_reference}</p>
                  <p>Assessment plan: {row.plan_id} · Revision {row.revision}</p>
                </details>
                {row.criteria.map(c=><div key={c.code}
                  style={{display:'grid',gap:5,padding:'9px 10px',border:'1px solid #d5e2ef',
                    borderRadius:8}}>
                  <strong style={{fontSize:13,color:ink}}>
                    {categories.find(x=>x[0]===c.code)?.[1]||c.code} · {c.weight_basis_points/100}%
                  </strong>
                  <p style={{fontSize:13,color:ink}}>{c.question}</p>
                  <details>
                    <summary style={{fontSize:12,color:'#173c70',cursor:'pointer',fontWeight:700}}>
                      View 1/5, 3/5 and 5/5 rating anchors
                    </summary>
                    {['1','3','5'].map(mark=><p key={mark}
                      style={{fontSize:12,color:subtle}}><strong style={{color:ink}}>{mark}/5</strong> — {c.anchors[mark]}</p>)}
                  </details>
                </div>)}
              </div>
            </details>
          </>}
        </article>;
      })}
    </div>}
    {status==='VERIFIED'&&role&&plans.some(row=>row.status==='DRAFT')&&<div className="wilsyStandardsContext" role="status"
      style={{fontSize:13,color:subtle,display:'flex',flexWrap:'wrap',alignItems:'center',gap:8}}>
      {submittedPlans.length>0
          ? null
          : plans.some(row=>row.status==='DRAFT')
            ? <span style={{color:'#854d0e',WebkitTextFillColor:'#854d0e',fontWeight:750}}>Draft ready to submit</span>
            : null}

      {plans.some(row=>row.status==='DRAFT')&&isMaker&&<span>Open the draft to submit it for approval.</span>}
    </div>}
  </section>;
}

/* ARTIFACT: client/src/components/hr/HrInterviewPlanWorkbench.jsx
 * VERSION: v1.16.0-COMPACT-APPROVAL-HANDOFF
 * AUTHORITY BOUNDARY: Separate maker/checker EOS commands.
 * TENANT POSTURE: Exact current role, principal and scope readback.
 * FAIL-CLOSED POSTURE: Denied/unavailable source never becomes approved plan.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
