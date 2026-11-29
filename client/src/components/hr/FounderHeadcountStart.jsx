/**
 * TITLE: WILSY OS First HR Leadership Headcount Command
 * VERSION: v3.0.0-TASK-FIRST-SOURCE-BOUND-REQUEST
 * AUTHORITY: Existing Python EOS HeadcountRequisitionRouter only.
 * EPITOME: Source-verified, tenant-scoped headcount creation with explicit
 *          human-selected role-context justification suggestions, never approval.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/hr/FounderHeadcountStart.jsx
 * COLLABORATION / OWNERSHIP: HrDashboard authenticated scope and source readback.
 * CERTIFICATION / UPDATE DATE: 2026-11-29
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
import React, { useEffect, useRef, useState } from 'react';
import api from '../../services/api';
import {getPositionReferenceSuggestions} from './organizationPositionCatalog';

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

export default function FounderHeadcountStart({ tenantId, admitted, verifiedRequisitions = null, onCreated, onRouteChange }) {
  const [open, setOpen] = useState(() => window.location.pathname === '/people/headcount/new');
  const [organization, setOrganization] = useState({status:'IDLE',departments:[],positions:[]});
  const [showDraftHelp,setShowDraftHelp] = useState(false);
  const pendingSubmitKey = useRef(null);
  const organizationSequence = useRef(0);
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
    setOpen(window.location.pathname === '/people/headcount/new');
    setOrganization({status:'IDLE',departments:[],positions:[]});
    setShowDraftHelp(false);
    pendingSubmitKey.current = null;
    setForm({ ...EMPTY });
    setDraftChoice('');
    setDraftRequiresReview(false);
    setOverlapAcknowledgementKey('');
    setStatus({ kind: 'IDLE', text: '' });
    keyRef.current = null;
  }, [tenantId]);
  useEffect(() => {
    const onPop = () => setOpen(window.location.pathname === '/people/headcount/new');
    window.addEventListener('popstate',onPop);
    return () => window.removeEventListener('popstate',onPop);
  },[]);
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
        setOrganization({
          status:'VERIFIED',
          departments:data.items.filter(row=>row.kind==='DEPARTMENT' && row.status==='APPROVED'),
          positions:data.items.filter(row=>row.kind==='POSITION' && row.status==='APPROVED'),
        });
      })
      .catch(error => {
        if (seq !== organizationSequence.current || scopeRef.current!==tenant) return;
        setOrganization({status:error?.response?.status===403?'DENIED':'UNAVAILABLE',departments:[],positions:[]});
      });
    return () => { organizationSequence.current += 1; };
  },[open,tenantId,admitted]);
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
  const positionReferences = getPositionReferenceSuggestions(form.position_title, [
    'HR Director','HR Manager','HR Generalist','HR Administrator','Operations Manager',
    'Software Engineer','Regional Compliance Officer',
  ], 24);
  const employmentChoice=EMPLOYMENT_RELATIONSHIPS.find(item=>item.value===form.employment_type);
  const approvedRoleMatch = organization.positions.find(item => item.name.trim().toLocaleLowerCase() === form.position_title.trim().toLocaleLowerCase());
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
    if (!admitted || !tenantId || inFlight.current) return;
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
    setStatus({ kind: 'PENDING', text: 'Submitting one governed draft requisition…' });
    try {
      const response = await api.post('/hr/headcount-requisitions', payload, {
        headers: { 'X-Tenant-ID': requestedTenant, 'Idempotency-Key': keyRef.current },
      });
      const result = response?.data;
      if (scopeRef.current !== requestedTenant) return;
      if (result?.tenant_id !== requestedTenant
          || !/^REQ-[A-F0-9]{24}$/.test(String(result?.requisition_id))
          || result?.status !== 'DRAFT') {
        throw new Error('HEADCOUNT_READBACK_PROVENANCE_UNVERIFIED');
      }
      setStatus({
        kind: 'ACCEPTED',
        text: 'Draft requisition accepted by EOS. Approval has not been granted.',
      });
      setOpen(false);
      setForm({ ...EMPTY });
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
      setStatus({ kind: 'ERROR', text: 'EOS did not verify the draft: ' + safeCode(error) });
    } finally {
      inFlight.current = false;
    }
  };
  return (
    <div className="w-full wilsyHeadcountComposer" data-testid="first-hr-headcount-command">
      <button type="button" disabled={!admitted || inFlight.current}
        onClick={() => setOpen(value => !value)}
        aria-expanded={open} aria-controls="first-hr-headcount-form"
        className="min-h-9 rounded-md border border-blue-300 bg-blue-50 px-3 text-xs font-semibold text-blue-900 hover:bg-blue-100 disabled:opacity-50">
        {open ? 'Close requisition' : 'Create headcount request'}
      </button>
      <p className="mt-1 text-xs text-slate-600">
        Prepare one requisition from real role context. Draft suggestions are optional; EOS and an independent checker retain final authority.
      </p>
      {status.kind !== 'IDLE' && <p role="status" className="mt-1 text-xs text-slate-800">{status.text}</p>}
      <div id="first-hr-headcount-form" hidden={!open}>
        {open && <form onSubmit={submit} className="mt-3 grid gap-3 rounded-lg border border-slate-300 bg-white p-3 sm:grid-cols-2">
          <label className="text-xs font-semibold text-slate-800">Position title
            <input required aria-label="Position title" list="wilsy-headcount-role-suggestions"
              maxLength={180} value={form.position_title} placeholder="Search or enter a role"
              onChange={event => update('position_title', event.target.value)}
              className="mt-1 block min-h-10 w-full rounded-md border border-slate-300 bg-white px-2 text-sm text-slate-900" />
            <datalist id="wilsy-headcount-role-suggestions">
              {positionReferences.map(item=><option key={item.title} value={item.title}/>)}
            </datalist>
            <small className="mt-1 block text-xs font-normal text-slate-700">Search or enter any position title. Suggestions are reference terms, not authorized positions.</small>
          </label>
          <label className="text-xs font-semibold text-slate-800">Department identifier
            <input required maxLength={180} value={form.department_id} onChange={event => update('department_id', event.target.value)}
              className="mt-1 block min-h-10 w-full rounded-md border border-slate-300 px-2 text-sm text-slate-900" />
          </label>
          <label className="text-xs font-semibold text-slate-800">Employment relationship
            <select aria-label="Employment type" value={form.employment_type}
              onChange={event => update('employment_type', event.target.value)}
              className="mt-1 block min-h-10 w-full rounded-md border border-slate-300 bg-white px-2 text-sm text-slate-900">
              {EMPLOYMENT_RELATIONSHIPS.map(item=><option key={item.value} value={item.value}>{item.label}</option>)}
            </select>
            <small className="mt-1 block text-xs font-normal text-slate-700">{employmentChoice?.help}</small>
            <small className="block text-xs font-normal text-slate-700">Working hours, hybrid/remote arrangements and contractors require separate governed classification.</small>
          </label>
          <label className="text-xs font-semibold text-slate-800">Primary work location
            <input required maxLength={180} list="wilsy-headcount-workplace-references"
              aria-label="Work location" value={form.work_location}
              onChange={event => update('work_location', event.target.value)}
              placeholder="Search a city or enter your employer's workplace"
              className="mt-1 block min-h-10 w-full rounded-md border border-slate-300 bg-white px-2 text-sm text-slate-900"/>
            <datalist id="wilsy-headcount-workplace-references">
              {WORKPLACE_SUGGESTIONS.map(place=><option key={place} value={place}/>)}
            </datalist>
            <small className="mt-1 block text-xs font-normal text-slate-700">Select a suggested place or enter any country, city, site or approved workplace. References are not verified tenant offices.</small>
          </label>
          <aside data-testid="headcount-source-context" aria-label="Existing headcount review" className="sm:col-span-2 rounded-lg border border-slate-300 bg-slate-50 p-3">
            <h3 className="text-sm font-bold !text-[#173451]" style={{color:'#173451',WebkitTextFillColor:'#173451'}}>Existing headcount context</h3>
            {sourcePageVerified ? <>
              <p className="mt-1 text-xs text-slate-700">Verified EOS page: {verifiedRows.length} of {verifiedRequisitions.total} requisitions, starting at offset {verifiedRequisitions.offset}. {verifiedRequisitions.hasMore ? 'More source pages exist; this is not a full-employer duplicate check.' : 'Only the currently loaded authorized page is compared.'}</p>
              {overlaps.length > 0 ? <div className="mt-2 rounded-md border border-blue-200 bg-white p-3">
                <p className="text-sm font-semibold text-slate-900">{overlaps.length} possible overlapping requisition{overlaps.length===1?'':'s'} on this verified page</p>
                <ul className="mt-2 grid gap-1 text-xs text-slate-700">
                  {overlaps.slice(0,4).map(row=><li key={row.id}>{row.id} · {row.title} · {row.status}</li>)}
                  {overlaps.length>4 && <li>And {overlaps.length-4} additional matching records on this page</li>}
                </ul>
                <label className="mt-3 flex items-start gap-2 text-sm font-semibold text-slate-900">
                  <input type="checkbox" aria-label="Acknowledge reviewed overlapping requisitions"
                    checked={overlapAcknowledgementKey===overlapKey}
                    onChange={event=>setOverlapAcknowledgementKey(event.target.checked?overlapKey:'')}
                    className="mt-0.5 size-4 accent-blue-800"/>
                  I reviewed these requests and still need an additional requisition.
                </label>
              </div> : <p className="mt-2 text-xs text-slate-700">No exact role-and-department match appears on this loaded page. Other pages may contain relevant requests.</p>}
            </> : <p role="status" className="mt-1 text-xs text-slate-700">Headcount context is not source-verified. No duplicate count is inferred; source authorization still controls submission.</p>}
          </aside>
          <div className="sm:col-span-2" aria-label="Business case composer">
            <label htmlFor="wilsy-headcount-business-case" className="block text-xs font-semibold text-slate-800">Business justification *</label>
            <p className="mt-1 text-xs text-slate-700">Use your own evidence or select a role-aware draft below. Nothing is inserted or sent automatically.</p>
            <textarea id="wilsy-headcount-business-case" aria-label="Business justification" required maxLength={4000}
              rows={5} value={form.business_justification}
              onChange={event => update('business_justification', event.target.value)}
              placeholder="Explain the confirmed business need, alternatives, funding owner and expected outcomes."
              className="mt-2 block w-full rounded-md border border-slate-300 bg-white p-3 text-sm text-slate-900"/>
            {draftRequiresReview && <p role="alert" className="mt-2 rounded-md border border-rose-300 bg-rose-50 p-2 text-xs font-semibold text-rose-900">
              Role context changed after your selected draft. Update the business justification or select a current suggestion before submitting.
            </p>}
            <section aria-label="Suggested justifications" className="mt-3 rounded-lg border border-slate-200 bg-slate-50 p-3">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h3 className="text-sm font-bold text-slate-900">Suggested business cases</h3>
                <span className="text-xs font-semibold text-slate-600">Context-based · review before use</span>
              </div>
              <p className="mt-1 text-xs text-slate-700">Drafts reflect only the position, department, employment type and workplace entered above. They are not verified staffing or budget evidence.</p>
              {drafts.length === 0
                ? <p role="status" className="mt-3 text-sm text-slate-700">Complete the position, department and work location to see relevant drafts.</p>
                : <div className="mt-3 grid gap-3 lg:grid-cols-3">
                  {drafts.map(suggestion => <article key={suggestion.id} className="flex flex-col gap-2 rounded-lg border border-slate-300 bg-white p-3">
                    <h4 className="text-sm font-bold text-slate-900">{suggestion.title}</h4>
                    <p className="flex-1 text-xs leading-relaxed text-slate-700">{suggestion.body}</p>
                    <button type="button" disabled={!admitted || inFlight.current}
                      onClick={() => insertSuggestedDraft(suggestion)}
                      className="min-h-10 rounded-md border border-blue-400 bg-blue-50 px-3 text-xs font-bold text-blue-900 hover:bg-blue-100 disabled:opacity-50">
                      {draftChoice === suggestion.id ? 'Draft inserted — edit above' : 'Use this draft'}
                    </button>
                  </article>)}
                </div>}
              <p className="mt-3 text-xs text-slate-700">Before submitting, validate the actual staffing gap, alternatives, funding owner, reporting line and measurable outcomes. EOS creates a draft only; another authorized person decides.</p>
            </section>
          </div>
          <div className="flex flex-wrap items-center gap-2 sm:col-span-2">
            <button type="submit" disabled={inFlight.current || !admitted}
              className="min-h-10 rounded-md bg-blue-800 px-4 text-xs font-semibold text-white hover:bg-blue-900 disabled:opacity-50">
              Submit draft to EOS
            </button>
            <span className="text-xs text-slate-600">One position · no automatic approval or admission</span>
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
 * Existing EOS independent headcount decision; maker/checker is enforced by
 * the domain, not browser role inference. Never infer Founder self-approval.
 */
