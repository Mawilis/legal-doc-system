/**
 * TITLE: WILSY OS Founder Approval Justification Composer
 * VERSION: v1.0.0-SOURCE-BOUND-APPROVAL-DRAFTS
 * AUTHORITY: WILSY OS Core Governance
 * EPITOME: Editable rationale drafts derived from source-verified submitted
 *          Organization/business-activity facts, never an automated decision.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/workspaces/founderApprovalReason.js
 * COLLABORATION / OWNERSHIP: FounderOrganizationApprovals.jsx and Python EOS
 *          organization decision, approval work graph and source readback.
 * CERTIFICATION / UPDATE DATE: 2026-11-29
 * CHANGELOG: v1.0.0-SOURCE-BOUND-APPROVAL-DRAFTS replaces exact-ID-only
 *            hardcoded suggestions with bounded source-specific editable
 *            rationale suggestions for every verified submitted kind.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
 * SECURITY / PRIVACY POSTURE: Pure client computation, no third party/AI,
 *                            unauthenticated fetch, PII capture or persistence.
 * TENANT BOUNDARY: Input must be the currently authenticated/verified source row.
 * AUTHORITY BOUNDARY: No self-checker fiction, implicit acknowledgement,
 *                     authorization, automatic approval or EOS mutation.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
const safe = (value, max=180) => typeof value === 'string'
  ? value.replace(/[\r\n\t]+/g, ' ').replace(/\s+/g, ' ').trim().slice(0,max) : '';

export function suggestFounderApprovalReason(row) {
  if (!row || row.status !== 'SUBMITTED' || !Number.isSafeInteger(row.revision)) return '';
  const prefix = 'As Founder and Director of Wilsy (Pty) Ltd, ';
  const accountability = ' This is an exceptional Founder compensating decision, not an independent checker approval. I acknowledge my responsibility for the organizational purpose, any supporting facts I have independently verified, and the audited EOS decision.';
  if (row.kind === 'organization') {
    if (!['DEPARTMENT','POSITION'].includes(row.recordKind)) return '';
    const title = safe(row.label);
    const recordId = safe(row.recordId,120);
    if (!title || !recordId) return '';
    const isDepartment = row.recordKind === 'DEPARTMENT';
    const unit = isDepartment ? 'department' : 'position';
    const parent = isDepartment
      ? (safe(row.parent,120) ? 'under approved parent department '+safe(row.parent,120) : 'as a top-level organizational unit')
      : (safe(row.department,120) ? 'within the approved department '+safe(row.department,120) : 'with department assignment to be verified');
    const purpose = isDepartment && /executive leadership|chief executive|board/i.test(title)
      ? 'to establish accountable executive leadership, strategic coordination and corporate governance responsibilities'
      : isDepartment
        ? 'to establish an accountable organizational unit with clearly assigned responsibilities, management oversight and operating boundaries'
        : 'to establish a defined role, accountable reporting lines, staffing oversight and appropriate organizational capacity';
    const capacity = !isDepartment && Number.isSafeInteger(row.capacity)
      ? ' The submitted planned capacity is '+row.capacity+'.' : '';
    const effective = safe(row.effectiveFrom,32) ? ' The submitted effective date is '+safe(row.effectiveFrom,32)+'.' : '';
    return (prefix+'I support approval of the submitted '+title+' '+unit+' ('+recordId+', revision '+row.revision+') '+parent+' '+purpose+'.'+capacity+effective+accountability).slice(0,2000);
  }
  if (row.kind === 'activity' && Array.isArray(row.activityIds) && row.activityIds.length) {
    const activities = row.activityIds.filter(id=>typeof id==='string').map(id=>safe(id,90)).filter(Boolean).slice(0,20);
    if (!activities.length) return '';
    return (prefix+'I support approval of the submitted business-activity classification ('+activities.join(', ')+', revision '+row.revision+') because the selected activities are proposed to describe the company’s actual operating scope and organizational responsibilities. This classification must be independently checked against the company’s real activities, not merely the industries served by WILSY OS customers.'+accountability).slice(0,2000);
  }
  return '';
}

/*
 * ARTIFACT: founderApprovalReason.js
 * VERSION: v1.0.0-SOURCE-BOUND-APPROVAL-DRAFTS
 * AUTHORITY BOUNDARY: Suggested reason is editable operator prose only.
 * TENANT POSTURE: Consume authenticated EOS verified rows only.
 * FAIL-CLOSED POSTURE: Unknown or unsubmitted source facts yield no rationale.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
