/**
 * TITLE: WILSY OS First HR Leadership Headcount Command
 * VERSION: v3.4.8-ON-DEMAND-REQUISITION-CONTEXT
 * AUTHORITY: Existing Python EOS HeadcountRequisitionRouter only.
 * EPITOME: Source-verified, tenant-scoped headcount creation with explicit
 *          human-selected role-context justification suggestions, never approval.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/hr/FounderHeadcountStart.jsx
 * COLLABORATION / OWNERSHIP: HrDashboard authenticated scope and source readback.
 * CERTIFICATION / UPDATE DATE: 2026-12-11
 * CHANGELOG: v3.4.8-ON-DEMAND-REQUISITION-CONTEXT collapses requisition context by default while retaining accessible review details.
 * CHANGELOG: v3.4.7-COMPACT-REVIEW-ACTION compacts headcount review presentation while preserving EOS decision authority.
 * CHANGELOG: v3.4.6-ROUTER-POSITION-HANDOFF consumes router position hints and verified employer context without granting authority.
 * CHANGELOG: v3.4.5-COMPACT-APPROVED-POSITION-CHOICE exposes approved positions without mandatory reference category and compacts the request editor.
 * CHANGELOG: v3.4.4-VERIFIED-POSITION-HANDOFF reads an optional position deep-link only after exact-tenant EOS approval verification, prefills untouched headcount fields for HR Manager and never submits or grants employment.
 * CHANGELOG: v3.4.3-DECISION-REASON-DRAFT-SAFETY prevents recording unresolved bracketed drafting instructions; requires human-completed evidence rationale.
 * CHANGELOG: v3.4.2-DECISION-SENTENCE-CASE restores calm sentence-case typography to the decision dialog, removes inherited tracking/uppercase at its scoped boundary and shortens explicit Founder acknowledgement without altering the EOS decision payload or legal audit consent.
 * CHANGELOG: v3.4.1-FOUNDER-BASIS-READBACK verifies the exact EOS compensating decision basis before reporting the Founder approval as accepted; normal independent decisions retain their existing readback contract.
 * CHANGELOG: v3.4.0-FOUNDER-COMPENSATING-HEADCOUNT-REVIEW adds explicit canonical Owner self-decision acknowledgement and 20-character substantive reason before sending a distinct EOS decision body, while preserving separate HR Director review and server-only authorization.
 * CHANGELOG: v3.3.1-MAKER-CHECKER-DENIAL-CLARITY translates the exact EOS requisition maker-checker domain denial into safe, actionable reviewer guidance; HTTP 422 alone is not incorrectly interpreted as maker-checker and no authority is widened.
 * CHANGELOG: v3.3.0-ROLE-AWARE-DECISION-CONTRAST enforces readable decision-dialog labels against inherited gold rules and provides explicitly selected, editable role-aware decision reasons derived only from the verified requisition fields. No approval facts or authority inferred.
 * CHANGELOG: v3.2.0-INDEPENDENT-DECISION-DIALOG moves the independent decision editor out of the narrow headcount grid into a focused accessible review dialog, using source-backed requisition context, legible decision choices, mandatory rationale and truthful EOS denial/concurrency messaging; maker-checker and revision CAS unchanged.
 * CHANGELOG: v3.1.1-EMPLOYER-CONTEXT-CAPACITY-GUIDANCE limits Founder-specific headcount guidance to the EOS-issued Founder designation in the canonical WILSY company tenant, while other employers receive contextual non-presumptive authorization instructions.
 * CHANGELOG: v3.1.0-ROLE-FAMILIES-AND-CAPACITY-EXPLANATIONS separates role-category browsing and user-entered titles, and explains the HR Manager creation versus HR Director decision boundary without relaxing EOS authorization.
 * CHANGELOG: v3.0.2-NONREDUNDANT-HEADCOUNT-NAVIGATION distinguishes Back to headcount navigation from Cancel unsent request, reducing duplicate header/footer action labels.
 * CHANGELOG: v3.0.1-VISIBLE-HEADCOUNT-ACTIONS keeps the actual Save draft and Submit for approval controls visible above the uniform OS footer during form scrolling.
 * CHANGELOG: v3.0.0-TASK-FIRST-SOURCE-BOUND-REQUEST replaces raw department identifiers, static disclaimers and fixed-one-seat creation with exact-EOS department picker, bounded seats, progressive optional drafting help, source-only overlap warning and a truthful save-draft/submit-for-approval command journey.
 * CHANGELOG: v2.3.2-READABLE-HEADCOUNT-REVIEW exposes an exact scoped contract for source-context contrast independent of legacy People heading text fill.
 * CHANGELOG: v2.3.1-CLEAR-ROLE-CHOICE removes assumed HR Director/HR defaults; users actively choose a role and department; draft wording reflects every supported employment relationship, not permanent by default.
 * CHANGELOG: v2.3.0-ENTERPRISE-HEADCOUNT-INPUTS expands employment relationship categories within the existing EOS string contract; reuses versioned multi-industry position-title references; offers optional global workplace suggestions with free text; repairs low-contrast headcount context.
 * CHANGELOG: v2.2.1-NEUTRAL-HEADCOUNT-ACTIONS replaces amber-on-light submit/review action treatments with consistent contrast-safe blue without changing independent EOS decision permissions.
 * CHANGELOG: v2.2.0-SOURCE-VERIFIED-OVERLAP-REVIEW shows candidate duplicate requisition references solely from the authenticated verified EOS page, labels partial pages honestly, and requires explicit overlap review before submitting another matching request.
 * CHANGELOG: v2.1.0-STALENESS-GUARDED-COMPOSER blocks submission of a selected suggested draft after requisition context changes until the user explicitly revises or reselects it, and clears accepted form state to avoid stale subsequent requests.
 * CHANGELOG: v2.0.0-CONTEXT-AWARE-HEADCOUNT-COMPOSER expands editable position titles for paying employers, supplies three transparent rule-based context drafts only on explicit user selection, retains unsent edits, and keeps EOS and maker-checker boundaries unchanged.
 * CHANGELOG: v1.2.0-INDEPENDENT-HEADCOUNT-DECISION adds EOS-authorized approve/reject with separate decision reason and revision CAS; maker/checker remains strictly source-owned.
 * CHANGELOG: v1.1.1-WEBCRYPTO-REPLAY-IDEMPOTENCY uses native WebCrypto entropy for replay keys without depending on randomUUID support in embedded browser/test runtimes; no noncryptographic fallback.
 * CHANGELOG: v1.1.0-HEADCOUNT-SUBMIT-TO-INDEPENDENT-REVIEW adds an existing-requisition submit command with revision CAS, exact source response and independent reviewer boundary.
 * CHANGELOG: v1.0.1-TRUTHFUL-HR-DRAFT-READBACK preserves accepted command truth when subsequent list refresh is unavailable; never represents a failed refresh as a failed submission.
 * CHANGELOG: v1.0.0-FOUNDER-FIRST-HR-HEADCOUNT wires a compact governed first-
 *            hire requisition composer to existing EOS create, with replay keys
 *            and exact-tenant response validation.
 * COMPLIANCE: POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: No candidate identity or pay data; no local persistence.
 * TENANT BOUNDARY: Only the verified signed-in tenant supplied by parent.
 * AUTHORITY BOUNDARY: Creation of DRAFT requisition only; approval remains independent.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import React, { useEffect, useId, useRef, useState } from 'react';
import { createPortal } from 'react-dom';
import api from '../../services/api';
import {useAuth} from '../../contexts/authContext';
import {CORPORATE_OFFICE_TITLES, WILSY_PRODUCT_POSITION_REFERENCES} from './organizationPositionCatalog';

/**
 * The existing Python EOS requisition schema accepts an employment_type string,
 * not a closed two-value enum. These labels distinguish the employment
 * relationship from working-time (full/part-time), working mode (hybrid/remote)
 * and non-employee contractor procurement. Tenant employment rules still apply.
 */
