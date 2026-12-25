/**
 * TITLE: WILSY Headquarters Founder HR Engineering Test Console
 * VERSION: v1.4.9-PRESERVE-FAILED-PRACTICE-STATE
 * CHANGELOG: v1.4.9-PRESERVE-FAILED-PRACTICE-STATE keeps the current header and sovereign end-seal versions identical while retaining existing HR practice custody.
 * CHANGELOG: v1.4.9-PRESERVE-FAILED-PRACTICE-STATE surfaces bounded runner failure diagnostics and disables replacement/relaunch until the existing practice state is inspected; no data reset or new company is triggered.
CHANGELOG: v1.4.8-EXPLICIT-HIRE-TO-EXIT-JOURNEY-LABELS forces each of the nine evidence-stage labels and status lines to remain readable inside HQ theme overrides.
CHANGELOG: v1.4.7-SINGLE-FLIGHT-PRACTICE-SESSION-RENEWAL shares one in-flight renewal across React effect replay for the same company, role and refresh generation, preventing duplicate credential rotations and out-of-order iframe tokens.
 * CHANGELOG: v1.4.6-EXPLICIT-PRACTICE-SESSION-RENEWAL sends durable-company session refresh through the explicit POST renewal command after Founder refresh; legacy session reads remain read-only.
 * CHANGELOG: v1.4.5-PRACTICE-SESSION-REFRESH re-requests the exact selected HR actor session after every successful company status refresh, including explicit Founder refresh, without starting or stopping the company.
 * AUTHORITY: EOS owns current Founder IAM and local source test execution.
 * EPITOME: Run the real allowlisted synthetic HR source suites from HQ;
 *          do not open extra tabs or represent a test as a deployment.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/engineering/FounderHrEngineeringTests.jsx
 * CERTIFICATION / UPDATE DATE: 2026-12-09
 * COLLABORATION / OWNERSHIP: HQ Engineering, canonical EOS Owner guard and isolated practice launcher.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: Exact local origin and instance proof before canonical authenticated transport; no tokens in manifests.
 * TENANT BOUNDARY: Separate original and durable synthetic tenants; Founder context unchanged.
 * AUTHORITY BOUNDARY: EOS Owner IAM revalidated for every action.
 * FINANCIAL AUTHORITY BOUNDARY: None.
 * CHANGELOG: v1.4.4-PRACTICE-CHECKPOINT-CONTEXT separates initial fixture checkpoint from live candidate lifecycle and removes stale screening instructions.
 * HISTORICAL CHANGELOG: v1.4.3-VISIBLE-SINGLE-FLIGHT-COMPANY-REFRESH makes manual and automatic company readback visibly busy and single-flight, retries transient durable transport loss without relaunch, preserves exact scope and displays source versus connection errors separately.
 * HISTORICAL CHANGELOG: v1.4.2-HQ-SCREENING-ENTRY-HANDOFF projects only the verified synthetic Screening entry from the durable bridge, stops the setup journey before any human screening decision, and keeps the original company separately selectable.
 * HISTORICAL CHANGELOG: v1.3.3-503-AUTHORITY-CAUSE-DIAGNOSTICS replaces literal backslash-n text leaked above the HR panel with actual stylesheet newlines; no changes to EOS authority or practice creation.
 * CHANGELOG: v1.3.3-503-AUTHORITY-CAUSE-DIAGNOSTICS distinguishes unmounted dev-only EOS execution route, IAM forbidden, service unreachable, upstream errors and exact backend reason; keeps launch disabled without verified source readback and provides owner-actionable local configuration guidance.
 * CHANGELOG: v1.3.3-503-AUTHORITY-CAUSE-DIAGNOSTICS disables startup until EOS confirms the local HR business bridge, keeps each role's test-origin token isolated, and preserves the existing authenticated Founder capacity on the parent HQ screen.
 * CHANGELOG: v1.3.3-503-AUTHORITY-CAUSE-DIAGNOSTICS embeds the genuinely isolated HR People application in Founder HQ using separately scoped test-origin storage, Founder-controlled session lifecycle and role switching. Real business commands remain EOS source-owned in the disposable database; screenshot/suite pass cannot fabricate production certification.
 * CHANGELOG: v1.3.3-503-AUTHORITY-CAUSE-DIAGNOSTICS makes normal hire-to-exit business stages the primary Engineering HR scope, exposes genuine disposable HR Manager/Director browser evidence separately from unit source tests, and prevents screen-opening from falsely certifying employment admission or exit.
 * SECURITY: Frontend is not authority; EOS rejects production, remote, nonowner.
 * TENANT: Does not create or alter any real HR, applicant or employee record.
 */
