/**
 * TITLE: WILSY Headquarters Founder HR Engineering Test Console
 * VERSION: v1.19.0-RECOVERY-SEMANTIC-RECEIPT
 * AUTHORITY: EOS owns current Founder IAM and local source test execution.
 * EPITOME: Run the real allowlisted synthetic HR source suites from HQ;
 *          do not open extra tabs or represent a test as a deployment.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/engineering/FounderHrEngineeringTests.jsx
 * CERTIFICATION / UPDATE DATE: 2026-12-16
 * COLLABORATION / OWNERSHIP: Engineering operations and EOS authorization.
 * COMPLIANCE: AGENTS.md; semantic status mandate; WCAG 2.2 AA; POPIA section 19.
 * SECURITY / PRIVACY POSTURE: Fixed public diagnostic labels only; no raw logs.
 * TENANT BOUNDARY: Local synthetic test company only.
 * AUTHORITY BOUNDARY: All commands remain EOS-authorized.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 * CHANGELOG: v1.14.0-PUBLIC-GIT-RECOVERY-FEEDBACK presents bounded actionable public source diagnostics in red with retry guidance; keeps private App enrollment and execution independent.
 * CHANGELOG: v1.15.0-SYNTHETIC-IDENTITY-PROOF-EXPORT adds an authenticated download control for the verified synthetic candidate identity proof; it is shown only for a ready isolated practice runtime and never exposes private keys or activation tokens.
 * HISTORICAL CHANGELOG: v1.14.0-PUBLIC-GIT-RECOVERY-FEEDBACK gives manual refresh accessible pending, successful readback and error feedback; prevents overlapping reads.
 * HISTORICAL CHANGELOG: v1.12.1-EXACT-SOURCE-RECOVERY-GUIDANCE distinguishes an uncommitted-source startup denial from an already active practice session; business data and readiness remain source-owned.
 * HISTORICAL CHANGELOG: v1.12.0-COMPACT-PRACTICE-CONTROLS uses sentence-case runtime labels, consistent controls and collapses secondary custody and source detail without altering EOS commands.
 * CHANGELOG: v1.16.0-GOVERNED-APPLICANT-RECOVERY-HANDOFF presents the source-bound applicant custody proposal, exact fingerprint and revision, and mandatory Founder approval inputs without executing recovery implicitly.
 * CHANGELOG: v1.17.0-OFFLINE-APPLICANT-RECOVERY-HANDOFF keeps the independently authorized recovery handoff visible while the managed practice runtime is failed or stopped; normal People access remains READY-gated.
 * CHANGELOG: v1.19.0-RECOVERY-SEMANTIC-RECEIPT separates completed receipt from approval form and protects explicit semantic foreground and text-fill against inherited HQ theme overrides.
 * HISTORICAL CHANGELOG: v1.18.0-RECOVERY-FAILURE-ACCESS keeps recovery visible across failed reads, exposes bounded source errors and retry, and requires verified exact source bindings before Founder approval.
 * HISTORICAL CHANGELOG: v1.11.0-FOCUSED-SOURCE-READS reads only the selected verification or practice area on entry, while active job and session reconciliation continues independently of visible area.
 * HISTORICAL CHANGELOG: v1.10.0-PUBLIC-GIT-OBSERVATION adds explicit authenticated Git checkout and public exact-head CI observation, with independent local and remote states.
 * HISTORICAL CHANGELOG: v1.9.0-FOCUSED-PRACTICE-AREAS separates visible verification and practice surfaces without unmounting an active test session or losing its role state.
 * HISTORICAL CHANGELOG: v1.8.0-LOCAL-VERIFICATION-RECEIPTS displays bounded per-check failure reasons and private historical verification summaries independently of the current run.
 * HISTORICAL CHANGELOG: v1.7.0-PLATFORM-VERIFICATION-CATALOGUE separates cross-product source verification from the HR practice environment and consumes the canonical EOS suite catalogue.
 * HISTORICAL CHANGELOG: v1.6.0-VERIFIED-PRACTICE-PROFILES provides explicit profile selection and runtime recovery guidance for fixed synthetic databases.
 * HISTORICAL CHANGELOG: v1.5.0-SELECTIVE-HR-VERIFICATION runs a selected source check without repeating the full HR verification suite and exposes explicit runtime status text.
 * HISTORICAL CHANGELOG: v1.4.1-PRACTICE-RECOVERY-CONTROLS removes stray literal newline text and bounds phase lookup.
 * HISTORICAL CHANGELOG: v1.4.0-PRACTICE-RECOVERY-CONTROLS accepts reconciled start/stop responses, surfaces safe runner causes, and accurately describes persistent storage.
 * HISTORICAL CHANGELOG: v1.3.3-503-AUTHORITY-CAUSE-DIAGNOSTICS replaces literal backslash-n text leaked above the HR panel with actual stylesheet newlines; no changes to EOS authority or practice creation.
 * HISTORICAL CHANGELOG: v1.3.3-503-AUTHORITY-CAUSE-DIAGNOSTICS distinguishes unmounted dev-only EOS execution route, IAM forbidden, service unreachable, upstream errors and exact backend reason; keeps launch disabled without verified source readback and provides owner-actionable local configuration guidance.
 * HISTORICAL CHANGELOG: v1.3.3-503-AUTHORITY-CAUSE-DIAGNOSTICS disables startup until EOS confirms the local HR business bridge, keeps each role's test-origin token isolated, and preserves the existing authenticated Founder capacity on the parent HQ screen.
 * HISTORICAL CHANGELOG: v1.3.3-503-AUTHORITY-CAUSE-DIAGNOSTICS embeds the genuinely isolated HR People application in Founder HQ using separately scoped test-origin storage, Founder-controlled session lifecycle and role switching. Real business commands remain EOS source-owned in the disposable database; screenshot/suite pass cannot fabricate production certification.
 * HISTORICAL CHANGELOG: v1.3.3-503-AUTHORITY-CAUSE-DIAGNOSTICS makes normal hire-to-exit business stages the primary Engineering HR scope, exposes genuine disposable HR Manager/Director browser evidence separately from unit source tests, and prevents screen-opening from falsely certifying employment admission or exit.
 * SECURITY: Frontend is not authority; EOS rejects production, remote, nonowner.
 * TENANT: Does not create or alter any real HR, applicant or employee record.
 */
import React, { useCallback, useEffect, useState, useRef } from 'react';
import api from '../../services/api.js';

const HR_ROOT = '/engineering/local-tests/hr';
const PLATFORM_ROOT = '/engineering/local-tests/verification';
const COMPANY = '/engineering/local-tests/hr-company';
const RESTORED_HR_DATABASE = 'wilsy_l8_8m_r3_engineering_ac76fab9213f0b8ac5ac';
const neutral = { fontSize:12, color:'#344563', margin:0 };
const button = { fontSize:13, minHeight:36, padding:'6px 11px', borderRadius:7,
  border:'1px solid #8295af', background:'#fff', color:'#173c70', fontWeight:700 };
