/**
 * TITLE: WILSY Headquarters Founder HR Engineering Test Console
 * VERSION: v1.1.0-HR-PRACTICE-COMPANY-JOURNEY
 * AUTHORITY: EOS owns current Founder IAM and local source test execution.
 * EPITOME: Run the real allowlisted synthetic HR source suites from HQ;
 *          do not open extra tabs or represent a test as a deployment.
 * ABSOLUTE CANONICAL PATH: client/src/components/engineering/FounderHrEngineeringTests.jsx
 * CERTIFICATION / UPDATE DATE: 2026-12-08
 * CHANGELOG: v1.1.0-HR-PRACTICE-COMPANY-JOURNEY makes normal hire-to-exit business stages the primary Engineering HR scope, exposes genuine disposable HR Manager/Director browser evidence separately from unit source tests, and prevents screen-opening from falsely certifying employment admission or exit.
 * SECURITY: Frontend is not authority; EOS rejects production, remote, nonowner.
 * TENANT: Does not create or alter any real HR, applicant or employee record.
 */
import React, { useCallback, useEffect, useState } from 'react';
import api from '../../services/api.js';

const ROOT = '/api/engineering/local-tests/hr';
const neutral = { fontSize:12, color:'#344563', margin:0 };
const button = { fontSize:13, minHeight:34, padding:'6px 11px', borderRadius:7,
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

export default function FounderHrEngineeringTests() {
  const [job,setJob] = useState(initial);
  const [catalog,setCatalog] = useState([]);
  const [busy,setBusy] = useState(false);
  const [error,setError] = useState('');
  const [available,setAvailable] = useState(false);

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

  useEffect(() => { refresh(); }, [refresh]);
  useEffect(() => {
    if (job.status !== 'RUNNING' || !available) return undefined;
    const handle = setInterval(refresh, 1800);
    return () => clearInterval(handle);
  }, [job.status, available, refresh]);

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
      <style>{`\n        [data-hq-engineering-desk="true"] [data-engineering-hr-native="true"] strong[data-engineering-result-state="PASSED"] {color:#166534 !important;-webkit-text-fill-color:#166534 !important;}\n        [data-hq-engineering-desk="true"] [data-engineering-hr-native="true"] strong[data-engineering-result-state="FAILED"] {color:#991b1b !important;-webkit-text-fill-color:#991b1b !important;}\n        [data-hq-engineering-desk="true"] [data-engineering-hr-native="true"] p[role="alert"] {color:#94321d !important;-webkit-text-fill-color:#94321d !important;}\n      `}</style>\n      <div style={{display:'flex',justifyContent:'space-between',alignItems:'center',
        flexWrap:'wrap',gap:8}}>
        <div>
          <h2 style={{fontSize:14,fontWeight:750,margin:0,color:'#172b46'}}>HR practice company · Hire to Exit</h2>
          <p style={neutral}>Test the actual business journey with separately authorized test workers and disposable records. Live company data stays untouched.</p>
        </div>
        <div style={{display:'flex',gap:7}}>
          <button type="button" data-engineering-hr-action="true" style={button} onClick={refresh}>Refresh</button>
          <button type="button" data-engineering-hr-action="true" style={{...button,background:'#173f75',color:'#fff',
            opacity:(!available || busy || job.status==='RUNNING') ? 0.55 : 1}}
            onClick={run} disabled={!available||busy||job.status==='RUNNING'}>
            {job.status==='RUNNING'?'Practice checks running…':'Run HR practice checks'}
          </button>
        </div>
      </div>
      {error && <p role="alert" style={{...neutral,color:'#94321d'}}>{error}</p>}
      <p style={neutral}>
        {catalog.length ? catalog.length+' controlled source and browser checks · ' : ''}
        <strong>State: {job.status}</strong>
        {job.source_revision ? ' · Source '+job.source_revision.slice(0,12) : ''}
      </p>
      <details>
        <summary style={{fontSize:12,color:'#173c70',fontWeight:700,cursor:'pointer'}}>
          Hire-to-exit business stages · certification coverage
        </summary>
        <ol style={{margin:'7px 0 0',paddingLeft:20,display:'grid',gap:4,fontSize:12,color:'#344563'}}>
          {HR_JOURNEY.map((stage,index)=><li key={stage}>
            <span>{stage}</span>
            <span style={{marginLeft:8,color:'#854d0e'}}>Lifecycle not yet certified</span>
          </li>)}
        </ol>
      </details>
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
 * VERSION: v1.1.0-HR-PRACTICE-COMPANY-JOURNEY
 * AUTHORITY BOUNDARY: EOS-only job admission; never browser authority.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
