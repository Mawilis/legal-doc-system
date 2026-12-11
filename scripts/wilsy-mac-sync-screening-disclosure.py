# TITLE: Screening progressive disclosure synchronization
# VERSION: v1.0.1-SCREENING-DISCLOSURE-NAMED-ANCHOR
# AUTHORITY: WILSY OS Core Governance
# EPITOME: Preserve local named screening while disclosing secondary controls on demand.
# ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/scripts/wilsy-mac-sync-screening-disclosure.py
# COLLABORATION / OWNERSHIP: HR engineering
# CERTIFICATION / UPDATE DATE: 2026-12-11
# CHANGELOG: v1.0.1-SCREENING-DISCLOSURE-NAMED-ANCHOR accepts the historical named screening evidence accessibility label; preserves decision and evidence gates.
# COMPLIANCE: AGENTS.md; WCAG 2.2 AA.
# SECURITY / PRIVACY POSTURE: Source backup only.
# TENANT BOUNDARY: Existing EOS scope unchanged.
# AUTHORITY BOUNDARY: Presentation only.
# FINANCIAL AUTHORITY BOUNDARY: None.
from pathlib import Path
from datetime import datetime
import re, shutil, subprocess, tempfile
p=Path('client/src/components/hr/HrDashboard.jsx')
s=p.read_text()
if 'data-wilsy-outcome-disclosure' not in s:
    a='<fieldset className="screeningOutcomes md:col-span-2">'
    b='</fieldset>}'
    if s.count(a)!=1: raise SystemExit('OUTCOME_ANCHOR_MISMATCH')
    i=s.index(a); j=s.index(b,i)
    s=s[:i]+'''<details data-wilsy-outcome-disclosure className="md:col-span-2">
                    <summary style={{cursor:'pointer',fontSize:13,fontWeight:700,color:'#173451'}}>Outcome: {({SCREENING:'Start screening',INTERVIEW:'Move to interview stage',REFERENCE_CHECK:'Record completed interview',SELECTED:'Select candidate',DECLINED:'Decline application',WITHDRAWN:'Record withdrawal'})[hiringForm.target_stage]||'Choose outcome'}</summary>
                    '''+s[i:j]+ '</fieldset></details>}'+s[j+len(b):]
if 'data-wilsy-evidence-disclosure' not in s:
    matches=list(re.finditer(r'<div className="screeningEvidence md:col-span-2"(?: aria-label="Required protected application evidence")?>',s))
    if len(matches)!=1: raise SystemExit('EVIDENCE_ANCHOR_MISMATCH')
    a=matches[0].group(0)
    i=matches[0].start()
    j=s.index("                </>}\n                {hiringCommand.kind==='candidateScorecard'",i)
    k=s.rfind('</div>',i,j)
    s=s[:i]+'''<details data-wilsy-evidence-disclosure className="screeningEvidence md:col-span-2" aria-label="Required protected application evidence" open={Boolean(String(hiringForm.reason||'').trim()) || Boolean(candidateEvidenceState.file) || candidateEvidenceState.status==='VERIFIED' ? true : undefined}>
                    <summary style={{cursor:'pointer',fontSize:13,fontWeight:700,color:'#173451'}}>Supporting evidence · <span style={{color:candidateEvidenceState.status==='VERIFIED'?'#166534':['DENIED','UNAVAILABLE','UNVERIFIED','UNCERTAIN'].includes(candidateEvidenceState.status)?'#991b1b':'#92400e'}}>{candidateEvidenceState.status==='VERIFIED'?'Verified':['DENIED','UNAVAILABLE','UNVERIFIED','UNCERTAIN'].includes(candidateEvidenceState.status)?'Verification failed':'Required'}</span></summary>'''+s[i+len(a):k]+'</details>'+s[k+6:]
s='\n'.join(x.rstrip() for x in s.split('\n'))
with tempfile.TemporaryDirectory() as d:
    t=Path(d)/p.name;t.write_text(s)
    subprocess.run(['node','-e',"require('@babel/parser').parse(require('fs').readFileSync(process.argv[1],'utf8'),{sourceType:'module',plugins:['jsx']});console.log('JSX_SYNTAX_VERIFIED')",str(t)],cwd='client',check=True)
backup=Path.home()/'wilsy-hr-checkpoints'/('HrDashboard-before-screening-disclosure-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.jsx')
backup.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,backup)
t=p.with_suffix('.jsx.sync-tmp');t.write_text(s);t.chmod(p.stat().st_mode & 0o777);t.replace(p)
print('WILSY_SCREENING_DISCLOSURE_SYNC_COMPLETE')
# ARTIFACT: scripts/wilsy-mac-sync-screening-disclosure.py
# VERSION: v1.0.1-SCREENING-DISCLOSURE-NAMED-ANCHOR
# AUTHORITY BOUNDARY: Presentation only.
# TENANT POSTURE: Existing EOS IAM.
# FAIL-CLOSED POSTURE: Unique anchors and JSX parsing required.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
