#!/usr/bin/env python3
# TITLE: Requisition context disclosure sync
# VERSION: v1.0.0-REQUISITION-DISCLOSURE
# AUTHORITY: Wilsy OS Core Governance
# EPITOME: Apply bounded review presentation changes.
# ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/scripts/wilsy-mac-sync-requisition-disclosure.py
# COLLABORATION / OWNERSHIP: HR frontend engineering.
# CERTIFICATION / UPDATE DATE: 2026-12-11
# CHANGELOG: v1.0.0-REQUISITION-DISCLOSURE collapses optional requisition context.
# COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
# SECURITY / PRIVACY POSTURE: Local source backup only.
# TENANT BOUNDARY: Existing EOS scope unchanged.
# AUTHORITY BOUNDARY: Presentation only.
# FINANCIAL AUTHORITY BOUNDARY: No financial execution.
from pathlib import Path
from datetime import datetime
import json, shutil, subprocess, tempfile
p=Path('client/src/components/hr/FounderHeadcountStart.jsx')
new=p.read_text()
for a,b in json.loads("[[\"<div className=\\\"rounded-lg border border-slate-200 bg-slate-50 p-4\\\">\\n              <p className=\\\"text-xs font-semibold text-slate-600\\\">Submitted requisition</p>\\n              <h3 className=\\\"mt-1 text-lg font-bold text-slate-950\\\">{requisition.title || 'Position not verified'}</h3>\",\"<details className=\\\"rounded-lg border border-slate-200 bg-slate-50 p-3\\\">\\n              <summary className=\\\"cursor-pointer text-sm font-semibold text-slate-900\\\">Submitted requisition · {requisition.title || 'Position not verified'}</summary>\"],[\"text-xs font-bold text-white\\\">SUBMITTED</span>\",\"text-xs font-bold text-white\\\">Submitted</span>\"],[\"</dl>\\n            </div>\\n            <p id={dialogHelpId}\",\"</dl>\\n            </details>\\n            <p id={dialogHelpId}\"],[\"<div className=\\\"min-h-0 overflow-y-auto px-5 py-5 sm:px-6\\\">\",\"<div className=\\\"min-h-0 overflow-y-auto px-5 py-3 sm:px-6\\\">\"]]"):
    if b in new:
        continue
    if new.count(a)!=1:
        raise SystemExit('STOP: source anchor mismatch: '+a[:100])
    new=new.replace(a,b,1)
with tempfile.TemporaryDirectory() as d:
    t=Path(d)/p.name
    t.write_text(new)
    subprocess.run(['node','-e',"require('@babel/parser').parse(require('fs').readFileSync(process.argv[1],'utf8'),{sourceType:'module',plugins:['jsx']});console.log('JSX_SYNTAX_VERIFIED')",str(t)],cwd='client',check=True)
backup=Path.home()/'wilsy-hr-checkpoints'/('FounderHeadcountStart-before-disclosure-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.jsx')
backup.parent.mkdir(parents=True,exist_ok=True)
shutil.copy2(p,backup)
t=p.with_suffix('.jsx.sync-tmp')
t.write_text(new)
t.chmod(p.stat().st_mode & 0o777)
t.replace(p)
print('WILSY_REQUISITION_DISCLOSURE_SYNC_COMPLETE')
# ARTIFACT: scripts/wilsy-mac-sync-requisition-disclosure.py
# VERSION: v1.0.0-REQUISITION-DISCLOSURE
# AUTHORITY BOUNDARY: Local source only.
# TENANT POSTURE: Existing EOS authorization retained.
# FAIL-CLOSED POSTURE: Unique anchors and JSX validation required.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
