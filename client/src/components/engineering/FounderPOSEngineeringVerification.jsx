/**
 * COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2; ISO 27001.
 * SECURITY / PRIVACY POSTURE: Fixed allowlisted source checks; no credentials, customer records or raw logs exposed.
 * TENANT BOUNDARY: Synthetic platform-owner verification only; live tenant POS data is excluded.
 * AUTHORITY BOUNDARY: EOS enforces current Founder IAM; this component creates no tenant or business authority.
 * FINANCIAL AUTHORITY BOUNDARY: No payment, refund, settlement or production execution; Kennel EOS exclusively.
 * TITLE: WILSY Headquarters POS Engineering Verification
 * VERSION: v1.0.1-POS-SOVEREIGN-METADATA
 * AUTHORITY: Local EOS platform verification endpoint; current Founder IAM is enforced by EOS.
 * EPITOME: Run the fixed POS source suite from the isolated POS practice environment.
 * SECURITY: No shell input, arbitrary suite IDs, customer data or raw logs are exposed.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/engineering/FounderPOSEngineeringVerification.jsx
 * COLLABORATION / OWNERSHIP: FounderPOSPracticeEnvironment owns presentation; Python EOS owns verification job and evidence.
 * CERTIFICATION / UPDATE DATE: 2026-12-26
 * CHANGELOG: v1.0.1-POS-SOVEREIGN-METADATA completes artifact governance metadata only; verification behavior and allowlist remain unchanged.
 */
import React, { useCallback, useEffect, useRef, useState } from 'react';
import api from '../../services/api.js';

const ROOT = '/engineering/local-tests/verification';
const SUITE = 'pos-operations';
const INITIAL = { status: 'IDLE', results: [], production_certified: false };
const panel = { display: 'grid', gap: 8, minWidth: 0, color: '#142b49' };
const button = { minHeight: 36, padding: '7px 12px', border: '1px solid #8295af', borderRadius: 7, background: '#173f75', color: '#fff', fontSize: 12, fontWeight: 750 };

function validJob(job) {
  return Boolean(job && typeof job === 'object'
    && ['IDLE', 'RUNNING', 'PASSED', 'FAILED'].includes(job.status)
    && job.production_certified !== true
    && Array.isArray(job.results));
}

