/**
 * TITLE: WILSY OS HR14 canonical Founder headcount Headquarters navigation certificate
 * VERSION: v1.5.7-AUTOMATIC-EVIDENCE-ASSERTION-CERT
 * AUTHORITY: UI routing and EOS-source regression assertions, no IAM grant.
 * EPITOME: Owner discovers Founder headcount in Headquarters without old 403-prone legacy list.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hr14FounderHeadcountHeadquarters.test.js
 * COLLABORATION / OWNERSHIP: Headquarters, protected app and Founder Headcount approvals.
 * CERTIFICATION / UPDATE DATE: 2026-11-29
 * CHANGELOG: v1.5.7-AUTOMATIC-EVIDENCE-ASSERTION-CERT removes the retired manual verification button expectation and asserts automatic source comparison and failure-only retry.
 * CHANGELOG: v1.5.6-AUTOMATIC-EVIDENCE-READBACK-CERT confirms remount triggers a fresh automatic EOS comparison and only failed evidence displays a retry action.
 * CHANGELOG: v1.5.5-FOUNDER-HEADQUARTERS-STATUS-CERT protects exact-tenant full-register Founder KPI, zero state, unavailable state, and authorized route.
 * CHANGELOG: v1.5.4-TERMINAL-VERIFICATION-CERT protects green disabled verified state, duplicate-call prevention, per-record scope, refresh invalidation and stale readback locking.
 * CHANGELOG: v1.5.3-INDEPENDENT-EOS-READBACK-CERT verifies explicit persisted EOS comparison, refresh invalidation and unaltered historical reason notice.
 * CHANGELOG: v1.5.2-MAKER-ACKNOWLEDGEMENT-ASSERTION-CERT replaces a retired UI copy assertion with exact current maker status and actual Founder acknowledgement command guards, without granting authority.
 * CHANGELOG: v1.5.1-HISTORY-FIRST-ZERO-PENDING-CERT asserts a compact verified zero-pending status with immediate decision history and preserves the active submitted queue.
 * CHANGELOG: v1.5.0-COMPACT-DECISION-DISCLOSURE-CERT verifies collapsed source-backed decision rows, explicit expand/collapse interaction, accessible state and guarded details after source and capacity changes.
 * CHANGELOG: v1.4.0 verifies narrow legacy EOS terminal evidence recovery with cross-matched ID, status, revision, department and fingerprint and fail-closed mismatch reporting.
 * CHANGELOG: v1.3.0 ensures terminal approved/rejected decisions remain visible with source-verified reason, decision reference, time and basis, without changing pending actions.
 * CHANGELOG: v1.2.0 verifies calm sentence-case text, a concise human-readable Founder acknowledgement, and retained minimum-length/affirmative EOS gates.
 * CHANGELOG: v1.1.0 checks scoped high contrast on the Founder queue heading, record data, amber status and review button under inherited OS chrome styles without changing real EOS authorization.
 * CHANGELOG: v1.0.0 certifies Headquarter's sidebar/card, persisted section route, dedicated Owner source, maker acknowledgement and no access bypass.
 * COMPLIANCE: AGENTS.md, WCAG 2.2, POPIA section 19.
 * SECURITY / PRIVACY POSTURE: Static source assertions without credentials or personal data.
 * TENANT BOUNDARY: Canonical company Owner only; customer HR navigation unchanged.
 * AUTHORITY BOUNDARY: Server-held permissions and Founder designation remain mandatory.
 * FINANCIAL AUTHORITY BOUNDARY: No payroll, offer or financial execution.
 */
import {describe,it,expect} from 'vitest';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';

const src = file => readFileSync(resolve(process.cwd(),'src',file),'utf8');
const headquarters=src('components/workspaces/WilsyHeadquartersWorkspace.jsx');
const owner=src('components/workspaces/FounderHeadcountApprovals.jsx');
const app=src('App.jsx');
const decisions=src('components/hr/FounderHeadcountStart.jsx');

