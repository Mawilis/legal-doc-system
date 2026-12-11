#!/usr/bin/env python3
# TITLE: WILSY OS Mac organization-work-first synchronization
# VERSION: v1.0.1-SOVEREIGN-SYNC
# AUTHORITY: Wilsy OS Core Governance
# EPITOME: Apply bounded HR presentation edits to a locally modified component.
# ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/scripts/wilsy-mac-sync-organization-work-first.py
# COLLABORATION / OWNERSHIP: HR frontend and engineering release owners.
# CERTIFICATION / UPDATE DATE: 2026-12-11
# CHANGELOG: v1.0.1-SOVEREIGN-SYNC adds mandatory artifact metadata without changing sync behavior.
# COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
# SECURITY / PRIVACY POSTURE: Local source backup only; no credentials or tenant records read.
# TENANT BOUNDARY: No tenant scope or source authorization changes.
# AUTHORITY BOUNDARY: Frontend source synchronization only.
# FINANCIAL AUTHORITY BOUNDARY: No financial execution authority.
"""WILSY OS | v1.0.0 | 2026-12-11
Canonical path: scripts/wilsy-mac-sync-organization-work-first.py
Scope: browser presentation only; EOS authorization and tenant boundaries unchanged.
"""
from pathlib import Path
from datetime import datetime
import shutil
import sys

def evolve(s):
    marker = 'data-organization-work-first="true"'
    if marker in s:
        return s
    def sub(a,b):
        nonlocal s
        if s.count(a)!=1:
            raise ValueError('Unique source anchor missing: '+a[:100])
        s=s.replace(a,b,1)
    sub(': organizationVisibleRows).map(item => <div key={item.kind+',": [...organizationVisibleRows].sort((a,b) => Number(['DRAFT','SUBMITTED'].includes(b.status))-Number(['DRAFT','SUBMITTED'].includes(a.status)))).map(item => <div data-organization-work-first=\"true\" key={item.kind+")
    sub('{item.record_id} · {item.status} · Revision {item.revision}',"{item.record_id} · <span style={{fontWeight:700,color:item.status==='APPROVED'?'#166534':['DRAFT','SUBMITTED'].includes(item.status)?'#92400e':item.status==='REJECTED'?'#991b1b':'#334155'}}>{({APPROVED:'Approved',DRAFT:'Draft',SUBMITTED:'Submitted',REJECTED:'Rejected'})[item.status] || item.status}</span> · Revision {item.revision}")
    sub('Department {item.department_id} · Planned capacity {item.capacity}',"Department {organizationVerifiedRows.find(dept=>dept.kind==='DEPARTMENT' && dept.record_id===item.department_id)?.name || item.department_id} · Planned capacity {item.capacity}")
    sub('Approved department. Next: create an independently governed position under this department.',"{organizationVerifiedRows.some(position=>position.kind==='POSITION' && position.department_id===item.record_id && ['DRAFT','SUBMITTED'].includes(position.status)) ? 'Position proposal in progress — complete its approval workflow.' : organizationVerifiedRows.some(position=>position.kind==='POSITION' && position.department_id===item.record_id && position.status==='APPROVED') ? 'Approved department with established positions.' : 'Approved department — create a position when required.'}")
    sub("style={{border:'1px solid #173c70',borderRadius:8,padding:'9px 13px',background:'#173c70',color:'#fff',fontWeight:700}}>\n                                Create position in department","style={{border:'1px solid #aabbd0',borderRadius:8,padding:'8px 12px',background:'#fff',color:'#173c70',fontWeight:700}}>\n                                Create position in department")
    for label in ['Submit for approval', "{item.current_principal_is_maker ? 'Founder decision' : 'Review decision'}"]:
        sub("style={{border:'1px solid #aabbd0',borderRadius:8,padding:'8px 12px',background:'#fff',color:'#173c70',fontWeight:700}}>"+label+"</button>",
            "style={{border:'1px solid #173c70',borderRadius:8,padding:'8px 12px',background:'#173c70',color:'#fff',fontWeight:700}}>"+label+"</button>")
    sub("style={{fontSize:13,color:'#304b69',fontWeight:600}}>Submitted · Reviewer decision pending","style={{fontSize:13,color:'#92400e',fontWeight:600}}>Submitted · Reviewer decision pending")
    return s

def main():
    p=Path('client/src/components/hr/HrDashboard.jsx')
    old=p.read_text()
    new=evolve(old)
    if evolve(new)!=new:
        raise ValueError('Transformation not idempotent')
    if old==new:
        print('WILSY_ORGANIZATION_WORK_FIRST_ALREADY_APPLIED')
        return
    backup=Path.home()/'wilsy-hr-checkpoints'/('HrDashboard-before-work-first-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.jsx')
    backup.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(p,backup)
    tmp=p.with_suffix('.jsx.sync-tmp')
    tmp.write_text(new)
    tmp.chmod(p.stat().st_mode & 0o777)
    tmp.replace(p)
    print('Backup:',backup)
    print('WILSY_ORGANIZATION_WORK_FIRST_SYNC_VERIFIED')

if __name__=='__main__':
    main()
# ARTIFACT: scripts/wilsy-mac-sync-organization-work-first.py
# VERSION: v1.0.1-SOVEREIGN-SYNC
# AUTHORITY BOUNDARY: Local source synchronization only.
# TENANT POSTURE: Existing EOS tenant controls preserved.
# FAIL-CLOSED POSTURE: Unique source anchors required before replacement.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
