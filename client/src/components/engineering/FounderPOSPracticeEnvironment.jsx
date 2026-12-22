/**
 * TITLE: WILSY Headquarters POS disposable practice company
 * VERSION: v1.0.0-ISOLATED-POS-PRACTICE
 * AUTHORITY: Founder HQ starts/stops the local EOS-owned synthetic POS runtime.
 * TENANT: Separate UUID-scoped disposable company; no current-tenant POS data.
 * FINANCIAL AUTHORITY: Cash evidence and POS intents only; no payment execution or settlement.
 */
import React, { useCallback, useEffect, useRef, useState } from 'react';
import api from '../../services/api.js';

const ROOT = '/engineering/local-tests/pos-company';
const button = { minHeight: 38, padding: '7px 12px', border: '1px solid #8295af',
  borderRadius: 7, background: '#fff', color: '#173c70', fontSize: 13, fontWeight: 750 };
const neutral = { margin: 0, color: '#344563', fontSize: 12, lineHeight: 1.55 };
const STATES = new Set(['STOPPED','STARTING','READY','STOPPING','EXPIRING','FAILED','SOURCE_CHANGED','SOURCE_UNVERIFIED']);

function validStatus(data) {
  return Boolean(data && typeof data === 'object' && STATES.has(data.status)
    && data.production_certified === false
    && (data.status !== 'READY' || (
      data.scope === 'DISPOSABLE_POS_BUSINESS_ONLY'
      && /^browser-tenant-[a-f0-9]{32}$/.test(data.tenant_id || '')
      && data.roles?.includes('pos_operator')
      && data.location_id === 'browser-cert-store-01'
      && /^http:\/\/127\.0\.0\.1:\d+$/.test(data.origin || '')
      && /^[a-f0-9]{40}$/.test(data.source_revision || '')
    )));
}

