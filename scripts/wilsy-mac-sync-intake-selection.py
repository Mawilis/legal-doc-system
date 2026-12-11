#!/usr/bin/env python3
# TITLE: Candidate intake selection sync
# VERSION: v1.0.0-INTAKE-SELECTION-SYNC
# AUTHORITY: Wilsy OS Core Governance
# EPITOME: Apply bounded requisition selection changes to local source.
# ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/scripts/wilsy-mac-sync-intake-selection.py
# COLLABORATION / OWNERSHIP: HR frontend engineering.
# CERTIFICATION / UPDATE DATE: 2026-12-11
# CHANGELOG: v1.0.0-INTAKE-SELECTION-SYNC preserves divergent dashboard source.
# COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
# SECURITY / PRIVACY POSTURE: Local source backup only.
# TENANT BOUNDARY: Existing exact tenant verification retained.
# AUTHORITY BOUNDARY: No new authorization.
# FINANCIAL AUTHORITY BOUNDARY: No financial execution.
from pathlib import Path
from datetime import datetime
import json, shutil, subprocess, tempfile
p=Path('client/src/components/hr/HrDashboard.jsx')
new=p.read_text()
for a,b in json.loads("[[\"const linkedIntakeRole=kind==='candidateCreate'&&item ? datasets.jobOpenings.items.find(role=>role.id===item.id&&role.status==='APPROVED') : null;\",\"const approvedIntakeRoles=kind==='candidateCreate'&&isVerifiedReadState(datasetReadStates.jobOpenings)&&!datasetReadStates.jobOpenings.revalidating ? datasets.jobOpenings.items.filter(role=>role.status==='APPROVED'&&typeof role.id==='string'&&role.id.length>0) : [];\\n    const linkedIntakeRole=kind==='candidateCreate' ? (item ? approvedIntakeRoles.find(role=>role.id===item.id) : approvedIntakeRoles.length===1&&!datasets.jobOpenings.hasMore&&datasets.jobOpenings.offset===0&&datasets.jobOpenings.total===datasets.jobOpenings.items.length ? approvedIntakeRoles[0] : null) : null;\"],[\"onClick={() => {changeTab('candidates');beginHiringCommand('candidateCreate',item);}}\",\"onClick={() => beginHiringCommand('candidateCreate',item)}\"],[\"{role.title} · {role.department||'Department unavailable'}\",\"{role.title} · {(workforceStructureStatus==='VERIFIED'&&workforceStructure?.tenant_id===tenantId ? workforceStructure.items.find(row=>row.kind==='DEPARTMENT'&&row.record_id===role.department)?.name : null)||role.department||'Department unavailable'}\"],[\"<span>{role.department||'Department unavailable'} · {role.id}</span>\",\"<span>{(workforceStructureStatus==='VERIFIED'&&workforceStructure?.tenant_id===tenantId ? workforceStructure.items.find(row=>row.kind==='DEPARTMENT'&&row.record_id===role.department)?.name : null)||role.department||'Department unavailable'}</span>\"]]"):
    if b in new:
        continue
    if new.count(a)!=1:
        raise SystemExit('STOP: source anchor mismatch: '+a[:120])
    new=new.replace(a,b,1)
with tempfile.TemporaryDirectory() as d:
    t=Path(d)/p.name
    t.write_text(new)
    subprocess.run(['node','-e',"require('@babel/parser').parse(require('fs').readFileSync(process.argv[1],'utf8'),{sourceType:'module',plugins:['jsx']});console.log('JSX_SYNTAX_VERIFIED')",str(t)],cwd='client',check=True)
backup=Path.home()/'wilsy-hr-checkpoints'/('HrDashboard-before-intake-selection-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.jsx')
backup.parent.mkdir(parents=True,exist_ok=True)
shutil.copy2(p,backup)
t=p.with_suffix('.jsx.sync-tmp')
t.write_text(new)
t.chmod(p.stat().st_mode & 0o777)
t.replace(p)
print('WILSY_INTAKE_SELECTION_SYNC_COMPLETE')
# ARTIFACT: scripts/wilsy-mac-sync-intake-selection.py
# VERSION: v1.0.0-INTAKE-SELECTION-SYNC
# AUTHORITY BOUNDARY: Local source only.
# TENANT POSTURE: Existing EOS checks retained.
# FAIL-CLOSED POSTURE: Unique anchors and JSX validation before write.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
