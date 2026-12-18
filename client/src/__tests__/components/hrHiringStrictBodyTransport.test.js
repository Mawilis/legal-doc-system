/**
 * TITLE: WILSY OS Governed Hiring Canonical Transport Certification
 * VERSION: v1.1.0-ENGINEERING-RECOVERY-TRANSPORT-CERT
 * CHANGELOG: v1.1.0-ENGINEERING-RECOVERY-TRANSPORT-CERT checks both empty recovery proposal and strict approval bodies through actual interceptor.
 * AUTHORITY: WILSY OS Core Governance
 * EPITOME: Assert actual shared Axios interceptor preserves applicant profile
 *   and interview command JSON while retaining forensic signed-header metadata.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hrHiringStrictBodyTransport.test.js
 * COLLABORATION / OWNERSHIP: services/api.js; hrService protected applicant intake.
 * CERTIFICATION / UPDATE DATE: 2026-12-01
 * CHANGELOG: v1.0.0-HR20-PROFILE-TIMESTAMP-422-REGRESSION reproduces no forbidden timestamp in strict hiring command bodies.
 * COMPLIANCE: AGENTS.md; POPIA section 19; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: Synthetic data only; adapter intercepts locally, no network.
 * TENANT BOUNDARY: No actual tenant/identity created; EOS remains authority.
 * AUTHORITY BOUNDARY: Does not fake EOS permission, identity or admission.
 * FINANCIAL AUTHORITY BOUNDARY: No financial execution.
 */
import {afterEach,beforeEach,describe,it,expect} from 'vitest';
import api,{setActiveTenantTransportId} from '../../services/api.js';

// The engineering recovery route is tenant-scoped. Supply only a synthetic
// transport selector so the real interceptor can be exercised; this is not
// an EOS membership, bearer, permission, or admission grant.
beforeEach(()=>setActiveTenantTransportId('11111111-1111-4111-8111-111111111111'));
afterEach(()=>setActiveTenantTransportId(null));

const capture=async(method,url,fields)=>{
  let captured;
  await api.request({
    method,url,data:{...fields},
    adapter: async config=>{
      captured=config;
      return {data:{},status:200,statusText:'OK',headers:{},config};
    },
  });
  return captured;
};

describe('HR20 strict EOS hiring bodies at the real Axios interceptor',()=>{
  it.each([
    ['post','/engineering/local-tests/hr-company/applicant-profile-recovery',{}],
    ['post','/engineering/local-tests/hr-company/applicant-profile-recovery',{
      decision:'APPROVE',expected_custody_fingerprint:'a'.repeat(128),expected_candidate_revision:3,
      idempotency_key:'synthetic-recovery-test-001',reason:'Synthetic transport certification only',
      legal_given_name:'Synthetic',legal_family_name:'Applicant',contact_email:'candidate@example.test',contact_phone:null,
    }],
    ['post','/hr/hiring/profiles',{
      requisition_id:'REQ-SYNTHETIC-001',legal_given_name:'Example',
      legal_family_name:'Applicant',contact_email:'example.invalid@example.test',
    }],
    ['post','/hr/hiring/candidates/intake',{
      requisition_id:'REQ-SYNTHETIC-001',source:'direct_application',
      candidate_profile_reference:'applicant-profile://synthetic',
    }],
    ['post','/hr/hiring/interview-plans',{
      requisition_id:'REQ-SYNTHETIC-001',plan_version:1,
    }],
    ['patch','/hr/hiring/candidates/CAND-SYNTHETIC/status',{
      expected_revision:1,target_stage:'SCREENING',
    }],
  ])('%s %s preserves exact command body without forensic timestamp',async(method,url,fields)=>{
    const request=await capture(method,url,fields);
    const sent=typeof request.data==='string'?JSON.parse(request.data):request.data;
    expect(sent).toEqual(fields);
    expect(Object.hasOwn(sent,'timestamp')).toBe(false);
    expect(request.headers.get('x-forensic-timestamp')).toBeTruthy();
    expect(request.headers.get('x-trace-id')).toBeTruthy();
    expect(request.headers.get('x-request-seal')).toMatch(/^[a-f0-9]{128}$/i);
  });
});

/* ARTIFACT: client/src/__tests__/components/hrHiringStrictBodyTransport.test.js
 * VERSION: v1.1.0-ENGINEERING-RECOVERY-TRANSPORT-CERT
 * AUTHORITY BOUNDARY: Real interceptor, synthetic request, local adapter only.
 * TENANT POSTURE: No live tenant or applicant PII.
 * FAIL-CLOSED POSTURE: Strict command body mutation fails tests.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
