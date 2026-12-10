/**
 * TITLE: WILSY OS Cross-Industry Interview Library Forensic Certification
 * VERSION: v1.0.0-HR20-LIBRARY-COVERAGE-TEST
 * AUTHORITY: WILSY OS Core Governance
 * EPITOME: Certify occupational breadth, recommendation precedence, safe fallback,
 *   detached question and anchor drafts and canonical EOS assessment shape.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hrInterviewTemplateLibrary.test.js
 * COLLABORATION / OWNERSHIP: interviewTemplateLibrary.js; HR assessment task.
 * CERTIFICATION / UPDATE DATE: 2026-12-01
 * CHANGELOG: v1.0.0-HR20-LIBRARY-COVERAGE-TEST covers 26 occupational-family draft starters and unknown-title fallback.
 * COMPLIANCE: AGENTS.md; POPIA Section 19; WCAG 2.2 AA; occupational-family design references.
 * SECURITY / PRIVACY POSTURE: Synthetic role titles only; no applicant PII.
 * TENANT BOUNDARY: Read-only local catalogue never accesses a tenant.
 * AUTHORITY BOUNDARY: No template grants reviewer approval or identity permissions.
 * FINANCIAL AUTHORITY BOUNDARY: No financial execution.
 */
import {describe,it,expect} from 'vitest';
import {listInterviewTemplates,recommendInterviewTemplate,createInterviewTemplateDraft}
  from '../../components/hr/interviewTemplateLibrary.js';

const occupationalCases=[
  ['CEO','executive'],
  ['Finance Manager','finance'],
  ['Software Engineer','technology'],
  ['Senior Architect','architect'],
  ['Civil Engineer','engineering'],
  ['Laboratory Scientist','science'],
  ['Social Worker','community'],
  ['Commercial Lawyer','legal'],
  ['School Teacher','education'],
  ['Graphic Designer','media'],
  ['Registered Nurse','health-clinical'],
  ['Nursing Assistant','health-support'],
  ['Security Guard','security'],
  ['Catering Chef','hospitality-food'],
  ['Housekeeper','facilities'],
  ['Personal Trainer','personal'],
  ['Sales Representative','sales'],
  ['Office Administrator','administration'],
  ['Farm Supervisor','agriculture'],
  ['Construction Electrician','construction'],
  ['Maintenance Technician','maintenance'],
  ['Factory Production Operator','manufacturing'],
  ['Warehouse Dispatcher','logistics'],
  ['Military Soldier','military'],
  ['HR Director','human-resources'],
  ['Recruitment Specialist','talent-acquisition'],
  ['Unfamiliar newly invented position','general'],
];

describe('HR20 cross-sector interview catalogue governance',()=>{
  it('covers 26 distinct local family profiles, each with four canonical weighted competencies',()=>{
    const all=listInterviewTemplates();
    expect(all).toHaveLength(27);
    expect(new Set(all.map(row=>row.id)).size).toBe(all.length);
    for(const item of all){
      const draft=createInterviewTemplateDraft(item.id);
      expect(draft?.id).toBe(item.id);
      expect(draft?.criteria.map(row=>row.code)).toEqual([
        'role_competence','problem_solving','communication','professional_conduct',
      ]);
      expect(draft?.criteria.reduce((sum,row)=>sum+row.weight_basis_points,0)).toBe(10000);
      for(const criterion of draft.criteria){
        expect(criterion.question.length).toBeGreaterThanOrEqual(20);
        for(const score of ['1','3','5']){
          expect(criterion.anchors[score].length).toBeGreaterThanOrEqual(12);
        }
      }
    }
  });
  it.each(occupationalCases)('selects the proper family for %s without role-level authorization', (title,id)=>{
    expect(recommendInterviewTemplate(title)).toBe(id);
  });
  it('selects a neutral editable starter for unmatched, empty and invalid role titles',()=>{
    for(const title of ['',null,undefined,'Novel Specialist']){
      expect(recommendInterviewTemplate(title)).toBe('general');
    }
    expect(createInterviewTemplateDraft('not-a-real-id')).toBeNull();
  });
  it('protects canonical templates from accidental mutation across independently prepared drafts',()=>{
    const original=createInterviewTemplateDraft('finance');
    const next=createInterviewTemplateDraft('finance');
    original.criteria[0].question='Edited for one approved requisition only';
    original.criteria[1].anchors['3']='Changed for local job requirements only';
    original.criteria[2].weight_basis_points=4000;
    expect(next.criteria[0].question).not.toBe(original.criteria[0].question);
    expect(next.criteria[1].anchors['3']).not.toBe(original.criteria[1].anchors['3']);
    expect(next.criteria[2].weight_basis_points).toBe(2500);
  });
});

/* ARTIFACT: client/src/__tests__/components/hrInterviewTemplateLibrary.test.js
 * VERSION: v1.0.0-HR20-LIBRARY-COVERAGE-TEST
 * AUTHORITY BOUNDARY: No template provides employment decision authority.
 * TENANT POSTURE: No tenant reads or writes.
 * FAIL-CLOSED POSTURE: Unknown IDs do not produce a draft, unknown roles receive explicit generic starter.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
