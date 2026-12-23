/**
 * TITLE: WILSY OS HR04 Position Catalog and Draft-ID Regression Certificate
 * VERSION: v1.0.3-OPTIONAL-POSITION-REFERENCE-CERT
 * AUTHORITY: Wilsy OS Core Governance
 * EPITOME: Certify deterministic title selection, alias search, custom-title
 *          preservation and duplicate-safe draft code suggestions.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hrPositionCatalog.test.js
 * COLLABORATION / OWNERSHIP: organizationPositionCatalog.js, HrDashboard.jsx
 *                            and source-owned Python EOS organization admission.
 * CERTIFICATION / UPDATE DATE: 2026-11-29
 * CHANGELOG: v1.0.3-OPTIONAL-POSITION-REFERENCE-CERT certifies current optional position-reference guidance and separate corporate-office, employment and IAM authorities.
 * CHANGELOG: v1.0.2-EXACT-TITLE-ONE-STEP-CERT certifies unique exact-match auto-selection without overriding user-authored names or codes and preserves ambiguous search choices.
 * CHANGELOG: v1.0.1-SENIOR-ARCHITECT-SEARCH-CERT confirms Senior Architect appears as a reference and unmatched custom searches can populate a draft without EOS authorization claims.
 * CHANGELOG: v1.0.0-HR04-POSITION-SEARCH-AND-AUTHORITY-CERT establishes bounded
 *            multi-sector selection, Founder office differentiation, draft ID
 *            collision checks and no-implicit-command presentation rules.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2.
 * SECURITY / PRIVACY POSTURE: Synthetic reference titles; no actual identity or secrets.
 * TENANT BOUNDARY: Different caller-supplied EOS registries must never share collisions.
 * AUTHORITY BOUNDARY: Catalog suggestions never create or approve a position, assign
 *                     a Founder to employment, or create tenant-owner IAM grants.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import {describe,it,expect} from 'vitest';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {
  getPositionReferenceSuggestions, getExactPositionReferenceMatch, suggestPositionDraftCode, POSITION_REFERENCE_VERSION,
} from '../../components/hr/organizationPositionCatalog.js';

const source=readFileSync(resolve(process.cwd(),'src/components/hr/HrDashboard.jsx'),'utf8');

describe('HR04 governed position title selection',()=>{
  it('matches a founder corporate office, a CFO and a systems architect without presenting them as entitlements',()=>{
    const founder=getPositionReferenceSuggestions('founder',[],20);
    expect(founder).toContainEqual({
      title:'Founder & Chief Executive Officer',classification:'CORPORATE_OFFICE_REFERENCE',
      reference_version:POSITION_REFERENCE_VERSION,
    });
    expect(getPositionReferenceSuggestions('cfo',[],20).some(item=>
      item.title==='Chief Financial Officer')).toBe(true);
    expect(getPositionReferenceSuggestions('system architect',[],20).some(item=>
      item.title==='Systems Architect')).toBe(true);
    expect(getPositionReferenceSuggestions('mechanic',['Senior Mechanic'],20).some(item=>
      item.title==='Senior Mechanic')).toBe(true);
  });
  it('offers Senior Architect as a neutral reference, not a corporate appointment',()=>{
    expect(getPositionReferenceSuggestions('Senior Architect',[],20)).toContainEqual({
      title:'Senior Architect',classification:'OCCUPATIONAL_TITLE_REFERENCE',
      reference_version:POSITION_REFERENCE_VERSION,
    });
    expect(suggestPositionDraftCode('Senior Architect',[])).toBe('POS-SENIOR-ARCHITECT');
    expect(source).toContain('Use “{positionCatalogSearch.trim()}” as draft title');
    expect(source).toContain('setOrganizationForm(previous=>({');
    expect(source).toContain('record_id:suggestPositionDraftCode(title,workforceStructure.items)');
    expect(source).not.toContain('No reference title matches. Enter a custom position title below; EOS will still verify your draft.');
  });
  it('automatically resolves only a unique exact title without mistaking partial searches for approvals',()=>{
    expect(getExactPositionReferenceMatch('senior architect')?.title).toBe('Senior Architect');
    expect(getExactPositionReferenceMatch('  Senior Architect  ')?.classification)
      .toBe('OCCUPATIONAL_TITLE_REFERENCE');
    expect(getExactPositionReferenceMatch('Senior Arch')).toBeNull();
    expect(getExactPositionReferenceMatch('Architect')).toBeNull();
    expect(getExactPositionReferenceMatch('not a catalog title')).toBeNull();
    expect(getExactPositionReferenceMatch('Senior Architect', ['Senior Architect'])?.title)
      .toBe('Senior Architect');
    expect(source).toContain('getExactPositionReferenceMatch(query,[');
    expect(source).toContain("setPositionCatalogSelection(exact?.title||'')");
    expect(source).toContain("!organizationDraftUsageRef.current?.modifiedFields.has('name')");
    expect(source).toContain('const autoCode=!previous.record_id || previous.record_id===priorCode');
    expect(source).toContain('Exact title matched and selected.');
    expect(source).toContain("if(!exact)return");
  });
  it('keeps custom job titles available and bounds unfiltered result size',()=>{
    const custom='Specialist for tenant-specific agricultural irrigation';
    expect(getPositionReferenceSuggestions('irrigation',[custom],40)[0].title).toBe(custom);
    expect(getPositionReferenceSuggestions('',Array.from({length:400},(_,i)=>'Title '+i),400).length).toBeLessThanOrEqual(40);
    expect(getPositionReferenceSuggestions('nothing-matches',[],20)).toEqual([]);
  });
  it('generates a suggestive code without claiming uniqueness reservation',()=>{
    expect(suggestPositionDraftCode('Chief Executive Officer',[])).toBe('POS-CHIEF-EXECUTIVE-OFFICER');
    const a=[{record_id:'POS-CHIEF-EXECUTIVE-OFFICER'}];
    expect(suggestPositionDraftCode('Chief Executive Officer',a)).toBe('POS-CHIEF-EXECUTIVE-OFFICER-2');
    expect(suggestPositionDraftCode('Chief Executive Officer',[
      ...a,{record_id:'POS-CHIEF-EXECUTIVE-OFFICER-2'},
    ])).toBe('POS-CHIEF-EXECUTIVE-OFFICER-3');
    expect(suggestPositionDraftCode('Chief Executive Officer',[])).toBe('POS-CHIEF-EXECUTIVE-OFFICER');
  });
  it('keeps draft code within EOS schema and refuses blank/non-alphanumeric names',()=>{
    expect(suggestPositionDraftCode('')).toBe('');
    expect(suggestPositionDraftCode('%%%')).toBe('');
    const value=suggestPositionDraftCode('A very long enterprise architectural position '.repeat(8),[]);
    expect(value.length).toBeLessThanOrEqual(120);
    expect(value).toMatch(/^[A-Za-z0-9][A-Za-z0-9_.:-]{0,119}$/);
  });
  it('wires catalog selection into the existing single EOS create/readback lifecycle',()=>{
    expect(source).toContain('aria-label="Search a position title reference"');
    expect(source).toContain('aria-label="Select a position title reference"');
    expect(source).toContain('suggestPositionDraftCode(title,workforceStructure.items)');
    expect(source).toContain("setOrganizationForm(previous=>({");
    expect(source).toContain("const path = '/hr/workforce/structure/' + kind");
    expect(source).toContain("const snapshot = await api.get('/hr/workforce/structure'");
    expect(source).toContain("item.current_principal_is_maker");
    expect(source).toContain("Founder/shareholder status, corporate offices, employment assignments and WILSY OS IAM capacities are separate records and authorities.");
    expect(source).toContain("corporate offices, employment assignments and WILSY OS IAM capacities are separate");
    expect(source).not.toContain("api.post('/hr/position-catalog/create'");
  });
});

/*
 * ARTIFACT: hrPositionCatalog.test.js
 * VERSION: v1.0.3-OPTIONAL-POSITION-REFERENCE-CERT
 * AUTHORITY BOUNDARY: Tests do not issue grants, create staff or prove external classifications.
 * TENANT POSTURE: Collision inputs are synthetic and scope-separated.
 * FAIL-CLOSED POSTURE: EOS retains real identifier uniqueness and maker/checker authority.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