export const EMPLOYMENT_RELATIONSHIPS = Object.freeze([
  {value:'PERMANENT',label:'Permanent',help:'Ongoing employment without a fixed end date.'},
  {value:'FIXED_TERM',label:'Fixed term',help:'Employment with a documented end date or defined completion condition.'},
  {value:'TEMPORARY',label:'Temporary',help:'Time-limited employment for short-term operational coverage.'},
  {value:'SEASONAL',label:'Seasonal',help:'Employment tied to a defined seasonal business requirement.'},
  {value:'INTERNSHIP',label:'Internship',help:'A supervised work-based learning or graduate placement.'},
  {value:'APPRENTICESHIP',label:'Apprenticeship',help:'Structured occupational training under an applicable formal programme.'},
  {value:'CASUAL',label:'Casual',help:'Irregular employment only where permitted by applicable employment law and policy.'},
]);
/** Non-authoritative geographic references, never stored as a tenant-approved site. */
export const WORKPLACE_SUGGESTIONS = Object.freeze([
  'Johannesburg, Gauteng, South Africa',
  'Pretoria, Gauteng, South Africa',
  'Cape Town, Western Cape, South Africa',
  'Durban, KwaZulu-Natal, South Africa',
  'Gqeberha, Eastern Cape, South Africa',
  'Bloemfontein, Free State, South Africa',
  'London, England, United Kingdom',
  'New York, New York, United States',
  'Singapore, Singapore',
  'Dubai, United Arab Emirates',
]);
/** Reference categories are tenant-neutral UI vocabulary, never EOS-approved positions. */
export const HEADCOUNT_ROLE_FAMILIES = Object.freeze([
  {id:'EXECUTIVE',label:'Executive & governance',titles:CORPORATE_OFFICE_TITLES},
  {id:'ADMIN',label:'Administration & office support',titles:['Administrative Assistant','Office Administrator','Office Manager','Executive Assistant','Receptionist','Personal Assistant','Records Administrator','Document Controller','Data Entry Clerk','Business Support Officer','Facilities Administrator']},
  {id:'SALES',label:'Sales & customer relations',titles:WILSY_PRODUCT_POSITION_REFERENCES.find(g=>g.id==='CRM').titles},
  {id:'PEOPLE',label:'People & HR',titles:WILSY_PRODUCT_POSITION_REFERENCES.find(g=>g.id==='HR').titles},
  {id:'FINANCE',label:'Finance & billing',titles:WILSY_PRODUCT_POSITION_REFERENCES.find(g=>g.id==='BILLING').titles},
  {id:'OPERATIONS',label:'Operations & supply chain',titles:WILSY_PRODUCT_POSITION_REFERENCES.find(g=>g.id==='OPERATIONS').titles},
  {id:'TECH',label:'Technology, engineering & data',titles:[...WILSY_PRODUCT_POSITION_REFERENCES.find(g=>g.id==='INTELLIGENCE').titles,'Software Engineer','Frontend Developer','Backend Developer','DevOps Engineer','Systems Administrator','Network Engineer','Cybersecurity Analyst','QA Engineer','Technical Support Specialist','Solutions Architect']},
  {id:'PROJECTS',label:'Projects & delivery',titles:WILSY_PRODUCT_POSITION_REFERENCES.find(g=>g.id==='PROJECTS').titles},
  {id:'LEGAL',label:'Legal & compliance',titles:WILSY_PRODUCT_POSITION_REFERENCES.find(g=>g.id==='LEGAL_OPERATIONS').titles},
  {id:'RETAIL',label:'Retail & customer service',titles:WILSY_PRODUCT_POSITION_REFERENCES.find(g=>g.id==='POS').titles},
  {id:'MARKETING',label:'Marketing & communications',titles:['Marketing Director','Marketing Manager','Digital Marketing Specialist','Communications Manager','Brand Manager','Content Strategist','Public Relations Officer','Social Media Manager','Graphic Designer']},
  {id:'OTHER',label:'Other / custom role',titles:[]},
]);
/** Return bounded reference titles for a chosen category and typed query. No admission is inferred. */
export const getHeadcountFamilyTitles = (familyId, query='') => {
  const family=HEADCOUNT_ROLE_FAMILIES.find(item=>item.id===familyId);
  if (!family) return [];
  const needle=String(query||'').trim().toLocaleLowerCase();
  return [...new Set(family.titles)]
    .filter(title=>!needle || title.toLocaleLowerCase().includes(needle))
    .sort((a,b)=>a.localeCompare(b)).slice(0,40);
};

const EMPTY = Object.freeze({
  position_title: '',
  department_id: '',
  employment_type: 'PERMANENT',
  work_location: '',
  headcount: 1,
  business_justification: '',
});
/**
 * Build optional, explainable justification drafts from user-selected role
 * attributes only. This never reads applicant PII, invents staffing levels,
 * infers a tenant's financial position or submits a requisition. Wording
 * describes proposed outcomes and explicit validation requirements, not fact.
 * @param {Object} fields - Current unsent requisition fields.
 * @returns {Array<{id:string,title:string,body:string}>} Draft proposals.
 */
export const suggestHeadcountJustifications = fields => {
  const role = String(fields?.position_title || '').trim().slice(0, 180);
  const dept = String(fields?.department_id || '').trim().slice(0, 180);
  const work = String(fields?.work_location || '').trim().slice(0, 180);
  const employment = EMPLOYMENT_RELATIONSHIPS.find(item=>item.value===String(fields?.employment_type || '').trim())?.label.toLocaleLowerCase() || 'unspecified';
  if (!role || !dept || !work) return [];
  const isHr = /human resources|^hr\b|people|talent|workforce/i.test(role + ' ' + dept);
  const functionName = isHr ? 'employee lifecycle governance and workforce operations'
    : dept + ' operational delivery';
  const scope = 'one ' + role + ' position in ' + dept
    + ' on a ' + employment + ' basis at ' + work;
  return [
    {
      id: 'accountability',
      title: 'Governance and accountability',
      body: 'Request authorization for ' + scope + '. The proposed role would establish clear ownership of '
        + functionName + ', defined reporting responsibilities, and documented control of the relevant processes. '
        + 'Before approval, the hiring manager must substantiate the current ownership gap, reporting line, '
        + 'funding authority and measurable outcomes.',
    },
    {
      id: 'delivery',
      title: 'Operational capacity',
      body: 'Propose ' + scope + ' to support consistent service delivery and accountable execution of '
        + functionName + '. The business case should compare current workload and available capacity '
        + 'with the proposed responsibilities, establish the consequences of leaving the position unfilled, '
        + 'and confirm budget availability and the performance measures to be reviewed after appointment.',
    },
    {
      id: 'readiness',
      title: 'Capability and continuity',
      body: 'Seek approval for ' + scope + ' to strengthen the continuity, documentation and repeatability of '
        + functionName + '. Before making the staffing decision, validate whether reassignment, '
        + 'temporary support or process improvements could meet the requirement, identify the accountable '
        + 'manager, and confirm costs, milestones and expected benefits.',
    },
  ];
};
const issueReplayKey = () => {
  if (!globalThis.crypto || typeof globalThis.crypto.getRandomValues !== 'function') {
    throw new Error('CRYPTOGRAPHIC_IDEMPOTENCY_UNAVAILABLE');
  }
  const bytes = globalThis.crypto.getRandomValues(new Uint8Array(16));
  return 'hr-' + Array.from(bytes, value => value.toString(16).padStart(2, '0')).join('');
};
const safeCode = error => {
  const detail = error?.response?.data?.detail;
  const code = typeof detail === 'string' ? detail : error?.response?.status;
  return /^[A-Z0-9_]{3,100}$/.test(String(code)) ? String(code) : 'HEADCOUNT_COMMAND_UNVERIFIED';
};