const initial = { status:'IDLE', results:[], production_certified:false };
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

const PRACTICE_PHASES = Object.freeze({
  STORAGE:'Verifying isolated storage', IDENTITY:'Recovering test identities',
  EOS_STARTUP:'Starting isolated EOS', AUTHENTICATION:'Verifying HR authority',
  CLIENT_STARTUP:'Starting People workspace', BROWSER_CHECK:'Checking browser journey',
  EVIDENCE:'Checking evidence', SESSION:'Opening test session',
});
const PRACTICE_FAILURES = Object.freeze({
  HR_DOCKER_MISSING:'Docker is missing. Install Docker before retrying.',
  HR_DOCKER_CONTEXT_UNAVAILABLE:'The local Docker context is unavailable. Restore the local Docker connection.',
  HR_DOCKER_CONTEXT_DENIED:'Select a local Unix-socket Docker context. Remote Docker execution is denied.',
  HR_DOCKER_DAEMON_UNAVAILABLE:'Start Docker Desktop, then retry the existing test company.',
  HR_STORAGE_CONTAINER_MISSING:'The approved durable Mongo container is missing. Recover its existing storage; do not create a replacement.',
  HR_STORAGE_RESTART_FAILED:'The approved durable Mongo container could not restart. Inspect Docker Desktop before retrying.',
  HR_COMPOSE_MISSING:'Docker Compose is missing. Restore the local runtime prerequisites.',
  HR_PYTHON_MISSING:'The isolated Python executable is missing. Restore the pinned EOS environment.',
  HR_NODE_MISSING:'Node is missing. Restore the pinned client runtime.',
  HR_DEPENDENCIES_MISSING:'Verification sources or pinned browser dependencies are missing. Restore the repository dependencies.',
  HR_STORAGE_BINDING_UNVERIFIED:'The durable Mongo volume or loopback port did not match the approved configuration. Verify the existing storage; do not recreate it.',
  HR_STORAGE_STOPPED:'The durable Mongo container is stopped. Start the existing container, then retry.',
  HR_REPLICA_UNVERIFIED:'The isolated Mongo replica is not verified. Inspect its existing replica configuration.',
  HR_RESTORED_DATABASE_EMPTY:'The restored database has no collections. Verify the approved checkpoint; do not seed over it.',
  HR_RESTORED_TARGET_DENIED:'The restored database target was denied. Verify the approved local attachment.',
  HR_RESTORED_STATE_UNTRUSTED:'The private restored state path or permissions are not trusted. Verify its custody without replacing keys.',
  HR_RESTORED_DATABASE_UNAVAILABLE:'EOS could not attach the restored database. Verify its connection and replica identity.',
  HR_RESTORED_MANAGER_UNAVAILABLE:'The restored HR Manager identity could not be verified. Recover the existing identity through the governed source.',
  HR_RESTORED_DIRECTOR_UNAVAILABLE:'The restored HR Director identity could not be verified. Recover the existing identity through the governed source.',
  HR_RESTORED_ACTOR_CONFLICT:'The restored HR actors are not independent. Resolve the identity conflict before opening People.',
  HR_SESSION_DESCRIPTOR_UNVERIFIED:'The isolated session descriptor could not be verified. Stop the runtime and retry without deleting business data.',
  HR_RUNTIME_START_TIMEOUT:'The isolated runtime did not become ready before its startup deadline. Refresh until shutdown completes, then retry.',
  HR_RUNTIME_EXITED:'The isolated runtime exited. Refresh or retry after checking its local runner diagnostics.',
});
const PRACTICE_LABELS = {STOPPED:'Stopped',STARTING:'Starting',READY:'Ready',STOPPING:'Stopping',EXPIRING:'Session expiring',FAILED:'Failed',SOURCE_CHANGED:'Source changed',SOURCE_UNVERIFIED:'Source unverified',CHECKING:'Checking source',UNAVAILABLE:'Unavailable'};
const PRACTICE_STATES = new Set(['STOPPED','STARTING','READY','STOPPING','EXPIRING','FAILED','SOURCE_CHANGED','SOURCE_UNVERIFIED']);
function practiceFailure(data) {
  if (data.status !== 'FAILED') return '';
  return (Object.hasOwn(PRACTICE_FAILURES,data.failure_code) ? PRACTICE_FAILURES[data.failure_code] : '') ||
    (Object.hasOwn(PRACTICE_PHASES,data.phase) ? PRACTICE_PHASES[data.phase]+ ' failed. Inspect local runner diagnostics before retrying.' :
      'The isolated HR company failed before a verified session was available. Inspect local runner diagnostics.');
}

