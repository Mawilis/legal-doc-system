/**
 * TITLE: WILSY OS Tenant Security Incident Reporting Workspace
 * VERSION: v1.0.1-P0-SECURITY-INCIDENT-REPLAY-CERT
 * AUTHORITY: Wilsy OS Core Governance
 * EPITOME: Authenticated principal-owned security incident intake and exact EOS receipt readback.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/workspaces/TenantSecurityIncidentWorkspace.jsx
 * COLLABORATION / OWNERSHIP: Headquarters Owner navigation, EOS system_services_router self-service security incident endpoints.
 * CERTIFICATION / UPDATE DATE: 2026-12-04
 * CHANGELOG: v1.0.1-P0-SECURITY-INCIDENT-REPLAY-CERT retains exact category, observation time and idempotency key across uncertain transport/readback retries; resets only on verified completion or authenticated scope change.
 * HISTORICAL CHANGELOG: v1.0.0-P0-TENANT-INCIDENT-EOS-CONNECT exposes only structured incident reporting and authenticated readback, never SYSTEM responder assignment or remediation.
 * COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: No text fields for passwords, recovery data, personal secrets or unverified claim of containment.
 * TENANT BOUNDARY: EOS independently verifies the current principal, ACTIVE membership and exact X-Tenant-ID for every request.
 * AUTHORITY BOUNDARY: Reporting an incident cannot execute containment or obtain platform-level responder permission.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import React, { useCallback, useContext, useEffect, useRef, useState } from 'react';
import AuthContext from '../../contexts/authContext.jsx';
import api from '../../services/api.js';

const CATEGORIES = Object.freeze({
  UNRECOGNIZED_SIGN_IN: 'Unrecognized sign-in',
  MFA_PROMPT_NOT_INITIATED: 'MFA prompt not initiated by me',
  UNREQUESTED_RECOVERY_CHANGE: 'Unexpected recovery change',
  UNKNOWN_SESSION_OR_DEVICE: 'Unknown session or device',
  SUSPECTED_ACCOUNT_COMPROMISE: 'Suspected account compromise',
});
const validReceipt = (record) => record && typeof record === 'object'
  && !Array.isArray(record)
  && typeof record.incidentId === 'string' && /^incident-[a-f0-9]{64}$/.test(record.incidentId)
  && Object.hasOwn(CATEGORIES, record.category)
  && record.status === 'RECEIVED' && Number.isSafeInteger(record.revision)
  && record.revision === 0
  && typeof record.observedAt === 'string' && Number.isFinite(Date.parse(record.observedAt))
  && typeof record.receivedAt === 'string' && Number.isFinite(Date.parse(record.receivedAt));

/**
 * Show only the authenticated reporter's own EOS incident receipts.
 * A successful POST is not treated as verified until a fresh GET contains
 * the matching durable receipt. The endpoint owns its Mongo transaction.
 */