export default function FounderHeadcountStart({ tenantId, admitted, verifiedRequisitions = null, onCreated, onRouteChange, routePath, positionHint }) {
  const auth=useAuth() || {};
  const selectedCapacity=auth.user?.businessRole || auth.user?.role;
  const canCreateDraft=selectedCapacity==='tenant_hr_manager';
  const directorViewing=selectedCapacity==='tenant_hr_director';
  // Founder guidance requires both authenticated employer identity and EOS-issued designation.
  // Never infer Founder status from role, display name, or a browser-selected tenant alone.
  const isVerifiedWilsyFounder=tenantId==='WILSYTENANT-4CD2FZ4O'
    && auth.user?.tenantId===tenantId
    && auth.user?.institutionalDesignation==='Founder'
    && auth.user?.workspaceContractVersion==='v1.0.0-WILSY-EOS-WORKSPACE-RESOLUTION';
  const employerContext=tenantId==='WILSYTENANT-4CD2FZ4O' ? 'WILSY employer workspace' : 'this employer workspace';
  const guidanceTitle=isVerifiedWilsyFounder && directorViewing
    ? 'HR Director reviews headcount requests'
    : directorViewing ? 'Your current capacity cannot create headcount requests'
      : 'Headcount creation is unavailable in this capacity';
  const guidanceDescription=isVerifiedWilsyFounder && directorViewing
    ? 'Your selected HR Director capacity can review submitted requests but cannot create or submit drafts. Switch to HR Manager using your account profile and complete the governed sign-in. The capacities remain separate.'
    : directorViewing
      ? 'For '+employerContext+', this signed-in HR Director capacity is not eligible to create or submit headcount requests. Use your organization’s authorized headcount creator or change to an eligible capacity through the account profile. The employer’s current EOS permissions determine access.'
      : 'The current operating capacity is not eligible to create a headcount request for '+employerContext+'. Ask your employer’s administrator which capacity is assigned to this workflow, and select that capacity through the governed sign-in.';
  const guidanceFootnote=isVerifiedWilsyFounder && directorViewing
    ? 'EOS still requires valid employer membership and assigned permissions; selecting a capacity does not itself grant access.'
    : 'Access depends on the employer’s active membership, entitlements and EOS-assigned permissions. Changing a capacity does not grant access by itself.';
  const [roleFamily,setRoleFamily]=useState('');
  const [open, setOpen] = useState(() => (routePath ?? window.location.pathname) === '/people/headcount/new');
  const [organization, setOrganization] = useState({status:'IDLE',departments:[],positions:[]});
  const [showDraftHelp,setShowDraftHelp] = useState(false);
  const pendingSubmitKey = useRef(null);
  const organizationSequence = useRef(0);
  const composerEditedRef = useRef(false);
  // A deep link is a lookup hint only: it cannot establish an approved role.
  // Admit it only after the exact-tenant EOS Organization read has succeeded.
  const requestedPositionRef = useRef(
    (routePath ?? window.location.pathname) === '/people/headcount/new'
      ? (positionHint ?? new URLSearchParams(window.location.search).get('position')) : null,
  );
  const [form, setForm] = useState({ ...EMPTY });
  const [draftChoice, setDraftChoice] = useState('');
  const [draftRequiresReview, setDraftRequiresReview] = useState(false);
  const [overlapAcknowledgementKey, setOverlapAcknowledgementKey] = useState('');
  const [status, setStatus] = useState({ kind: 'IDLE', text: '' });
  const keyRef = useRef(null);
  const inFlight = useRef(false);
  const scopeRef = useRef(tenantId);
  useEffect(() => {
    scopeRef.current = tenantId;
    setOpen((routePath ?? window.location.pathname) === '/people/headcount/new');
    requestedPositionRef.current = (routePath ?? window.location.pathname) === '/people/headcount/new' ? (positionHint ?? new URLSearchParams(window.location.search).get('position')) : null;
    setOrganization({status:'IDLE',departments:[],positions:[]});
    setShowDraftHelp(false);
    pendingSubmitKey.current = null;
    setForm({ ...EMPTY });
    composerEditedRef.current = false;
    setRoleFamily('');
    setDraftChoice('');
    setDraftRequiresReview(false);
    setOverlapAcknowledgementKey('');
    setStatus({ kind: 'IDLE', text: '' });
    keyRef.current = null;
  }, [tenantId]);
  useEffect(() => {
    if (routePath === undefined) return;
    setOpen(routePath === '/people/headcount/new');
    requestedPositionRef.current = routePath === '/people/headcount/new' ? positionHint : null;
  }, [routePath, positionHint]);
  useEffect(() => {
    if (routePath !== undefined) return undefined;
    const onPop = () => setOpen(window.location.pathname === '/people/headcount/new');
    window.addEventListener('popstate',onPop);
    return () => window.removeEventListener('popstate',onPop);
  },[routePath]);
  useEffect(() => {
    if (!open || !tenantId || !admitted) return undefined;
    const seq = ++organizationSequence.current;
    const tenant = tenantId;
    setOrganization({status:'PENDING',departments:[],positions:[]});
    void api.get('/hr/workforce/structure', {headers:{'X-Tenant-ID':tenant}})
      .then(response => {
        if (seq !== organizationSequence.current || scopeRef.current !== tenant) return;
        const data=response?.data;
        if (data?.schema!=='WILSY-HR-ORGANIZATION-REGISTRY/V1'
          || data?.source!=='EOS_HR_ORGANIZATION_REGISTRY'
          || data?.tenant_id!==tenant || !Array.isArray(data.items)
          || !Number.isSafeInteger(data.count) || data.count!==data.items.length
          || data.items.length>200 || data.items.some(row=>
            !['DEPARTMENT','POSITION'].includes(row?.kind)
            || !['DRAFT','SUBMITTED','APPROVED','REJECTED','RETIRED'].includes(row?.status)
            || typeof row.record_id!=='string' || typeof row.name!=='string')) {
          setOrganization({status:'UNAVAILABLE',departments:[],positions:[]});
          return;
        }
        const departments=data.items.filter(row=>row.kind==='DEPARTMENT' && row.status==='APPROVED');
        const positions=data.items.filter(row=>row.kind==='POSITION' && row.status==='APPROVED');
        setOrganization({status:'VERIFIED',departments,positions});
        const hint=requestedPositionRef.current;
        // Apply exactly once, to an empty composer, only for a unique approved
        // source record and an approved department. No command is dispatched.
        if(canCreateDraft && hint && !composerEditedRef.current && /^[A-Za-z0-9][A-Za-z0-9_.:-]{0,119}$/.test(hint)) {
          const matched=positions.filter(row=>row.record_id===hint);
          if(matched.length===1 &&
            departments.some(dept=>dept.record_id===matched[0].department_id)) {
            setForm(previous=>{
              if(previous.position_title || previous.department_id ||
                previous.business_justification)return previous;
              return {...previous,position_title:matched[0].name,
                department_id:matched[0].department_id};
            });
            setRoleFamily('');
            setStatus({kind:'IDLE',text:''});
          } else {
            setStatus({kind:'ERROR',text:'The linked position is not uniquely approved in this employer’s current EOS Organization registry. Select an approved position manually; no requisition was created.'});
          }
          requestedPositionRef.current=null;
        }
      })
      .catch(error => {
        if (seq !== organizationSequence.current || scopeRef.current!==tenant) return;
        setOrganization({status:error?.response?.status===403?'DENIED':'UNAVAILABLE',departments:[],positions:[]});
      });
    return () => { organizationSequence.current += 1; };
  },[open,tenantId,admitted,canCreateDraft,positionHint]);
  const closeEditor = () => {
    if (inFlight.current) return;
    setOpen(false);
    setShowDraftHelp(false);
    onRouteChange?.('/people/headcount');
  };
  const openEditor = () => {
    if (!admitted || inFlight.current) return;
    setOpen(true);
    onRouteChange?.('/people/headcount/new');
  };
  const update = (name, value) => {
    composerEditedRef.current = true;
    keyRef.current = null;
    pendingSubmitKey.current = null;
    if (name === 'business_justification') {
      setDraftRequiresReview(false);
    } else {
      setOverlapAcknowledgementKey('');
    }
    if (name !== 'business_justification' && draftChoice) {
      // Requisition context changed after a chosen draft. Retain the text so
      // the operator can revise it, but reject it until explicitly reviewed.
      setDraftRequiresReview(true);
    }
    setDraftChoice('');
    setForm(previous => ({ ...previous, [name]: value }));
    setStatus({ kind: 'IDLE', text: '' });
  };
  const sourcePageVerified = admitted && tenantId
    && verifiedRequisitions?.tenantId === tenantId
    && Array.isArray(verifiedRequisitions?.records)
    && Number.isSafeInteger(verifiedRequisitions?.total)
    && Number.isSafeInteger(verifiedRequisitions?.offset)
    && typeof verifiedRequisitions?.hasMore === 'boolean';
  const verifiedRows = sourcePageVerified ? verifiedRequisitions.records : [];
  const normalized = value => String(value || '').trim().toLocaleLowerCase();
  const overlaps = verifiedRows.filter(row =>
    row && typeof row.id === 'string' && typeof row.title === 'string'
    && ['DRAFT', 'SUBMITTED', 'APPROVED'].includes(row.status)
    && normalized(row.title) === normalized(form.position_title)
    && normalized(row.department) === normalized(form.department_id));
  const overlapKey = [tenantId,normalized(form.position_title),normalized(form.department_id),
    ...overlaps.map(row=>row.id).sort()].join(':');
  const positionReferences=getHeadcountFamilyTitles(roleFamily,form.position_title);
  const employmentChoice=EMPLOYMENT_RELATIONSHIPS.find(item=>item.value===form.employment_type);
  const matches = organization.positions.filter(item => item.name.trim().toLocaleLowerCase() === form.position_title.trim().toLocaleLowerCase() && item.department_id===form.department_id);
  const approvedRoleMatch = matches.length===1 ? matches[0] : null;
  const drafts = suggestHeadcountJustifications(form);
  const insertSuggestedDraft = suggestion => {
    if (!admitted || inFlight.current || !drafts.some(item => item.id === suggestion.id)) return;
    // No automatic insertion: a real click explicitly replaces the unsent
    // textarea, preserving the normal edit and EOS confirmation journey.
    update('business_justification', suggestion.body);
    setDraftRequiresReview(false);
    setDraftChoice(suggestion.id);
  };
  const submit = async event => {
    event.preventDefault();
    const intent = event.nativeEvent?.submitter?.value === 'submit' ? 'submit' : 'draft';
    if (!admitted || !tenantId || !canCreateDraft || inFlight.current) {
      setStatus({kind:'ERROR',text:guidanceDescription+' No request was sent.'});
      return;
    }
    if (overlaps.length > 0 && overlapAcknowledgementKey !== overlapKey) {
      setStatus({kind:'ERROR',text:'An existing matching requisition appears on the verified page. Review its status and acknowledge the potential overlap before submitting another request.'});
      return;
    }
    if (draftRequiresReview) {
      setStatus({ kind: 'ERROR', text: 'Requisition details changed after the suggested draft. Review and edit the justification or choose a current suggestion before submitting.' });
      return;
    }
    if (organization.status !== 'VERIFIED'
        || !organization.departments.some(department=>department.record_id===form.department_id)) {
      setStatus({kind:'ERROR',text:'Choose an approved department before creating this request.'});
      return;
    }
    const payload = {
      position_title: form.position_title.trim(),
      department_id: form.department_id.trim(),
      employment_type: form.employment_type.trim(),
      work_location: form.work_location.trim(),
      headcount: Number(form.headcount),
      business_justification: form.business_justification.trim(),
    };
    if (!Number.isSafeInteger(payload.headcount) || payload.headcount < 1 || payload.headcount > 50) {
      setStatus({kind:'ERROR',text:'Enter between 1 and 50 seats.'});
      return;
    }
    if (Object.entries(payload).some(([key, value]) => key !== 'headcount' && !value)) {
      setStatus({ kind: 'ERROR', text: 'All requisition fields are required.' });
      return;
    }
    if (!keyRef.current) {
      try {
        keyRef.current = issueReplayKey();
      } catch {
        setStatus({ kind: 'ERROR', text: 'Secure command identifier unavailable; no request was sent.' });
        return;
      }
    }
    const requestedTenant = tenantId;
    inFlight.current = true;
    setStatus({ kind: 'PENDING', text: intent === 'submit' ? 'Saving request and routing for approval…' : 'Saving draft…' });
    try {
      const response = await api.post('/hr/headcount-requisitions', payload, {
        headers: { 'X-Tenant-ID': requestedTenant, 'Idempotency-Key': keyRef.current },
      });
      const result = response?.data;
      if (scopeRef.current !== requestedTenant) return;
      if (result?.tenant_id !== requestedTenant
          || !/^REQ-[A-F0-9]{24}$/.test(String(result?.requisition_id))
          || result?.status !== 'DRAFT' || !Number.isSafeInteger(result?.revision)
          || result.revision < 1) {
        throw new Error('HEADCOUNT_READBACK_PROVENANCE_UNVERIFIED');
      }
      // Creation and submission are two independent EOS commands; the first
      // may persist even if the second fails. Record this distinction truthfully.
      let outcome='Draft saved. Submit it for approval from the request list.';
      if (intent === 'submit') {
        try {
          if (!pendingSubmitKey.current) pendingSubmitKey.current = issueReplayKey();
          const submitted = await api.post(
            '/hr/headcount-requisitions/' + encodeURIComponent(result.requisition_id) + '/submit',
            {expected_revision:result.revision},
            {headers:{'X-Tenant-ID':requestedTenant,'Idempotency-Key':pendingSubmitKey.current}},
          );
          if (scopeRef.current !== requestedTenant) return;
          const ack=submitted?.data;
          if (ack?.tenant_id!==requestedTenant || ack?.requisition_id!==result.requisition_id
              || ack?.status!=='SUBMITTED' || ack?.revision!==result.revision+1)
            throw new Error('HEADCOUNT_SUBMISSION_UNVERIFIED');
          outcome='Request submitted for independent approval.';
          pendingSubmitKey.current=null;
        } catch {
          if (scopeRef.current !== requestedTenant) return;
          outcome='Draft saved. Approval submission was not verified. Use Submit for review in the request list.';
        }
      }
      setStatus({kind:'ACCEPTED',text:outcome});
      setOpen(false);
      onRouteChange?.('/people/headcount');
      setForm({ ...EMPTY });
      setRoleFamily('');
      setDraftChoice('');
      setDraftRequiresReview(false);
      setOverlapAcknowledgementKey('');
      keyRef.current = null;
      if (typeof onCreated === 'function') {
        try {
          await onCreated();
        } catch {
          if (scopeRef.current === requestedTenant) {
            setStatus({
              kind: 'ACCEPTED',
              text: 'EOS accepted the draft, but fresh list readback is unavailable. Refresh before further action.',
            });
          }
        }
      }
    } catch (error) {
      if (scopeRef.current !== requestedTenant) return;
      setStatus({ kind: 'ERROR', text: error?.response?.status===403
        ? 'EOS denied this headcount creation for the selected HR Manager session and employer. No draft was verified. Check your current membership, assigned creation permission and employer access.'
        : error?.response?.status===401
          ? 'This session requires sign-in again. No draft was verified. Check the request list before retrying.'
          : 'EOS could not verify a saved draft. Check the request list before retrying to avoid duplicates. Reference: '+safeCode(error) });
    } finally {
      inFlight.current = false;
    }
  };
  return (
    <div className="w-full wilsyHeadcountComposer" data-testid="first-hr-headcount-command">
      {!open && <button type="button" disabled={!admitted || !canCreateDraft || inFlight.current}
        onClick={openEditor}
        aria-expanded={open} aria-controls="first-hr-headcount-form"
        className="min-h-10 rounded-lg bg-blue-800 px-4 text-sm font-semibold text-white hover:bg-blue-900 disabled:opacity-50">
        Request headcount
      </button>}
      {open && <header className="mb-3 flex flex-wrap items-center justify-between gap-3">
        <div><h2 id="wilsy-headcount-editor-heading" className="text-lg font-bold text-slate-900">Request headcount</h2>
          <p className="text-sm text-slate-600">Open a role for independent approval.</p></div>
        <button type="button" onClick={closeEditor} className="rounded-lg border border-slate-300 px-3 py-2 text-sm font-semibold text-blue-900">Back to headcount</button>
      </header>}
      {status.kind !== 'IDLE' && <p role={status.kind==='ERROR'?'alert':'status'} className={'mt-1 rounded-md px-3 py-2 text-sm '+(status.kind==='ERROR'?'border border-rose-200 bg-rose-50 text-rose-900':'text-slate-800')}>{status.text}</p>}
      {open && !canCreateDraft && <section role="status" aria-label="Headcount creation access" className="mb-3 rounded-lg border border-blue-200 bg-blue-50 p-4 text-sm text-slate-900">
        <h3 className="font-bold">{guidanceTitle}</h3>
        <p className="mt-1">{guidanceDescription}</p>
        <p className="mt-2 text-xs text-slate-700">{guidanceFootnote}</p>
      </section>}
      <div id="first-hr-headcount-form" hidden={!open}>
        {open && canCreateDraft && <form onSubmit={submit} className="mt-2 grid gap-3 rounded-lg border border-slate-300 bg-white p-3 sm:grid-cols-2">
          {approvedRoleMatch && <div className="sm:col-span-2 text-sm text-slate-900"><strong>{approvedRoleMatch.name}</strong><p style={{color:'#166534'}}>Approved organization position · {organization.departments.find(d=>d.record_id===approvedRoleMatch.department_id)?.name}</p></div>}
          <div className="sm:col-span-2 grid gap-3 sm:grid-cols-2">
            <label className="text-sm font-semibold text-slate-800">Role category (optional)
              <select aria-label="Role category" value={roleFamily}
                onChange={event=>{setRoleFamily(event.target.value);}}
                className="mt-1 block min-h-10 w-full rounded-md border border-slate-300 bg-white px-2 text-sm text-slate-900">
                <option value="">Choose a role category</option>
                {HEADCOUNT_ROLE_FAMILIES.map(family=><option key={family.id} value={family.id}>{family.label}</option>)}
              </select>
            </label>
            <label className="text-sm font-semibold text-slate-800">Role *
            <input required aria-label="Position title" list="wilsy-headcount-role-suggestions"
              maxLength={180} value={form.position_title} placeholder="Search or enter a role"
              onChange={event => update('position_title', event.target.value)}
              className="mt-1 block min-h-10 w-full rounded-md border border-slate-300 bg-white px-2 text-sm text-slate-900" />
            <datalist id="wilsy-headcount-role-suggestions">
              {positionReferences.map(title=><option key={title} value={title}/>)}
            </datalist>
            </label>
          </div>
          <div className="sm:col-span-2">
            <p className="text-xs text-slate-600">Choose an approved company position below, or enter a role. Reference categories are optional.</p>
            {organization.positions.length>0 && <select aria-label="Approved position" value={approvedRoleMatch?.record_id||''}
              onChange={event=>{
                const record=organization.positions.find(item=>item.record_id===event.target.value);
                if (record) {
                  update('position_title',record.name);
                  if (record.department_id && organization.departments.some(unit=>unit.record_id===record.department_id))
                    setForm(previous=>({...previous,position_title:record.name,department_id:record.department_id}));
                }
              }} className="mt-2 block min-h-9 w-full rounded-md border border-slate-300 bg-white px-2 text-xs text-slate-800">
              <option value="">Browse approved company positions (all categories)</option>
              {organization.positions.map(item=><option key={item.record_id} value={item.record_id}>{item.name}</option>)}
            </select>}
          </div>
          <label className="text-sm font-semibold text-slate-800">Department *
            <select required aria-label="Department" value={form.department_id}
              disabled={organization.status!=='VERIFIED'}
              onChange={event=>update('department_id',event.target.value)}
              className="mt-1 block min-h-10 w-full rounded-md border border-slate-300 bg-white px-2 text-sm text-slate-900">
              <option value="">Select approved department</option>
              {organization.departments.map(unit=><option key={unit.record_id} value={unit.record_id}>{unit.name}</option>)}
            </select>
            {organization.status==='PENDING' && <small className="block text-xs font-normal text-slate-600">Loading departments…</small>}
            {organization.status==='VERIFIED' && organization.departments.length===0 && <small role="status" className="block text-xs font-normal text-slate-700">No approved departments yet. Open Workforce → Organization to create one.</small>}
            {['DENIED','UNAVAILABLE'].includes(organization.status) && <small role="alert" className="block text-xs font-normal text-rose-800">Departments could not be loaded. Retry the request before submitting.</small>}
          </label>
          <label className="text-sm font-semibold text-slate-800">Employment type
            <select aria-label="Employment type" value={form.employment_type}
              onChange={event => update('employment_type', event.target.value)}
              className="mt-1 block min-h-10 w-full rounded-md border border-slate-300 bg-white px-2 text-sm text-slate-900">
              {EMPLOYMENT_RELATIONSHIPS.map(item=><option key={item.value} value={item.value}>{item.label}</option>)}
            </select>
            <small className="mt-1 block text-xs font-normal text-slate-600">{employmentChoice?.help}</small>
          </label>
          <label className="text-sm font-semibold text-slate-800">Location *
            <input required maxLength={180} list="wilsy-headcount-workplace-references"
              aria-label="Work location" value={form.work_location}
              onChange={event => update('work_location', event.target.value)}
              placeholder="Search a city or enter your employer's workplace"
              className="mt-1 block min-h-10 w-full rounded-md border border-slate-300 bg-white px-2 text-sm text-slate-900"/>
            <datalist id="wilsy-headcount-workplace-references">
              {WORKPLACE_SUGGESTIONS.map(place=><option key={place} value={place}/>)}
            </datalist>
 
          </label>
          <label className="text-sm font-semibold text-slate-800">Seats *
            <input type="number" aria-label="Seats" min="1" max="50" step="1" required
              value={form.headcount} onChange={event=>update('headcount',event.target.value)}
              className="mt-1 block min-h-10 w-full rounded-md border border-slate-300 bg-white px-2 text-sm text-slate-900"/>
          </label>
          {sourcePageVerified && overlaps.length>0 && <section data-testid="headcount-source-context"
            aria-label="Existing headcount review" className="sm:col-span-2 rounded-lg border border-blue-200 bg-blue-50 p-3">
            <h3 className="text-sm font-bold text-slate-900">Similar request exists</h3>
            <p className="text-sm text-slate-700">{overlaps.length} matching role and department request{overlaps.length===1?'':'s'} found.</p>
            <ul className="mt-2 text-xs text-slate-700">{overlaps.slice(0,4).map(row=>
              <li key={row.id}>{row.title} · {row.status} · {row.id}</li>)}</ul>
            <label className="mt-2 flex items-start gap-2 text-sm text-slate-800">
              <input type="checkbox" aria-label="Acknowledge reviewed overlapping requisitions"
                checked={overlapAcknowledgementKey===overlapKey}
                onChange={event=>setOverlapAcknowledgementKey(event.target.checked?overlapKey:'')}/>
              I reviewed these requests and still need another.
            </label>
          </section>}
          <div className="sm:col-span-2" aria-label="Business case composer">
            <label htmlFor="wilsy-headcount-business-case" className="block text-xs font-semibold text-slate-800">Business justification *</label>
 
            <textarea id="wilsy-headcount-business-case" aria-label="Business justification" required maxLength={4000}
              rows={3} value={form.business_justification}
              onChange={event => update('business_justification', event.target.value)}
              placeholder="Explain the confirmed business need, alternatives, funding owner and expected outcomes."
              className="mt-2 block w-full rounded-md border border-slate-300 bg-white p-3 text-sm text-slate-900"/>
            {draftRequiresReview && <p role="alert" className="mt-2 rounded-md border border-rose-300 bg-rose-50 p-2 text-xs font-semibold text-rose-900">
              Role context changed after your selected draft. Update the business justification or select a current suggestion before submitting.
            </p>}
            <details aria-label="Suggested justifications" className="mt-3 rounded-lg border border-slate-200 bg-slate-50 p-3">
              <summary className="cursor-pointer text-sm font-semibold text-blue-900">Help me write the justification</summary>
              {drafts.length === 0
                ? <p role="status" className="mt-3 text-sm text-slate-700">Complete the position, department and work location to see relevant drafts.</p>
                : <div className="mt-3 grid gap-2">
                  {drafts.map(suggestion => <button type="button" key={suggestion.id}
                    disabled={!admitted || inFlight.current}
                    onClick={() => insertSuggestedDraft(suggestion)}
                    className="rounded-lg border border-slate-300 bg-white p-3 text-left text-sm font-semibold text-blue-900 hover:bg-blue-50 disabled:opacity-50">
                    {suggestion.title} <span className="ml-2 text-xs font-normal text-slate-600">Use draft</span>
                  </button>)}
                </div>}
            </details>
          </div>
          <div className="wilsyHeadcountActions flex flex-wrap items-center justify-end gap-2 border-t border-slate-200 pt-3 sm:col-span-2">
            <button type="button" onClick={closeEditor} className="min-h-10 rounded-md border border-slate-300 px-4 text-sm font-semibold text-slate-700">Cancel</button>
            <button type="submit" name="intent" value="draft" disabled={inFlight.current || !admitted || !canCreateDraft || organization.status!=='VERIFIED'}
              className="min-h-10 rounded-md border border-blue-300 bg-white px-4 text-sm font-semibold text-blue-900 disabled:opacity-50">Save draft</button>
            <button type="submit" name="intent" value="submit" disabled={inFlight.current || !admitted || !canCreateDraft || organization.status!=='VERIFIED'}
              style={{backgroundColor:'#173c70',color:'#fff',WebkitTextFillColor:'#fff'}} className="min-h-10 rounded-md px-4 text-sm font-semibold disabled:opacity-50">Submit for approval</button>
          </div>
        </form>}
      </div>
    </div>
  );
}