import React, { useCallback, useEffect, useState, useRef } from 'react';
import api from '../../services/api.js';

const ROOT = '/api/engineering/local-tests/hr';
const COMPANY = '/api/engineering/local-tests/hr-company';
const DURABLE_COMPANY = '/api/engineering/local-tests/durable-hr-company';
const BRIDGE_SCHEMA = 'WILSY-HQ-DURABLE-HR-BRIDGE/V1';

async function discoverDurableBridge() {
  if (!import.meta.env.DEV || window.location.origin !== 'http://localhost:5173') return null;
  const response = await fetch('/wilsy-hq-durable-hr-bridge.json', {
    cache:'no-store', credentials:'omit', redirect:'error',
    headers:{Accept:'application/json'}, signal:AbortSignal.timeout(5000),
  });
  if (!response.ok) return null;
  const data = await response.json();
  if (data?.schema !== BRIDGE_SCHEMA || data.hq_origin !== window.location.origin
    || !/^http:\/\/127\.0\.0\.1:[1-9]\d{3,4}$/.test(data.origin || '')
    || Number(new URL(data.origin).port) < 1024 || Number(new URL(data.origin).port) > 65535
    || !/^[a-f0-9]{64}$/.test(data.nonce || '')) return null;
  const probe = await fetch(data.origin + '/probe', {
    cache:'no-store', credentials:'omit', redirect:'error',
    headers:{'X-Wilsy-HQ-Bridge':data.nonce, Accept:'application/json'},
    signal:AbortSignal.timeout(5000),
  });
  if (!probe.ok) return null;
  const proof = await probe.json();
  if (proof.schema !== BRIDGE_SCHEMA || proof.nonce !== data.nonce
      || proof.production_certified !== false) return null;
  return {origin:data.origin, nonce:data.nonce};
}

const neutral = { fontSize:12, color:'#344563', margin:0 };
const button = { fontSize:13, minHeight:34, padding:'6px 11px', borderRadius:7,
  border:'1px solid #8295af', background:'#fff', color:'#173c70', fontWeight:700 };
const initial = { status:'IDLE', results:[], production_certified:false };
const companyProgress = ['CHECKING','STARTING','STOPPING','EXPIRING'];
const companyTone = status => status === 'READY' ? 'success'
  : ['FAILED','UNAVAILABLE','SOURCE_CHANGED','EXPIRED'].includes(status) ? 'danger'
    : companyProgress.includes(status) ? 'progress' : 'neutral';
const companyStatusText = {
  CHECKING:'Checking', STARTING:'Preparing', READY:'Ready',
  STOPPING:'Stopping', EXPIRING:'Expiring', STOPPED:'Stopped',
  FAILED:'Failed', UNAVAILABLE:'Unavailable', SOURCE_CHANGED:'Source changed',
  EXPIRED:'Expired',
};
const durableTransport = proof => proof ? {
  baseURL:proof.origin+'/api',withCredentials:false,disableSourceBackoff:true,
  skipAuthRedirect:true,headers:{'X-Wilsy-HQ-Bridge':proof.nonce},
} : null;
const HR_JOURNEY = Object.freeze([
  'Organise department & position',
  'Request & approve headcount',
  'Recruit & screen applicants',
  'Interview & decide',
  'Offer & candidate acceptance',
  'Contract execution & admission',
  'Assign work & employee self-service',
  'Leave, performance & changes',
  'Exit, revoke access & close evidence',
]);

