/**
 * TITLE: WILSY OS Governed Onboarding Preparation Workbench
 * VERSION: v1.2.0-ONBOARDING-EMPTY-HANDOFF-SEMANTIC
 * AUTHORITY: WILSY OS Core Governance
 * EPITOME: Execute authorized non-admission preparation work against approved
 *          Python EOS offers and source-owned readiness records.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/hr/HrOnboardingPreparationWorkspace.jsx
 * COLLABORATION / OWNERSHIP: Mounted from HrDashboard in the current People
 *                            capacity; hrService transports EOS commands.
 * CERTIFICATION / UPDATE DATE: 2026-11-29
 * CHANGELOG: v1.2.0-ONBOARDING-EMPTY-HANDOFF-SEMANTIC replaces dead-end empty onboarding with source-truth next actions to Hiring and Offers, makes blockers and preparation states readable in the mandated semantic foreground, and distinguishes employee identity/offer acceptance from candidate portal identity.
 * HISTORICAL CHANGELOG:
 *   v1.2.0-ONBOARDING-EMPTY-HANDOFF-SEMANTIC hides any offer row whose own tenant identity differs from the authenticated scope, even if the page envelope is otherwise accepted.
 *   v1.0.0-HR11-SOURCE-VERIFIED-PREPARATION — Loads source offer pages on
 *   demand, selects preparable offers, verifies idempotent preparation and
 *   operational tasks by exact EOS readback, and displays blocked admission.
 * COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2; WCAG 2.2.
 * SECURITY / PRIVACY POSTURE: No applicant PII, offer compensation or identity
 *                             documents appear in this surface or local storage.
 * TENANT BOUNDARY: Requests require authenticated exact tenant/scope; stale
 *                  network responses cannot populate a superseded session.
 * AUTHORITY BOUNDARY: Presentation only; EOS checks offer status, IAM, task
 *                     revision and admission prohibition.
 * FINANCIAL AUTHORITY BOUNDARY: No payroll or settlement authorization.
 */
import React, {useEffect,useRef,useState} from 'react';
import * as hrService from '../../services/hrService';

const TASKS = Object.freeze([
  ['WORKPLACE_READINESS','Workplace readiness'],
  ['EQUIPMENT_READINESS','Equipment readiness'],
  ['ORIENTATION_SCHEDULED','Orientation scheduled'],
]);
const GATES = Object.freeze([
  ['CANDIDATE_IDENTITY_PROOF','Independent identity proof'],
  ['SIGNED_OFFER_ACCEPTANCE','Signed offer acceptance'],
  ['EMPLOYEE_ADMISSION_AUTHORITY','Employee admission authority'],
]);
const isEligible = (offer,tenantId) => offer && offer.tenant_id===tenantId && ['APPROVED','SENT'].includes(offer.status)
  && typeof offer.offer_id === 'string' && Number.isSafeInteger(offer.revision);
const statusCode = error => error?.response?.status ?? error?.status ?? 0;
const code = error => {
  const value = error?.response?.data?.detail || error?.code;
  return typeof value === 'string' && /^[A-Z0-9_.-]{1,90}$/.test(value)
    ? value : 'SOURCE_UNAVAILABLE';
};
const empty = () => ({status:'IDLE',detail:'',offer:null,plan:null});

