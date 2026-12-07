/**
 * TITLE: WILSY OS Milestone Acceptance Work
 * VERSION: v1.4.0-EXPLICIT-SOURCE-FAILURE-READBACK
 * AUTHORITY: Exact-project task registry and current tenant IAM.
 * EPITOME: Real child tasks as a source-owned delivery checklist, never local checkmarks.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/workspaces/ProjectMilestoneAcceptanceWork.jsx
 * COLLABORATION / OWNERSHIP: ProjectTasksPanel, Projects router and project_task_registry.
 * CERTIFICATION / UPDATE DATE: 2026-12-07
 * CHANGELOG: v1.4.0-EXPLICIT-SOURCE-FAILURE-READBACK distinguishes missing EOS routes, IAM denial, stale milestone revision, source scope mismatch and transport failure while keeping all unverified acceptance data fail-closed and private.
 * HISTORICAL CHANGELOG: v1.3.0-CANONICAL-EVIDENCE-AND-ACTIVITY-HANDOFF provides canonical per-child evidence and activity navigation without manufacturing acceptance status.
 * HISTORICAL CHANGELOG: v1.2.0-STRICT-SOURCE-CONSISTENCY denies contradictory source status counts and page coverage.
 * HISTORICAL CHANGELOG: v1.1.0-CURRENT-PARTICIPANT-SCOPE keeps participant reads within the independently authorized project scope.
 * HISTORICAL CHANGELOG: v1.0.0-EOS-CHILD-TASK-READBACK adds bounded source paging and fail-closed source validation.
 * COMPLIANCE: POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: No local acceptance state or stored credentials.
 * TENANT BOUNDARY: Exact supplied tenant, principal, project and milestone on every read.
 * AUTHORITY BOUNDARY: EOS alone authorizes child creation and transitions; Done is not acceptance certification.
 * FINANCIAL AUTHORITY BOUNDARY: No payment, allocation, or delegated financial execution.
 */
import React, {useEffect, useState} from 'react';
import api from '../../services/api.js';

const schema = 'WILSY-PROJECT-MILESTONE-ACCEPTANCE/V1';
const taskIdPattern = /^ptk-[a-f0-9]{48}$/;
const states = new Set(['TODO', 'IN_PROGRESS', 'BLOCKED', 'DONE', 'CANCELLED']);
const pageSize = 25;

export function validMilestoneAcceptance(payload, {tenantId, principalId, projectId, milestoneId, revision, offset}) {
  if (!payload || payload.schema !== schema || payload.tenant_id !== tenantId
    || payload.principal_id !== principalId || payload.project_id !== projectId
    || payload.milestone_id !== milestoneId || payload.milestone_revision !== revision
    || payload.limit !== pageSize || payload.offset !== offset
    || typeof payload.has_more !== 'boolean' || !Array.isArray(payload.items)
    || payload.items.length > pageSize
    || payload.next_offset !== (payload.has_more ? offset + payload.items.length : null)) return false;
  const c = payload.status_counts;
  if (!c || Object.keys(c).sort().join(',') !== 'blocked,cancelled,done,in_progress,todo') return false;
  const values = Object.values(c);
  if (values.some(v => !Number.isSafeInteger(v) || v < 0)) return false;
  const total = values.reduce((sum, value) => sum + value, 0);
  if (total < offset + payload.items.length || payload.has_more !== (total > offset + payload.items.length)) return false;
  const ids = new Set();
  const shownCounts = {todo:0,in_progress:0,blocked:0,done:0,cancelled:0};
  const statusField = {TODO:'todo',IN_PROGRESS:'in_progress',BLOCKED:'blocked',DONE:'done',CANCELLED:'cancelled'};
  for (const task of payload.items) {
    if (!task || task.schema !== 'wilsy.project.task.v1'
      || task.tenant_id !== tenantId || task.project_id !== projectId
      || task.parent_task_id !== milestoneId || task.kind !== 'TASK'
      || !taskIdPattern.test(task.task_id || '') || !states.has(task.status)
      || !Number.isSafeInteger(task.revision) || task.revision < 1 || ids.has(task.task_id)) return false;
    ids.add(task.task_id);
    shownCounts[statusField[task.status]] += 1;
  }
  if (Object.keys(shownCounts).some(key => shownCounts[key] > c[key])) return false;
  return true;
}

