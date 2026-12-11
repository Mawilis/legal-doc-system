# TITLE: Verified evidence presentation synchronization
# VERSION: v1.0.1-AST-VERIFIED-EVIDENCE
# AUTHORITY: WILSY OS Core Governance
# EPITOME: Hide obsolete upload controls after EOS custody verification.
# ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/scripts/wilsy-mac-sync-verified-evidence.py
# COLLABORATION / OWNERSHIP: HR engineering.
# CERTIFICATION / UPDATE DATE: 2026-12-11
# CHANGELOG: v1.0.1-AST-VERIFIED-EVIDENCE uses JSX AST boundaries to support already-conditional local markup.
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
# Use Babel's actual JSX tree instead of wrapping text matched by regex.
# The local named-screening variant may already contain conditional JSX.
transform = r"""
const fs = require('fs');
const parser = require('@babel/parser');
const source = fs.readFileSync(0, 'utf8');
const parse = s => parser.parse(s,{sourceType:'module',plugins:['jsx']});
const ast = parse(source);
const scopes = [];
const edits = [];
function walk(n, parent, visit) {
  if (!n || typeof n !== 'object') return;
  if (typeof n.type === 'string') visit(n,parent);
  for (const [key,v] of Object.entries(n)) {
    if (['loc','start','end','extra','comments','tokens'].includes(key)) continue;
    if (Array.isArray(v)) v.forEach(x => walk(x,n,visit));
    else if (v && typeof v === 'object') walk(v,n,visit);
  }
}
const tag = n => n.type==='JSXElement' ? n.openingElement.name.name : '';
walk(ast,null,n=>{
  if (tag(n)==='details' && n.openingElement.attributes.some(a=>a.name?.name==='data-wilsy-evidence-disclosure')) scopes.push(n);
});
if(scopes.length!==1) throw Error('EVIDENCE_SCOPE_MISMATCH');
const scope=scopes[0];
const groups={instructions:[],picker:[],upload:[]};
const raw=n=>source.slice(n.start,n.end);
walk(scope,null,(n,parent)=>{
  const t=tag(n);
  if(t==='p' && raw(n).includes('Attach a completed screening checklist')) groups.instructions.push({n,parent});
  if(t==='label' && /<input\s+type="file"/.test(raw(n)) && raw(n).includes('Screening report or checklist')) groups.picker.push({n,parent});
  if(t==='button' && raw(n).includes('verifyCandidateEvidence({upload:true})')) groups.upload.push({n,parent});
});
for(const [name,items] of Object.entries(groups)){
  if(items.length!==1) throw Error('EVIDENCE_'+name.toUpperCase()+'_ANCHOR_MISMATCH');
  const {n,parent}=items[0];
  const original=raw(n);
  if(original.includes('data-wilsy-verified-evidence-controls')) continue;
  const marked=original.replace(/^<(p|label|button)(?=[\s>])/, '<$1 data-wilsy-verified-evidence-controls');
  const expression="(candidateEvidenceState.status==='VERIFIED' ? null : ("+marked+"))";
  const directChild=parent.type==='JSXElement'||parent.type==='JSXFragment';
  edits.push({start:n.start,end:n.end,value:directChild?'{'+expression+'}':expression});
}
// Only change the stale generated-status text when it is an actual JSX text node
// or string literal. Leave the existing pre-verification guidance intact.
walk(ast,null,(n,parent)=>{
  const old='Branded assessment generated. Upload and verify with EOS, then inspect the verified PDF before deciding.';
  if(n.type==='JSXText' && n.value.trim()===old){
    edits.push({start:n.start,end:n.end,value:"{candidateEvidenceState.status==='VERIFIED' ? 'Assessment verified. View the assessment before deciding.' : "+JSON.stringify(old)+"}"});
  } else if(n.type==='StringLiteral' && n.value===old && parent?.type!=='JSXAttribute'){
    edits.push({start:n.start,end:n.end,value:"(candidateEvidenceState.status==='VERIFIED' ? 'Assessment verified. View the assessment before deciding.' : "+JSON.stringify(old)+")"});
  }
});
let output=source;
for(const e of edits.sort((a,b)=>b.start-a.start)) output=output.slice(0,e.start)+e.value+output.slice(e.end);
parse(output);
process.stdout.write(output);
"""
s=subprocess.run(['node','-e',transform],input=s,text=True,capture_output=True,cwd='client',check=True).stdout
with tempfile.TemporaryDirectory() as d:
    t=Path(d)/p.name;t.write_text(s)
    subprocess.run(['node','-e',"require('@babel/parser').parse(require('fs').readFileSync(process.argv[1],'utf8'),{sourceType:'module',plugins:['jsx']});console.log('JSX_SYNTAX_VERIFIED')",str(t)],cwd='client',check=True)
backup=Path.home()/'wilsy-hr-checkpoints'/('HrDashboard-before-verified-evidence-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.jsx')
backup.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,backup)
t=p.with_suffix('.jsx.sync-tmp');t.write_text(s);t.chmod(p.stat().st_mode & 0o777);t.replace(p)
print('WILSY_VERIFIED_EVIDENCE_SYNC_COMPLETE')
# ARTIFACT: scripts/wilsy-mac-sync-verified-evidence.py
# VERSION: v1.0.1-AST-VERIFIED-EVIDENCE
# AUTHORITY BOUNDARY: Presentation only.
# TENANT POSTURE: Existing EOS IAM.
# FAIL-CLOSED POSTURE: Anchors and JSX parser required.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
