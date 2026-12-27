/**
 * TITLE: WILSY OS — Founder appointment source readiness regression
 * VERSION: v1.14.3-FOUNDER-DYNAMIC-LINK-CONTRACT
 * AUTHORITY: Source-bound UI regression, no IAM or employee creation.
 * EPITOME: Protect the EOS-informed Founder role, corporate office and employment boundary.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hr16FounderEmploymentReadiness.test.js
 * COLLABORATION / OWNERSHIP: FounderEmploymentReadiness, OwnerPeopleGovernanceWorkspace.
 * CERTIFICATION / UPDATE DATE: 2026-11-29
 * CHANGELOG: v1.14.3-FOUNDER-DYNAMIC-LINK-CONTRACT aligns the staffing-link assertion with the current source-verified nonempty linkage projection without relaxing authority or admission gates.
 * CHANGELOG: v1.14.2-FOUNDER-SOURCE-LOADING verifies pending-first source loading, unconditional hook ordering, exact requisition-scoped Founder progress, staffing-link gating, and explicit role selection.\n * CHANGELOG: v1.12.0-CURRENT-FOUNDER-HIRING-UX-CONTRACT aligns Founder readiness assertions with the current source-driven hiring-progress region and admission-gated status copy; no authority relaxation.\n * HISTORICAL CHANGELOG: v1.9.2-FOUNDER-STATUS-ACTION-CERT verifies that pending Founder declarations are actionable and completed Owner declarations are green, never misattributed to HR Director.\n * HISTORICAL CHANGELOG: v1.9.1-DECLARATION-RENDER-ORDER-CERT guards the Founder declaration derivation ordering to prevent a React render-time temporal-dead-zone crash.\n * HISTORICAL CHANGELOG: v1.9.0-SOLO-FOUNDER-DECLARATION-CERT requires an authenticated Owner-only Founder declaration against current protected disclosure and unverified independent identity, with separate user acknowledgement, idempotency, readback and semantic states.\n * HISTORICAL CHANGELOG: v1.8.1-EXPLICIT-CORPORATE-REVIEWER-CERT names a distinct authorized HR Director and preserves independently verified current CIPC review.\n * HISTORICAL CHANGELOG: v1.8.0-COMPACT-CORPORATE-EVIDENCE-UX-CERT asserts source-backed director next actions and historical evidence disclosure without deleting failed uploads.\n * HISTORICAL CHANGELOG: v1.7.0-INITIAL-DIRECTOR-NOTICE-CERT enforces protected CoR14.1A initial-office evidence visibility and nonpromotion of current director verification.\n * HISTORICAL CHANGELOG: v1.6.0-DIRECTOR-BLOCKER-READBACK-CERT certifies authenticated source-reconciled blocker messaging and explicit non-verification without new static cards.\n * HISTORICAL CHANGELOG: v1.5.5-DIRECTOR-EVIDENCE-AMBER-CERT certifies verified custody but independently pending Corporate Director status uses amber not blue; denial stays red.\n * HISTORICAL CHANGELOG: v1.5.4-ACTION-STATE-SPECIFICITY-CERT certifies employee-admission action remains amber, not informational blue, with specificity overriding default typography.\n * HISTORICAL CHANGELOG: v1.5.3-SEMANTIC-EVIDENCE-CUSTODY-CERT ensures custody green, director review amber and short nonduplicated source details while maintaining EOS authority distinctions.\n * HISTORICAL CHANGELOG: v1.5.2-COMPACT-READINESS-COPY-CERT verifies no redundant bottom disclaimer while retaining status-bound director and employment restrictions.\n * HISTORICAL CHANGELOG: v1.5.1-ISSUE-DATE-CALENDAR-CERT verifies inline calendar, future-day rejection, and retained CoR14.3 source date without native date picker dependence.
 * HISTORICAL CHANGELOG: v1.5.0-OWNER-PROFILE-ACCESS-INSPECTION-CERT validates actual read-only My access inspection binding, source contract, session-scope cleanup and fail-closed 403 states.
 * CHANGELOG: v1.4.2-CORPORATE-IAM-DENIAL-DIAGNOSTIC-CERT verifies the blocked next action explains current-role-assignment checks without claiming a grant or current Director verification.
 * CHANGELOG: v1.4.1-SEMANTIC-STATUS-CONTRAST-CERT checks green verified labels, red blocked authority, blue outstanding states and consistent approved-link history while preserving exact EOS guards.
 * CHANGELOG: v1.4.0-TASK-FIRST-READINESS-CERT certifies source-backed next action, completed staffing counters, collapsible audit details and preserved Owner/evidence boundary.
 * CHANGELOG: v1.3.2-STRICT-RECORD-MATCH-ASSERTION-CERT replaces the obsolete inline employee_admitted check with the shared exact persisted-link matcher and no-IAM predicate.
 * CHANGELOG: v1.3.1-READBACK-CERTAINTY-CERT checks exact independent saved-link verification, interrupted-result reconciliation and domain-specific failure feedback without duplicate writes.\n * CHANGELOG: v1.3.0-APPROVED-STAFFING-LINK-CERT verifies a live dual-authorized link source and explicit Founder-controlled exact-revision staffing command without creating employment.
 * CHANGELOG: v1.2.0-EXACT-POSITION-LINKAGE-CERT rejects role title-only headcount linkage and ambiguous approved positions, preserving exact employer and approval state.
 * CHANGELOG: v1.1.1-CIPC-RECEIPT-COPY-CERT aligns the expected source-verified evidence status with the current UI copy without altering the assertion's security semantics.
 * CHANGELOG: v1.1.0-CIPC-EVIDENCE-SAFE-WORKFLOW-CERT asserts protected CIPC EOS read/upload, pending verification and explicit no-current-director claims.
 * CHANGELOG: v1.0.0-FOUNDER-EMPLOYMENT-READINESS-CERT asserts exact tenant, owner-capacity gating, EOS source verification, no inferred employment, and live Organization/headcount navigation.
 * COMPLIANCE: AGENTS.md, POPIA section 19, GDPR Article 32.
 * SECURITY / PRIVACY POSTURE: No certificate personal data or applicant PII.
 * TENANT BOUNDARY: Canonical WILSY only.
 * AUTHORITY BOUNDARY: Employment and corporate records remain separate from organization and headcount.
 * FINANCIAL AUTHORITY BOUNDARY: No payroll.
 */
