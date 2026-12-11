#!/usr/bin/env python3
# TITLE: Candidate intake source synchronization
# VERSION: v1.0.0-CANDIDATE-INTAKE-SYNC
# AUTHORITY: Wilsy OS Core Governance
# EPITOME: Apply bounded candidate intake changes to local dashboard.
# ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/scripts/wilsy-mac-sync-candidate-intake.py
# COLLABORATION / OWNERSHIP: HR frontend engineering.
# CERTIFICATION / UPDATE DATE: 2026-12-11
# CHANGELOG: v1.0.0-CANDIDATE-INTAKE-SYNC preserves local dashboard changes.
# COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
# SECURITY / PRIVACY POSTURE: Local source backup only; no applicant records read.
# TENANT BOUNDARY: Existing EOS scope verification retained.
# AUTHORITY BOUNDARY: No new business authority.
# FINANCIAL AUTHORITY BOUNDARY: No financial execution.
from pathlib import Path
from datetime import datetime
import json, shutil, subprocess, tempfile
p=Path('client/src/components/hr/HrDashboard.jsx')
new=p.read_text()
for a,b in json.loads("[[\"if(kind==='candidateCreate' && (!isVerifiedReadState(datasetReadStates.jobOpenings)\",\"const linkedIntakeRole=kind==='candidateCreate'&&item ? datasets.jobOpenings.items.find(role=>role.id===item.id&&role.status==='APPROVED') : null;\\n    if(kind==='candidateCreate' && item && !linkedIntakeRole) return;\\n    if(kind==='candidateCreate' && (!isVerifiedReadState(datasetReadStates.jobOpenings)\"],[\"candidateCreate: { requisition_id: '', source: '',\",\"candidateCreate: { requisition_id: linkedIntakeRole?.id || '', source: '',\"],[\"? <button type=\\\"button\\\" onClick={() => changeTab('candidates')}\\n                                style={{backgroundColor:'#173c70'\",\"? <button type=\\\"button\\\" disabled={!canPrepareHiringCandidate || !hiringApprovedRoles.some(role=>role.id===item.id)} onClick={() => {changeTab('candidates');beginHiringCommand('candidateCreate',item);}}\\n                                style={{backgroundColor:'#173c70'\"],[\"<div className=\\\"wilsyCandidateIntro md:col-span-2\\\">\\n                    <p className=\\\"wilsyCandidateStep\\\">Candidate intake · New application</p>\\n                    <h3>Register applicant</h3>\\n                    <p>Link an approved role, capture the applicant’s details and submit to the protected candidate register.</p>\\n                  </div>\",\"\"],[\"Encryption configuration present · final admission still verified by EOS\",\"Encryption configured · custody pending\"],[\"? 'The platform is configured; only successful encrypted creation and persisted readback confirm custody.'\",\"? <details><summary style={{cursor:'pointer'}}>Custody details</summary>The platform is configured; only successful encrypted creation and persisted readback confirm custody.</details>\"],[\"<p className=\\\"wilsyCandidateHelper\\\">Only currently verified approved requisitions for this employer are available.</p>\",\"\"],[\"<small>Application source is recorded for audit.</small>\",\"\"],[\".wilsyCandidateIntake > header {padding:14px 21px !important;min-height:75px !important;}\",\".wilsyCandidateIntake > header {padding:10px 18px !important;min-height:58px !important;}\"],[\"font-size:22px !important;line-height:1.25 !important;font-weight:800\",\"font-size:18px !important;line-height:1.25 !important;font-weight:800\"],[\"width:100%;min-height:45px;border:1px solid #9eb3cf\",\"width:100%;min-height:38px;border:1px solid #9eb3cf\"],[\".wilsyCandidateIntake > form {gap:14px !important;padding-top:15px !important;}\",\".wilsyCandidateIntake > form {gap:9px !important;padding-top:10px !important;}\"],[\"<HrApplicantPhoneField country={hiringForm.contact_phone_country||'ZA'}\",\"<details className=\\\"md:col-span-2\\\" open={hiringForm.contact_phone?true:undefined}><summary style={{cursor:'pointer',fontSize:13,fontWeight:650,color:'#173c70'}}>Phone number (optional)</summary><HrApplicantPhoneField country={hiringForm.contact_phone_country||'ZA'}\"],[\"onChange={value=>setHiringForm(previous=>({...previous,contact_phone:value}))}/>\",\"onChange={value=>setHiringForm(previous=>({...previous,contact_phone:value}))}/></details>\"]]"):
    if b and b in new:
        continue
    if not b and a not in new:
        continue
    if new.count(a)!=1:
        raise SystemExit('STOP: source anchor mismatch: '+a[:120])
    new=new.replace(a,b,1)
with tempfile.TemporaryDirectory() as d:
    t=Path(d)/p.name
    t.write_text(new)
    subprocess.run(['node','-e',"require('@babel/parser').parse(require('fs').readFileSync(process.argv[1],'utf8'),{sourceType:'module',plugins:['jsx']});console.log('JSX_SYNTAX_VERIFIED')",str(t)],cwd='client',check=True)
backup=Path.home()/'wilsy-hr-checkpoints'/('HrDashboard-before-candidate-intake-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.jsx')
backup.parent.mkdir(parents=True,exist_ok=True)
shutil.copy2(p,backup)
t=p.with_suffix('.jsx.sync-tmp')
t.write_text(new)
t.chmod(p.stat().st_mode & 0o777)
t.replace(p)
print('WILSY_CANDIDATE_INTAKE_SYNC_COMPLETE')
# ARTIFACT: scripts/wilsy-mac-sync-candidate-intake.py
# VERSION: v1.0.0-CANDIDATE-INTAKE-SYNC
# AUTHORITY BOUNDARY: Local source only.
# TENANT POSTURE: Existing EOS checks retained.
# FAIL-CLOSED POSTURE: Unique anchors and JSX parsing required.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
