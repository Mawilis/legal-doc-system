/**
 * TITLE: WILSY OS Founder Source-Bound Suggested Justification Certificate
 * VERSION: v1.1.0-EXPLICIT-USER-SUGGESTION-INSERTION
 * AUTHORITY: WILSY OS Core Governance
 * EPITOME: Prevent exact-record-ID suggestion regression and protect explicit
 *          acknowledgement / independent EOS decision authority.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hrFounderApprovalReason.test.js
 * COLLABORATION / OWNERSHIP: FounderOrganizationApprovals.jsx,
 *                            founderApprovalReason.js, EOS decision router.
 * CERTIFICATION / UPDATE DATE: 2026-11-29
 * CHANGELOG: v1.1.0-EXPLICIT-USER-SUGGESTION-INSERTION ensures suggestion text enters the textarea only when the operator deliberately activates Use suggested reason, and Approve toggles never fill text.
 * CHANGELOG: v1.0.0-EXECUTIVE-LEADERSHIP-SUGGESTION-REGRESSION asserts Executive
 *            Leadership, positions and business activities each get editable
 *            bounded suggested reasons and unknown source rows fail closed.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
 * SECURITY / PRIVACY POSTURE: Synthetic source facts only; no identities.
 * TENANT BOUNDARY: Approved source admissions are verified in UI/EOS.
 * AUTHORITY BOUNDARY: A suggestion never checks acknowledgement or authorizes
 *                     a maker-checker compensation decision automatically.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import {describe,it,expect} from 'vitest';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {suggestFounderApprovalReason} from '../../components/workspaces/founderApprovalReason.js';
const component=readFileSync(resolve(process.cwd(),
  'src/components/workspaces/FounderOrganizationApprovals.jsx'),'utf8');

describe('Founder EOS source-specific justification suggestions',()=>{
  const executive={status:'SUBMITTED',kind:'organization',
    recordKind:'DEPARTMENT',label:'Executive Leadership',
    recordId:'DEP-EXECUTIVE-LEADERSHIP',revision:2,
    parent:null,effectiveFrom:'2026-11-29'};
  it('builds the previously missing Executive Leadership suggestion from the real record',()=>{
    const reason=suggestFounderApprovalReason(executive);
    expect(reason).toContain('Executive Leadership');
    expect(reason).toContain('DEP-EXECUTIVE-LEADERSHIP');
    expect(reason).toContain('revision 2');
    expect(reason).toContain('strategic coordination');
    expect(reason).toContain('top-level organizational unit');
    expect(reason).toContain('2026-11-29');
    expect(reason).toContain('not an independent checker approval');
    expect(reason.length).toBeGreaterThanOrEqual(20);
    expect(reason.length).toBeLessThanOrEqual(2000);
  });
  it('supports any verified submitted department and position rather than hardcoded IDs',()=>{
    const department=suggestFounderApprovalReason({...executive,
      label:'Medical Services',recordId:'DEP-MEDICAL-SERVICES'});
    expect(department).toContain('Medical Services department');
    const position=suggestFounderApprovalReason({...executive,
      recordKind:'POSITION',label:'Chief Executive Officer',recordId:'POS-CEO',
      department:'DEP-EXECUTIVE-LEADERSHIP',capacity:1});
    expect(position).toContain('Chief Executive Officer position');
    expect(position).toContain('planned capacity is 1');
    expect(position).toContain('DEP-EXECUTIVE-LEADERSHIP');
  });
  it('preserves the distinction between proposed business activities and actual customers',()=>{
    const text=suggestFounderApprovalReason({status:'SUBMITTED',kind:'activity',
      activityIds:['technology','legal_services'],revision:3});
    expect(text).toContain('technology, legal_services');
    expect(text).toContain('not merely the industries served');
  });
  it('does not generate suggested approval reasons for unknown or unsubmitted records',()=>{
    expect(suggestFounderApprovalReason({...executive,status:'DRAFT'})).toBe('');
    expect(suggestFounderApprovalReason({...executive,recordKind:'UNVERIFIED'})).toBe('');
    expect(suggestFounderApprovalReason({...executive,recordId:''})).toBe('');
    expect(suggestFounderApprovalReason(null)).toBe('');
  });
  it('requires explicit operator action to insert suggestion; never prechecks or submits',()=>{
    expect(component).toContain('suggestFounderApprovalReason(activeRow)');
    expect(component).not.toContain('setReason(sourceSuggestion)');
    expect(component).toContain("onClick={()=>{setReason(suggestedReason);setAck(false);}}");
    expect(component).toContain("onClick={()=>{setDecisionMode('APPROVE');setReason('');setAck(false);}}");
    expect(component).not.toContain("setDecisionMode('APPROVE');setReason(suggestedReason)");
    expect(component).toContain('graphLinkedKeys.has(row.key)');
    expect(component).toContain('Use suggested reason');
    expect(component).toContain('onChange={event=>setReason(event.target.value)}');
    expect(component).toContain('setAck(false)');
    expect(component).toContain("!ack || reason.trim().length < 20");
    expect(component).toContain("founder_override_acknowledged:true");
    expect(component).toContain('EOS_READBACK_NOT_VERIFIED');
    expect(component).not.toContain("activeRow.recordId==='DEP-INFRASTRUCTURE-OPERATIONS'");
  });
});
/*
 * ARTIFACT: hrFounderApprovalReason.test.js
 * VERSION: v1.1.0-EXPLICIT-USER-SUGGESTION-INSERTION
 * AUTHORITY BOUNDARY: Text-only, never auto-approves or submits.
 * TENANT POSTURE: All records synthetic and source-independent.
 * FAIL-CLOSED POSTURE: Unknown/unsubmitted rows produce no draft.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