export default function FounderPOSEngineeringVerification() {
  const [available, setAvailable] = useState(false);
  const [job, setJob] = useState(INITIAL);
  const [busy, setBusy] = useState(false);
  const [refreshing, setRefreshing] = useState(false);
  const [message, setMessage] = useState('Checking the local POS verification source…');
  const lock = useRef(false);

  const refresh = useCallback(async (manual = false) => {
    if (lock.current) return;
    lock.current = true;
    if (manual) setRefreshing(true);
    try {
      const { data } = await api.get(ROOT);
      const suite = Array.isArray(data?.catalog) && data.catalog.find(item => item?.id === SUITE && item?.kind === 'SOURCE');
      if (data?.scope !== 'LOCAL_PLATFORM_SYNTHETIC_TESTS_ONLY'
          || data?.production_certified !== false || !suite || !validJob(data?.job)) {
        throw new Error('POS_VERIFICATION_SOURCE_UNVERIFIED');
      }
      setJob(data.job);
      setAvailable(true);
      setMessage('POS source verification is available. No business transaction has been run.');
    } catch (failure) {
      setAvailable(false);
      setJob(INITIAL);
      const status = failure?.response?.status;
      setMessage(status === 403
        ? 'EOS denied local Founder verification authority.'
        : status === 404
          ? 'Local Engineering verification is not mounted. Start the approved non-production EOS runtime.'
          : 'POS verification source is unavailable or did not return the required source contract.');
    } finally {
      lock.current = false;
      if (manual) setRefreshing(false);
    }
  }, []);

  useEffect(() => { void refresh(); }, [refresh]);
  useEffect(() => {
    if (job.status !== 'RUNNING' || !available) return undefined;
    const timer = window.setInterval(() => { void refresh(); }, 1800);
    return () => window.clearInterval(timer);
  }, [job.status, available, refresh]);

  const run = async () => {
    if (!available || busy || job.status === 'RUNNING') return;
    setBusy(true);
    setMessage('');
    try {
      const { data } = await api.post(ROOT + '?suite=' + SUITE, {});
      if (data?.production_certified !== false || !validJob(data?.job)
          || data.job.status !== 'RUNNING' || data.job.suite !== SUITE) {
        throw new Error('POS_VERIFICATION_START_UNCONFIRMED');
      }
      setJob(data.job);
      setMessage('POS source checks accepted by EOS. Waiting for terminal evidence.');
    } catch (failure) {
      const status = failure?.response?.status;
      setMessage(status === 409
        ? 'A verification job is already running or tracked source is not clean. Refresh the source before retrying.'
        : status === 403
          ? 'EOS denied local Founder verification authority.'
          : 'EOS did not confirm the POS verification run. No success has been recorded.');
    } finally {
      setBusy(false);
    }
  };

  const passed = job.results.filter(item => item?.result === 'PASSED').length;
  const failed = job.results.filter(item => item?.result === 'FAILED').length;
  return (
    <section aria-label="POS source verification controls" style={panel} data-pos-engineering-verification="true">
      <div style={{display:'flex',alignItems:'center',gap:8,flexWrap:'wrap'}}>
        <strong style={{fontSize:12}}>POS EOS · workspace service and router</strong>
        <span data-pos-verification-state={job.status} style={{fontSize:11,fontWeight:800,padding:'4px 7px',borderRadius:5,background:job.status==='PASSED'?'#dcfce7':job.status==='FAILED'?'#fee2e2':'#e2e8f0',color:job.status==='PASSED'?'#166534':job.status==='FAILED'?'#991b1b':'#334155'}}>
          {job.status}
        </span>
        {job.source_revision && <span style={{fontSize:11,color:'#475569'}}>Source {job.source_revision.slice(0,12)}</span>}
      </div>
      <p role="status" aria-live="polite" style={{fontSize:12,lineHeight:1.5,margin:0,color:'#334155'}}>{message}</p>
      {job.results.length > 0 && <div style={{display:'grid',gap:5}} aria-label="POS verification results">
        {job.results.map((item,index) => <div key={item.suite || index} style={{display:'flex',justifyContent:'space-between',gap:8,fontSize:12,borderTop:'1px solid #e2e8f0',paddingTop:5}}>
          <span>{item.suite === SUITE ? 'POS workspace service and router' : 'Registered source check'}</span>
          <strong style={{color:item.result==='PASSED'?'#166534':item.result==='FAILED'?'#991b1b':'#334155'}}>{item.result || 'PENDING'}</strong>
        </div>)}
        <small style={{fontSize:11,color:'#475569'}}>{passed} passed · {failed} failed · production certification: No</small>
      </div>}
      <div style={{display:'flex',gap:7,flexWrap:'wrap'}}>
        <button type="button" style={{...button,background:'#fff',color:'#173f75'}} onClick={() => void refresh(true)} disabled={refreshing}>{refreshing?'Refreshing…':'Refresh verification'}</button>
        <button type="button" style={button} onClick={() => void run()} disabled={!available || busy || job.status==='RUNNING'}>{busy?'Starting…':job.status==='RUNNING'?'Verification running…':'Run POS source checks'}</button>
      </div>
      <small style={{fontSize:11,lineHeight:1.45,color:'#64748b'}}>Allowlisted source tests only. They are not the authenticated cashier browser journey and do not certify a disposable POS practice tenant, payment execution or production readiness.</small>
    </section>
  );
}

/*
 * ARTIFACT: client/src/components/engineering/FounderPOSEngineeringVerification.jsx
 * VERSION: v1.0.1-POS-SOVEREIGN-METADATA
 * AUTHORITY BOUNDARY: Fixed EOS verification controls only; no business authority.
 * TENANT POSTURE: Synthetic platform-owner verification scope.
 * FAIL-CLOSED POSTURE: Missing or invalid source evidence is never represented as passed.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