/** Local, EOS-authorized synthetic practice controls; never a production execution grant. */
export default function FounderHrEngineeringTests({allComponents=false,area='all',tenantId,principalId} = {}) {
  const ROOT = allComponents ? PLATFORM_ROOT : HR_ROOT;
  const [job,setJob] = useState(initial);
  const [catalog,setCatalog] = useState([]);
  const [history,setHistory] = useState(null);
  const [selectedSuite,setSelectedSuite] = useState('');
  const [busy,setBusy] = useState(false);
  const [error,setError] = useState('');
  const [available,setAvailable] = useState(false);
  const [testRefresh,setTestRefresh] = useState('idle');
  const [companyRefresh,setCompanyRefresh] = useState('idle');
  const testRefreshLock = useRef(false);
  const companyRefreshLock = useRef(false);
  const [practice,setPractice] = useState({status:'CHECKING'});
  const [practiceProfile,setPracticeProfile] = useState('restored');
  const [practiceRole,setPracticeRole] = useState('hr_manager');
  const [practiceSession,setPracticeSession] = useState(null);
  const [practiceBusy,setPracticeBusy] = useState(false);
  const [practiceError,setPracticeError] = useState('');
  const [proofBusy,setProofBusy] = useState(false);
  const [proofMessage,setProofMessage] = useState('');
  const [recovery,setRecovery] = useState(null);
  const [recoveryReadState,setRecoveryReadState] = useState('idle');
  const [recoveryFailureCode,setRecoveryFailureCode] = useState('');
  const [recoveryBusy,setRecoveryBusy] = useState(false);
  const [recoveryMessage,setRecoveryMessage] = useState('');
  const [recoveryReason,setRecoveryReason] = useState('');
  const [replacementFields,setReplacementFields] = useState({legal_given_name:'',legal_family_name:'',contact_email:'',contact_phone:''});
  const frameRef = useRef(null);
  const gitRequest = useRef(null);
  const [git,setGit] = useState(null);
  const publicGitRecovery={GITHUB_RATE_LIMITED:'GitHub rate limit reached. Retry the source read after the provider limit resets.',
    GITHUB_ACCESS_DENIED:'GitHub denied this public source read. Check repository access before retrying.',
    GITHUB_NOT_FOUND:'GitHub could not verify the configured repository. Check its current identity.',
    GITHUB_REQUEST_TIMEOUT:'GitHub source read timed out. Retry when the connection is available.',
    GITHUB_DNS_TLS_OR_CONNECTION_FAILED:'GitHub connection could not be established. Check DNS, TLS and network access.',
    GITHUB_RESPONSE_LIMIT:'GitHub response exceeded the admitted size. Source verification is unavailable.',
    GITHUB_SOURCE_SCHEMA_UNVERIFIED:'GitHub source identity or workflow data could not be verified. Retry the source read.'};
  const [gitBusy,setGitBusy] = useState(false);
  const [gitError,setGitError] = useState('');
  useEffect(()=>()=>gitRequest.current?.abort(),[]);
  async function inspectGit(){
    if(gitBusy||!tenantId||!principalId)return;
    gitRequest.current?.abort();
    const controller=new AbortController();gitRequest.current=controller;
    setGitBusy(true);setGit(null);setGitError('');
    try{
      const {data}=await api.get('/engineering/local-tests/git',{
        headers:{'X-Tenant-ID':tenantId},forceNetworkRetry:true,signal:controller.signal,timeout:90000});
      if(controller.signal.aborted)return;
      const local=data?.local,remote=data?.public_github;
      const sha=value=>typeof value==='string'&&/^[a-f0-9]{40}$/.test(value);
      if(data?.schema!=='WILSY-LOCAL-ENGINEERING-GIT/V1'||data.tenant_id!==tenantId||data.principal_id!==principalId||
        data.repository!=='Mawilis/legal-doc-system'||data.execution_authorized!==false||data.production_certified!==false||
        !sha(local?.head_sha)||typeof local.tracked_clean!=='boolean'||(local.branch!==null&&
        (typeof local.branch!=='string'||! /^[A-Za-z0-9._/-]{1,180}$/.test(local.branch)))||
        !['OBSERVED','UNAVAILABLE'].includes(remote?.state)||!Array.isArray(remote.runs)||remote.runs.length>10||
        (remote.remote_head_sha!==null&&!sha(remote.remote_head_sha))||
        (remote.state==='UNAVAILABLE'&&(remote.remote_head_sha!==null||remote.runs.length!==0))||
        !remote.runs.every(run=>Number.isSafeInteger(run.id)&&run.id>0&&run.head_sha===local.head_sha&&typeof run.name==='string'&&
          ['queued','in_progress','completed','requested','waiting','pending'].includes(run.status)&&
          [null,'success','failure','cancelled','skipped','neutral','timed_out','action_required','stale','startup_failure'].includes(run.conclusion)))throw Error('GIT_OBSERVATION_INVALID');
      setGit(data);
    }catch(failure){
      if(!controller.signal.aborted)setGitError(failure?.response?.data?.detail==='ENGINEERING_GIT_CANONICAL_ORIGIN_REQUIRED'
        ?'The checkout origin is not the canonical WILSY repository.':failure?.response?.status===403
          ?'EOS denied current local platform Owner authority.':'Git source unavailable or observation could not be verified.');
    }finally{if(!controller.signal.aborted)setGitBusy(false);}
  }

  const refresh = useCallback(async (manual=false) => {
    if(testRefreshLock.current)return;
    testRefreshLock.current=true;
    if(manual===true)setTestRefresh('loading');
    try {
      const { data } = await api.get(ROOT);
      if (!data || !Array.isArray(data.catalog) || !data.job ||
          data.production_certified !== false) throw Error('ENGINEERING_EVIDENCE_INVALID');
      setCatalog(data.catalog);
      setJob(data.job);
      setHistory(data.history_state==='AVAILABLE' && Array.isArray(data.history) ? data.history : null);
      setAvailable(true);
      setError('');
      if(manual===true)setTestRefresh('success');
    } catch (failure) {
      setAvailable(false);
      setJob(initial);
      setCatalog([]);
      setHistory(null);
      const status = failure?.response?.status;
      setError(status === 404
        ? 'Local Engineering execution is unavailable. The non-production EOS service must be running.'
        : status === 403
          ? 'EOS did not authorize this Founder for Engineering test execution.'
          : 'Engineering test evidence source is unavailable.');
      if(manual===true)setTestRefresh('failed');
    }finally{testRefreshLock.current=false;}
  }, [ROOT]);

  const refreshPractice = useCallback(async (manual=false) => {
    if(companyRefreshLock.current)return;
    companyRefreshLock.current=true;
    if(manual===true)setCompanyRefresh('loading');
    try {
      const {data} = await api.get(COMPANY);
      if (data?.production_certified !== false || !PRACTICE_STATES.has(data.status)) {
        throw Error('ENGINEERING_HR_COMPANY_UNVERIFIED');
      }
      setPractice(data);
      if (data.status !== 'READY') setPracticeSession(null);
      setPracticeError(practiceFailure(data));
      if(manual===true)setCompanyRefresh('success');
    } catch(failure) {
      setPractice({status:'UNAVAILABLE'});
      setPracticeSession(null);
      const status = failure?.response?.status;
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
                : 'Transport unavailable · Check Vite on localhost:5173 can reach EOS on 127.0.0.1:9095. This is not an HR lifecycle failure.';
      setPracticeError([reason, sourceCause, publicCode ? 'EOS code: '+publicCode : '',
        detail ? 'EOS detail: '+detail : ''].filter(Boolean).join(' · '));
      if(manual===true)setCompanyRefresh('failed');
    }finally{companyRefreshLock.current=false;}
  }, []);
  useEffect(() => {
    if(area==='all'||area==='verification')refresh();
    if(area==='all'||area==='practice')refreshPractice();
  }, [area, refresh, refreshPractice]);
  useEffect(() => {
    if (job.status !== 'RUNNING' || !available) return undefined;
    const handle = setInterval(refresh, 1800);
    return () => clearInterval(handle);
  }, [job.status, available, refresh]);
  useEffect(() => {
    if (!['STARTING','READY','STOPPING','EXPIRING','SOURCE_CHANGED','SOURCE_UNVERIFIED'].includes(practice.status)) return undefined;
    const id = setInterval(refreshPractice, 1600);
    return () => clearInterval(id);
  }, [practice.status, refreshPractice]);
  useEffect(() => {
    if (practice.status !== 'READY' || !practice.origin) return undefined;
    let cancelled = false;
    setPracticeSession(null);
    api.get(COMPANY+'/session/'+practiceRole).then(({data})=>{
      if(!cancelled && data?.origin===practice.origin &&
         data?.role===practiceRole && data?.production_certified===false &&
         typeof data?.token==='string'){
        setPracticeSession(data);
      }
    }).catch(()=>{if(!cancelled)setPracticeError('The test HR role could not be authenticated.');});
    return ()=>{cancelled=true;};
  }, [practice.status,practice.origin,practiceRole]);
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
    if(practiceBusy || !['STOPPED','FAILED'].includes(practice.status) || practice.can_stop) return;
    setPracticeBusy(true);setPracticeError('');
    try {
      const {data}=practiceProfile==='restored' ? await api.post(COMPANY,{}) : await api.post(COMPANY+'?profile=durable',{});
      if(!PRACTICE_STATES.has(data?.status)||data?.production_certified!==false)
        throw Error('ENGINEERING_HR_COMPANY_START_UNVERIFIED');
      setPractice(data);
      setPracticeError(practiceFailure(data));
    } catch(failure){
      setPracticeError(failure?.response?.data?.detail==='ENGINEERING_SOURCE_TRACKED_CHANGES'
        ?'Source changes are not committed. Finish source verification before restarting; existing HR business data is preserved.'
        :failure?.response?.status===409
        ?'An HR practice session already exists. Refresh its status.'
        :'EOS did not confirm an isolated HR practice company start.');
    } finally {setPracticeBusy(false);}
  };
  const stopPractice = async () => {
    if(practiceBusy||!(practice.status==='READY'||practice.status==='STARTING'||practice.can_stop))return;
    setPracticeBusy(true);setPracticeError('');
    try {
      const {data}=await api.post(COMPANY+'/stop',{});
      if(!['STOPPING','STOPPED'].includes(data?.status)||data?.production_certified!==false)
        throw Error('ENGINEERING_HR_COMPANY_STOP_UNVERIFIED');
      setPractice(data);setPracticeSession(null);
    } catch {setPracticeError('EOS did not confirm the isolated practice company stop.');}
    finally{setPracticeBusy(false);}
  };

  const prepareSyntheticIdentityProof = async () => {
    if (proofBusy || practice.status !== 'READY') return;
    setProofBusy(true); setProofMessage(''); setPracticeError('');
    try {
      const {data} = await api.post(COMPANY+'/synthetic-identity-proof', {});
      if (data?.production_certified !== false || !data?.proof?.attestation || !data?.proof?.signature_base64
          || data?.verified?.signature_verified !== true || data?.verified?.accreditation_current !== true) {
        throw Error('ENGINEERING_SYNTHETIC_PROOF_UNVERIFIED');
      }
      const blob = new Blob([JSON.stringify(data.proof, null, 2)+'\n'], {type:'application/json'});
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url; link.download = 'Wilsy-Candidate-Identity-Proof.json';
      document.body.appendChild(link); link.click(); link.remove(); URL.revokeObjectURL(url);
      setProofMessage('Verified synthetic identity proof downloaded. It is valid only for this isolated practice environment.');
    } catch (failure) {
      const detail = failure?.response?.data?.detail;
      setProofMessage(detail === 'ENGINEERING_HR_PRACTICE_NOT_READY'
        ? 'Start and verify the isolated HR practice company before preparing the proof.'
        : 'The synthetic identity proof was not verified; no artifact was downloaded.');
    } finally { setProofBusy(false); }
  };

  const refreshRecovery = useCallback(async () => {
    if (!['READY','FAILED','STOPPED'].includes(practice.status)) return;
    setRecoveryReadState('loading');
    setRecoveryFailureCode('');
    try {
      const {data} = await api.post(COMPANY+'/applicant-profile-recovery', {});
      const original = data?.original;
      const bindingVerified = data?.production_certified === false
        && data?.source_binding_verified === true
        && original?.database_name === RESTORED_HR_DATABASE
        && typeof original?.tenant_id === 'string' && /^browser-tenant-[a-f0-9]{32}$/.test(original.tenant_id)
        && typeof original?.candidate_id === 'string' && /^CND-[A-F0-9]{32}$/.test(original.candidate_id)
        && original?.candidate_stage === 'INTERVIEW'
        && Number.isSafeInteger(original?.candidate_revision) && original.candidate_revision > 0
        && typeof original?.ciphertext_sha3_512 === 'string' && /^[a-f0-9]{128}$/.test(original.ciphertext_sha3_512);
      if (!bindingVerified) throw Error('ENGINEERING_RECOVERY_UNVERIFIED');
      setRecovery(data);
      setRecoveryReadState('verified');
      setRecoveryMessage('');
    } catch (failure) {
      const detail = failure?.response?.data?.detail;
      setRecovery(null);
      const code = typeof detail === 'string' && /^[A-Z][A-Z0-9_]{1,63}$/.test(detail)
        ? detail : failure?.message === 'ENGINEERING_RECOVERY_UNVERIFIED'
          ? 'ENGINEERING_RECOVERY_SOURCE_UNVERIFIED' : 'ENGINEERING_RECOVERY_PROPOSAL_UNAVAILABLE';
      setRecoveryFailureCode(code);
      setRecoveryReadState('error');
      setRecoveryMessage(code === 'ENGINEERING_HR_RESTORED_STATE_UNTRUSTED'
        ? 'The private restored-state descriptor could not be verified. Check its owner-only file and retry.'
        : code === 'ENGINEERING_HR_RESTORED_STATE_BINDING_INVALID'
          ? 'The restored tenant and fixed database binding did not match. No recovery action is available until the source is corrected.'
          : code === 'ENGINEERING_SYNTHETIC_RECOVERY_SOURCE_UNAVAILABLE'
            ? 'The isolated Mongo source could not be read. Restore its availability, then refresh the proposal.'
            : code === 'ENGINEERING_HR_RECOVERY_PROPOSAL_CONFLICT'
              ? 'The saved proposal conflicts with current custody evidence. Preserve the existing record and resolve the source discrepancy before retrying.'
              : 'The proposal could not be verified. No approval is available; retry the source read after correcting the reported condition.');
    }
  }, [practice.status]);

  useEffect(() => {
    if (['READY','FAILED','STOPPED'].includes(practice.status)) void refreshRecovery();
    else { setRecovery(null); setRecoveryMessage(''); }
  }, [practice.status, practice.origin, refreshRecovery]);

  const approveApplicantRecovery = async () => {
    if (recoveryBusy || recoveryReadState !== 'verified' || !recovery?.source_binding_verified
      || recovery?.status !== 'ORIGINAL_CUSTODY_UNAVAILABLE'
      || recovery?.original?.database_name !== RESTORED_HR_DATABASE
      || !/^browser-tenant-[a-f0-9]{32}$/.test(recovery?.original?.tenant_id || '')
      || !/^CND-[A-F0-9]{32}$/.test(recovery?.original?.candidate_id || '')
      || recovery?.original?.candidate_stage !== 'INTERVIEW'
      || !Number.isSafeInteger(recovery?.original?.candidate_revision)
      || !/^[a-f0-9]{128}$/.test(recovery?.original?.ciphertext_sha3_512 || '')) return;
    if (recoveryReason.trim().length < 12 || !replacementFields.legal_given_name.trim()
      || !replacementFields.legal_family_name.trim() || !replacementFields.contact_email.trim()) {
      setRecoveryMessage('Enter a reason of at least 12 characters and all required synthetic replacement fields.');
      return;
    }
    setRecoveryBusy(true); setRecoveryMessage('');
    try {
      const {data} = await api.post(COMPANY+'/applicant-profile-recovery', {
        decision:'APPROVE',
        expected_custody_fingerprint:recovery.original.ciphertext_sha3_512,
        expected_candidate_revision:recovery.original.candidate_revision,
        idempotency_key:'founder-applicant-recovery-'+crypto.randomUUID(),
        reason:recoveryReason.trim(),
        ...replacementFields,
        contact_phone:replacementFields.contact_phone.trim() || null,
      });
      if (data?.status !== 'SYNTHETIC_REPLACEMENT_AND_REBIND_VERIFIED'
        || data?.replacement_created === false || data?.candidate_rebound === false) throw Error('ENGINEERING_RECOVERY_EXECUTION_UNVERIFIED');
      setRecovery({...data, status:'SYNTHETIC_REPLACEMENT_AND_REBIND_VERIFIED'});
      setRecoveryMessage('Synthetic replacement and candidate rebind verified. Prepare the new identity proof before enrollment.');
    } catch (failure) {
      const detail = failure?.response?.data?.detail;
      setRecoveryMessage(detail === 'ENGINEERING_SYNTHETIC_RECOVERY_CANDIDATE_STALE'
        ? 'The candidate changed before approval. Refresh the proposal and reconcile the current source revision.'
        : detail === 'ENGINEERING_SYNTHETIC_RECOVERY_PROPOSAL_STALE'
          ? 'The custody proposal is stale. Refresh it before approving.'
          : 'Recovery was not committed; no replacement or rebind was accepted.');
    } finally { setRecoveryBusy(false); }
  };

  const run = async () => {
    if (!available || busy || job.status === 'RUNNING') return;
    setBusy(true);
    setError('');
    try {
      if (selectedSuite && !catalog.some(item=>item.id===selectedSuite)) throw Error('ENGINEERING_HR_SUITE_UNKNOWN');
      const {data} = await api.post(selectedSuite ? ROOT+'?suite='+encodeURIComponent(selectedSuite) : ROOT, {});
      if (data?.production_certified !== false || !data?.job?.id) {
        throw Error('ENGINEERING_START_UNVERIFIED');
      }
      setJob(data.job);
    } catch(failure) {
      const status=failure?.response?.status;
      setError(status === 409 ? 'A test run is active or the tracked source is not clean. Refresh the source before retrying.'
        : status === 403 ? 'Current EOS Owner authorization denied.'
        : 'Test run was not confirmed by EOS. No success has been recorded.');
    } finally { setBusy(false); }
  };

  const verificationPanel = <>
      <details open={allComponents || undefined}>
        <summary style={{fontSize:12,color:'#173c70',fontWeight:700,cursor:'pointer'}}>
          {allComponents?'Platform verification · all registered components':'Automated HR source and browser checks'}
        </summary>
        <div style={{display:'grid',gap:7,paddingTop:8}}>
          <div style={{display:'flex',gap:7,flexWrap:'wrap',alignItems:'end'}}>
            <label style={{fontSize:12,display:'grid',gap:3,flex:'1 1 240px'}}>
              Verification scenario
              <select value={selectedSuite} onChange={event=>setSelectedSuite(event.target.value)}
                disabled={!available||busy||job.status==='RUNNING'}
                style={{...button,minHeight:34}}>
                <option value="">{allComponents?'All registered source checks':'All HR checks'}</option>
                {catalog.map(item=><option key={item.id} value={item.id}>{item.label}{allComponents&&item.kind!=='SOURCE'?' · '+item.kind:''}</option>)}
              </select>
            </label>
            <button type="button" data-engineering-hr-action="true" style={button} onClick={()=>refresh(true)} disabled={testRefresh==='loading'} aria-busy={testRefresh==='loading'}>{testRefresh==='loading'?'Refreshing tests…':'Refresh tests'}</button>
            {testRefresh!=='idle'&&<span role="status" style={{...neutral,color:testRefresh==='success'?'#166534':testRefresh==='failed'?'#991b1b':'#334155'}}>{testRefresh==='loading'?'Reading test evidence…':testRefresh==='success'?'Test evidence refreshed':'Refresh failed'}</span>}
            <button type="button" data-engineering-hr-action="true"
              style={{...button,background:'#173f75',color:'#fff',
                opacity:(!available || busy || job.status==='RUNNING') ? 0.55 : 1}}
              onClick={run} disabled={!available||busy||job.status==='RUNNING'}>
              {job.status==='RUNNING'?'Practice checks running…':selectedSuite?'Run selected check':(allComponents?'Run all source checks':'Run HR practice checks')}
            </button>
          </div>
          {allComponents&&<p style={neutral}>Every registered source suite can be run separately. Database and browser checks require explicit selection; new components must register their source-owned checks. A passed check is not production certification.</p>}
          {error&&<p role="alert" style={{...neutral,color:'#94321d'}}>{error}</p>}
          <p style={neutral}>{catalog.length?catalog.length+' allowlisted checks · ':''}
            <strong data-engineering-result-state={job.status}>State: {job.status}</strong>
            {job.suite && !['HR','PLATFORM'].includes(job.suite)?' · '+(catalog.find(item=>item.id===job.suite)?.label||'Selected source check'):''}
            {job.source_revision?' · Source '+job.source_revision.slice(0,12):''}</p>
        </div>
      </details>
      {job.results?.length>0 && <div aria-label={allComponents?"Platform engineering test outcomes":"HR engineering test outcomes"}
        style={{display:'grid',gap:5}}>
        {job.results.map(item=><div key={item.suite} style={{display:'flex',
          justifyContent:'space-between',fontSize:12,gap:10}}>
          <span>{catalog.find(x=>x.id===item.suite)?.label||item.suite}
            {Number.isSafeInteger(item.duration_ms)?' · '+(item.duration_ms/1000).toFixed(1)+' s':''}
            {item.failure_code==='CHECK_TIMEOUT'?' · Execution deadline exceeded':item.failure_code==='CHECK_RUNTIME_UNAVAILABLE'?' · Runtime unavailable':item.failure_code==='CHECK_EVIDENCE_INVALID'?' · Evidence could not be validated':item.failure_code==='CHECK_FAILED_OR_EVIDENCE_UNVERIFIED'?' · Check or evidence failed':''}</span>
          <strong data-engineering-result-state={item.result} style={{color:item.result==='PASSED'?'#166534':'#991b1b'}}>
            {item.result}
          </strong>
        </div>)}
      </div>}
      {allComponents&&job.evidence_custody==='UNAVAILABLE'&&<p role="alert" style={neutral}>Verification completed, but durable receipt custody could not be confirmed.</p>}
      {allComponents&&<details>
        <summary style={{fontSize:12,fontWeight:700,cursor:'pointer'}}>Recent verification receipts</summary>
        {history===null?<p role="status" style={neutral}>Receipt history unavailable.</p>:history.length===0?<p style={neutral}>No completed platform receipts recorded locally.</p>:
          <div style={{display:'grid',gap:4,paddingTop:6}}>{history.map(item=><div key={item.id} style={{display:'flex',gap:8,flexWrap:'wrap',fontSize:12}}>
            <strong data-engineering-result-state={item.status}>{item.status==='PASSED'?'Passed':'Failed'}</strong>
            <span>Source {item.source_revision.slice(0,12)} · {item.passed} passed · {item.failed} failed</span>
            {Number.isSafeInteger(item.duration_ms)&&<span>{(item.duration_ms/1000).toFixed(1)} s</span>}
          </div>)}</div>}
        <p style={neutral}>Historical local test evidence; not a production release or current readiness assertion.</p>
      </details>}
  </>;

  return (
    <section aria-label="Founder HR engineering test execution" data-engineering-hr-native="true"
      style={{border:'1px solid #bbc9db',borderRadius:8,background:'#fff',padding:11,
        display:'grid',gap:8}}>
      <style>{`
        [data-hq-engineering-desk="true"] [data-engineering-hr-native="true"] strong:is([data-engineering-result-state="PASSED"],[data-engineering-result-state="READY"]) {color:#166534 !important;-webkit-text-fill-color:#166534 !important;}
        [data-hq-engineering-desk="true"] [data-engineering-hr-native="true"] strong:is([data-engineering-result-state="FAILED"],[data-engineering-result-state="UNAVAILABLE"],[data-engineering-result-state="SOURCE_UNVERIFIED"]) {color:#991b1b !important;-webkit-text-fill-color:#991b1b !important;}
        [data-hq-engineering-desk="true"] [data-engineering-hr-native="true"] strong:is([data-engineering-result-state="STARTING"],[data-engineering-result-state="RUNNING"],[data-engineering-result-state="STOPPING"]) {color:#173f75 !important;-webkit-text-fill-color:#173f75 !important;}
        [data-hq-engineering-desk="true"] [data-engineering-hr-native="true"] strong:is([data-engineering-result-state="STOPPED"],[data-engineering-result-state="EXPIRING"],[data-engineering-result-state="SOURCE_CHANGED"]) {color:#854d0e !important;-webkit-text-fill-color:#854d0e !important;}
        [data-hq-engineering-desk="true"] [data-engineering-hr-native="true"] [data-testid="applicant-custody-recovery"] [data-recovery-tone="success"] {color:#166534 !important;-webkit-text-fill-color:#166534 !important;}
        [data-hq-engineering-desk="true"] [data-engineering-hr-native="true"] [data-testid="applicant-custody-recovery"] [data-recovery-tone="attention"] {color:#854d0e !important;-webkit-text-fill-color:#854d0e !important;}
        [data-hq-engineering-desk="true"] [data-engineering-hr-native="true"] [data-testid="applicant-custody-recovery"] [data-recovery-tone="danger"] {color:#991b1b !important;-webkit-text-fill-color:#991b1b !important;}
        [data-hq-engineering-desk="true"] [data-engineering-hr-native="true"] p[role="alert"] {color:#94321d !important;-webkit-text-fill-color:#94321d !important;}
      `}</style>
      {allComponents&&<div hidden={area==='practice'} style={{display:area==='practice'?'none':'grid',gap:10}}>
        {tenantId&&principalId&&<section aria-label="WILSY Git source" style={{display:'grid',gap:6,paddingBottom:9,borderBottom:'1px solid #cbd5e1'}}>
          <div style={{display:'flex',gap:8,flexWrap:'wrap',alignItems:'center',justifyContent:'space-between'}}>
            <h2 style={{fontSize:14,margin:0}}>Git source & exact-head CI</h2>
            <button type="button" data-engineering-hr-action="true" style={{...button,background:'#173f75',color:'#fff'}} onClick={()=>void inspectGit()} disabled={gitBusy}>{gitBusy?'Checking Git…':'Inspect Git & CI'}</button>
          </div>
          <p style={neutral}>Read your canonical local checkout and public GitHub evidence. Private tenant repositories and workflow execution require independent App enrollment.</p>
          {gitError&&<p role="alert" style={neutral}>{gitError}</p>}
          {git&&<>
            <div style={{display:'flex',flexWrap:'wrap',gap:12,fontSize:12}}>
              <span>Branch: {git.local.branch||'Detached HEAD'}</span>
              <span>Commit: {git.local.head_sha.slice(0,12)}</span>
              <strong data-engineering-result-state={git.local.tracked_clean?'PASSED':'SOURCE_CHANGED'}>{git.local.tracked_clean?'Tracked files clean':'Tracked changes present'}</strong>
              <a href="https://github.com/Mawilis/legal-doc-system" target="_blank" rel="noreferrer" style={{color:'#173f75',textDecoration:'underline'}}>Open GitHub repository</a>
            </div>
            {git.public_github.state==='UNAVAILABLE'?<p role="status" data-engineering-semantic="danger" style={{...neutral,color:'#991b1b',WebkitTextFillColor:'#991b1b'}}>{publicGitRecovery[git.public_github.diagnostic?.code]||'Public GitHub source unavailable. Retry the source read when the connection is restored.'}</p>:<>
              <p style={neutral} data-engineering-semantic={git.public_github.remote_head_sha===git.local.head_sha?'success':'attention'}>
                {git.public_github.remote_head_sha===null?'No branch comparison for detached HEAD':git.public_github.remote_head_sha===git.local.head_sha?'Remote branch matches observed local commit':'Remote branch differs from observed local commit'} · {git.public_github.observed_at}
              </p>
              <strong style={{fontSize:12}}>Workflow runs for the local commit (up to 10)</strong>
              {git.public_github.runs.length===0?<p style={neutral}>No runs returned on this page.</p>:git.public_github.runs.map(run=><div key={run.id} style={{display:'flex',gap:8,justifyContent:'space-between',fontSize:12,flexWrap:'wrap'}}>
                <a href={'https://github.com/Mawilis/legal-doc-system/actions/runs/'+run.id} target="_blank" rel="noreferrer" style={{color:'#173f75',textDecoration:'underline'}}>{run.name}</a>
                <strong data-engineering-result-state={run.status!=='completed'?'RUNNING':run.conclusion==='success'?'PASSED':run.conclusion==='failure'?'FAILED':'SOURCE_CHANGED'}>{run.conclusion||run.status}</strong>
              </div>)}
            </>}
          </>}
        </section>}
        {verificationPanel}</div>}
      <div hidden={area==='verification'} style={{display:area==='verification'?'none':'grid',gap:8}}>
      <div style={{display:'flex',justifyContent:'space-between',alignItems:'center',flexWrap:'wrap',gap:8}}>
        <div>
          <h2 style={{fontSize:14,fontWeight:750,margin:0,color:'#172b46'}}>HR test business · Hire to Exit</h2>
          <p style={neutral}>Isolated People workspace · synthetic HR identities</p>
        </div>
        <div style={{display:'flex',gap:6,flexWrap:'wrap'}}>
          <button type="button" data-engineering-hr-action="true" style={button}
            onClick={()=>refreshPractice(true)} disabled={companyRefresh==='loading'} aria-busy={companyRefresh==='loading'}>{companyRefresh==='loading'?'Refreshing company…':'Refresh company'}</button>
          {companyRefresh!=='idle'&&<span role="status" style={{...neutral,color:companyRefresh==='success'?'#166534':companyRefresh==='failed'?'#991b1b':'#334155'}}>{companyRefresh==='loading'?'Reading company state…':companyRefresh==='success'?'Company state refreshed':'Refresh failed'}</span>}
          {(practice.status==='READY'||practice.status==='STARTING'||practice.can_stop)?
            <button type="button" data-engineering-hr-action="true" style={button}
              onClick={stopPractice} disabled={practiceBusy}>End test business</button>:
            <button type="button" data-engineering-hr-action="true"
              style={{...button,background:'#173f75',color:'#fff'}}
              onClick={startPractice}
              disabled={practiceBusy||!['STOPPED','FAILED'].includes(practice.status)}>
              {practice.status==='STARTING'?'Preparing test company…':'Start HR test business'}
            </button>}
        </div>
      </div>
      <div style={{display:'flex',alignItems:'center',gap:8,flexWrap:'wrap'}}>
        <label style={{fontSize:12,display:'flex',alignItems:'center',gap:6}}>Practice environment
          <select value={['STOPPED','FAILED'].includes(practice.status)&&!practice.can_stop ? practiceProfile : (practice.profile||practiceProfile)}
            disabled={practiceBusy||!['STOPPED','FAILED'].includes(practice.status)||practice.can_stop}
            onChange={event=>setPracticeProfile(event.target.value)} style={button}>
            <option value="restored">Restored HR company</option>
            <option value="durable">Persistent HR practice company</option>
          </select>
        </label>
        {(!['STOPPED','FAILED'].includes(practice.status)||practice.can_stop)&&<p style={neutral}>End the runtime before switching environments.</p>}
      </div>
      <p role="status" style={neutral}><strong data-engineering-result-state={practice.status}>Test company: {PRACTICE_LABELS[practice.status] || 'Unverified'}</strong>
        {Object.hasOwn(PRACTICE_PHASES,practice.phase)?' · '+PRACTICE_PHASES[practice.phase]:''}
        {Number.isInteger(practice.exit_code)?' · Exit '+practice.exit_code:''}</p>
      {practiceError&&<p role="alert" style={{...neutral,color:'#94321d'}}>{practiceError}</p>}
      {(practiceProfile==='restored'&&['READY','FAILED','STOPPED'].includes(practice.status))&&<details aria-label="Applicant custody recovery" data-testid="applicant-custody-recovery"
        style={{padding:9,border:'1px solid #cbd5e1',borderRadius:7,background:'#fff'}}>
        <summary style={{cursor:'pointer',fontSize:13,fontWeight:750,color:'#173c70'}}>Applicant custody recovery · open only when needed</summary>
        <div style={{display:'grid',gap:7,paddingTop:8}}>
        <div style={{display:'flex',justifyContent:'space-between',gap:8,flexWrap:'wrap',alignItems:'baseline'}}>
          <h3 style={{fontSize:14,margin:0,color:'#173c70'}}>Applicant custody recovery</h3>
          <strong data-recovery-read-state={recoveryReadState}
            data-recovery-tone={recoveryReadState==='error'?'danger':recoveryReadState==='verified'&&['ORIGINAL_CUSTODY_VERIFIED','SYNTHETIC_REPLACEMENT_AND_REBIND_VERIFIED'].includes(recovery?.status)?'success':'attention'}
            style={{color:recoveryReadState==='error'?'#991b1b':recoveryReadState==='verified'&&['ORIGINAL_CUSTODY_VERIFIED','SYNTHETIC_REPLACEMENT_AND_REBIND_VERIFIED'].includes(recovery?.status)?'#166534':'#854d0e'}}>
            {recoveryReadState==='loading'?'Reading recovery source…':recoveryReadState==='error'?'Recovery source unavailable':recoveryReadState!=='verified'?'Recovery proposal not verified':recovery?.status==='ORIGINAL_CUSTODY_UNAVAILABLE'?'Original custody unavailable':recovery?.status==='ORIGINAL_CUSTODY_VERIFIED'?'Original custody verified':recovery?.status==='SYNTHETIC_REPLACEMENT_AND_REBIND_VERIFIED'?'Synthetic replacement verified':'Recovery status requires review'}
          </strong>
        </div>
        {recoveryReadState==='loading'&&<p role="status" style={neutral}>Reading the owner-authorized restored source and candidate binding…</p>}
        {recoveryReadState==='error'&&<div role="alert" data-testid="applicant-recovery-error" style={{display:'grid',gap:5}}>
          <strong data-recovery-tone="danger" style={{...neutral,color:'#991b1b',WebkitTextFillColor:'#991b1b'}}>EOS code: {recoveryFailureCode}</strong>
          <p data-recovery-tone="danger" style={{...neutral,color:'#991b1b',WebkitTextFillColor:'#991b1b'}}>{recoveryMessage}</p>
        </div>}
        <div style={{display:'flex',gap:8,alignItems:'center',flexWrap:'wrap'}}>
          <button type="button" data-engineering-hr-action="true" data-testid="refresh-applicant-recovery"
            style={button} onClick={()=>void refreshRecovery()} disabled={recoveryReadState==='loading'||recoveryBusy}>
            {recoveryReadState==='loading'?'Reading proposal…':'Refresh recovery proposal'}
          </button>
        </div>
        {practice.status!=='READY'&&<p data-recovery-tone="attention" style={{...neutral,color:'#9a3412',WebkitTextFillColor:'#9a3412'}}>Runtime is {PRACTICE_LABELS[practice.status]||'not ready'}; only this separately authorized recovery path is available. Normal HR operations remain unavailable.</p>}
        {recovery?.original&&recoveryReadState==='verified'&&recovery.status==='ORIGINAL_CUSTODY_UNAVAILABLE'&&<>
          <p style={neutral}>Candidate <strong>{recovery.original.candidate_id}</strong> · stage {recovery.original.candidate_stage} · revision {recovery.original.candidate_revision}</p>
          <p style={neutral}>The original encrypted profile remains preserved. It was not decrypted and will never be represented as recovered.</p>
          <p style={{...neutral,overflowWrap:'anywhere'}}>Custody fingerprint: <code>{recovery.original.ciphertext_sha3_512}</code></p>
          {recovery.status==='ORIGINAL_CUSTODY_UNAVAILABLE'&&<p data-testid="applicant-recovery-custody-failure" style={{...neutral,color:'#991b1b',WebkitTextFillColor:'#991b1b'}}>Original custody failure: {recovery.custody_failure_code||'APPLICANT_CUSTODY_UNAVAILABLE'}</p>}
          <p style={{...neutral,color:'#9a3412',WebkitTextFillColor:'#9a3412'}}>Approval consequence: a new synthetic encrypted profile will be created, the candidate revision will advance, the prior proof will be invalidated for enrollment, and interview source reconciliation will be required.</p>
          <div style={{display:'grid',gridTemplateColumns:'repeat(auto-fit,minmax(180px,1fr))',gap:7}}>
            {[
              ['legal_given_name','Synthetic given name',true],
              ['legal_family_name','Synthetic family name',true],
              ['contact_email','Synthetic email',true],
              ['contact_phone','Synthetic phone (optional)',false],
            ].map(([key,label,required])=><label key={key} style={{display:'grid',gap:3,fontSize:12,color:'#344563'}}>{label}{required?' *':''}
              <input value={replacementFields[key]} onChange={event=>setReplacementFields(value=>({...value,[key]:event.target.value}))}
                autoComplete="off" style={{...button,minHeight:36,fontWeight:400}} />
            </label>)}
          </div>
          <label style={{display:'grid',gap:3,fontSize:12,color:'#344563'}}>Founder recovery reason *
            <textarea value={recoveryReason} onChange={event=>setRecoveryReason(event.target.value)} rows={3}
              placeholder="Explain why this synthetic custody replacement is authorized."
              style={{...button,minHeight:72,fontWeight:400,resize:'vertical'}} />
          </label>
          <div style={{display:'flex',gap:8,alignItems:'center',flexWrap:'wrap'}}>
            <button type="button" data-engineering-hr-action="true" data-testid="approve-applicant-custody-recovery"
              style={{...button,background:'#173f75',color:'#fff'}} onClick={approveApplicantRecovery}
              disabled={recoveryBusy || recoveryReadState!=='verified' || !recovery?.source_binding_verified
                || recovery?.status!=='ORIGINAL_CUSTODY_UNAVAILABLE'
                || recovery?.original?.database_name!==RESTORED_HR_DATABASE
                || !/^browser-tenant-[a-f0-9]{32}$/.test(recovery?.original?.tenant_id||'')
                || !/^CND-[A-F0-9]{32}$/.test(recovery?.original?.candidate_id||'')
                || recovery?.original?.candidate_stage!=='INTERVIEW'
                || !Number.isSafeInteger(recovery?.original?.candidate_revision)
                || !/^[a-f0-9]{128}$/.test(recovery?.original?.ciphertext_sha3_512||'')
                || recoveryReason.trim().length<12 || !replacementFields.legal_given_name.trim()
                || !replacementFields.legal_family_name.trim() || !replacementFields.contact_email.trim()}>
              {recoveryBusy?'Executing governed recovery…':'Approve synthetic replacement and rebind'}
            </button>
          </div>
        </>}
        {recovery?.status==='SYNTHETIC_REPLACEMENT_AND_REBIND_VERIFIED'&&recoveryReadState==='verified'&&<>
          <p data-recovery-tone="success" style={{...neutral,color:'#166534',WebkitTextFillColor:'#166534',fontWeight:700}}>New encrypted synthetic profile and candidate rebind verified. The original profile ciphertext remains unchanged.</p>
          <p style={neutral}>Candidate <strong>{recovery.candidate_id||recovery.original?.candidate_id}</strong> · current revision <strong>{recovery.candidate_revision_after}</strong></p>
          <details><summary style={{...neutral,cursor:'pointer'}}>Recovery evidence</summary><p style={{...neutral,overflowWrap:'anywhere'}}>Replacement profile: <code>{recovery.replacement_profile_reference||recovery.proof_profile_reference}</code></p><p style={{...neutral,overflowWrap:'anywhere'}}>Original custody fingerprint: <code>{recovery.original?.ciphertext_sha3_512}</code></p></details>
          {recovery.interview_reconciliation_required&&<p data-recovery-tone="attention" style={{...neutral,color:'#9a3412',WebkitTextFillColor:'#9a3412'}}>Interview reconciliation is required through the interview lifecycle authority before enrollment continues.</p>}
        </>}
        {recoveryMessage&&recoveryReadState!=='error'&&recovery?.status!=='SYNTHETIC_REPLACEMENT_AND_REBIND_VERIFIED'&&<p role="status" data-recovery-tone="danger" style={{...neutral,color:'#991b1b',WebkitTextFillColor:'#991b1b'}}>{recoveryMessage}</p>}
        </div>
      </details>}
      {practice.status==='READY'&&practice.origin&&
        <div aria-label="Isolated real HR practice application" style={{display:'grid',gap:7}}>
          <label style={{fontSize:12,fontWeight:700,color:'#172b46'}}>
            Work capacity
            <select value={practiceRole} onChange={e=>setPracticeRole(e.target.value)}
              style={{...button,marginLeft:8}}>
              <option value="hr_manager">HR Manager</option>
              <option value="hr_director">HR Director</option>
            </select>
          </label>
          {practiceSession?
            <iframe ref={frameRef} key={practiceRole+'-'+practice.origin}
              title="Isolated HR practice company - real WILSY People application"
              src={practice.origin+'/__wilsy_hr_practice'}
              style={{border:'1px solid #b7c4d5',borderRadius:8,width:'100%',height:680,
                background:'#fff'}}
              referrerPolicy="no-referrer"/>:
            <p role="status" style={neutral}>Verifying the selected test worker's EOS authority…</p>}

          <div style={{display:'flex',gap:8,alignItems:'center',flexWrap:'wrap',paddingTop:4,borderTop:'1px solid #d7e0ec'}}>
            <button type="button" data-engineering-hr-action="true" style={{...button,background:'#173f75',color:'#fff'}}
              onClick={prepareSyntheticIdentityProof} disabled={proofBusy || practice.status!=='READY'}>
              {proofBusy?'Preparing proof…':'Prepare synthetic identity proof'}
            </button>
            {proofMessage&&<span role="status" style={{...neutral,color:proofMessage.includes('downloaded')?'#166534':'#94321d',WebkitTextFillColor:proofMessage.includes('downloaded')?'#166534':'#94321d'}}>{proofMessage}</span>}
          </div>

        </div>}
      <details>
        <summary style={{fontSize:12,color:'#173c70',fontWeight:700,cursor:'pointer'}}>
          Hire-to-exit journey · evidence requirements
        </summary>
        <p style={{...neutral,marginTop:6}}>Ending the runtime retains the existing company database. This environment does not affect the Founder tenant or certify production.</p>
        {practice.source_revision&&<p style={neutral}>Source revision: {practice.source_revision}</p>}
        <ol style={{margin:'7px 0 0',paddingLeft:20,display:'grid',gap:4,fontSize:12,color:'#344563'}}>
          {HR_JOURNEY.map(stage=><li key={stage}>
            <span>{stage}</span>
            <span style={{marginLeft:8,color:'#854d0e'}}>Not certified</span>
          </li>)}
        </ol>
      </details>
      {!allComponents&&verificationPanel}
      <p style={{...neutral,fontSize:11}}>
        Production certified: No.
      </p>
      </div>
    </section>
  );
}
/* ARTIFACT: client/src/components/engineering/FounderHrEngineeringTests.jsx
 * VERSION: v1.19.0-RECOVERY-SEMANTIC-RECEIPT
 * AUTHORITY BOUNDARY: EOS-only job admission; never browser authority.
 * TENANT POSTURE: Local synthetic test company only.
 * FAIL-CLOSED POSTURE: Unverified state cannot open the HR workspace.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