export default function HrOnboardingPreparationWorkspace({tenantId,scopeKey,onOpenHiring,onOpenOffers}) {
  const [offers,setOffers] = useState({status:'PENDING',items:[],total:null,offset:0,hasMore:false});
  const [selected,setSelected] = useState(empty);
  const [task,setTask] = useState('');
  const [reason,setReason] = useState('');
  const [saving,setSaving] = useState(false);
  const scope = useRef(scopeKey);
  const operation = useRef(null);
  const keys = useRef(new Map());
  scope.current = scopeKey;

  const loadOffers = async offset => {
    const expected = scopeKey;
    if (!expected || !tenantId) return;
    setOffers({status:'PENDING',items:[],total:null,offset,hasMore:false});
    try {
      const page = await hrService.getHiringOffers(tenantId,{limit:50,offset});
      if (scope.current !== expected) return;
      if (!page || !Array.isArray(page.items) || !Number.isSafeInteger(page.total)
        || !Number.isSafeInteger(page.offset) || !Number.isSafeInteger(page.limit)
        || typeof page.hasMore !== 'boolean') throw new Error('HR_ONBOARDING_OFFERS_INVALID');
      setOffers({status:'VERIFIED',items:page.items,total:page.total,offset:page.offset,hasMore:page.hasMore});
    } catch(error) {
      if(scope.current !== expected) return;
      setOffers({status:statusCode(error)===403?'DENIED':statusCode(error)===401?'AUTH_REQUIRED':'UNAVAILABLE',
        items:[],total:null,offset,hasMore:false});
    }
  };

  useEffect(()=>{
    operation.current = null;
    keys.current.clear();
    setSelected(empty());
    setTask('');
    setReason('');
    if (!tenantId || !scopeKey) {
      setOffers({status:'AUTH_REQUIRED',items:[],total:null,offset:0,hasMore:false});
      return;
    }
    void loadOffers(0);
    // An authenticated scope change invalidates every prior response.
    return ()=>{operation.current=null;};
    // eslint-disable-next-line react-hooks/exhaustive-deps
  },[tenantId,scopeKey]);

  const chooseOffer = async offer => {
    if (!scopeKey || !tenantId || offers.status!=='VERIFIED' || !isEligible(offer,tenantId) || saving) return;
    const expected = scopeKey;
    const marker = Symbol('onboarding-read');
    operation.current=marker;
    setSelected({status:'PENDING',offer,plan:null,detail:'Loading source preparation state…'});
    setTask('');
    setReason('');
    try {
      const plan = await hrService.getHiringOnboardingPreparation(offer.offer_id,tenantId);
      if(scope.current!==expected || operation.current!==marker) return;
      setSelected({status:'VERIFIED',offer,plan,detail:'Verified preparation record from Python EOS.'});
    } catch(error) {
      if(scope.current!==expected || operation.current!==marker) return;
      const status=statusCode(error);
      setSelected({
        status:status===404?'NOT_CREATED':status===403?'DENIED':status===401?'AUTH_REQUIRED':'UNAVAILABLE',
        offer,plan:null,
        detail:status===404?'No preparation plan exists for this offer.':'EOS could not verify this preparation record ('+code(error)+').',
      });
    }
  };

  const confirmReadback = async (receipt,offer,expected,marker) => {
    const source = await hrService.getHiringOnboardingPreparation(offer.offer_id,tenantId);
    if(scope.current!==expected || operation.current!==marker) return null;
    if (!receipt || !source || receipt.plan_id!==source.plan_id
      || receipt.fingerprint!==source.fingerprint
      || receipt.revision!==source.revision
      || source.tenant_id!==tenantId || source.offer_id!==offer.offer_id
      || source.status!=='PREPARATION_ONLY' || source.admission_ready!==false) {
      throw new Error('HR_ONBOARDING_READBACK_MISMATCH');
    }
    return source;
  };

  const startPlan = async () => {
    const offer=selected.offer;
    if (!offer || selected.status!=='NOT_CREATED' || !isEligible(offer,tenantId) || saving) return;
    const expected=scopeKey,marker=Symbol('onboarding-create');
    operation.current=marker;
    const intent=expected+':prepare:'+offer.offer_id+':'+offer.revision;
    let key=keys.current.get(intent);
    if (!key) {
      key=globalThis.crypto?.randomUUID?.();
      if(!key){setSelected(previous=>({...previous,status:'UNAVAILABLE',detail:'Secure idempotency is unavailable. No request was sent.'}));return;}
      keys.current.set(intent,key);
    }
    setSaving(true);
    setSelected(previous=>({...previous,status:'PENDING',detail:'Authorizing and recording preparation…'}));
    try {
      const receipt=await hrService.createHiringOnboardingPreparation(offer.offer_id,offer.revision,tenantId,key);
      if(scope.current!==expected || operation.current!==marker)return;
      const source=await confirmReadback(receipt,offer,expected,marker);
      if(!source)return;
      keys.current.delete(intent);
      setSelected({status:'VERIFIED',offer,plan:source,detail:'Preparation plan persisted and verified. Employment admission remains blocked.'});
    }catch(error){
      if(scope.current!==expected || operation.current!==marker)return;
      setSelected({status:statusCode(error)===403?'DENIED':'UNAVAILABLE',offer,plan:null,
        detail:'A source-verified preparation result is unavailable ('+code(error)+'). Retry with the same command key after checking EOS.'});
    }finally{setSaving(false);}
  };

  const completeTask = async event => {
    event.preventDefault();
    const offer=selected.offer,plan=selected.plan;
    if(selected.status!=='VERIFIED' || !offer || !plan || !task || !reason.trim()
      || plan.tasks?.[task]!=='PENDING' || saving)return;
    const expected=scopeKey,marker=Symbol('onboarding-task');
    operation.current=marker;
    const intent=expected+':task:'+offer.offer_id+':'+plan.revision+':'+task+':'+reason.trim();
    let key=keys.current.get(intent);
    if(!key){
      key=globalThis.crypto?.randomUUID?.();
      if(!key){setSelected(previous=>({...previous,detail:'Secure idempotency is unavailable. No request was sent.'}));return;}
      keys.current.set(intent,key);
    }
    setSaving(true);
    setSelected(previous=>({...previous,detail:'Recording operational attestation through EOS…'}));
    try {
      const receipt=await hrService.confirmHiringOnboardingTask(
        offer.offer_id,task,plan.revision,reason.trim(),tenantId,key,
      );
      if(scope.current!==expected || operation.current!==marker)return;
      const source=await confirmReadback(receipt,offer,expected,marker);
      if(!source)return;
      keys.current.delete(intent);
      setSelected({status:'VERIFIED',offer,plan:source,detail:'Operational task persisted and verified. No admission has occurred.'});
      setTask('');
      setReason('');
    }catch(error){
      if(scope.current!==expected || operation.current!==marker)return;
      setSelected(previous=>({...previous,detail:'Task result not verified ('+code(error)+'). No success is claimed; retry the exact command.'}));
    }finally{setSaving(false);}
  };

  const available=offers.items.filter(offer=>isEligible(offer,tenantId));
  return <section aria-label="Onboarding preparation" className="rounded-xl border border-slate-200 bg-white p-4 sm:p-5">
    <header className="mb-4 flex flex-wrap items-start justify-between gap-3 border-b border-slate-200 pb-4">
      <div>
        <h2 className="text-lg font-bold text-slate-900">Onboarding preparation</h2>
        <p className="mt-1 text-sm text-slate-700">Work from approved offers. Prepare operations without creating an employee, granting access or claiming offer acceptance.</p>
      </div>
      <button type="button" disabled={!tenantId||saving} onClick={()=>void loadOffers(offers.offset)}
        className="rounded-lg border border-slate-300 px-3 py-2 text-sm font-semibold text-blue-900 disabled:opacity-50">Refresh offers</button>
    </header>
    {offers.status==='PENDING' && <p role="status" className="text-sm text-slate-700">Checking authorized offers…</p>}
    {offers.status==='AUTH_REQUIRED' && <p role="alert" className="text-sm text-slate-800">Authentication required to read onboarding offers.</p>}
    {offers.status==='DENIED' && <p role="alert" className="text-sm font-semibold text-red-800">Your current capacity cannot access onboarding offers.</p>}
    {offers.status==='UNAVAILABLE' && <p role="status" className="text-sm font-semibold text-red-800">The authorized offer source is unavailable; no empty result is assumed.</p>}
    {offers.status==='VERIFIED' && <>
      <p className="mb-3 text-xs font-medium text-slate-600">Verified offer page · {offers.total} total offers · {offers.items.length} records on this page</p>
      {available.length===0 && <div aria-label="Onboarding next authorized work" className="py-3">
        <p role="status" data-wilsy-status-family="attention"
          className="text-sm font-semibold" style={{color:'var(--wilsy-status-attention-text, #92400e)',WebkitTextFillColor:'var(--wilsy-status-attention-text, #92400e)'}}>
          No approved or sent offers are available for onboarding preparation on this verified page.
        </p>
        <p className="mt-1 text-sm text-slate-800">
          Complete the recorded interview, independently authorized candidate selection and reference checks before preparing an offer. An interview pass is not an employment admission or an IAM grant.
        </p>
        <div className="mt-3 flex flex-wrap gap-2">
          {typeof onOpenHiring==='function'&&<button type="button" onClick={onOpenHiring}
            className="min-h-10 rounded-lg border border-blue-700 bg-blue-800 px-3 text-sm font-semibold text-white">
            Continue candidate interviews
          </button>}
          {typeof onOpenOffers==='function'&&<button type="button" onClick={onOpenOffers}
            className="min-h-10 rounded-lg border border-blue-700 bg-white px-3 text-sm font-semibold text-blue-900">
            Open governed offers
          </button>}
        </div>
      </div>}
      <div className="grid gap-2">{available.map(offer=><div key={offer.offer_id} className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-slate-200 p-3">
        <div><strong className="block text-sm text-slate-900">{offer.offer_id}</strong>
          <p className="mt-1 text-xs text-slate-600">Candidate {offer.candidate_id} · {offer.status} · Revision {offer.revision}</p></div>
        <button type="button" disabled={saving} onClick={()=>void chooseOffer(offer)}
          className="rounded-lg border border-blue-300 px-3 py-2 text-sm font-semibold text-blue-900 disabled:opacity-50">Open preparation</button>
      </div>)}</div>
      <div className="mt-3 flex items-center gap-3">
        <button type="button" disabled={offers.offset===0||saving} onClick={()=>void loadOffers(Math.max(0,offers.offset-50))}
          className="rounded-md border border-slate-300 px-3 py-2 text-xs font-semibold text-blue-900 disabled:opacity-50">Previous offers</button>
        <button type="button" disabled={!offers.hasMore||saving} onClick={()=>void loadOffers(offers.offset+50)}
          className="rounded-md border border-slate-300 px-3 py-2 text-xs font-semibold text-blue-900 disabled:opacity-50">Next offers</button>
      </div>
    </>}
    {selected.offer && <div className="mt-5 border-t border-slate-200 pt-4">
      <h3 className="text-base font-bold text-slate-900">Offer {selected.offer.offer_id}</h3>
      {selected.detail && <p role={selected.status==='DENIED'?'alert':'status'} className="mt-2 text-sm text-slate-700">{selected.detail}</p>}
      {selected.status==='NOT_CREATED' && <button type="button" disabled={saving} onClick={()=>void startPlan()}
        className="mt-3 rounded-lg bg-blue-800 px-4 py-2 text-sm font-semibold text-white disabled:opacity-50">Start preparation</button>}
      {selected.status==='VERIFIED' && selected.plan && <>
        <p className="mt-2 text-sm font-semibold text-slate-800">Preparation only · Plan revision {selected.plan.revision}</p>
        <div className="mt-3 grid gap-2">
          {TASKS.map(([key,label])=><div key={key} className="flex items-center justify-between gap-3 rounded-md border border-slate-200 px-3 py-2 text-sm">
            <span className="text-slate-900">{label}</span><span className="font-semibold text-slate-700">{selected.plan.tasks[key]==='CONFIRMED'?'Staff attested':'Pending'}</span>
          </div>)}
        </div>
        {TASKS.some(([key])=>selected.plan.tasks[key]==='PENDING') && <form onSubmit={completeTask} className="mt-4 grid gap-3">
          <label className="grid gap-1 text-sm font-semibold text-slate-900">Preparation task
            <select required value={task} onChange={event=>setTask(event.target.value)}
              className="rounded-md border border-slate-400 bg-white p-2 text-slate-900">
              <option value="">Choose one operational task</option>
              {TASKS.filter(([key])=>selected.plan.tasks[key]==='PENDING').map(([key,label])=><option key={key} value={key}>{label}</option>)}
            </select>
          </label>
          <label className="grid gap-1 text-sm font-semibold text-slate-900">Operator attestation reason
            <textarea required maxLength={1000} value={reason} onChange={event=>setReason(event.target.value)}
              className="min-h-20 rounded-md border border-slate-400 bg-white p-2 text-slate-900" placeholder="Describe the operational work actually completed"/>
          </label>
          <button type="submit" disabled={saving||!task||!reason.trim()} className="justify-self-start rounded-lg bg-blue-800 px-4 py-2 text-sm font-semibold text-white disabled:opacity-50">Confirm preparation task</button>
        </form>}
        <h4 className="mt-5 text-sm font-bold text-slate-900">Admission gates — not authorized</h4>
        <div className="mt-2 grid gap-2">{GATES.map(([key,label])=><p key={key} className="flex justify-between rounded-md border border-slate-200 px-3 py-2 text-sm text-slate-800">
          <span>{label}</span><strong data-wilsy-status-family="danger"
            style={{color:'var(--wilsy-status-danger-text, #991b1b)',WebkitTextFillColor:'var(--wilsy-status-danger-text, #991b1b)'}}>
            {selected.plan.admission_gates[key]==='BLOCKED'?'Blocked — independent verification required':'Source state invalid'}
          </strong>
        </p>)}</div>
        <p className="mt-3 text-sm text-slate-700">Employee IAM is issued only after independent identity proof, accepted and executed agreement custody, authorized employee admission and least-privilege tenant role assignment. The WILSY OS Founder compensating review is not a default entitlement for paying tenants.</p>
      </>}
    </div>}
  </section>;
}

/*
 * ARTIFACT: client/src/components/hr/HrOnboardingPreparationWorkspace.jsx
 * VERSION: v1.2.0-ONBOARDING-EMPTY-HANDOFF-SEMANTIC
 * AUTHORITY BOUNDARY: Client display/transport only; EOS owns all HR authority.
 * TENANT POSTURE: Authenticated scope and stale-network checks; no fallback.
 * FAIL-CLOSED POSTURE: Source denial/uncertainty never renders fabricated success.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS only.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
