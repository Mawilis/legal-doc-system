/**
 * TITLE: WILSY OS CRM Governed Workforce Task Handoff
 * VERSION: v1.1.0-P0-UNCERTAIN-TRANSFER-RECOVERY
 * AUTHORITY: CRM EOS reassignment API and current workforce/IAM source only.
 * EPITOME: Compact selectable worker handoff from authenticated CRM work to
 *          source-authorized principal; confirm event and My Work readback.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/workspaces/CrmWorkReassignment.jsx
 * COLLABORATION / OWNERSHIP: MyWorkWorkspace, owner CRM router, EOS work registry.
 * CERTIFICATION / UPDATE DATE: 2026-12-03
 * CHANGELOG: v1.1.0-P0-UNCERTAIN-TRANSFER-RECOVERY permits retry after unverified source readback and reconciles prior persisted REASSIGN event without duplicate POST; no invented success.
 * HISTORICAL CHANGELOG: v1.0.0-P0-VERIFIED-WORKER-ASSIGNMENT-UI uses independently admitted
 *            workers from EOS, no free-form IDs, and exact source/audit/queue
 *            reconciliation before claiming a transferred task.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: No inferred employee names; no private role data.
 * TENANT BOUNDARY: Every request is tenant-scoped and superseded replies ignored.
 * AUTHORITY BOUNDARY: UI visibility is not a grant; EOS independently authorizes.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import React, { useEffect, useRef, useState } from 'react';
import api from '../../services/api.js';

const ROOT = '/crm/owner-workspace';
const SOURCE_SCHEMA = 'WILSY-CRM-ELIGIBLE-WORK-RECIPIENTS/V1';
const safeCode = (error) => {
  const value = error?.response?.data?.detail || error?.message || '';
  return typeof value === 'string' && /^[A-Z][A-Z0-9_]{2,90}$/.test(value)
    ? value : 'CRM_REASSIGN_SOURCE_UNAVAILABLE';
};
const validPrincipal = (value) => (
  typeof value === 'string' && value.length > 0 && value.length <= 160
  && value.trim() === value
);

/**
 * Reassignment workbench, not a source of permission or employment truth.
 * @param {{
 * record:object, tenantId:string, principalId:string, scopeKey:string,
 * onVerified:(updated:object)=>Promise<boolean>
 * }} props
 */