export default function FounderPOSPracticeEnvironment() {
  const [practice, setPractice] = useState({ status: 'CHECKING' });
  const [busy, setBusy] = useState(false);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState('');
  const [sessionReady, setSessionReady] = useState(false);
  const frameRef = useRef(null);
  const lock = useRef(false);
  const sessionLock = useRef(false);

  const refresh = useCallback(async (manual = false) => {
    if (lock.current) return;
    lock.current = true;
    if (manual) setRefreshing(true);
    try {
      const { data } = await api.get(ROOT);
      if (!validStatus(data)) throw new Error('POS_PRACTICE_STATUS_UNVERIFIED');
      setPractice(data);
      if (data.status !== 'READY') setSessionReady(false);
      setError('');
    } catch (failure) {
      setPractice({ status: 'UNAVAILABLE' });
      setSessionReady(false);
      const status = failure?.response?.status;
      setError(status === 403
        ? 'EOS denied local Founder practice-company authority.'
        : status === 404
          ? 'The local POS practice lifecycle is not mounted. Restart the approved non-production EOS runtime.'
          : 'POS practice-company status could not be verified.');
    } finally {
      lock.current = false;
      if (manual) setRefreshing(false);
    }
  }, []);

  const start = async () => {
    if (busy || !['STOPPED','FAILED'].includes(practice.status)) return;
    setBusy(true); setError('');
    try {
      const { data } = await api.post(ROOT, {});
      if (data?.production_certified !== false || !['STARTING','READY'].includes(data?.status)) {
        throw new Error('POS_PRACTICE_START_UNCONFIRMED');
      }
      setPractice(data);
      setSessionReady(false);
    } catch (failure) {
      setError(failure?.response?.data?.detail === 'ENGINEERING_TRACKED_SOURCE_NOT_CLEAN'
        ? 'Tracked source changes must be committed before the disposable practice runtime can start.'
        : 'EOS did not confirm POS practice startup. No ready session has been assumed.');
    } finally { setBusy(false); }
  };

  const stop = async () => {
    if (busy) return;
    setBusy(true); setError('');
    try {
      const { data } = await api.post(ROOT + '/stop', {});
      if (data?.production_certified !== false || !['STOPPING','STOPPED'].includes(data?.status)) {
        throw new Error('POS_PRACTICE_STOP_UNCONFIRMED');
      }
      setPractice(data); setSessionReady(false);
    } catch {
      setError('EOS did not confirm that the owned POS practice runtime is stopping.');
    } finally { setBusy(false); }
  };

  useEffect(() => { void refresh(); }, [refresh]);
  useEffect(() => {
    if (!['STARTING','STOPPING','READY'].includes(practice.status)) return undefined;
    const timer = window.setInterval(() => { void refresh(); }, 1800);
    return () => window.clearInterval(timer);
  }, [practice.status, refresh]);

  useEffect(() => {
    if (practice.status !== 'READY' || !practice.origin) return undefined;
    const frame = frameRef.current;
    const receive = async (event) => {
      if (event.source !== frame?.contentWindow || event.origin !== practice.origin
          || event.data?.type !== 'WILSY_POS_PRACTICE_READY' || sessionLock.current) return;
      sessionLock.current = true;
      try {
        const { data } = await api.get(ROOT + '/session/pos_operator', {
          headers: { 'Cache-Control': 'no-store' },
          forceNetworkRetry: true,
        });
        if (data?.production_certified !== false || data.role !== 'pos_operator'
            || data.origin !== practice.origin || data.tenant_id !== practice.tenant_id
            || typeof data.token !== 'string' || data.token.length < 50) {
          throw new Error('POS_PRACTICE_SESSION_UNVERIFIED');
        }
        frame?.contentWindow?.postMessage({
          type: 'WILSY_POS_PRACTICE_SESSION', token: data.token,
        }, practice.origin);
        setSessionReady(true);
        setError('');
      } catch {
        setSessionReady(false);
        setError('EOS could not verify the synthetic POS operator session. Refresh the practice company and retry.');
      } finally { sessionLock.current = false; }
    };
    window.addEventListener('message', receive);
    return () => window.removeEventListener('message', receive);
  }, [practice.status, practice.origin, practice.tenant_id]);

  return (
    <section aria-label="POS practice company" data-engineering-pos-practice="true"
      style={{ display: 'grid', gap: 10, padding: 14, border: '1px solid #b8c8dc',
        borderRadius: 10, background: '#fff', color: '#172b46', minWidth: 0 }}>
      <header style={{ display: 'grid', gap: 4 }}>
        <h2 style={{ margin: 0, fontSize: 18, lineHeight: 1.3, color: '#142b49' }}>
          POS practice company · Retail operations
        </h2>
        <p style={neutral}>A separate synthetic company with its own POS operator, shop assignment, catalogue, opening stock and disposable database. It does not use the authenticated live tenant's POS data.</p>
      </header>
      <div style={{ display: 'flex', alignItems: 'center', gap: 8, flexWrap: 'wrap' }}>
        <strong data-pos-practice-state={practice.status} style={{ fontSize: 13, color:
          practice.status === 'READY' ? '#166534' :
          ['FAILED','UNAVAILABLE','SOURCE_UNVERIFIED'].includes(practice.status) ? '#991b1b' : '#854d0e' }}>
          Practice company: {practice.status === 'READY' ? 'Ready' :
            practice.status === 'STOPPED' ? 'Stopped' :
            practice.status === 'STARTING' ? 'Starting' :
            practice.status === 'STOPPING' ? 'Stopping' :
            practice.status === 'EXPIRING' ? 'Expiring' :
            practice.status === 'SOURCE_CHANGED' ? 'Source changed' :
            practice.status === 'SOURCE_UNVERIFIED' ? 'Source unverified' :
            practice.status === 'FAILED' ? 'Failed' : 'Checking'}
        </strong>
        <div style={{ display: 'flex', gap: 7, flexWrap: 'wrap', marginLeft: 'auto' }}>
          <button type="button" style={button} onClick={() => void refresh(true)} disabled={refreshing}>
            {refreshing ? 'Refreshing…' : 'Refresh company'}
          </button>
          {['READY','STARTING','STOPPING'].includes(practice.status) || practice.can_stop
            ? <button type="button" style={button} onClick={stop} disabled={busy || practice.status === 'STOPPING'}>
                {practice.status === 'STOPPING' ? 'Stopping…' : 'End POS practice'}
              </button>
            : <button type="button" style={{ ...button, background: '#173f75', color: '#fff' }}
                onClick={start} disabled={busy || !['STOPPED','FAILED'].includes(practice.status)}>
                {busy || practice.status === 'STARTING' ? 'Preparing POS practice…' : 'Start POS practice'}
              </button>}
        </div>
      </div>
      {error && <p role="alert" style={{ ...neutral, color: '#991b1b' }}>{error}</p>}
      {practice.status === 'READY' && <>
        <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap', padding: 9,
          borderRadius: 7, background: '#f3f7fc', fontSize: 12, color: '#344563' }}>
          <span>Role: <strong>POS Operator</strong></span>
          <span>Shop: <strong>{practice.location_id}</strong></span>
          <span>Tenant: <code>{practice.tenant_id}</code></span>
          <span>Source: <code>{practice.source_revision?.slice(0,12)}</code></span>
        </div>
        <div style={{ display: 'grid', gap: 6 }}>
          <p role="status" style={neutral}>{sessionReady
            ? 'Synthetic POS operator session handed off. EOS validates the principal, tenant and permissions during workspace bootstrap.'
            : 'Waiting for the isolated POS workspace to request its Founder-authorized synthetic operator session…'}</p>
          <iframe ref={frameRef} title="Disposable POS practice company · authenticated cashier workspace"
            src={practice.origin + '/__wilsy_pos_practice'}
            referrerPolicy="no-referrer"
            style={{ width: '100%', height: 820, border: '1px solid #b8c8dc',
              borderRadius: 8, background: '#f7f9fc' }} />
        </div>
      </>}
      <details>
        <summary style={{ cursor: 'pointer', fontSize: 12, color: '#173c70', fontWeight: 750 }}>
          Practice scope and safeguards
        </summary>
        <ul style={{ ...neutral, marginTop: 7, paddingLeft: 19 }}>
          <li>Start creates a fresh UUID-scoped synthetic tenant and isolated Mongo database.</li>
          <li>POS operator identity, entitlement, assigned location, catalogue, tax, price and opening stock are seeded by the existing canonical browser fixture.</li>
          <li>Startup runs the authenticated cashier browser certificate against this same disposable database; it records synthetic sale, cash-up, return-intent and refund-intent evidence before manual practice opens.</li>
          <li>Ending the practice stops its owned EOS, Vite and disposable Mongo services; it does not touch other Mongo containers or ports.</li>
          <li>Cash evidence and return/refund intents do not execute payments, refunds or settlement.</li>
          <li>Production certification: No.</li>
        </ul>
      </details>
    </section>
  );
}
