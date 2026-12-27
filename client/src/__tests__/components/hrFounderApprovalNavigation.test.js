/**
 * TITLE: WILSY OS Founder approvals route and authorization certification
 * VERSION: v1.8.0-CANONICAL-FOUNDER-APPROVAL-SCOPE
 * AUTHORITY: WILSY OS Core Governance, source-owned approval journey
 * EPITOME: Direct Owner entry, source readback, graph identity, and auditable approval/rejection.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hrFounderApprovalNavigation.test.js
 * COLLABORATION / OWNERSHIP: WILSY OS Founder decision and Headquarters components
 * CERTIFICATION / UPDATE DATE: 2026-11-29
 * CHANGELOG: v1.8.0-CANONICAL-FOUNDER-APPROVAL-SCOPE asserts the canonical WILSY tenant Owner gate for Founder compensating decisions, matching the backend's explicit canonical-only exception; ordinary Headquarters and People navigation remain separately tenant-scoped.
 * CHANGELOG: v1.7.0-ROUTE-SCOPED-TENANT-OWNER-ASSERTION scopes the no-hard-coded-tenant assertion to the organization-approvals route, leaving intentionally platform-specific Founder corporate evidence and HR routes intact.
 * CHANGELOG: v1.6.0-TENANT-OWNER-ORGANIZATION-ROUTE keeps organization approvals tenant-owner routed rather than hard-coding the WILSY platform tenant; EOS remains the command authority.
 * CHANGELOG: v1.5.0-DECISION-FIRST-FOUNDER-QUEUE-CERT covers compact queue, source facts, responsive action layout and preserved governance readback.
 * CHANGELOG: v1.4.0-HR16-FOUNDER-ROUTER-CERT asserts exact source graph admission before decision mutation and stale backend 404 recovery.
 * CHANGELOG: v1.5.0-DECISION-FIRST-FOUNDER-QUEUE-CERT checks that the canonical route is in the expanded authenticated route allowlist without assuming it is the last entry.
 * CHANGELOG: v1.2.0-HR03-APPROVAL-VIEWPORT-CONTRAST-CERT protects operational text contrast and shared chrome viewport footer in Founder approvals.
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
    const approvalRouteStart = app.indexOf('<Route path="/headquarters/organization-approvals"');
    const approvalRouteEnd = app.indexOf('/>', approvalRouteStart);
    const approvalRoute = app.slice(approvalRouteStart, approvalRouteEnd);
    expect(approvalRoute).toContain("user.role === 'tenant_owner'");
    expect(approvalRoute).toContain("user.tenantId === 'WILSYTENANT-4CD2FZ4O'");
    expect(app).toContain('<FounderOrganizationApprovals />');
    expect(app).toMatch(/['"]\/headquarters\/organization-approvals['"][^;]*\.includes\(location\.pathname\)/);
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
  it('prevents global white-on-light text and keeps the canonical footer visible',()=>{
    expect(approvals).toContain('html body .founderApproval h1,');
    expect(approvals).toContain('html body .founderApproval h2,');
    expect(approvals).toContain('html body .founderApproval .founderApproval__record strong,');
    expect(approvals).toContain('html body .founderApproval .founderApproval__notice strong,');
    expect(approvals).toContain('-webkit-text-fill-color: #132f50 !important;');
    expect(approvals).toContain('.founderApproval { min-height: 100%; min-width: 0;');
    expect(approvals).toContain('.founderApproval__columns { display: grid;');
    expect(app).toContain("(isHrCapacity || location.pathname === '/headquarters/organization-approvals')");
    expect(app).toContain("'h-dvh min-h-0 overflow-hidden'");
    expect(app).toContain("'relative z-30 shrink-0'");
    expect(app).toContain('<WilsySystemFooter');
    expect(approvals).not.toContain('min-height: calc(100vh - 160px)');
  });
  it('keeps active decisions in a compact decision-first workspace, not oversized side panels',()=>{
    expect(approvals).toContain('.founderApproval__columns { display: grid; grid-template-columns: minmax(0,1fr)');
    expect(approvals).toContain('grid-template-columns: repeat(auto-fit,minmax(min(100%,275px),1fr))');
    expect(approvals).toContain('className="founderApproval__decisionSource"');
    expect(approvals).toContain('className="founderApproval__decisionForm"');
    expect(approvals).toContain('className="founderApproval__verifiedFacts"');
    expect(approvals).toContain('>Pending decisions</h2>');
    expect(approvals).toContain("activeRow?'Review selected proposal':'Review a proposal'");
    expect(approvals).toContain('aria-label="Decision outcome"');
    expect(approvals).toContain("decisionMode==='APPROVE'?'Approval justification':'Rejection justification'");
    expect(approvals).toContain('.founderApproval__decision .founderApproval__textarea { min-height: 110px; }');
    expect(approvals).toContain('Founder compensating review.');
    expect(approvals).toContain('founder_override_acknowledged:true');
    expect(approvals).toContain('commandInFlight.current=true');
    expect(approvals).toContain("const readback=await api.get");
  });
  it('requires acknowledgement and EOS approval plus source readback',()=>{
    expect(approvals).toContain("founder_override_acknowledged:true");
    expect(approvals).toContain("if(!permitted || sources.status !== 'VERIFIED' || !sources.graph");
    expect(approvals).toContain("!graphLinkedKeys.has(selected)");
    expect(approvals).toContain("graphLinkedKeys.has(activeRow.key)");
    expect(approvals).toContain("Approval work graph: HTTP_404");
    expect(approvals).toContain("Decisions are disabled until every source and approval-work identity is verified.");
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
 * VERSION: v1.8.0-CANONICAL-FOUNDER-APPROVAL-SCOPE
 * AUTHORITY BOUNDARY: No client-granted permissions.
 * TENANT POSTURE: Exact canonical company guard and EOS readback.
 * FAIL-CLOSED POSTURE: No unverified approval or rejection success.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
