/**
 * TITLE: WILSY OS Sales Source-Owned Daily Execution Workspace
 * VERSION: v4.3.0-P0-ATOMIC-LEAD-INTAKE-ACTION
 * AUTHORITY: Python EOS CRM Lead, work registry, entitlement and IAM.
 * EPITOME: Replace static Sales unavailability with actionable source Leads,
 *          human-owned follow-ups and independent completion readback.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/sales/SalesDashboard.jsx
 * COLLABORATION / OWNERSHIP: EOS Sales lead emitter, CRM My Work and server.
 * CERTIFICATION / UPDATE DATE: 2026-12-04
 * CHANGELOG: v4.3.0-P0-ATOMIC-LEAD-INTAKE-ACTION exposes compact governed lead intake, same-transaction follow-up and readback.
 * HISTORICAL CHANGELOG: v4.2.0-P0-SALES-COMPLETION-IMMUTABLE-EVENT-UI refuses client completion success until immutable source CRM event is independently verified, alongside completed task and queue removal.
 * HISTORICAL CHANGELOG: v4.1.0-P0-OWNER-INDEXED-SELLER-QUEUE demands independently indexed personal CRM work and exact principal+tenant match, instead of displaying tenant-wide inventory.
 * HISTORICAL CHANGELOG: v4.0.0-P0-SALES-LEAD-TO-DAILY-MY-WORK shows genuine source
 *            leads, creates source-bound follow-ups and completes against EOS.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
 * SECURITY / PRIVACY POSTURE: No localStorage, sample leads or inferred totals.
 * TENANT BOUNDARY: EOS authenticates tenant and principal per request.
 * AUTHORITY BOUNDARY: No Sales forecast, quotes, commission or financial action.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS alone executes money.
 */
import React, { useCallback, useEffect, useRef, useState } from 'react';
import {
  readActionableSalesLeads,
  emitSalesLeadFollowUp,
  intakeSalesLeadWithFollowUp,
  readSalesLeadWorkEmission,
  readPersonalSalesWork,
  completeOwnerCommercialWorkItem,
} from '../../services/ownerCommercialWorkspaceService.js';

const ink = '#152544';
const border = '1px solid #d9dfed';
const button = {
  border: '1px solid #6b46b5', borderRadius: 7,
  background: '#eee7fc', color: '#291557',
  padding: '8px 12px', fontWeight: 650, cursor: 'pointer',
};
const safeDate = value => {
  if (!value) return 'No deadline';
  const d = new Date(value);
  return Number.isNaN(d.getTime()) ? 'Invalid source deadline'
    : d.toLocaleString([], { dateStyle: 'medium', timeStyle: 'short' });
};