/**
 * Submit an existing EOS draft for independent review. This does not approve,
 * admit a person or infer that the caller may also decide the requisition.
 */
export function HeadcountDraftSubmit({ tenantId, admitted, requisition, onSubmitted }) {
  const [state, setState] = useState({ kind: 'IDLE', text: '' });
  const keyRef = useRef(null);
  const inFlight = useRef(false);
  const scopeRef = useRef(tenantId);
  useEffect(() => {
    scopeRef.current = tenantId;
    keyRef.current = null;
    setState({ kind: 'IDLE', text: '' });
  }, [tenantId, requisition?.id, requisition?.revision]);

  if (!requisition || requisition.status !== 'DRAFT') return null;
  const submit = async () => {
    if (!admitted || inFlight.current || !tenantId
        || !/^REQ-[A-F0-9]{24}$/.test(String(requisition.id))
        || !Number.isSafeInteger(requisition.revision) || requisition.revision < 1) return;
    if (!keyRef.current) {
      try {
        keyRef.current = issueReplayKey();
      } catch {
        setState({ kind: 'ERROR', text: 'Secure command identifier unavailable; no request was sent.' });
        return;
      }
    }
    inFlight.current = true;
    const requestedTenant = tenantId;
    setState({ kind: 'PENDING', text: 'Submitting for independent review…' });
    try {
      const response = await api.post(
        '/hr/headcount-requisitions/' + encodeURIComponent(requisition.id) + '/submit',
        { expected_revision: requisition.revision },
        { headers: { 'X-Tenant-ID': requestedTenant, 'Idempotency-Key': keyRef.current } },
      );
      if (scopeRef.current !== requestedTenant) return;
      const record = response?.data;
      if (record?.tenant_id !== requestedTenant
          || record?.requisition_id !== requisition.id
          || record?.status !== 'SUBMITTED') {
        throw new Error('HEADCOUNT_SUBMISSION_UNVERIFIED');
      }
      setState({ kind: 'ACCEPTED', text: 'Submitted; independent decision remains outstanding.' });
      keyRef.current = null;
      if (typeof onSubmitted === 'function') {
        try {
          await onSubmitted();
        } catch {
          if (scopeRef.current === requestedTenant) {
            setState({ kind: 'ACCEPTED', text: 'Submission acknowledged; current list refresh unavailable.' });
          }
        }
      }
    } catch (error) {
      if (scopeRef.current === requestedTenant) {
        setState({ kind: 'ERROR', text: 'Submission unverified: ' + safeCode(error) });
      }
    } finally {
      inFlight.current = false;
    }
  };
  return <div className="flex flex-col items-start gap-1">
    <button type="button" disabled={!admitted || state.kind === 'PENDING'}
      onClick={submit}
      className="min-h-9 rounded-md border border-blue-300 bg-blue-50 px-3 text-xs font-semibold text-blue-900 hover:bg-blue-100 disabled:opacity-50">
      Submit for review
    </button>
    {state.kind !== 'IDLE' && <span role="status" className="text-xs text-slate-700">{state.text}</span>}
  </div>;
}