// Diagnose source failures without exposing tenant IDs, credentials or response bodies.
// No diagnostic category grants authority or substitutes for canonical readback.
export function acceptanceSourceIssue(payload, expected) {
  if (!payload || typeof payload !== 'object' || payload.schema !== schema) return 'CONTRACT';
  if (payload.tenant_id !== expected.tenantId || payload.principal_id !== expected.principalId
      || payload.project_id !== expected.projectId || payload.milestone_id !== expected.milestoneId) return 'SCOPE';
  if (payload.milestone_revision !== expected.revision) return 'REVISION';
  return 'CONTRACT';
}

export function acceptanceTransportIssue(error) {
  const code = Number(error?.response?.status);
  if (code === 401) return 'AUTHENTICATION';
  if (code === 403) return 'AUTHORIZATION';
  if (code === 404 || code === 405) return 'ROUTE';
  if (code === 409) return 'CONFLICT';
  if (code >= 500) return 'SERVICE';
  return 'NETWORK';
}

const sourceMessage = {
  CONTRACT: 'EOS returned an unexpected acceptance-work response. No completion is inferred.',
  SCOPE: 'EOS acceptance response did not match this authorised identity or project. No data is shown.',
  REVISION: 'The milestone revision changed. Refresh project work and reopen this task.',
  AUTHENTICATION: 'Your authentication is no longer accepted by the EOS acceptance source. Sign in again.',
  AUTHORIZATION: 'EOS denied acceptance-work read permission in this capacity.',
  ROUTE: 'The acceptance-work route is missing from the running EOS server. Restart the updated Python API.',
  CONFLICT: 'EOS could not read acceptance work in the current milestone state. Refresh project work.',
  SERVICE: 'The acceptance-work service failed. Check the Python EOS server and MongoDB connectivity.',
  NETWORK: 'The acceptance-work request did not complete. Check the Vite API proxy and Python EOS server.',
};

const label = state => ({
  TODO: 'To do', IN_PROGRESS: 'In progress', BLOCKED: 'Blocked',
  DONE: 'Done · lifecycle only', CANCELLED: 'Cancelled · not accepted',
})[state] || 'Unverified';

