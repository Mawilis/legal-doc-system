#!/usr/bin/env python3
# TITLE: WILSY OS Mac organization-controls synchronization
# VERSION: v1.0.1-SOVEREIGN-SYNC
# AUTHORITY: Wilsy OS Core Governance
# EPITOME: Apply bounded HR presentation edits to a locally modified component.
# ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/scripts/wilsy-mac-sync-organization-controls.py
# COLLABORATION / OWNERSHIP: HR frontend and engineering release owners.
# CERTIFICATION / UPDATE DATE: 2026-12-11
# CHANGELOG: v1.0.1-SOVEREIGN-SYNC adds mandatory artifact metadata without changing sync behavior.
# COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
# SECURITY / PRIVACY POSTURE: Local source backup only; no credentials or tenant records read.
# TENANT BOUNDARY: No tenant scope or source authorization changes.
# AUTHORITY BOUNDARY: Frontend source synchronization only.
# FINANCIAL AUTHORITY BOUNDARY: No financial execution authority.
"""WILSY OS organization on-demand controls. 2026-12-11.
Browser presentation only; no EOS or database changes.
"""
from pathlib import Path
from datetime import datetime
import shutil
import json

EDITS = json.loads("[[\"<div role=\\\"search\\\" aria-label=\\\"Filter authorized organization records\\\"\",\"<details data-wilsy-org-controls=\\\"true\\\" open={organizationRegistryQuery || organizationRegistryFilter!=='ALL' ? true : undefined} style={{marginBottom:8}}><summary style={{cursor:'pointer',fontSize:13,fontWeight:650,color:'#173c70',padding:'6px 0'}}>Search and filter records{organizationRegistryQuery || organizationRegistryFilter!=='ALL' ? ' · Filters active' : ''}</summary><div role=\\\"search\\\" aria-label=\\\"Filter authorized organization records\\\"\"],[\"</div>}\\n                    {organizationFocusedRecordId && !workforceStructure.items.some\",\"</div></details>}\\n                    {organizationFocusedRecordId && !workforceStructure.items.some\"],[\"{workforceStructureStatus === 'VERIFIED' && <div style={{display:'flex',gap:8,flexWrap:'wrap'}}>\\n                      <button type=\\\"button\\\" onClick={() => {setOrganizationKind('departments');\",\"{workforceStructureStatus === 'VERIFIED' && <details style={{maxWidth:'100%'}}><summary style={{cursor:'pointer',fontSize:13,fontWeight:650,color:'#173c70',padding:'6px 0'}}>Organization tools</summary><div style={{display:'flex',gap:8,flexWrap:'wrap',paddingTop:8}}>\\n                      <button type=\\\"button\\\" onClick={() => setWorkforceOrganizationRefresh(n => n + 1)} style={{border:'1px solid #aabbd0',borderRadius:8,padding:'8px 12px',background:'#fff',color:'#173c70'}}>Refresh organization</button>\\n                      <button type=\\\"button\\\" onClick={() => {setOrganizationKind('departments');\"],[\"Create position</button>\\n                    </div>}\\n                  </div>}\",\"Create position</button>\\n                    </div></details>}\\n                  </div>}\"],[\": <button type=\\\"button\\\" onClick={() => setWorkforceOrganizationRefresh(n => n + 1)}\\n                      style={{border:'1px solid #aabdd3',borderRadius:8,background:'#fff',color:'#173c70',fontSize:12,fontWeight:700,padding:'10px 13px',minHeight:40}}>\\n                      Refresh organization\\n                    </button>}\",\": null}\"],[\"Verified registry · {organizationVerifiedTotals.departments} departments · {organizationVerifiedTotals.positions} positions · {organizationVerifiedTotals.submitted} submitted for decision\",\"{workforceStructureStatus === 'VERIFIED' ? <>{organizationVerifiedTotals.submitted} submitted for decision · {organizationVerifiedTotals.departments} departments · {organizationVerifiedTotals.positions} positions</> : 'Registry not verified'}\"]]")
p = Path('client/src/components/hr/HrDashboard.jsx')
old = p.read_text()
if 'data-wilsy-org-controls="true"' in old:
    print('WILSY_ORGANIZATION_CONTROLS_ALREADY_APPLIED')
    raise SystemExit(0)
new = old
for a,b in EDITS:
    if new.count(a)!=1:
        raise SystemExit('STOP: unique anchor missing: '+a[:100])
    new = new.replace(a,b,1)
backup = Path.home()/'wilsy-hr-checkpoints'/('HrDashboard-before-on-demand-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.jsx')
backup.parent.mkdir(parents=True,exist_ok=True)
shutil.copy2(p,backup)
tmp=p.with_suffix('.jsx.sync-tmp')
tmp.write_text(new)
tmp.chmod(p.stat().st_mode & 0o777)
tmp.replace(p)
print('Backup:',backup)
print('WILSY_ORGANIZATION_CONTROLS_SYNC_VERIFIED')
# ARTIFACT: scripts/wilsy-mac-sync-organization-controls.py
# VERSION: v1.0.1-SOVEREIGN-SYNC
# AUTHORITY BOUNDARY: Local source synchronization only.
# TENANT POSTURE: Existing EOS tenant controls preserved.
# FAIL-CLOSED POSTURE: Unique source anchors required before replacement.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
