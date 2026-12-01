/**
 * TITLE: WILSY OS HR18 Finance source-owned task decision workbench.
 * VERSION: v1.2.0-HR18-AUTHORITATIVE-DECISION-READBACK
 * AUTHORITY: WILSY OS Core Governance; read/decision IAM belongs to Python EOS.
 * EPITOME: Execute an exact current Finance budget/offer review and verify EOS
 *          pending-work disappearance before presenting success.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/workspaces/HrFinanceMyWorkDecision.jsx
 * COLLABORATION / OWNERSHIP: Unified My Work selects a source-attested task;
 *    Python EOS finance queue owns each current business task and decision.
 * CERTIFICATION / UPDATE DATE: 2026-12-01.
 * CHANGELOG: v1.2.0-HR18-AUTHORITATIVE-DECISION-READBACK verifies persisted decision source, tenant, actor, revision and reason digest before checking Finance and My Work queue disappearance.
 * HISTORICAL CHANGELOG: v1.1.0-HR18-UNFUNDED-OFFER-EXCEPTION-ACTION enables independently authorized Finance rejection of unfunded offers while keeping approval blocked until allocation verification.
 * HISTORICAL CHANGELOG: v1.0.1-HR18-STABLE-FINANCE-TASK-IDENTITY preserves draft reason and action state across task-panel rerenders by memoizing source identity/revision rather than object reference.
 * HISTORICAL CHANGELOG: v1.0.0-HR18-VERIFIED-FINANCE-ACTION introduces source-attested
 *    independent Finance approval/rejection and persistent queue readback.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
 * SECURITY / PRIVACY POSTURE: No candidate personal data, token or bank detail;
 *    no money-movement or settlement claim.
 * TENANT BOUNDARY: Queue tenant, task identity, revision and auth generation
 *    must match the selected EOS source task; no owner or client IAM fallback.
 * AUTHORITY BOUNDARY: Only server grants Finance review and decides validity.
 * FINANCIAL AUTHORITY BOUNDARY: Budget approval/offer encumbrance, no execution.
 */
import React, { useCallback, useEffect, useRef, useState } from 'react';
import api from '../../services/api.js';

const QUEUE_PATH = '/hr/hiring/finance/queue';
const OFFER_PREFIX = 'FINANCE:OFFER:';
const BUDGET_PREFIX = 'FINANCE:BUDGET:';

function verifyTaskPage(page, task, tenantId) {
  if (!page || page.source !== 'EOS_OFFER_FINANCE_AUTHORITY'
    || page.tenant_id !== tenantId || page.hasMore !== false
    || !Array.isArray(page.items) || !Number.isInteger(page.total)
    || page.total !== page.items.length) {
    throw new Error('HR18_FINANCE_QUEUE_SOURCE_INVALID');
  }
  const match = page.items.find(row => row?.work_item_id === task.work_item_id);
  if (match && (match.status !== 'PENDING_ACTION' || match.revision !== task.revision
      || match.kind !== task.kind || match.priority !== task.priority)) {
    throw new Error('HR18_FINANCE_TASK_REVISION_DIVERGED');
  }
  return match || null;
}

/**
 * Finance decisions remain source commands, never generic My Work completion.
 * A successful POST is not final success until the exact EOS queue reconciles.
 */