export default function SalesDashboard() {
  const [source, setSource] = useState(null);
  const [intakeOpen, setIntakeOpen] = useState(false);
  const [draft, setDraft] = useState({
    full_name: '', company_name: '', email: '', phone: '',
    source_channel: 'manual', priority: 'NORMAL', consent_basis: '',
    score: 0, due_at: '',
  });
  const intakeKey = useRef(null);
  const editDraft = (name, value) => {
    intakeKey.current = null;
    setDraft(previous => ({ ...previous, [name]: value }));
  };
  const [loading, setLoading] = useState(true);
  const [acting, setActing] = useState('');
  const [notes, setNotes] = useState({});
  const [error, setError] = useState('');
  const [message, setMessage] = useState('');
  const requestId = useRef(0);

  const refresh = useCallback(async () => {
    const request = ++requestId.current;
    setLoading(true);
    try {
      const [leads, work] = await Promise.all([
        readActionableSalesLeads(), readPersonalSalesWork(),
      ]);
      if (request !== requestId.current) return null;
      if (leads.tenantId !== work.tenantId
        || leads.principalId !== work.principalId) {
        throw new Error('SALES_CRM_TENANT_READBACK_MISMATCH');
      }
      const activeWork = work.items;
      if (activeWork.some(item => item.tenant_id !== leads.tenantId)) {
        throw new Error('SALES_WORK_OWNER_SCOPE_INVALID');
      }
      const value = { leads, work: activeWork };
      setSource(value);
      setError('');
      return value;
    } catch (failure) {
      if (request !== requestId.current) return null;
      setSource(null);
      setError(
        failure?.response?.status === 403
          ? 'Your current tenant or role is not admitted to Sales/CRM work.'
          : 'EOS Sales work sources are not verified. No simulated leads or tasks are displayed.',
      );
      return null;
    } finally {
      if (request === requestId.current) setLoading(false);
    }
  }, []);

  useEffect(() => {
    refresh();
    return () => { requestId.current += 1; };
  }, [refresh]);

  const emit = async lead => {
    if (acting) return;
    setActing(lead.lead_id);
    setError('');
    setMessage('');
    try {
      const created = await emitSalesLeadFollowUp(lead.lead_id);
      const verified = await readSalesLeadWorkEmission(lead.lead_id);
      if (
        verified.work_item_id !== created.work_item_id
        || verified.owner_principal_id !== source?.leads.principalId
        || verified.work_status === 'COMPLETED'
      ) {
        throw new Error('SALES_WORK_SOURCE_READBACK_DIVERGED');
      }
      const next = await refresh();
      if (!next?.work.some(item => item.work_item_id === verified.work_item_id)) {
        throw new Error('SALES_WORK_NOT_IN_PERSONAL_QUEUE');
      }
      setMessage('EOS verified the lead follow-up in your actionable My Work queue.');
    } catch (failure) {
      setError(failure?.message?.startsWith('SALES_') ? failure.message
        : 'EOS did not independently verify the new follow-up. Refresh and review the source.');
    } finally {
      setActing('');
    }
  };

  const createLead = async event => {
    event.preventDefault();
    if (acting) return;
    if (!draft.consent_basis || !draft.due_at) {
      setError('A recorded processing basis and follow-up deadline are required.');
      return;
    }
    const date = new Date(draft.due_at);
    if (Number.isNaN(date.getTime())) {
      setError('Choose a valid deadline.');
      return;
    }
    if (!intakeKey.current) intakeKey.current = globalThis.crypto?.randomUUID?.();
    if (!intakeKey.current) {
      setError('Secure idempotency is unavailable. No lead was submitted.');
      return;
    }
    setActing('intake');
    setError('');
    setMessage('');
    try {
      const receipt = await intakeSalesLeadWithFollowUp(
        { ...draft, due_at: date.toISOString() }, intakeKey.current,
      );
      const verified = await readSalesLeadWorkEmission(receipt.lead_id);
      if (receipt.work_item_id !== verified.work_item_id
        || verified.owner_principal_id !== source?.leads.principalId
        || verified.work_status !== 'OPEN') {
        throw new Error('SALES_INTAKE_SOURCE_READBACK_DIVERGED');
      }
      const next = await refresh();
      if (!next?.work.some(item => item.work_item_id === verified.work_item_id)) {
        throw new Error('SALES_INTAKE_NOT_IN_MY_WORK');
      }
      intakeKey.current = null;
      setDraft({
        full_name: '', company_name: '', email: '', phone: '',
        source_channel: 'manual', priority: 'NORMAL', consent_basis: '',
        score: 0, due_at: '',
      });
      setIntakeOpen(false);
      setMessage('EOS verified the new lead and assigned follow-up in My Work.');
    } catch (failure) {
      setError(failure?.response?.status === 403
        ? 'Both CRM lead-create and work-create permissions are required.'
        : failure?.message?.startsWith('SALES_') ? failure.message
        : 'EOS could not verify intake and follow-up together. Retry the unchanged draft.');
    } finally {
      setActing('');
    }
  };

  const complete = async work => {
    const note = notes[work.work_item_id]?.trim();
    if (!note || note.length < 8 || acting) {
      setError('Record a specific outcome of at least 8 characters before completing work.');
      return;
    }
    setActing(work.work_item_id);
    setError('');
    setMessage('');
    try {
      await completeOwnerCommercialWorkItem(work.work_item_id, note);
      const verified = await readSalesLeadWorkEmission(work.source_id);
      if (
        verified.work_item_id !== work.work_item_id
        || verified.work_status !== 'COMPLETED'
        || verified.completion_note_present !== true
        || verified.completion_audit_verified !== true
      ) {
        throw new Error('SALES_WORK_COMPLETION_UNVERIFIED');
      }
      const next = await refresh();
      if (!next || next.work.some(item => item.work_item_id === work.work_item_id)) {
        throw new Error('SALES_WORK_COMPLETION_QUEUE_NOT_RECONCILED');
      }
      setNotes(previous => ({ ...previous, [work.work_item_id]: '' }));
      setMessage('EOS verified the completed follow-up and removed it from the active queue.');
    } catch (failure) {
      setError(failure?.message?.startsWith('SALES_') ? failure.message
        : 'Completion cannot be certified until EOS work and source audit agree.');
    } finally {
      setActing('');
    }
  };

  const actionableLeads = source?.leads.items || [];
  const workItems = source?.work || [];
  const isBusy = loading || Boolean(acting);

  return (
    <main aria-label="Sales daily execution" style={{
      background: '#f6f8fc', minHeight: '70vh', color: ink, padding: 'clamp(16px, 3vw, 30px)',
    }}>
      <header style={{ display: 'flex', justifyContent: 'space-between', gap: 16,
        alignItems: 'center', flexWrap: 'wrap', marginBottom: 16 }}>
        <div>
          <p style={{ margin: 0, fontSize: 12, color: '#576781' }}>SALES / VERIFIED EOS ACTIONS</p>
          <h1 style={{ fontSize: 24, margin: '4px 0 6px' }}>Daily sales work</h1>
          <p style={{ margin: 0, color: '#465875', fontSize: 14 }}>
            Own the next action, record an outcome, and verify completion.
          </p>
        </div>
        <button type="button" onClick={refresh} disabled={isBusy} style={button}>Refresh EOS</button>
      </header>

      {error && <p role="alert" style={{ color: '#a3222e', fontWeight: 600 }}>{error}</p>}
      {message && <p role="status" style={{ color: '#17663c', fontWeight: 600 }}>{message}</p>}
      {loading && <p role="status">Reading authorized Sales and CRM source work…</p>}

      {!loading && source && (
        <div style={{ display: 'grid', gap: 16 }}>
          <section aria-labelledby="sales-intake" style={{
            background: '#fff', border, borderRadius: 10, padding: 16,
          }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 12, flexWrap: 'wrap', justifyContent: 'space-between' }}>
              <div>
                <h2 id="sales-intake" style={{ margin: 0, fontSize: 18 }}>New lead and follow-up</h2>
                <p style={{ margin: '4px 0 0', color: '#465875', fontSize: 13 }}>One governed CRM transaction, one personal next action.</p>
              </div>
              <button type="button" style={button} disabled={isBusy}
                aria-expanded={intakeOpen} aria-controls="sales-intake-fields"
                onClick={() => setIntakeOpen(value => !value)}>
                {intakeOpen ? 'Close intake' : 'Register lead'}
              </button>
            </div>
            {intakeOpen && <form id="sales-intake-fields" onSubmit={createLead} style={{
              marginTop: 12, display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(210px, 1fr))', gap: 12,
            }}>
              {[
                ['full_name', 'Contact name', 'text'],
                ['company_name', 'Company', 'text'],
                ['email', 'Email address', 'email'],
                ['phone', 'Telephone (optional)', 'tel'],
              ].map(([name, caption, type]) => (
                <label key={name} style={{ display: 'grid', gap: 5, fontSize: 13 }}>
                  {caption}
                  <input type={type} value={draft[name]} required={name !== 'phone'}
                    disabled={isBusy} maxLength={name === 'email' ? 320 : 240}
                    onChange={event => editDraft(name, event.target.value)}
                    style={{ border, borderRadius: 7, padding: 10, font: 'inherit' }} />
                </label>
              ))}
              {[
                ['source_channel', 'Lead source', ['manual','website','email','referral','campaign','import','api']],
                ['priority', 'Priority', ['LOW','NORMAL','HIGH','URGENT']],
                ['consent_basis', 'Recorded processing basis', ['CONSENT','LEGITIMATE_INTEREST','CONTRACT','LEGAL_OBLIGATION']],
              ].map(([name, caption, options]) => (
                <label key={name} style={{ display: 'grid', gap: 5, fontSize: 13 }}>
                  {caption}
                  <select value={draft[name]} required disabled={isBusy}
                    onChange={event => editDraft(name, event.target.value)}
                    style={{ border, borderRadius: 7, padding: 10, font: 'inherit' }}>
                    {name === 'consent_basis' && <option value="">Select verified basis</option>}
                    {options.map(option => <option key={option} value={option}>{option.replaceAll('_', ' ')}</option>)}
                  </select>
                </label>
              ))}
              <label style={{ display: 'grid', gap: 5, fontSize: 13 }}>
                Follow-up deadline
                <input type="datetime-local" required value={draft.due_at} disabled={isBusy}
                  onChange={event => editDraft('due_at', event.target.value)}
                  style={{ border, borderRadius: 7, padding: 10, font: 'inherit' }} />
              </label>
              <div style={{ gridColumn: '1 / -1', display: 'flex', justifyContent: 'flex-end' }}>
                <button type="submit" disabled={isBusy} style={button}>Create and verify follow-up</button>
              </div>
            </form>}
          </section>
          <section aria-labelledby="sales-active-work" style={{
            background: '#fff', border, borderRadius: 10, padding: 16,
          }}>
            <h2 id="sales-active-work" style={{ fontSize: 18, margin: '0 0 6px' }}>
              My follow-ups ({workItems.length})
            </h2>
            {!workItems.length && <p style={{ color: '#5b6680' }}>No actionable follow-ups in your current EOS owner queue.</p>}
            {workItems.map(item => (
              <article key={item.work_item_id} style={{ padding: '12px 0', borderTop: border }}>
                <div style={{ display: 'flex', justifyContent: 'space-between',
                  gap: 12, flexWrap: 'wrap' }}>
                  <div>
                    <strong>{item.title}</strong>
                    <p style={{ margin: '4px 0', color: '#5b6680', fontSize: 13 }}>
                      {item.priority} · {safeDate(item.due_at)} · {item.status}
                    </p>
                  </div>
                  <span style={{ fontSize: 12, color: item.is_overdue ? '#a3222e' : '#385277' }}>
                    {item.is_overdue ? 'Overdue · act now' : item.is_due_today ? 'Due today' : 'Scheduled'}
                  </span>
                </div>
                <label htmlFor={`outcome-${item.work_item_id}`} style={{
                  fontSize: 13, display: 'block', margin: '8px 0 4px',
                }}>Recorded customer action and outcome</label>
                <textarea id={`outcome-${item.work_item_id}`}
                  value={notes[item.work_item_id] || ''}
                  onChange={event => setNotes(previous => ({
                    ...previous, [item.work_item_id]: event.target.value,
                  }))}
                  rows={2} maxLength={1000} disabled={isBusy}
                  style={{ width: '100%', boxSizing: 'border-box', border,
                    borderRadius: 7, padding: 10, font: 'inherit' }}
                />
                <button type="button" style={button} disabled={isBusy}
                  onClick={() => complete(item)}>
                  Verify and complete in EOS
                </button>
              </article>
            ))}
          </section>

          <section aria-labelledby="sales-lead-work" style={{
            background: '#fff', border, borderRadius: 10, padding: 16,
          }}>
            <h2 id="sales-lead-work" style={{ fontSize: 18, margin: '0 0 6px' }}>
              Leads requiring an action ({actionableLeads.length})
            </h2>
            {!actionableLeads.length && <p style={{ color: '#5b6680' }}>
              No due, owner-assigned NEW or PROSPECTING leads in the current source.
              A lead must be registered through the governed CRM intake first.
            </p>}
            {actionableLeads.map(lead => (
              <div key={lead.lead_id} style={{ display: 'flex', padding: '12px 0',
                borderTop: border, justifyContent: 'space-between',
                gap: 12, alignItems: 'center', flexWrap: 'wrap' }}>
                <div>
                  <strong>{lead.company_name}</strong>
                  <p style={{ margin: '4px 0', color: '#5b6680', fontSize: 13 }}>
                    {lead.status} · {lead.priority} · {safeDate(lead.due_at)}
                  </p>
                </div>
                <button type="button" style={button}
                  disabled={isBusy || lead.emitted}
                  onClick={() => emit(lead)}>
                  {lead.emitted ? 'Source work emitted' : 'Create my follow-up'}
                </button>
              </div>
            ))}
            {source.leads.hasMore && <p style={{ fontSize: 13, color: '#5b6680' }}>
              More source leads exist. The current worklist is bounded; refine in CRM.
            </p>}
          </section>
          <p style={{ margin: 0, fontSize: 13, color: '#5b6680' }}>
            Forecasts, discounts, quotes, orders and commissions require separate governed EOS sources.
            No synthetic pipeline numbers or financial execution are shown here.
          </p>
        </div>
      )}
    </main>
  );
}
/*
 * ARTIFACT: client/src/components/sales/SalesDashboard.jsx
 * VERSION: v4.3.0-P0-ATOMIC-LEAD-INTAKE-ACTION
 * AUTHORITY BOUNDARY: Source-only Sales actions; no inferred CRM/Sales role.
 * TENANT POSTURE: Server-derived tenant and principal; no browser fallback.
 * FAIL-CLOSED POSTURE: Missing EOS source renders unavailable, not zero-success.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */