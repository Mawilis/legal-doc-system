/**
 * TITLE: WILSY OS Owner People Governance Route Regression
 * VERSION: v1.2.1-EXACT-OWNER-EOS-SCOPE-TEST
 * AUTHORITY: WILSY OS Headquarters frontend certification
 * EPITOME: Owner views source-owned Organization work without unauthorized HR reads.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hrOwnerPeopleGovernanceRoute.test.js
 * COLLABORATION / OWNERSHIP: Headquarters, Owner People and HR operating workspace.
 * CERTIFICATION / UPDATE DATE: 2026-11-28
 * CHANGELOG: v1.2.1-EXACT-OWNER-EOS-SCOPE-TEST verifies the source response tenant binding with exact optional-chained source syntax; no authorization or session behavior changes.
 * CHANGELOG: v1.2.0-CURRENT-OWNER-CAPACITY-CONTRACT-CERT replaces retired Founder-only UI tenant checks and immediate logout expectation with exact authenticated tenant request scope and the governed global HR capacity confirmation event, without loosening independently authorized EOS boundaries.
 * CHANGELOG: v1.1.0-OWNER-DIRECT-ROUTE-CERT certifies direct Owner workforce URLs are redirected to the governed Owner view.
 * CHANGELOG: v1.0.0-EXACT-CAPACITY-PEOPLE-ROUTE-CERT requires capacity-aware real-source routing.
 * COMPLIANCE: AGENTS.md, POPIA section 19, GDPR Article 32.
 * SECURITY / PRIVACY POSTURE: Source pattern checks, no live credentials.
 * TENANT BOUNDARY: Canonical company Owner only; server retains authorization.
 * AUTHORITY BOUNDARY: No client-created grants or role-switching.
 * FINANCIAL AUTHORITY BOUNDARY: No payroll or financial execution.
 */
import {describe,it,expect} from 'vitest';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';

const source=(path)=>readFileSync(resolve(process.cwd(),'src',path),'utf8');
const app=source('App.jsx');
const hq=source('components/workspaces/WilsyHeadquartersWorkspace.jsx');
const owner=source('components/workspaces/OwnerPeopleGovernanceWorkspace.jsx');
const hr=source('components/hr/HrDashboard.jsx');

describe('Canonical Owner People surface',()=>{
  it('routes Owner and HR separately rather than rendering a rejected HR Director overview',()=>{
    expect(hq).toContain("operatingCapacity === 'tenant_owner'");
    expect(hq).toContain('<OwnerPeopleGovernanceWorkspace');
    expect(hq).toContain(': <HRDashboard user={authUser}');
    expect(hq).toContain("import('./OwnerPeopleGovernanceWorkspace.jsx')");
    expect(app).toContain('<Navigate to="/headquarters?section=hr-workspace" replace />');
    expect(hr).toContain("currentCapacity === 'tenant_hr_manager'");
    expect(hr).toContain("currentCapacity === 'tenant_hr_director'");
  });
  it('reads exact tenant EOS Organization source and rejects unverified responses',()=>{
    expect(owner).toContain("operatingCapacity==='tenant_owner'");
    expect(owner).toContain("typeof tenantId==='string' && tenantId.trim().length>0");
    expect(owner).toContain("scopeRef.current=scopeKey");
    expect(owner).toContain("api.get('/hr/workforce/structure'");
    expect(owner).toContain("'X-Tenant-ID':tenantId");
    expect(owner).toContain("data?.tenant_id===tenantId");
    expect(owner).toContain("EOS_HR_ORGANIZATION_REGISTRY");
    expect(owner).toContain("data.count===data.items.length");
    expect(owner).toContain("status:status===403?'DENIED'");
    expect(owner).toContain("items:[],message:");
  });
  it('keeps governed approval and HR capacity actions separate',()=>{
    expect(owner).toContain("navigate('/headquarters/organization-approvals?approval='+encodeURIComponent(item.approval_id)+'&returnTo=people-governance')");
    expect(owner).toContain("onEnterHrCapacity");
    expect(owner).not.toContain("api.get('/hr/workforce/directory'");
    expect(owner).not.toContain("api.get('/hr/hiring");
    expect(owner).not.toContain("api.post(");
    expect(hq).toContain("wilsy:request-founder-workspace-switch");
    expect(hq).not.toContain("window.location.assign('/login?capacity=hr')");
    expect(app).toContain("setRequestedWorkspaceSwitch('people')");
  });
});

/*
 * ARTIFACT: client/src/__tests__/components/hrOwnerPeopleGovernanceRoute.test.js
 * VERSION: v1.2.1-EXACT-OWNER-EOS-SCOPE-TEST
 * AUTHORITY BOUNDARY: No automatic HR grants or employee admissions.
 * TENANT POSTURE: Only exact authenticated company Owner presentation.
 * FAIL-CLOSED POSTURE: Denied sources never display invented counts.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
