#!/usr/bin/env python3
# TITLE: WILSY OS Headcount Route Mac Sync
# VERSION: v1.0.1-INSTALLED-JSX-PARSER
# AUTHORITY: Wilsy OS Core Governance
# EPITOME: Synchronize exact committed composer and bounded dashboard route edits.
# ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/scripts/wilsy-mac-sync-headcount-route.py
# COLLABORATION / OWNERSHIP: HR frontend and engineering release owners.
# CERTIFICATION / UPDATE DATE: 2026-12-11
# CHANGELOG: v1.0.1-INSTALLED-JSX-PARSER uses installed Babel parser or esbuild; preserves divergent local dashboard changes.
# COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
# SECURITY / PRIVACY POSTURE: Local source backups only; no credentials read.
# TENANT BOUNDARY: Existing EOS scope checks preserved.
# AUTHORITY BOUNDARY: Source synchronization only.
# FINANCIAL AUTHORITY BOUNDARY: No financial execution authority.
from pathlib import Path
from datetime import datetime
import subprocess
import shutil
import tempfile

REV='e685c066c1d9cb97ac8ac2ca086facdd3a0b06ec'
dashboard=Path('client/src/components/hr/HrDashboard.jsx')
composer=Path('client/src/components/hr/FounderHeadcountStart.jsx')
def git(*args):
    return subprocess.check_output(['git',*args])
old=dashboard.read_text()
new=old
def sub(a,b):
    global new
    if b in new:
        return
    if new.count(a)!=1:
        raise SystemExit('STOP: unique source anchor missing: '+a[:120])
    new=new.replace(a,b,1)

sub('  const location = useLocation();',"  const location = useLocation();\n  const headcountEditorActive = location.pathname === '/people/headcount/new';")
sub('aria-labelledby="people-current-heading">\n            <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-200 p-4 sm:px-5">','aria-labelledby={headcountEditorActive && activeTab===\'jobOpenings\' ? \'wilsy-headcount-editor-heading\' : \'people-current-heading\'}>\n            {!(headcountEditorActive && activeTab===\'jobOpenings\') && <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-200 p-4 sm:px-5">')
sub('</div>\n            {activeTab===\'offers\' && <section className="border-b border-slate-200 bg-[#f8fafc]','</div>}\n            {activeTab===\'offers\' && <section className="border-b border-slate-200 bg-[#f8fafc]')
sub("activeTab!=='offers' && isSourceConnected && isVerifiedReadState(shownState)","!(headcountEditorActive && activeTab==='jobOpenings') && activeTab!=='offers' && isSourceConnected && isVerifiedReadState(shownState)")
sub("&& activeTab!=='offers'\n              && <p role=\"status\" className=\"p-5","&& activeTab!=='offers' && !(headcountEditorActive && activeTab==='jobOpenings')\n              && <p role=\"status\" className=\"p-5")
sub('                tenantId={tenantId}\n                onRouteChange={nextPath => {','                tenantId={tenantId}\n                key={tenantScopeKey}\n                routePath={location.pathname}\n                positionHint={new URLSearchParams(location.search).get(\'position\')}\n                onRouteChange={nextPath => {')
anchor="{item.status === 'DRAFT' && <button type=\"button\" disabled={organizationCommandState.status === 'PENDING'}"
sub(anchor,"{item.kind==='POSITION' && item.status==='APPROVED' && currentCapacity==='tenant_hr_manager' && <button type=\"button\" onClick={()=>navigate('/people/headcount/new?position='+encodeURIComponent(item.record_id))} style={{border:'1px solid #173c70',borderRadius:8,padding:'8px 12px',background:'#173c70',color:'#fff',fontWeight:700}}>Request headcount</button>}\n                              "+anchor)
incoming=git('show',REV+':'+str(composer))
current=composer.read_bytes()
if current!=incoming and current!=git('show','HEAD:'+str(composer)):
    raise SystemExit('STOP: composer has local changes; neither file updated.')
# Check JSX using the installed Vite dependency before touching either source.
with tempfile.TemporaryDirectory() as d:
    a=Path(d)/'HrDashboard.jsx'
    b=Path(d)/'FounderHeadcountStart.jsx'
    a.write_text(new)
    b.write_bytes(incoming)
    subprocess.run(['node','-e',"const fs=require('fs');let parse;try{const p=require('@babel/parser');parse=s=>p.parse(s,{sourceType:'module',plugins:['jsx']});}catch(err){if(err.code!=='MODULE_NOT_FOUND')throw err;try{const e=require('esbuild');parse=s=>e.transformSync(s,{loader:'jsx'});}catch(err2){if(err2.code!=='MODULE_NOT_FOUND')throw err2;console.error('STOP: no installed JSX parser; no source changed');process.exit(1);}}for(const p of process.argv.slice(1))parse(fs.readFileSync(p,'utf8'));console.log('JSX_SYNTAX_VERIFIED')",str(a),str(b)],cwd='client',check=True)
backup=Path.home()/'wilsy-hr-checkpoints'/('headcount-route-sync-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f'))
backup.mkdir(parents=True)
for p in (dashboard,composer):
    shutil.copy2(p,backup/p.name)
for p,data in ((dashboard,new.encode()),(composer,incoming)):
    tmp=p.with_suffix('.jsx.sync-tmp')
    tmp.write_bytes(data)
    tmp.chmod(p.stat().st_mode & 0o777)
    tmp.replace(p)
print('Backup:',backup)
print('WILSY_HEADCOUNT_SYNC_COMPLETE')
# ARTIFACT: scripts/wilsy-mac-sync-headcount-route.py
# VERSION: v1.0.1-INSTALLED-JSX-PARSER
# AUTHORITY BOUNDARY: Local frontend source only.
# TENANT POSTURE: Existing EOS checks unchanged.
# FAIL-CLOSED POSTURE: Abort on missing anchors, local composer changes or JSX errors.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
