/**
 * TITLE: WILSY OS Tenant Module Productive Workspace
 * VERSION: v1.4.0-P0-VERIFIED-WORK-CREATION
 * AUTHORITY: Exact EOS work source and separately authorized assignment commands.
 * EPITOME: Compact task-level assign, reassign, revoke and restoration using source-verified workers.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/os/TenantModuleWorkspace.jsx
 * COLLABORATION / OWNERSHIP: Tenant module worker picker and My Work readback.
 * CERTIFICATION / UPDATE DATE: 2026-12-07
 * CHANGELOG: v1.4.0-P0-VERIFIED-WORK-CREATION requires cryptographic idempotency, exact-tenant creation receipts and matching source queue readback before clearing a work draft or reporting completion of creation.
 * HISTORICAL CHANGELOG: v1.3.2-P0-EXACT-TENANT-COMMAND-SCOPE forwards the active authenticated tenant to the source-owned assignment and completion validators.
 * CHANGELOG: v1.4.0-P0-VERIFIED-WORK-CREATION restores explicit required TITLE metadata for the already source-bound embedded and standalone workspace; EOS commands and authorization unchanged.
 * HISTORICAL CHANGELOG: v1.3.0-P0-EMBEDDED-HEADQUARTERS-CANVAS supports trusted parent-chrome composition, avoiding duplicate WILSY chrome when mounted in Headquarters while retaining exact module source/IAM lifecycle.
 * HISTORICAL CHANGELOG: v1.2.2-P0-NO-FABRICATED-WORKER-READBACK distinguishes source-verified assignment from independent worker-session My Work acceptance.
 * HISTORICAL CHANGELOG: v1.2.1-P0-EXACT-MODULE-CREATION-SCOPE binds module creation acknowledgement to exact tenant and module before changing UI state.
 * HISTORICAL CHANGELOG: v1.2.0-P0-EXACT-TENANT-AND-MODULE-ASYNC-SCOPE blocks stale same-tenant cross-module fetch responses and assignment/complete callbacks; no wrong module queue shown.
 * HISTORICAL CHANGELOG: v1.1.0-P0-MODULE-COMPLETION-AUDIT-QUEUE-RECONCILIATION requires independent completion evidence and source queue removal before reporting task done.
 * HISTORICAL CHANGELOG: v1.0.0-P0-ADMITTED-WORKER-EXECUTION-UI adds task-level assignments with exact source readback.
 * COMPLIANCE: AGENTS.md; POPIA section 19; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: No fabricated name, authority or successful assignment.
 * TENANT BOUNDARY: All controls keyed to current tenant session and task.
 * AUTHORITY BOUNDARY: EOS alone admits workers and commits assignments.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { useAuth } from '../../contexts/authContext.jsx';
import { useTenants } from '../../contexts/tenantContext.jsx';
import WilsyOSDashboardChrome from './WilsyOSDashboardChrome.jsx';
import {
  completeTenantModuleWorkItem,
  createTenantModuleWorkItem,
  readTenantModuleWorkspace,
  readTenantModuleEligibleRecipients,
  transitionTenantModuleWorkAssignment,
} from '../../services/tenantModuleWorkspaceService.js';
import styles from './TenantModuleWorkspace.module.css';

const MODULES = Object.freeze({
  OPERATIONS: Object.freeze({
    label: 'Operations OS',
    subtitle: 'Business processes, operational commitments and execution queues.',
    completionNote: 'Completed by authorised Operations operator',
  }),
  INTELLIGENCE: Object.freeze({
    label: 'Intelligence OS',
    subtitle: 'Analysis work, insight follow-ups and decision-support commitments.',
    completionNote: 'Completed by authorised Intelligence operator',
  }),
});

const formatDue = value => {
  if (!value) return 'No due date';
  const date = new Date(value);
  return Number.isNaN(date.getTime())
    ? 'Date unavailable'
    : date.toLocaleString([], { dateStyle: 'medium', timeStyle: 'short' });
};

function failureMessage(error) {
  const status = error?.response?.status;
  if (status === 401) return 'Your authenticated session is unavailable. Sign in again, then re-enter this workspace.';
  if (status === 403) return 'This module is not currently admitted. Check its active tenant entitlement and your separate module permissions.';
  if (status === 503 || status === 502) return 'The module service or entitlement authority is unavailable. No cached or sample tasks are displayed.';
  return 'EOS did not return a valid module workspace. No local or sample tasks are displayed.';
}

export default function TenantModuleWorkspace({ moduleId, embedded = false }) {
  const config = MODULES[moduleId];
  const { user } = useAuth() || {};
  const { activeTenant } = useTenants() || {};
  const titleInputRef = useRef(null);
  const activeTenantId = activeTenant?.tenantId || activeTenant?._id || user?.tenantId || '';
  const requestScope = moduleId + ':' + activeTenantId;
  const pendingCreateRef = useRef(null);
  const [snapshot, setSnapshot] = useState(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');
  const [title, setTitle] = useState('');
  const [kind, setKind] = useState('TASK');
  const [priority, setPriority] = useState('NORMAL');
  const [dueAt, setDueAt] = useState('');
  const [actionMessage, setActionMessage] = useState('');
  const [assigningItemId, setAssigningItemId] = useState('');
  const [recipients, setRecipients] = useState([]);
  const [recipientsCursor, setRecipientsCursor] = useState(null);
  const [recipientId, setRecipientId] = useState('');
  const [reason, setReason] = useState('');
  const [recipientLoading, setRecipientLoading] = useState(false);
  const pendingAssignmentRef = useRef(null);
  const activeScopeRef = useRef(requestScope);
  activeScopeRef.current = requestScope;

  const refresh = useCallback(async () => {
    const requestedScope = requestScope;
    setLoading(true);
    try {
      if (!activeTenantId) throw new Error('AUTHENTICATED_TENANT_UNAVAILABLE');
      const next = await readTenantModuleWorkspace(moduleId, activeTenantId);
      if (activeScopeRef.current !== requestedScope) return false;
      setSnapshot(next);
      setError('');
      setActionMessage('Workspace refreshed from current EOS records.');
      return true;
    } catch (failure) {
      if (activeScopeRef.current !== requestedScope) return false;
      setSnapshot(null);
      setError(failureMessage(failure));
      return false;
    } finally {
      if (activeScopeRef.current === requestedScope) setLoading(false);
    }
  }, [moduleId, activeTenantId, requestScope]);

  useEffect(() => {
    setSnapshot(null);
    refresh();
  }, [refresh]);
  useEffect(() => {
    setAssigningItemId('');
    setRecipients([]);
    setRecipientsCursor(null);
    setRecipientId('');
    setReason('');
    pendingAssignmentRef.current = null;
  }, [activeTenantId, moduleId]);

  const loadRecipients = async (after = null) => {
    const tenant = activeTenantId;
    const scope = requestScope;
    setRecipientLoading(true);
    try {
      const listing = await readTenantModuleEligibleRecipients(moduleId, tenant, after);
      if (activeScopeRef.current !== scope) return;
      setRecipients(previous => after
        ? [...previous, ...listing.items.filter(row =>
          !previous.some(candidate => candidate.principal_id === row.principal_id))]
        : listing.items);
      setRecipientsCursor(listing.next_cursor);
      setError('');
    } catch (failure) {
      if (activeScopeRef.current === scope) {
        setError(failureMessage(failure)
          + ' Worker assignment is unavailable; no unverified identities are selectable.');
      }
    } finally {
      if (activeScopeRef.current === scope) setRecipientLoading(false);
    }
  };

  const openAssignment = item => {
    if (!Number.isSafeInteger(item.assignment_revision)
      || !Object.prototype.hasOwnProperty.call(item, 'owner_principal_id')) {
      setError('MODULE_ASSIGNMENT_SOURCE_NOT_VERIFIED');
      return;
    }
    if (assigningItemId === item.work_item_id) {
      setAssigningItemId('');
      return;
    }
    setAssigningItemId(item.work_item_id);
    setRecipientId('');
    setReason('');
    setRecipients([]);
    setRecipientsCursor(null);
    pendingAssignmentRef.current = null;
    void loadRecipients();
  };

  const changeAssignment = async (event, item, action) => {
    event.preventDefault();
    if (saving || !visibleSnapshot) return;
    const tenant = activeTenantId;
    const scope = requestScope;
    const recipient = action === 'revoke' ? null : recipientId;
    if (action !== 'revoke' && !recipients.some(row =>
      row.principal_id === recipient && row.admission === 'CURRENT')) {
      setError('Choose a currently admitted worker from the source list.');
      return;
    }
    if (reason.trim().length < 3) {
      setError('An assignment decision reason is required.');
      return;
    }
    const command = {
      expected_revision: item.assignment_revision,
      expected_assignee_principal_id: item.assignment_revision === 0
        ? null : item.owner_principal_id,
      recipient_principal_id: recipient,
      reason: reason.trim(),
    };
    const fingerprint = JSON.stringify([tenant, moduleId, item.work_item_id, action, command]);
    if (pendingAssignmentRef.current?.fingerprint !== fingerprint) {
      const key = globalThis.crypto?.randomUUID?.();
      if (!key) {
        setError('Secure assignment command identifier unavailable.');
        return;
      }
      pendingAssignmentRef.current = { fingerprint, key };
    }
    setSaving(true);
    setError('');
    setActionMessage('');
    try {
      await transitionTenantModuleWorkAssignment(
        moduleId, item.work_item_id, action, command,
        pendingAssignmentRef.current.key, tenant,
      );
      const current = await readTenantModuleWorkspace(moduleId, tenant);
      if (activeScopeRef.current !== scope) return;
      const source = current.items.find(row => row.work_item_id === item.work_item_id);
      if (!source
        || source.assignment_revision !== item.assignment_revision + 1
        || source.owner_principal_id !== recipient) {
        throw new Error('MODULE_ASSIGNMENT_SOURCE_READBACK_PENDING');
      }
      setSnapshot(current);
      pendingAssignmentRef.current = null;
      setAssigningItemId('');
      setRecipientId('');
      setReason('');
      setActionMessage(action === 'revoke'
        ? 'EOS confirms the assignment was revoked. The task remains open for governed reassignment.'
        : 'EOS verifies the new task owner and assignment revision. Worker-session My Work readback is still required.');
    } catch (failure) {
      if (activeScopeRef.current === scope) {
        setError(failure?.message?.startsWith('MODULE_') ? failure.message
          : failureMessage(failure));
      }
    } finally {
      if (activeScopeRef.current === scope) setSaving(false);
    }
  };

  const visibleSnapshot = snapshot?.tenantId === activeTenantId
    && snapshot?.productId === moduleId ? snapshot : null;
  const items = visibleSnapshot?.items || [];
  const counts = useMemo(() => ({
    open: items.length,
    today: items.filter(item => item.is_due_today).length,
    overdue: items.filter(item => item.is_overdue).length,
  }), [items]);

  const submit = async event => {
    event.preventDefault();
    if (!title.trim() || saving) return;
    const scope = requestScope;
    setSaving(true);
    setError('');
    setActionMessage('');
    const command = {
      title: title.trim(),
      description: '',
      kind,
      priority,
      due_at: dueAt ? new Date(dueAt).toISOString() : null,
    };
    const fingerprint = JSON.stringify([activeTenantId, moduleId, command]);
    if (!pendingCreateRef.current || pendingCreateRef.current.fingerprint !== fingerprint) {
      const key = globalThis.crypto?.randomUUID?.();
      if (!key) {
        setSaving(false);
        setError('Secure work creation identifier is unavailable. No work was submitted.');
        return;
      }
      pendingCreateRef.current = { fingerprint, key };
    }
    try {
      const created = await createTenantModuleWorkItem(
        moduleId, command, pendingCreateRef.current.key, activeTenantId,
      );
      if (activeScopeRef.current !== scope) return;
      const next = await readTenantModuleWorkspace(moduleId, activeTenantId);
      if (activeScopeRef.current !== scope) return;
      if (!next.items.some(item => item.work_item_id === created.work_item_id
        && item.tenant_id === activeTenantId
        && item.created_by_principal_id === created.created_by_principal_id
        && item.status === created.status)) {
        throw new Error('MODULE_CREATE_SOURCE_READBACK_PENDING');
      }
      setSnapshot(next);
      pendingCreateRef.current = null;
      setTitle('');
      setDueAt('');
      setActionMessage('EOS verified the new source task in the current authorized work queue.');
    } catch (failure) {
      if (activeScopeRef.current === scope) setError(
        failure?.message?.startsWith('MODULE_') ? failure.message : failureMessage(failure),
      );
    } finally {
      if (activeScopeRef.current === scope) setSaving(false);
    }
  };

  const complete = async item => {
    const tenant = activeTenantId;
    const scope = requestScope;
    setSaving(true);
    setError('');
    setActionMessage('');
    try {
      const receipt = await completeTenantModuleWorkItem(
        moduleId, item.work_item_id, config.completionNote, tenant,
      );
      if (activeScopeRef.current !== scope) return;
      if (receipt?.evidence_verified !== true) {
        throw new Error('MODULE_COMPLETION_AUDIT_READBACK_UNVERIFIED');
      }
      const next = await readTenantModuleWorkspace(moduleId, tenant);
      if (activeScopeRef.current !== scope) return;
      if (next.items.some(record => record.work_item_id === item.work_item_id)) {
        throw new Error('MODULE_COMPLETION_STILL_ACTIONABLE');
      }
      setSnapshot(next);
      setActionMessage('EOS independently verified the completion audit and removal from the active queue.');
    } catch (failure) {
      if (activeScopeRef.current === scope) {
        setError(failure?.message?.startsWith('MODULE_') ? failure.message
          : failureMessage(failure));
      }
    } finally {
      if (activeScopeRef.current === scope) setSaving(false);
    }
  };

  if (!config) return <main className={styles.workspace}><div role="alert">Unsupported tenant module.</div></main>;

  const tenantIdentity = {
    ...(activeTenant && typeof activeTenant === 'object' ? activeTenant : {}),
    tenantId: visibleSnapshot?.tenantId || activeTenantId,
  };

  const workspace = (
    <main className={styles.workspace} aria-label={config.label}>
      <header className={styles.header}>
        <div>
          <span className={styles.eyebrow}>WILSY OS / INDEPENDENT TENANT PRODUCT</span>
          <h1>{config.label}</h1>
          <p>{config.subtitle} This workspace reads only its own active product entitlement and queue.</p>
        </div>
        <button type="button" className={styles.refresh} onClick={refresh} disabled={loading}>Refresh EOS</button>
      </header>

      {error ? <div className={styles.error} role="alert">{error}</div> : null}
      {actionMessage ? <p className={styles.status} role="status" aria-live="polite">{actionMessage}</p> : null}

      <section className={styles.metrics} aria-label="Current module priorities">
        <article className={styles.metric}><span>Open actions</span><strong>{loading ? '—' : visibleSnapshot ? counts.open : '—'}</strong></article>
        <article className={styles.metric}><span>Due today</span><strong>{loading ? '—' : visibleSnapshot ? counts.today : '—'}</strong></article>
        <article className={styles.metric}><span>Overdue</span><strong>{loading ? '—' : visibleSnapshot ? counts.overdue : '—'}</strong></article>
      </section>

      <section className={styles.columns}>
        <section className={styles.panel} aria-labelledby="module-queue-title">
          <div className={styles.sectionHeading}>
            <div><span className={styles.eyebrow}>LIVE EOS SOURCE</span><h2 id="module-queue-title">Work queue</h2></div>
            <span>{loading ? 'Loading' : snapshot ? `${items.length} active` : 'Unavailable'}</span>
          </div>
          {loading ? <p className={styles.empty} role="status">Loading tenant-scoped queue…</p> :
            !visibleSnapshot ? <p className={styles.empty}>The queue is unavailable. Retry after the authenticated module service recovers.</p> :
            items.length === 0 ? <div className={styles.empty}><strong>No open actions</strong><p>Create a task or reminder to begin. No sample records are used.</p></div> :
            <ol className={styles.queueList}>
              {items.map(item => (
                <li className={styles.queueItem} key={item.work_item_id}>
                  <div>
                    <div className={styles.itemTitle}><strong>{item.title}</strong><span className={styles.priority}>{item.priority}</span></div>
                    <p className={styles.itemMeta}>{item.kind.replace('_', ' ')} · {item.status.replace('_', ' ')}</p>
                    <small className={styles.due}>{formatDue(item.due_at)}</small>
                  </div>
                  <div className={styles.itemActions}>
                    {item.is_overdue ? <span className={styles.flag}>Overdue</span> : null}
                    {item.is_due_today ? <span className={styles.flag}>Due today</span> : null}
                    {item.owner_principal_id ? (
                      <span className={styles.assignmentState}>
                        Assigned · {item.owner_principal_id}
                      </span>
                    ) : item.assignment_revision > 0 ? (
                      <span className={styles.revoked}>Unassigned · needs reassignment</span>
                    ) : null}
                    <button className={styles.complete} type="button"
                      disabled={saving || (typeof item.owner_principal_id === 'string'
                        && item.owner_principal_id !== user?.id)
                        || item.owner_principal_id === null}
                      onClick={() => complete(item)}>Complete</button>
                    <button className={styles.manage} type="button" disabled={saving}
                      aria-expanded={assigningItemId === item.work_item_id}
                      onClick={() => openAssignment(item)}>
                      {assigningItemId === item.work_item_id ? 'Close assignment' : 'Manage assignment'}
                    </button>
                  </div>
                  {assigningItemId === item.work_item_id ? (
                    <form className={styles.assignmentForm} onSubmit={event => changeAssignment(
                      event, item, item.assignment_revision === 0 ? 'assign' : 'reassign',
                    )}>
                      <p className={styles.note}>EOS checks current tenant workforce admission,
                        role permission and task revision before any transfer. Original creator is preserved.</p>
                      <label className={styles.field}>Current eligible worker
                        <select value={recipientId} required onChange={event => setRecipientId(event.target.value)}>
                          <option value="">Select a source-admitted worker</option>
                          {recipients.map(row => (
                            <option key={row.principal_id} value={row.principal_id}>
                              Worker identity · {row.principal_id}
                            </option>
                          ))}
                        </select>
                      </label>
                      {recipientsCursor ? (
                        <button type="button" className={styles.manage}
                          disabled={recipientLoading || saving}
                          onClick={() => loadRecipients(recipientsCursor)}>
                          {recipientLoading ? 'Checking workers…' : 'Load more eligible workers'}
                        </button>
                      ) : null}
                      {!recipientLoading && recipients.length === 0 ? (
                        <p className={styles.note}>No currently admitted workers returned.
                          The task cannot be delegated without verified workforce authority.</p>
                      ) : null}
                      <label className={styles.field}>Assignment decision reason
                        <input value={reason} maxLength={1000} required minLength={3}
                          onChange={event => setReason(event.target.value)}
                          placeholder="Why is this worker receiving the task?" />
                      </label>
                      <div className={styles.itemActions}>
                        <button type="submit" className={styles.submit}
                          disabled={saving || !recipientId || reason.trim().length < 3}>
                          {item.assignment_revision === 0 ? 'Assign worker' : 'Reassign worker'}
                        </button>
                        {item.assignment_revision > 0 && item.owner_principal_id !== null ? (
                          <button type="button" className={styles.revoke}
                            disabled={saving || reason.trim().length < 3}
                            onClick={event => changeAssignment(event, item, 'revoke')}>
                            Revoke assignment
                          </button>
                        ) : null}
                      </div>
                    </form>
                  ) : null}
                </li>
              ))}
            </ol>
          }
        </section>

        <aside className={styles.panel} aria-labelledby="module-create-title">
          <span className={styles.eyebrow}>CAPTURE WORK</span>
          <h2 className={styles.formTitle} id="module-create-title">New action</h2>
          <form className={styles.form} onSubmit={submit}>
            <label className={styles.field}>Action title
              <input ref={titleInputRef} value={title} onChange={event => setTitle(event.target.value)} maxLength={240} required placeholder="Describe the next action" />
            </label>
            <label className={styles.field}>Type
              <select value={kind} onChange={event => setKind(event.target.value)}>
                <option value="TASK">Task</option><option value="REMINDER">Reminder</option><option value="FOLLOW_UP">Follow-up</option>
              </select>
            </label>
            <label className={styles.field}>Priority
              <select value={priority} onChange={event => setPriority(event.target.value)}>
                <option value="CRITICAL">Critical</option><option value="HIGH">High</option><option value="NORMAL">Normal</option><option value="LOW">Low</option>
              </select>
            </label>
            <label className={styles.field}>Due date and time
              <input type="datetime-local" value={dueAt} onChange={event => setDueAt(event.target.value)} />
            </label>
            <button className={styles.submit} type="submit" disabled={saving || !title.trim() || !visibleSnapshot}>{saving ? 'Submitting to EOS…' : 'Create action'}</button>
          </form>
          {visibleSnapshot?.entitlement ? (
            <p className={styles.note}>
              Active entitlement r{visibleSnapshot.entitlement.revision} · {visibleSnapshot.entitlement.id.slice(0, 12)}… · verified from EOS
            </p>
          ) : null}
          <p className={styles.note}>Commands are checked against this module's own tenant permission and active product entitlement. EOS is the only task lifecycle authority.</p>
        </aside>
      </section>
    </main>
  );
  if (embedded) return workspace;
  return (
    <WilsyOSDashboardChrome
      dashboardKey={moduleId === 'OPERATIONS' ? 'operations' : 'intelligence'}
      commandLabel={`WILSY OS ${config.label}`}
      title={config.label}
      role={user?.role || user?.accountRole || 'TENANT_OPERATOR'}
      posture={visibleSnapshot ? 'LIVE' : error ? 'SOURCE_GAPS' : 'SOURCE_REQUIRED'}
      storyMessages={[config.subtitle]}
      tenant={tenantIdentity}
      operator={user || {}}
      actions={{
        liveSyncLabel: loading ? 'SYNCING' : 'LIVE SYNC',
        onLiveSync: refresh,
        isRefreshing: loading,
        primaryActionLabel: 'NEW ACTION',
        onPrimaryAction: () => titleInputRef.current?.focus(),
        primaryDisabled: saving,
      }}
      metrics={[]}
    >
      {workspace}
    </WilsyOSDashboardChrome>
  );
}

// ARTIFACT: client/src/components/os/TenantModuleWorkspace.jsx
// VERSION: v1.4.0-P0-VERIFIED-WORK-CREATION
// AUTHORITY BOUNDARY: EOS admission and CAS remain independently required.
// TENANT POSTURE: Exact authenticated tenant and task owner.
// FAIL-CLOSED POSTURE: Missing receipt/current readback never claims successful change.
// FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
// END OF WILSY OS SOVEREIGN ARTIFACT
