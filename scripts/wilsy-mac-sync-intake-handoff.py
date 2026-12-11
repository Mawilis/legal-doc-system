# TITLE: Verified candidate intake handoff sync
# VERSION: v1.0.0-INTAKE-HANDOFF
# AUTHORITY: Wilsy OS Core Governance
# EPITOME: Apply bounded post-save navigation correction.
# ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/scripts/wilsy-mac-sync-intake-handoff.py
# COLLABORATION / OWNERSHIP: HR frontend engineering.
# CERTIFICATION / UPDATE DATE: 2026-12-11
# CHANGELOG: v1.0.0-INTAKE-HANDOFF preserves local changes.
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
for a,b in json.loads("[[\"pushFeedback({ tone: 'ready', title: 'Hiring command verified', detail: action + ' was confirmed by the current Python EOS source readback.' });\",\"if (kind === 'candidateCreate') {\\n        setHiringCandidateSearch('');\\n        setHiringStageFilter('ALL');\\n        setHiringWorkFilter('ALL');\\n        setHiringSchedulerCandidate(null);\\n        setPageStates(previous=>({...previous,candidates:{...previous.candidates,offset:0}}));\\n        changeTab('candidates');\\n        setHiringFocusedCandidate({scopeKey:requestedScope,candidateId:aggregateId});\\n        pushFeedback({tone:'ready',title:'Candidate registered',detail:'Application saved and verified. Open the highlighted application or begin screening.'});\\n      } else {\\n        pushFeedback({ tone: 'ready', title: 'Hiring command verified', detail: action + ' was confirmed by the current Python EOS source readback.' });\\n      }\"],[\"border:'1px solid #afc2d8',background:'#fff',\\n                          padding:'8px 12px',borderRadius:8,color:'#173c70',\\n                          WebkitTextFillColor:'#173c70',fontSize:12,fontWeight:750\",\"border:'1px solid #173c70',background:'#173c70',\\n                          padding:'8px 12px',borderRadius:8,color:'#fff',\\n                          WebkitTextFillColor:'#fff',fontSize:12,fontWeight:750\"]]"):
    if b in new: continue
    if new.count(a)!=1: raise SystemExit('STOP: source anchor mismatch: '+a[:100])
    new=new.replace(a,b,1)
new='\n'.join(line.rstrip() for line in new.split('\n'))
with tempfile.TemporaryDirectory() as d:
    t=Path(d)/p.name;t.write_text(new)
    subprocess.run(['node','-e',"require('@babel/parser').parse(require('fs').readFileSync(process.argv[1],'utf8'),{sourceType:'module',plugins:['jsx']});console.log('JSX_SYNTAX_VERIFIED')",str(t)],cwd='client',check=True)
backup=Path.home()/'wilsy-hr-checkpoints'/('HrDashboard-before-intake-handoff-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.jsx')
backup.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,backup)
t=p.with_suffix('.jsx.sync-tmp');t.write_text(new);t.chmod(p.stat().st_mode & 0o777);t.replace(p)
print('WILSY_INTAKE_HANDOFF_SYNC_COMPLETE')
# ARTIFACT: scripts/wilsy-mac-sync-intake-handoff.py
# VERSION: v1.0.0-INTAKE-HANDOFF
# AUTHORITY BOUNDARY: Source presentation only.
# TENANT POSTURE: Existing EOS authorization preserved.
# FAIL-CLOSED POSTURE: Unique anchors and JSX validation before write.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