describe('HR14 Founder headcount discoverability and authority',()=>{
  it('shows compact decision summaries and reveals verified evidence only when selected',()=>{
    expect(owner).toContain('const [expandedDecisionId,setExpandedDecisionId]=useState(null)');
    expect(owner).toContain("state.status==='VERIFIED'");
    expect(owner).toContain('setExpandedDecisionId(null)');
    expect(owner).toContain('aria-expanded={expanded}');
    expect(owner).toContain('aria-controls={detailId}');
    expect(owner).toContain('onClick={()=>setExpandedDecisionId(expanded?null:item.requisition_id)}');
    expect(owner).toContain('{expanded && <div id={detailId} className="fh-history-detail">');
    expect(owner).toContain('fh-history-title');
    expect(owner).toContain('fh-history-date');
    expect(owner).toContain('item.decision_evidence.reason');
    expect(owner).toContain('item.decision_evidence.decision_id');
  });

  it('displays history immediately after a compact verified zero-pending summary',()=>{
    expect(owner).toContain("state.status==='VERIFIED'&&<div className={submitted.length===0?'fh-panel-body fh-panel-body--history':'fh-panel-body'}>");
    expect(owner).toContain("state.status==='VERIFIED' && submitted.length===0?'Headcount activity':'Awaiting Founder decision'");
    expect(owner).toContain('.founderHeadcount .fh-panel-body--history .fh-evidence {border-top:0;margin-top:0;padding-top:0;}');
    expect(owner).toContain('No decisions awaiting on this verified page');
    expect(owner).not.toContain('No requisitions awaiting a decision on this page. Recorded decisions are listed below.');
    expect(owner).toContain('{submitted.map(item=><article');
    expect(owner).toContain('<section aria-label="Decision history" className="fh-evidence">');
  });

  it('recovers terminal evidence from a compatible authenticated legacy EOS register',()=>{
    expect(owner).toContain('hydrateHeadcountDecisionEvidence');
    expect(owner).toContain("api.get('/hr/headcount-requisitions',{");
    expect(owner).toContain("record.revision!==item.revision");
    expect(owner).toContain("record.status!==item.status");
    expect(owner).toContain("record.department_id!==item.department_id");
    expect(owner).toContain("record.fingerprint");
    expect(owner).toContain("HEADCOUNT_DECISION_SOURCE_MISMATCH");
    expect(owner).toContain("if(!verified(authoritative,offset))");
    expect(owner).toContain("item.decision_evidence===undefined");
  });

  it('locks a successful saved-record verification as a green disabled per-record control',()=>{
    expect(owner).toContain('const [evidenceChecks,setEvidenceChecks]=useState({})');
    expect(owner).toContain('const evidenceInFlight=useRef(new Set())');
    expect(owner).toContain("['PENDING','VERIFIED'].includes(evidenceChecks[item.requisition_id]?.status)");
    expect(owner).toContain("evidenceInFlight.current.has(item.requisition_id)");
    expect(owner).toContain("className={evidenceChecks[item.requisition_id]?.status==='VERIFIED'?'fh-button fh-button--verified':'fh-button'}");
    expect(owner).toContain("disabled aria-label={evidenceChecks[item.requisition_id]?.status==='VERIFIED'");
    expect(owner).toContain("'✓ Verified'");
    expect(owner).toContain("fh-button--verified:disabled {background:#e4f6eb !important");
    expect(owner).toContain("evidenceInFlight.current.clear()");
    expect(owner).toContain("if(sequence===evidenceSerial.current) evidenceInFlight.current.delete(item.requisition_id)");
  });

  it('automatically re-verifies decision evidence when Headquarters or sidebar remounts the queue',()=>{
    expect(owner).toContain('One authenticated register read verifies all terminal records on this page.');
    expect(owner).toContain("if(!allowed || state.status!=='VERIFIED')return undefined");
    expect(owner).toContain("api.get('/hr/headcount-requisitions',{headers:{'X-Tenant-ID':TENANT}})");
    expect(owner).toContain("setEvidenceChecks(previous=>({...previous,...outcomes}))");
    expect(owner).toContain("approval.decision_id===evidence.decision_id");
    expect(owner).toContain("approval.reason===evidence.reason");
    expect(owner).toContain("approval.decided_at===evidence.decided_at");
    expect(owner).toContain("['APPROVED','REJECTED']");
    expect(owner).toContain('Retry EOS verification');
    expect(owner).not.toContain('>Verify against saved EOS record</button>');
    expect(owner).toContain("'✓ Verified':'Verifying…'");
  });

  it('requires an independent persisted EOS read and compares every recorded decision field',()=>{
    expect(owner).not.toContain('>Verify against saved EOS record</button>');
    expect(owner).toContain('One authenticated register read verifies all terminal records on this page.');
    expect(owner).toContain("'✓ Verified':'Verifying…'");
    expect(owner).toContain('Retry EOS verification');
    expect(owner).toContain("api.get('/hr/headcount-requisitions',{headers:{'X-Tenant-ID':TENANT}})");
    expect(owner).toContain("register?.schema!=='WILSY-HEADCOUNT-REQUISITIONS/V1'");
    expect(owner).toContain('matches.length!==1');
    expect(owner).toContain('record.revision!==item.revision');
    expect(owner).toContain('approval.decision_id!==evidence.decision_id');
    expect(owner).toContain('approval.reason!==evidence.reason');
    expect(owner).toContain('approval.decided_at!==evidence.decided_at');
    expect(owner).toContain('(approval.decision_basis??null)!==(evidence.decision_basis??null)');
    expect(owner).toContain("status:'FAILED'");
    expect(owner).toContain('evidenceSerial.current+=1');
    expect(owner).toContain('Historical decision contains unfinished drafting instructions');
  });

  it('preserves completed decision records with verified EOS reason, date and basis',()=>{
    expect(owner).toContain('Decision history');
    expect(owner).toContain("item.status==='APPROVED'||item.status==='REJECTED'");
    expect(owner).toContain('decision_evidence.decision_id');
    expect(owner).toContain('decision_evidence.decided_at');
    expect(owner).toContain('decision_evidence.reason');
    expect(owner).toContain('Founder compensating review');
    expect(owner).toContain('Independent review');
    expect(owner).toContain('fh-decision-approved');
    expect(owner).toContain('fh-decision-rejected');
    expect(owner).toContain("item.decision_evidence === null");
    expect(owner).toContain("item.decision_evidence.decision === (item.status==='APPROVED'?'APPROVE':'REJECT')");
  });

  it('keeps Founder decision labels sentence case without disabling acknowledgement',()=>{
    expect(decisions).toContain('text-transform:none !important;letter-spacing:normal !important');
    expect(decisions).toContain('Reason for approval');
    expect(decisions).toContain('Reason for rejection');
    expect(decisions).toContain('I understand that I created this requisition');
    expect(decisions).toContain('founder_override_acknowledged: founderAcknowledged');
    expect(decisions).toContain('founderAcknowledged || reason.trim().length < 20');
  });

  it('keeps the source-backed Founder queue legible under inherited legacy gold rules',()=>{
    expect(owner).toContain('founderHeadcount min-h-[65vh]');
    expect(owner).toContain('FOUNDER_HEADCOUNT_STYLES');
    expect(owner).toContain('-webkit-text-fill-color:#142947 !important');
    expect(owner).toContain('.founderHeadcount .fh-status');
    expect(owner).toContain('background:#b45309 !important');
    expect(owner).toContain('-webkit-text-fill-color:#fff !important');
    expect(owner).toContain('.founderHeadcount .fh-action button');
    expect(owner).toContain('fh-fields');
    expect(owner).toContain('data-testid="founder-headcount-decisions"');
    expect(owner).toContain('role="alert"');
    expect(owner).toContain('current_principal_is_maker');
  });

  it('makes the decision surface available directly inside Headquarters',()=>{
    expect(headquarters).toContain('Founder headcount decisions');
    expect(headquarters).toContain('Founder headcount');
    expect(headquarters).not.toContain("platformOwnerWorkspace ? 'Review requests'");
    expect(headquarters).toContain('No decisions pending');
    expect(headquarters).toContain('awaiting decision');
    expect(headquarters).toContain("navigateSection('hiring')");
    expect(headquarters).toContain("section === 'hiring' && platformOwnerWorkspace && operatingCapacity === 'tenant_owner'");
    expect(headquarters).toContain('<FounderHeadcountApprovals embedded');
    expect(headquarters).toContain("'hiring', 'operations'");
    expect(headquarters).toContain("section !== 'hiring' || (platformOwnerWorkspace && operatingCapacity === 'tenant_owner')");
  });
  it('uses a full-register, exact-tenant EOS summary for Founder Headquarters instead of a page count',()=>{
    expect(headquarters).toContain("api.get('/hr/headcount-requisitions/status-summary'");
    expect(headquarters).toContain("payload?.schema !== 'WILSY-HEADCOUNT-STATUS-SUMMARY/V1'");
    expect(headquarters).toContain("payload?.source !== 'EOS_HEADCOUNT_REQUISITIONS'");
    expect(headquarters).toContain('payload?.tenant_id !== workTenantId');
    expect(headquarters).toContain('payload.total !== payload.draft + payload.submitted + payload.approved + payload.rejected');
    expect(headquarters).toContain("section !== 'overview' || showMyWork || !platformOwnerWorkspace");
    expect(headquarters).toContain("founderHeadcountSummaryScope === workScope");
    expect(headquarters).toContain('currentFounderHeadcountSummary.submitted > 0');
    expect(headquarters).toContain('No headcount requests yet');
    expect(headquarters).toContain('Status unavailable');
    expect(headquarters).toContain('View history');
    expect(headquarters).toContain("currentFounderHeadcountSummary.submitted > 0 ? 'hq-blue' : 'hq-green'");
    expect(headquarters).toContain(".hq-neutral{background:#64748b}");
    expect(headquarters).toContain('controller.abort()');
  });
  it('routes Owner headcount into source owned queue, never into a different capacity',()=>{
    expect(app).toContain('<Route path="/people/headcount/*"');
    expect(app).toContain('<ErrorBoundary><FounderHeadcountApprovals /></ErrorBoundary>');
    expect(owner).toContain("api.get('/hr/headcount-requisitions/overview'");
    expect(owner).toContain("item.current_principal_is_maker");
    expect(owner).toContain("user.role==='tenant_owner' && user.tenantId===TENANT");
    // The queue explains maker acknowledgement; the independent decision
    // component enforces its affirmative checkbox and command payload.
    expect(owner).toContain("item.current_principal_is_maker?'Founder acknowledgement required before deciding':'EOS will verify independent reviewer eligibility'");
    expect(decisions).toContain('founder_override_acknowledged: founderAcknowledged');
    expect(decisions).toContain("founderAcknowledged || reason.trim().length < 20");
    expect(owner).toContain('HEADCOUNT_OWNER_READ_PERMISSION_DENIED');
  });
  it('requires source-owned Founder acknowledgement and verifiable outcome',()=>{
    expect(decisions).toContain('founder_override_acknowledged: founderAcknowledged');
    expect(decisions).toContain("founderAcknowledged || reason.trim().length < 20");
    expect(decisions).toContain("data?.approval?.decision_basis !== 'WILSY_CANONICAL_OWNER_HEADCOUNT_COMPENSATING_REVIEW_V1'");
  });
});

// ARTIFACT: client/src/__tests__/components/hr14FounderHeadcountHeadquarters.test.js
// VERSION: v1.5.0-COMPACT-DECISION-DISCLOSURE-CERT
// AUTHORITY BOUNDARY: Static source checks only, server IAM required.
// TENANT POSTURE: Canonical Founder Owner only.
// FAIL-CLOSED POSTURE: No fallback to unverified records or legacy Owner self-approval.
// FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
// END OF WILSY OS SOVEREIGN ARTIFACT