/**
 * Draft editable role-aware review language using only the current EOS record.
 * The content suggests checks; it never asserts a verified budget or approval.
 */
export const containsHeadcountDecisionDraftInstructions = reason => /\[[^\]\r\n]{8,300}\]/.test(String(reason || ''));

export const suggestHeadcountDecisionReasons = (record, decision='APPROVE') => {
  if (record?.status!=='SUBMITTED' || !['APPROVE','REJECT'].includes(decision)) return [];
  const role=String(record.title||'').trim().slice(0,180);
  const dept=String(record.department||'').trim().slice(0,180);
  const location=String(record.location||'').trim().slice(0,180);
  const seats=Number.isSafeInteger(record.headcount)&&record.headcount>0?record.headcount:null;
  if(!role||!dept||!location||!seats)return [];
  const area=/hr|people|talent|recruit|workforce/i.test(role)?'people operations and employee governance'
    :/sales|revenue|account|customer/i.test(role)?'customer service and commercial delivery'
    :/engineer|software|technology|data|security|architect/i.test(role)?'technology delivery and control ownership'
    :/finance|billing|accountant|credit|payroll/i.test(role)?'financial controls and reporting'
    :/legal|compliance|risk/i.test(role)?'legal obligations and risk governance'
    :/admin|office|secretar/i.test(role)?'administrative continuity and records'
    :/chief|director|executive|board|head of/i.test(role)?'executive accountability and governance'
    :/operation|logistic|procure|supply|service/i.test(role)?'operational capacity and service continuity'
    :'role responsibilities and accountable business delivery';
  const request=seats+' '+(seats===1?'seat':'seats')+' for '+role+' in '+dept+' at '+location;
  return decision==='APPROVE'?[
    {id:'need',title:'Business need',body:'I recommend approval of '+request+' to address the proposed need for '+area+'. [State the evidence personally verified, alternatives considered, funding confirmation and measurable outcomes before recording this decision.]'},
    {id:'capacity',title:'Capacity and delivery',body:'I recommend approval of '+request+' subject to the confirmed delivery and staffing requirements for '+area+'. [Document the verified workload, business owner, budget authority and operational measures.]'},
    {id:'oversight',title:'Governance and controls',body:'I recommend approval of '+request+' based on the proposed scope of '+area+'. [Record the independently verified reporting line, responsible budget owner and any approval conditions.]'},
  ]:[
    {id:'evidence',title:'Missing evidence',body:'I cannot approve '+request+' because [identify the exact missing supporting evidence]. Please document the need for '+area+' and resubmit for independent review.'},
    {id:'funding',title:'Funding clarification',body:'I cannot approve '+request+' until [identify the funding or resource constraint that requires verification]. Please provide the accountable owner and supporting evidence.'},
    {id:'scope',title:'Scope and accountability',body:'I cannot approve '+request+' because [specify the unresolved responsibilities, reporting line or alternatives]. Clarify the business need for '+area+' before resubmission.'},
  ];
};

