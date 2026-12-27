/**
 * TITLE: WILSY OS HR06 Hiring Contrast and Source Command UI Certificate
 * VERSION: v1.35.0-CURRENT-OFFER-LIFECYCLE-CONTRACT
 * CHANGELOG: v1.35.0-CURRENT-OFFER-LIFECYCLE-CONTRACT aligns offer inspector, maker-checker and submission assertions with the current source-backed workspace implementation.
 * CHANGELOG: v1.32.0-INTERVIEW-NEXT-ACTION-CONTRACT aligns the regression assertion with the deliberate existing-interview handoff label; preserves the stage gate, scorecard authority and evidence assertions.
 * CHANGELOG: v1.31.0-EMPTY-HIRING-HEADING-LEGIBILITY guards verified Hiring empty-state heading color and WebKit text fill on white against inherited gold; applies to both candidates and interviews.
 * HISTORICAL CHANGELOG: v1.30.0-FOCUSED-HIRING-REGION-TRUTH verifies focused candidate execution has its own accessible name, while regular Hiring keeps the original labelled queue and unchanged color-contrast thresholds.
 * AUTHORITY: WILSY OS Core Governance
 * EPITOME: Enforce readable Hiring dialog labels, controls, help text and
 *          governance-safe candidate workflow copy on white workspace surfaces.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hrHiringContrast.test.js
 * COLLABORATION / OWNERSHIP: HrDashboard.module.css, HrDashboard.jsx, WCAG 2.2.
 * CERTIFICATION / UPDATE DATE: 2026-12-23
 * HISTORICAL CHANGELOG: v1.26.0-HR20-COMPACT-HIRING-CERT preserved previous compact Hiring test expectations.
 * CHANGELOG: v1.30.0-FOCUSED-HIRING-REGION-TRUTH protects the current verified focused candidate variable in scorecard command assertions; no permissive source or IAM change.
 * HISTORICAL CHANGELOG: v1.29.0-HR20-FOCUSED-INTERVIEW-SOURCE-TRUTH certifies the source-resolved candidate in focused scheduling owns the governed interview scorecard action; no outdated candidate-row binding.
 * HISTORICAL CHANGELOG: v1.28.0-HR20-SESSION-FIRST-SCORECARD-CONTRAST certifies approved interview-session scoring is available only on current, in-progress assigned panel rounds.
 * HISTORICAL CHANGELOG: v1.27.0-HR20-GUIDED-SCREENING-UX verifies high-contrast, outcome-specific candidate screening with evidence-gated EOS stage commands.
 * HISTORICAL CHANGELOG: v1.26.1-HR20-RETIRED-STRIP-ASSERTION-REPAIR protects consolidated Hiring navigation, source-backed candidate commands and contrast-safe compact stage filters.
 * HISTORICAL CHANGELOG: v1.25.1-HR20-COMPACT-ACTIVITY-CONTRAST protects recruiter-first copy and compact candidate action surfaces; removes brittle retired backend-facing label expectations.
 * HISTORICAL CHANGELOG: v1.25.0-HR20-TASK-FIRST-HIRING-CONTRAST replaces retired KPI assertions with source-backed Hiring action toolbar and high-contrast readable filter acceptance.
 * HISTORICAL CHANGELOG: v1.24.4-HR20-EXPLICIT-422-FEEDBACK certifies truthful candidate-create validation errors and signed-header transport preservation.
 * HISTORICAL CHANGELOG: v1.24.3-HR20-HIRING-422-TRANSPORT-REGRESSION protects strict applicant-body transport and forensic signed-header separation after 422 body.timestamp.
 * HISTORICAL CHANGELOG: v1.24.2-HR20-SCORING-GUIDANCE-TRUTH certifies current no-automatic-hiring reviewer guidance.
 * HISTORICAL CHANGELOG: v1.24.1-HR20-PRIVACY-NOTICE-TRUTH verifies actual protected-intake privacy copy instead of a retired repeated disclaimer.
 * HISTORICAL CHANGELOG: v1.24.0-HR20-MOUNTED-SCORING-PHONE-SPLIT certifies current round scorecard readback and extracted accessible international applicant phone control rather than retired inline fields.
 * HISTORICAL CHANGELOG: v1.23.0-HR18-DIRECT-OFFERS-GET-PROOF protects direct authenticated Offers register GET, bounded canonical page validation and no unverified records, avoiding any intermediary client circuit suppressing this source.\n * HISTORICAL CHANGELOG: v1.22.0-HR18-CANONICAL-RETRY-TRANSPORT-CERT guards against dual Axios/HR backoff blocking explicit offer/candidate source retry; canonical hiring GETs bypass only the redundant Axios cache while bearer, exact-tenant header, source proof, isolated breaker and independent command guards remain mandatory.\n * HISTORICAL CHANGELOG: v1.21.2-HR18-WCAG-HEX-CALCULATOR-REPAIR normalizes new red/amber contrast fixtures to the existing six-digit CSS luminance test helper, retaining WCAG AA thresholds and scoped gold-inheritance checks.\n * HISTORICAL CHANGELOG: v1.21.1-HR18-TASK-FIRST-INHERITANCE-REGRESSION checks scoped CSS !important override of inherited gold/uppercase selected-candidate labels, WCAG red unavailable and amber pending, no raw error code, with semantic state and authorisation unchanged.\n * HISTORICAL CHANGELOG: v1.21.0-HR18-SEMANTIC-STATUS-CONTRAST-CERT protects high-contrast candidate labels, red denied/unavailable versus amber pending, scope-specific source explanation and no exposed backend code in the Offers workbench.\n * HISTORICAL CHANGELOG: v1.20.3-HR18-SOURCE-RETRY-AND-NO-INFERENCE-CERT certifies explicit user-requested source retry and the actual fail-closed source-readiness explanation, not retired static copy.\n * HISTORICAL CHANGELOG: v1.20.2-HR18-EXACT-DENIAL-COPY-CERT binds source-authorization denial to exact displayed EOS copy while keeping denied creation disabled.\n * HISTORICAL CHANGELOG: v1.20.1-HR18-CURRENT-SELECTOR-AUTHORITY-CERT asserts actual guarded selected-candidate command and the current EOS-denial/verified-page UI copy, without loosening source or maker-checker checks.\n * HISTORICAL CHANGELOG: v1.20.0-HR18-TASK-FIRST-SOURCE-READINESS-CERT certifies the primary candidate picker remains locked until independent authoritative offers, candidate and approved requisition reads; preserves source paging, denial and maker-checker assertions.\n * HISTORICAL CHANGELOG: v1.19.2-HR18-BATCH-SELECTION-REPLAY-GUARD certifies in-flight source batch response cannot appear verified for another current selection.\n * HISTORICAL CHANGELOG: v1.19.1-HR18-SOURCE-EXACT-BATCH-RECEIPT protects per-offer identity, revision and non-executable status.\n * HISTORICAL CHANGELOG: v1.19.0-HR18-NONEXECUTABLE-BATCH-UX protects scope, maker-checker and preview-only semantics.\n * HISTORICAL CHANGELOG: v1.18.1-HR18-RESPONSIVE-LIFECYCLE-CERT checks full-width record lifecycle and onboarding separation.
 * HISTORICAL CHANGELOG: v1.18.0-HR18-TEN-GATE-OFFER-UX-CERT certifies ten-stage source truth and distinct verification semantics.\n * HISTORICAL CHANGELOG: v1.17.1-HR18-FACET-TRANSPORT-SOURCE-TEST certifies source filters across EOS transport.\n * HISTORICAL CHANGELOG: v1.17.0-HR18-EXACT-BUSINESS-FACETS-CERT certifies supported real offer facets.\n * HISTORICAL CHANGELOG: v1.16.0-HR18-OFFER-READ-DENIAL-CERT distinguishes denial, authentication and unavailable source.
 * HISTORICAL CHANGELOG: v1.15.2-HR18-INDEPENDENT-OFFER-CHECKER-CERT rejects same-person offer approval UI.
 * HISTORICAL CHANGELOG: v1.15.1-HR18-CANONICAL-OFFER-TERMS-CERT reads nested EOS offer.terms.
 * HISTORICAL CHANGELOG: v1.15.0-HR18-ENTERPRISE-OFFER-REGISTER-CERT certifies record list, status filters, server search and guarded actions.
 * HISTORICAL CHANGELOG: v1.14.0-HR18-OFFERS-EMPTY-STATE-COMPACTION checks single heading and closed advanced tooling.
 * HISTORICAL CHANGELOG: v1.13.0-HR18-OFFERS-CONTRAST-REGRESSION protects readable navy on light Offers surfaces.
 * HISTORICAL CHANGELOG: v1.12.1-SOURCE-TRUTH-DISPATCH-CERT aligns prior step-three test with queued-not-delivered offer semantics.
 * HISTORICAL CHANGELOG: v1.12.0-SERVER-QUERY-AND-DELIVERY-CERT verifies canonical server-side offer identity/status/sort controls plus accurate page totals without weakening source readiness.
 * HISTORICAL CHANGELOG: v1.11.1-OFFERS-UNPROVEN-READBACK-CERT asserts visible unproven fallback copy for legacy SENT offers rather than an internal enum expression.
 * HISTORICAL CHANGELOG: v1.11.0-OFFERS-DELIVERY-TRUTH-CERT prevents SENT lifecycle from being rendered as recipient delivery without exact-tenant admitted receipt.
 * HISTORICAL CHANGELOG: v1.10.1-OFFERS-ACTION-ROUTE-CERT verifies the fourth offer step uses a real authenticated onboarding deep link rather than a stale Offers URL.
 * HISTORICAL CHANGELOG: v1.10.0-COMPACT-OFFERS-CONTRAST-ACTIONS-CERT verifies compact readable offer KPIs, per-source provenance, and actual guarded lifecycle action handlers rather than decorative steps.
 * HISTORICAL CHANGELOG: v1.9.1-OFFERS-GUIDED-COMPOSER-CERT verifies independent three-source read, immutable selected candidate/requisition, generated draft reference and source-gated offer commands.\n * HISTORICAL CHANGELOG: v1.9.0-OFFERS-WORKBENCH-SOURCE-CONTRACT verifies offers cannot appear ready without currently verified selected candidate and approved requisition, with no fake offers or invented admission.\n * HISTORICAL CHANGELOG: v1.8.0-HR16-CANDIDATE-INTAKE-SOURCE-CONTRACT protects actual verified headcount-context heading and copy from pale gold/white text fill on slate surfaces.
 * CHANGELOG: v1.19.2-HR18-BATCH-SELECTION-REPLAY-GUARD pins current labeled field bindings, verified role selector, interview-stage gating and explicit non-employment copy without weakening source/evidence checks.
 * CHANGELOG: v1.6.1-HR12-NEUTRAL-HEADCOUNT-ACTIONS asserts independent review and draft submission buttons no longer use amber light-surface styling.
 * CHANGELOG: v1.6.0-HR12-HEADCOUNT-COMPOSER-CONTRAST pins actual first-headcount form selectors to readable navy labels, dark text, slate placeholders and white-on-navy selection against white.
 * CHANGELOG: v1.5.0-HR11-LIGHT-HIRING-CONTRAST asserts readable Hiring metric labels, counts, captions and selection on light white surfaces without inherited gold.
 * CHANGELOG: v1.4.1-HR11-ORGANIZATION-SELECTION-CONTRAST verifies readable selection highlight in addition to neutral labels and placeholders.
 * CHANGELOG: v1.4.0-HR11-ORGANIZATION-NEUTRAL-CONTRAST pins organization register search labels/placeholder to neutral contrast-safe colors and explicit browser text-fill so gold inheritance cannot return.
 * CHANGELOG: v1.3.1-HR09-EXACT-INTERVIEW-PROOF pins direct source readback by immutable scorecard identity.
 * CHANGELOG: v1.3.0-HR09-INTERVIEW-SCORECARD-UX-CERT requires candidate-stage-gated rubric controls, evidence readback and no unsupported offer decision from interview assessments.
 * CHANGELOG: v1.2.0-REQUISITION-BOUND-INTAKE-CERT requires selected approved requisition to accompany protected PII creation.
 * CHANGELOG: v1.1.0-HR08-PROTECTED-APPLICANT-INTAKE asserts actual protected contact fields, profile custody command, server-issued candidate intake, approved requisition gate and no manual IDs while retaining contrast checks.
 * CHANGELOG: v1.0.2-HR06-EXACT-JSX-HIRING-LABEL requires the actual JSX icon and accessible Hiring context label, preserving contrast ratios and source-backed admission checks.
 * CHANGELOG: v1.0.1-HR06-EXACT-HIRING-UX-ASSERTIONS binds protected identity limitations to exact existing UI copy without claiming a server-issued candidate ID service exists.
 * CHANGELOG: v1.0.0-HR06-WCAG-READABLE-HIRING-CERT tests minimum 4.5:1
 *            contrast of real client CSS colors against the white modal and
 *            verifies approved-role gating, human action labels and retained
 *            protected identity boundary.
 * COMPLIANCE: AGENTS.md; WCAG 2.2 SC 1.4.3; POPIA section 19; GDPR Article 32.
 * SECURITY / PRIVACY POSTURE: Pure synthetic static assertion; no PII or network.
 * TENANT BOUNDARY: Does not weaken verified EOS requisition/identity admission.
 * AUTHORITY BOUNDARY: UI never claims candidate identity or offer approval.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import {describe,it,expect} from 'vitest';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';

const css=readFileSync(resolve(process.cwd(),'src/components/hr/HrDashboard.module.css'),'utf8');
const headcount=readFileSync(resolve(process.cwd(),'src/components/hr/FounderHeadcountStart.jsx'),'utf8');
const dashboard=readFileSync(resolve(process.cwd(),'src/components/hr/HrDashboard.jsx'),'utf8');
const apiTransport=readFileSync(resolve(process.cwd(),'src/services/api.js'),'utf8');
const scoreInput=readFileSync(resolve(process.cwd(),'src/components/hr/HrInterviewScoreInput.jsx'),'utf8');
const interviewOperations=readFileSync(resolve(process.cwd(),'src/components/hr/HrInterviewOperationsWorkspace.jsx'),'utf8');
const phoneControl=readFileSync(resolve(process.cwd(),'src/components/hr/HrApplicantPhoneField.jsx'),'utf8');
const service=readFileSync(resolve(process.cwd(),'src/services/hrService.js'),'utf8');
const app=readFileSync(resolve(process.cwd(),'src/App.jsx'),'utf8');

const rgb=hex=>[1,3,5].map(n=>parseInt(hex.slice(n,n+2),16)/255)
  .map(value=>value<=0.04045?value/12.92:((value+0.055)/1.055)**2.4);
const luminosity=hex=>{
  const [r,g,b]=rgb(hex);
  return r*0.2126+g*0.7152+b*0.0722;
};
const ratio=(foreground,background)=>{
  const a=luminosity(foreground),b=luminosity(background);
  return (Math.max(a,b)+.05)/(Math.min(a,b)+.05);
};

describe('People light-surface Hiring empty-state heading accessibility',()=>{
  it('protects both verified empty candidate and interview headings against inherited gold',()=>{
    expect(dashboard).toContain('data-testid="people-hiring-empty-heading"');
    expect(dashboard).toContain('className={styles.hiringEmptyHeading}');
    expect(dashboard).toContain("'No interviews ready to schedule':'No candidates yet'");
    const heading=css.match(/\.peopleSurface \.hiringEmptyHeading \{([^}]+)\}/)?.[1];
    expect(heading).toBeTruthy();
    expect(heading).toContain('color: #142d4b !important');
    expect(heading).toContain('-webkit-text-fill-color: #142d4b !important');
    expect(heading).toContain('text-transform: none !important');
    expect(heading).toContain('opacity: 1 !important');
    expect(ratio('#142d4b','#ffffff')).toBeGreaterThanOrEqual(4.5);
  });
});

describe('HR18 canonical source retry transport ownership',()=>{
  it('permits the selected Offers and Candidates GET to reach EOS when the user retries',()=>{
    expect(service).toContain("const isCanonicalHiringRead = endpoint === '/hr/hiring/offers'");
    expect(service).toContain("|| endpoint === '/hr/hiring/candidates'");
    expect(service).toContain("...(isCanonicalHiringRead ? { disableSourceBackoff: true } : {})");
    expect(service).toContain("const sourceCircuit = endpoint === '/hr/hiring/offers' ? offerReadCircuit");
    expect(service).toContain("candidateReadCircuit : hrCircuit");
    expect(service).toContain("retryHiringOffersSource = () => { offerReadCircuit.reset(); candidateReadCircuit.reset(); }");
    expect(service).toContain("headers: { 'X-Tenant-ID': scopedTenantId }");
    expect(service).toContain("if (status === 404 || status === 401 || status === 403) return false");
    expect(service).toContain("throw error;");
  });
  it('does not skip legacy source backoff or mutate independent offer commands',()=>{
    expect(service).toContain("...(isCanonicalHiringRead ? { disableSourceBackoff: true } : {})");
    expect(service).toContain("getResource('/hr/employees'");
    expect(service).toContain("getResource('/hr/recruitment/openings'");
    expect(dashboard).toContain("hrService.retryHiringOffersSource();void loadDashboard();");
    expect(dashboard).toContain("disabled={!offerCreationReady||!offerCreationSelection||!offerCreationRole");
  });
});

describe('HR18 task-first offer selection status and WebKit contrast',()=>{
  it('does not allow inherited gold on the actual selected-candidate label and disabled picker',()=>{
    const label=css.match(/\.peopleSurface \[data-testid="offer-next-task"\] label\[for="wilsy-offer-selected-candidate"\] > span \{([^}]+)\}/)?.[1];
    const disabled=css.match(/\.peopleSurface \[data-testid="offer-next-task"\] #wilsy-offer-selected-candidate:disabled \{([^}]+)\}/)?.[1];
    expect(label).toBeTruthy();
    expect(disabled).toBeTruthy();
    expect(label).toContain('color: #173451 !important');
    expect(label).toContain('-webkit-text-fill-color: #173451 !important');
    expect(disabled).toContain('-webkit-text-fill-color: #334155 !important');
    expect(label).toContain('text-transform: none !important');
    expect(ratio('#173451','#ffffff')).toBeGreaterThanOrEqual(4.5);
    expect(ratio('#334155','#eaf0f7')).toBeGreaterThanOrEqual(4.5);
  });
  it('renders unavailable/denied in readable red and pending verification in amber, never backend codes',()=>{
    expect(dashboard).toContain("data-tone={offerCreationFailed?'unavailable':'pending'}");
    expect(dashboard).toContain("role={offerCreationFailed?'alert':'status'}");
    const red=css.match(/\[data-testid="offer-source-status"\]\[data-tone="unavailable"\] :is\(p,span\) \{([^}]+)\}/)?.[1];
    const amber=css.match(/\[data-testid="offer-source-status"\]\[data-tone="pending"\] :is\(p,span\) \{([^}]+)\}/)?.[1];
    expect(red).toContain('-webkit-text-fill-color: #881337 !important');
    expect(amber).toContain('-webkit-text-fill-color: #78350f !important');
    expect(ratio('#881337','#ffffff')).toBeGreaterThanOrEqual(4.5);
    expect(ratio('#78350f','#ffffff')).toBeGreaterThanOrEqual(4.5);
    expect(dashboard).not.toContain('EOS: {datasetReadStates.offers.errorCode}');
    expect(dashboard).toContain('offerSourceUnavailable.map(source=>source.label)');
    expect(dashboard).toContain('offerSourceDenied.map(source=>source.label)');
  });
});

describe('HR18 Offers light-surface high contrast regression',()=>{
  it('preserves readable navy heading and form labels against white, never inherited gold',()=>{
    expect(dashboard).toContain('data-testid="offer-workbench"');
    expect(dashboard).toContain('aria-label="Search and filter authorized offers"');
    const scope='\\.peopleSurface \\[data-testid="offer-workbench"\\]';
    const heading=css.match(new RegExp(scope+' h3 \\{([^}]+)\\}'))?.[1];
    const labels=css.match(new RegExp(scope+' form\\[aria-label="Search and filter authorized offers"\\] label \\{([^}]+)\\}'))?.[1];
    const fields=css.match(new RegExp(scope+' form\\[aria-label="Search and filter authorized offers"\\] :is\\(select, input\\) \\{([^}]+)\\}'))?.[1];
    expect(heading).toBeTruthy();
    expect(labels).toBeTruthy();
    expect(fields).toBeTruthy();
    for(const [block,color] of [[heading,'#102a43'],[labels,'#173451'],[fields,'#102a43']]){
      expect(block).toContain('color: '+color+' !important');
      expect(block).toContain('-webkit-text-fill-color: '+color+' !important');
      expect(ratio(color,'#ffffff')).toBeGreaterThanOrEqual(4.5);
      expect(block).not.toMatch(/gold|#d4af37|#dfb95f|#f0d78c/i);
    }
    expect(labels).toContain('text-transform: none !important');
    expect(labels).toContain('letter-spacing: normal !important');
  });
});

describe('HR18 Offers final action-first layout acceptance',()=>{
  it('shows a single Offers heading and uses the canonical header for actual controls',()=>{
    const start=dashboard.indexOf("activeTab !== 'employees' && activeTab !== 'candidates' && activeTab !== 'onboarding' && <section");
    const offers=dashboard.indexOf("activeTab==='offers' && <section",start);
    expect(start).toBeGreaterThanOrEqual(0);
    expect(offers).toBeGreaterThan(start);
    const outer=dashboard.slice(start,offers);
    const inner=dashboard.slice(offers,dashboard.indexOf('data-testid="offer-next-task"',offers));
    expect(outer).toContain('id="people-current-heading"');
    expect(outer).toContain("activeTab==='offers' && <div");
    expect(outer).toContain("hrService.retryHiringOffersSource();void loadDashboard();");
    expect(outer).toContain("onClick={()=>changeTab('candidates')}");
    expect(inner).not.toContain('<h3');
    expect(inner).not.toContain('People · Offers</p>');
    expect(inner).not.toContain('Refresh records');
    expect(inner).not.toContain('Hiring pipeline</button>');
    expect(inner).toContain('aria-label="Offer workbench"');
  });

  it('keeps advanced tools truly collapsed by default and scoped to the tenant',()=>{
    expect(dashboard).toContain('<details key={tenantScopeKey+\'-offers-advanced\'} className="group');
    expect(dashboard).toContain('data-testid="offer-tools-disclosure"');
    expect(dashboard).not.toContain('<details open');
    expect(dashboard).toContain('Advanced tools <span');
    expect(dashboard).toContain('group-open:hidden');
    expect(dashboard).toContain('group-open:inline');
    expect(dashboard).not.toContain('· expand</span>');
    expect(dashboard).toContain('aria-label="Search and filter authorized offers"');
    expect(dashboard).toContain('aria-label="Source readiness"');
    expect(dashboard).toContain('aria-label="Offer workflow actions"');
  });

  it('does not fill the empty offer state with four zero-count panels or a redundant footer',()=>{
    expect(dashboard).toContain('offersPageVerified && datasets.offers.total>0 && <div');
    expect(dashboard).toContain('aria-label="Current authorized offer page"');
    expect(dashboard).toContain("!offerCandidatesPageVerified && <p role=\"status\"");
    expect(dashboard).toContain('No employment offers have been recorded for this employer.');
    expect(dashboard).toContain('data-testid="offer-next-task"');
    expect(dashboard).toContain('No selected candidate with an approved requisition on the verified pages.');
    expect(dashboard).toContain('beginVerifiedOffer(offerCreationSelection)');
    expect(dashboard).toContain("beginHiringCommand('offerDecision',submitted)");
    expect(dashboard).toContain("beginHiringCommand('offerSend',approved)");
    expect(dashboard).toContain('Dispatch intent is not proof of recipient delivery.');
  });
});

describe('HR18 offer authority truth in operating surface',()=>{
  it('never treats verified candidates as proof of authorized offer access',()=>{
    expect(dashboard).toContain('const offerCreationReady=offersPageVerified&&offerCandidatesPageVerified&&offerRolesPageVerified');
    expect(dashboard).toContain('offerSourceDenied.map(source=>source.label)');
    expect(dashboard).toContain('Sign in required');
    expect(dashboard).toContain('offerSourceUnavailable.map(source=>source.label)');
    expect(dashboard).toContain('offerSourceDenied.map(source=>source.label)');
    expect(dashboard).toContain('Offer creation is locked until offers, candidates and approved requisitions are verified.');
    expect(dashboard).toContain('Offer records denied by EOS');
    expect(dashboard).toContain('disabled={!offerCreationReady||!offerCreationSelection||!offerCreationRole');
    expect(dashboard).toContain('border-rose-300 bg-rose-50 text-rose-950');
    expect(dashboard).toContain("WebkitTextFillColor:'#173c70'");
    expect(dashboard).toContain("data-tone={offerCreationFailed?'unavailable':'pending'}");
    expect(dashboard).not.toContain('EOS: {datasetReadStates.offers.errorCode}');
    expect(dashboard).toContain('datasetReadStates.offers?.status===HR_READ_STATE.ACCESS_DENIED');
    expect(dashboard).toContain('const offerVisibleRows=offersPageVerified?datasets.offers.items:[]');
  });
});

describe('HR18 governed non-executable batch preview',()=>{
  it('uses only current tenant scoped visible offer rows and never performs bulk actions',()=>{
    expect(dashboard).toContain("offerBatchSelection.scope===tenantScopeKey");
    expect(dashboard).toContain('offerVisibleRows.filter(row=>offerBatchSelection.rows[row.offer_id]===row.revision');
    expect(dashboard).toContain("offerBatchSelection.status==='DRAFT'?'SUBMIT'");
    expect(dashboard).toContain("offerBatchSelection.status==='SUBMITTED'?'DECIDE'");
    expect(dashboard).toContain("offerBatchSelection.status==='APPROVED'?'QUEUE_DISPATCH':null");
    expect(dashboard).toContain("selectedOfferBatch.length>25");
    expect(dashboard).toContain("row.prepared_by_principal_id===principalId");
    expect(dashboard).toContain("data-testid=\"offer-bulk-preflight\"");
    expect(dashboard).toContain("Select offer ${item.offer_id} for read-only batch verification");
    expect(dashboard).toContain("Read-only source preflight. Does not submit, approve, dispatch or sign offers.");
    expect(dashboard).toContain('execution not authorized · no mutations');
    expect(dashboard).toContain('Clear selection');
    expect(dashboard).toContain('Verify selected revisions');
    expect(dashboard).not.toContain("hrService.executeHiringOfferBatch");
  });
  it('strictly checks EOS preview receipt and preserves authorization denials',()=>{
    expect(dashboard).toContain('hrService.previewHiringOfferBatch(');
    expect(dashboard).toContain("snapshot?.operation!==selectedBatchAction");
    expect(dashboard).toContain("snapshot.offer_ids[index]!==row.offer_id");
    expect(dashboard).toContain("snapshot.expected_revisions[index]!==row.revision");
    expect(dashboard).toContain("snapshot?.candidate_accepted!==false||snapshot?.employee_admitted!==false");
    expect(dashboard).toContain('overflow-x-auto whitespace-nowrap');

    expect(dashboard).toContain("snapshot?.execution_authorized!==false||snapshot?.mutations_committed!==0");
    expect(dashboard).toContain('snapshot?.offer_count!==selectedSorted.length');
    expect(dashboard).toContain("tenantScopeKeyRef.current!==currentScope");
    expect(dashboard).toContain("const currentSelectionSignature=currentBatchSelectionSignature;");
    expect(dashboard).toContain("offerBatchPreview.signature===currentBatchSelectionSignature");
    expect(dashboard).toContain("signature:currentSelectionSignature,state:'VERIFIED'");

    expect(dashboard).toContain('EOS denied this operation for the current capacity.');
    expect(dashboard).toContain('At least one offer changed. Refresh authorized records and select again.');
    expect(service).toContain("SUBMIT: 'submit', DECIDE: 'decision', QUEUE_DISPATCH: 'dispatch'");
    expect(service).toContain('/hr/hiring/offers/bulk/${route}/preflight');
    expect(service).toContain('new Set(offers.map(row=>row.offer_id)).size !== offers.length');
    expect(service).toContain("Number.isSafeInteger(row.expected_revision)");
    expect(service).toContain('execution_authorized=false');
  });
});

describe('HR18 Fortune 500 source-truth lifecycle UX',()=>{
  it('makes all ten offer gates available as a source-gated inspector for each real offer',()=>{
    expect(dashboard).toContain('data-testid="offer-lifecycle-evidence"');
    expect(dashboard).toContain('aria-label="Ten-stage employment offer lifecycle"');
    expect(dashboard).toContain('3. Selected offer · lifecycle and evidence');
    const gates=[
      'Authorized opening','Candidate selection','Offer preparation',
      'Independent approval','Legal document custody','Dispatch and delivery',
      'Candidate identity and document review','Signed response',
      'Revisions and exceptions','Employment and IAM admission',
    ];
    for(const gate of gates)expect(dashboard).toContain("name:'"+gate+"'");
    expect(dashboard).toContain('offerJourney.map((stage,index)=>');
    expect(dashboard).toContain('Linked only');
    expect(dashboard).toContain('Evidence required');
    expect(dashboard).toContain('10 evidence gates');
    expect(dashboard).toContain('group mt-3 w-full rounded-lg border');
    expect(dashboard).toContain('sm:grid-cols-2 lg:grid-cols-3');
    expect(dashboard).toContain("state==='ACCEPTED'&&<button type=\"button\" onClick={()=>changeTab('onboarding')}");
    expect(dashboard).toContain('Open governed onboarding workspace');
    expect(dashboard).toContain('Only source-proven stages appear verified.');
    expect(dashboard).not.toContain('All evidence verified');
  });

  it('requires independently evidenced approval, delivery and candidate response rather than status-only inference',()=>{
    expect(dashboard).toContain("const approvedEvidence=item.decision?.approved===true");
    expect(dashboard).toContain("const recipientDelivery=item.delivery_state==='DELIVERED'&&item.recipient_delivered===true");
    expect(dashboard).toContain("const acceptedEvidence=state==='ACCEPTED'&&Boolean(item.acceptance)");
    expect(dashboard).toContain("const declinedEvidence=state==='DECLINED'&&Boolean(item.decline_evidence)");
    expect(dashboard).toContain("A signed PDF and approved legal version require separate protected evidence readback");
    expect(dashboard).toContain('An independent authorized agreement and admission are required');
    expect(dashboard).toContain('it does not authorize a new offer, signature or employment');
    expect(dashboard).toContain('Next authorized action');
    expect(dashboard).toContain('const makerReview=item.status');
    expect(dashboard).toContain('onClick={()=>beginHiringCommand(action,item)}');
    expect(dashboard).not.toContain('offerBatchApprove(');
    expect(dashboard).not.toContain('autoAdmitEmployee(');
  });

  it('exposes the full source-approved status vocabulary without gold-on-white status badges',()=>{
    for(const state of ['DRAFT','SUBMITTED','APPROVED','REJECTED','SENT','ACCEPTED','DECLINED','WITHDRAWN','EXPIRED']){
      expect(dashboard).toContain(",'"+state+"']");
    }
    expect(dashboard).toContain("stage.truth==='verified'?'#065f46'");
    expect(dashboard).toContain("stage.truth==='blocked'?'#991b1b'");
    expect(dashboard).toContain("stage.truth==='pending'?'#92400e'");
    expect(dashboard).toContain('WebkitTextFillColor:stageColor');
    expect(dashboard).toContain('group-open:inline');
  });
});

describe('HR18 enterprise offers register data and authority',()=>{
  it('builds actual offer rows only from verified EOS data and never invents examples',()=>{
    expect(dashboard).toContain('const offerVisibleRows=offersPageVerified?datasets.offers.items:[]');
    expect(dashboard).toContain('data-testid="offers-register"');
    expect(dashboard).toContain('aria-label="Offer records"');
    expect(dashboard).toContain('offerVisibleRows.map(item=>');
    expect(dashboard).toContain('Offer {item.offer_id}');
    expect(dashboard).toContain('Candidate {item.candidate_id} · Requisition {item.requisition_id}');
    expect(dashboard).toContain('Revision {item.revision}');
    expect(dashboard).toContain('item.terms?.position_title');
    expect(dashboard).toContain('item.terms?.employment_type');
    expect(dashboard).toContain('item.terms?.work_location');
    expect(dashboard).toContain('item.terms?.start_date');
    expect(dashboard).toContain('item.terms?.expires_at');
    expect(dashboard).toContain('item.decision?.decided_at');
    expect(dashboard).toContain('aria-label="Authorized employment offers"');
    expect(dashboard).toContain('data-testid="offers-register-empty"');
    expect(dashboard).not.toContain('Example offer #');
  });

  it('exposes EOS-scoped status facets and the exact server search on the offer register',()=>{
    expect(dashboard).toContain('aria-label="Offer status filters"');
    expect(dashboard).toContain("['All',''],['To prepare','DRAFT'],['To approve','SUBMITTED'],['Approved','APPROVED'],['Dispatched','SENT'],['Accepted','ACCEPTED'],['Declined','DECLINED'],['Rejected','REJECTED'],['Withdrawn','WITHDRAWN'],['Expired','EXPIRED']");
    expect(dashboard).toContain('aria-pressed={offerFilters.status===status}');
    expect(dashboard).toContain('setOfferFilters(previous=>({...previous,status}))');
    expect(dashboard).toContain('aria-label="Offer search and sorting"');
    expect(dashboard).toContain('aria-label="Search and filter authorized offers"');
    expect(dashboard).toContain('offer_id:offerFilterDraft.kind');
    expect(dashboard).toContain('candidate_id:offerFilterDraft.kind');
    expect(dashboard).toContain('aria-label="Offer page navigation"');
    expect(dashboard).toContain('updatePageOffset(true)');
    expect(dashboard).toContain('updatePageOffset(false)');
    expect(dashboard).toContain("setOfferFilters({status:'',offer_id:'',candidate_id:'',requisition_id:'',position_title:'',work_location:'',employment_type:'',sort:'newest'})");
    for (const field of ['requisition_id','position_title','work_location','employment_type']) {
      expect(dashboard).toContain(field+":offerFilterDraft.kind");
      expect(service).toContain("...(params."+field+" ? {"+field+":params."+field+"} : {})");
    }
    expect(dashboard).toContain('<option value="requisition_id">Requisition</option>');
    expect(dashboard).toContain('<option value="position_title">Position title</option>');
    expect(dashboard).toContain('<option value="work_location">Work location</option>');
    expect(dashboard).toContain('<option value="employment_type">Employment type</option>');
  });

  it('keeps each independent decision gated by actual offer state and source truth',()=>{
    expect(dashboard).toContain("const action=item.status==='DRAFT'?'offerSubmit':item.status==='SUBMITTED'?'offerDecision':item.status==='APPROVED'?'offerSend':null");
    expect(dashboard).toContain('const currentPrincipalIsMaker=item.current_principal_is_maker===true');
    expect(dashboard).toContain("const ownerCompensatingReview=item.status==='SUBMITTED'&&isCanonicalWilsyEmployer&&currentPrincipalIsMaker");
    expect(dashboard).toContain("const makerReview=item.status==='SUBMITTED'&&currentPrincipalIsMaker&&!isCanonicalWilsyEmployer");
    expect(dashboard).toContain("item.prepared_by_principal_id===principalId");
    expect(dashboard).toContain("disabled={hiringCommandState.status==='PENDING'||makerReview}");
    expect(dashboard).toContain('onClick={()=>beginHiringCommand(action,item)}');
    expect(dashboard).toContain('The maker cannot approve their own offer.');
    expect(dashboard).toContain("item.delivery_state==='DELIVERED'?'Recipient delivery confirmed'");
    expect(dashboard).toContain("item.delivery_state==='PROVIDER_ACCEPTED'?'Provider accepted · delivery unconfirmed'");
    expect(dashboard).toContain("item.delivery_state==='PENDING_DISPATCH'?'Dispatch queued · not delivered'");
    expect(dashboard).toContain('Delivery not independently proven');
    expect(dashboard).toContain('item.status.replaceAll');
    expect(dashboard).toContain("activeTab!=='offers' && isSourceConnected && isVerifiedReadState(shownState)");
    expect(dashboard).not.toContain('approveSelectedOffers');
    expect(dashboard).not.toContain('sendAllOffers');
  });
});

describe('HR Offers governed task-first workbench',()=>{
  it('searches filtered offers on the canonical server and retains a source-backed total',()=>{
    expect(dashboard).toContain('const [offerFilterDraft,setOfferFilterDraft]=useState');
    expect(dashboard).toContain('const [offerFilters,setOfferFilters]=useState');
    expect(dashboard).toContain("await api.get('/hr/hiring/offers'");
    expect(dashboard).toContain("headers: { 'X-Tenant-ID': tenantId }");
    expect(dashboard).toContain("disableSourceBackoff: true");
    expect(dashboard).toContain("!Array.isArray(page.items)");
    expect(dashboard).toContain('aria-label="Search and filter authorized offers"');
    expect(dashboard).toContain('setOfferFilters({');
    expect(dashboard).toContain('candidate_id:offerFilterDraft.kind');
    expect(dashboard).toContain("sort:offerFilterDraft.sort");
    expect(dashboard).toContain('Apply filters');
    expect(dashboard).toContain('Expiry soon');
    expect(dashboard).toContain('matching authorized');
    expect(dashboard).toContain('across all EOS pages');
    expect(dashboard).toContain('setPageStates(previous=>({...previous,offers:{...previous.offers,offset:0}}))');
  });

  it('separates authorized dispatch intent, provider acceptance and recipient delivery',()=>{
    expect(dashboard).toContain("item.delivery_state==='DELIVERED'?'Recipient delivery confirmed'");
    expect(dashboard).toContain("item.delivery_state==='PROVIDER_ACCEPTED'?'Provider accepted · awaiting delivery'");
    expect(dashboard).toContain("item.delivery_state==='PENDING_DISPATCH'?'Dispatch queued · not delivered'");
    expect(dashboard).toContain("item.delivery_state==='DEAD_LETTER'?'Delivery failed · attention required'");
    expect(dashboard).toContain("'Delivery not independently proven'");
    expect(dashboard).toContain("'Dispatch / delivery'");
    expect(dashboard).toContain("item.delivery_state==='DELIVERED').length");
    expect(dashboard).toContain("3 · Queue approved offer");
    expect(dashboard).toContain('Dispatch intent is not proof of recipient delivery.');
    expect(dashboard).not.toContain("3 · Send approved offer");
    expect(dashboard).not.toContain("'Sent or accepted'");
  });

  it('shows compact verified sources and readable source-backed ghost KPI counts',()=>{
    expect(dashboard).toContain('aria-label="Source readiness"');
    expect(dashboard).toContain("['Candidate selection',datasetReadStates.candidates]");
    expect(dashboard).toContain("['Approved requisitions',datasetReadStates.jobOpenings]");
    expect(dashboard).toContain("ready?'Verified'");
    expect(dashboard).toContain('state?.verifiedAt');
    expect(dashboard).toContain("color:'#102a43',WebkitTextFillColor:'#102a43'");
    expect(dashboard).toContain("offersPageVerified?count:'—'");
    expect(dashboard).toContain('No authorized offers yet');
    expect(dashboard).toContain('min-h-[60px]');
    expect(dashboard).toContain('grid grid-cols-2 gap-2 lg:grid-cols-4');
  });
  it('binds every process step to existing navigation or a guarded EOS command',()=>{
    expect(dashboard).toContain('aria-label="Offer workflow actions"');
    expect(dashboard).toContain("onClick={()=>changeTab('candidates')}");
    expect(dashboard).toContain("beginHiringCommand('offerDecision',submitted)");
    expect(dashboard).toContain("beginHiringCommand('offerSend',approved)");
    expect(dashboard).toContain("onClick={()=>changeTab('onboarding')}");
    expect(dashboard).toContain("tabId === 'onboarding' && location.pathname !== '/people/onboarding'");
    expect(dashboard).toContain("navigate('/people/onboarding')");
    expect(dashboard).toContain("path === '/people/onboarding'");
    expect(app).toContain('<Route path="/people/onboarding"');
    expect(app).toContain("'/people/onboarding'");

    expect(dashboard).toContain("offerVisibleRows.some(item=>item.status==='SUBMITTED')");
    expect(dashboard).toContain("offerVisibleRows.some(item=>item.status==='APPROVED')");
    expect(dashboard).toContain('No draft can be created from unverified data.');
  });

  it('loads all three offer-readiness sources when navigating directly to Offers',()=>{
    expect(dashboard).toContain("activeTab === 'offers'");
    expect(dashboard).toContain("fetchTabData('offers', pageStates.offers, '')");
    expect(dashboard).toContain("fetchTabData('candidates', pageStates.candidates, '')");
    expect(dashboard).toContain("fetchTabData('jobOpenings', pageStates.jobOpenings, '')");
    expect(dashboard).toContain("const offersPageVerified=isVerifiedReadState(datasetReadStates.offers)");
  });
  it('provides guided offer references and forbids editing source candidate or requisition identities',()=>{
    expect(dashboard).toContain("item.stage!=='SELECTED'");
    expect(dashboard).toContain("role.status==='APPROVED'");
    expect(dashboard).toContain("!datasets.candidates.items.some(candidate=>candidate.candidate_id===item.candidate_id");
    expect(dashboard).toContain("'OFR-'+globalThis.crypto.randomUUID().replaceAll('-','').toUpperCase()");
    expect(dashboard).toContain("!/^OFR-[A-F0-9]{32}$/.test(payload.offer_id)");
    expect(dashboard).toContain("item.candidate_id!==payload.candidate_id");
    expect(dashboard).toContain("role.title===payload.position_title");
    expect(dashboard).toContain('<input readOnly required maxLength={180} value={hiringForm.candidate_id ||');
    expect(dashboard).toContain('<input readOnly required maxLength={180} value={hiringForm.requisition_id ||');
    expect(dashboard).toContain('<input readOnly required maxLength={180} value={hiringForm.position_title ||');
  });

  it('replaces the generic empty-state for Offers without inventing offers',()=>{
    expect(dashboard).toContain('data-testid="offer-workbench"');
    expect(dashboard).toContain("activeTab!=='offers'");
    expect(dashboard).toContain("No employment offers have been recorded for this employer.");
    expect(dashboard).toContain("offersPageVerified?count:'—'");
    expect(dashboard).toContain('Offer counts reflect this authorized EOS page only.');
    expect(dashboard).toContain('Additional authorized pages exist; this is not a tenant-wide eligibility count.');
  });
  it('admits preparation only from selected candidates linked to approved roles on exact verified pages',()=>{
    expect(dashboard).toContain('const offerCandidatesPageVerified=isVerifiedReadState(datasetReadStates.candidates)');
    expect(dashboard).toContain('const offerRolesPageVerified=isVerifiedReadState(datasetReadStates.jobOpenings)');
    expect(dashboard).toContain("item.stage==='SELECTED'");
    expect(dashboard).toContain('role.id===candidate.requisition_id');
    expect(dashboard).toContain('const beginVerifiedOffer=candidate=>');
    expect(dashboard).toContain("beginHiringCommand('offerCreate',candidate)");
    expect(dashboard).toContain('No selected candidate with an approved requisition on the verified pages.');
    expect(dashboard).toContain("changeTab('candidates')");
  });
  it('keeps offer approval, sending, onboarding, and employment admission distinct',()=>{
    expect(dashboard).toContain('Offer workbench');
    expect(dashboard).toContain('2 · Review decision');
    expect(dashboard).toContain('3 · Queue approved offer');
    expect(dashboard).toContain('4 · Onboarding workspace');
    expect(dashboard).toContain("'offerSubmit'");
    expect(dashboard).toContain("'offerDecision'");
    expect(dashboard).toContain("'offerSend'");
    expect(dashboard).toContain('text-emerald-900');
    expect(dashboard).toContain('text-amber-950');
    expect(dashboard).not.toContain('candidate.stage = \'HIRED\'');
  });
});

describe('HR06 readable governed Hiring',()=>{
  it('meets WCAG AA normal-text contrast for light dialog labels, help, placeholders and inputs',()=>{
    for(const foreground of ['#173451','#405975','#526982']){
      expect(ratio(foreground,'#ffffff')).toBeGreaterThanOrEqual(4.5);
    }
    expect(css).toContain('.hrModal .hrFormGrid label > span');
    expect(css).toContain('-webkit-text-fill-color: #173451 !important;');
    expect(css).toContain('background: #ffffff !important;');
    expect(css).toContain('outline: 3px solid #1d4ed8');
  });
  it('keeps Organization search labels, placeholder, and filtering readable on white',()=>{
    const scoped='[role="search"][aria-label="Filter authorized organization records"]';
    const organizationCss=css.slice(css.indexOf('/* HR11: Organization is a WHITE source-owned operating surface.'));
    expect(organizationCss).toContain(scoped+' label');
    expect(organizationCss).toContain(scoped+' input::placeholder');
    expect(organizationCss).toContain('-webkit-text-fill-color: #173451 !important;');
    expect(organizationCss).toContain('-webkit-text-fill-color: #475569 !important;');
    expect(organizationCss).toContain('-webkit-text-fill-color: #102744 !important;');
    expect(organizationCss).toContain('outline: 3px solid #1d4ed8 !important;');
    expect(organizationCss).toContain('::selection {');
    expect(organizationCss).toContain('background: #173c70 !important;');
    expect(organizationCss).toContain('-webkit-text-fill-color: #ffffff !important;');
    for(const textColor of ['#173451','#475569','#102744','#64748b']){
      expect(ratio(textColor,'#ffffff')).toBeGreaterThanOrEqual(4.5);
    }
    expect(dashboard).toContain('aria-label="Find organization records"');
    expect(dashboard).toContain('placeholder="Search department, position, code or status"');
    expect(dashboard).toContain('aria-label="Organization record filter"');
    expect(dashboard).toContain("setOrganizationRegistryQuery('');setOrganizationRegistryFilter('ALL')");
  });
  it('keeps the actual Hiring work queue readable and source-backed on light surfaces',()=>{
    const scope="aria-labelledby={hiringView==='interviews' && hiringSchedulerCandidate?.scopeKey===tenantScopeKey";
    const candidateCss=css.slice(css.indexOf('/* HR20: The former KPI strip'));
    expect(candidateCss).toContain('[aria-label="Filter candidate pipeline"] label');
    expect(candidateCss).toContain('color: #183451 !important');
    expect(candidateCss).toContain('-webkit-text-fill-color: #183451 !important');
    expect(candidateCss).toContain('text-transform: none !important');
    expect(candidateCss).toContain('input::placeholder');
    expect(candidateCss).toContain('outline: 3px solid #1d4ed8 !important');
    expect(dashboard).toContain('id="people-hiring-heading"');
    expect(dashboard).toContain('Applicant queue');
    expect(dashboard).toContain('aria-label="Hiring workspaces"');
    expect(dashboard).toContain("background:'linear-gradient(90deg,#edf4ff,#fff 65%)'");
    expect(dashboard).toContain("hiringVisibleCandidates.length} shown");
    expect(dashboard).toContain("onClick={()=>changeTab('offers')}");
    expect(dashboard).toContain('Advanced reference search');
    expect(dashboard).toContain('aria-label="Filter candidate stage"');
    expect(dashboard).toContain('General search filters the currently loaded results.');
    expect(dashboard).toContain('beginHiringCommand(\'candidateCreate\')');
    expect(dashboard).toContain('hiringHasApprovedRequisition');
    expect(dashboard).not.toContain("detail:'Approved seats on this page'");
    expect(dashboard).not.toContain("detail:'Candidates on this page'");
    expect(dashboard).toContain(scope);
    expect(dashboard).toContain("? 'Candidate interview workspace' : undefined");
    for(const color of ['#183451','#173451','#475569']){
      expect(ratio(color,'#ffffff')).toBeGreaterThanOrEqual(4.5);
    }
  });
  it('keeps the real headcount composer readable on white, not gold',()=>{
    const scope='[data-testid="first-hr-headcount-command"]';
    const cssBlock=css.slice(css.indexOf('/* HR12: Headcount form sits on a WHITE operating surface.'));
    expect(cssBlock).toContain(scope+' label');
    expect(cssBlock).toContain(scope+' :is(input, select, textarea)');
    expect(cssBlock).toContain(scope+' :is(input, textarea)::placeholder');
    expect(cssBlock).toContain(scope+' ::selection');
    expect(cssBlock).toContain('-webkit-text-fill-color: #173451 !important;');
    expect(cssBlock).toContain('-webkit-text-fill-color: #102744 !important;');
    expect(cssBlock).toContain('-webkit-text-fill-color: #475569 !important;');
    expect(cssBlock).toContain('background: #173c70 !important;');
    for(const color of ['#173451','#102744','#475569']){
      expect(ratio(color,'#ffffff')).toBeGreaterThanOrEqual(4.5);
    }
  });
  it('removes amber action styling from headcount creation and independent checker steps',()=>{
    expect(headcount).not.toContain('border-amber-400');
    expect(headcount).not.toContain('bg-amber-50');
    expect(headcount).not.toContain('text-amber-950');
    expect(headcount).toContain('text-blue-900');
  });
  it('protects the verified Headcount context title and detail on a slate surface',()=>{
    const segment=css.slice(css.indexOf('/* HR13: the actual verified Headcount context card'));
    expect(segment).toContain('[data-testid="headcount-source-context"] h3');
    expect(segment).toContain('-webkit-text-fill-color: #102744 !important;');
    expect(segment).toContain('-webkit-text-fill-color: #405975 !important;');
    expect(segment).toContain('background: #f8fafc !important;');
    expect(headcount).toContain('data-testid="headcount-source-context"');
    for(const color of ['#102744','#405975']){
      expect(ratio(color,'#f8fafc')).toBeGreaterThanOrEqual(4.5);
    }
  });
  it('admits candidate creation only against independently verified approved requisitions',()=>{
    expect(dashboard).toContain("fetchTabData('jobOpenings', pageStates.jobOpenings, '')");
    expect(dashboard).toContain("row.status==='APPROVED'");
    expect(dashboard).toContain('htmlFor="wilsy-candidate-requisition"');
    expect(dashboard).toContain('<span>Hiring for <span aria-hidden="true">*</span></span>');
    expect(dashboard).toContain("hiringApprovedRoles.map(role=>");
    expect(dashboard).toContain("!isVerifiedReadState(datasetReadStates.jobOpenings)");
    expect(dashboard).toContain('datasetReadStates.jobOpenings.revalidating');
    expect(dashboard).toContain("source?.source !== 'EOS_HEADCOUNT_REQUISITIONS'");
  });
  it('shows source-backed interview rubrics only at INTERVIEW and keeps evidence verified',()=>{
    expect(dashboard).toContain("INTERVIEW:{label:'Interview',background:'#f3e8ff',ink:'#6b21a8',next:'Open interview'}");
    expect(dashboard).toContain("onRecordScorecard={()=>beginHiringCommand('candidateScorecard',candidate)}");
    expect(dashboard).toContain('data-testid="focused-interview-scheduler"');
    expect(dashboard).toContain("row.stage==='INTERVIEW'");
    expect(dashboard).not.toContain("{dossierOpen && item.stage === 'INTERVIEW' && hiringCandidatesVerified");
    expect(interviewOperations).toContain("record.status==='IN_PROGRESS'");
    expect(interviewOperations).toContain("record.booking?.panel_principal_ids?.includes(principalId)");
    expect(interviewOperations).toContain("typeof onRecordScorecard==='function'");
    expect(dashboard).not.toContain("item.stage==='INTERVIEW' && <button");
    expect(dashboard).toContain("beginHiringCommand('candidateScorecard',candidate)");
    expect(dashboard).toContain("kind === 'candidateScorecard'");
    expect(dashboard).toContain("hrService.recordHiringInterviewRoundScorecard(");
    expect(dashboard).toContain("hrService.getHiringInterviewRoundScorecard(");
    expect(dashboard).toContain("candidateEvidenceState.status !== 'VERIFIED'");
    expect(scoreInput).toContain("const label=code.replaceAll('_',' ')");
    expect(scoreInput).toContain("const title=criterion.title||criterion.label||label.charAt(0).toUpperCase()+label.slice(1)");
    expect(scoreInput).toContain("selectedPlan.criteria.map((criterion,index)=>{");
    expect(scoreInput).toContain("aria-label={title+' rating'}");
    expect(scoreInput).toContain('Scores alone never decide hiring;');
  });
  it('uses governed encrypted applicant intake without manufacturing identities or accepting manual record IDs',()=>{
    expect(dashboard).toContain('<ShieldCheck size={16} /> People · Hiring</span>');
    expect(dashboard).toContain("candidateCreate:'Add candidate'");
    expect(dashboard).toContain("candidateTransition:({SCREENING:'Start screening'");
    expect(dashboard).toContain("className=\"screeningOutcomes md:col-span-2\"");
    expect(dashboard).toContain("'wilsyScreeningDecision'");
    expect(dashboard).toContain("const actionLabel=item.status==='DRAFT'?'Submit for approval'");
    expect(dashboard).not.toContain('Run EOS command');
    expect(dashboard).toContain('htmlFor="wilsy-candidate-given"');
    expect(dashboard).toContain('value={hiringForm.legal_given_name||\'\'}');
    expect(dashboard).toContain('htmlFor="wilsy-candidate-family"');
    expect(dashboard).toContain('value={hiringForm.legal_family_name||\'\'}');
    expect(dashboard).toContain('htmlFor="wilsy-candidate-email"');
    expect(dashboard).toContain('type="email" required');
    expect(dashboard).toContain('<HrApplicantPhoneField country={hiringForm.contact_phone_country');
    expect(phoneControl).toContain('htmlFor="wilsy-candidate-phone"');
    expect(phoneControl).toContain('<strong id="wilsy-applicant-phone-title">Phone number</strong>');
    expect(phoneControl).toContain('<span>Optional</span>');
    // Regression for the observed EOS 422 body.timestamp extra_forbidden.
    // The interceptor must preserve exact strict hiring JSON and seal forensic
    // timestamps exclusively in transport headers; no Pydantic/IAM relaxation.
    expect(apiTransport).toContain('Hiring profile, candidate, assessment, interview and offer commands');
    expect(apiTransport).toContain(String.raw`|| (/^\/hr\/hiring(?:\/|$)/i.test(config.url)`);
    expect(apiTransport).toContain("['POST', 'PATCH', 'PUT'].includes((config.method || '').toUpperCase())");
    expect(apiTransport).toContain('!preservesCanonicalRequestBody');
    expect(apiTransport).toContain("config.headers['x-forensic-timestamp'] = timestamp;");
    expect(apiTransport).toContain('config.data.timestamp = timestamp;');
    expect(dashboard).toContain("detail?.field==='body.timestamp'");
    expect(dashboard).toContain('client transport-contract defect, not invalid applicant details');
    expect(dashboard).toContain('No candidate creation is verified');
    expect(dashboard).toContain('hrService.createHiringApplicantProfile(');
    expect(dashboard).toContain('{ ...profileFields, requisition_id: payload.requisition_id }');
    expect(dashboard).toContain('hrService.intakeHiringCandidate(');
    expect(dashboard).toContain('candidate_profile_reference: profileReceipt.profile_reference');
    expect(dashboard).toContain('aggregateId = acknowledgement?.candidate_id');
    expect(dashboard).not.toContain('Candidate record ID *');
    expect(dashboard).not.toContain('Protected profile reference *');
    expect(dashboard).not.toContain('candidate_profile_reference: String(form.candidate_profile_reference');
    expect(dashboard).toContain('<strong>Protected candidate record.</strong> EOS encrypts personal details.');
    expect(dashboard).toContain('employer’s recruitment privacy notice and lawful collection requirements');
    expect(dashboard).toContain('ACKNOWLEDGED_READBACK_UNAVAILABLE');
  });
});

/*
 * ARTIFACT: hrHiringContrast.test.js
 * VERSION: v1.34.0-SCORECARD-INDEPENDENT-DECISION-COPY
 * AUTHORITY BOUNDARY: Static UI/contrast test only; no candidate or offer mutation.
 * TENANT POSTURE: No live tenant access, no invented subscription/admission.
 * FAIL-CLOSED POSTURE: Missing source gate, unsafe claims or low contrast fail test.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * CHANGELOG: v1.34.0-SCORECARD-INDEPENDENT-DECISION-COPY asserts the live assessment copy preserves separate governed hiring decisions.\n * CHANGELOG: v1.33.0-ROUND-SCORECARD-CALLBACK-CONTRACT asserts the current indexed rubric callback signature.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
