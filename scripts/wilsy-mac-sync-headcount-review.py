#!/usr/bin/env python3
# TITLE: WILSY OS Headcount Review Sync
# VERSION: v1.0.0-HEADCOUNT-REVIEW-SYNC
# AUTHORITY: Wilsy OS Core Governance
# EPITOME: Apply bounded headcount list improvements to local dashboard.
# ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/scripts/wilsy-mac-sync-headcount-review.py
# COLLABORATION / OWNERSHIP: HR frontend and engineering release owners.
# CERTIFICATION / UPDATE DATE: 2026-12-11
# CHANGELOG: v1.0.0-HEADCOUNT-REVIEW-SYNC preserves local source while improving review guidance.
# COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
# SECURITY / PRIVACY POSTURE: Local source backup only.
# TENANT BOUNDARY: Exact EOS tenant checks preserved.
# AUTHORITY BOUNDARY: Presentation only; existing read authority retained.
# FINANCIAL AUTHORITY BOUNDARY: No financial execution authority.
from pathlib import Path
from datetime import datetime
import json, shutil, subprocess, tempfile
p=Path('client/src/components/hr/HrDashboard.jsx')
old=p.read_text()
new=old
for a,b in json.loads("[[\"if (activeTab !== 'employees' || workforceView !== 'organization' || !tenantScopeKey) return undefined;\\n    const scope = tenantScopeKey;\\n    const seq = ++workforceStructureSequenceRef.current;\",\"if (!tenantScopeKey || (activeTab !== 'jobOpenings' && (activeTab !== 'employees' || workforceView !== 'organization'))) return undefined;\\n    const scope = tenantScopeKey;\\n    const seq = ++workforceStructureSequenceRef.current;\"],[\"item.department || 'Department unavailable', item.location || 'Location unavailable'\",\"(workforceStructureStatus==='VERIFIED' && workforceStructure?.tenant_id===tenantId ? workforceStructure.items.find(row=>row.kind==='DEPARTMENT' && row.record_id===item.department)?.name : null) || item.department || 'Department unavailable', item.location || 'Location unavailable'\"],[\"{value.replaceAll('_', ' ')}</span>\",\"{activeTab==='jobOpenings' ? value.replaceAll('_',' ').toLowerCase().replace(/^./,letter=>letter.toUpperCase()) : value.replaceAll('_', ' ')}</span>\"],[\"{isSourceConnected && activeTab!=='offers' && <div className=\\\"flex flex-wrap items-center gap-2\\\">\",\"{isSourceConnected && activeTab!=='offers' && (activeTab!=='jobOpenings' || totalPages>1 || activeDataset.hasMore || activeDataset.offset>0) && <div className=\\\"flex flex-wrap items-center gap-2\\\">\"],[\"You submitted this request. An independent reviewer must decide it.\\n                                  Canonical WILSY Owner may use the separately governed Founder review under Owner capacity.\",\"Awaiting independent HR review.\\n                                  {tenantId==='WILSYTENANT-4CD2FZ4O' && <p>Where authorized, the WILSY Owner may use the governed Founder review.</p>}\"],[\"<th className=\\\"px-4 py-3\\\">Authorized action</th>\",\"<th className=\\\"px-4 py-3\\\">{activeTab==='jobOpenings'?'Next action':'Authorized action'}</th>\"]]"):
    if b in new:
        continue
    if new.count(a)!=1:
        raise SystemExit('STOP: unique source anchor missing: '+a[:120])
    new=new.replace(a,b,1)
with tempfile.TemporaryDirectory() as d:
    temp=Path(d)/'HrDashboard.jsx'
    temp.write_text(new)
    subprocess.run(['node','-e',"const fs=require('fs');require('@babel/parser').parse(fs.readFileSync(process.argv[1],'utf8'),{sourceType:'module',plugins:['jsx']});console.log('JSX_SYNTAX_VERIFIED')",str(temp)],cwd='client',check=True)
backup=Path.home()/'wilsy-hr-checkpoints'/('HrDashboard-before-review-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.jsx')
backup.parent.mkdir(parents=True,exist_ok=True)
shutil.copy2(p,backup)
temp=p.with_suffix('.jsx.sync-tmp')
temp.write_text(new)
temp.chmod(p.stat().st_mode & 0o777)
temp.replace(p)
print('WILSY_HEADCOUNT_REVIEW_SYNC_COMPLETE')
# ARTIFACT: scripts/wilsy-mac-sync-headcount-review.py
# VERSION: v1.0.0-HEADCOUNT-REVIEW-SYNC
# AUTHORITY BOUNDARY: Local source only.
# TENANT POSTURE: Exact tenant source checks preserved.
# FAIL-CLOSED POSTURE: Unique anchors and JSX validation before write.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
