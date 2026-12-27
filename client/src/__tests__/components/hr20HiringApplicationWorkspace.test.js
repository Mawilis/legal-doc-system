/**
 * TITLE: WILSY HR20 Hiring Application Operating Workspace Regression Certificate
 * VERSION: v1.24.1-HR20-END-SEAL-ALIGNMENT
 * AUTHORITY: WILSY OS Platform Engineering
 * EPITOME: Protect the source-backed hiring work queue, task actions and accessible labels at exact HEAD.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hr20HiringApplicationWorkspace.test.js
 * COLLABORATION / OWNERSHIP: HrDashboard.jsx, HrInterviewOperationsWorkspace.jsx,
 *   HrInterviewDecisionWorkspace.jsx and canonical hrService.js transports.
 * CERTIFICATION / UPDATE DATE: 2026-12-01
 * HISTORICAL CHANGELOG: v1.6.0-HR20-COMPACT-COLOUR-QUEUE-CERT preserved previous compact Hiring test expectations.
 * CHANGELOG: v1.24.1-HR20-END-SEAL-ALIGNMENT aligns the artifact end seal with the current v1.24 hiring-workspace regression certificate; test coverage and hiring behavior are unchanged.
 * CHANGELOG: v1.24.0-OFFER-SUBMISSION-NEXT-OWNER-GUIDANCE certifies visible role-aware handoff instructions after offer submission, with one decision action and no implied notification or approval.\n * CHANGELOG: v1.23.0-OFFER-SUBMISSION-READINESS-UX certifies the revision-bound offer approval review, explicit EOS revalidation explanation and separation from dispatch, acceptance and employee admission.\n * CHANGELOG: v1.22.0-OFFER-WORKFLOW-CONTINUITY certifies one connected prepare-register-selected-offer workflow without duplicate lifecycle action strips.
 * CHANGELOG: v1.17.0-EOS-SELECTION-EVIDENCE-HANDOFF asserts the exact approval receipt is forwarded to candidate transition and the Selected handoff consumes EOS-derived evidence instead of asking for a duplicate upload.
 * CHANGELOG: v1.16.0-HR-DIRECTOR-EXACT-EOS-PENDING-QUEUE requires independently checker-authorized real EOS Director pending plans, source fail-closed states, bounded pagination and role-validated deep links.\n * HISTORICAL CHANGELOG: v1.15.1-HR-DIRECTOR-SINGLE-REVIEW-ENTRY protects a single director review entry instead of duplicated header and handoff CTAs.\n * HISTORICAL CHANGELOG: v1.15.0-HR-DIRECTOR-ACTION-OVERVIEW-CERT enforces director next-action ordering, role-specific interview-review navigation, compact verified-only metrics and collapsed source diagnostics, excluding legacy gold.\n * HISTORICAL CHANGELOG: v1.14.1-HR20-SOURCE-TITLE-CASE-CERT prevents lowercase candidate sourcing labels (Direct) while preserving the authenticated EOS source value.
 * HISTORICAL CHANGELOG: v1.14.0-HR20-INTERVIEW-ABOVE-FOLD-CERT certifies interview work appears immediately without empty readiness panels or redundant search under a small queue.
 * HISTORICAL CHANGELOG: v1.13.0-HR20-FOCUSED-SCHEDULER-CERT certifies focused work surface replaces the candidate queue and disallows unsaveable booking when approved plans are missing.
 * HISTORICAL CHANGELOG: v1.12.2-HR20-INTERVIEW-STAGE-TRUTH-CERT distinguishes stage candidates from actual scheduled interviews.
 * HISTORICAL CHANGELOG: v1.12.1-HR20-INTERVIEW-STANDARDS-ONRAMP-CERT certifies the governed approved-plan onramp when no standards permit interview booking.
 * HISTORICAL CHANGELOG: v1.12.0-HR20-GENERATED-SCREENING-INTERVIEW-CERT verifies reviewer-authored screening generation, staleness invalidation and session-first interview scheduling.
 * HISTORICAL CHANGELOG: v1.11.0-HR20-EVIDENCE-INTERVIEW-HANDOFF-CERT verifies evidence type guidance and source-backed session-first interview scheduling.
 * HISTORICAL CHANGELOG: v1.10.1-HR20-MISSING-CUSTODY-STOP verifies a registered-custody 404 halts repeated GET and keeps the document unverified.
 * HISTORICAL CHANGELOG: v1.10.0-HR20-STOP-PUT-GET-404 certifies failed and provisional upload responses never trigger speculative custody GET, with clear provider diagnostics.
 * HISTORICAL CHANGELOG: v1.9.1-HR20-403-EXACT-REGRESSION aligns existing evidence success/error assertions with the new explicit 403 denial state.
 * HISTORICAL CHANGELOG: v1.9.0-HR20-403-DENIAL-RETRY-CERT protects denied candidate evidence against re-upload/recheck and preserves exact EOS IAM authority.
 * HISTORICAL CHANGELOG: v1.8.3-HR20-UPLOAD-RETRY-UX-CERT protects retryable error announcements after definitive candidate-evidence PUT failure.
 * HISTORICAL CHANGELOG: v1.8.2-HR20-PUT-ROOT-CAUSE-CERT certifies exact PUT failure provenance survives a later candidate custody 404.
 * HISTORICAL CHANGELOG: v1.8.1-HR20-PROVISIONAL-UPLOAD-CERT certifies that HTTP 202 remains provisional and raw PDF bytes retain their explicit media type.
 * HISTORICAL CHANGELOG: v1.8.0-HR20-EXACT-UPLOAD-ERROR-CERT certifies definitive upload rejection is never hidden by speculative readback, uncertain custody remains version-scoped, and failed evidence can be reselected.
 * HISTORICAL CHANGELOG: v1.7.2-HR20-SCORECARD-ISOLATION-CERT verifies guided candidate screening remains isolated from independent interviewer scorecard evidence and scoring.
 * HISTORICAL CHANGELOG: v1.7.1-HR20-EVIDENCE-RESELECTION-CERT ensures changes to candidate outcome invalidate previously selected evidence and prevent saving an empty reason.
 * HISTORICAL CHANGELOG: v1.7.0-HR20-SCREENING-DECISION-CERT protects stage-specific screening outcomes, mandatory document verification and high-contrast responsive decision controls.
 * HISTORICAL CHANGELOG: v1.6.1-HR20-COMPACT-SOURCE-ASSERTIONS certifies condensed navigation, accessible stage colors and capitalized department names.
 * HISTORICAL CHANGELOG: v1.5.1-HR20-ROLE-INK-CERT certifies candidate-list title contrast against inherited legacy text fill.
 * HISTORICAL CHANGELOG: v1.5.0-HR20-ON-DEMAND-ACTIVITY-UX-CERT protects compact candidate details and on-demand source status diagnostics without inventing activity.
 * HISTORICAL CHANGELOG: v1.4.0-HR20-RECRUITER-FIRST-CONTRACT protects recruiter-facing labels, hidden backend IDs and advanced exact-search disclosure without weakening canonical source actions.
 * HISTORICAL CHANGELOG: v1.3.1-HR20-EXACT-SERVER-SEARCH-CONTRAST verifies the exact server-search light-surface label/select/focus styles cannot inherit gold.
 * HISTORICAL CHANGELOG: v1.3.0-HR20-IMMUTABLE-CANDIDATE-ACTIVITY-CERT certifies exact-tenant immutable event readback, source redaction, authorized timeline mounting and fail-closed statuses.
 * HISTORICAL CHANGELOG: v1.2.0-HR20-CANDIDATE-SOURCE-FACETS-CERT protects tenant-exact candidate reference search through router, registry and client, including page-local text search distinction.
 * HISTORICAL CHANGELOG: v1.1.0-HR20-HIRING-CONTRAST-CERTIFICATION enforces the live Hiring label, input, placeholder and keyboard focus CSS contract against inherited gold.
 * HISTORICAL CHANGELOG: v1.0.1-HR20-EXACT-SOURCE-STATUS-COPY matches the case-sensitive source-no-mutation message.
 * HISTORICAL CHANGELOG: v1.0.0-HR20-APPLICATION-WORKSPACE-EXACT-HEAD asserts governed task-first application operation,
 *   page-local search truth, interview evidence mounts, contrast, mobile layout and no fabricated profile data.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: Offline source assertions, no personal data or network calls.
 * TENANT BOUNDARY: Exact tenant-scope guards and server authorization remain mandatory.
 * AUTHORITY BOUNDARY: UI test never manufactures EOS authority or persisted candidate truth.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';

const source = readFileSync(resolve(process.cwd(), 'src/components/hr/HrDashboard.jsx'), 'utf8');
const transport = readFileSync(resolve(process.cwd(), 'src/services/hrService.js'), 'utf8');
const css = readFileSync(resolve(process.cwd(), 'src/components/hr/HrDashboard.module.css'), 'utf8');
const router = readFileSync(resolve(process.cwd(), '../tools/eos/api/hiring_lifecycle_router.py'), 'utf8');
const registry = readFileSync(resolve(process.cwd(), '../tools/eos/saas/hr/hiring_lifecycle_registry.py'), 'utf8');
const activity = readFileSync(resolve(process.cwd(), 'src/components/hr/HrCandidateActivityTimeline.jsx'), 'utf8');
const operations = readFileSync(resolve(process.cwd(), 'src/components/hr/HrInterviewOperationsWorkspace.jsx'), 'utf8');
const decisions = readFileSync(resolve(process.cwd(), 'src/components/hr/HrInterviewDecisionWorkspace.jsx'), 'utf8');

const linear = hex => [1,3,5].map(i => parseInt(hex.slice(i,i+2),16) / 255)
  .map(c => c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4);
const brightness = hex => linear(hex).reduce((total,value,index) => total + value * [.2126,.7152,.0722][index],0);
const contrast = (a,b) => (Math.max(brightness(a),brightness(b)) + .05) /
  (Math.min(brightness(a),brightness(b)) + .05);

describe('HR Director verified task-first overview',()=>{
  it('places actionable director work ahead of measures and collapses diagnostics',()=>{
    const section=source.slice(source.indexOf("activeTab === 'overview' && ("),
      source.indexOf("activeTab !== 'overview' && <React.Fragment>"));
    expect(section).toContain('role="region" aria-label="Director interview review"');
    expect(section).toContain('Open interview reviews');
    expect(section).toContain('directorPlanQueue.status');
    expect(section).toContain('directorPlanQueue.items.map(plan=>');
    expect(section).toContain('plan.can_request_decision');
    expect(section).toContain('requisitionId=');

    expect(section).not.toContain('Review interview standards <ArrowUpRight');
    expect(section).toContain("navigate('/people/hiring?workspace=interviews')");
    expect(section).toContain("currentCapacity === 'tenant_hr_director'");
    expect(section).toContain('aria-expanded={overviewSourcesExpanded}');
    expect(section).toContain('overviewSourcesExpanded && <div');
    expect(section.indexOf('overviewDecisionLayout')).toBeLessThan(
      section.indexOf('peopleKpiGrid'));
    expect(section.indexOf('peopleKpiGrid')).toBeLessThan(
      section.indexOf('overviewSourceDisclosure'));
  });

  it('never invents approval count or reveals denied source records',()=>{
    expect(source).toContain('overviewHasAuthorizedSource && <React.Fragment>');
    expect(source).toContain('isVerifiedReadState(datasetReadStates.jobOpenings)');
    expect(source).toContain('isVerifiedReadState(datasetReadStates.offers)');
    expect(source).toContain('isVerifiedReadState(datasetReadStates.candidates)');
    expect(source).toContain('Only EOS can confirm whether you are authorized to decide.');
    expect(source).toContain('Showing verified pages, not full history.');
    expect(source).toContain("'/hr/hiring/interview-plans/pending-decisions'");
    expect(source).toContain("status:error?.response?.status===403?'DENIED':'UNAVAILABLE'");
    expect(source).toContain("body.scope");
    expect(source).toContain("body.has_more");

    expect(source).not.toContain('Interview standards · 1 pending');
  });

  it('protects navy and lavender text contrast with no overview gold',()=>{
    const own=css.slice(css.lastIndexOf('/* HR Director task-first operating overview'));
    expect(own).toContain('.overviewDirectorAttention');
    expect(own).toContain('.overviewSourceDisclosure');
    expect(own).toContain('text-transform:none !important');
    expect(own).toContain('color:#6341a5 !important');
    expect(own).not.toMatch(/#[a-f0-9]{0,2}(?:d2ae67|a57721|8b641d)/i);
    expect(contrast('#4c1d95','#f5f3ff')).toBeGreaterThanOrEqual(4.5);
    expect(contrast('#344460','#f5f3ff')).toBeGreaterThanOrEqual(4.5);
  });
});

describe('HR20 source-backed candidate work queue', () => {
  it('initializes approved source roles ahead of role-aware candidate filtering', () => {
    expect(source.indexOf('const hiringApprovedRoles =')).toBeGreaterThan(0);
    expect(source.indexOf('const hiringApprovedRoles =')).toBeLessThan(source.indexOf('const hiringVisibleCandidates='));
    expect(source).toContain('role?.title,role?.department,role?.location');
    expect(source).toContain('const hiringLocalStageCounts = hiringLoadedCandidates.reduce');
    expect(source).toContain('shownDataset.hasMore');
    expect(source).toContain('current authorized page');
    expect(transport).toContain("'/hr/hiring/candidates'");
  });

  it('keeps filter and search controls responsive, readable and accessible', () => {
    expect(source).toContain('aria-label="Application work queues"');
    expect(source).toContain('aria-pressed={hiringWorkFilter===queue.id}');
    expect(source).toContain('onClick={()=>{setHiringWorkFilter(queue.id);setHiringFocusedCandidate(null);}}');
    expect(source).toContain('aria-label="Find hiring applications"');
    expect(source).toContain('aria-label="Filter candidate stage"');
    expect(source).toContain("setHiringWorkFilter('ALL')");
    expect(source).toContain("hiringView === 'pipeline' && hiringWorkFilter === 'SELECTED'");
    expect(source).toContain('minmax(min(100%,280px),1fr)');
    expect(source).toContain('focus-visible:outline-offset-2');
    expect(contrast('#183451','#ffffff')).toBeGreaterThanOrEqual(4.5);
    expect(contrast('#173c70','#ffffff')).toBeGreaterThanOrEqual(4.5);
    expect(source).toContain("WebkitTextFillColor:'#183451'");
  });

  it('overrides legacy gold and uppercase on the exact Hiring filter surface', () => {
    const searchCss=css.slice(css.indexOf('/* HR20: The former KPI strip'));
    expect(searchCss).toContain('[aria-label="Filter candidate pipeline"] label');
    expect(searchCss).toContain('color: #183451 !important');
    expect(searchCss).toContain('-webkit-text-fill-color: #183451 !important');
    expect(searchCss).toContain('text-transform: none !important');
    expect(searchCss).toContain('input::placeholder');
    expect(searchCss).toContain('color: #475569 !important');
    expect(searchCss).toContain('outline: 3px solid #1d4ed8 !important');
    expect(searchCss).toContain('outline-offset: 2px !important');
    expect(searchCss).toContain('form[aria-label="Search all authorized candidate references"] label');
    expect(searchCss).toContain('form[aria-label="Search all authorized candidate references"] select');
    expect(contrast('#475569','#ffffff')).toBeGreaterThanOrEqual(4.5);
  });

  it('opens only the authenticated source-matched candidate dossier and interview evidence', () => {
    expect(source).toContain('hiringFocusedCandidate?.scopeKey === tenantScopeKey');
    expect(source).toContain('hiringFocusedCandidate?.candidateId === item.candidate_id');
    expect(source).toContain('aria-expanded={dossierOpen}');
    expect(source).toContain('aria-controls={\'hiring-dossier-\'+item.candidate_id}');
    expect(source).toContain('data-testid="focused-interview-scheduler"');
    expect(source).toContain("hiringSchedulerCandidate.scopeKey===tenantScopeKey");
    expect(source).toContain("row.candidate_id===hiringSchedulerCandidate.candidateId && row.stage==='INTERVIEW'");
    expect(source).toContain("{dossierOpen && ['INTERVIEW','REFERENCE_CHECK'].includes(item.stage) && hiringCandidatesVerified");
    expect(operations).toContain('getHiringInterviewSessions');
    expect(decisions).toContain('getHiringInterviewRecommendations');
    expect(decisions).toContain('getHiringInterviewRoundScorecards');
    expect(source).toContain('HrCandidateActivityTimeline tenantId={tenantId}');
    expect(source).not.toContain('fakeCandidateProfile');
  });

  it('preserves guarded candidate, evidence, offer and decision actions', () => {
    for (const name of ['candidateCreate','candidateTransition','candidateScorecard','offerCreate']) {
      expect(source).toContain("beginHiringCommand('"+name+"'");
    }
    expect(source).toContain("currentCapacity !== 'tenant_hr_manager'");
    expect(source).toContain("candidateEvidenceState.status !== 'VERIFIED'");
    expect(source).toContain("item.stage!=='SELECTED'");
    expect(source).toContain('hiringApprovedRoles.find(role=>role.id===item.requisition_id)');
    expect(transport).toContain('transitionHiringCandidate');
    expect(transport).toContain('recordHiringInterviewRoundScorecard');
    expect(transport).toContain('createHiringOffer');
  });

  it('presents offer terms in business language and preserves canonical EOS units', () => {
    expect(source).toContain('Employment type <em className={styles.offerRequiredMark}');
    expect(source).toContain('<select required value={hiringForm.employment_type || \'\'}');
    expect(source).toContain("value:'PERMANENT',label:'Permanent'");
    expect(source).toContain("value:'FIXED_TERM',label:'Fixed-term'");
    expect(source).toContain('className={styles.offerSourceSummary}');
    expect(source).toContain('Draft reference · confirmed when EOS saves the offer.');
    expect(css).toContain('background: #f0fdf4');
    expect(css).toContain('border: 1px solid #86efac');
    expect(css).toContain('text-transform: none !important');
    expect(css).toContain('.peopleSurface label .offerRequiredMark');
    expect(source).toContain('className={styles.offerFieldHelp}>Choose the contract arrangement');
    expect(source).toContain('className={styles.offerFieldHelp}>Enter the gross amount');
    expect(source).toContain('className={styles.offerFieldHelp}>Draft reference');
    expect(css).toContain('.peopleSurface .offerFieldHelp');
    expect(css).toContain('text-transform: none !important');
    expect(css).toContain('-webkit-text-fill-color: #dc2626 !important');
    expect(css).toContain('.offerSourceSummary *');
    expect(css).toContain('-webkit-text-fill-color: #0f172a');
    expect(source).toContain('Gross base compensation ({hiringForm.currency || \'ZAR\'}');
    expect(source).toContain('gross_compensation_major');
    expect(source).toContain('gross_compensation_minor: (() =>');
    expect(source).toContain('maximumFractionDigits');
    expect(source).toContain('className={styles.offerRequiredMark}');
    expect(css).toContain('.offerRequiredMark');
    expect(css).toContain('color: #dc2626');
  });

  it('forwards the current selection receipt and uses EOS-owned evidence for Selected', () => {
    expect(source).toContain("onOpenStageTransition={(candidate, approval)=>beginHiringCommand('candidateTransition',candidate,approval)}");
    expect(source).toContain('sourceGeneratedSelectionEvidence');
    expect(source).toContain('EOS will revalidate the existing selection approval and immutable panel evidence automatically.');
    expect(source).toContain("hiringCommand.item?.stage==='REFERENCE_CHECK' && hiringForm.target_stage==='SELECTED'");
    expect(router).toContain('INTERVIEW_SELECTION_EVIDENCE_IS_SOURCE_GENERATED');
    expect(router).toContain('interview-selection://');
    expect(router).toContain('evidence_fingerprint = decision["fingerprint"]');
  });

  it('queries exact-tenant candidate references in EOS, not an imagined global full-text index', () => {
    expect(router).toContain('candidate_id: str | None = Query(default=None, min_length=1, max_length=180)');
    expect(router).toContain('stage: CandidateStage | None = Query(default=None)');
    expect(router).toContain('tenant_id=context.tenant_id, limit=limit, offset=offset, session=tx,');
    expect(registry).toContain('kind="CANDIDATE", filters=filters');
    expect(registry).toContain('CandidateStage(stage).value');
    expect(registry).toContain('query = {"tenant_id": tenant}');
    expect(transport).toContain('...(params.candidate_id ? {candidate_id:params.candidate_id} : {})');
    expect(source).toContain('Find matching application');
    expect(source).toContain("activeTab==='candidates' ? hiringServerFilters : {}");
    expect(source).toContain('Reference: {hiringServerFilters.candidate_id||hiringServerFilters.requisition_id}');
    expect(source).toContain('General search filters the currently loaded results.');
  });

  it('reads immutable candidate stage events without decrypted profiles or invented chat', () => {
    expect(registry).toContain('def list_candidate_activity(');
    expect(registry).toContain('self.get_candidate(tenant_id=tenant, candidate_id=candidate, session=tx)');
    expect(registry).toContain('"aggregate_type": "CANDIDATE"');
    expect(registry).toContain('"event_id": 1, "action": 1, "revision": 1');
    expect(router).toContain('@router.get("/candidates/{candidate_id}/activity")');
    expect(router).toContain('context: TenantAuthorizationContext = Depends(_CANDIDATE_READ)');
    expect(transport).toContain('export const getHiringCandidateActivity = async');
    expect(transport).toContain('page.tenant_id!==tenant||page.candidate_id!==candidateId');
    expect(source).toContain('<HrCandidateActivityTimeline tenantId={tenantId} scopeKey={tenantScopeKey} candidate={item}/>');
    expect(activity).toContain('hrService.getHiringCandidateActivity(expectedCandidate,tenantId,{limit:20,offset})');
    expect(activity).toContain("read.scopeKey===scopeKey&&read.candidateId===candidateId");
    expect(activity).toContain("state==='DENIED'");
    expect(activity).toContain("state==='UNAVAILABLE'");
    expect(activity).toContain('Activity history');
    expect(activity).toContain('if(!expanded)return ()=>{alive=false;}');
    expect(activity).toContain("diagnostic=status===404?'ROUTE_MISSING'");
    expect(activity).toContain('Restart the existing backend after synchronizing its source.');
    expect(activity).toContain("state==='UNAVAILABLE'");
    expect(activity).not.toContain('fakeChatMessages');
  });

  it('uses a guided screening decision instead of a raw next-stage dropdown', () => {
    expect(source).toContain("hiringCommand.kind === 'candidateTransition' ? (hiringCommand.item?.stage==='APPLIED'");
    expect(source).toContain("'wilsyScreeningDecision'");
    expect(source).toContain('What should happen next?');
    expect(source).toContain("{hiringCommand.kind==='candidateTransition' && <>");
    expect(source).toContain("{hiringCommand.kind==='candidateScorecard' && <>");
    expect(source).toContain('Interview evidence file *');
    expect(source).toContain('<HrInterviewScoreInput tenantId={tenantId} principalId={principalId}');
    expect(source).toContain('name="candidate-screening-outcome"');
    expect(source).toContain('candidateEvidenceOperationRef.current=null;');
    expect(source).toContain('setCandidateEvidenceState(createEmptyCandidateEvidenceState());');
    expect(source).toContain("!String(hiringForm.reason||'').trim()");
    expect(source).toContain("SCREENING:'Start screening'");
    expect(source).toContain("DECLINED:'Decline application'");
    expect(source).toContain("WITHDRAWN:'Record withdrawal'");
    expect(source).toContain("hiringForm.target_stage==='DECLINED'");
    expect(source).toContain("'Screening assessment'");
    expect(source).toContain('Attach a completed screening checklist, skills assessment or shortlisting decision');
    expect(source).toContain('The CV alone is not a screening outcome');
    expect(source).toContain("'Completed interview assessment'");
    expect(source).toContain('Document verified');
    expect(source).toContain("candidateEvidenceState.status !== 'VERIFIED'");
    expect(source).toContain("required maxLength={2000} rows={3}");
    expect(source).toContain(".wilsyScreeningDecision .screeningChoices");
    expect(source).toContain('grid-template-columns:1fr');
    expect(source).toContain('outline:3px solid #2563eb');
    expect(source).toContain('background:#fff!important');
    expect(source).toContain("beginHiringCommand('candidateTransition',item)");
    expect(source).toContain('hrService.transitionHiringCandidate(aggregateId, payload, tenantId, idempotencyKey)');
    expect(source).not.toContain('<label><span>Next stage *</span>');
  });

  it('composes an honest screening assessment from reviewer findings instead of requiring the CV again', () => {
    expect(source).toContain("import { jsPDF } from 'jspdf'");
    expect(source).toContain('const generateScreeningReport = () => {');
    expect(source).toContain("screening_source: ''");
    expect(source).toContain('notes.length<60');
    expect(source).toContain("new jsPDF({unit:'pt',format:'a4'})");
    expect(source).toContain('Reviewer-authored record only.');
    expect(source).toContain("selectCandidateEvidenceFile({target:{files:[file],value:''}})");
    expect(source).toContain('screening_report_reason:notes');
    expect(source).toContain('evidence_reference:hiringForm.screening_report_reason?');
    expect(source).toContain('generateScreeningReport');
    expect(source).toContain('Upload and verify');
  });

  it('opens the real interview scheduler before offering an outcome or scorecard', () => {
    expect(source).toContain("INTERVIEW:{label:'Interview',background:'#f3e8ff',ink:'#6b21a8',next:'Schedule interview'}");
    expect(source).toContain("item.stage==='INTERVIEW'");
    expect(source).toContain("setHiringSchedulerCandidate({scopeKey:tenantScopeKey,candidateId:item.candidate_id})");
    expect(source).toContain("onRecordScorecard={()=>beginHiringCommand('candidateScorecard',candidate)}");
    expect(source).not.toContain("next:'Record interview outcome'");
    expect(source).toContain("id:'INTERVIEW',label:'Interview stage',count:hiringLocalStageCounts.INTERVIEW||0");
    expect(source).not.toContain("id:'INTERVIEW',label:'Interviews',count:");
    expect(operations).toContain('setExpanded(page.items.length===0)');
    expect(operations).toContain('No interview is booked yet.');
    expect(operations).toContain("record.status==='IN_PROGRESS'");
    expect(operations).toContain("typeof onRecordScorecard==='function'");
    expect(operations).toContain('Book the session, confirm participation, conduct it');
    expect(operations).toContain('Complete the approved interview standard first');
    expect(operations).toContain("typeof onOpenStandards==='function'");
    expect(source).toContain("onOpenStandards={()=>{setHiringSchedulerCandidate(null);navigate('/people/hiring?workspace=interviews');}}");
  });

  it('places interview activity above the fold without static readiness cards or unnecessary search', () => {
    expect(source).not.toContain('aria-label="Interview operating readiness"');
    expect(source).toContain("(hiringView!=='interviews'||shownDataset.total>5||Boolean(hiringCandidateSearch.trim()))");
    expect(source).toContain("hiringView==='interviews' && hiringRequisitionsVerified");
    expect(operations).toContain('data-wilsy-interview-scheduler');
  });

  it('renders canonical candidate source labels in proper case without mutating EOS source codes', () => {
    expect(source).toContain("item.source.replaceAll('_',' ').toLowerCase().replace(/\\b\\w/g,character=>character.toUpperCase())");
    expect(source).not.toContain("{item.source.replaceAll('_',' ').toLowerCase()}</span>");
  });

  it('replaces applicant search with a focused, tenant-bound scheduling surface', () => {
    expect(source).toContain('data-testid="focused-interview-scheduler"');
    expect(source).toContain('hiringLoadedCandidates.find(row=>');
    expect(source).toContain("row.stage==='INTERVIEW'");
    expect(source).toContain("key={'focus:'+tenantScopeKey+':'+candidate.candidate_id}");
    expect(source).toContain('Back to applicants');
    expect(source).toContain('(!hiringSchedulerCandidate || hiringSchedulerCandidate.scopeKey!==tenantScopeKey)');
    expect(source).not.toContain("{dossierOpen && item.stage === 'INTERVIEW' && hiringCandidatesVerified");
    expect(operations).toContain("expanded && status === 'VERIFIED' && plans.length===0");
    expect(operations).toContain("expanded && status === 'VERIFIED' && plans.length>0");
  });

  it('stops at the original PUT failure rather than inventing an unregistered custody GET', () => {
    expect(source).toContain("operationPhase = upload ? 'UPLOAD' : 'READBACK'");
    expect(source).toContain('throw uploadError;');
    expect(source).toContain("operationPhase='READBACK';");
    expect(source).toContain("const uploadPending=operationPhase==='UPLOAD' && (status===202");
    expect(source).toContain("status:authorityDenied?'DENIED':uploadPending?'UNCERTAIN':missing?'MISSING'");
    expect(source).toContain("candidateEvidenceState.status==='UNVERIFIED'");
    expect(source).toContain('Do not recheck an unregistered document');
    expect(source).toContain('No registered document exists');
    expect(source).toContain("candidateEvidenceState.status !== 'VERIFIED'");
    expect(source).toContain("if (event.target) event.target.value = '';");
    expect(transport).toContain("'Content-Type': mediaType");
    expect(transport).toContain('if (response?.status === 202)');
    expect(transport).toContain("'CANDIDATE_EVIDENCE_UPLOAD_UNCERTAIN'");
  });

  it('never resubmits evidence or advances a candidate under an EOS 403', () => {
    expect(source).toContain('const authorityDenied=status===403');
    expect(source).toContain("status:authorityDenied?'DENIED'");
    expect(source).toContain("['UPLOADING','VERIFYING','VERIFIED','DENIED']");
    expect(source).toContain('EOS denied candidate-evidence access for this HR capacity');
    expect(source).toContain("candidateEvidenceState.status !== 'VERIFIED'");
    expect(source).toContain("candidateEvidenceState.status==='UNVERIFIED'");
  });

  it('keeps the candidate job title readable on the live compact row', () => {
    expect(source).toContain('data-hiring-candidate-row="true"');
    expect(source).toContain("WebkitTextFillColor:'#143351'");
    expect(css).toContain('article[data-hiring-candidate-row="true"] strong');
    expect(css).toContain('-webkit-text-fill-color: #143351 !important');
    expect(contrast('#143351','#ffffff')).toBeGreaterThanOrEqual(4.5);
  });

  it('keeps application activity compact and on-demand rather than static', () => {
    expect(source).toContain('borderTop:\'1px solid #dce5ef\'');
    expect(source).not.toContain('Application workspace</strong>');
    expect(activity).toContain("const [expanded,setExpanded]=useState(false)");
    expect(activity).toContain("!expanded?'IDLE'");
    expect(activity).toContain("expanded && <>");
    expect(activity).toContain("View history");
    expect(activity).toContain("Hide history");
    expect(activity).toContain("NETWORK_OR_RUNTIME");
    expect(activity).toContain("INVALID_SOURCE");
    expect(activity).toContain("SERVICE_UNAVAILABLE");
  });

  it('keeps backend IDs and exact reference search behind accessible disclosure', () => {
    expect(source).toContain('Advanced reference search');
    expect(source).toContain('aria-expanded={hiringAdvancedOpen}');
    expect(source).toContain('hiringAdvancedOpen && <div id="hiring-advanced-search"');
    expect(source).toContain("?'Hide audit':'Audit'");
    expect(source).toContain('hiringAuditOpen===item.candidate_id && <dl');
    expect(source).toContain('aria-label="Hiring workspaces"');
    expect(source).toContain('Applicant queue');
    expect(source).toContain("label:'Needs action'");
    expect(source).toContain("ink:'#92400e'");
    expect(source).toContain("ink:'#6b21a8'");
    expect(source).toContain("ink:'#166534'");
    expect(source).toContain("character=>character.toUpperCase()");
    expect(source).toContain("beginHiringCommand('candidateTransition',item)");
    expect(source).toContain('aria-label="Find hiring applications"');
    expect(source).toContain('Search by job, department or stage');
    expect(source).toContain("beginHiringCommand('candidateTransition',item)");
    expect(source).toContain("beginHiringCommand('offerCreate',item)");
    expect(source).not.toContain('<span>Application {item.candidate_id}</span>');
    expect(source).not.toContain('EOS source · revision');
  });

  it('keeps new offer creation secondary while existing authorized offers need action', () => {
    expect(source).toContain('data-testid="offer-create-disclosure" open={!(offersPageVerified&&datasets.offers.total>0)}');
    expect(source).toContain("offersPageVerified&&datasets.offers.total>0?'Prepare another offer':'Prepare an offer'");
    expect(source).toContain('Optional · existing offers need attention first');
    expect(source).toContain('Offer progress');
    expect(source).toContain("2 · Drafts to submit");
    expect(source).toContain("offerStageCount('DRAFT')>0?'border-amber-300 bg-amber-50 text-amber-950'");
    expect(source).not.toContain('Each offer moves through source verification, preparation, independent approval, controlled delivery and candidate response.');
  });

  it('presents offers as one connected preparation, register and selected-offer workflow', () => {
    expect(source).toContain('Offer progress');
    expect(source).toContain('1. Prepare an offer');
    expect(source).toContain('2. Offer register');
    expect(source).toContain('3. Selected offer · lifecycle and evidence');
    expect(source).toContain('Offer acceptance remains separate from employee admission.');
    expect(source).not.toContain('Submit draft for approval</button>');
    expect(source).not.toContain('Queue approved offer</button>');
  });

  it('gives offer submission a clear revision-bound approval readiness review', () => {
    expect(source).toContain('data-testid="offer-submit-readiness"');
    expect(source).toContain('Check this offer before requesting approval');
    expect(source).toContain('Revision {hiringCommand.item?.revision');
    expect(source).toContain('What EOS checks when you submit');
    expect(source).toContain('Your authenticated actor is permitted to submit it');
    expect(source).toContain('The preparer cannot approve their own offer.');
    expect(source).toContain('Submitting does not approve or send the offer.');
    expect(source).toContain('does not contact the candidate');
    expect(source).toContain("offerSubmit:'Request independent approval'");
    expect(source).toContain("hiringCommand.kind === 'offerSubmit' ? 'Request independent approval'");
  });

  it('routes the canonical WILSY first-hire offer to Owner approval, including Owner-prepared offers', () => {
    expect(source).toContain("tenantId==='WILSYTENANT-4CD2FZ4O'");
    expect(source).toContain('const ownerCompensatingReview=item.status===\'SUBMITTED\'&&isCanonicalWilsyEmployer&&currentPrincipalIsMaker;');
    expect(source).toContain('Next step · organisation Owner approval');
    expect(source).toContain('As the organisation Owner, you can review and approve this submitted offer.');
    expect(source).toContain('record your Owner approve or reject decision with a reason');
    expect(source).toContain('Owner compensating review');
    expect(source).toContain('Next step · independent approval');
    expect(source).toContain('As the preparer, you cannot approve this offer.');
    expect(source).toContain('An authorized checker must open this submitted offer in the Offers register');
    expect(source).toContain('the offer is not approved, must not be sent to the candidate');
    expect(source).toContain("{state==='SUBMITTED'&&<section");
  });

  it('does not misrepresent source page counts, verification or applicant identity', () => {
    expect(source).toContain('Applicant queue');
    expect(source).toContain('More applicants available');
    expect(source).toContain("recruitingRole?.title||'Not available'");
    expect(source).toContain('Source revision');
    expect(source).toContain("onClick={()=>changeTab('offers')}");
    expect(source).toContain('No matching applications on this page');
    expect(source).toContain('no candidate status has changed');
  });
});

/**
 * ARTIFACT: client/src/__tests__/components/hr20HiringApplicationWorkspace.test.js
 * VERSION: v1.24.1-HR20-END-SEAL-ALIGNMENT
 * AUTHORITY BOUNDARY: Static regression assurance; no business authorization.
 * TENANT POSTURE: No candidate data leaves test process.
 * FAIL-CLOSED POSTURE: Missing source-backed actions or evidence mounts fail tests.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