/**
 * Existing EOS independent headcount decision; maker/checker is enforced by
 * the domain, not browser role inference. Never infer Founder self-approval.
 */
export function HeadcountIndependentDecision({
  tenantId, admitted, requisition, onDecided, founderOwnerMode = false,
}) {
  const makerForCurrentPrincipal = requisition?.current_principal_is_maker === true;
  // This is a presentation hint; Python EOS independently verifies Owner
  // capacity, exact tenant, assigned decision permission and creator identity.
  const compensatingReview = founderOwnerMode && makerForCurrentPrincipal && tenantId === "WILSYTENANT-4CD2FZ4O";
  const [founderAcknowledged,setFounderAcknowledged] = useState(false);
  const [open, setOpen] = useState(false);
  const [decision, setDecision] = useState('APPROVE');
  const [reason, setReason] = useState('');
  const [showSuggestions,setShowSuggestions] = useState(false);
  const [state, setState] = useState({ kind: 'IDLE', text: '' });
  const keyRef = useRef(null);
  const inFlight = useRef(false);
  const scopeRef = useRef(tenantId);
  const dialogRef = useRef(null);
  const openingButtonRef = useRef(null);
  const dialogHeadingId = useId();
  const dialogHelpId = useId();
  useEffect(() => {
    scopeRef.current = tenantId;
    keyRef.current = null;
    setOpen(false);
    setDecision('APPROVE');
    setReason('');
    setShowSuggestions(false);
    setFounderAcknowledged(false);
    setState({ kind: 'IDLE', text: '' });
  }, [tenantId, requisition?.id, requisition?.revision]);

  // The dialog is outside the table cell via a portal, so its width and
  // reading order are independent of the number of grid columns.
  useEffect(() => {
    if (!open) return undefined;
    const previousOverflow = document.body.style.overflow;
    document.body.style.overflow = 'hidden';
    dialogRef.current?.focus();
    const onKeyDown = event => {
      if (event.key === 'Escape' && !inFlight.current) {
        event.preventDefault();
        setOpen(false);
        openingButtonRef.current?.focus();
      }
      if (event.key !== 'Tab' || !dialogRef.current) return;
      const controls = [...dialogRef.current.querySelectorAll(
        'button:not([disabled]),input:not([disabled]),textarea:not([disabled])'
      )].filter(node => node.getClientRects().length > 0);
      if (!controls.length) return;
      const first = controls[0];
      const last = controls[controls.length - 1];
      if (event.shiftKey && (document.activeElement === first || document.activeElement === dialogRef.current)) {
        event.preventDefault();
        last.focus();
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault();
        first.focus();
      }
    };
    document.addEventListener('keydown', onKeyDown);
    return () => {
      document.removeEventListener('keydown', onKeyDown);
      document.body.style.overflow = previousOverflow;
      openingButtonRef.current?.focus();
    };
  }, [open]);

  if (!requisition || requisition.status !== 'SUBMITTED') return null;
  const closeDialog = () => {
    if (inFlight.current) return;
    setOpen(false);
  };
  const send = async event => {
    event.preventDefault();
    if (!admitted || !tenantId || inFlight.current || !reason.trim()
        || containsHeadcountDecisionDraftInstructions(reason)
        || (compensatingReview && (!founderAcknowledged || reason.trim().length < 20))
        || !/^REQ-[A-F0-9]{24}$/.test(String(requisition.id))
        || !Number.isSafeInteger(requisition.revision) || requisition.revision < 1) return;
    if (!keyRef.current) {
      try {
        keyRef.current = issueReplayKey();
      } catch {
        setState({ kind: 'ERROR', text: 'A secure decision identifier is unavailable. Nothing was sent.' });
        return;
      }
    }
    inFlight.current = true;
    const requestedTenant = tenantId;
    setState({ kind: 'PENDING', text: compensatingReview
      ? 'EOS is verifying your audited Founder compensating decision…'
      : 'EOS is verifying the independent decision…' });
    try {
      const response = await api.post(
        '/hr/headcount-requisitions/' + encodeURIComponent(requisition.id) + '/decision',
        { expected_revision: requisition.revision, decision, reason: reason.trim(),
          ...(compensatingReview ? {founder_override_acknowledged: founderAcknowledged} : {}) },
        { headers: { 'X-Tenant-ID': requestedTenant, 'Idempotency-Key': keyRef.current } },
      );
      if (scopeRef.current !== requestedTenant) return;
      const data = response?.data;
      const expectedStatus = decision === 'APPROVE' ? 'APPROVED' : 'REJECTED';
      if (data?.tenant_id !== requestedTenant || data?.requisition_id !== requisition.id
          || data?.status !== expectedStatus
          || (compensatingReview && data?.approval?.decision_basis !== 'WILSY_CANONICAL_OWNER_HEADCOUNT_COMPENSATING_REVIEW_V1'))
        throw new Error('HEADCOUNT_DECISION_UNVERIFIED');
      setState({ kind: 'ACCEPTED', text: expectedStatus === 'APPROVED'
        ? 'EOS accepted the approval. Revalidating the request list…'
        : 'EOS recorded the rejection. Revalidating the request list…' });
      keyRef.current = null;
      setOpen(false);
      if (typeof onDecided === 'function') {
        try {
          await onDecided();
        } catch {
          if (scopeRef.current === requestedTenant) {
            setState({ kind: 'ACCEPTED', text: 'EOS accepted the decision, but the list could not be reverified. Refresh before taking another action.' });
          }
        }
      }
    } catch (error) {
      if (scopeRef.current === requestedTenant) {
        const status = error?.response?.status;
        // EOS domain failures can be returned as a direct string detail rather
        // than the generic HTTP validation-error envelope. Classify only the
        // exact canonical reason; do not guess from 422 or expose backend traces.
        const detail = error?.response?.data?.detail;
        const domainCode = typeof detail === 'string' ? detail
          : (detail && typeof detail === 'object' && !Array.isArray(detail)
            ? detail.code || detail.error_code : null);
        const message = domainCode === 'HEADCOUNT_DECISION_DRAFT_INSTRUCTIONS_UNRESOLVED'
          ? 'The reason still contains unfinished drafting instructions. Replace the bracketed prompts with your own documented facts; no decision was recorded.'
          : domainCode === 'HEADCOUNT_FOUNDER_DECISION_NOT_AUTHORIZED'
          ? 'This session is not authorized to use the WILSY Founder headcount control. Sign in as canonical Owner with a separately assigned headcount decision permission; no decision was recorded.'
          : domainCode === 'HEADCOUNT_FOUNDER_DECISION_REASON_REQUIRED'
            ? 'Founder compensating review requires a reason of at least 20 characters and an explicit acknowledgement. No decision was recorded.'
          : domainCode === 'REQUISITION_MAKER_CHECKER_VIOLATION'
          ? 'Independent review required. This requisition was created by the current principal. A different independently authorized reviewer is required, unless canonical WILSY Owner completes a separately authorized, acknowledged Founder compensating review. No decision was recorded.'
          : status === 403
            ? 'EOS denied this decision for the current employer and reviewer. Check the separately assigned HR decision permission and independent reviewer identity. No decision was confirmed.'
            : status === 409
              ? 'This requisition changed since it was opened. No new decision is confirmed. Close the panel and refresh the list before retrying.'
              : status === 422
                ? 'EOS rejected the submitted decision details. No decision was confirmed. Review the reason and request status before retrying.'
                : 'EOS did not confirm the decision. Check the current request status before retrying. Reference: ' + safeCode(error);
        setState({ kind: 'ERROR', text: message });
      }
    } finally {
      inFlight.current = false;
    }
  };
  const updateDecision = value => {
    if (!['APPROVE','REJECT'].includes(value)) return;
    setDecision(value);
    setReason('');
    setShowSuggestions(false);
    keyRef.current = null;
    setState({ kind: 'IDLE', text: '' });
  };
  const updateReason = value => {
    setReason(value);
    keyRef.current = null;
    setState({ kind: 'IDLE', text: '' });
  };
  const reasonSuggestions=suggestHeadcountDecisionReasons(requisition,decision);
  return <>
    <div className="flex flex-col items-start gap-2">
      <button type="button" ref={openingButtonRef}
        disabled={!admitted || state.kind === 'PENDING'}
        aria-haspopup="dialog" aria-expanded={open}
        onClick={() => { setState({ kind: 'IDLE', text: '' }); setOpen(true); }}
        style={{backgroundColor:'#173c70',color:'#fff',WebkitTextFillColor:'#fff',whiteSpace:'nowrap',fontSize:12,padding:'7px 10px',minHeight:36}} className="rounded-md border border-blue-800 font-semibold focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-800 disabled:opacity-50">
        Review decision
      </button>
      {state.kind !== 'IDLE' && !open && <p role={state.kind === 'ERROR' ? 'alert' : 'status'}
        className="max-w-xs text-sm font-semibold text-slate-800">{state.text}</p>}
    </div>
    {open && createPortal(
      <div className="fixed inset-0 z-[100] flex items-center justify-center bg-slate-950/70 px-3 py-4 sm:px-6"
        data-testid="headcount-decision-backdrop">
        <style>{`.wilsyDecisionDialog, .wilsyDecisionDialog h2, .wilsyDecisionDialog h3, .wilsyDecisionDialog label, .wilsyDecisionDialog legend, .wilsyDecisionDialog p, .wilsyDecisionDialog dt, .wilsyDecisionDialog dd {color:#0f172a !important;-webkit-text-fill-color:#0f172a !important;text-transform:none !important;letter-spacing:normal !important;font-variant:normal !important;} .wilsyDecisionDialog button, .wilsyDecisionDialog button span, .wilsyDecisionDialog textarea, .wilsyDecisionDialog fieldset {text-transform:none !important;letter-spacing:normal !important;font-variant:normal !important;} .wilsyDecisionDialog label, .wilsyDecisionDialog legend {font-size:14px;line-height:1.55;}  .wilsyDecisionDialog textarea{color:#0f172a !important;-webkit-text-fill-color:#0f172a !important;background:#fff !important;} .wilsyDecisionDialog textarea::placeholder{color:#475569 !important;-webkit-text-fill-color:#475569 !important;} .wilsyDecisionDialog .wilsyDecisionConfirm,.wilsyDecisionDialog .wilsyDecisionStatus{color:#fff !important;-webkit-text-fill-color:#fff !important;} .wilsyDecisionDialog .wilsyDecisionStatus{background:#b45309 !important;} .wilsyDecisionDialog button{color:#1e3a8a !important;-webkit-text-fill-color:#1e3a8a !important;} .wilsyDecisionDialog .wilsyDecisionConfirm{color:#fff !important;-webkit-text-fill-color:#fff !important;}`}</style>
        <section role="dialog" aria-modal="true" aria-labelledby={dialogHeadingId}
          aria-describedby={dialogHelpId} tabIndex={-1} ref={dialogRef}
          className="wilsyDecisionDialog flex max-h-[calc(100dvh-2rem)] w-full max-w-2xl flex-col overflow-hidden rounded-xl border border-slate-300 bg-white text-slate-900 shadow-2xl focus:outline-none">
          <header className="flex shrink-0 items-start justify-between gap-4 border-b border-slate-200 bg-white px-5 py-4 sm:px-6">
            <div>
              <p className="text-xs font-semibold text-slate-600">People · Headcount decision</p>
              <h2 id={dialogHeadingId} className="mt-1 text-xl font-bold leading-snug text-slate-950">Review requisition</h2>
              <p className="mt-1 text-sm text-slate-600">{requisition.id}</p>
            </div>
            <button type="button" aria-label="Close requisition review" onClick={closeDialog}
              disabled={state.kind === 'PENDING'}
              className="shrink-0 rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm font-bold text-slate-800 hover:bg-slate-100 focus-visible:outline focus-visible:outline-2 focus-visible:outline-blue-800 disabled:opacity-50">
              Close
            </button>
          </header>
          <div className="min-h-0 overflow-y-auto px-5 py-3 sm:px-6">
            <details className="rounded-lg border border-slate-200 bg-slate-50 p-3">
              <summary className="cursor-pointer text-sm font-semibold text-slate-900">Submitted requisition · {requisition.title || 'Position not verified'}</summary>
              <dl className="mt-3 grid gap-3 text-sm sm:grid-cols-2">
                <div><dt className="font-semibold text-slate-600">Department</dt><dd className="mt-1 break-words font-medium text-slate-900">{requisition.department || 'Unavailable'}</dd></div>
                <div><dt className="font-semibold text-slate-600">Requested seats</dt><dd className="mt-1 font-medium text-slate-900">{Number.isSafeInteger(requisition.headcount) ? requisition.headcount : 'Unavailable'}</dd></div>
                <div><dt className="font-semibold text-slate-600">Work location</dt><dd className="mt-1 break-words font-medium text-slate-900">{requisition.location || 'Unavailable'}</dd></div>
                <div><dt className="font-semibold text-slate-600">EOS status</dt><dd className="mt-1"><span className="wilsyDecisionStatus inline-flex rounded-md border border-amber-700 bg-amber-700 px-2 py-1 text-xs font-bold text-white">Submitted</span></dd></div>
              </dl>
            </details>
            <p id={dialogHelpId} className="mt-4 rounded-lg border border-blue-200 bg-blue-50 p-3 text-sm leading-6 text-slate-800">
              {compensatingReview
                ? 'Canonical WILSY Founder compensating review: you are the original maker. This is not an independent review. Python EOS will require active Owner capacity, a separately assigned headcount decision permission, your acknowledgement and a documented reason.'
                : 'EOS requires an independent reviewer. A request creator cannot approve or reject their own requisition merely by changing HR capacity. The canonical WILSY Owner compensating process is separate and explicitly governed.'}
            </p>
            <form id="wilsy-headcount-decision-form" onSubmit={send} className="mt-5 space-y-5">
              <fieldset disabled={state.kind === 'PENDING'}>
                <legend className="mb-2 text-sm font-bold text-slate-900">Your decision</legend>
                <div className="grid gap-3 sm:grid-cols-2">
                  <label className={'flex min-h-14 cursor-pointer items-center gap-3 rounded-lg border-2 px-4 py-3 text-sm font-bold focus-within:ring-2 focus-within:ring-blue-800 ' +
                    (decision === 'APPROVE' ? 'border-emerald-700 bg-emerald-50 text-emerald-950' : 'border-slate-300 bg-white text-slate-800')}>
                    <input type="radio" name="headcount-decision" value="APPROVE" checked={decision === 'APPROVE'}
                      onChange={() => updateDecision('APPROVE')} className="h-4 w-4 accent-emerald-700"/>
                    Approve request
                  </label>
                  <label className={'flex min-h-14 cursor-pointer items-center gap-3 rounded-lg border-2 px-4 py-3 text-sm font-bold focus-within:ring-2 focus-within:ring-blue-800 ' +
                    (decision === 'REJECT' ? 'border-red-700 bg-red-50 text-red-950' : 'border-slate-300 bg-white text-slate-800')}>
                    <input type="radio" name="headcount-decision" value="REJECT" checked={decision === 'REJECT'}
                      onChange={() => updateDecision('REJECT')} className="h-4 w-4 accent-red-700"/>
                    Reject request
                  </label>
                </div>
              </fieldset>
              <div className="rounded-lg border border-slate-200 bg-slate-50 p-3">
                <button type="button" aria-expanded={showSuggestions}
                  onClick={()=>setShowSuggestions(v=>!v)}
                  className="w-full rounded-md border border-blue-300 bg-white px-3 py-2 text-left text-sm font-bold text-blue-900">
                  {showSuggestions?'Hide suggested reasons':'Suggest a decision reason'}
                </button>
                <p className="mt-2 text-xs leading-5 text-slate-700">Optional suggestions based on this requisition’s role, department, location and seats. They do not verify the business case, budget or reviewer authority.</p>
                {showSuggestions && <div className="mt-3 grid gap-2">
                  {reasonSuggestions.map(item=><button type="button" key={item.id}
                    onClick={()=>{updateReason(item.body);setShowSuggestions(false);}}
                    className="rounded-lg border border-slate-300 bg-white px-3 py-3 text-left text-sm font-bold text-blue-900 hover:border-blue-500 hover:bg-blue-50">
                    {item.title}<span className="block pt-1 text-xs font-normal leading-5 text-slate-700">{item.body}</span>
                  </button>)}
                  <p className="text-xs font-semibold text-slate-700">Selecting inserts an editable starting point, not verified evidence. Replace all bracketed prompts with your own documented findings before recording the decision.</p>
                </div>}
              </div>
              {compensatingReview && <label className="flex items-start gap-3 rounded-lg border border-blue-300 bg-blue-50 p-3 text-sm font-semibold leading-6 text-slate-950">
                <input type="checkbox" checked={founderAcknowledged} disabled={state.kind==='PENDING'}
                  onChange={event=>{setFounderAcknowledged(event.target.checked);keyRef.current=null;setState({kind:'IDLE',text:''});}}
                  className="mt-1 h-4 w-4 shrink-0 accent-blue-800" />
                I understand that I created this requisition and am making a Founder decision rather than an independent review. EOS will record my identity, decision and reason for audit.
              </label>}
              <label className="block text-sm font-bold text-slate-900" htmlFor="wilsy-headcount-decision-reason">
                {decision === 'APPROVE' ? 'Reason for approval' : 'Reason for rejection'} <span aria-hidden="true">*</span>
              </label>
              <textarea id="wilsy-headcount-decision-reason" required minLength={1} maxLength={2000}
                rows={4} value={reason} disabled={state.kind === 'PENDING'}
                onChange={event => updateReason(event.target.value)}
                aria-describedby="wilsy-headcount-decision-reason-help"
                placeholder={decision === 'APPROVE' ? 'State the business rationale and what has been verified.' : 'Explain the concern and what must change before resubmission.'}
                className="mt-[-12px] block min-h-28 w-full resize-y rounded-lg border border-slate-400 bg-white p-3 text-base font-medium text-slate-950 placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-blue-800 disabled:opacity-60"/>
              <p id="wilsy-headcount-decision-reason-help" className="mt-[-12px] text-xs text-slate-600">
                {compensatingReview?'At least 20 characters · ':''}{reason.length.toLocaleString()}/2,000 characters. Your reason will be recorded with the decision. Unresolved bracketed drafting instructions cannot be submitted.
              </p>
              {containsHeadcountDecisionDraftInstructions(reason) && <p role="alert" className="mt-1 text-sm font-semibold text-red-800">Complete the bracketed evidence prompts in your own words before submitting this decision.</p>}
              {state.kind !== 'IDLE' && <p role={state.kind === 'ERROR' ? 'alert' : 'status'}
                className={'rounded-lg border p-3 text-sm font-semibold leading-6 ' + (state.kind === 'ERROR'
                  ? 'border-red-300 bg-red-50 text-red-950'
                  : 'border-blue-200 bg-blue-50 text-blue-950')}>{state.text}</p>}
            </form>
          </div>
          <footer className="flex shrink-0 flex-wrap items-center justify-end gap-3 border-t border-slate-200 bg-white px-5 py-4 sm:px-6">
            <button type="button" onClick={closeDialog} disabled={state.kind === 'PENDING'}
              className="min-h-11 rounded-lg border border-slate-400 bg-white px-4 py-2.5 text-sm font-bold text-slate-800 hover:bg-slate-100 focus-visible:outline focus-visible:outline-2 focus-visible:outline-blue-800 disabled:opacity-50">
              Cancel
            </button>
            <button type="submit" form="wilsy-headcount-decision-form"
              disabled={!admitted || state.kind === 'PENDING' || !reason.trim() || containsHeadcountDecisionDraftInstructions(reason)
                || (compensatingReview && (!founderAcknowledged || reason.trim().length < 20))}
              className={'wilsyDecisionConfirm min-h-11 rounded-lg px-5 py-2.5 text-sm font-bold text-white focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-800 disabled:cursor-not-allowed disabled:opacity-50 ' +
                (decision === 'APPROVE' ? 'bg-emerald-800 hover:bg-emerald-900' : 'bg-red-800 hover:bg-red-900')}>
              {state.kind === 'PENDING' ? 'Verifying with EOS…' : compensatingReview
                ? decision === 'APPROVE' ? 'Record Founder approval' : 'Record Founder rejection'
                : decision === 'APPROVE' ? 'Approve requisition' : 'Reject requisition'}
            </button>
          </footer>
        </section>
      </div>,
      document.body,
    )}
  </>;
}

/* ARTIFACT: client/src/components/hr/FounderHeadcountStart.jsx
 * VERSION: v3.4.8-ON-DEMAND-REQUISITION-CONTEXT
 * AUTHORITY BOUNDARY: Authenticated EOS draft requisition only.
 * TENANT POSTURE: Verified tenant-bound request and response; never a fallback.
 * FAIL-CLOSED POSTURE: No approval or employee existence inferred.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
