#!/usr/bin/env python3
# TITLE: WILSY OS Mac compact-draft synchronization
# VERSION: v1.0.1-SOVEREIGN-SYNC
# AUTHORITY: Wilsy OS Core Governance
# EPITOME: Apply bounded HR presentation edits to a locally modified component.
# ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/scripts/wilsy-mac-sync-compact-draft.py
# COLLABORATION / OWNERSHIP: HR frontend and engineering release owners.
# CERTIFICATION / UPDATE DATE: 2026-12-11
# CHANGELOG: v1.0.1-SOVEREIGN-SYNC adds mandatory artifact metadata without changing sync behavior.
# COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
# SECURITY / PRIVACY POSTURE: Local source backup only; no credentials or tenant records read.
# TENANT BOUNDARY: No tenant scope or source authorization changes.
# AUTHORITY BOUNDARY: Frontend source synchronization only.
# FINANCIAL AUTHORITY BOUNDARY: No financial execution authority.
"""WILSY OS compact organization actions. 2026-12-11.
Presentation only; no authority or database mutation.
"""
from pathlib import Path
from datetime import datetime
import shutil,json
p=Path('client/src/components/hr/HrDashboard.jsx')
old=p.read_text()
new=old
if 'data-wilsy-draft-compact="true"' in old:
    print('WILSY_COMPACT_DRAFT_ALREADY_APPLIED')
    raise SystemExit(0)
for a,b in json.loads("[[\"<small>Only approved, same-tenant {organizationKind === 'departments' ? 'departments' : 'positions'} from EOS are selectable.</small>\",\"<small style={{textTransform:'none',letterSpacing:'normal',fontSize:12,lineHeight:1.35}}>Only approved records in this company are selectable.</small>\"],[\"<div className={styles.organizationDraftActions}>\",\"<div data-wilsy-draft-compact=\\\"true\\\" className={styles.organizationDraftActions} style={{position:'sticky',bottom:0,zIndex:2,background:'#fff',borderTop:'1px solid #d6e1ef',padding:'8px 0'}}>\"],[\"<summary style={{cursor:'pointer',fontSize:13,fontWeight:650,color:'#173c70',minHeight:32}}>Optional job title reference catalogue</summary>\",\"<summary style={{cursor:'pointer',fontSize:13,fontWeight:650,color:'#173c70',minHeight:28}}>Find a reference job title (optional)</summary>\"],[\"<strong>Find the job title first</strong>\",\"<strong>Job title references</strong>\"],[\"Search a reusable WILSY reference title, then confirm your approved department and effective date. Selecting a title fills the draft name and suggests an available code; EOS alone approves the position.\",\"Select a reference title to populate the draft. EOS approval remains separate.\"]]"):
    if new.count(a)!=1:
        raise SystemExit('STOP: source anchor mismatch: '+a[:100])
    new=new.replace(a,b,1)
backup=Path.home()/'wilsy-hr-checkpoints'/('HrDashboard-before-compact-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.jsx')
backup.parent.mkdir(parents=True,exist_ok=True)
shutil.copy2(p,backup)
tmp=p.with_suffix('.jsx.sync-tmp')
tmp.write_text(new)
tmp.chmod(p.stat().st_mode & 0o777)
tmp.replace(p)
print('WILSY_COMPACT_DRAFT_SYNC_VERIFIED')
# ARTIFACT: scripts/wilsy-mac-sync-compact-draft.py
# VERSION: v1.0.1-SOVEREIGN-SYNC
# AUTHORITY BOUNDARY: Local source synchronization only.
# TENANT POSTURE: Existing EOS tenant controls preserved.
# FAIL-CLOSED POSTURE: Unique source anchors required before replacement.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
