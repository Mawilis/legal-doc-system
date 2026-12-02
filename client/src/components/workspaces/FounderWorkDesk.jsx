/**
 * TITLE: WILSY Founder Execution Desk
 * VERSION: v1.0.1-HR21-FOUNDER-EXECUTION-INTEGRITY
 * AUTHORITY: Wilsy OS Core Governance
 * EPITOME: A source-verified, task-first Founder cockpit that presents
 *   actionable decisions, risk and business work before the full register.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/workspaces/FounderWorkDesk.jsx
 * COLLABORATION / OWNERSHIP: Unified My Work projection is EOS-owned;
 *   all task commands remain with source workspaces.
 * CERTIFICATION / UPDATE DATE: 2026-12-02
 * CHANGELOG: v1.0.1-HR21-FOUNDER-EXECUTION-INTEGRITY completes sovereign privacy, tenant and financial metadata while retaining verified source-only action routing.
 * HISTORICAL CHANGELOG: v1.0.0-HR21-FOUNDER-EXECUTION-DESK creates source-backed executive
 *   decision/risk/work sections with an optional complete task register.
 * COMPLIANCE: POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: No client-side decision, credentials, external token or private applicant data.
 * TENANT BOUNDARY: Parent must verify exact WILSY Owner session; this component only displays admitted tasks.
 * AUTHORITY BOUNDARY: Every action returns to the original source-authorized workflow.
 * FINANCIAL AUTHORITY BOUNDARY: No spending or financial commitment is executed.
 */
import React from 'react';
import { ArrowUpRight, ShieldCheck } from 'lucide-react';

const safeLabel = (source) => ({
  HR:'People & Hiring', CRM:'Customer & Growth', PROJECTS:'Projects & Delivery',
  OPERATIONS:'Operations', LEGAL:'Legal', INTELLIGENCE:'Intelligence',
}[source] || source || 'Authorized source');

const isFounderDecision = (item) => item?.source === 'HR'
  && item?.kind === 'HR_FOUNDER_INTERVIEW_PLAN_DECISION'
  && item.status === 'OPEN';

export function selectFounderWork(items) {
  const safe=Array.isArray(items)?items:[];
  const decisions=safe.filter(isFounderDecision);
  const risks=safe.filter(item=>item?.is_overdue || item?.priority==='CRITICAL');
  const delivery=safe.filter(item=>item?.source==='PROJECTS' || item?.source==='OPERATIONS');
  return {decisions,risks,delivery,
    overdue:safe.filter(item=>item?.is_overdue).length,
    critical:safe.filter(item=>item?.priority==='CRITICAL').length,
    total:safe.length};
}

const itemButton = (item,onOpen,mode) => (
  <button type="button" key={item.source_key}
    onClick={()=>onOpen(item)}
    className="flex w-full min-w-0 items-center justify-between gap-3 rounded-lg border border-slate-200 bg-white px-3 py-3 text-left hover:border-blue-500 hover:bg-blue-50 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-1 focus-visible:outline-blue-700">
    <span className="min-w-0">
      <span className="block truncate text-sm font-bold text-slate-900">{item.title}</span>
      <span className="mt-1 block text-xs font-medium text-slate-600">
        {safeLabel(item.source)} · {mode==='decisions'?'Recorded Founder decision required':
          item.is_overdue?'Past source deadline':item.priority==='CRITICAL'?'Critical priority':'Open source work'}
      </span>
    </span>
    <span className="inline-flex shrink-0 items-center gap-1 text-xs font-bold text-blue-900">
      {mode==='decisions'?'Review':'Open'} <ArrowUpRight size={14}/>
    </span>
  </button>
);

