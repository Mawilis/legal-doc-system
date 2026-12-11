# TITLE: Applicant register density sync
# VERSION: v1.0.0-APPLICANT-REGISTER-DENSITY
# AUTHORITY: Wilsy OS Core Governance
# EPITOME: Apply compact source-backed applicant row presentation.
# ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/scripts/wilsy-mac-sync-applicant-register-density.py
# COLLABORATION / OWNERSHIP: HR frontend engineering.
# CERTIFICATION / UPDATE DATE: 2026-12-11
# CHANGELOG: v1.0.0-APPLICANT-REGISTER-DENSITY preserves local dashboard changes.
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
for a,b in json.loads("[[\"style={{display:'flex',flexWrap:'wrap',alignItems:'center',gap:8,\\n                    padding:'9px 12px',border:'1px solid #d4dfeb',borderLeft:'4px solid '+stagePresentation.ink\",\"style={{display:'flex',flexWrap:'wrap',alignItems:'center',gap:'8px 20px',\\n                    padding:'7px 12px',border:'1px solid #d4dfeb',borderLeft:'4px solid '+stagePresentation.ink\"],[\"<div style={{flex:'1 1 280px',minWidth:0,display:'grid',gap:6}}>\",\"<div style={{flex:'1 1 250px',minWidth:0,display:'grid',gap:3}}>\"],[\"<div style={{display:'flex',gap:8,flexWrap:'wrap',justifyContent:'flex-end',alignItems:'center',marginLeft:'auto',maxWidth:'100%',minWidth:0}}>\\n                    <button type=\\\"button\\\" aria-expanded={dossierOpen}\",\"<div style={{flex:'1 1 165px',minWidth:0,display:'grid',gap:3,fontSize:12,color:'#405a76'}}>\\n                    <span style={{fontWeight:700,color:'#173451'}}>Application</span>\\n                    <span title={item.candidate_id} style={{overflowWrap:'anywhere'}}>{item.candidate_id}</span>\\n                  </div>\\n                  <div style={{flex:'0 1 115px',minWidth:0,display:'grid',gap:3,fontSize:12,color:'#405a76'}}>\\n                    <span style={{fontWeight:700,color:'#173451'}}>Applied on</span>\\n                    <span>{item.created_at && Number.isFinite(Date.parse(item.created_at)) ? new Intl.DateTimeFormat('en-ZA',{day:'2-digit',month:'short',year:'numeric',timeZone:'UTC'}).format(new Date(item.created_at)) : 'Unavailable'}</span>\\n                  </div>\\n                  <div style={{display:'flex',gap:6,flexWrap:'wrap',justifyContent:'flex-end',alignItems:'center',marginLeft:'auto',maxWidth:'100%',minWidth:0}}>\\n                    <button type=\\\"button\\\" aria-expanded={dossierOpen}\"],[\"style={{minHeight:40,padding:'8px 12px',border:'1px solid #a9bed5',borderRadius:8,\\n                        color:'#173c70',WebkitTextFillColor:'#173c70',background:dossierOpen?'#eaf2ff':'#fff',\",\"style={{minHeight:36,padding:'6px 10px',border:'1px solid #a9bed5',borderRadius:6,\\n                        color:'#173c70',WebkitTextFillColor:'#173c70',background:dossierOpen?'#eaf2ff':'#fff',\"],[\"style={{minHeight:40,border:'1px solid #173c70',background:'#173c70',\\n                          padding:'8px 12px',borderRadius:8,color:'#fff',\",\"style={{minHeight:36,minWidth:174,border:'1px solid #173c70',background:'#173c70',\\n                          padding:'6px 10px',borderRadius:6,color:'#fff',\"]]"):
    if b in new: continue
    if new.count(a)!=1: raise SystemExit('STOP: source anchor mismatch: '+a[:100])
    new=new.replace(a,b,1)
with tempfile.TemporaryDirectory() as d:
    t=Path(d)/p.name;t.write_text(new)
    subprocess.run(['node','-e',"require('@babel/parser').parse(require('fs').readFileSync(process.argv[1],'utf8'),{sourceType:'module',plugins:['jsx']});console.log('JSX_SYNTAX_VERIFIED')",str(t)],cwd='client',check=True)
backup=Path.home()/'wilsy-hr-checkpoints'/('HrDashboard-before-register-density-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.jsx')
backup.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,backup)
t=p.with_suffix('.jsx.sync-tmp');t.write_text(new);t.chmod(p.stat().st_mode & 0o777);t.replace(p)
print('WILSY_APPLICANT_REGISTER_DENSITY_SYNC_COMPLETE')
# ARTIFACT: scripts/wilsy-mac-sync-applicant-register-density.py
# VERSION: v1.0.0-APPLICANT-REGISTER-DENSITY
# AUTHORITY BOUNDARY: Source presentation only.
# TENANT POSTURE: Existing EOS authorization preserved.
# FAIL-CLOSED POSTURE: Unique anchors and JSX validation before write.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
