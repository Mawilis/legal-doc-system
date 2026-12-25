/**
 * TITLE: WILSY OS Engineering department designation settings
 * VERSION: v1.0.0-AUDITED-DEPARTMENT-SETTINGS
 * AUTHORITY: EOS canonical department source and conjunctive profile/Projects IAM.
 * EPITOME: Select named active departments for Engineering without classifying by name or purpose.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/engineering/EngineeringDepartmentSettings.jsx
 * COLLABORATION / OWNERSHIP: Headquarters Engineering, Projects router, canonical department audit.
 * CERTIFICATION / UPDATE DATE: 2026-12-14
 * CHANGELOG: v1.0.0-AUDITED-DEPARTMENT-SETTINGS introduces revision-guarded designation and independent receipt/current-state readback; uncertain commands reconcile by GET only.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: No secrets, actor overrides, browser persistence or raw ID entry.
 * TENANT BOUNDARY: Exact authenticated tenant/principal; parent keys by current session/capacity.
 * AUTHORITY BOUNDARY: EOS authorizes each request; selection grants no task command or work-purpose authority.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import React, { useEffect, useRef, useState } from 'react';
import api from '../../services/api.js';

const PATH = '/projects/operating-workspaces/engineering/departments';
const ID = /^dept-[0-9a-f]{32}$/;
const HASH = /^[0-9a-f]{128}$/;
const field = {minHeight:36,border:'1px solid #94a3b8',borderRadius:6,padding:'6px 10px',color:'#142b49',background:'#fff'};

function validate(data, tenantId, principalId) {
  if (data?.schema !== 'WILSY-ENGINEERING-DEPARTMENT-CONFIGURATION/V1'
    || data.tenant_id !== tenantId || data.principal_id !== principalId
    || !Array.isArray(data.items) || data.items.length > 100
    || new Set(data.items.map(item=>item?.department_id)).size !== data.items.length
    || !data.items.every(item=>ID.test(item?.department_id || '')
      && typeof item.name === 'string' && item.name.trim() === item.name
      && item.name.length >= 2 && item.name.length <= 100
      && Number.isSafeInteger(item.revision) && item.revision >= 1 && item.status === 'ACTIVE'
      && (item.designation === null || (typeof item.designation?.enabled === 'boolean'
        && item.designation.department_revision === item.revision && HASH.test(item.designation.evidence_ref || ''))))) {
    throw Error('ENGINEERING_DEPARTMENT_CONFIGURATION_INVALID');
  }
  return data;
}

/**
 * @description Configure multiple active canonical departments through independently authorized EOS commands.
 * @collaboration Headquarters mounts on explicit settings entry and keys by current authenticated scope.
 * @institutional Preserve named department identity, durable audit and receipt uncertainty without browser authority.
 * @param {object} props Exact tenant/principal and a callback after verified current readback.
 * @returns {React.ReactElement} Compact source-backed settings; denial and unavailability remain explicit.
 */
