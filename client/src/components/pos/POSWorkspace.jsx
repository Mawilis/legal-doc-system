/**
 * TITLE: WILSY OS Authenticated Point of Sale Workspace
 * VERSION: v1.9.10
 * AUTHORITY: POS API and tenant IAM remain authoritative; this component is presentation only.
 * EPITOME: Render the WILSY POS retail-operations workspace with source-backed, accessible status text.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/pos/POSWorkspace.jsx
 * COLLABORATION / OWNERSHIP: POS workspace, authenticated API client and EOS POS command router.
 * CERTIFICATION / UPDATE DATE: 2026-12-19
 * CHANGELOG: v1.10.2-RETAIL-OPERATIONS-LANGUAGE removes cashier-only user-facing labels in favour of POS operator and shift language; POS version v1.9.10 and all EOS command boundaries remain unchanged.
 * CHANGELOG: v1.10.1-RETAIL-OPERATIONS-PRESENTATION uses product-wide retail operations language for operator and procurement views while preserving the authenticated POS role and command boundaries.
 * CHANGELOG: v1.10.0-HQ-CASHIER-TASK-NAV embeds POS as a compact, high-contrast task workspace with focused cashier sub-navigation; EOS location, entitlement and command authority remain unchanged. v1.9.10 makes cashier panels readable with an explicit foreground colour against the surface background. v1.9.0-POS-READBACK-SEMANTICS-AND-INTEGER-GATES separates read-only EOS retrieval from persisted-command success, validates all sale/return quantities and minor-unit amounts as safe integers at UI and handler boundaries, and removes unused currency state. v1.8.0-POS-FINANCIAL-EXECUTION-CONTROLS-REMOVED removes payment and refund execution controls from the cashier workspace; POS records tender/refund intent only and execution remains an independently authorized Kennel EOS operation. v1.7.0-POS-ACCESSIBLE-FORMAT-CORRECTIONS gives the return quantity field a distinct accessible name and uses a stable ISO currency display locale so three-decimal currencies retain their fractional minor-unit display. v1.6.1-NORMALIZED-GS1-BARCODE-INPUT trims scanner whitespace before product sale and inventory read requests. v1.6.0-GS1-BARCODE-CASHIER-LOOKUP accepts tenant product IDs or GS1 barcodes.
 * COMPLIANCE: AGENTS.md §16E; WILSY-OS-SEMANTIC-STATUS-COLOUR-MANDATE.md; WCAG 2.2 AA; POPIA section 19; GDPR Article 32.
 * SECURITY / PRIVACY POSTURE: Tenant and principal identity are never supplied by the browser; every command is re-authorized by EOS.
 * TENANT BOUNDARY: Assigned locations are server-projected and revalidated on every command.
 * AUTHORITY BOUNDARY: No browser role, tenant, location assignment or permission grant is created.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively owns payment execution and settlement.
 */

import React, { useCallback, useContext, useEffect, useState } from 'react';
import AuthContext from '../../contexts/authContext.jsx';
import api from '../../services/api.js';

const fieldStyle = { width: '100%', minWidth: 0, padding: '0.65rem 0.75rem', border: '1px solid #cbd5e1', borderRadius: 8, background: '#fff', color: '#142b49', fontSize: 14, lineHeight: 1.35 };
const panelStyle = { border: '1px solid #d8e1f1', borderRadius: 12, padding: 16, background: '#fff', color: '#142b49', minWidth: 0, boxShadow: '0 1px 2px rgba(15, 23, 42, .05)' };
const buttonStyle = { border: 0, borderRadius: 8, padding: '0.7rem 1rem', background: 'var(--primary, #173b67)', color: '#fff', fontWeight: 650, cursor: 'pointer' };
const newId = (prefix) => `${prefix}_${globalThis.crypto?.randomUUID?.() || `${Date.now()}_${Math.random().toString(16).slice(2)}`}`;
const isWholeNumberAtLeast = (value, minimum) => value !== '' && Number.isSafeInteger(Number(value)) && Number(value) >= minimum;
const money = (minor, currency = 'ZAR') => {
  const formatter = new Intl.NumberFormat('en', { style: 'currency', currency });
  const fractionDigits = formatter.resolvedOptions().maximumFractionDigits;
  return formatter.format(Number(minor || 0) / (10 ** fractionDigits));
};
const statusTextColor = {
  success: 'var(--wilsy-status-success-text, #166534)',
  attention: 'var(--wilsy-status-attention-text, #854d0e)',
  error: 'var(--wilsy-status-danger-text, #991b1b)',
  progress: 'var(--wilsy-status-progress-text, #1d4ed8)',
  info: 'var(--wilsy-status-neutral-text, #334155)',
};
const statusLabel = {
  success: 'Recorded',
  attention: 'Action needed',
  error: 'Blocked',
  progress: 'In progress',
  info: 'Workspace guidance',
};

function Field({ label, value, onChange, type = 'text', ...props }) {
  return <label style={{ display: 'grid', gap: 6, fontSize: 13, fontWeight: 650, color: '#142b49', lineHeight: 1.35 }}>
    {label}<input {...props} type={type} value={value} onChange={(event) => onChange(event.target.value)} style={fieldStyle} />
  </label>;
}

