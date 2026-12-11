# TITLE: Approved requisition applicant management sync
# VERSION: v1.0.0-MANAGE-APPLICANTS
# AUTHORITY: Wilsy OS Core Governance
# EPITOME: Apply bounded navigation correction.
# ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/scripts/wilsy-mac-sync-manage-applicants.py
# COLLABORATION / OWNERSHIP: HR frontend engineering.
# CERTIFICATION / UPDATE DATE: 2026-12-11
# CHANGELOG: v1.0.0-MANAGE-APPLICANTS preserves local changes.
# COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
# SECURITY / PRIVACY POSTURE: Local source backup only.
# TENANT BOUNDARY: Existing exact tenant source.
# AUTHORITY BOUNDARY: Presentation only.
# FINANCIAL AUTHORITY BOUNDARY: None.
from pathlib import Path
from datetime import datetime
import json, shutil, subprocess, tempfile
p=Path('client/src/components/hr/HrDashboard.jsx')
new=p.read_text()
for a,b in json.loads("[[\"disabled={!canPrepareHiringCandidate || !hiringApprovedRoles.some(role=>role.id===item.id)} onClick={() => beginHiringCommand('candidateCreate',item)}\",\"onClick={() => {\\n                                  setHiringCandidateSearch('');\\n                                  setHiringStageFilter('ALL');\\n                                  setHiringWorkFilter('ALL');\\n                                  setHiringFocusedCandidate(null);\\n                                  setHiringSchedulerCandidate(null);\\n                                  setHiringServerFilters({candidate_id:'',requisition_id:item.id});\\n                                  setPageStates(previous=>({...previous,candidates:{...previous.candidates,offset:0}}));\\n                                  changeTab('candidates');\\n                                }}\"],[\"aria-label=\\\"Open candidate intake\\\">\\n                                Candidate intake\",\"aria-label=\\\"Manage applicants for approved requisition\\\">\\n                                Manage applicants\"]]"):
    if b in new: continue
    if new.count(a)!=1: raise SystemExit('STOP: source anchor mismatch: '+a[:100])
    new=new.replace(a,b,1)
with tempfile.TemporaryDirectory() as d:
    t=Path(d)/p.name;t.write_text(new)
    subprocess.run(['node','-e',"require('@babel/parser').parse(require('fs').readFileSync(process.argv[1],'utf8'),{sourceType:'module',plugins:['jsx']});console.log('JSX_SYNTAX_VERIFIED')",str(t)],cwd='client',check=True)
backup=Path.home()/'wilsy-hr-checkpoints'/('HrDashboard-before-manage-applicants-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.jsx')
backup.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,backup)
t=p.with_suffix('.jsx.sync-tmp');t.write_text(new);t.chmod(p.stat().st_mode & 0o777);t.replace(p)
print('WILSY_MANAGE_APPLICANTS_SYNC_COMPLETE')
# ARTIFACT: scripts/wilsy-mac-sync-manage-applicants.py
# VERSION: v1.0.0-MANAGE-APPLICANTS
# AUTHORITY BOUNDARY: Source presentation only.
# TENANT POSTURE: Existing EOS authorization preserved.
# FAIL-CLOSED POSTURE: Unique anchors and JSX validation before write.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