export default function CrmWorkReassignment({
  record, tenantId, principalId, scopeKey, onVerified,
}) {
  const [expanded, setExpanded] = useState(false);
  const [state, setState] = useState('IDLE');
  const [recipients, setRecipients] = useState([]);
  const [cursor, setCursor] = useState(null);
  const [recipientId, setRecipientId] = useState('');
  const [reason, setReason] = useState('');
  const [message, setMessage] = useState('');
  const commandRef = useRef(null);
  const requestRef = useRef(0);
  const commandPendingRef = useRef(false);
  const validSource = record?.tenant_id === tenantId
    && validPrincipal(principalId) && validPrincipal(record?.owner_principal_id)
    && validPrincipal(record?.work_item_id)
    && typeof record?.updated_at === 'string'
    && !Number.isNaN(Date.parse(record.updated_at))
    && ['OPEN', 'IN_PROGRESS', 'BLOCKED'].includes(record?.status);

  useEffect(() => {
    requestRef.current += 1;
    commandRef.current = null;
    commandPendingRef.current = false;
    setExpanded(false);
    setState('IDLE');
    setRecipients([]);
    setCursor(null);
    setRecipientId('');
    setReason('');
    setMessage('');
  }, [scopeKey, tenantId, principalId, record?.work_item_id]);

  const loadRecipients = async (next = null) => {
    if (!validSource) return;
    const generation = ++requestRef.current;
    setState('LOADING');
    setMessage('');
    try {
      const { data } = await api.get(ROOT + '/eligible-recipients', {
        headers: { 'X-Tenant-ID': tenantId },
        params: { limit: 50, ...(next ? { after: next } : {}) },
        forceNetworkRetry: true,
      });
      if (requestRef.current !== generation) return;
      if (data?.schema !== SOURCE_SCHEMA || data?.tenant_id !== tenantId
        || !Array.isArray(data.items) || data.items.length > 50
        || data.items.some(item => !validPrincipal(item?.principal_id)
          || item?.admission !== 'CURRENT')
        || (data.next_cursor !== null && !validPrincipal(data.next_cursor))) {
        throw new Error('CRM_RECIPIENT_SOURCE_OR_SCOPE_MISMATCH');
      }
      setRecipients(previous => {
        const known = new Set(next ? previous.map(item => item.principal_id) : []);
        const items = next ? [...previous] : [];
        for (const item of data.items) {
          if (!known.has(item.principal_id)) {
            items.push(item);
            known.add(item.principal_id);
          }
        }
        return items;
      });
      setCursor(data.next_cursor);
      setState('VERIFIED');
    } catch (error) {
      if (requestRef.current !== generation) return;
      setState(error?.response?.status === 403 ? 'DENIED' : 'UNAVAILABLE');
      setMessage(safeCode(error));
    }
  };

  const open = () => {
    if (expanded) {
      requestRef.current += 1;
      setExpanded(false);
      return;
    }
    setExpanded(true);
    void loadRecipients();
  };

  const verifyTransfer = async (original, recipient, note) => {
    const endpoint = ROOT + '/work-items/' + encodeURIComponent(original.work_item_id);
    const [source, history] = await Promise.all([
      api.get(endpoint, {
        headers: { 'X-Tenant-ID': tenantId }, forceNetworkRetry: true,
      }),
      api.get(endpoint + '/history', {
        headers: { 'X-Tenant-ID': tenantId }, forceNetworkRetry: true,
      }),
    ]);
    const updated = source?.data;
    const audit = history?.data;
    const events = Array.isArray(audit?.events) ? audit.events : [];
    const accepted = events.some(event =>
      event?.operation === 'REASSIGN'
      && event?.tenant_id === tenantId
      && event?.work_item_id === original.work_item_id
      && event?.actor_principal_id === principalId
      && event?.recipient_principal_id === recipient
      && event?.reason === note
      && event?.before?.owner_principal_id === original.owner_principal_id
      && event?.before?.updated_at === original.updated_at
      && event?.after?.owner_principal_id === recipient
      && event?.after?.updated_at === updated?.updated_at
    );
    if (!accepted || updated?.tenant_id !== tenantId
      || updated?.work_item_id !== original.work_item_id
      || updated?.owner_principal_id !== recipient
      || audit?.tenant_id !== tenantId
      || audit?.work_item_id !== original.work_item_id) {
      throw new Error('CRM_REASSIGN_AUDIT_READBACK_UNVERIFIED');
    }
    return updated;
  };

  const submit = async (event) => {
    event.preventDefault();
    if (commandPendingRef.current || !validSource || !['VERIFIED', 'UNVERIFIED'].includes(state)
      || !recipients.some(item => item.principal_id === recipientId)
      || recipientId === record.owner_principal_id
      || reason.trim().length < 3 || reason.trim().length > 1000) return;
    const original = record;
    const note = reason.trim();
    commandPendingRef.current = true;
    setState('SAVING');
    setMessage('');
    try {
      const endpoint = ROOT + '/work-items/' + encodeURIComponent(original.work_item_id);
      const fresh = (await api.get(endpoint, {
        headers: { 'X-Tenant-ID': tenantId }, forceNetworkRetry: true,
      }))?.data;
      if (fresh?.tenant_id === tenantId
        && fresh?.work_item_id === original.work_item_id
        && fresh?.owner_principal_id === recipientId) {
        const recovered = await verifyTransfer(original, recipientId, note);
        if (!await onVerified(recovered)) {
          throw new Error('CRM_REASSIGN_MY_WORK_READBACK_UNVERIFIED');
        }
        setState('COMPLETE');
        setMessage('Task reassigned and verified in EOS, audit history and My Work.');
        commandRef.current = null;
        return;
      }
      if (fresh?.tenant_id !== tenantId
        || fresh?.work_item_id !== original.work_item_id
        || fresh?.updated_at !== original.updated_at
        || fresh?.owner_principal_id !== original.owner_principal_id
        || fresh?.status !== original.status) {
        throw new Error('CRM_REASSIGN_SOURCE_STALE');
      }
      const signature = [tenantId, original.work_item_id,
        original.updated_at, recipientId, note].join('|');
      if (commandRef.current?.signature !== signature) {
        if (typeof globalThis.crypto?.randomUUID !== 'function') {
          throw new Error('CRM_REASSIGN_SECURE_COMMAND_KEY_UNAVAILABLE');
        }
        commandRef.current = { signature, key: globalThis.crypto.randomUUID() };
      }
      const receipt = (await api.post(endpoint + '/reassign', {
        recipient_principal_id: recipientId,
        expected_updated_at: original.updated_at,
        reason: note,
      }, {
        headers: {
          'X-Tenant-ID': tenantId,
          'Idempotency-Key': commandRef.current.key,
        },
      }))?.data;
      if (receipt?.tenant_id !== tenantId
        || receipt?.work_item_id !== original.work_item_id
        || receipt?.owner_principal_id !== recipientId) {
        throw new Error('CRM_REASSIGN_RECEIPT_INVALID');
      }
      const verified = await verifyTransfer(original, recipientId, note);
      const reconciled = await onVerified(verified);
      if (!reconciled) throw new Error('CRM_REASSIGN_MY_WORK_READBACK_UNVERIFIED');
      setState('COMPLETE');
      setMessage('Task reassigned and verified in EOS, audit history and My Work.');
      commandRef.current = null;
    } catch (error) {
      setState('UNVERIFIED');
      setMessage(safeCode(error));
    } finally {
      commandPendingRef.current = false;
    }
  };

  if (!validSource) return null;
  return (
    <section aria-label="CRM workforce reassignment"
      className="rounded-lg border border-slate-300 bg-white p-3 text-slate-900">
      <button type="button" onClick={open} aria-expanded={expanded}
        aria-controls="crm-worker-reassignment-controls"
        className="min-h-11 rounded-lg border border-indigo-300 bg-indigo-50 px-3 py-2 text-sm font-semibold text-indigo-900">
        {expanded ? 'Close assignment' : 'Assign to another worker'}
      </button>
      {expanded && <div id="crm-worker-reassignment-controls" className="mt-3 grid gap-3">
        <p className="text-xs leading-5 text-slate-700">
          Select a currently admitted worker. EOS rechecks this tenant, both
          authorities and the worker relationship before saving a reassignment.
          Display names cannot be inferred from identity references.
        </p>
        {state === 'LOADING' && <p role="status" className="text-sm text-amber-900">
          Verifying available workers with EOS…
        </p>}
        {state === 'DENIED' && <p role="status" className="text-sm text-amber-900">
          Your current capacity cannot reassign CRM work. A separate managerial permission is required.
        </p>}
        {state === 'UNAVAILABLE' && <p role="alert" className="text-sm text-rose-800">
          The authorized workforce source could not be verified. {message}
        </p>}
        {['VERIFIED', 'SAVING', 'UNVERIFIED', 'COMPLETE'].includes(state) && <>
          {recipients.length === 0 && <p role="status" className="text-sm text-amber-900">
            No currently admitted CRM workers were found on this page.
          </p>}
          {recipients.length > 0 && <form onSubmit={submit} className="grid gap-3">
            <label className="grid gap-1 text-sm font-semibold text-slate-800">
              Assign to verified worker
              <select value={recipientId} onChange={e => {
                setRecipientId(e.target.value); commandRef.current = null;
              }} aria-label="Assign to verified worker"
                className="min-h-11 rounded-lg border border-slate-400 bg-white p-2 text-slate-900">
                <option value="">Choose an admitted worker</option>
                {recipients.filter(item => item.principal_id !== record.owner_principal_id)
                  .map(item => <option key={item.principal_id} value={item.principal_id}>
                    {item.principal_id} · Current worker
                  </option>)}
              </select>
            </label>
            <label className="grid gap-1 text-sm font-semibold text-slate-800">
              Assignment reason
              <textarea value={reason} maxLength={1000} rows={2}
                onChange={e => { setReason(e.target.value); commandRef.current = null; }}
                aria-label="CRM assignment reason"
                className="rounded-lg border border-slate-400 bg-white p-2 text-slate-900"
                placeholder="Explain the operational handoff and its business purpose" />
            </label>
            <button type="submit"
              disabled={state === 'SAVING' || !recipientId
                || reason.trim().length < 3 || reason.trim().length > 1000}
              className="min-h-11 justify-self-start rounded-lg bg-indigo-800 px-4 py-2 text-sm font-bold text-white disabled:opacity-50">
              {state === 'SAVING' ? 'Verifying handoff…' : 'Reassign and verify'}
            </button>
          </form>}
          {cursor && state !== 'SAVING' && <button type="button"
            onClick={() => void loadRecipients(cursor)}
            className="min-h-10 justify-self-start rounded-lg border border-slate-400 px-3 text-sm text-slate-900">
            Show more verified workers
          </button>}
        </>}
        {message && state === 'UNVERIFIED' && <p role="alert" className="text-sm text-rose-800">
          Reassignment is not yet independently verified. {message}
        </p>}
        {message && state === 'COMPLETE' && <p role="status" className="text-sm font-semibold text-emerald-800">
          {message}
        </p>}
      </div>}
    </section>
  );
}

// ARTIFACT: client/src/components/workspaces/CrmWorkReassignment.jsx
// VERSION: v1.1.0-P0-UNCERTAIN-TRANSFER-RECOVERY
// AUTHORITY BOUNDARY: EOS source authorizes actor, recipient and mutation; UI cannot grant.
// TENANT POSTURE: Exact tenant and revision readback; stale requests ignored.
// FAIL-CLOSED POSTURE: No list, IAM, persisted source or audit means no success.
// FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
// END OF WILSY OS SOVEREIGN ARTIFACT