export default function ProjectMilestoneAcceptanceWork({
  milestone, tenantId, principalId, projectId, headers, participantView = false, canCreate = false,
  onCreate, onOpen, canOpen = () => false, onEvidence = null, onActivity = null,
}) {
  const [offset, setOffset] = useState(0);
  const [attempt, refresh] = useState(0);
  const [result, setResult] = useState({state:'LOADING',page:null});
  const milestoneId = milestone.task_id;
  const revision = milestone.revision;
  useEffect(() => {
    const controller = new AbortController();
    setResult({state:'LOADING',page:null});
    const url = '/projects/' + encodeURIComponent(projectId)
      + (participantView ? '/my-project/tasks/' : '/tasks/') + encodeURIComponent(milestoneId)
      + '/acceptance-work?limit=' + pageSize + '&offset=' + offset;
    api.get(url, {headers, signal:controller.signal})
      .then(reply => {
        if (controller.signal.aborted) return;
        const page = reply?.data;
        const expected = {tenantId,principalId,projectId,milestoneId,revision,offset};
        setResult(validMilestoneAcceptance(page, expected)
          ? {state:'VERIFIED',page,issue:null}
          : {state:'UNVERIFIED',page:null,issue:acceptanceSourceIssue(page, expected)});
      })
      .catch(error => {
        if (!controller.signal.aborted) {
          setResult({state:'UNAVAILABLE',page:null,issue:acceptanceTransportIssue(error)});
        }
      });
    return () => controller.abort();
  }, [tenantId, principalId, projectId, milestoneId, revision, headers, participantView, offset, attempt]);
  const page = result.page;
  const counts = page?.status_counts;
  const total = counts ? Object.values(counts).reduce((a,b)=>a+b,0) : 0;
  const outstanding = counts ? counts.todo + counts.in_progress + counts.blocked : 0;
  return <section className="mt-3 rounded-lg border border-slate-200 bg-white p-3"
    aria-label="EOS milestone acceptance tasks">
    <div className="flex flex-wrap items-center justify-between gap-2">
      <div>
        <h3 className="text-sm font-bold text-slate-950">Delivery checklist · EOS tasks</h3>
        {result.state === 'VERIFIED'
          ? <p className="mt-0.5 text-xs text-slate-700">
              {total} recorded · {outstanding} active · {counts.done} Done (lifecycle only)
              {counts.cancelled ? ' · ' + counts.cancelled + ' cancelled' : ''}
            </p>
          : <p role="status" className="mt-0.5 text-xs text-amber-900">
              {result.state === 'LOADING' ? 'Checking milestone source…'
                : 'Acceptance work source unverified. ' + (sourceMessage[result.issue] || sourceMessage.CONTRACT)}
            </p>}
      </div>
      <div className="flex flex-wrap gap-2">
        <button type="button" onClick={()=>refresh(value=>value+1)}
          className="min-h-10 rounded-lg border border-slate-300 px-3 text-xs font-semibold text-slate-900 hover:bg-slate-50">Refresh</button>
        {result.state === 'VERIFIED' && canCreate && milestone.status !== 'DONE'
          && milestone.status !== 'CANCELLED' && <button type="button" onClick={onCreate}
          className="min-h-10 rounded-lg border border-blue-700 bg-blue-800 px-3 text-xs font-semibold text-white hover:bg-blue-900">
          Add acceptance task</button>}
      </div>
    </div>
    {result.state === 'VERIFIED' && <>
      {total === 0
        ? <p className="mt-2 text-sm text-slate-700">
            No delivery criteria have been recorded under this milestone in EOS.
            Create source-owned acceptance tasks before claiming verified delivery.
          </p>
        : <ul className="mt-2 divide-y divide-slate-200">
            {page.items.map(task => <li key={task.task_id} className="flex flex-wrap items-center justify-between gap-2 py-2">
              <div className="min-w-0 flex-1">
                <p className="text-sm font-semibold text-slate-950">{task.title}</p>
                <p className="text-xs text-slate-700">{label(task.status)}
                  {task.due_date ? ' · Due ' + task.due_date : ''}
                </p>
              </div>
              <div className="flex flex-wrap gap-2">
                {onActivity && <button type="button" onClick={() => onActivity(task)}
                  className="min-h-10 rounded-lg border border-blue-700 bg-blue-800 px-3 text-xs font-semibold text-white hover:bg-blue-900">Record progress</button>}
                {onEvidence && <button type="button" onClick={() => onEvidence(task)}
                  className="min-h-10 rounded-lg border border-slate-300 px-3 text-xs font-semibold text-blue-900 hover:bg-blue-50">Inspect evidence</button>}
                {onOpen && canOpen(task) && <button type="button" onClick={() => onOpen(task)}
                  className="min-h-10 rounded-lg border border-slate-300 px-3 text-xs font-semibold text-blue-900 hover:bg-blue-50">Open work</button>}
              </div>
            </li>)}
          </ul>}
      {total > pageSize && <nav className="mt-2 flex items-center justify-between gap-2" aria-label="Acceptance task pages">
        <button type="button" disabled={offset===0} onClick={()=>setOffset(Math.max(0,offset-pageSize))}
          className="min-h-10 rounded-lg border border-slate-300 px-3 text-xs disabled:opacity-50">Previous</button>
        <span className="text-xs text-slate-700">{offset+1}–{offset+page.items.length} of {total} source tasks</span>
        <button type="button" disabled={!page.has_more} onClick={()=>setOffset(offset+page.items.length)}
          className="min-h-10 rounded-lg border border-slate-300 px-3 text-xs disabled:opacity-50">Next</button>
      </nav>}
      <p className="mt-2 text-xs text-slate-700">
        Completing a child task is an EOS lifecycle event, not independent acceptance of its evidence.
        Parent completion remains governed by source dependency and child gates.
      </p>
    </>}
  </section>;
}

/*
 * ARTIFACT: ProjectMilestoneAcceptanceWork.jsx
 * VERSION: v1.4.0-EXPLICIT-SOURCE-FAILURE-READBACK
 * AUTHORITY BOUNDARY: No local proof of acceptance; source-owned lifecycle only.
 * TENANT POSTURE: Exact authenticated scope.
 * FAIL-CLOSED POSTURE: Invalid or unavailable source never yields completed status.
 * FINANCIAL EXECUTION AUTHORITY: None.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
