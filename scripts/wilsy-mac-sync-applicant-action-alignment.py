# TITLE: Applicant action alignment sync
# VERSION: v1.0.0-APPLICANT-ACTION-ALIGNMENT
# AUTHORITY: Wilsy OS Core Governance
# EPITOME: Apply bounded responsive applicant row correction.
# ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/scripts/wilsy-mac-sync-applicant-action-alignment.py
# COLLABORATION / OWNERSHIP: HR frontend engineering.
# CERTIFICATION / UPDATE DATE: 2026-12-11
# CHANGELOG: v1.0.0-APPLICANT-ACTION-ALIGNMENT preserves local changes.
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
for a,b in json.loads("[[\"style={{display:'grid',gridTemplateColumns:'repeat(auto-fit,minmax(min(100%,280px),1fr))',alignItems:'center',gap:7,\\n                    padding:'9px 12px',border:'1px solid #d4dfeb',borderLeft:'4px solid '+stagePresentation.ink\",\"style={{display:'flex',flexWrap:'wrap',alignItems:'center',gap:8,\\n                    padding:'9px 12px',border:'1px solid #d4dfeb',borderLeft:'4px solid '+stagePresentation.ink\"],[\"<div style={{minWidth:0,display:'grid',gap:6}}>\\n                    <div style={{display:'flex',gap:10,alignItems:'center',flexWrap:'wrap'}}>\",\"<div style={{flex:'1 1 280px',minWidth:0,display:'grid',gap:6}}>\\n                    <div style={{display:'flex',gap:10,alignItems:'center',flexWrap:'wrap'}}>\"],[\"<div style={{display:'flex',gap:8,flexWrap:'wrap',justifyContent:'flex-start',alignItems:'center'}}>\\n                    <button type=\\\"button\\\" aria-expanded={dossierOpen}\",\"<div style={{display:'flex',gap:8,flexWrap:'wrap',justifyContent:'flex-end',alignItems:'center',marginLeft:'auto',maxWidth:'100%',minWidth:0}}>\\n                    <button type=\\\"button\\\" aria-expanded={dossierOpen}\"],[\"style={{gridColumn:'1 / -1',minWidth:0,display:'grid',gap:5,\\n                      borderTop:'1px solid #dce5ef',paddingTop:9}}>\",\"style={{flex:'1 0 100%',minWidth:0,display:'grid',gap:5,\\n                      borderTop:'1px solid #dce5ef',paddingTop:9}}>\"]]"):
    if b in new: continue
    if new.count(a)!=1: raise SystemExit('STOP: source anchor mismatch: '+a[:100])
    new=new.replace(a,b,1)
with tempfile.TemporaryDirectory() as d:
    t=Path(d)/p.name;t.write_text(new)
    subprocess.run(['node','-e',"require('@babel/parser').parse(require('fs').readFileSync(process.argv[1],'utf8'),{sourceType:'module',plugins:['jsx']});console.log('JSX_SYNTAX_VERIFIED')",str(t)],cwd='client',check=True)
backup=Path.home()/'wilsy-hr-checkpoints'/('HrDashboard-before-action-alignment-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.jsx')
backup.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,backup)
t=p.with_suffix('.jsx.sync-tmp');t.write_text(new);t.chmod(p.stat().st_mode & 0o777);t.replace(p)
print('WILSY_APPLICANT_ACTION_ALIGNMENT_SYNC_COMPLETE')
# ARTIFACT: scripts/wilsy-mac-sync-applicant-action-alignment.py
# VERSION: v1.0.0-APPLICANT-ACTION-ALIGNMENT
# AUTHORITY BOUNDARY: Source presentation only.
# TENANT POSTURE: Existing EOS authorization preserved.
# FAIL-CLOSED POSTURE: Unique anchors and JSX validation before write.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
