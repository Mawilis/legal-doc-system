# TITLE: Verified evidence presentation synchronization
# VERSION: v1.0.0-VERIFIED-EVIDENCE
# AUTHORITY: WILSY OS Core Governance
# EPITOME: Hide obsolete upload controls after EOS custody verification.
# ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/scripts/wilsy-mac-sync-verified-evidence.py
# COLLABORATION / OWNERSHIP: HR engineering.
# CERTIFICATION / UPDATE DATE: 2026-12-11
# CHANGELOG: v1.0.0-VERIFIED-EVIDENCE guards verified evidence presentation only.
# COMPLIANCE: AGENTS.md; WCAG 2.2 AA.
# SECURITY / PRIVACY POSTURE: No credential or evidence mutation.
# TENANT BOUNDARY: Existing EOS scope unchanged.
# AUTHORITY BOUNDARY: Presentation only.
# FINANCIAL AUTHORITY BOUNDARY: None.
from pathlib import Path
from datetime import datetime
import re, shutil, subprocess, tempfile
p=Path('client/src/components/hr/HrDashboard.jsx')
s=p.read_text()
if 'data-wilsy-verified-evidence-controls' not in s:
    start=s.index('data-wilsy-evidence-disclosure')
    end=s.index('</details>',start)
    block=s[start:end]
    # Preserve existing conditional expressions in named and unnamed variants.
    pattern=r'(<p style=\{\{fontSize:13,lineHeight:1\.5,color:.*?\}\}>\s*\{hiringForm\.target_stage===\'SCREENING\'.*?</p>)'
    block,n=re.subn(pattern,lambda m:'{candidateEvidenceState.status!==\'VERIFIED\' && '+m.group(1)+'}',block,count=1,flags=re.S)
    if n!=1: raise SystemExit('EVIDENCE_INSTRUCTIONS_ANCHOR_MISMATCH')
    pattern=r'(<label><span>\{hiringForm\.target_stage===\'SCREENING\'.*?<input type="file".*?</label>)'
    block,n=re.subn(pattern,lambda m:'<span data-wilsy-verified-evidence-controls style={{display:candidateEvidenceState.status===\'VERIFIED\' || candidateEvidenceState.file ? \'none\':\'contents\'}}>'+m.group(1)+'</span>',block,count=1,flags=re.S)
    if n!=1: raise SystemExit('EVIDENCE_PICKER_ANCHOR_MISMATCH')
    # A verified document has no upload action, but its existing readback/view actions survive.
    pattern=r'(<button type="button"\s+disabled=\{!candidateEvidenceState\.file\|\|candidateEvidenceState\.status!==\'SELECTED\'\}\s+onClick=\{\(\)=>void verifyCandidateEvidence\(\{upload:true\}\)\}>.*?</button>)'
    block,n=re.subn(pattern,lambda m:'{candidateEvidenceState.status!==\'VERIFIED\' && '+m.group(1)+'}',block,count=1,flags=re.S)
    if n!=1: raise SystemExit('EVIDENCE_UPLOAD_ANCHOR_MISMATCH')
    s=s[:start]+block+s[end:]
    s=s.replace('Branded assessment generated. Upload and verify with EOS, then inspect the verified PDF before deciding.', 'Assessment prepared. Inspect the verified PDF before submitting the decision.')
    s=s.replace('Step 3 of 3 · Select and verify supporting evidence.', 'Step 3 of 3 · Supporting evidence.')
with tempfile.TemporaryDirectory() as d:
    t=Path(d)/p.name;t.write_text(s)
    subprocess.run(['node','-e',"require('@babel/parser').parse(require('fs').readFileSync(process.argv[1],'utf8'),{sourceType:'module',plugins:['jsx']});console.log('JSX_SYNTAX_VERIFIED')",str(t)],cwd='client',check=True)
backup=Path.home()/'wilsy-hr-checkpoints'/('HrDashboard-before-verified-evidence-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.jsx')
backup.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,backup)
t=p.with_suffix('.jsx.sync-tmp');t.write_text(s);t.chmod(p.stat().st_mode & 0o777);t.replace(p)
print('WILSY_VERIFIED_EVIDENCE_SYNC_COMPLETE')
# ARTIFACT: scripts/wilsy-mac-sync-verified-evidence.py
# VERSION: v1.0.0-VERIFIED-EVIDENCE
# AUTHORITY BOUNDARY: Presentation only.
# TENANT POSTURE: Existing EOS IAM.
# FAIL-CLOSED POSTURE: Anchors and JSX parser required.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
