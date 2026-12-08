/**
 * TITLE: WILSY OS Unified Task Execution Readiness
 * VERSION: v1.2.0-ONE-SCREEN-WORK-FOCUS
 * AUTHORITY: WILSY OS Core Governance
 * EPITOME: One compact, source-neutral execution focus and expandable verified details.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/workspaces/UnifiedTaskReadiness.jsx
 * COLLABORATION / OWNERSHIP: ProjectTasksPanel, MyWorkWorkspace, Python EOS source adapters.
 * CERTIFICATION / UPDATE DATE: 2026-12-07
 * CHANGELOG: v1.2.0-ONE-SCREEN-WORK-FOCUS removes duplicate next-action explanations, uses a compact layout and hides source caveats within the existing facts disclosure; action/evidence controls and EOS authority are unchanged.
 * HISTORICAL CHANGELOG: v1.1.0-EXECUTION-FIRST-COMPACT-READINESS promotes caller-admitted next work action above repeated record metadata; collapses read-only facts and keeps the original evidence actions visible. No task mutation or authority inferred.
 * HISTORICAL CHANGELOG: v1.0.0-SOURCE-NEUTRAL-EXECUTION-READINESS extracted source-neutral readiness presentation.
 * COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: No IO, state mutation, fabricated facts or dynamic authority.
 * TENANT BOUNDARY: Caller must independently verify source and authenticated scope.
 * AUTHORITY BOUNDARY: A displayed next action is never a permission grant.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import React from 'react';

export default function UnifiedTaskReadiness({
  revision = null, description, facts = [], actions = null, nextAction = null,
  footnote = 'Task lifecycle does not certify supporting evidence, approvals or completion. Review the independently authorized source before changing state.',
}) {
  return <section className="mt-3 rounded-xl border border-blue-200 bg-blue-50 p-3"
    aria-label="Source-verified task execution readiness">
    <header className="flex flex-wrap items-center justify-between gap-2">
      <div>
        <h3 className="text-sm font-bold text-blue-950">Continue this work</h3>
        {!nextAction && <p className="mt-1 text-xs text-blue-900">{description
          || 'Choose the next source-authorized action. Evidence and approvals remain independently governed.'}</p>}
      </div>
      {revision !== null && <span className="rounded-md border border-blue-200 bg-white px-2 py-1 text-xs font-semibold text-blue-950">
        EOS revision {revision}
      </span>}
    </header>
    {nextAction && <div role="region" className="mt-2 rounded-lg border border-blue-200 bg-white p-2 sm:p-3"
      aria-label="Next authorized work action">{nextAction}</div>}
    {actions && <div className="mt-2 flex flex-wrap gap-2" aria-label="Task execution evidence actions">{actions}</div>}
    {(facts.length > 0 || footnote) && <details className="mt-2 rounded-lg border border-blue-200 bg-white px-3 py-2">
      <summary className="cursor-pointer text-sm font-bold text-blue-950 focus-visible:outline focus-visible:outline-2 focus-visible:outline-blue-700">
        Source facts and dependencies ({facts.length})
      </summary>
      {facts.length > 0 && <dl className="mt-3 grid gap-3 sm:grid-cols-2">
        {facts.map(fact => <div key={fact.label} className="border-t border-slate-200 pt-2">
          <dt className="text-xs font-semibold text-slate-600">{fact.label}</dt>
          <dd className="mt-1 break-words text-sm font-semibold text-slate-950">
            {fact.value == null ? 'Not verified by this source' : fact.value}
          </dd>
        </div>)}
      </dl>}
      {footnote && <p className="mt-3 border-t border-blue-100 pt-2 text-xs leading-relaxed text-blue-950">{footnote}</p>}
    </details>}
  </section>;
}

/*
 * ARTIFACT: UnifiedTaskReadiness.jsx
 * VERSION: v1.2.0-ONE-SCREEN-WORK-FOCUS
 * AUTHORITY BOUNDARY: Presentation only; EOS checks each work command.
 * TENANT POSTURE: Caller verifies exact tenant, principal and source identity.
 * FAIL-CLOSED POSTURE: Unknown facts never become verified.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