export default function TenantSecurityIncidentWorkspace() {
  const auth = useContext(AuthContext) || {};
  const tenantId = auth.user?.tenantId;
  const principalId = auth.user?.id;
  const scope = JSON.stringify([auth.sessionGeneration, tenantId, principalId,
    auth.user?.membershipRevision, auth.user?.businessRoleRevision]);
  const currentScope = useRef(scope);
  currentScope.current = scope;
  const requestNumber = useRef(0);
  const pendingCommand = useRef(null);
  const previousAttempt = useRef(null);
  const [items, setItems] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [category, setCategory] = useState('UNRECOGNIZED_SIGN_IN');
  const [reporting, setReporting] = useState(false);
  const [result, setResult] = useState('');

  const read = useCallback(async () => {
    const requestId = ++requestNumber.current;
    const requestedScope = scope;
    setLoading(true);
    setError('');
    try {
      if (!tenantId || !principalId) throw new Error('AUTHENTICATED_PRINCIPAL_REQUIRED');
      const response = await api.get('/system-services/self-service/security-incidents', {
        headers: { 'X-Tenant-ID': tenantId }, params: { limit: 50 }, forceNetworkRetry: true,
      });
      const records = response?.data;
      if (!Array.isArray(records) || !records.every(validReceipt)) {
        throw new Error('SECURITY_INCIDENT_READBACK_INVALID');
      }
      if (currentScope.current !== requestedScope || requestId !== requestNumber.current) return null;
      setItems(records);
      return records;
    } catch (failure) {
      if (currentScope.current === requestedScope && requestId === requestNumber.current) {
        setItems(null);
        setError(failure?.response?.status === 403 ? 'Current tenant membership was denied.'
          : failure?.response?.status === 401 ? 'Sign in again to verify security receipts.'
            : 'Security incident source unavailable or invalid. No empty record list is inferred.');
      }
      return null;
    } finally {
      if (currentScope.current === requestedScope && requestId === requestNumber.current) setLoading(false);
    }
  }, [scope, tenantId, principalId]);

  useEffect(() => {
    pendingCommand.current = null;
    previousAttempt.current = null;
    setItems(null);
    setResult('');
    void read();
    return () => { requestNumber.current += 1; };
  }, [read]);

  const submit = async (event) => {
    event.preventDefault();
    if (pendingCommand.current || !tenantId || !principalId || !Object.hasOwn(CATEGORIES, category)) return;
    const requestedScope = scope;
    // Reconcile the same observation with its original key after an uncertain
    // transport/readback result; never create a second incident implicitly.
    const command = previousAttempt.current?.category === category
      ? previousAttempt.current
      : { category, key: crypto.randomUUID(), observed_at: new Date().toISOString() };
    previousAttempt.current = command;
    pendingCommand.current = command;
    setReporting(true);
    setResult('');
    try {
      const response = await api.post('/system-services/self-service/security-incidents', {
        category: command.category, observed_at: command.observed_at,
      }, { headers: { 'X-Tenant-ID': tenantId, 'Idempotency-Key': command.key } });
      if (!validReceipt(response?.data)) throw new Error('SECURITY_INCIDENT_RECEIPT_INVALID');
      const records = await read();
      if (currentScope.current !== requestedScope) return;
      if (!records || !records.some(row => row.incidentId === response.data.incidentId)) {
        throw new Error('SECURITY_INCIDENT_READBACK_PENDING');
      }
      previousAttempt.current = null;
      setResult('Incident receipt verified in EOS. This does not confirm containment or remediation.');
    } catch (failure) {
      if (currentScope.current === requestedScope) {
        setResult(failure?.response?.status === 403
          ? 'EOS denied incident reporting for the current membership.'
          : 'Incident submission or independent readback could not be verified. No incident resolution is claimed.');
      }
    } finally {
      if (pendingCommand.current === command) pendingCommand.current = null;
      if (currentScope.current === requestedScope) setReporting(false);
    }
  };
  return <section aria-label="Tenant security incidents" className="mx-auto max-w-5xl space-y-4 p-4 text-slate-900">
    <header className="space-y-1">
      <h1 className="text-xl font-bold">Account security · incident reporting</h1>
      <p className="text-sm text-slate-700">Report a suspected account-security event through EOS. This is your own tenant incident history, not the restricted platform responder queue.</p>
    </header>
    <form onSubmit={submit} className="rounded-xl border border-slate-300 bg-white p-4">
      <label className="block text-sm font-semibold" htmlFor="security-incident-category">What did you observe?</label>
      <select id="security-incident-category" value={category} onChange={e => setCategory(e.target.value)}
        className="mt-2 w-full rounded-lg border border-slate-400 bg-white p-3 text-sm">
        {Object.entries(CATEGORIES).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
      </select>
      <p className="my-3 text-xs text-slate-700">No free-text secrets are collected. Reporting does not disable an account, revoke a session or initiate recovery.</p>
      <button type="submit" disabled={reporting || !tenantId || !principalId}
        className="rounded-lg bg-blue-800 px-4 py-2 font-semibold text-white disabled:opacity-50">
        {reporting ? 'Verifying EOS receipt…' : 'Report security incident'}
      </button>
      {result && <p className="mt-3 text-sm text-slate-800" role="status">{result}</p>}
    </form>
    <section className="rounded-xl border border-slate-300 bg-white p-4" aria-label="Verified incident receipts">
      <div className="flex items-center justify-between gap-3">
        <h2 className="font-semibold">Your recorded incidents</h2>
        <button type="button" onClick={() => void read()} disabled={loading}
          className="rounded-md border border-blue-700 px-3 py-2 text-sm text-blue-900">Refresh source</button>
      </div>
      {loading ? <p role="status" className="mt-3 text-slate-700">Verifying current EOS incident records…</p>
        : error ? <p role="alert" className="mt-3 text-red-800">{error}</p>
          : items?.length === 0 ? <p role="status" className="mt-3 text-slate-700">No incidents in your EOS-verified reporter history.</p>
            : <ul className="mt-3 divide-y divide-slate-200">
              {(items || []).map(record => <li key={record.incidentId} className="py-3 text-sm">
                <strong>{CATEGORIES[record.category]}</strong>
                <p className="text-amber-800">Received · response not inferred</p>
                <p className="text-slate-700">Observed {new Date(record.observedAt).toLocaleString()}</p>
                <p className="break-all text-xs text-slate-600">Receipt {record.incidentId}</p>
              </li>)}
            </ul>}
    </section>
  </section>;
}
/*
 * ARTIFACT: TenantSecurityIncidentWorkspace.jsx
 * VERSION: v1.0.1-P0-SECURITY-INCIDENT-REPLAY-CERT
 * AUTHORITY BOUNDARY: Source self-service intake only; no SYSTEM response privileges.
 * TENANT POSTURE: Exact authenticated tenant and reporter membership rechecked by EOS.
 * FAIL-CLOSED POSTURE: Invalid or unavailable readback never appears as verified data.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
