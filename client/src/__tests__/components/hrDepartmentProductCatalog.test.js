/**
 * TITLE: WILSY OS HR05 Product-Aligned Enterprise Department Reference Certificate
 * VERSION: v1.2.0-HR05-COLLISION-AND-SECTOR-REFERENCE-CERT
 * AUTHORITY: WILSY OS Core Governance
 * EPITOME: Certify department search across enterprise, sectors and exact
 *          eight Python EOS product IDs without entitlement or grant inference.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hrDepartmentProductCatalog.test.js
 * COLLABORATION / OWNERSHIP: HR Department Catalog and EOS product_catalogue.py.
 * CERTIFICATION / UPDATE DATE: 2026-11-29
 * CHANGELOG: v1.2.0-HR05-COLLISION-AND-SECTOR-REFERENCE-CERT verifies 38 optional business models, source-label search and collision-aware draft identifier suggestions, while leaving EOS in charge of uniqueness.
 * CHANGELOG: v1.1.0-HR05-PRODUCT-DEPARTMENT-AND-ROLE-PARITY additionally checks that product role references and department reference functions cover exactly the same eight canonical EOS product IDs without inferring purchases or permissions.
 * CHANGELOG: v1.0.0-HR05-SUBSCRIPTION-CATALOG-SOURCE-PARITY certifies
 *            read-only cross-product coverage, executive-first discovery,
 *            mixed-sector search and existing tenant department suppression.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2.
 * SECURITY / PRIVACY POSTURE: Static references, synthetic records, no credentials.
 * TENANT BOUNDARY: Existing departmental names are supplied only by the
 *                  authenticated caller's current, verified tenant registry.
 * AUTHORITY BOUNDARY: Metadata never proves purchase, entitlement, IAM,
 *                     staffing approval, employment or company directorship.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import {describe,it,expect} from 'vitest';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {
  ORGANIZATION_BUSINESS_MODELS, ORGANIZATION_ENTERPRISE_FUNCTIONS,
  WILSY_ORGANIZATION_PRODUCT_REFERENCE, getDepartmentReferenceMatches,
  ORGANIZATION_CATALOG_VERSION,suggestDepartmentDraftCode,
} from '../../components/hr/organizationDepartmentCatalog.js';
import {
  WILSY_PRODUCT_POSITION_REFERENCES,getProductPositionReferenceTitles,
} from '../../components/hr/organizationPositionCatalog.js';

const names=items=>items.map(item=>item.name);
const productSource=readFileSync(resolve(process.cwd(),'../tools/eos/saas/entitlement/product_catalogue.py'),'utf8');

describe('HR05 subscription-aligned department references',()=>{
  it('maps every and only the actual canonical EOS tenant-selectable product ID',()=>{
    const declared=productSource.split('class TenantProductId(str, Enum):')[1]
      ?.split('_CANONICAL_INPUTS:')[0] || '';
    const pythonIds=[...declared.matchAll(/^\s+([A-Z_]+) = "([A-Z_]+)"$/gm)]
      .map(match=>match[2]).sort();
    const clientIds=WILSY_ORGANIZATION_PRODUCT_REFERENCE.map(item=>item.id).sort();
    expect(pythonIds).toEqual([
      'BILLING','CRM','HR','INTELLIGENCE','LEGAL_OPERATIONS','OPERATIONS','POS','PROJECTS',
    ]);
    expect(clientIds).toEqual(pythonIds);
    expect(WILSY_PRODUCT_POSITION_REFERENCES.map(item=>item.id).sort()).toEqual(pythonIds);
    for (const product of WILSY_ORGANIZATION_PRODUCT_REFERENCE) {
      expect(product.departments.length).toBeGreaterThanOrEqual(8);
      expect(new Set(product.departments).size).toBe(product.departments.length);
    }
    expect(WILSY_ORGANIZATION_PRODUCT_REFERENCE.some(item=>item.id==='WILSY_AI')).toBe(false);
  });
  it('matches product roles such as legal director, clinical-adjacent HR and project manager without entitlement',()=>{
    expect(getProductPositionReferenceTitles('LEGAL_OPERATIONS')).toContain('Legal Operations Director');
    expect(getProductPositionReferenceTitles('PROJECTS')).toContain('Project Manager');
    expect(getProductPositionReferenceTitles('HR')).toContain('HR Director');
    expect(getProductPositionReferenceTitles('UNKNOWN_PRODUCT')).toEqual([]);
    expect(getProductPositionReferenceTitles('ALL').length).toBeGreaterThan(60);
  });
  it('makes the Office of CEO, Board and Enterprise Architecture available without a purchased-product assertion',()=>{
    const matches=getDepartmentReferenceMatches({modelId:'executive',productId:'NONE',query:'office'});
    expect(names(matches)).toContain('Office of the Chief Executive Officer');
    expect(names(matches)).toContain('Office of the Board');
    expect(ORGANIZATION_ENTERPRISE_FUNCTIONS).toContain('Enterprise Architecture');
    expect(matches.every(item=>item.reference_version===ORGANIZATION_CATALOG_VERSION)).toBe(true);
    expect(matches.every(item=>!('entitlement' in item))).toBe(true);
  });
  it('finds sector-specific functions for law, health, agriculture and automotive without forcing general business',()=>{
    const scenarios=[
      ['legal','Conveyancing'],['medical','Nursing'],['agriculture','Crop Production'],
      ['auto_parts','Parts Inventory'],['mechanical','Vehicle Diagnostics'],
      ['dental','Dental Hygiene'],['technology','Software Engineering'],
      ['import_export','Customs & Trade Compliance'],
    ];
    for(const [modelId,department] of scenarios){
      expect(names(getDepartmentReferenceMatches({
        modelId,productId:'NONE',query:department,
      }))).toContain(department);
    }
    expect(ORGANIZATION_BUSINESS_MODELS.length).toBeGreaterThanOrEqual(38);
  });
  it('allows cross-sector discovery, and isolates specific product filters',()=>{
    const all=getDepartmentReferenceMatches({modelId:'all',productId:'ALL',query:'risk',limit:250});
    expect(names(all)).toContain('Enterprise Risk Management');
    expect(names(all)).toContain('Risk Management');
    const legal=getDepartmentReferenceMatches({
      modelId:'all',productId:'LEGAL_OPERATIONS',query:'evidence',
    });
    expect(names(legal)).toEqual(['Legal Evidence Management']);
    expect(names(getDepartmentReferenceMatches({
      modelId:'all',productId:'POS',query:'Litigation',
    }))).toEqual([]);
    expect(getDepartmentReferenceMatches({
      modelId:'all',productId:'NOT_CANONICAL',query:'',
    })).toEqual([]);
  });
  it('does not re-offer any existing tenant department regardless of draft/approved status',()=>{
    const existing=[
      {kind:'DEPARTMENT',name:'Executive Leadership',status:'APPROVED'},
      {kind:'DEPARTMENT',name:'Office of the Board',status:'SUBMITTED'},
      {kind:'POSITION',name:'Legal Practice',status:'APPROVED'},
    ];
    const matches=getDepartmentReferenceMatches({
      modelId:'executive',productId:'NONE',query:'',limit:250,
    },existing);
    expect(names(matches)).not.toContain('Executive Leadership');
    expect(names(matches)).not.toContain('Office of the Board');
    expect(names(matches)).toContain('Office of the Chief Executive Officer');
    expect(names(getDepartmentReferenceMatches({
      modelId:'all',productId:'LEGAL_OPERATIONS',query:'legal practice',
    },existing))).toContain('Legal Practice');
  });
  it('covers extended mining, healthcare, pharma and public safety operating models',()=>{
    for (const [modelId,name] of [
      ['mining','Mineral Processing'],
      ['life_sciences','Clinical Trials'],
      ['hospital','Emergency Services'],
      ['public_safety','Emergency Response'],
      ['telecom','Network Operations Centre'],
      ['maritime','Port Operations'],
      ['aviation','Flight Operations'],
    ]) {
      expect(names(getDepartmentReferenceMatches({modelId,productId:'NONE',query:name})))
        .toContain(name);
    }
    // Searching for the source industry label also returns its contained functions.
    expect(names(getDepartmentReferenceMatches({modelId:'all',productId:'NONE',query:'mining'})))
      .toContain('Mineral Processing');
  });
  it('proposes nonreserved department codes with deterministic verified-register collision checks',()=>{
    expect(suggestDepartmentDraftCode('Office of the Chief Executive Officer',[]))
      .toBe('DEP-OFFICE-OF-THE-CHIEF-EXECUTIVE-OFFICER');
    const tenant=[{record_id:'DEP-OFFICE-OF-THE-CHIEF-EXECUTIVE-OFFICER'}];
    expect(suggestDepartmentDraftCode('Office of the Chief Executive Officer',tenant))
      .toBe('DEP-OFFICE-OF-THE-CHIEF-EXECUTIVE-OFFICER-2');
    expect(suggestDepartmentDraftCode('Office of the Chief Executive Officer',[]))
      .toBe('DEP-OFFICE-OF-THE-CHIEF-EXECUTIVE-OFFICER');
    expect(suggestDepartmentDraftCode('%%%',[])).toBe('');
    const long=suggestDepartmentDraftCode('Long corporate department '.repeat(12),[]);
    expect(long.length).toBeLessThanOrEqual(120);
    expect(long).toMatch(/^[A-Za-z0-9][A-Za-z0-9_.:-]{0,119}$/);
  });
  it('caps unfiltered lists and never manufactures an HR status, employee or entitlement',()=>{
    const matches=getDepartmentReferenceMatches({
      modelId:'all',productId:'ALL',query:'',limit:15000,
    });
    expect(matches.length).toBeLessThanOrEqual(250);
    expect(matches.length).toBeGreaterThan(70);
    expect(matches.every(item=>
      Object.keys(item).sort().join(',')==='name,reference_version,sources')).toBe(true);
  });
});

/*
 * ARTIFACT: hrDepartmentProductCatalog.test.js
 * VERSION: v1.2.0-HR05-COLLISION-AND-SECTOR-REFERENCE-CERT
 * AUTHORITY BOUNDARY: Tests are reference-only; EOS governs source mutations.
 * TENANT POSTURE: No real or cross-tenant records.
 * FAIL-CLOSED POSTURE: Unknown product ID returns no suggestions.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
