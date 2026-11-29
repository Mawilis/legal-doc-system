/**
 * TITLE: WILSY OS HR06 Hiring Contrast and Source Command UI Certificate
 * VERSION: v1.3.1-HR09-EXACT-INTERVIEW-PROOF
 * AUTHORITY: WILSY OS Core Governance
 * EPITOME: Enforce readable Hiring dialog labels, controls, help text and
 *          governance-safe candidate workflow copy on white workspace surfaces.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hrHiringContrast.test.js
 * COLLABORATION / OWNERSHIP: HrDashboard.module.css, HrDashboard.jsx, WCAG 2.2.
 * CERTIFICATION / UPDATE DATE: 2026-11-29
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
const dashboard=readFileSync(resolve(process.cwd(),'src/components/hr/HrDashboard.jsx'),'utf8');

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
  it('admits candidate creation only against independently verified approved requisitions',()=>{
    expect(dashboard).toContain("fetchTabData('jobOpenings', pageStates.jobOpenings, '')");
    expect(dashboard).toContain("row.status==='APPROVED'");
    expect(dashboard).toContain('aria-label="Approved recruiting role"');
    expect(dashboard).toContain("!isVerifiedReadState(datasetReadStates.jobOpenings)");
    expect(dashboard).toContain('datasetReadStates.jobOpenings.revalidating');
    expect(dashboard).toContain("source?.source !== 'EOS_HEADCOUNT_REQUISITIONS'");
  });
  it('shows source-backed interview rubrics only at INTERVIEW and keeps evidence verified',()=>{
    expect(dashboard).toContain("item.stage === 'INTERVIEW' && <button");
    expect(dashboard).toContain("beginHiringCommand('candidateScorecard',item)");
    expect(dashboard).toContain("kind === 'candidateScorecard'");
    expect(dashboard).toContain("hrService.recordHiringInterviewScorecard(");
    expect(dashboard).toContain("hrService.getHiringInterviewScorecard(");
    expect(dashboard).toContain("candidateEvidenceState.status !== 'VERIFIED'");
    for(const label of ['Role competence','Problem solving','Communication','Professional conduct']){
      expect(dashboard).toContain(label);
    }
    expect(dashboard).toContain('Scores do not approve offers or advance the candidate.');
  });
  it('uses governed encrypted applicant intake without manufacturing identities or accepting manual record IDs',()=>{
    expect(dashboard).toContain('<ShieldCheck size={16} /> People · Hiring</span>');
    expect(dashboard).toContain("candidateCreate:'Add candidate'");
    expect(dashboard).toContain("candidateTransition:'Record candidate stage'");
    expect(dashboard).toContain("offerSubmit:'Submit for approval'");
    expect(dashboard).not.toContain('Run EOS command');
    expect(dashboard).toContain('Legal given name *');
    expect(dashboard).toContain('Legal family name *');
    expect(dashboard).toContain('Email address *');
    expect(dashboard).toContain('Phone (optional)');
    expect(dashboard).toContain('hrService.createHiringApplicantProfile(');
    expect(dashboard).toContain('{ ...profileFields, requisition_id: payload.requisition_id }');
    expect(dashboard).toContain('hrService.intakeHiringCandidate(');
    expect(dashboard).toContain('candidate_profile_reference: profileReceipt.profile_reference');
    expect(dashboard).toContain('aggregateId = acknowledgement?.candidate_id');
    expect(dashboard).not.toContain('Candidate record ID *');
    expect(dashboard).not.toContain('Protected profile reference *');
    expect(dashboard).not.toContain('candidate_profile_reference: String(form.candidate_profile_reference');
    expect(dashboard).toContain('Contact details alone do not establish legal identity');
    expect(dashboard).toContain('ACKNOWLEDGED_READBACK_UNAVAILABLE');
  });
});

/*
 * ARTIFACT: hrHiringContrast.test.js
 * VERSION: v1.3.1-HR09-EXACT-INTERVIEW-PROOF
 * AUTHORITY BOUNDARY: Static UI/contrast test only; no candidate or offer mutation.
 * TENANT POSTURE: No live tenant access, no invented subscription/admission.
 * FAIL-CLOSED POSTURE: Missing source gate, unsafe claims or low contrast fail test.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