export default function HrFinanceMyWorkDecision({ task, tenantId, principalId, scopeKey, onVerified }) {
  const isBudget = task?.kind === 'HR_FINANCE_BUDGET_DECISION';
  const isOffer = task?.kind === 'HR_FINANCE_OFFER_REVIEW';
  const [current, setCurrent] = useState(null);
  const [state, setState] = useState('VERIFYING');
  const [reason, setReason] = useState('');
  const [error, setError] = useState('');
  const [decision, setDecision] = useState(null);
  const scopeRef = useRef(scopeKey);
  scopeRef.current = scopeKey;

  const taskIdentity = task?.work_item_id;
  const taskRevision = task?.revision;
  const taskKind = task?.kind;
  const taskPriority = task?.priority;
  const fetchTask = useCallback(async () => {
    const response = await api.get(QUEUE_PATH, {
      params: { limit: 100, offset: 0 },
      headers: { 'X-Tenant-ID': tenantId },
      forceNetworkRetry: true,
    });
    return verifyTaskPage(response?.data, {
      work_item_id: taskIdentity, revision: taskRevision,
      kind: taskKind, priority: taskPriority,
    }, tenantId);
  }, [tenantId, taskIdentity, taskRevision, taskKind, taskPriority]);

  useEffect(() => {
    let active = true;
    setState('VERIFYING');
    setCurrent(null);
    setError('');
    const requestedScope = scopeKey;
    fetchTask().then(record => {
      if (!active || scopeRef.current !== requestedScope) return;
      if (!record) {
        setState('STALE');
        setError('This Finance decision is no longer pending. Refresh the work queue.');
        return;
      }
      setCurrent(record);
      setState('READY');
    }).catch(err => {
      if (!active || scopeRef.current !== requestedScope) return;
      setState('ERROR');
      setError(err?.response?.status === 403
        ? 'Finance review is not authorized for this capacity.'
        : 'Current Finance source could not be verified. No command is available.');
    });
    return () => { active = false; };
  }, [fetchTask, scopeKey]);

  if (!isBudget && !isOffer) return null;

  const canDecide = state === 'READY' && current
    && typeof reason === 'string' && reason.trim().length >= 20;
  const canApprove = canDecide && (isBudget
    || (typeof current?.allocation_id === 'string' && current.allocation_id.length > 0));

  const perform = async approved => {
    if (!canDecide || (approved && !canApprove) || !tenantId || !principalId
      || scopeRef.current !== scopeKey) return;
    setState('SUBMITTING');
    setDecision(approved);
    setError('');
    const requestedScope = scopeKey;
    try {
      const live = await fetchTask();
      if (!live || live.revision !== current.revision) {
        throw new Error('HR18_FINANCE_TASK_STALE');
      }
      const endpoint = isBudget
        ? '/hr/hiring/finance/budgets/' + encodeURIComponent(live.allocation_id) + '/decision'
        : '/hr/hiring/finance/offers/' + encodeURIComponent(live.offer_id) + '/decision';
      const payload = isBudget
        ? { expected_revision: live.revision, approved, reason: reason.trim() }
        : { expected_offer_revision: live.revision,
            allocation_id: live.allocation_id || null,
            approved, reason: reason.trim() };
      const acknowledgement = await api.post(endpoint, payload, {
        headers: { 'X-Tenant-ID': tenantId },
      });
      if (scopeRef.current !== requestedScope) return;
      if (!acknowledgement?.data || !['APPROVED', 'REJECTED'].includes(
        isBudget ? acknowledgement.data.status : acknowledgement.data.finance_status
      )) {
        throw new Error('HR18_FINANCE_DECISION_ACKNOWLEDGEMENT_INVALID');
      }
      if ((isBudget ? acknowledgement.data.status : acknowledgement.data.finance_status)
          !== (approved ? 'APPROVED' : 'REJECTED')) {
        throw new Error('HR18_FINANCE_DECISION_MISMATCH');
      }
      const readbackEndpoint = isBudget
        ? '/hr/hiring/finance/budgets/' + encodeURIComponent(live.allocation_id)
        : '/hr/hiring/finance/offers/' + encodeURIComponent(live.offer_id) + '/decision';
      const readback = await api.get(readbackEndpoint, {
        headers: { 'X-Tenant-ID': tenantId },
        ...(isBudget ? {} : { params: { expected_offer_revision: live.revision } }),
        forceNetworkRetry: true,
      });
      const persisted = readback?.data;
      if (!persisted || persisted.tenant_id !== tenantId
        || (isBudget
          ? persisted.source !== 'EOS_OFFER_FINANCE_APPROVED_ALLOCATION'
            || persisted.allocation_id !== live.allocation_id
            || persisted.revision !== live.revision + 1
            || persisted.decision_by_principal_id !== principalId
          : persisted.source !== 'EOS_OFFER_FINANCE_INDEPENDENT_DECISION'
            || persisted.offer_id !== live.offer_id
            || persisted.offer_revision !== live.revision
            || persisted.approver_principal_id !== principalId)
        || persisted.status !== (approved ? 'APPROVED' : 'REJECTED')
        || !/^[a-f0-9]{128}$/.test(persisted.decision_reason_sha3_512 || '')) {
        throw new Error('HR18_FINANCE_PERSISTED_DECISION_READBACK_INVALID');
      }
      const remaining = await fetchTask();
      if (scopeRef.current !== requestedScope) return;
      if (remaining) {
        throw new Error('HR18_FINANCE_DECISION_READBACK_NOT_RECONCILED');
      }
      const verified = await onVerified?.();
      if (scopeRef.current !== requestedScope) return;
      if (verified !== true) {
        throw new Error('HR18_FINANCE_MY_WORK_READBACK_NOT_VERIFIED');
      }
      setState('VERIFIED');
    } catch (err) {
      if (scopeRef.current !== requestedScope) return;
      setState('ERROR');
      setError(err?.response?.status === 409
        ? 'EOS detected a conflicting revision, budget or approval. Refresh Finance source.'
        : err?.response?.status === 403
          ? 'EOS denied this Finance decision for the current capacity.'
          : 'Decision could not be verified across Finance and My Work. Refresh the source before proceeding.');
    } finally {
      if (scopeRef.current === requestedScope) setDecision(null);
    }
  };

  return (
    <section aria-label="Finance source decision" className="rounded-xl border border-[#b7c9df] bg-white p-4 text-[#102a43] shadow-sm">
      <h3 className="text-sm font-bold text-[#102a43]">Finance decision</h3>
      <p className="mt-1 text-xs text-[#41566f]">
        {isBudget ? 'Approve or reject the employer budget allocation.' : 'Verify compensation and funding before HR offer approval.'}
      </p>
      {state === 'VERIFYING' && <p role="status" className="mt-3 text-sm text-[#41566f]">Verifying current Finance source…</p>}
      {current && state !== 'STALE' && (
        <dl className="mt-3 grid grid-cols-[minmax(6rem,auto)_1fr] gap-2 text-xs text-[#1e3655]">
          <dt>Source</dt><dd className="break-all">{current.work_item_id}</dd>
          <dt>Revision</dt><dd>{current.revision}</dd>
          <dt>Deadline</dt><dd>{current.due_at}</dd>
          {isBudget && <><dt>Approved currency</dt><dd>{current.currency}</dd></>}
          {isOffer && <><dt>Allocation</dt><dd className="break-all">{current.allocation_id || 'No approved Finance allocation'}</dd></>}
        </dl>
      )}
      {isOffer && current && !current.allocation_id && (
        <p role="alert" className="mt-3 rounded-md border border-amber-300 bg-amber-50 p-2 text-xs font-semibold text-amber-950">
          A current approved budget allocation is required for approval. An independent Finance rejection remains available with a reason.
        </p>
      )}
      {state === 'READY' && (
        <>
          <label className="mt-4 grid gap-1 text-sm font-semibold text-[#173c70]">
            Decision reason
            <textarea aria-label="Finance decision reason" value={reason} maxLength={2000} minLength={20}
              onChange={event => setReason(event.target.value)} rows={3}
              className="w-full rounded-md border border-[#a8bad2] bg-white p-3 text-sm font-normal text-[#102a43] focus-visible:outline focus-visible:outline-2 focus-visible:outline-blue-800"
              placeholder="Record the specific budget, compensation and delegated-authority basis." />
          </label>
          <div className="mt-3 flex flex-wrap gap-2">
            <button type="button" disabled={!canApprove} onClick={() => void perform(true)}
              className="min-h-10 rounded-lg bg-[#166534] px-4 py-2 text-sm font-bold text-white disabled:opacity-50">Approve</button>
            <button type="button" disabled={!canDecide} onClick={() => void perform(false)}
              className="min-h-10 rounded-lg border border-rose-700 bg-white px-4 py-2 text-sm font-bold text-rose-900 disabled:opacity-50">Reject</button>
          </div>
        </>
      )}
      {state === 'SUBMITTING' && <p role="status" className="mt-3 text-sm text-blue-900">Recording {decision ? 'approval' : 'rejection'} and verifying EOS readback…</p>}
      {state === 'VERIFIED' && <p role="status" className="mt-3 text-sm font-bold text-green-800">Decision persisted and removed from the verified Finance queue.</p>}
      {error && <p role="alert" className="mt-3 rounded-lg border border-rose-300 bg-rose-50 p-3 text-sm font-semibold text-rose-900">{error}</p>}
    </section>
  );
}

/*
 * ARTIFACT: client/src/components/workspaces/HrFinanceMyWorkDecision.jsx
 * VERSION: v1.2.0-HR18-AUTHORITATIVE-DECISION-READBACK
 * AUTHORITY BOUNDARY: EOS checks IAM, delegation and source revision on every action.
 * TENANT POSTURE: Exact authenticated tenant and task readback; no owner fallback.
 * FAIL-CLOSED POSTURE: Missing allocation, stale source or unverifiable readback denies.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS only; no payment or settlement.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