export default function FounderHrEngineeringTests() {
  const [job,setJob] = useState(initial);
  const [catalog,setCatalog] = useState([]);
  const [busy,setBusy] = useState(false);
  const [error,setError] = useState('');
  const [available,setAvailable] = useState(false);
  const [practice,setPractice] = useState({status:'CHECKING'});
  const [practiceRole,setPracticeRole] = useState('hr_manager');
  const [practiceSession,setPracticeSession] = useState(null);
  const [practiceSessionGeneration,setPracticeSessionGeneration] = useState(0);
  const [practiceBusy,setPracticeBusy] = useState(false);
  const [practiceRefreshing,setPracticeRefreshing] = useState(false);
  const [practiceRetry,setPracticeRetry] = useState(false);
  const [practiceChecked,setPracticeChecked] = useState(false);
  const practiceRefreshInFlight = useRef(false);
  const practiceCommandInFlight = useRef(false);
  const practiceSessionRequestInFlight = useRef(null);
  const [practiceError,setPracticeError] = useState('');
  const frameRef = useRef(null);
  const [bridge,setBridge] = useState(null);
  const [bridgeChecked,setBridgeChecked] = useState(false);
  const initialBridgeCheck = useRef(true);
  const [companyMode,setCompanyMode] = useState('legacy');
  const companyModeRef = useRef('legacy');
  const refreshBridge = useCallback(async () => {
    let verified = null;
    try { verified = await discoverDurableBridge(); }
    catch { /* Never infer a local bridge from an unavailable source. */ }
    setBridge(previous => previous?.origin === verified?.origin && previous?.nonce === verified?.nonce ? previous : verified);
    if (initialBridgeCheck.current) {
      initialBridgeCheck.current = false;
      if (verified) {
        companyModeRef.current = 'durable';
        setCompanyMode('durable');
      }
    }
    setBridgeChecked(true);
    return verified;
  }, []);
  useEffect(() => { refreshBridge(); }, [refreshBridge]);
  const companyRoute = companyMode === 'durable' ? DURABLE_COMPANY : COMPANY;
  const bridgeConfig = React.useMemo(() => companyMode === 'durable' && bridge
    ? durableTransport(bridge) : null, [companyMode,bridge]);
  const selectCompany = mode => {
    if (practiceBusy || practiceRefreshInFlight.current || practiceCommandInFlight.current || mode === companyMode || (mode === 'durable' && !bridge)) return;
    companyModeRef.current = mode;
    setPracticeSession(null);
    setPractice({status:'CHECKING'});
    setPracticeChecked(false);setPracticeRetry(false);
    setPracticeError('');
    setCompanyMode(mode);
  };

  const refresh = useCallback(async () => {
    try {
      const { data } = await api.get(ROOT);
      if (!data || !Array.isArray(data.catalog) || !data.job ||
          data.production_certified !== false) throw Error('ENGINEERING_EVIDENCE_INVALID');
      setCatalog(data.catalog);
      setJob(data.job);
      setAvailable(true);
      setError('');
    } catch (failure) {
      setAvailable(false);
      const status = failure?.response?.status;
      setError(status === 404
        ? 'Local Engineering execution is unavailable. The non-production EOS service must be running.'
        : status === 403
          ? 'EOS did not authorize this Founder for Engineering test execution.'
          : 'Engineering test evidence source is unavailable.');
    }
  }, []);

  const refreshPractice = useCallback(async (rediscover = false) => {
    if (!bridgeChecked || practiceRefreshInFlight.current || practiceCommandInFlight.current) return;
    practiceRefreshInFlight.current = true;
    setPracticeRefreshing(true);
    setPracticeChecked(false);
    try {
      // A manual retry verifies the current discovery instance before any
      // bearer is sent. Never fall back to the original company on failure.
      const proof = rediscover || (companyMode === 'durable' && !bridgeConfig)
        ? await refreshBridge() : null;
      const config = companyMode === 'durable'
        ? (rediscover || !bridgeConfig ? durableTransport(proof) : bridgeConfig) : {};
      if (companyModeRef.current !== companyMode) return;
      if (!config) throw Error('HQ_DURABLE_BRIDGE_UNAVAILABLE');
      const {data} = await api.get(companyRoute, config);
      if (companyModeRef.current !== companyMode) return;
      if (data?.production_certified !== false || typeof data.status !== 'string') {
        throw Error('ENGINEERING_HR_COMPANY_UNVERIFIED');
      }
      if (companyMode === 'durable' && data.status === 'READY') {
        const entry = data.screening_entry;
        if (data.protected_identity_route_verified !== true || entry?.stage !== 'SCREENING'
            || entry.revision !== 2 || entry.application_evidence_verified !== true
            || entry.protected_identity_verified !== true || entry.screening_decision_recorded !== false
            || !/^CND-[A-F0-9]{32}$/.test(entry.candidate_id || '')) {
          throw Error('HQ_SCREENING_ENTRY_UNVERIFIED');
        }
      }
      setPractice(data);
      if (data.status === 'READY') setPracticeSessionGeneration(generation => generation + 1);
      setPracticeChecked(true);setPracticeRetry(false);
      if (data.status !== 'READY') setPracticeSession(null);
      if (data.status === 'FAILED') {
        const failureCode = /^[A-Z][A-Z0-9_]{1,63}$/.test(data.failure_code || '')
          ? data.failure_code : 'HR_PRACTICE_RUNNER_FAILED';
        const exitCode = Number.isInteger(data.exit_code) ? ` (exit ${data.exit_code})` : '';
        const logHint = data.log_available === true ? ' A local runner log is available.' : ' No local runner log is attached.';
        setPracticeError(`HR practice verification failed: ${failureCode}${exitCode}.${logHint} Existing practice state is not reset or replaced. Inspect local EOS logs before retrying.`);
      } else setPracticeError('');
    } catch(failure) {
      if (companyModeRef.current !== companyMode) return;
      setPractice({status:'UNAVAILABLE'});
      setPracticeSession(null);
      const status = failure?.response?.status;
      const localScopeDenied = failure?.code === 'VERIFIED_TENANT_CONTEXT_REQUIRED';
      setPracticeRetry(companyMode === 'durable' && !localScopeDenied
        && (!status || [408,429,502,503,504].includes(status))
        && !['HQ_SCREENING_ENTRY_UNVERIFIED','ENGINEERING_HR_COMPANY_UNVERIFIED'].includes(failure?.message));
      // Display only the bounded EOS public error contract, never response headers,
      // session tokens, stack traces or arbitrary server/debug payloads.
      const publicError = failure?.response?.data;
      const detail = typeof publicError?.detail === 'string'
        ? publicError.detail.slice(0,100) : '';
      const publicCode = typeof publicError?.error_code === 'string'
        && /^[A-Z][A-Z0-9_]{1,63}$/.test(publicError.error_code)
        ? publicError.error_code : '';
      const publicMessage = typeof publicError?.message === 'string'
        && [
          'Authorization authority unavailable.',
          'Authorization decision unavailable.',
          'HR product entitlement authority unavailable.',
          'Tenant authorization denied.',
        ].includes(publicError.message)
        ? publicError.message : '';
      const sourceCause = detail === 'ENGINEERING_RUNNER_UNAVAILABLE'
        ? 'The local Engineering runner source is missing; verify the repository checkout.'
        : publicMessage.startsWith('Authorization')
          ? 'Current tenant IAM/authorization source is unavailable. The test runner has not started.'
          : publicMessage.startsWith('HR product')
            ? 'HR entitlement source is unavailable. The test runner has not started.'
            : '';
      const reason = failure?.code === 'VERIFIED_TENANT_CONTEXT_REQUIRED'
        ? 'Founder tenant context has not been verified by EOS. Open Headquarters after authentication and refresh the Engineering source.'
        : status === 404
        ? 'HTTP 404 · Local HR test-business route is not mounted. Restart EOS with ENV=development, WILSY_ENV=development, WILSY_ENGINEERING_LOCAL_TESTS_ENABLED=1.'
        : status === 403
          ? 'HTTP 403 · EOS denied Founder or loopback authority. Verify Owner IAM and open Headquarters using localhost.'
          : status === 401
            ? 'HTTP 401 · The Founder session has expired. Sign in again before opening Engineering.'
            : status === 503 || status === 502
              ? 'HTTP '+status+' · EOS or its upstream service is unavailable. Inspect the local EOS terminal before retrying.'
              : status
                ? 'HTTP '+status+' · EOS did not return a verified HR practice state.'
                : companyMode === 'durable'
                  ? (failure?.message === 'HQ_SCREENING_ENTRY_UNVERIFIED'
                    ? 'Screening entry evidence is not verified. No test company is admitted.'
                    : 'Company connection unavailable. This does not prove the runner stopped. Refresh checks the existing company; no new company is started.')
                  : 'Transport unavailable · Check Vite on localhost:5173 can reach EOS on 127.0.0.1:9095. This is not an HR lifecycle failure.';
      setPracticeError([reason, sourceCause, publicCode ? 'EOS code: '+publicCode : '',
        detail ? 'EOS detail: '+detail : ''].filter(Boolean).join(' · '));
    } finally {
      practiceRefreshInFlight.current = false;
      setPracticeRefreshing(false);
    }
  }, [companyMode,companyRoute,bridgeConfig,bridgeChecked,refreshBridge]);
  useEffect(() => { refresh(); }, [refresh]);
  useEffect(() => { refreshPractice(); }, [refreshPractice]);
  useEffect(() => {
    if (job.status !== 'RUNNING' || !available) return undefined;
    const handle = setInterval(refresh, 1800);
    return () => clearInterval(handle);
  }, [job.status, available, refresh]);
  useEffect(() => {
    const recovering = practice.status === 'UNAVAILABLE' && practiceRetry;
    if (!recovering && !['STARTING','STOPPING','EXPIRING'].includes(practice.status)) return undefined;
    // Single-flight guard avoids piling up Owner IAM requests during startup.
    const id = setInterval(() => { void refreshPractice(recovering); }, recovering ? 5000 : 2500);
    return () => clearInterval(id);
  }, [practice.status, practiceRetry, refreshPractice]);
  useEffect(() => {
    if (practice.status !== 'READY' || !practice.origin || (companyMode === 'durable' && !bridgeConfig)) return undefined;
    let cancelled = false;
    setPracticeSession(null);
    const requestKey = [
      companyMode, companyRoute, practiceRole, practiceSessionGeneration,
      bridgeConfig?.origin || '', bridgeConfig?.nonce || '',
    ].join('|');
    let pending = practiceSessionRequestInFlight.current;
    if (!pending || pending.key !== requestKey) {
      const request = companyMode === 'durable'
        ? api.post(companyRoute+'/session/'+practiceRole+'/renew', {}, bridgeConfig || {})
        : api.get(companyRoute+'/session/'+practiceRole, bridgeConfig || {});
      const promise = request.finally(() => {
        if (practiceSessionRequestInFlight.current?.promise === promise) {
          practiceSessionRequestInFlight.current = null;
        }
      });
      pending = {key:requestKey, promise};
      practiceSessionRequestInFlight.current = pending;
    }
    pending.promise.then(({data})=>{
      if(!cancelled && data?.origin===practice.origin &&
         data?.role===practiceRole && data?.production_certified===false &&
         typeof data?.token==='string'){
        setPracticeSession(data);
      }
    }).catch(()=>{if(!cancelled)setPracticeError('The test HR role could not be authenticated.');});
    return ()=>{cancelled=true;};
  }, [practice.status,practice.origin,practiceRole,companyRoute,bridgeConfig,companyMode,practiceSessionGeneration]);
  useEffect(() => {
    if (!practiceSession || !practice.origin) return undefined;
    const onMessage = event => {
      if (event.source !== frameRef.current?.contentWindow
          || event.origin !== practice.origin
          || event.data?.type !== 'WILSY_HR_PRACTICE_READY') return;
      frameRef.current.contentWindow.postMessage({
        type:'WILSY_HR_PRACTICE_SESSION',
        token:practiceSession.token,
      },practice.origin);
    };
    window.addEventListener('message',onMessage);
    return ()=>window.removeEventListener('message',onMessage);
  }, [practiceSession,practice.origin]);

  const startPractice = async () => {
    if(practiceBusy || practiceRefreshInFlight.current || practiceCommandInFlight.current || ['STARTING','READY','STOPPING','UNAVAILABLE','CHECKING','EXPIRING'].includes(practice.status)) return;
    practiceCommandInFlight.current=true;
    setPracticeBusy(true);setPracticeError('');setPracticeChecked(false);
    try {
      if (companyMode === 'durable' && !bridgeConfig) throw Error('HQ_DURABLE_BRIDGE_UNAVAILABLE');
      const {data}=await api.post(companyRoute,{},bridgeConfig || {});
      if(data?.status!=='STARTING'||data?.production_certified!==false)
        throw Error('ENGINEERING_HR_COMPANY_START_UNVERIFIED');
      setPractice(data);
    } catch(failure){
      setPracticeError(failure?.response?.status===409
        ?'An HR practice session already exists. Refresh its status.'
        :'EOS did not confirm an isolated HR practice company start.');
    } finally {practiceCommandInFlight.current=false;setPracticeBusy(false);}
  };
  const stopPractice = async () => {
    if(practiceBusy||practiceRefreshInFlight.current||practiceCommandInFlight.current||practice.status!=='READY')return;
    practiceCommandInFlight.current=true;
    setPracticeBusy(true);setPracticeError('');setPracticeChecked(false);
    try {
      if (companyMode === 'durable' && !bridgeConfig) throw Error('HQ_DURABLE_BRIDGE_UNAVAILABLE');
      const {data}=await api.post(companyRoute+'/stop',{},bridgeConfig || {});
      if(data?.status!=='STOPPING'||data?.production_certified!==false)
        throw Error('ENGINEERING_HR_COMPANY_STOP_UNVERIFIED');
      setPractice(data);setPracticeSession(null);
    } catch {setPracticeError('EOS did not confirm the isolated practice company stop.');}
    finally{practiceCommandInFlight.current=false;setPracticeBusy(false);}
  };

  const run = async () => {
    if (!available || busy || job.status === 'RUNNING') return;
    setBusy(true);
    setError('');
    try {
      const {data} = await api.post(ROOT, {});
      if (data?.production_certified !== false || !data?.job?.id) {
        throw Error('ENGINEERING_START_UNVERIFIED');
      }
      setJob(data.job);
    } catch(failure) {
      const status=failure?.response?.status;
      setError(status === 409 ? 'An HR Engineering test run is already active.'
        : status === 403 ? 'Current EOS Owner authorization denied.'
        : 'Test run was not confirmed by EOS. No success has been recorded.');
    } finally { setBusy(false); }
  };

  return (
    <section aria-label="Founder HR engineering test execution" data-engineering-hr-native="true"
      style={{border:'1px solid #bbc9db',borderRadius:8,background:'#fff',padding:11,
        display:'grid',gap:8}}>
      <style>{`
        [data-hq-engineering-desk="true"] [data-engineering-hr-native="true"] strong[data-engineering-result-state="PASSED"] {color:#166534 !important;-webkit-text-fill-color:#166534 !important;}
        [data-hq-engineering-desk="true"] [data-engineering-hr-native="true"] strong[data-engineering-result-state="FAILED"] {color:#991b1b !important;-webkit-text-fill-color:#991b1b !important;}
        [data-hq-engineering-desk="true"] [data-engineering-hr-native="true"] p[role="alert"] {color:#94321d !important;-webkit-text-fill-color:#94321d !important;}
        [data-engineering-hr-native="true"] [data-company-tone="progress"] {color:var(--wilsy-status-progress-text,#173f75) !important;-webkit-text-fill-color:currentColor !important;}
        [data-engineering-hr-native="true"] [data-company-tone="success"] {color:var(--wilsy-status-success-text,#166534) !important;-webkit-text-fill-color:currentColor !important;}
        [data-engineering-hr-native="true"] [data-company-tone="danger"] {color:var(--wilsy-status-danger-text,#991b1b) !important;-webkit-text-fill-color:currentColor !important;}
        [data-engineering-hr-native="true"] [data-company-tone="neutral"] {color:var(--wilsy-status-neutral-text,#344563) !important;-webkit-text-fill-color:currentColor !important;}
        [data-engineering-hr-native="true"] [data-company-refresh-spinner] {display:inline-block;width:12px;height:12px;border:2px solid currentColor;border-right-color:transparent;border-radius:50%;animation:wilsyCompanyRefreshSpin .85s linear infinite;vertical-align:middle;margin-right:6px;}
        @keyframes wilsyCompanyRefreshSpin {to {transform:rotate(360deg);}}
        @media (prefers-reduced-motion:reduce) {[data-engineering-hr-native="true"] [data-company-refresh-spinner] {animation:none;}}
      `}</style>
      <div style={{display:'flex',justifyContent:'space-between',alignItems:'center',flexWrap:'wrap',gap:8}}>
        <div>
          <h2 style={{fontSize:14,fontWeight:750,margin:0,color:'#172b46'}}>HR test business · Hire to Exit</h2>
          <p style={neutral}>Operate the real People application as an isolated HR Manager or Director. No real employees, tenants or providers.</p>
        </div>
        <div style={{display:'flex',gap:6,flexWrap:'wrap'}}>
          <button type="button" data-engineering-hr-action="true" style={{...button,minWidth:155}}
            aria-busy={practiceRefreshing} disabled={!bridgeChecked||practiceRefreshing||practiceBusy}
            onClick={()=>{void refreshPractice(true);}}>
            {practiceRefreshing&&<span data-company-refresh-spinner="" aria-hidden="true"/>}
            {practiceRefreshing?'Refreshing company…':'Refresh company'}
          </button>
          {practice.status==='READY'?
            <button type="button" data-engineering-hr-action="true" style={button}
              onClick={stopPractice} disabled={practiceBusy||practiceRefreshing}>End test business</button>:
            <button type="button" data-engineering-hr-action="true"
              style={{...button,background:'#173f75',color:'#fff'}}
              onClick={startPractice}
              disabled={practiceBusy||practiceRefreshing||['CHECKING','STARTING','STOPPING','EXPIRING','UNAVAILABLE','FAILED','SOURCE_CHANGED','SOURCE_UNVERIFIED'].includes(practice.status)}>
              {practice.status==='STARTING'?'Preparing test company…':companyMode==='durable'?'Prepare Screening practice':'Start HR test business'}
            </button>}
        </div>
      </div>
      {(bridge||companyMode==='durable')&&<label style={{...neutral,fontWeight:700}}>Test company
        <select aria-label="Test company selection" value={companyMode} disabled={practiceBusy||practiceRefreshing||['FAILED','SOURCE_CHANGED','SOURCE_UNVERIFIED'].includes(practice.status)}
          onChange={event=>selectCompany(event.target.value)} style={{marginLeft:8,padding:'7px 9px',border:'1px solid #94a3b8',borderRadius:6,color:'#172b46',background:'#fff'}}>
          <option value="legacy">Original company — preserve</option>
          <option value="durable">Durable HR company — new isolated records</option>
        </select>
      </label>}
      {companyMode==='durable'&&<p style={neutral}>New independent company. The original candidate and evidence are not copied or changed. {practice.protected_identity_route_verified?'Protected identity route verified by EOS.':'Protected identity route must pass before admission.'}</p>}
      <p style={neutral} role="status" aria-live="polite" aria-atomic="true">
        <strong data-company-tone={companyTone(practice.status)}>
          {practiceRefreshing?'Last reported company state: ':'Test company: '}{companyStatusText[practice.status]||'Unverified'}
        </strong>
        {practiceRefreshing?<span data-company-tone="progress"> · Checking existing company…</span>
          : practiceRetry?<span data-company-tone="progress"> · Retrying connection automatically</span>
          : practiceChecked?<span> · Status checked</span>:null}
        {practice.source_revision?' · Source '+practice.source_revision.slice(0,12):''}</p>
      {companyMode==='durable'&&practice.status==='READY'&&practice.screening_entry&&<p style={{...neutral,fontSize:12,margin:'4px 0'}}><span data-company-tone="success" style={{color:'#166534',WebkitTextFillColor:'#166534',fontWeight:650}}>Practice setup verified.</span>{' '}<span style={{color:'#334155',WebkitTextFillColor:'#334155'}}>Initial checkpoint: Screening entry. Follow the current candidate stage and next action in the practice application below.</span></p>}
      {practiceError&&<p role="alert" style={{...neutral,color:'#94321d'}}>{practiceError}</p>}
      {practice.status==='READY'&&practice.origin&&
        <div aria-label="Isolated real HR practice application" style={{display:'grid',gap:7}}>
          <label style={{fontSize:12,fontWeight:700,color:'#172b46'}}>
            Work capacity
            <select value={practiceRole} onChange={e=>setPracticeRole(e.target.value)}
              style={{marginLeft:8,padding:'7px 9px',border:'1px solid #94a3b8',
                borderRadius:6,fontSize:13,color:'#172b46',background:'#fff'}}>
              <option value="hr_manager">HR Manager</option>
              <option value="hr_director">HR Director</option>
            </select>
          </label>
          {practiceSession?
            <iframe ref={frameRef} key={companyMode+'-'+practiceRole+'-'+practice.origin}
              title="Isolated HR practice company - real WILSY People application"
              src={practice.origin+'/__wilsy_hr_practice'}
              style={{border:'1px solid #b7c4d5',borderRadius:8,width:'100%',height:680,
                background:'#fff'}}
              referrerPolicy="no-referrer"/>:
            <p role="status" style={neutral}>Verifying the selected test worker's EOS authority…</p>}
          <p style={{...neutral,fontSize:11}}>
            The framed application has its own test-origin authentication and disposable database.
            HR work completed here does not affect the real Founder tenant. Close the practice company
            when finished to remove its test database.
          </p>
        </div>}
      <details>
        <summary style={{fontSize:12,color:'#173c70',fontWeight:700,cursor:'pointer'}}>
          Hire-to-exit journey · evidence requirements
        </summary>
        <ol style={{margin:'7px 0 0',paddingLeft:20,display:'grid',gap:4,fontSize:12,color:'#344563'}}>
          {HR_JOURNEY.map(stage=><li key={stage} style={{display:'grid',gap:3,alignItems:'start'}}>
            <strong style={{display:'block',fontSize:12,fontWeight:650,color:'#344563',WebkitTextFillColor:'#344563',opacity:1,visibility:'visible'}}>{stage}</strong>
            <span style={{display:'block',fontSize:11,marginLeft:0,color:'#854d0e',WebkitTextFillColor:'#854d0e',opacity:1,visibility:'visible'}}>Not certified</span>
          </li>)}
        </ol>
      </details>
      <section aria-label="Automated HR source and browser checks" style={{display:'grid',gap:7,padding:10,border:'1px solid #d5dfef',borderRadius:8,background:'#f8fafc'}}>
        <h3 style={{margin:0,fontSize:14,color:'#142b49'}}>Automated HR source and browser checks</h3>
        <div style={{display:'flex',gap:7,flexWrap:'wrap'}}>
          <button type="button" data-engineering-hr-action="true" style={button} onClick={refresh}>Refresh tests</button>
          <button type="button" data-engineering-hr-action="true"
            style={{...button,background:'#173f75',color:'#fff',
              opacity:(!available || busy || job.status==='RUNNING') ? 0.55 : 1}}
            onClick={run} disabled={!available||busy||job.status==='RUNNING'}>
            {job.status==='RUNNING'?'Practice checks running…':'Run HR practice checks'}
          </button>
        </div>
        {error&&<p role="alert" style={{...neutral,color:'#94321d'}}>{error}</p>}
        <p style={neutral}>{catalog.length?catalog.length+' allowlisted checks · ':''}
          <strong>State: {job.status}</strong>
          {job.source_revision?' · Source '+job.source_revision.slice(0,12):''}</p>
      </section>
      {job.results?.length>0 && <div aria-label="HR engineering test outcomes"
        style={{display:'grid',gap:5}}>
        {job.results.map(item=><div key={item.suite} style={{display:'flex',
          justifyContent:'space-between',fontSize:12,gap:10}}>
          <span>{catalog.find(x=>x.id===item.suite)?.label||item.suite}</span>
          <strong data-engineering-result-state={item.result} style={{color:item.result==='PASSED'?'#166534':'#991b1b'}}>
            {item.result}
          </strong>
        </div>)}
      </div>}
      <p style={{...neutral,fontSize:11}}>
        The HR practice browser verifies the real People screens under separate disposable
        HR Manager and HR Director identities. Full hire-to-exit commands and EOS readbacks
        are still required. A passed screen check never admits an employee.
        Production certified: No.
      </p>
    </section>
  );
}
/* ARTIFACT: client/src/components/engineering/FounderHrEngineeringTests.jsx
 * VERSION: v1.4.9-PRESERVE-FAILED-PRACTICE-STATE
 * AUTHORITY BOUNDARY: EOS-only job admission; never browser authority.
 * TENANT POSTURE: Exact selected isolated company; no real business writes.
 * FAIL-CLOSED POSTURE: Missing bridge, instance, origin or authority denies handoff.
 * FINANCIAL EXECUTION AUTHORITY: None.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