import {describe,it,expect} from 'vitest';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
const source=path=>readFileSync(resolve(process.cwd(),'src',path),'utf8');
const owner=source('components/workspaces/OwnerPeopleGovernanceWorkspace.jsx');
const hrService=source('services/hrService.js');
const readiness=source('components/workspaces/FounderEmploymentReadiness.jsx');
const app=source('App.jsx');
describe('Founder appointment readiness is never automatic employment',()=>{
  it('derives the selected Founder disclosure before the next-action decision reads it',()=>{
    const evidenceItems=readiness.indexOf("const evidenceItems=currentEvidence.status");
    const activeDisclosure=readiness.indexOf("const activeCurrentDisclosure=");
    const declared=readiness.indexOf("const founderDeclared=");
    const nextAction=readiness.indexOf("const nextAction=");
    expect(evidenceItems).toBeGreaterThan(0);
    expect(activeDisclosure).toBeGreaterThan(evidenceItems);
    expect(declared).toBeGreaterThan(activeDisclosure);
    expect(nextAction).toBeGreaterThan(declared);
  });
  it('exposes a first-party Owner declaration without inventing independent review or IAM',()=>{
    expect(readiness).toContain('FOUNDER_DIRECTOR_DECLARATION_RECORDED');
    expect(readiness).toContain('const activeCurrentDisclosure=featuredEvidence.find');
    expect(readiness).toContain('const founderDeclared=Boolean(activeCurrentDisclosure?.founder_declaration_recorded)');
    expect(readiness).toContain("api.post('/hr/founder/corporate-evidence/'+encodeURIComponent(source.evidence_id)+'/founder-declaration'");
    expect(readiness).toContain("acknowledged_personal_declaration:true");
    expect(readiness).toContain("observed_current_director:true");
    expect(readiness).toContain("'Idempotency-Key':key");
    expect(readiness).toContain("data?.record?.founder_declaration_recorded!==true");
    expect(readiness).toContain("data?.current_director_verified!==false");
    expect(readiness).toContain("data?.employee_admitted!==false");
    expect(readiness).toContain("data?.grants_permissions!==false");
    expect(readiness).toContain('Review and declare current directorship');
    expect(readiness).toContain('Record my Founder declaration');
    expect(readiness).toContain('Founder declaration · Completed');
    expect(readiness).toContain("kind:'COMPLETE'");
    expect(readiness).toContain("item.founder_declaration_recorded?'founderEmployment__status--ready'");
    expect(readiness).toContain('I personally reviewed the official current CIPC disclosure');
    expect(readiness).toContain('setFounderDeclarationExpanded(false)');
    expect(readiness).toContain('founderEmployment__statusSuccess');
  });
  it('keeps latest secure documents visible and expands failed history on request',()=>{
    expect(readiness).toContain('const latestByKind=new Map()');
    expect(readiness).toContain("item.status==='UPLOAD_PENDING'");
    expect(readiness).toContain('const featuredEvidence=[...latestByKind.values()]');
    expect(readiness).toContain('const evidenceHistory=evidenceItems.filter');
    expect(readiness).toContain('evidenceHistory.slice(evidenceHistoryPage*5,evidenceHistoryPage*5+5)');
    expect(readiness).toContain("View evidence history (");
    expect(readiness).toContain('setShowEvidenceHistory(value=>!value)');
    expect(readiness).toContain('aria-expanded={showEvidenceHistory}');
    expect(readiness).toContain('History page {evidenceHistoryPage+1} of {evidenceHistoryPages}');
    expect(readiness).toContain("reviewRecorded||held||uploaded?'founderEmployment__status--attention'");
    expect(readiness).toContain('Director standing · Your Founder declaration is the next action');
    expect(readiness).toContain('founderEmployment__uploadNotice--success');
    expect(readiness).toContain('founderEmployment__uploadNotice--denied');
    expect(readiness).toContain('founderEmployment__status--attention');
    expect(readiness).toContain('founderEmployment__status--ready');
    expect(readiness).not.toContain('PDF stored in protected EOS custody. Current Director verification is still pending.');
  });
  it('shows the real exact-scope EOS IAM inspection in My access rather than a static Owner label',()=>{
    expect(app).toContain("accountDetail!=='access'");
    expect(app).toContain("currentCapacity!=='tenant_owner'");
    expect(app).toContain("api.get('/hr/founder/corporate-evidence/access-inspection'");
    expect(app).toContain("'X-Tenant-ID':sessionUser.tenantId");
    expect(app).toContain("data?.schema==='WILSY-FOUNDER-SELF-ACCESS-INSPECTION/V1'");
    expect(app).toContain("data?.tenant_id===sessionUser.tenantId");
    expect(app).toContain("data?.authorization_role==='TENANT_OWNER'");
    expect(app).toContain('Checking current EOS IAM authority');
    expect(app).toContain('Refresh access');
    expect(app).toContain('setAccessInspectionRevision(value=>value+1)');
    expect(app).toContain('accessInspectionRevision]');
    expect(app).toContain('accessInspection.data.assignment_status');
    expect(app).toContain('accessInspection.data.permissions.map(item');
    expect(app).toContain("item.allowed?'Authorized':'Denied'");
    expect(app).toContain("status:error?.response?.status===403?'DENIED':'UNAVAILABLE'");
    expect(app).toContain('Current IAM assignments remain unverified');
    expect(app).toContain('Owner privileges cannot be pooled or inherited');
    expect(app).toContain("return ()=>{cancelled=true;}");
  });
  it('uses semantic status text and chips without overriding EOS source truth',()=>{
    expect(readiness).toContain("nextAction.kind==='DENIED'?'denied':nextAction.kind==='COMPLETE'?'success':'pending'");
    expect(readiness).toContain("currentEvidence.status==='DENIED'?'denied'");
    expect(readiness).toContain("completedCount===4?'success':'pending'");
    expect(readiness).toContain("staffingReady?'success':'pending'");
    expect(readiness).toContain('className="founderEmployment__fact--attention" role="status">');
    expect(readiness).toContain('Admission gated · interview and executed agreement pending');
    expect(readiness).toContain("founderEmployment__statusTitle--'+nextActionTone");
    expect(readiness).toContain('founderEmployment__statusNote--success');
    expect(readiness).toContain("founderEmployment__disclosureSummary--'+evidenceTone");
    expect(readiness).toContain("const requisitionState=verifiedLink?'Approved · staffing link verified'");
    expect(readiness).toContain('.founderEmployment .founderEmployment__statusTitle--denied{color:#a12622!important');
    expect(readiness).toContain('.founderEmployment .founderEmployment__quickFacts .founderEmployment__fact--success{color:#086343!important');
    expect(readiness).toContain('.founderEmployment .founderEmployment__quickFacts .founderEmployment__fact--pending{color:#194b86!important');
    expect(readiness).toContain("item.employee_admitted===false && item.identity_granted===false");
    expect(readiness).toContain("api.get('/hr/founder/corporate-evidence'");
  });
  it('visibly separates verified evidence custody from pending director verification without oversizing UI',()=>{
    expect(readiness).toContain('Encrypted custody verified');
    expect(readiness).toContain('Official director review required');
    expect(readiness).toContain('Independent review recorded · Identity not yet bound');
    expect(readiness).toContain("item.status==='CUSTODIED_PENDING_VERIFICATION'");
    expect(readiness).toContain('founderEmployment__status--ready');
    expect(readiness).toContain('founderEmployment__status--attention');
    expect(readiness).toContain('.founderEmployment__status--pending{border-color:#b3a17f;background:#f5f1e8;color:#805200!important');
    expect(readiness).toContain('.founderEmployment__statusSuccess{color:#126346!important');
    expect(readiness).toContain('.founderEmployment__statusAttention{color:#805200!important');
    expect(readiness).toContain('.founderEmployment__statusInfo{color:#254b72!important');
    expect(readiness).toContain('Director standing · Your Founder declaration is the next action');
    expect(readiness).toContain('font-size:12px;border-top:1px solid #dce5ef');
  });
  it('makes admission outstanding an amber action rather than a blue informational status',()=>{
    expect(readiness).toContain('className="founderEmployment__fact--attention" role="status">{hiringProgress.status===');
    expect(readiness).toContain('Admission gated · offer execution, employee acceptance and custody pending');
    expect(readiness).toContain('.founderEmployment .founderEmployment__quickFacts .founderEmployment__fact--attention{color:#805200!important');
    expect(readiness).toContain('.founderEmployment .founderEmployment__status--attention{');
    expect(readiness).toContain('.founderEmployment .founderEmployment__statusTitle--pending {');
  });
  it('treats held CIPC evidence with outstanding director verification as amber attention, not a blue badge',()=>{
    expect(readiness).toContain("currentEvidence.status==='DENIED'?'founderEmployment__status--denied'");
    expect(readiness).toContain("'INDEPENDENT_REVIEW_RECORDED','CUSTODIED_PENDING_VERIFICATION'");
    expect(readiness).toContain("?'founderEmployment__status--attention':'founderEmployment__status--pending'");
    expect(readiness).toContain("'Founder declaration required'");
    expect(readiness).toContain('.founderEmployment .founderEmployment__status--attention{');
  });
  it('shows independently sourced current-director verification blockers without false success',()=>{
    expect(readiness).toContain("api.get('/hr/founder/corporate-evidence/director-verification-readiness'");
    expect(readiness).toContain('WILSY-FOUNDER-DIRECTOR-VERIFICATION-READINESS/V1');
    expect(readiness).toContain("value.current_director_verified===false");
    expect(readiness).toContain("value.independent_identity_bound===false");
    expect(readiness).toContain("value.employee_admitted===false");
    expect(readiness).toContain("value.grants_permissions===false");
    expect(readiness).toContain("'OFFICIAL_CURRENT_DISCLOSURE_REQUIRED'");
    expect(readiness).toContain('Next: obtain a current CIPC company disclosure that names the directors, then request independent verification.');
    expect(readiness).toContain('Your current CIPC disclosure is securely held. As the sole Founder, you can personally attest');
    expect(readiness).toContain('An independent HR Director review is recorded. A separate identity-binding workflow');
    expect(readiness).toContain('Director verification check unavailable.');
  });
  it('recognises only real protected CoR14.1A historical appointment evidence and keeps current Director outstanding',()=>{
    expect(readiness).toContain("'CIPC_COR14_1A','CIPC_CURRENT_DISCLOSURE'");
    expect(readiness).toContain("item.original_director_appointment_documented===true");
    expect(readiness).toContain('Original appointment documented');
    expect(readiness).toContain('current Director standing has not been independently established');
    expect(readiness).toContain("'INITIAL_DIRECTOR_APPOINTMENT_DOCUMENTED'");
    expect(readiness).toContain('Register recovered initial Director notice (CoR14.1A)');
    expect(readiness).toContain('setDocumentDate(\'2024-10-30\')');
    expect(readiness).toContain("form.append('document_kind',documentKind)");
    expect(readiness).toContain('value.current_director_verified===false');
    expect(readiness).toContain('value.independent_identity_bound===false');
    expect(readiness).toContain('value.grants_permissions===false');
  });
  it('prioritizes the live Founder interview action and labels completed declaration as a milestone',()=>{
    expect(readiness).toContain('aria-label="Next Founder hiring action"');
    expect(readiness).toContain('Interview in progress · {targetPositionTitle}');
    expect(readiness).toContain('Continue the recorded interview workflow');
    expect(readiness).toContain("nextAction.kind==='COMPLETE'?'Completed governance milestone':'Next required step'");
    expect(readiness).toContain('This governance milestone is complete; no further Founder declaration action is required.');
    expect(readiness).toContain('Admission gated · interview and executed agreement pending');
  });
  it('places the EOS-derived next action and completed staffing checks above expandable audit detail',()=>{
    expect(readiness).toContain('aria-label="Appointment status and next action"');
    expect(readiness).toContain('Next required step');
    expect(readiness).toContain('What has been completed');
    expect(readiness).toContain('{completedCount} / 4 staffing prerequisites verified');
    expect(readiness).toContain('Persisted EOS staffing link: {verifiedLink.link_id}');
    expect(readiness).toContain("currentEvidence.status==='DENIED'");
    expect(readiness).toContain('Corporate evidence access is blocked');
    expect(readiness).toContain('an authorized IAM administrator must inspect the active TENANT_OWNER role assignment');
    expect(readiness).toContain('View all six source checks and audit details');
    expect(readiness).toContain('<details className="founderEmployment__disclosure">');
    expect(readiness).toContain('Corporate evidence ·');
    expect(readiness).toContain("void refreshLinks();void refreshEvidence()");
    expect(readiness).toContain('id="founder-staffing-link"');
    expect(readiness).toContain('Admission gated · interview and executed agreement pending');
    expect(readiness).not.toContain(":'Verify position-to-requisition linkage'}");
  });
  it('requires approved source binding and explicit Founder responsibility before staffing link',()=>{
    expect(readiness).toContain("api.get('/hr/founder/appointment-links'");
    expect(readiness).toContain("api.post('/hr/founder/appointment-links'");
    expect(readiness).toContain('WILSY-FOUNDER-APPOINTMENT-LINKS/V1');
    expect(readiness).toContain('WILSY_CANONICAL_OWNER_POSITION_HEADCOUNT_COMPENSATING_LINK_V1');
    expect(readiness).toContain("positions.length===1 && matching.length===1");
    expect(readiness).toContain("currentLinks.status==='VERIFIED'&&currentLinks.items.length>0");
    expect(readiness).toContain("founder_acknowledged:true");
    expect(readiness).toContain("expected_position_revision:position.revision");
    expect(readiness).toContain("expected_requisition_revision:req.revision");
    expect(readiness).toContain("item.employee_admitted===false && item.identity_granted===false");
    expect(readiness).toContain("!matchesSaved(data?.record)");
    expect(readiness).toContain('Founder compensating staffing decision');
    expect(readiness).toContain('setLinkKey(key)');
  });

  it('requires independently matched persisted link before success and preserves safe retries',()=>{
    expect(readiness).toContain("return {status:'VERIFIED',items:data.items}");
    expect(readiness).toContain('saved.items.filter(matchesSaved).length===1');
    expect(readiness).toContain('if(!await confirmReadback())');
    expect(readiness).toContain('FOUNDER_LINK_PERSISTED_READBACK_UNVERIFIED');
    expect(readiness).toContain('if(await confirmReadback())');
    expect(readiness).toContain("setLinkSubmit({status:'SAVED'");
    expect(readiness).toContain('The original command key is retained');
    expect(readiness).toContain('FOUNDER_LINK_COMMAND_NOT_VERIFIED');
    expect(readiness).toContain("status===422");
    expect(readiness).toContain("status===503");
    expect(readiness).toContain("item.identity_granted===false");
    expect(readiness).toContain("setLinkKey(key)");
    expect(readiness).toContain("setLinkAcknowledged(false);setLinkReason('');setLinkKey('')");
  });
  it('uses exact authenticated Founder employer context and existing EOS reads',()=>{
    expect(readiness).toContain("const TENANT='WILSYTENANT-4CD2FZ4O'");
    expect(readiness).toContain("operatingCapacity==='tenant_owner'");
    expect(readiness).toContain("api.get('/hr/headcount-requisitions/overview'");
    expect(readiness).toContain("data?.source==='EOS_HEADCOUNT_REQUISITIONS'");
    expect(readiness).toContain("data?.tenant_id===TENANT");
    expect(readiness).toContain('scopeRef.current!==requested');
    expect(readiness).toContain("item.status==='APPROVED'");
    expect(readiness).toContain("item.kind==='POSITION'");
  });
  it('distinguishes corporate appointment, position approval and employee admission',()=>{
    expect(readiness).toContain('Corporate Director · Founder evidence');
    expect(readiness).toContain("founderDeclared?'founderEmployment__status--ready'");
    expect(readiness).toContain("founderDeclared?'Founder declaration recorded'");
    expect(readiness).not.toContain('Evidence held · verification pending');
    expect(readiness).toContain('Founder declaration required');
    expect(readiness).toContain('Your current CIPC disclosure and personally authorized Founder declaration are recorded in EOS');
    expect(readiness).toContain('{targetPositionTitle} · Organization position');
    expect(readiness).toContain('{targetPositionTitle} · Headcount');
    expect(readiness).toContain('Employment admission');
    expect(readiness).toContain('Admission outstanding · Action required');
    expect(readiness).not.toContain('This view checks source readiness; it does not create a person');
    expect(readiness).toContain('Your current CIPC disclosure and personally authorized Founder declaration are recorded in EOS');
    expect(readiness).toContain("positions.length===1");
    expect(readiness).toContain('position.department_id===requisition.department_id');
    expect(readiness).toContain('Title and department match · linkage unverified');
    expect(readiness).toContain('Open authorized HR workspace');
    expect(readiness).toContain('securely held CIPC');
    expect(readiness).toContain("api.get('/hr/founder/corporate-evidence'");
    expect(readiness).toContain("api.post('/hr/founder/corporate-evidence'");
    expect(readiness).toContain("data.current_director_verified===false");
    expect(readiness).toContain('Register encrypted document');
    expect(readiness).not.toContain('2024/617944/07');
  });
  it('opens a usable issue-date calendar without depending on native browser picker UI',()=>{
    expect(readiness).toContain('aria-label="Open issue date calendar"');
    expect(readiness).toContain('aria-expanded={dateCalendarOpen}');
    expect(readiness).toContain('aria-label="CIPC document issue date calendar"');
    expect(readiness).toContain('aria-label="Previous month"');
    expect(readiness).toContain('aria-label="Next month"');
    expect(readiness).toContain("dateCalendarMonth>=latestDate.slice(0,7)");
    expect(readiness).toContain("disabled={date>latestDate}");
    expect(readiness).toContain("onClick={()=>{setDocumentDate(date);setDateCalendarOpen(false);}}");
    expect(readiness).toContain('type="text" readOnly required value={documentDate}');
    expect(readiness).not.toContain('type="date"');
    expect(readiness).toContain("custodiedCor143&&!addingDisclosure");
    expect(readiness).toContain('Your CIPC initial Director notice dated ');
    expect(readiness).toContain("form.append('document_kind',documentKind)");
  });
  it('mounts in existing Owner People governance without changing privileges',()=>{
    expect(owner).toContain('FounderEmploymentReadiness');
    expect(owner).toContain('organizationVerified={currentSource.status===\'VERIFIED\'}');
    expect(owner).toContain('organizationRecords={rows}');
    expect(owner).toContain("onOpenHeadcount={()=>navigate('/headquarters?section=hiring&returnTo=people-governance')}");
    expect(owner).toContain('onEnterHrCapacity={onEnterHrCapacity}');
  });

  it('keeps every Founder readiness hook unconditional before denied-session rendering',()=>{
    const deniedReturn=readiness.indexOf('if(!admitted)return null;');
    const hooks=[...readiness.matchAll(/(?:useEffect|useCallback)\(/g)].map(match=>match.index);
    expect(deniedReturn).toBeGreaterThan(0);
    expect(Math.max(...hooks)).toBeLessThan(deniedReturn);
    expect(deniedReturn).toBeLessThan(readiness.indexOf('return <section className="ownerPeople__panel founderEmployment"'));
  });
  it('derives the first-hire role from one exact approved Organization/headcount pair',()=>{
    expect(readiness).not.toContain("const APP_TITLE='Senior Architect'");
    expect(readiness).toContain('const approvedPositions=');
    expect(readiness).toContain("const matchingPairs=current.status==='VERIFIED'&&!current.hasMore");
    expect(readiness).toContain('position.name.trim().toLocaleLowerCase()===requisition.position_title.trim().toLocaleLowerCase()');
    expect(readiness).toContain('position.department_id===requisition.department_id');
    expect(readiness).toContain("const targetPositionTitle=positions.length===1?positions[0].name:'approved first-hire role'");
    expect(readiness).not.toContain('Senior Architect application');
  });
  it('requires an explicit exact role/requisition choice when multiple approved first-hire pairs exist',()=>{
    expect(readiness).toContain("const selectedFirstHirePair=matchingPairs.length===1?matchingPairs[0]");
    expect(readiness).toContain("matchingPairs.find(pair=>selectedFirstHirePairKey===pair.position.record_id+'|'+pair.requisition.requisition_id)");
    expect(readiness).toContain('aria-label="First-hire approved requisition"');
    expect(readiness).toContain('Choose the approved role and requisition for the first hire');
    expect(readiness).toContain("matchingPairs.length>1&&<section");
    expect(readiness).toContain("const mayLink=positions.length===1 && matching.length===1");
    expect(readiness).toContain("setLinkAcknowledged(false);setLinkReason('');setLinkKey('')");
    expect(readiness).toContain('setLinkSubmit({status:\'IDLE\',message:\'\'})');
    expect(readiness).toContain("source.requisition_id!==matching[0].requisition_id");
  });

  it('derives the Founder action from exact EOS candidate and offer stage instead of hard-coded interview copy',()=>{
    expect(readiness).toContain('getFounderHiringProgress(TENANT,matching[0].requisition_id)');
    expect(hrService).toContain('params: {requisition_id: requisitionId}');
    expect(hrService).toContain('value.requisition_id !== requisitionId');
    expect(readiness).not.toContain('getHiringCandidates(TENANT');
    expect(readiness).not.toContain('getHiringOffers(TENANT');
    expect(readiness).toContain("hiringProgress.status==='VERIFIED'&&hiringProgress.offer");
    expect(readiness).toContain('Continue offer and employment agreement review');
    expect(readiness).toContain('The completed interview is not being requested again.');
    expect(readiness).toContain('Admission gated · offer execution, employee acceptance and custody pending');
    expect(readiness).toContain('Checking the {targetPositionTitle} application');
    expect(readiness).toContain("Select the candidate's approved requisition");
    expect(readiness).toContain('setLinkAcknowledged(false);setLinkReason(\'\');setLinkKey(\'\')');
    expect(readiness).toContain("current.status==='PENDING'||currentLinks.status==='PENDING'");
    expect(readiness).toContain("status:'WAITING_FOR_STAFFING_LINK'");
    expect(readiness).toContain('Complete the approved first-hire staffing link');
    expect(readiness).not.toContain('Interview standard &amp; candidate selection');
    expect(readiness).not.toContain('Open interview decision workspace');
    expect(readiness).toContain('var(--wilsy-dna-cobalt,#2436a4)');
    expect(readiness).toContain('var(--wilsy-dna-royal,#3957ff)');
    expect(readiness).toContain('var(--wilsy-dna-sky,#17bdf2)');
    expect(readiness).toContain('var(--wilsy-status-attention-text,#925400)');
  });
});
// ARTIFACT: client/src/__tests__/components/hr16FounderEmploymentReadiness.test.js
// VERSION: v1.14.3-FOUNDER-DYNAMIC-LINK-CONTRACT
// AUTHORITY BOUNDARY: Static regression only, EOS IAM still required.
// TENANT POSTURE: Canonical WILSY only.
// FAIL-CLOSED POSTURE: Unverified current corporate or employee records not claimed.
// FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
// END OF WILSY OS SOVEREIGN ARTIFACT