export default function FounderWorkDesk({items,onOpen,onViewRegister,registerOpen,verifiedAt}) {
  const view=selectFounderWork(items);
  return <section aria-label="Founder execution desk"
    className="mt-4 space-y-3 rounded-xl border border-slate-200 bg-white p-3 text-slate-900 sm:p-4"
    data-workspace-mode="FOUNDER_EXECUTION">
    <div className="flex flex-wrap items-start justify-between gap-3">
      <div>
        <div className="flex items-center gap-2 text-xs font-semibold text-blue-900">
          <ShieldCheck size={16}/> WILSY · Source-verified Founder work
        </div>
        <h2 className="mt-1 text-lg font-bold text-slate-950">Founder execution desk</h2>
        <p className="text-sm text-slate-600">
          Decide, unblock and lead from the work EOS has admitted for your current identity.
        </p>
      </div>
      <button type="button" aria-expanded={registerOpen}
        onClick={onViewRegister}
        className="min-h-10 rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-bold text-blue-900 hover:bg-slate-50 focus-visible:outline focus-visible:outline-2 focus-visible:outline-blue-700">
        {registerOpen?'Hide full work register':`View all ${view.total} work items`}
      </button>
    </div>
    <div aria-label="Founder work indicators" className="grid grid-cols-2 gap-2 sm:grid-cols-4">
      {[
        ['Founder decisions',view.decisions.length],
        ['Overdue work',view.overdue],
        ['Critical priority',view.critical],
        ['Total authorized work',view.total],
      ].map(([label,value])=><div key={label}
        className="rounded-lg border border-slate-200 bg-slate-50 px-3 py-2">
        <div className="text-xs font-semibold text-slate-600">{label}</div>
        <div className="mt-1 text-xl font-bold tabular-nums text-slate-950">{value}</div>
      </div>)}
    </div>
    <div className="grid gap-3 lg:grid-cols-[minmax(0,1.1fr)_minmax(0,1fr)]">
      <section aria-label="Founder decisions requiring action" className="rounded-lg border border-blue-200 bg-blue-50/50 p-3">
        <div className="mb-2 flex items-center justify-between gap-2">
          <h3 className="text-sm font-bold text-slate-950">Decisions requiring your authority</h3>
          <span className="rounded-full bg-blue-100 px-2 py-0.5 text-xs font-bold text-blue-900">{view.decisions.length}</span>
        </div>
        {view.decisions.length
          ? <div className="space-y-2">{view.decisions.slice(0,5).map(item=>itemButton(item,onOpen,'decisions'))}</div>
          : <p className="text-sm text-slate-700">No Founder interview decisions in this verified work projection. Other approval services remain independently authorized.</p>}
      </section>
      <section aria-label="Work risks requiring attention" className="rounded-lg border border-slate-200 p-3">
        <div className="mb-2 flex items-center justify-between gap-2">
          <h3 className="text-sm font-bold text-slate-950">Deadlines and urgent exceptions</h3>
          <span className="text-xs font-semibold text-slate-600">{view.risks.length} flagged</span>
        </div>
        {view.risks.length
          ? <div className="space-y-2">{view.risks.slice(0,3).map(item=>itemButton(item,onOpen,'risks'))}</div>
          : <p className="text-sm text-slate-700">No overdue or critical items in the admitted sources.</p>}
      </section>
    </div>
    <section aria-label="Founder delivery priorities" className="rounded-lg border border-slate-200 p-3">
      <div className="mb-2 flex flex-wrap items-center justify-between gap-2">
        <h3 className="text-sm font-bold text-slate-950">Projects and operating priorities</h3>
        <span className="text-xs font-medium text-slate-600">Source-backed assignments only</span>
      </div>
      {view.delivery.length
        ? <div className="grid gap-2 md:grid-cols-2">{view.delivery.slice(0,4).map(item=>itemButton(item,onOpen,'delivery'))}</div>
        : <p className="text-sm text-slate-700">No admitted Projects or Operations tasks for this principal.</p>}
    </section>
    <p className="text-xs font-medium text-slate-600">
      Verified {verifiedAt}. This desk summarizes only authorized My Work sources; it is not a complete financial, corporate or HR register.
    </p>
  </section>;
}

/*
 * ARTIFACT: FounderWorkDesk.jsx
 * VERSION: v1.0.1-HR21-FOUNDER-EXECUTION-INTEGRITY
 * AUTHORITY BOUNDARY: No command, Owner role grant or inferred business decision.
 * TENANT POSTURE: Parent enforces exact WILSY authenticated Owner capacity.
 * FAIL-CLOSED POSTURE: Empty/denied sources do not manufacture actions.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
