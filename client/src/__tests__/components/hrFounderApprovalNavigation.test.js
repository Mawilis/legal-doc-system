/**
 * TITLE: WILSY OS Founder approvals route and authorization certification
 * VERSION: v1.1.0-HR03-DURABLE-APPROVAL-NAV-CERT
 * AUTHORITY: WILSY OS Core Governance, source-owned approval journey
 * EPITOME: Direct Owner entry, source readback, graph identity, and auditable approval/rejection.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hrFounderApprovalNavigation.test.js
 * COLLABORATION / OWNERSHIP: WILSY OS Founder decision and Headquarters components
 * CERTIFICATION / UPDATE DATE: 2026-11-28
 * CHANGELOG: v1.1.0-HR03-DURABLE-APPROVAL-NAV-CERT certifies dual-outcome source CAS/readback and graph reconciliation.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32
 * SECURITY / PRIVACY POSTURE: Static contract, no credentials
 * TENANT BOUNDARY: Exact canonical tenant and current Owner guard
 * AUTHORITY BOUNDARY: Client does not grant organizational decision authority
 * FINANCIAL AUTHORITY BOUNDARY: No financial execution
 */
import {describe,it,expect} from 'vitest';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';

const src=(file)=>readFileSync(resolve(process.cwd(),'src',file),'utf8');
const app=src('App.jsx');
const headquarters=src('components/workspaces/WilsyHeadquartersWorkspace.jsx');
const approvals=src('components/workspaces/FounderOrganizationApprovals.jsx');

describe('Founder organization approval route',()=>{
  it('is reachable as a direct signed-in Owner path and not redirected to Headquarters',()=>{
    expect(app).toContain('<Route path="/headquarters/organization-approvals"');
    expect(app).toContain("user.role === 'tenant_owner' && user.tenantId === 'WILSYTENANT-4CD2FZ4O'");
    expect(app).toContain('<FounderOrganizationApprovals />');
    expect(app).toContain("'/headquarters/organization-approvals'].includes(location.pathname)");
    expect(headquarters).toContain('Organization approvals</button>');
    expect(headquarters).toContain("navigate('/headquarters/organization-approvals')");
    expect(headquarters).toContain("platformOwnerWorkspace && operatingCapacity === 'tenant_owner'");
  });
  it('reads and verifies both source-owned pending queues',()=>{
    expect(approvals).toContain("api.get('/hr/workforce/structure',{headers})");
    expect(approvals).toContain("api.get('/hr/workforce/structure/context',{headers})");
    expect(approvals).toContain("WILSY-HR-ORGANIZATION-REGISTRY/V1");
    expect(approvals).toContain("WILSY-HR-BUSINESS-ACTIVITY-CONTEXT/V1");
    expect(approvals).toContain('SOURCE_UNAVAILABLE');
    expect(approvals).toContain('PERMISSION_DENIED');
  });
  it('requires acknowledgement and EOS approval plus source readback',()=>{
    expect(approvals).toContain("founder_override_acknowledged:true");
    expect(approvals).toContain("if(!permitted || command.status === 'PENDING'");
    expect(approvals).toContain("readback=await api.get");
    expect(approvals).toContain("returned?.status!==expectedStatus");
    expect(approvals).toContain("const expectedStatus=decision==='APPROVE'?'APPROVED':'REJECTED'");
    expect(approvals).toContain("approval-work-graph");
    expect(approvals).toContain("api.post('/hr/approval-work-graph/reconcile'");
    expect(approvals).toContain("commandInFlight.current=true");
    expect(approvals).toContain('no approval occurred.');
  });
});

/*
 * ARTIFACT: client/src/__tests__/components/hrFounderApprovalNavigation.test.js
 * VERSION: v1.1.0-HR03-DURABLE-APPROVAL-NAV-CERT
 * AUTHORITY BOUNDARY: No client-granted permissions.
 * TENANT POSTURE: Exact canonical company guard and EOS readback.
 * FAIL-CLOSED POSTURE: No unverified approval or rejection success.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
