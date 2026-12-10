/**
 * TITLE: WILSY HR Screening Report Accessibility Anti-Regression Contract
 * VERSION: v1.1.10-DIRECTOR-DECISION-CONTRAST
 * AUTHORITY: WILSY OS frontend release checks
 * EPITOME: Prevent white-on-light report heading, uppercase help, and manual candidate-name regression.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hrScreeningReportAccessibilityContract.test.js
 * COLLABORATION / OWNERSHIP: HrDashboard.jsx, protected-name EOS reader and shared design system.
 * CERTIFICATION / UPDATE DATE: 2026-12-10
 * CHANGELOG: v1.1.10-DIRECTOR-DECISION-CONTRAST requires explicit foreground and text-fill contrast for Director decision heading and position title on a light surface.
 * HISTORICAL CHANGELOG: v1.1.9-INTERVIEW-QUEUE-ACTION-CONTRACT guards primary interview action and semantic guidance outside the screening modal.
 * HISTORICAL CHANGELOG: v1.1.8-SCREENING-ACTION-SEMANTICS-CONTRACT requires attention foreground for outstanding reviewer action.
 * HISTORICAL CHANGELOG: v1.1.7-SCREENING-DECISION-GUIDANCE-CONTRACT guards actionable verified decision readiness and in-flight status.
 * HISTORICAL CHANGELOG: v1.1.6-SCREENING-VERIFIED-STATE-CONTRACT guards verified custody presentation after local file disposal and sentence-case PDF status while retaining separate stage authorization.
 * HISTORICAL CHANGELOG: v1.1.5-SCREENING-COMPACT-ACTIONS-CONTRACT guards compact desktop evidence actions, touch targets and visible focus without changing verification.
 * HISTORICAL CHANGELOG: v1.1.4-SCREENING-PDF-PREVIEW-CONTRACT guards local draft preview scope and independently displayed EOS custody/decision status without replacing verified PDF readback.
 * HISTORICAL CHANGELOG: v1.1.3-SCREENING-READINESS-CONTRACT verifies explicit report blockers, live counts and unchanged custody/identity thresholds.
 * HISTORICAL CHANGELOG: v1.1.2-SCREENING-INTRINSIC-LAYOUT-CONTRACT checks the current nonshrinking screening form, intrinsic role summary and radio dimensions independently of declaration order while retaining compact typography and source identity gates.
 * COMPLIANCE: AGENTS.md; WCAG 2.2 AA; POPIA section 19.
 * SECURITY / PRIVACY POSTURE: Source-only checks; no candidate information or live requests.
 * TENANT BOUNDARY: Candidate display names remain authorized EOS projections.
 * AUTHORITY BOUNDARY: Source contract neither grants IAM nor advances screening.
 * FINANCIAL AUTHORITY BOUNDARY: None.
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';

// Vitest transforms import.meta.url for source tests; use the declared client cwd.
const source = readFileSync(resolve(process.cwd(), 'src/components/hr/HrDashboard.jsx'), 'utf8');

describe('screening report UX and protected identity anti-regressions', () => {
  it('renders the unique report heading in legible navy despite legacy text-fill overrides', () => {
    expect(source.match(/Create screening report in WILSY/g)).toHaveLength(1);
    expect(source).toContain('strong.screeningReportTitle{color:#173451!important;-webkit-text-fill-color:#173451!important');
    expect(source).toMatch(/className="screeningReportTitle" style=\{\{[^}]*WebkitTextFillColor:'#173451'/);
  });

  it('does not inherit uppercase typography for identity guidance', () => {
    expect(source).toContain('[data-screening-identity-help]{font-size:12px!important;text-transform:none!important;letter-spacing:normal!important');
    expect(source).toMatch(/data-screening-identity-help style=\{\{[^}]*textTransform:'none'/);
    expect(source).toContain('Retry identity check');
  });

  it('enforces a compact screening header and source role/stage summary', () => {
    // The final override must win against earlier legacy modal typography.
    expect(source).toContain('.wilsyScreeningDecision>header h2{font-size:18px!important');
    expect(source).toContain('.wilsyScreeningDecision>header>div>span{font-size:11px!important');
    const rules = (selector) => {
      const blocks = [...source.matchAll(/([^{}]+)\{([^{}]+)\}/g)];
      return blocks.filter(([, key]) => key.trim() === selector).map(([, , body]) => body);
    };
    const context = rules('.wilsyScreeningDecision .screeningContext').at(-1);
    expect(context).toBeDefined();
    expect(context).toContain('padding:6px 10px!important');
    expect(context).toContain('min-height:34px!important');
    expect(context).toContain('flex-wrap:wrap!important');
    const stage = rules('.wilsyScreeningDecision .screeningContext span').at(-1);
    expect(stage).toContain('font-size:12px!important');
    expect(stage).toContain('background:#e4ecf7!important');
    expect(source).toContain('.wilsyScreeningDecision>form>*{flex:0 0 auto!important');
  });

  it('keeps the three colored outcomes compact without changing source decisions', () => {
    expect(source).toContain('.wilsyScreeningDecision .screeningChoices label{display:flex!important;flex-direction:row!important');
    expect(source).toContain('min-height:54px!important;padding:8px 10px!important');
    expect(source).toContain('.wilsyScreeningDecision .screeningChoices label[data-choice=DECLINED]{background:#fff0f1');
    expect(source).toContain('.wilsyScreeningDecision .screeningChoices label[data-choice=WITHDRAWN]{background:#fff6e5');
    expect(source).toContain('.wilsyScreeningDecision .screeningChoices label[data-choice=INTERVIEW]');
    expect(source).toContain('min-height:44px!important');
    expect(source).toContain("checked={hiringForm.target_stage===stage}");
  });

  it('renders reviewer custody guidance in ordinary sentence case', () => {
    expect(source).toContain('className="screeningCustodyGuidance"');
    expect(source).toContain('Reviewer-authored record only. EOS verifies document custody, authorization and the stage decision separately.');
    expect(source).toContain('.wilsyScreeningDecision .screeningCustodyGuidance{display:block!important;font-size:12px!important;line-height:1.4!important');
    expect(source).toContain('letter-spacing:normal!important;text-transform:none!important');
  });

  it('requires the authorized EOS candidate identity source rather than typed names', () => {
    expect(source).toContain('hrService.getHiringScreeningIdentity(');
    expect(source).toContain("screeningIdentity.status==='VERIFIED'");
    expect(source).toContain("identity.reviewer_principal_id!==principalId");
    expect(source).not.toContain('screening_candidate_name');
    expect(source).toContain("documentStatus:'Human decision pending', documentStatusTone:'attention'");
  });

  it('explains each disabled report preparation requirement without relaxing the original gate', () => {
    expect(source).toContain('disabled={screeningReportBlockers.length>0} aria-describedby="screening-report-readiness"');
    expect(source).toContain('id="screening-report-readiness" role="status" aria-live="polite"');
    expect(source).toContain("screeningNotesLength<60 && ('Decision notes: '");
    expect(source).toContain("screeningOutstandingLength<10 && ('Outstanding checks: '");
    expect(source).toContain("!hiringForm.screening_source && 'Select material reviewed.'");
    expect(source).toContain("screeningIdentity.status!=='VERIFIED' && 'Candidate and reviewer identity must be verified by EOS.'");
    expect(source).toContain("!hiringForm.screening_role_fit && 'Select the role-fit assessment.'");
    expect(source).toContain("candidateEvidenceState.status==='VERIFIED' && 'Assessment already verified.");
    expect(source).toContain('outstanding.length<10 || notes.length<60');
  });

  it('exposes local preview separately from verified EOS readback and preserves mixed status', () => {
    const preview = source.slice(source.indexOf('const previewGeneratedScreeningAssessment ='), source.indexOf('const viewVerifiedScreeningAssessment ='));
    expect(preview).toContain('tenantScopeKeyRef.current!==scope');
    expect(preview).toContain('selection.scopeKey!==scope');
    expect(preview).toContain('selection.candidateId!==hiringCommand.item?.candidate_id');
    expect(preview).toContain("selection.status!=='SELECTED'");
    expect(preview).toContain("selection.file?.type!=='application/pdf'");
    expect(preview).toContain('createObjectURL(selection.file)');
    expect(preview).not.toContain('hrService.');
    expect(source).toContain('Preview PDF</button>');
    expect(source).toContain('View assessment</button>');
    expect(source).toContain('data-tone="success">Assessment generated');
    expect(source).toContain('data-tone="attention">EOS evidence verification required');
    expect(source).toContain("candidateEvidenceState.status==='VERIFIED'?'Ready for screening decision':'Screening decision pending'");
    expect(source).toContain("hiringCommandState.status==='PENDING'?'Recording screening decision…'");
    expect(source).toContain('<span data-tone="attention">Review the assessment and confirm progression to interview.</span>');
    expect(source).not.toContain('<span data-tone="neutral">Review the assessment and confirm progression to interview.</span>');
    expect(source).toContain('data-tone="progress">EOS evidence verification in progress');
    expect(source).toContain('data-tone="danger">EOS evidence verification not confirmed');
    expect(source).not.toContain('Next: select Upload and verify evidence. The candidate remains in Screening');
  });

  it('normalizes evidence action dimensions and retains touch and keyboard access', () => {
    const compact=source.slice(source.indexOf('/* WILSY compact evidence action contract:'),source.indexOf('.wilsyScreeningDecision .screeningCustodyGuidance{'));
    expect(compact).toContain('min-height:32px!important');
    expect(compact).toContain('font-size:13px!important');
    expect(compact).toContain('border-radius:6px!important');
    expect(compact).toContain('min-width:0!important');
    expect(compact).toContain('button:focus-visible{outline:2px solid');
    expect(compact).toContain('@media(pointer:coarse)');
    expect(compact).toContain('min-height:44px!important');
    expect(compact).toContain('button:disabled{opacity:1!important');
  });

  it('renders verified custody even after the selected file has been released', () => {
    const evidence=source.slice(source.indexOf('<div className="screeningEvidence md:col-span-2"'),source.indexOf("{hiringCommand.kind==='candidateScorecard' && <>"));
    expect(evidence).toContain("{candidateEvidenceState.status==='VERIFIED'\n                      ? <div");
    expect(evidence).toContain('SHA3-512 integrity matched');
    expect(evidence).toContain("candidateEvidenceState.status!=='VERIFIED' && !(hiringForm.screening_report_reason");
    expect(source).toContain("status: 'VERIFIED', file: null, verifiedFilename:");
    expect(source).toContain('verifiedByteLength: readback.contentLength');
    expect(evidence).toContain('View assessment</button>');
    expect(evidence).toContain('Screening decision pending');
  });

  it('keeps interview queue guidance actionable and primary styling independent of modal state', () => {
    expect(source).toContain("className={item.stage==='INTERVIEW'?'wilsyInterviewQueuePrimary':undefined}");
    expect(source).toContain('className="wilsyInterviewQueueGuidance"');
    expect(source).toContain('Schedule and conduct the interview before recording an assessment.');
    expect(source).not.toContain('Book and start a real interview before scoring or recording an outcome');
    const styles=source.slice(source.indexOf('.wilsyInterviewQueuePrimary:not(:disabled){'),source.indexOf("{showHiringCommand && hiringCommand.kind==='candidateTransition' && <style>"));
    expect(styles).toContain('.wilsyInterviewQueuePrimary:not(:disabled){background:#173c70!important');
    expect(styles).toContain('.wilsyInterviewQueueGuidance{color:var(--wilsy-status-attention-text,#92400e)!important');
  });

  it('protects both Director decision labels against inherited text-fill', () => {
    const queue=source.slice(source.indexOf('<section className="wilsyDirectorDecisionQueue"'),source.indexOf("{hiringView==='interviews' && hiringRequisitionsVerified &&"));
    expect(queue).toContain('background:"#fff"');
    expect(queue).toMatch(/<h3 className="wilsyDirectorDecisionLabel"[^>]*WebkitTextFillColor:'#173451'[^>]*>Interview approval decisions/);
    expect(queue).toMatch(/<strong className="wilsyDirectorDecisionLabel"[^>]*WebkitTextFillColor:'#173451'[^>]*>\{plan.position_title\}/);
    expect(source).toContain('.wilsyDirectorDecisionQueue .wilsyDirectorDecisionLabel{color:#173451!important;-webkit-text-fill-color:#173451!important');
  });

  it('retains source-verified evidence and separate authorization', () => {
    expect(source).toContain('View assessment</button>');
    expect(source).toContain("candidateEvidenceState.status==='VERIFIED'");
    expect(source).toContain('verifyCandidateEvidence(');
  });
});

// ARTIFACT: client/src/__tests__/components/hrScreeningReportAccessibilityContract.test.js
// VERSION: v1.1.10-DIRECTOR-DECISION-CONTRAST
// AUTHORITY BOUNDARY: Static UX contract only; browser contrast acceptance is separate.
// TENANT POSTURE: No synthetic or real PII projected.
// FAIL-CLOSED POSTURE: Heading and identity regressions fail the build gate.
// FINANCIAL EXECUTION AUTHORITY: None.
// END OF WILSY OS SOVEREIGN ARTIFACT