export default function EngineeringDepartmentSettings({tenantId,principalId,onVerified}) {
  const [data,setData]=useState(null),[selected,setSelected]=useState('');
  const [busy,setBusy]=useState(false),[state,setState]=useState(['neutral','Checking department authority…']);
  const pending=useRef(null),live=useRef(false),inflight=useRef(false);
  const current=data?.items.find(item=>item.department_id===selected);
  const config=(key,signal)=>({headers:{'X-Tenant-ID':tenantId,...(key?{'Idempotency-Key':key}:{})},forceNetworkRetry:true,...(signal?{signal}:{})});
  function failure(error) {
    return error?.response?.status===403?'Department configuration denied. Ask an authorized tenant Owner.':
      error?.response?.status===401?'Authenticate again to configure departments.':
      'Department source unavailable or evidence invalid. Refresh to verify current state.';
  }
  async function read(command=null,signal) {
    const response=await api.get(PATH,config(command?.key,signal));
    if(!live.current || signal?.aborted)return;
    const value=validate(response.data,tenantId,principalId);
    setData(value);setSelected(previous=>value.items.some(item=>item.department_id===previous)?previous:'');
    if(command) {
      const receipt=value.receipt;
      if(!receipt || receipt.command_id!==command.key || receipt.department_id!==command.departmentId
        || receipt.department_revision!==command.revision+1 || receipt.enabled!==command.enabled
        || !HASH.test(receipt.evidence_ref || '')) {
        setState(['attention','Command outcome unverified. Reconcile before another change.']);
        return;
      }
      pending.current=null;
      const row=value.items.find(item=>item.department_id===command.departmentId);
      if(row?.revision===receipt.department_revision && row.designation?.evidence_ref===receipt.evidence_ref
        && row.designation.enabled===command.enabled) {
        setState(['success',command.enabled?'Engineering designation saved and independently verified.':'Engineering designation removed and independently verified.']);
        onVerified?.();
      } else {
        setState(['attention','Command recorded; the department has since changed. Review current configuration.']);
      }
    } else setState(['neutral',value.items.length?'Choose an active department.':'No active departments are available. Create a department in Projects first.']);
  }
  useEffect(()=>{
    live.current=true;
    const controller=new AbortController();
    read(null,controller.signal).catch(error=>{if(live.current&&!controller.signal.aborted)setState(['danger',failure(error)]);});
    return()=>{live.current=false;controller.abort();};
  },[tenantId,principalId]);
  async function reconcile() {
    if(inflight.current)return;
    inflight.current=true;setBusy(true);
    try {await read(pending.current);} catch(error){if(live.current)setState(['danger',failure(error)]);}
    finally {inflight.current=false;if(live.current)setBusy(false);}
  }
  async function save() {
    if(inflight.current || pending.current || !current)return;
    const command={key:crypto.randomUUID(),departmentId:current.department_id,revision:current.revision,enabled:current.designation?.enabled!==true};
    pending.current=command;inflight.current=true;setBusy(true);setState(['progress','Saving department designation…']);
    try {
      await api.post('/projects/departments/'+command.departmentId+'/operating-workspaces/engineering',
        {expected_revision:command.revision,enabled:command.enabled},config(command.key));
      if(live.current)await read(command);
    } catch(error) {
      if(live.current) {
        const status=error?.response?.status;
        if([401,403,404,409,422].includes(status))pending.current=null;
        setState(['danger',status===409?'Department revision changed. Refresh before saving.':
          pending.current?'Command outcome unverified. Use Reconcile designation; no command will be replayed.':failure(error)]);
      }
    } finally {inflight.current=false;if(live.current)setBusy(false);}
  }
  return <section aria-label="Engineering department configuration" style={{display:'grid',gap:8,padding:'8px 0'}}>
    <h3 style={{fontSize:14,margin:0}}>Engineering departments</h3>
    <p role="status" aria-live="polite" data-engineering-semantic={state[0]} style={{fontSize:13,margin:0}}>{state[1]}</p>
    {data&&<>
      <label style={{fontSize:13,display:'flex',gap:8,flexWrap:'wrap',alignItems:'center'}}>Department
        <select aria-label="Department to designate" style={field} value={selected} disabled={busy||Boolean(pending.current)} onChange={event=>setSelected(event.target.value)}>
          <option value="">Choose department</option>
          {data.items.map(item=><option key={item.department_id} value={item.department_id}>{item.name}{data.items.filter(other=>other.name===item.name).length>1?' · '+item.department_id.slice(-8):''}</option>)}
        </select>
      </label>
      {current&&<p data-engineering-semantic={current.designation?.enabled?'success':'attention'} style={{fontSize:13,margin:0}}>{current.designation?.enabled?'Designated for Engineering':'Engineering designation required'}</p>}
      <div style={{display:'flex',gap:6,flexWrap:'wrap'}}>
        <button type="button" disabled={!current||busy||Boolean(pending.current)} onClick={save}>{current?.designation?.enabled?'Remove Engineering designation':'Designate for Engineering'}</button>
        <button type="button" disabled={busy} onClick={reconcile}>{pending.current?'Reconcile designation':'Refresh departments'}</button>
      </div>
      <details><summary>Current Engineering departments ({data.items.filter(item=>item.designation?.enabled).length})</summary>
        <ul>{data.items.filter(item=>item.designation?.enabled).map(item=><li key={item.department_id}>{item.name} · {item.department_id.slice(-8)}</li>)}</ul>
      </details>
    </>}
    {!data&&<button type="button" disabled={busy} onClick={reconcile}>Retry department source</button>}
  </section>;
}

/* ARTIFACT: EngineeringDepartmentSettings.jsx
 * VERSION: v1.0.0-AUDITED-DEPARTMENT-SETTINGS
 * AUTHORITY BOUNDARY: EOS alone authorizes configuration; no task or financial grants.
 * TENANT POSTURE: Exact authenticated tenant/principal; no persistent browser state.
 * FAIL-CLOSED POSTURE: Invalid/denied source blocks edits; uncertain commands reconcile through reads.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
