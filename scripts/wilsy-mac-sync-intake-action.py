#!/usr/bin/env python3
# TITLE: Headcount candidate intake action sync
# VERSION: v1.0.0-INTAKE-ACTION-SYNC
# AUTHORITY: Wilsy OS Core Governance
# EPITOME: Apply compact candidate intake presentation to local HR dashboard.
# ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/scripts/wilsy-mac-sync-intake-action.py
# COLLABORATION / OWNERSHIP: HR frontend engineering.
# CERTIFICATION / UPDATE DATE: 2026-12-11
# CHANGELOG: v1.0.0-INTAKE-ACTION-SYNC preserves divergent dashboard source.
# COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
# SECURITY / PRIVACY POSTURE: Local source backup only.
# TENANT BOUNDARY: Existing EOS scope unchanged.
# AUTHORITY BOUNDARY: Presentation only.
# FINANCIAL AUTHORITY BOUNDARY: No financial execution.
from pathlib import Path
from datetime import datetime
import json, shutil, subprocess, tempfile
p=Path('client/src/components/hr/HrDashboard.jsx')
a,b=json.loads("[\"className=\\\"min-h-9 rounded-md border border-emerald-300 bg-emerald-50 px-3 text-xs font-semibold text-emerald-900 hover:bg-emerald-100\\\">\\n                                Open candidate intake\",\"style={{backgroundColor:'#173c70',color:'#fff',WebkitTextFillColor:'#fff',whiteSpace:'nowrap',fontSize:12,padding:'7px 10px',minHeight:36}} className=\\\"rounded-md border border-blue-800 font-semibold focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-800\\\" aria-label=\\\"Open candidate intake\\\">\\n                                Candidate intake\"]")
old=p.read_text()
if b in old:
    print('WILSY_INTAKE_ACTION_SYNC_COMPLETE (already applied)')
    raise SystemExit(0)
if old.count(a)!=1:
    raise SystemExit('STOP: source anchor mismatch')
new=old.replace(a,b,1)
with tempfile.TemporaryDirectory() as d:
    t=Path(d)/p.name
    t.write_text(new)
    subprocess.run(['node','-e',"require('@babel/parser').parse(require('fs').readFileSync(process.argv[1],'utf8'),{sourceType:'module',plugins:['jsx']});console.log('JSX_SYNTAX_VERIFIED')",str(t)],cwd='client',check=True)
backup=Path.home()/'wilsy-hr-checkpoints'/('HrDashboard-before-intake-action-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.jsx')
backup.parent.mkdir(parents=True,exist_ok=True)
shutil.copy2(p,backup)
t=p.with_suffix('.jsx.sync-tmp')
t.write_text(new)
t.chmod(p.stat().st_mode & 0o777)
t.replace(p)
print('WILSY_INTAKE_ACTION_SYNC_COMPLETE')
# ARTIFACT: scripts/wilsy-mac-sync-intake-action.py
# VERSION: v1.0.0-INTAKE-ACTION-SYNC
# AUTHORITY BOUNDARY: Local source only.
# TENANT POSTURE: Existing EOS checks preserved.
# FAIL-CLOSED POSTURE: Unique anchor and JSX validation before write.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
