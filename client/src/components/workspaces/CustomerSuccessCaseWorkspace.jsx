/**
 * TITLE: WILSY OS Customer Success Source-Owned Case Execution Workspace
 * VERSION: v1.1.0-CUSTOMER-CASE-DEEP-LINK-READBACK
 * AUTHORITY: EOS Customer Success case commands, authenticated principal and CRM product prerequisite.
 * EPITOME: Current owned cases, case creation, source deadlines, governed transitions and independent readback.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/workspaces/CustomerSuccessCaseWorkspace.jsx
 * COLLABORATION / OWNERSHIP: Headquarters source navigation, EOS case router and unified My Work.
 * CERTIFICATION / UPDATE DATE: 2026-12-04
 * CHANGELOG: v1.1.0-CUSTOMER-CASE-DEEP-LINK-READBACK opens case deep-link IDs only after fresh, independently authorized exact-owner detail GET; malformed locators deny without any command.
 * HISTORICAL CHANGELOG: v1.0.1-CUSTOMER-CASE-INPUT-PREFLIGHT rejects missing or invalid user dates before command creation.
 * HISTORICAL CHANGELOG: v1.0.0-CUSTOMER-CASE-TASK-FIRST-CLIENT added source-bound case execution and denial-aware readback.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: No customer contact details, secrets or raw audit rationale in logs.
 * TENANT BOUNDARY: Current session scope aborts stale display; server owns actor and tenant authorization.
 * AUTHORITY BOUNDARY: Read/create/transition are separate current EOS permissions, not a browser capacity claim.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively; resolving a case never settles money.
 */
import React, { useCallback, useContext, useEffect, useRef, useState } from 'react';
import AuthContext from '../../contexts/authContext.jsx';
import { useLocation } from 'react-router-dom';
import api from '../../services/api.js';

const PRIORITIES = ['CRITICAL', 'HIGH', 'NORMAL', 'LOW'];
const STATES = ['OPEN', 'IN_PROGRESS', 'WAITING_CUSTOMER', 'RESOLVED', 'CLOSED'];
const CHOICES = {
  OPEN: [{ value: 'START', label: 'Start working' }],
  IN_PROGRESS: [
    { value: 'WAIT_FOR_CUSTOMER', label: 'Request customer response' },
    { value: 'ESCALATE', label: 'Escalate case' },
    { value: 'RESOLVE', label: 'Record resolution' },
  ],
  WAITING_CUSTOMER: [
    { value: 'RESUME', label: 'Resume work' },
    { value: 'ESCALATE', label: 'Escalate case' },
    { value: 'RESOLVE', label: 'Record resolution' },
  ],
  RESOLVED: [
    { value: 'CLOSE', label: 'Close verified resolution' },
    { value: 'REOPEN', label: 'Reopen case' },
  ],
  CLOSED: [{ value: 'REOPEN', label: 'Reopen case' }],
};
const validateCase = (record, tenant, owner) => record?.schema === 'WILSY-CUSTOMER-SUCCESS-CASE-READ/V1'
  && record.tenant_id === tenant && record.owner_principal_id === owner
  && typeof record.case_id === 'string' && /^csc-[a-f0-9]{48}$/.test(record.case_id)
  && typeof record.customer_ref === 'string' && record.customer_ref.length > 0
  && STATES.includes(record.status) && PRIORITIES.includes(record.priority)
  && Number.isSafeInteger(record.revision) && record.revision > 0
  && typeof record.updated_at === 'string' && Number.isFinite(Date.parse(record.updated_at))
  && typeof record.resolution_due_at === 'string' && Number.isFinite(Date.parse(record.resolution_due_at))
  && record.customer_reference_verified === false
  && record.sla && typeof record.sla.resolution_breached === 'boolean';
const errorMessage = (error) => error?.response?.status === 401
  ? 'Session authorization expired. Sign in before retrying.'
  : error?.response?.status === 403 ? 'Current EOS permissions or CRM product entitlement deny this operation.'
    : error?.response?.status === 404 ? 'Case is unavailable to the current authorized owner.'
      : error?.response?.status === 409 ? 'The case changed. Refresh its verified revision before retrying.'
        : error?.response?.status === 422 ? 'Case terms or the requested transition did not pass EOS validation.'
          : 'Source unavailable or independent readback not verified. No completion has been claimed.';

const nowLocal = () => {
  const d = new Date();
  return new Date(d.getTime() - d.getTimezoneOffset() * 60000).toISOString().slice(0, 16);
};