export default function POSWorkspace() {
  const auth = useContext(AuthContext);
  const userRole = auth?.userRole || auth?.user?.role || null;
  const roleHeading = userRole === 'tenant_owner' || userRole === 'owner'
    ? 'Business owner operations · Source-authorized by EOS'
    : userRole === 'tenant_pos_operator' || userRole === 'pos_operator'
      ? 'Retail operations · Source-authorized by EOS'
      : userRole === 'tenant_pos_procurement_operator'
        ? 'Retail operations · Procurement & inventory · Source-authorized by EOS'
        : 'Retail operations · Source-authorized by EOS';
  const [activeView, setActiveView] = useState(() => ['tenant_owner', 'owner'].includes(userRole) ? 'overview' : 'sale');
  const [locationId, setLocationId] = useState('');
  const [assignedLocations, setAssignedLocations] = useState([]);
  const [locationsLoading, setLocationsLoading] = useState(true);
  const [saleId, setSaleId] = useState(() => newId('sale'));
  const [cartLines, setCartLines] = useState([]);
  const [saleRecorded, setSaleRecorded] = useState(false);
  const [productId, setProductId] = useState('');
  const [quantity, setQuantity] = useState('1');
  const [sale, setSale] = useState(null);
  const [inventoryPosition, setInventoryPosition] = useState(null);
  const [commercialSummary, setCommercialSummary] = useState(null);
  const [summaryLoading, setSummaryLoading] = useState(false);
  const [tenderType, setTenderType] = useState('CARD');
  const [tenderAmount, setTenderAmount] = useState('');
  const [tenderEvidenceId, setTenderEvidenceId] = useState('');
  const [cashReceived, setCashReceived] = useState('');
  const [returnSku, setReturnSku] = useState('');
  const [returnQuantity, setReturnQuantity] = useState('1');
  const [returnReason, setReturnReason] = useState('');
  const [refundAmount, setRefundAmount] = useState('');
  const [refundIntentId, setRefundIntentId] = useState('');
  const [refundBasis, setRefundBasis] = useState('');
  const [shiftId, setShiftId] = useState('');
  const [shift, setShift] = useState(null);
  const [openingFloat, setOpeningFloat] = useState('0');
  const [closingCount, setClosingCount] = useState('');
  const [cashEvidenceId, setCashEvidenceId] = useState('');
  const [shiftLookupId, setShiftLookupId] = useState('');
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState({ kind: 'progress', text: 'Resolving assigned locations from EOS.' });

  useEffect(() => {
    let active = true;
    api.get('/pos/locations').then((response) => {
      if (!active) return;
      const locations = Array.isArray(response.data?.locations) ? response.data.locations : [];
      setAssignedLocations(locations);
      setLocationId((current) => locations.some((item) => item.location_id === current)
        ? current : locations[0]?.location_id || '');
      setNotice(locations.length
        ? { kind: 'info', text: 'Your current assigned locations were resolved by EOS. Each operation revalidates this authority.' }
        : { kind: 'attention', text: 'No active POS location assignment — ask your tenant owner to assign a location.' });
    }).catch((error) => {
      if (!active) return;
      const code = error?.response?.data?.detail || error?.message || 'POS_LOCATION_LIST_UNAVAILABLE';
      setNotice({ kind: 'error', text: String(code) });
      setAssignedLocations([]);
    }).finally(() => {
      if (active) setLocationsLoading(false);
    });
    return () => { active = false; };
  }, []);

  const request = useCallback(async (method, path, body, commandKey) => {
    const key = commandKey || newId('poscmd');
    const response = method === 'get'
      ? await api.get(path)
      : await api.post(path, body, { headers: { 'Idempotency-Key': key } });
    return response.data;
  }, []);

  const run = useCallback(async (operation, { responseKind = 'success', responseText = 'Command persisted by EOS. POS does not assert financial execution or settlement.' } = {}) => {
    if (!locationId.trim()) {
      setNotice({ kind: 'attention', text: 'Choose an active location assigned to your authenticated account.' });
      return;
    }
    setBusy(true);
    try {
      const result = await operation();
      if (result?.sale) setSale(result);
      else if (result?.tenant_id && result?.sale_id) setSale({ sale: result, commercial_evidence: [] });
      if (result?.execution_truth) {
        setNotice({ kind: 'progress', text: 'Execution evidence was returned; settlement and paid state are not established.' });
      } else {
        setNotice({ kind: responseKind, text: responseText });
      }
    } catch (error) {
      const code = error?.response?.data?.detail || error?.message || 'POS_COMMAND_UNAVAILABLE';
      setNotice({ kind: 'error', text: String(code) });
    } finally {
      setBusy(false);
    }
  }, [locationId]);

  const base = `/pos/locations/${encodeURIComponent(locationId.trim())}`;
  const currentSale = sale?.sale;
  const activeShift = shift?.status === 'OPEN' ? shift : null;
  const shiftExpected = Number(shift?.expected_drawer_balance_minor ?? 0);
  const shiftVariance = shift?.closing_variance_minor;
  const openShift = () => run(async () => {
    if (!isWholeNumberAtLeast(openingFloat, 0)) throw new Error('POS_OPENING_FLOAT_MUST_BE_A_NON_NEGATIVE_SAFE_INTEGER');
    const id = shiftId.trim() || newId('shift');
    setShiftId(id);
    const result = await request('post', `${base}/shifts`, {
      shift_id: id, opening_float_minor: Number(openingFloat),
    }, `shift-open:${id}`);
    setShift(result);
    return result;
  });
  const loadShift = () => run(async () => {
    const id = shiftLookupId.trim() || shiftId.trim();
    if (!id) throw new Error('POS_SHIFT_REFERENCE_REQUIRED');
    const result = await request('get', `${base}/shifts/${encodeURIComponent(id)}`);
    setShift(result);
    setShiftId(result.shift_id);
    return result;
  }, { responseKind: 'info', responseText: 'Shift source retrieved from EOS. Retrieval does not change the shift.' });
  const loadInventory = () => run(async () => {
    const id = productId.trim();
    if (!id) throw new Error('POS_RETAIL_PRODUCT_ID_REQUIRED');
    const result = await request('get', `${base}/inventory/${encodeURIComponent(id)}`);
    setInventoryPosition(result);
    return result;
  }, { responseKind: 'info', responseText: 'Inventory source retrieved from EOS. No stock movement was recorded.' });
  const closeShift = () => run(async () => {
    const id = shift?.shift_id;
    if (!id || !activeShift) throw new Error('POS_SHIFT_NOT_OPEN');
    if (!isWholeNumberAtLeast(closingCount, 0)) throw new Error('POS_CLOSING_COUNT_MUST_BE_A_NON_NEGATIVE_SAFE_INTEGER');
    const result = await request('post', `${base}/shifts/${encodeURIComponent(id)}/close`, {
      closing_counted_cash_minor: Number(closingCount),
    }, `shift-close:${id}`);
    setShift(result);
    return result;
  });
  const attachShiftCashEvidence = (evidenceId) => run(async () => {
    if (!activeShift || !saleId.trim()) throw new Error('POS_SHIFT_AND_SALE_REQUIRED');
    const result = await request('post', `${base}/shifts/${encodeURIComponent(activeShift.shift_id)}/cash-evidence`, {
      sale_id: saleId.trim(), evidence_id: evidenceId,
    }, `shift-cash:${activeShift.shift_id}:${evidenceId}`);
    setShift(result);
    return result;
  });

  const loadCommercialSummary = useCallback(async () => {
    if (!locationId) return;
    setSummaryLoading(true);
    try {
      const result = await request('get', `/pos/locations/${encodeURIComponent(locationId)}/commercial-summary`);
      if (result?.authority?.source !== 'PYTHON_EOS_POS_SALE_REGISTRY' || result?.authority?.financial_execution !== false) {
        throw new Error('POS_COMMERCIAL_SUMMARY_UNVERIFIED');
      }
      setCommercialSummary(result);
    } catch (error) {
      setCommercialSummary({ error: String(error?.response?.data?.detail || error?.message || 'POS_COMMERCIAL_SUMMARY_UNAVAILABLE') });
    } finally { setSummaryLoading(false); }
  }, [locationId, request]);

  useEffect(() => {
    if (activeView === 'overview' && locationId) void loadCommercialSummary();
  }, [activeView, locationId, loadCommercialSummary]);

  const posViews = [
    { id: 'overview', label: 'Business overview' },
    { id: 'sale', label: 'Checkout' },
    { id: 'shift', label: 'Shift & cash-up' },
    { id: 'lookup', label: 'Sale lookup' },
    { id: 'evidence', label: 'Tender & cash evidence' },
    { id: 'returns', label: 'Returns & refunds' },
  ];

  return <section data-pos-workspace="true" style={{ display: 'grid', gap: 12, padding: 'clamp(12px, 1.8vw, 20px)', maxWidth: 1320, margin: '0 auto', color: '#142b49', background: '#f5f7fc', minWidth: 0 }}>
    <style>{`
      [data-pos-workspace="true"] { color:#142b49 !important; }
      [data-pos-workspace="true"] header h1 { color:#102a4c !important; -webkit-text-fill-color:#102a4c !important; opacity:1 !important; text-shadow:none !important; }
      [data-pos-workspace="true"] .pos-sale-actions { display:inline-flex; flex-wrap:nowrap; align-items:stretch; gap:0; margin-top:12px; border:1px solid #173b67; border-radius:8px; overflow:hidden; }
      [data-pos-workspace="true"] .pos-sale-actions button { min-height:42px; margin:0 !important; border-radius:0 !important; box-shadow:none !important; }
      [data-pos-workspace="true"] .pos-sale-actions button + button { border-left:1px solid rgba(255,255,255,.45) !important; }
      [data-pos-workspace="true"] .pos-cart-lines { width:100%; border-collapse:collapse; margin-top:12px; font-size:13px; }
      [data-pos-workspace="true"] .pos-cart-lines th,[data-pos-workspace="true"] .pos-cart-lines td { padding:9px 10px; border-bottom:1px solid #e2e8f0; text-align:left; }
      [data-pos-workspace="true"] .pos-cart-lines th { color:#334155; background:#f8fafc; }
      [data-pos-workspace="true"] ::selection { background:#173b67 !important; color:#ffffff !important; -webkit-text-fill-color:#ffffff !important; text-shadow:none !important; }
      [data-pos-workspace="true"] [role="status"][data-pos-status-surface="light"][data-semantic-status="success"] { color:var(--wilsy-status-success-text, #166534) !important; }
      [data-pos-workspace="true"] [role="status"][data-pos-status-surface="light"][data-semantic-status="attention"] { color:var(--wilsy-status-attention-text, #854d0e) !important; }
      [data-pos-workspace="true"] [role="status"][data-pos-status-surface="light"][data-semantic-status="error"] { color:var(--wilsy-status-danger-text, #991b1b) !important; }
      [data-pos-workspace="true"] [role="status"][data-pos-status-surface="light"][data-semantic-status="progress"] { color:var(--wilsy-status-progress-text, #1d4ed8) !important; }
      [data-pos-workspace="true"] [role="status"][data-pos-status-surface="light"][data-semantic-status="info"] { color:var(--wilsy-status-neutral-text, #334155) !important; }
      [data-pos-workspace="true"] [role="status"][data-pos-status-surface="dark"][data-semantic-status="success"] { color:var(--wilsy-status-success-text-inverse, #86efac) !important; }
      [data-pos-workspace="true"] [role="status"][data-pos-status-surface="dark"][data-semantic-status="attention"] { color:var(--wilsy-status-attention-text-inverse, #fcd34d) !important; }
      [data-pos-workspace="true"] [role="status"][data-pos-status-surface="dark"][data-semantic-status="error"] { color:var(--wilsy-status-danger-text-inverse, #fca5a5) !important; }
      [data-pos-workspace="true"] [role="status"][data-pos-status-surface="dark"][data-semantic-status="progress"] { color:var(--wilsy-status-progress-text-inverse, #93c5fd) !important; }
      [data-pos-workspace="true"] [role="status"][data-pos-status-surface="dark"][data-semantic-status="info"] { color:var(--wilsy-status-neutral-text-inverse, #e2e8f0) !important; }
      [data-pos-workspace="true"] :is(h1,h2,h3,label,strong,small,p,span,li) { text-transform:none !important; letter-spacing:normal !important; text-shadow:none !important; }
      [data-pos-workspace="true"] label { color:#142b49 !important; -webkit-text-fill-color:#142b49 !important; font-size:13px !important; font-weight:650 !important; opacity:1 !important; }
      [data-pos-workspace="true"] h2 { color:#142b49 !important; -webkit-text-fill-color:#142b49 !important; font-size:17px !important; font-weight:700 !important; }
      [data-pos-workspace="true"] p,[data-pos-workspace="true"] small,[data-pos-workspace="true"] li { color:#475569; -webkit-text-fill-color:#475569; opacity:1 !important; }
      [data-pos-workspace="true"] input,[data-pos-workspace="true"] select { color:#142b49 !important; -webkit-text-fill-color:#142b49 !important; background:#fff !important; font-size:14px !important; }
      [data-pos-workspace="true"] button:focus-visible,[data-pos-workspace="true"] input:focus-visible,[data-pos-workspace="true"] select:focus-visible { outline:3px solid #2563eb !important; outline-offset:2px !important; }
      [data-pos-workspace="true"] [hidden] { display:none !important; }
      @media (max-width:640px) { [data-pos-workspace="true"] nav[role="tablist"] { display:grid !important; grid-template-columns:repeat(2,minmax(0,1fr)); } [data-pos-workspace="true"] nav[role="tablist"] button { width:100%; } }
    `}</style>
    <header style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', justifyContent: 'space-between', gap: 12, padding: '2px 0 8px' }}>
      <div>
        <p style={{ margin: 0, fontSize: 11, fontWeight: 700, color: '#475569', letterSpacing: '.04em' }}>HEADQUARTERS / POINT OF SALE</p>
        <h1 style={{ margin: '3px 0', fontSize: 'clamp(22px, 2vw, 28px)', lineHeight: 1.2, color: '#102a4c' }}>Point of Sale</h1>
        <p style={{ margin: 0, fontSize: 13, color: '#475569' }}>{roleHeading}</p>
      </div>
      <div style={{ width: 'min(100%, 320px)' }}>
        <label style={{ display: 'grid', gap: 5, fontSize: 13, fontWeight: 650, color: '#142b49', minWidth: 'min(100%, 260px)' }}>
          Assigned location
          <select aria-label="Assigned location" value={locationId} onChange={(event) => setLocationId(event.target.value)} disabled={locationsLoading || assignedLocations.length === 0} style={fieldStyle}>
            <option value="">{locationsLoading ? 'Loading assigned locations…' : 'No active assigned locations'}</option>
            {assignedLocations.map((item) => <option key={item.location_id} value={item.location_id}>{item.location_id}</option>)}
          </select>
        </label>
        <small style={{ display: 'block', marginTop: 4, color: '#475569', fontSize: 11 }}>Assigned by the authenticated EOS registry.</small>
      </div>
    </header>

    <nav aria-label="POS work areas" role="tablist" style={{ display: 'flex', flexWrap: 'wrap', gap: 6, padding: 5, border: '1px solid #d8e1f1', borderRadius: 10, background: '#eaf0f8' }}>
      {posViews.map((view) => <button key={view.id} id={`pos-tab-${view.id}`} type="button" role="tab" aria-selected={activeView === view.id} aria-controls={`pos-panel-${view.id}`} onClick={() => setActiveView(view.id)} style={{ minHeight: 38, padding: '8px 13px', borderRadius: 7, border: activeView === view.id ? '1px solid #173b67' : '1px solid transparent', background: activeView === view.id ? '#173b67' : 'transparent', color: activeView === view.id ? '#fff' : '#173b67', fontWeight: 700, fontSize: 12, cursor: 'pointer' }}>{view.label}</button>)}
    </nav>

    <p role="status" aria-live="polite" data-semantic-status={notice.kind} data-pos-status-surface="light" style={{ margin: 0, padding: '9px 12px', borderRadius: 8, border: '1px solid #d8e1f1', background: '#fff', fontSize: 13, lineHeight: 1.4, color: statusTextColor[notice.kind] || statusTextColor.info }}>
      <strong>{statusLabel[notice.kind] || statusLabel.info}</strong>
      <span> — {notice.text}</span>
    </p>

    <section id="pos-panel-overview" role="tabpanel" aria-labelledby="pos-tab-overview" hidden={activeView !== 'overview'} style={panelStyle}>
      <div style={{display:'flex',alignItems:'center',justifyContent:'space-between',gap:10,flexWrap:'wrap'}}>
        <div><h2 style={{marginTop:0,marginBottom:4}}>Business activity</h2><p style={{margin:0,fontSize:13}}>Commercial sales recorded for this assigned location. These are sale-state counts, not revenue, collections or settlement.</p></div>
        <button type="button" disabled={summaryLoading || !locationId} style={buttonStyle} onClick={loadCommercialSummary}>{summaryLoading?'Refreshing…':'Refresh overview'}</button>
      </div>
      {commercialSummary?.error ? <p role="status" data-semantic-status="error" style={{color:statusTextColor.error}}>{commercialSummary.error}</p>
        : commercialSummary?.counts ? <>
          <div style={{display:'grid',gridTemplateColumns:'repeat(auto-fit,minmax(min(100%,150px),1fr))',gap:10,marginTop:14}}>
            {[
              ['Total sales records',commercialSummary.counts.total],
              ['Completed commercial',commercialSummary.counts.COMPLETED_COMMERCIAL],
              ['Open',commercialSummary.counts.OPEN],
              ['Draft',commercialSummary.counts.DRAFT],
              ['Voided',commercialSummary.counts.VOIDED],
            ].map(([label,value])=><div key={label} style={{padding:14,border:'1px solid #d8e1f1',borderRadius:9,background:'#f8fafc'}}><div style={{fontSize:12,color:'#475569'}}>{label}</div><div style={{fontSize:26,fontWeight:800,color:'#142b49',marginTop:4}}>{Number.isSafeInteger(value)?value:'—'}</div></div>)}
          </div>
          <p style={{fontSize:12,color:'#475569',marginBottom:0}}>Source: authenticated Python EOS POS sale registry · Read-only snapshot · Financial execution and settlement are not asserted.</p>
        </> : <p role="status" style={{fontSize:13,color:'#475569'}}>{summaryLoading?'Loading source-backed business activity…':'Select an assigned location to load business activity.'}</p>}
    </section>

    <section id="pos-panel-shift" role="tabpanel" aria-labelledby="pos-tab-shift" hidden={activeView !== 'shift'} style={panelStyle}>
      <h2 id="cashier-shift-heading" style={{ marginTop: 0 }}>Shift &amp; cash-up</h2>
      <p style={{ marginTop: 0, opacity: .72 }}>One POS operator, one assigned shop and one auditable drawer record. This is a physical cash count—not bank reconciliation or payment settlement.</p>
      {!activeShift ? <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(min(100%, 220px), 1fr))', gap: 12 }}>
        <Field label="New shift reference" value={shiftId} onChange={setShiftId} placeholder="Generated if blank" />
        <Field label="Opening float (minor units)" type="number" min="0" step="1" value={openingFloat} onChange={setOpeningFloat} />
        <button type="button" disabled={busy || locationsLoading || !locationId || !isWholeNumberAtLeast(openingFloat, 0)} style={buttonStyle} onClick={openShift}>Open shift</button>
      </div> : <div style={{ display: 'grid', gap: 8 }}>
        <strong>Active shift: {activeShift.shift_id}</strong>
        <span>POS operator: authenticated operator · Shop: {locationId} · Opened: {activeShift.opened_at}</span>
        <span>Opening float: {money(activeShift.opening_float_minor, activeShift.currency)}</span>
        <span>Expected drawer balance: <strong>{money(shiftExpected, activeShift.currency)}</strong></span>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(min(100%, 220px), 1fr))', gap: 12 }}>
          <Field label="Closing counted cash (minor units)" type="number" min="0" step="1" value={closingCount} onChange={setClosingCount} />
          <button type="button" disabled={busy || !isWholeNumberAtLeast(closingCount, 0)} style={buttonStyle} onClick={closeShift}>Close shift &amp; record cash-up</button>
        </div>
        <p style={{ margin: 0, fontSize: 12, opacity: .72 }}>Only verified cash retained after change is included. Card, bank, wallet and refund intents are excluded.</p>
      </div>}
      <div style={{ borderTop: '1px solid var(--border, #dbe2ea)', marginTop: 14, paddingTop: 12, display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(min(100%, 220px), 1fr))', gap: 12 }}>
        <Field label="Retrieve shift by reference" value={shiftLookupId} onChange={setShiftLookupId} placeholder="Open or closed shift ID" />
        <button type="button" disabled={busy || !locationId || !(shiftLookupId.trim() || shiftId.trim())} style={buttonStyle} onClick={loadShift}>Retrieve shift &amp; closeout</button>
      </div>
      {shift ? <div style={{ marginTop: 14, borderTop: '1px solid var(--border, #dbe2ea)', paddingTop: 12 }}>
        <strong>{shift.status === 'CLOSED' ? 'Closed shift — read-only closeout' : 'Open shift record'}</strong>
        <p style={{ margin: '6px 0' }}>Shift {shift.shift_id} · {shift.cashier_principal_id} · {shift.location_id}</p>
        <p style={{ margin: '6px 0' }}>Expected drawer: {money(shift.expected_drawer_balance_minor, shift.currency)}</p>
        {shift.status === 'CLOSED' ? <>
          <p style={{ margin: '6px 0' }}>Counted cash: {money(shift.closing_counted_cash_minor, shift.currency)}</p>
          <p style={{ margin: '6px 0' }}>Variance: <strong>{money(shiftVariance, shift.currency)}</strong> ({Number(shiftVariance) < 0 ? 'short' : Number(shiftVariance) > 0 ? 'over' : 'balanced'})</p>
          <p style={{ margin: '6px 0' }}>Closed: {shift.closed_at} · By: {shift.closed_by_principal_id}</p>
          <p style={{ margin: '6px 0', fontSize: 12, overflowWrap: 'anywhere' }}>Cash-up fingerprint: {shift.cash_up_fingerprint}</p>
        </> : <ul>{(shift.cash_entries || []).map((entry) => <li key={entry.evidence_id}>{entry.sale_id} · {money(entry.drawer_contribution_minor ?? (entry.cash_received_minor - entry.change_due_minor), entry.currency)} retained · evidence {entry.evidence_id}</li>)}</ul>}
        <p style={{ fontSize: 12, opacity: .72 }}>Recorded drawer reconciliation only. No bank balance, deposit, refund payout, card settlement or payment execution is asserted.</p>
      </div> : null}
    </section>

    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(min(100%, 320px), 1fr))', gap: 12 }}>
      <section id="pos-panel-sale" role="tabpanel" aria-labelledby="pos-tab-sale" hidden={activeView !== 'sale'} style={panelStyle}>
        <h2 style={{ marginTop: 0 }}>Create a sale</h2>
        <div data-pos-sale-reference={saleId} style={{ display:'flex', flexWrap:'wrap', alignItems:'center', justifyContent:'space-between', gap:8, padding:'10px 12px', border:'1px solid #d8e1f1', borderRadius:8, background:'#f8fafc' }}>
          <div><strong style={{fontSize:12,color:'#334155'}}>Sale reference · generated automatically</strong><div style={{fontSize:13,fontWeight:750,color:'#142b49',fontFamily:'ui-monospace, SFMono-Regular, Menlo, monospace'}}>{saleId}</div></div>
          <span style={{fontSize:11,color:'#475569'}}>No manual reference entry required</span>
        </div>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, minmax(0, 1fr))', gap: 10, marginTop:10 }}>
          <Field label="Product ID or barcode" value={productId} onChange={setProductId} placeholder="Scan GS1 barcode or search product ID" />
          <Field label="Quantity" type="number" min="1" step="1" value={quantity} onChange={setQuantity} />
        </div>
        <button type="button" disabled={busy || !productId.trim() || !isWholeNumberAtLeast(quantity, 1)} style={{ ...buttonStyle, marginTop:10 }} onClick={() => {
          if (!isWholeNumberAtLeast(quantity, 1)) return;
          const reference = productId.trim();
          const amount = Number(quantity);
          if (saleRecorded) { setSaleId(newId('sale')); setSaleRecorded(false); }
          setCartLines((current) => {
            const existing = current.find((line) => line.product_reference === reference);
            return existing
              ? current.map((line) => line.product_reference === reference ? { ...line, quantity: line.quantity + amount } : line)
              : [...current, { product_reference: reference, quantity: amount }];
          });
          setQuantity('1');
        }}>Add item to sale</button>
        <div style={{marginTop:12,display:'flex',alignItems:'center',justifyContent:'space-between',gap:8}}><strong style={{fontSize:14}}>Sale basket</strong><span style={{fontSize:12,color:'#475569'}}>{cartLines.length} product line{cartLines.length===1?'':'s'}</span></div>
        {cartLines.length ? <table className="pos-cart-lines"><thead><tr><th>Product / barcode</th><th>Quantity</th><th>Action</th></tr></thead><tbody>{cartLines.map((line) => <tr key={line.product_reference}><td>{line.product_reference}</td><td>{line.quantity}</td><td><button type="button" disabled={busy} onClick={() => setCartLines((current) => current.filter((item) => item.product_reference !== line.product_reference))} style={{...buttonStyle,padding:'5px 9px',fontSize:12}}>Remove</button></td></tr>)}</tbody></table> : <p style={{fontSize:13,color:'#64748b',margin:'8px 0'}}>Scan or enter products, then add them to the basket. Prices and tax are resolved by EOS.</p>}
        <p style={{ fontSize: 13, color: 'var(--muted, #64748b)' }}>
          Product description, SKU, selling price, tax and currency are resolved from the tenant catalogue and the assigned shop profile. The browser cannot set or override a sale price.
        </p>
        <div className="pos-sale-actions">
          <button type="button" disabled={busy || cartLines.length===0} style={buttonStyle} onClick={() => run(async () => {
            if (!cartLines.length) throw new Error('POS_SALE_BASKET_EMPTY');
            const id = saleId.trim() || newId('sale');
            const created = await request('post', `${base}/retail-sales`, { sale_id: id, lines: cartLines }, `sale:${id}`);
            setSaleId(id); setCartLines([]); setSaleRecorded(true);
            return { sale: created, commercial_evidence: [] };
          })}>Complete sale</button>
          <button type="button" disabled={busy || !productId.trim()} style={buttonStyle} onClick={loadInventory}>Refresh stock on hand</button>
        </div>
        {inventoryPosition ? <p style={{ fontSize: 13, marginBottom: 0 }}>Current on hand: <strong>{inventoryPosition.on_hand} {inventoryPosition.unit || ''}</strong></p> : null}
      </section>

      <section id="pos-panel-lookup" role="tabpanel" aria-labelledby="pos-tab-lookup" hidden={activeView !== 'lookup'} style={panelStyle}>
        <h2 style={{ marginTop: 0 }}>Retrieve a sale</h2>
        <Field label="Sale reference" value={saleId} onChange={setSaleId} placeholder="Enter an existing sale reference" />
        <button type="button" disabled={busy || !saleId.trim()} style={{ ...buttonStyle, marginTop: 12 }} onClick={() => run(() => request('get', `${base}/sales/${encodeURIComponent(saleId.trim())}`), { responseKind: 'info', responseText: 'Sale and evidence source retrieved from EOS. Retrieval does not record or settle a sale.' })}>Load sale and evidence</button>
        {currentSale ? <div style={{ marginTop: 18, borderTop: '1px solid var(--border, #dbe2ea)', paddingTop: 12 }}>
          <strong>{currentSale.sale_id}</strong><p style={{ margin: '6px 0' }}>{money(currentSale.total_minor, currentSale.currency)} · {currentSale.status}</p>
          <ul>{(currentSale.lines || []).map((line, index) => <li key={line.sku + index}>{line.description} · {line.quantity} × {money(line.unit_price_minor, line.currency)}</li>)}</ul>
          <p style={{ fontSize: 12, opacity: .65 }}>Financial state: not asserted by POS</p>
          <strong>Commercial evidence ({sale?.commercial_evidence?.length || 0})</strong>
          <ul>{(sale?.commercial_evidence || []).map((item) => <li key={item.evidence_id}>{item.evidence_type} · {item.evidence_id} · {item.recorded_by_principal_id}</li>)}</ul>
        </div> : null}
      </section>

      <section id="pos-panel-evidence" role="tabpanel" aria-labelledby="pos-tab-evidence" hidden={activeView !== 'evidence'} style={panelStyle}>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(min(100%, 280px), 1fr))', gap: 14 }}>
        <section style={panelStyle}>
        <h2 style={{ marginTop: 0 }}>Record tender intent</h2>
        <Field label="Sale reference" value={saleId} onChange={setSaleId} />
        <label style={{ display: 'grid', gap: 6, fontSize: 13, fontWeight: 600 }}>Tender type<select value={tenderType} onChange={(e) => setTenderType(e.target.value)} style={fieldStyle}>{['CARD', 'BANK', 'WALLET', 'VOUCHER', 'STORE_CREDIT', 'CASH'].map((item) => <option key={item}>{item}</option>)}</select></label>
        <Field label="Amount (minor units)" type="number" min="1" step="1" value={tenderAmount} onChange={setTenderAmount} />
        <button type="button" disabled={busy || !saleId.trim() || !isWholeNumberAtLeast(tenderAmount, 1)} style={{ ...buttonStyle, marginTop: 12 }} onClick={() => run(() => { if (!isWholeNumberAtLeast(tenderAmount, 1)) throw new Error('POS_TENDER_AMOUNT_MUST_BE_A_POSITIVE_SAFE_INTEGER'); const id = tenderEvidenceId || newId('tender'); setTenderEvidenceId(id); return request('post', `${base}/sales/${encodeURIComponent(saleId.trim())}/tenders`, { tender_type: tenderType, amount_minor: Number(tenderAmount), evidence_id: id }, `tender:${id}`); })}>Record tender intent</button>
        <p style={{ fontSize: 12, opacity: .65 }}>Tender intent is recorded here only. Payment authorization and execution require a separate Kennel EOS-authorized workflow.</p>
      </section>

      <section style={panelStyle}>
        <h2 style={{ marginTop: 0 }}>Record cash received</h2>
        <Field label="Sale reference" value={saleId} onChange={setSaleId} />
        <Field label="Cash received (minor units)" type="number" min="1" step="1" value={cashReceived} onChange={setCashReceived} />
        <button type="button" disabled={busy || !saleId.trim() || !isWholeNumberAtLeast(cashReceived, 1)} style={{ ...buttonStyle, marginTop: 12 }} onClick={() => run(async () => {
          const evidenceId = newId('cash');
          if (!isWholeNumberAtLeast(cashReceived, 1)) throw new Error('POS_CASH_RECEIVED_MUST_BE_A_POSITIVE_SAFE_INTEGER');
      const result = await request('post', `${base}/sales/${encodeURIComponent(saleId.trim())}/cash-tenders`, { cash_received_minor: Number(cashReceived), evidence_id: evidenceId });
          setCashEvidenceId(evidenceId);
          return result;
        })}>Record cash evidence</button>
        {cashEvidenceId && activeShift ? <button type="button" disabled={busy} style={{ ...buttonStyle, marginTop: 8 }} onClick={() => attachShiftCashEvidence(cashEvidenceId)}>Attach verified cash to active shift</button> : null}
        {cashEvidenceId ? <small>Cash evidence reference: {cashEvidenceId}</small> : null}
      </section>

        </div>
      </section>

      <section id="pos-panel-returns" role="tabpanel" aria-labelledby="pos-tab-returns" hidden={activeView !== 'returns'} style={panelStyle}>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(min(100%, 280px), 1fr))', gap: 14 }}>
        <section style={panelStyle}>
        <h2 style={{ marginTop: 0 }}>Create a return intent</h2>
        <Field label="Sale reference" value={saleId} onChange={setSaleId} />
        <Field label="SKU" value={returnSku} onChange={setReturnSku} />
        <Field label="Return quantity" type="number" min="1" step="1" value={returnQuantity} onChange={setReturnQuantity} />
        <Field label="Reason" value={returnReason} onChange={setReturnReason} />
        <button type="button" disabled={busy || !saleId.trim() || !returnSku.trim() || !returnReason.trim() || !isWholeNumberAtLeast(returnQuantity, 1)} style={{ ...buttonStyle, marginTop: 12 }} onClick={() => run(() => { if (!isWholeNumberAtLeast(returnQuantity, 1)) throw new Error('POS_RETURN_QUANTITY_MUST_BE_A_POSITIVE_SAFE_INTEGER'); return request('post', `${base}/sales/${encodeURIComponent(saleId.trim())}/returns`, { sku: returnSku.trim(), quantity: Number(returnQuantity), reason: returnReason.trim(), return_id: newId('return') }); })}>Record return intent</button>
      </section>

      <section style={panelStyle}>
        <h2 style={{ marginTop: 0 }}>Create a refund intent</h2>
        <Field label="Sale reference" value={saleId} onChange={setSaleId} />
        <Field label="Amount (minor units)" type="number" min="1" step="1" value={refundAmount} onChange={setRefundAmount} />
        <Field label="Basis" value={refundBasis} onChange={setRefundBasis} />
        <button type="button" disabled={busy || !saleId.trim() || !isWholeNumberAtLeast(refundAmount, 1) || !refundBasis.trim()} style={{ ...buttonStyle, marginTop: 12 }} onClick={() => run(() => { if (!isWholeNumberAtLeast(refundAmount, 1)) throw new Error('POS_REFUND_AMOUNT_MUST_BE_A_POSITIVE_SAFE_INTEGER'); const id = refundIntentId || newId('refund'); setRefundIntentId(id); return request('post', `${base}/sales/${encodeURIComponent(saleId.trim())}/refund-intents`, { amount_minor: Number(refundAmount), basis: refundBasis, refund_intent_id: id }, `refund:${id}`); })}>Record refund intent</button>
        <p style={{ fontSize: 12, opacity: .65 }}>This workspace records refund intent only. Refund authorization, payout and settlement are not available to the POS operator.</p>
      </section>
        </div>
      </section>
    </div>
  </section>;
}

/*
 * ARTIFACT: POSWorkspace.jsx
 * VERSION: v1.9.10
 * AUTHORITY BOUNDARY: POS client presentation only; EOS revalidates each command and location assignment.
 * TENANT POSTURE: No client-selected tenant or principal; assigned location comes from EOS.
 * FAIL-CLOSED POSTURE: Missing assignment, unavailable source and denied commands remain visible and never become success.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; POS never asserts settlement or bank reconciliation.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