export function HeadcountIndependentDecision({
  tenantId, admitted, requisition, onDecided,
}) {
  const [open, setOpen] = useState(false);
  const [decision, setDecision] = useState('APPROVE');
  const [reason, setReason] = useState('');
  const [state, setState] = useState({ kind: 'IDLE', text: '' });
  const keyRef = useRef(null);
  const inFlight = useRef(false);
  const scopeRef = useRef(tenantId);
  useEffect(() => {
    scopeRef.current = tenantId;
    keyRef.current = null;
    setOpen(false);
    setDecision('APPROVE');
    setReason('');
    setState({ kind: 'IDLE', text: '' });
  }, [tenantId, requisition?.id, requisition?.revision]);
  if (!requisition || requisition.status !== 'SUBMITTED') return null;
  const send = async event => {
    event.preventDefault();
    if (!admitted || !tenantId || inFlight.current || !reason.trim()
        || !/^REQ-[A-F0-9]{24}$/.test(String(requisition.id))
        || !Number.isSafeInteger(requisition.revision) || requisition.revision < 1) return;
    if (!keyRef.current) {
      try {
        keyRef.current = issueReplayKey();
      } catch {
        setState({ kind: 'ERROR', text: 'Secure decision identifier unavailable; nothing was submitted.' });
        return;
      }
    }
    inFlight.current = true;
    const requestedTenant = tenantId;
    setState({ kind: 'PENDING', text: 'EOS verifying independent decision authority…' });
    try {
      const response = await api.post(
        '/hr/headcount-requisitions/' + encodeURIComponent(requisition.id) + '/decision',
        { expected_revision: requisition.revision, decision, reason: reason.trim() },
        { headers: { 'X-Tenant-ID': requestedTenant, 'Idempotency-Key': keyRef.current } },
      );
      if (scopeRef.current !== requestedTenant) return;
      const data = response?.data;
      const expectedStatus = decision === 'APPROVE' ? 'APPROVED' : 'REJECTED';
      if (data?.tenant_id !== requestedTenant || data?.requisition_id !== requisition.id
          || data?.status !== expectedStatus) throw new Error('HEADCOUNT_DECISION_UNVERIFIED');
      setState({ kind: 'ACCEPTED', text: 'EOS recorded the independent decision. List revalidation required.' });
      setOpen(false);
      keyRef.current = null;
      if (typeof onDecided === 'function') {
        try {
          await onDecided();
        } catch {
          if (scopeRef.current === requestedTenant) {
            setState({ kind: 'ACCEPTED', text: 'Decision recorded; current list refresh unavailable.' });
          }
        }
      }
    } catch (error) {
      if (scopeRef.current === requestedTenant) {
        setState({ kind: 'ERROR', text: 'EOS denied or could not verify decision: ' + safeCode(error) });
      }
    } finally {
      inFlight.current = false;
    }
  };
  const updateDecision = value => {
    setDecision(value);
    keyRef.current = null;
    setState({ kind: 'IDLE', text: '' });
  };
  const updateReason = value => {
    setReason(value);
    keyRef.current = null;
    setState({ kind: 'IDLE', text: '' });
  };
  return <div className="min-w-[160px]">
    <button type="button" disabled={!admitted || state.kind === 'PENDING'}
      aria-expanded={open} onClick={() => setOpen(value => !value)}
      className="min-h-9 rounded-md border border-blue-300 bg-blue-50 px-3 text-xs font-semibold text-blue-900 disabled:opacity-50">
      {open ? 'Close decision' : 'Independent decision'}
    </button>
    {open && <form onSubmit={send} className="mt-2 grid gap-2 rounded-md border border-slate-300 bg-white p-2">
      <p className="max-w-xs text-xs text-slate-700">EOS rejects a decision by the requisition creator, including a Founder with both HR capacities.</p>
      <label className="text-xs font-semibold text-slate-800">Decision
        <select value={decision} onChange={event => updateDecision(event.target.value)}
          aria-label="Independent headcount decision"
          className="mt-1 block min-h-9 w-full rounded border border-slate-300 bg-white px-2 text-sm">
          <option value="APPROVE">Approve</option>
          <option value="REJECT">Reject</option>
        </select>
      </label>
      <label className="text-xs font-semibold text-slate-800">Reason
        <textarea required maxLength={2000} value={reason}
          onChange={event => updateReason(event.target.value)} rows={2}
          className="mt-1 block w-full rounded border border-slate-300 p-2 text-sm"
          aria-label="Independent decision reason"/>
      </label>
      <button type="submit" disabled={state.kind === 'PENDING' || !reason.trim()}
        className="min-h-9 rounded-md bg-blue-800 px-3 text-xs font-semibold text-white disabled:opacity-50">
        Record decision through EOS
      </button>
    </form>}
    {state.kind !== 'IDLE' && <p role="status" className="mt-1 text-xs text-slate-700">{state.text}</p>}
  </div>;
}

/* ARTIFACT: client/src/components/hr/FounderHeadcountStart.jsx
 * VERSION: v2.3.2-READABLE-HEADCOUNT-REVIEW
 * AUTHORITY BOUNDARY: Authenticated EOS draft requisition only.
 * TENANT POSTURE: Verified tenant-bound request and response; never a fallback.
 * FAIL-CLOSED POSTURE: No approval or employee existence inferred.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