export default function CustomerSuccessCaseWorkspace() {
  const auth = useContext(AuthContext) || {};
  const location = useLocation();
  const requestedCaseId = new URLSearchParams(location.search).get('case');
  const tenantId = auth.user?.tenantId;
  const principalId = auth.user?.id;
  const scope = JSON.stringify([auth.sessionGeneration, tenantId, principalId,
    auth.user?.membershipRevision, auth.user?.businessRoleRevision]);
  const currentScope = useRef(scope);
  currentScope.current = scope;
  const requestSerial = useRef(0);
  const pending = useRef(null);
  const creationAttempt = useRef(null);
  const [cases, setCases] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [selection, setSelection] = useState(null);
  const [customerRef, setCustomerRef] = useState('');
  const [priority, setPriority] = useState('NORMAL');
  const [responseTarget, setResponseTarget] = useState('');
  const [resolutionTarget, setResolutionTarget] = useState('');
  const [reason, setReason] = useState('');
  const [commandError, setCommandError] = useState('');
  const [commandBusy, setCommandBusy] = useState(false);
  const [creating, setCreating] = useState(false);

  const headers = { 'X-Tenant-ID': tenantId };
  const read = useCallback(async () => {
    const token = ++requestSerial.current;
    const requested = scope;
    setLoading(true);
    setError('');
    try {
      if (!tenantId || !principalId) throw new Error('AUTH_REQUIRED');
      const response = await api.get('/customer-success/cases', {
        headers: { 'X-Tenant-ID': tenantId }, params: { limit: 100 }, forceNetworkRetry: true,
      });
      const body = response?.data;
      if (body?.schema !== 'WILSY-CUSTOMER-SUCCESS-CASE-QUEUE/V1'
          || body.tenant_id !== tenantId || body.principal_id !== principalId
          || !Array.isArray(body.items) || !body.items.every(row => validateCase(row, tenantId, principalId))) {
        throw new Error('CUSTOMER_CASE_READBACK_INVALID');
      }
      if (currentScope.current !== requested || token !== requestSerial.current) return null;
      setCases(body.items);
      return body.items;
    } catch (failure) {
      if (currentScope.current === requested && token === requestSerial.current) {
        setCases(null);
        setError(errorMessage(failure));
      }
      return null;
    } finally {
      if (currentScope.current === requested && token === requestSerial.current) setLoading(false);
    }
  }, [scope, tenantId, principalId]);

  useEffect(() => {
    pending.current = null;
    creationAttempt.current = null;
    setSelection(null);
    setCommandError('');
    setCases(null);
    void read();
    return () => { requestSerial.current += 1; };
  }, [read]);

  const createCase = async (event) => {
    event.preventDefault();
    if (pending.current || !tenantId || !principalId) return;
    const requested = scope;
    if (!customerRef.trim() || !responseTarget || !resolutionTarget
        || !Number.isFinite(Date.parse(responseTarget))
        || !Number.isFinite(Date.parse(resolutionTarget))) {
      setCommandError('Complete the customer reference and both planned response and resolution targets.');
      return;
    }
    const form = {
      customer_ref: customerRef.trim(), priority,
      response_due_at: new Date(responseTarget).toISOString(),
      resolution_due_at: new Date(resolutionTarget).toISOString(),
    };
    if (!form.customer_ref || !Number.isFinite(Date.parse(form.response_due_at))
        || !Number.isFinite(Date.parse(form.resolution_due_at))) {
      setCommandError('Complete the customer reference and both planned response and resolution targets.');
      return;
    }
    if (Date.parse(form.resolution_due_at) < Date.parse(form.response_due_at)
        || Date.parse(form.response_due_at) < Date.now()) {
      setCommandError('Planned deadlines must be future-dated and resolution must not precede response.');
      return;
    }
    const matchingAttempt = creationAttempt.current
      && JSON.stringify(creationAttempt.current.form) === JSON.stringify(form)
      ? creationAttempt.current : null;
    const command = matchingAttempt || { form, key: crypto.randomUUID() };
    creationAttempt.current = command;
    pending.current = command;
    setCommandBusy(true);
    setCommandError('');
    try {
      const response = await api.post('/customer-success/cases', command.form, {
        headers: { ...headers, 'Idempotency-Key': command.key },
      });
      const record = response?.data;
      if (!validateCase(record, tenantId, principalId)) throw new Error('CASE_CREATE_RECEIPT_INVALID');
      const items = await read();
      if (currentScope.current !== requested) return;
      if (!items?.some(item => item.case_id === record.case_id && item.revision === record.revision)) {
        throw new Error('CASE_CREATE_READBACK_PENDING');
      }
      creationAttempt.current = null;
      setCustomerRef('');
      setResponseTarget('');
      setResolutionTarget('');
      setCreating(false);
      setSelection(record);
    } catch (failure) {
      if (currentScope.current === requested) setCommandError(errorMessage(failure));
    } finally {
      if (pending.current === command) pending.current = null;
      if (currentScope.current === requested) setCommandBusy(false);
    }
  };

  const openCase = async (caseId) => {
    const requested = scope;
    setCommandError('');
    try {
      const response = await api.get('/customer-success/cases/' + encodeURIComponent(caseId), {
        headers, forceNetworkRetry: true,
      });
      if (!validateCase(response?.data, tenantId, principalId)) throw new Error('CASE_DETAIL_INVALID');
      if (currentScope.current === requested) { setSelection(response.data); setReason(''); }
    } catch (failure) {
      if (currentScope.current === requested) setCommandError(errorMessage(failure));
    }
  };

  const transition = async (action) => {
    if (!selection || pending.current || !reason.trim() || !tenantId || !principalId) return;
    const requested = scope;
    const command = { id: selection.case_id, revision: selection.revision, action, reason: reason.trim() };
    pending.current = command;
    setCommandBusy(true);
    setCommandError('');
    try {
      const response = await api.post('/customer-success/cases/' + encodeURIComponent(command.id) + '/transition', {
        expected_revision: command.revision, action: command.action, reason: command.reason,
      }, { headers });
      if (!validateCase(response?.data, tenantId, principalId)
          || response.data.revision !== command.revision + 1
          || response.data.event_revision !== response.data.revision
          || !/^[a-f0-9]{128}$/.test(response.data.event_fingerprint)) {
        throw new Error('CASE_TRANSITION_RECEIPT_INVALID');
      }
      const readback = await api.get('/customer-success/cases/' + encodeURIComponent(command.id), {
        headers, forceNetworkRetry: true,
      });
      if (!validateCase(readback?.data, tenantId, principalId)
          || readback.data.revision !== response.data.revision
          || readback.data.status !== response.data.status) {
        throw new Error('CASE_TRANSITION_READBACK_PENDING');
      }
      if (currentScope.current !== requested) return;
      setSelection(readback.data);
      setReason('');
      await read();
    } catch (failure) {
      if (currentScope.current === requested) setCommandError(errorMessage(failure));
    } finally {
      if (pending.current === command) pending.current = null;
      if (currentScope.current === requested) setCommandBusy(false);
    }
  };

  // Deep-link IDs are navigation hints only; a separate exact owner GET
  // reauthorizes the source case before allowing any command controls.
  useEffect(() => {
    if (!requestedCaseId) return;
    if (!/^csc-[a-f0-9]{48}$/.test(requestedCaseId)) {
      setCommandError('Case locator is invalid. Open a verified assigned case.');
      return;
    }
    void openCase(requestedCaseId);
  }, [requestedCaseId, scope]);

  const onChangeForm = (setter) => (value) => {
    creationAttempt.current = null;
    setter(value);
  };

  return <section className="mx-auto max-w-6xl space-y-4 p-4 text-slate-900" aria-label="Customer Success source work">
    <header className="flex flex-wrap items-start justify-between gap-3">
      <div><h1 className="text-xl font-bold">Customer Success · case execution</h1>
        <p className="mt-1 text-sm text-slate-700">Work assigned to your current EOS principal. Case creation, transitions and source evidence are independently authorized.</p></div>
      <div className="flex gap-2">
        <button type="button" onClick={() => void read()} disabled={loading}
          className="rounded-lg border border-blue-700 bg-white px-3 py-2 text-sm font-semibold text-blue-900">Refresh work</button>
        <button type="button" onClick={() => setCreating(value => !value)}
          className="rounded-lg bg-blue-800 px-3 py-2 text-sm font-semibold text-white">{creating ? 'Hide form' : 'New case'}</button>
      </div>
    </header>
    <p className="text-xs text-slate-700">Customer references are operator-supplied and not independently CRM-account verified. Response and resolution dates are operational targets, not certified contractual SLA commitments.</p>
    {creating && <form onSubmit={createCase} className="grid gap-3 rounded-xl border border-slate-300 bg-white p-4 sm:grid-cols-2">
      <label className="grid gap-1 text-sm font-semibold">Customer reference
        <input required value={customerRef} maxLength={160} onChange={e => onChangeForm(setCustomerRef)(e.target.value)}
          placeholder="Existing customer reference" className="rounded-lg border border-slate-400 p-2 text-sm"/></label>
      <label className="grid gap-1 text-sm font-semibold">Priority
        <select value={priority} onChange={e => onChangeForm(setPriority)(e.target.value)}
          className="rounded-lg border border-slate-400 p-2 text-sm">
          {PRIORITIES.map(value => <option key={value} value={value}>{value}</option>)}
        </select></label>
      <label className="grid gap-1 text-sm font-semibold">Planned response target
        <input required type="datetime-local" min={nowLocal()} value={responseTarget}
          onChange={e => onChangeForm(setResponseTarget)(e.target.value)}
          className="rounded-lg border border-slate-400 p-2 text-sm"/></label>
      <label className="grid gap-1 text-sm font-semibold">Planned resolution target
        <input required type="datetime-local" min={responseTarget || nowLocal()} value={resolutionTarget}
          onChange={e => onChangeForm(setResolutionTarget)(e.target.value)}
          className="rounded-lg border border-slate-400 p-2 text-sm"/></label>
      <div className="sm:col-span-2">
        <button type="submit" disabled={commandBusy} className="rounded-lg bg-blue-800 px-4 py-2 text-sm font-semibold text-white disabled:opacity-50">
          {commandBusy ? 'Verifying case source…' : 'Create case and verify EOS record'}</button>
      </div>
    </form>}
    {commandError && <p role="alert" className="rounded-lg border border-red-300 bg-red-50 p-3 text-sm text-red-900">{commandError}</p>}
    <div className="grid gap-3 lg:grid-cols-[minmax(0,1fr)_minmax(270px,.9fr)]">
      <section className="rounded-xl border border-slate-300 bg-white p-4" aria-label="Current assigned case queue">
        <div className="flex items-center justify-between gap-2">
          <h2 className="font-semibold">Assigned cases</h2>
          <span className="text-sm text-slate-700">{cases ? cases.length + ' open work records' : 'Unverified'}</span>
        </div>
        {loading ? <p role="status" className="mt-3 text-sm">Verifying current tenant cases…</p>
          : error ? <p role="alert" className="mt-3 text-sm text-red-800">{error}</p>
            : cases?.length === 0 ? <p className="mt-3 text-sm text-slate-700">No active assigned cases in this verified source.</p>
              : <div className="mt-3 divide-y divide-slate-200">{(cases || []).map(item =>
                <button key={item.case_id} type="button" onClick={() => void openCase(item.case_id)}
                  aria-label={'Open customer case ' + item.case_id}
                  className="flex w-full items-start justify-between gap-3 py-3 text-left hover:bg-blue-50">
                  <span><strong className="text-sm">{item.customer_ref}</strong>
                    <small className="mt-1 block text-xs text-slate-700">{item.status.replaceAll('_', ' ')} · {item.priority} · Revision {item.revision}</small>
                    <small className="mt-1 block text-xs text-slate-600">Target {new Date(item.resolution_due_at).toLocaleString()}</small></span>
                  <span className={item.sla.resolution_breached ? 'text-xs font-semibold text-amber-800' : 'text-xs text-slate-700'}>
                    {item.sla.resolution_breached ? 'Past target' : 'View next action'}</span>
                </button>)}</div>}
      </section>
      <section className="rounded-xl border border-slate-300 bg-white p-4" aria-label="Case next action">
        <h2 className="font-semibold">Case execution</h2>
        {!selection ? <p className="mt-3 text-sm text-slate-700">Select an assigned case to review its source revision and available next actions.</p>
          : <div className="mt-3 space-y-3">
            <p className="text-sm"><strong>{selection.customer_ref}</strong> · {selection.status.replaceAll('_', ' ')}</p>
            <p className="text-xs text-slate-700">Case {selection.case_id} · Revision {selection.revision}</p>
            <p className="text-xs text-slate-700">Response target {new Date(selection.response_due_at).toLocaleString()} · Resolution target {new Date(selection.resolution_due_at).toLocaleString()}</p>
            <label className="grid gap-1 text-sm font-semibold">Reason for your selected action
              <textarea value={reason} rows={3} maxLength={2000} onChange={e => setReason(e.target.value)}
                className="rounded-lg border border-slate-400 p-2 text-sm" placeholder="Required, independently audited source reason"/></label>
            <div className="flex flex-wrap gap-2">{(CHOICES[selection.status] || []).map(action =>
              <button key={action.value} type="button" disabled={commandBusy || reason.trim().length < 3}
                onClick={() => void transition(action.value)}
                className="rounded-lg border border-blue-800 px-3 py-2 text-sm font-semibold text-blue-900 disabled:opacity-50">{action.label}</button>)}</div>
            <p className="text-xs text-slate-700">A completion requires a new EOS source revision, immutable event receipt and independent detail GET. No customer notification, contract SLA, payment or settlement is inferred.</p>
          </div>}
      </section>
    </div>
  </section>;
}
/*
 * ARTIFACT: CustomerSuccessCaseWorkspace.jsx
 * VERSION: v1.1.0-CUSTOMER-CASE-DEEP-LINK-READBACK
 * AUTHORITY BOUNDARY: Current-session API projection only; independently IAM-gated EOS commands.
 * TENANT POSTURE: Exact scope and owner validation; stale/denied reads never become success.
 * FAIL-CLOSED POSTURE: Command result requires source revision and separate readback.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
