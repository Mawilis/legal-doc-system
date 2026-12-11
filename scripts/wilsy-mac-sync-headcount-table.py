#!/usr/bin/env python3
# TITLE: Headcount table source synchronization
# VERSION: v1.0.0-HEADCOUNT-TABLE-SYNC
# AUTHORITY: Wilsy OS Core Governance
# EPITOME: Apply bounded presentation changes to local HR components.
# ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/scripts/wilsy-mac-sync-headcount-table.py
# COLLABORATION / OWNERSHIP: HR frontend and engineering owners.
# CERTIFICATION / UPDATE DATE: 2026-12-11
# CHANGELOG: v1.0.0-HEADCOUNT-TABLE-SYNC compacts headcount list and primary review action.
# COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
# SECURITY / PRIVACY POSTURE: Local source backup only.
# TENANT BOUNDARY: Existing exact tenant checks retained.
# AUTHORITY BOUNDARY: Presentation only.
# FINANCIAL AUTHORITY BOUNDARY: No financial execution.
from pathlib import Path
from datetime import datetime
import json, shutil, subprocess, tempfile
paths=json.loads("[\"client/src/components/hr/HrDashboard.jsx\",\"client/src/components/hr/FounderHeadcountStart.jsx\"]")
edits=json.loads("[[[\"{activeTab === 'jobOpenings' && <div className=\\\"border-t border-slate-200 px-4 py-3\\\">\",\"{activeTab === 'jobOpenings' && (headcountEditorActive || currentCapacity==='tenant_hr_manager') && <div className=\\\"px-4 py-2\\\">\"],[\"<table className=\\\"w-full min-w-[680px] text-left text-sm\\\">\",\"<table className=\\\"w-full min-w-[680px] text-left text-sm\\\" data-wilsy-people-table={activeTab} style={activeTab==='jobOpenings'?{tableLayout:'fixed',width:'100%',minWidth:700}:undefined}>\\n                  {activeTab==='jobOpenings' && <colgroup>{[25,18,23,8,11,15].map((width,index)=><col key={index} style={{width:width+'%'}}/>)}</colgroup>}\"],[\"{activeTableColumns.map(column => <th key={column} className=\\\"px-4 py-3\\\">{column}</th>)}\",\"{activeTableColumns.map(column => <th scope=\\\"col\\\" key={column} className=\\\"px-4 py-3\\\" style={activeTab==='jobOpenings'?{padding:'8px 10px',fontSize:12}:undefined}>{column==='Requested seats'&&activeTab==='jobOpenings'?'Seats':column==='EOS Status'&&activeTab==='jobOpenings'?'Status':column}</th>)}\"],[\"<th className=\\\"px-4 py-3\\\">{activeTab==='jobOpenings'?'Next action':'Authorized action'}</th>\",\"<th scope=\\\"col\\\" className=\\\"px-4 py-3\\\" style={activeTab==='jobOpenings'?{padding:'8px 10px',fontSize:12}:undefined}>{activeTab==='jobOpenings'?'Next action':'Authorized action'}</th>\"],[\"key={`${sourceIdentity}-${index}`} className=\\\"px-4 py-3 text-sm text-slate-800\\\">\",\"key={`${sourceIdentity}-${index}`} className=\\\"px-4 py-3 text-sm text-slate-800\\\" style={activeTab==='jobOpenings'?{padding:'9px 10px',fontSize:13,lineHeight:1.4,overflowWrap:'anywhere',fontWeight:index===0?650:400}:undefined}>\"],[\"{shownDataset.items.map((item, index) => <tr\",\"{(activeTab==='jobOpenings'?[...shownDataset.items].sort((a,b)=>Number(b.status==='SUBMITTED'&&b.current_principal_is_maker===false)-Number(a.status==='SUBMITTED'&&a.current_principal_is_maker===false)):shownDataset.items).map((item, index) => <tr\"],[\"{renderRowCells(item)}\\n                      <td className=\\\"px-4 py-3\\\">\",\"{renderRowCells(item)}\\n                      <td className=\\\"px-4 py-3\\\" style={activeTab==='jobOpenings'?{padding:'8px 10px'}:undefined}>\"]],[[\"className=\\\"min-h-10 rounded-lg border border-blue-300 bg-white px-4 py-2 text-sm font-bold text-blue-900 hover:bg-blue-50 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-800 disabled:opacity-50\\\">\\n        Review decision\",\"style={{backgroundColor:'#173c70',color:'#fff',WebkitTextFillColor:'#fff',whiteSpace:'nowrap',fontSize:12,padding:'7px 10px',minHeight:36}} className=\\\"rounded-md border border-blue-800 font-semibold focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-800 disabled:opacity-50\\\">\\n        Review decision\"]]]")
changes={}
for name,pairs in zip(paths,edits):
    p=Path(name)
    new=p.read_text()
    for a,b in pairs:
        if b in new:
            continue
        if new.count(a)!=1:
            raise SystemExit('STOP: unique source anchor missing: '+a[:120])
        new=new.replace(a,b,1)
    changes[p]=new
with tempfile.TemporaryDirectory() as d:
    files=[]
    for p,new in changes.items():
        temp=Path(d)/p.name
        temp.write_text(new)
        files.append(str(temp))
    subprocess.run(['node','-e',"const fs=require('fs');const parser=require('@babel/parser');for(const p of process.argv.slice(1))parser.parse(fs.readFileSync(p,'utf8'),{sourceType:'module',plugins:['jsx']});console.log('JSX_SYNTAX_VERIFIED')",*files],cwd='client',check=True)
backup=Path.home()/'wilsy-hr-checkpoints'/('headcount-table-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f'))
backup.mkdir(parents=True)
for p in changes:
    shutil.copy2(p,backup/p.name)
for p,new in changes.items():
    temp=p.with_suffix('.jsx.sync-tmp')
    temp.write_text(new)
    temp.chmod(p.stat().st_mode & 0o777)
    temp.replace(p)
print('WILSY_HEADCOUNT_TABLE_SYNC_COMPLETE')
# ARTIFACT: scripts/wilsy-mac-sync-headcount-table.py
# VERSION: v1.0.0-HEADCOUNT-TABLE-SYNC
# AUTHORITY BOUNDARY: Local source only.
# TENANT POSTURE: Existing authorization retained.
# FAIL-CLOSED POSTURE: Unique anchors and JSX validation required.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
