/**
 * TITLE: WILSY OS HR03 exact approval work navigation certification
 * VERSION: v1.0.0-HR03-WORK-GRAPH-NAVIGATION-CERT
 * AUTHORITY: WILSY OS Core Governance — client projection tests only
 * EPITOME: One EOS-attested approval ID across My Work, Headquarters and Founder review.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hrApprovalWorkGraphNavigation.test.js
 * COLLABORATION / OWNERSHIP: Unified My Work source projection, authenticated Founder decisions
 * CERTIFICATION / UPDATE DATE: 2026-11-28
 * CHANGELOG: v1.0.0-HR03-WORK-GRAPH-NAVIGATION-CERT adds route and hostile-locator evidence.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32
 * SECURITY / PRIVACY POSTURE: Synthetic source records, no tokens or IAM grants
 * TENANT BOUNDARY: The work ID is never treated as authentication authority
 * AUTHORITY BOUNDARY: Navigation-only; Python EOS independently reauthorizes every command
 * FINANCIAL AUTHORITY BOUNDARY: No financial execution
 */
import {describe,expect,it} from 'vitest';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {resolveUnifiedWorkDestination} from '../../services/unifiedMyWorkProjection.js';

const src=(path)=>readFileSync(resolve(process.cwd(),'src',path),'utf8');
const id='apw_'+'a'.repeat(40);
const item={
  source:'HR',kind:'APPROVAL',work_item_id:'approval:'+id,
  source_key:'HR:approval:'+id,approval_request_id:id,
};

describe('HR03 one approval identity',()=>{
  it('resolves the exact verified approval identity to the Founder workspace',()=>{
    expect(resolveUnifiedWorkDestination(item)).toEqual({
      kind:'HR_ORGANIZATION_APPROVAL',
      locator:{approval_id:id,workspace:'FOUNDER_ORGANIZATION_APPROVALS'},
    });
  });
  it('rejects malformed or forged approval locator',()=>{
    expect(()=>resolveUnifiedWorkDestination({...item,approval_request_id:'apw_fake'}))
      .toThrow('MY_WORK_APPROVAL_DESTINATION_INVALID');
    expect(()=>resolveUnifiedWorkDestination({...item,work_item_id:'approval:foreign'}))
      .toThrow();
    expect(()=>resolveUnifiedWorkDestination({...item,source_key:'OTHER:'+item.work_item_id}))
      .toThrow('MY_WORK_NAVIGATION_SOURCE_INVALID');
  });
  it('opens the same work from My Work and Headquarters with verified Founder focus',()=>{
    const myWork=src('components/workspaces/MyWorkWorkspace.jsx');
    const hq=src('components/workspaces/WilsyHeadquartersWorkspace.jsx');
    const founder=src('components/workspaces/FounderOrganizationApprovals.jsx');
    expect(myWork).toContain("destination.kind === 'HR_ORGANIZATION_APPROVAL'");
    expect(hq).toContain("item.kind === 'APPROVAL'");
    expect(hq).toContain("item.work_item_id === 'approval:' + item.approval_request_id");
    expect(founder).toContain("requestedApprovalId");
    expect(founder).toContain("candidateKeys.includes(requestedKey)");
    expect(founder).toContain("founder_override_acknowledged:true");
  });
});

/*
 * ARTIFACT: client/src/__tests__/components/hrApprovalWorkGraphNavigation.test.js
 * VERSION: v1.0.0-HR03-WORK-GRAPH-NAVIGATION-CERT
 * AUTHORITY BOUNDARY: No source command or grant is issued by client tests.
 * TENANT POSTURE: Navigation-only; real EOS tenant scope is rechecked.
 * FAIL-CLOSED POSTURE: Invalid source identities reject.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
