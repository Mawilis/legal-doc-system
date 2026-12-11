#!/usr/bin/env python3
# TITLE: WILSY OS Mac organization-draft synchronization
# VERSION: v1.0.1-SOVEREIGN-SYNC
# AUTHORITY: Wilsy OS Core Governance
# EPITOME: Apply bounded HR presentation edits to a locally modified component.
# ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/scripts/wilsy-mac-sync-organization-draft.py
# COLLABORATION / OWNERSHIP: HR frontend and engineering release owners.
# CERTIFICATION / UPDATE DATE: 2026-12-11
# CHANGELOG: v1.0.1-SOVEREIGN-SYNC adds mandatory artifact metadata without changing sync behavior.
# COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
# SECURITY / PRIVACY POSTURE: Local source backup only; no credentials or tenant records read.
# TENANT BOUNDARY: No tenant scope or source authorization changes.
# AUTHORITY BOUNDARY: Frontend source synchronization only.
# FINANCIAL AUTHORITY BOUNDARY: No financial execution authority.
"""Targeted Mac sync for organization draft UX; preserves local Screening changes.
Authority: browser presentation only. No EOS, IAM, database or session changes.
Version: 1.0.0; 2026-12-11. Canonical: scripts/wilsy-mac-sync-organization-draft.py.
"""
from pathlib import Path
from datetime import datetime
import re
import shutil
import sys

def evolve(s):
    marker = 'Optional job title reference catalogue'
    if marker in s:
        if s.index(marker) < s.index('aria-label="Organization draft form"'):
            raise ValueError('Unexpected disclosure location')
        return s
    def sub(a,b):
        nonlocal s
        if s.count(a)!=1:
            raise ValueError('Expected exactly one anchor: '+a[:100])
        s=s.replace(a,b,1)
    sub('id="workforce-organization-heading" style={{fontSize:22',
        'id="workforce-organization-heading" style={{fontSize:18')
    sub("organizationFormOpen ? 'New ' + (organizationKind === 'departments' ? 'department' : 'position') + ' draft'",
        "organizationFormOpen ? 'Create ' + (organizationKind === 'departments' ? 'department' : 'position')")
    sub("organizationFormOpen ? 'Create an EOS proposal. Approval remains a separate independent action.'",
        "organizationFormOpen ? 'Save a draft, then submit for independent approval.'")
    sub('className={styles.organizationDraftForm}\n                    onSubmit',
        'className={styles.organizationDraftForm}\n                    style={{gap:12,padding:12}}\n                    onSubmit')
    sub('''<div className={styles.organizationDraftHeading}>
                      <div>
                        <strong>New {organizationKind === 'departments' ? 'department' : 'position'} draft</strong>
                        <p>Save a proposal first. Submitting and independent approval are separate EOS actions.</p>
                      </div>
                      <span>Draft · not approved</span>
                    </div>''','''<div role="status" style={{fontSize:12,fontWeight:650,color:'#92400e',WebkitTextFillColor:'#92400e'}}>
                      Draft · not approved
                    </div>''')
    a="{organizationKind === 'positions' && <section className={styles.organizationGuidedPick} aria-label=\"Search a position title reference\">"
    if s.count(a)!=1:
        raise ValueError('Position catalogue anchor mismatch')
    start=s.index(a)
    end=s.index('</section>}',start)+len('</section>}')
    block=s[start:end]
    if 'POSITION_REFERENCE_VERSION' not in block:
        raise ValueError('Incomplete reference section')
    block=block.replace('<section className={styles.organizationGuidedPick} aria-label="Search a position title reference">', '''<details aria-label="Search a position title reference" style={{borderTop:'1px solid #d6e1ef',paddingTop:8}}>
                      <summary style={{cursor:'pointer',fontSize:13,fontWeight:650,color:'#173c70',minHeight:32}}>Optional job title reference catalogue</summary>
                      <section className={styles.organizationGuidedPick}>''',1)
    block=block[:-len('</section>}')]+'</section></details>}'
    s=s[:start]+s[end:]
    sub('<div className={styles.organizationDraftActions}>',block+'\n                    <div className={styles.organizationDraftActions}>')
    sub('<span>Name</span>\n                        <input required maxLength={180} value={organizationForm.name}',"<span>{organizationKind === 'positions' ? 'Position title' : 'Department name'}</span>\n                        <input required maxLength={180} value={organizationForm.name}")
    sub('}>Save draft</button>\n                      <button type="button" onClick={() => setOrganizationFormOpen(false)}>Cancel</button>',"}>{organizationCommandState.status === 'PENDING' ? 'Saving draft…' : 'Save draft'}</button>\n                      <button type=\"button\" onClick={() => setOrganizationFormOpen(false)}>Cancel</button>")
    s=s.replace('                    \n                    <div className={styles.organizationDraftGrid}>','                    <div className={styles.organizationDraftGrid}>',1)
    return s

def main():
    p=Path('client/src/components/hr/HrDashboard.jsx')
    old=p.read_text()
    new=evolve(old)
    assert new.index('Position title\' : \'Department name') < new.index('Optional job title reference catalogue') < new.index('Saving draft…')
    assert evolve(new)==new
    if old==new:
        print('WILSY_POSITION_UX_ALREADY_APPLIED')
        return
    backup=Path.home()/'wilsy-hr-checkpoints'/('HrDashboard-before-targeted-sync-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.jsx')
    backup.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(p,backup)
    tmp=p.with_suffix('.jsx.sync-tmp')
    tmp.write_text(new)
    tmp.chmod(p.stat().st_mode & 0o777)
    tmp.replace(p)
    print('Backup:',backup)
    print('WILSY_POSITION_UX_SYNC_VERIFIED')

if __name__=='__main__':
    main()
# ARTIFACT: scripts/wilsy-mac-sync-organization-draft.py
# VERSION: v1.0.1-SOVEREIGN-SYNC
# AUTHORITY BOUNDARY: Local source synchronization only.
# TENANT POSTURE: Existing EOS tenant controls preserved.
# FAIL-CLOSED POSTURE: Unique source anchors required before replacement.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
