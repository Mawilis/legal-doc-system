/**
 * TITLE: WILSY HQ Synthetic Screening Entry Fixture
 * VERSION: v1.0.1-DURABLE-REVIEWER-NAME-READBACK
 * AUTHORITY: Explicitly requested isolated HR practice only, using real EOS fixture sessions.
 * EPITOME: Prepare approved organization, headcount, applicant and application evidence by
 *   authenticated commands, then stop at SCREENING before any screening decision.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/e2e/engineering-hr-screening-fixture.mjs
 * COLLABORATION / OWNERSHIP: Engineering HQ managed browser runner, People source routers.
 * CERTIFICATION / UPDATE DATE: 2026-12-09
 * CHANGELOG: v1.0.1-DURABLE-REVIEWER-NAME-READBACK requires the actual persisted synthetic HR Manager name and durable source before publishing Screening readiness.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
 * SECURITY / PRIVACY POSTURE: Synthetic fields only; no tokens, response bodies or protected names logged.
 * TENANT BOUNDARY: Fresh runner-owned UUID synthetic tenant; never original or production company.
 * AUTHORITY BOUNDARY: EOS owns every decision and command; no independent authority granted.
 * FINANCIAL AUTHORITY BOUNDARY: None.
 */
import { createHash } from 'node:crypto';

const fail = (code) => { throw new Error('HR_SCREENING_FIXTURE_' + code); };
const requireThat = (condition, code) => { if (!condition) fail(code); };
const ROLE_TITLE = 'Talent Acquisition Specialist';
const DEPARTMENT_ID = 'HR-PRACTICE-PEOPLE';
const POSITION_ID = 'HR-PRACTICE-TALENT-ACQUISITION';
const GIVEN = 'Synthetic';
const FAMILY = 'Applicant';

function applicationPdf() {
  // Minimal, valid synthetic PDF. This is intake material, not a screening result.
  const lines = [
    'WILSY OS - SYNTHETIC HR PRACTICE ONLY',
    'Synthetic Applicant - Talent Acquisition Specialist',
    'Application material: fictional recruitment coordination experience.',
    'Fictional skills: interview coordination and applicant record administration.',
    'No qualifications verified. No screening outcome or recommendation recorded.',
  ];
  const stream = 'BT /F1 11 Tf 48 780 Td 16 TL ' +
    lines.map((line, i) => (i ? 'T* ' : '') + '(' + line + ') Tj').join('\n') + ' ET\n';
  const objects = [
    '<< /Type /Catalog /Pages 2 0 R >>',
    '<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
    '<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>',
    '<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>',
    '<< /Length ' + Buffer.byteLength(stream) + ' >>\nstream\n' + stream + 'endstream',
  ];
  let text = '%PDF-1.4\n';
  const offsets = [0];
  objects.forEach((object, index) => {
    offsets.push(Buffer.byteLength(text));
    text += (index + 1) + ' 0 obj\n' + object + '\nendobj\n';
  });
  const xref = Buffer.byteLength(text);
  text += 'xref\n0 6\n0000000000 65535 f \n' +
    offsets.slice(1).map(offset => String(offset).padStart(10, '0') + ' 00000 n \n').join('') +
    'trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n' + xref + '\n%%EOF\n';
  return Buffer.from(text, 'ascii');
}

export async function prepareScreeningEntry({ origin, tenant, actors, environment, transport = fetch }) {
  requireThat(environment.WILSY_ENGINEERING_PREPARE_SCREENING === '1'
    && environment.WILSY_ENGINEERING_MANAGED_HR === '1'
    && environment.WILSY_ENGINEERING_TEST_MODE === 'isolated'
    && environment.WILSY_ENV === 'test' && environment.ENV === 'development'
    && Boolean(environment.WILSY_ENGINEERING_HR_PRACTICE_STATE_FILE)
    && environment.WILSY_HR_APPLICANT_KMS_PROVIDER === 'ISOLATED_AESGCM'
    && environment.WILSY_HR_CANDIDATE_EVIDENCE_PROVIDER === 'ISOLATED_AESGCM_MONGO'
    && Boolean(environment.WILSY_HR_APPLICANT_KEY_FILE)
    && Boolean(environment.WILSY_HR_EVIDENCE_KEY_FILE), 'SCOPE_DENIED');
  requireThat(/^http:\/\/127\.0\.0\.1:[1-9]\d{3,4}$/.test(origin)
    && Number(new URL(origin).port) >= 1024 && Number(new URL(origin).port) <= 65535
    && /^browser-tenant-[a-f0-9]{32}$/.test(tenant), 'TENANT_DENIED');
  const manager = actors.hr_manager;
  const director = actors.hr_director;
  requireThat(manager?.principal_id && director?.principal_id
    && manager.principal_id !== director.principal_id
    && manager.access_token && director.access_token
    && manager.access_token !== director.access_token, 'MAKER_CHECKER_DENIED');

  const json = async (actor, method, path, code, body, key, status = 200, extra = {}) => {
    const headers = { Authorization:'Bearer ' + actor.access_token, 'X-Tenant-ID':tenant,
      Accept:'application/json', ...(key ? {'Idempotency-Key':'hq-screening-v1-' + key} : {}),
      ...(body === undefined ? {} : {'Content-Type':'application/json'}), ...extra };
    const response = await transport(origin + '/api/hr/' + path, {method, headers,
      ...(body === undefined ? {} : {body:JSON.stringify(body)}),
      redirect:'error', signal:AbortSignal.timeout(30000)});
    if (response.status !== status) {
      let reason = '';
      try {
        const error = await response.json();
        if (typeof error?.detail === 'string' && /^[A-Z][A-Z0-9_]{1,95}$/.test(error.detail)) reason = '_' + error.detail;
        else if (typeof error?.error_code === 'string' && /^[A-Z][A-Z0-9_]{1,95}$/.test(error.error_code)) reason = '_' + error.error_code;
      } catch {}
      fail(code + '_HTTP_' + response.status + reason);
    }
    return response.json();
  };
  const get = (path, code) => json(manager, 'GET', path, code);
  const post = (actor,path,code,body,key,status=200) => json(actor,'POST',path,code,body,key,status);
  const candidatePage = await get('hiring/candidates?limit=5&offset=0','EMPTY_CANDIDATES');
  requireThat(candidatePage.total === 0 && candidatePage.items?.length === 0, 'NONEMPTY_CANDIDATES');
  const org = await get('workforce/structure','EMPTY_STRUCTURE');
  requireThat(org.tenant_id === tenant && org.items?.length === 0, 'NONEMPTY_STRUCTURE');
  const headcount = await get('headcount-requisitions','EMPTY_HEADCOUNT');
  requireThat(headcount.tenant_id === tenant && headcount.items?.length === 0, 'NONEMPTY_HEADCOUNT');

  async function approveStructure(kind, id, body) {
    const base = 'workforce/structure/' + kind;
    const check = (value, expected, revision) => requireThat(value?.tenant_id === tenant
      && value.record?.record_id === id && value.record.status === expected
      && value.record.revision === revision, 'STRUCTURE_' + expected + '_UNVERIFIED');
    check(await post(manager,base,'STRUCTURE_CREATE',{record_id:id,...body},kind+'-create',201),'DRAFT',1);
    check(await post(manager,base+'/'+id+'/submit','STRUCTURE_SUBMIT',{expected_revision:1},kind+'-submit'),'SUBMITTED',2);
    check(await post(director,base+'/'+id+'/decision','STRUCTURE_APPROVE',
      {expected_revision:2,decision:'APPROVE',reason:'Independent synthetic practice structure approval.'},kind+'-approve'),'APPROVED',3);
  }
  const effective_from = new Date().toISOString().slice(0,10);
  await approveStructure('departments',DEPARTMENT_ID,{name:'People',effective_from});
  await approveStructure('positions',POSITION_ID,{name:ROLE_TITLE,effective_from,department_id:DEPARTMENT_ID,capacity:1});
  const structure = await get('workforce/structure','STRUCTURE_READBACK');
  requireThat(structure.tenant_id === tenant && structure.items?.some(row => row.record_id === DEPARTMENT_ID && row.status === 'APPROVED')
    && structure.items?.some(row => row.record_id === POSITION_ID && row.department_id === DEPARTMENT_ID && row.status === 'APPROVED'), 'STRUCTURE_READBACK_UNVERIFIED');

  const draft = await post(manager,'headcount-requisitions','HEADCOUNT_CREATE',{
    department_id:DEPARTMENT_ID,position_title:ROLE_TITLE,employment_type:'FULL_TIME',
    work_location:'Johannesburg',headcount:1,business_justification:'Synthetic training requisition for the governed screening exercise.',
  },'headcount-create',201);
  requireThat(draft.tenant_id === tenant && /^REQ-[A-F0-9]{24}$/.test(draft.requisition_id)
    && draft.status === 'DRAFT' && draft.revision === 1,'HEADCOUNT_DRAFT_UNVERIFIED');
  const req = draft.requisition_id;
  const submitted = await post(manager,'headcount-requisitions/'+req+'/submit','HEADCOUNT_SUBMIT',{expected_revision:1},'headcount-submit');
  requireThat(submitted.requisition_id === req && submitted.status === 'SUBMITTED' && submitted.revision === 2,'HEADCOUNT_SUBMIT_UNVERIFIED');
  const approved = await post(director,'headcount-requisitions/'+req+'/decision','HEADCOUNT_APPROVE',{
    expected_revision:2,decision:'APPROVE',reason:'Independent synthetic headcount approval for screening practice.',
  },'headcount-approve');
  requireThat(approved.tenant_id === tenant && approved.requisition_id === req
    && approved.status === 'APPROVED' && approved.revision === 3,'HEADCOUNT_APPROVAL_UNVERIFIED');
  const headcountRead = await get('headcount-requisitions','HEADCOUNT_READBACK');
  requireThat(headcountRead.tenant_id === tenant && headcountRead.items?.some(row => row.requisition_id === req && row.status === 'APPROVED'), 'HEADCOUNT_READBACK_UNVERIFIED');

  const profile = await post(manager,'hiring/profiles','PROFILE_CREATE',{
    requisition_id:req,legal_given_name:GIVEN,legal_family_name:FAMILY,contact_email:'synthetic.applicant@example.invalid',
  },'profile-create',201);
  requireThat(/^applicant-profile:\/\/[a-f0-9]{32}$/.test(profile.profile_reference)
    && profile.custody_state === 'ENCRYPTED','PROFILE_CUSTODY_UNVERIFIED');
  const candidate = await post(manager,'hiring/candidates/intake','CANDIDATE_CREATE',{
    requisition_id:req,candidate_profile_reference:profile.profile_reference,source:'CAREERS_PORTAL',
  },'candidate-create',201);
  const id = candidate.candidate_id;
  requireThat(candidate.tenant_id === tenant && candidate.requisition_id === req
    && candidate.candidate_profile_reference === profile.profile_reference
    && /^CND-[A-F0-9]{32}$/.test(id) && candidate.revision === 1
    && candidate.stage === 'APPLIED','CANDIDATE_INTAKE_UNVERIFIED');

  const pdf = applicationPdf();
  const digest = createHash('sha3-512').update(pdf).digest('hex');
  const evidence = 'EVD-HQ-PRACTICE-APPLICATION';
  const version = 'VER-HQ-PRACTICE-APPLICATION-V1';
  const evidencePath = '/api/hr/hiring/candidates/'+id+'/evidence/'+evidence+'/'+version;
  const evidenceHeaders = {Authorization:'Bearer '+manager.access_token,'X-Tenant-ID':tenant};
  const upload = await transport(origin+evidencePath,{method:'PUT',headers:{...evidenceHeaders,
    'Content-Type':'application/pdf','Content-Length':String(pdf.length),
    'X-Evidence-Media-Type':'application/pdf','X-Evidence-Filename':'synthetic-application.pdf',
    'X-Evidence-Kind':'CANDIDATE_PROFILE'},body:pdf,redirect:'error',signal:AbortSignal.timeout(30000)});
  requireThat(upload.status === 201,'EVIDENCE_UPLOAD_HTTP_'+upload.status);
  const receipt = await upload.json();
  requireThat(receipt.status === 'CUSTODY_REGISTERED' && receipt.custody_registered === true
    && receipt.candidate_id === id && receipt.evidence_id === evidence
    && receipt.evidence_version_id === version && receipt.byte_length === pdf.length
    && receipt.content_digest_sha3_512 === digest,'EVIDENCE_RECEIPT_UNVERIFIED');
  const read = await transport(origin+evidencePath,{headers:evidenceHeaders,redirect:'error',signal:AbortSignal.timeout(30000)});
  requireThat(read.status === 200 && read.headers.get('x-content-digest-sha3-512') === digest
    && Number(read.headers.get('content-length')) === pdf.length,'EVIDENCE_HEADERS_UNVERIFIED');
  const bytes = Buffer.from(await read.arrayBuffer());
  requireThat(bytes.equals(pdf) && createHash('sha3-512').update(bytes).digest('hex') === digest,'EVIDENCE_BYTES_UNVERIFIED');

  // The only candidate-stage command in this fixture is APPLIED -> SCREENING.
  const screening = await post(manager,'hiring/candidates/'+id+'/transition','START_SCREENING',{
    expected_revision:1,target_stage:'SCREENING',
    reason:'Synthetic application intake material is in verified custody. Screening outcome remains for human review.',
    evidence_reference:'candidate-evidence://'+evidence+'/'+version,evidence_fingerprint:digest,
  },'start-screening');
  requireThat(screening.tenant_id === tenant && screening.candidate_id === id && screening.stage === 'SCREENING'
    && screening.revision === 2,'SCREENING_COMMAND_UNVERIFIED');
  const final = await get('hiring/candidates/'+id,'SCREENING_READBACK');
  requireThat(final.tenant_id === tenant && final.candidate_id === id && final.requisition_id === req
    && final.stage === 'SCREENING' && final.revision === 2,'SCREENING_READBACK_UNVERIFIED');
  const named = await get('hiring/candidates/'+id+'/screening-identity','SCREENING_IDENTITY');
  requireThat(named.tenant_id === tenant && named.candidate_id === id && named.requisition_id === req
    && named.candidate_given_name === GIVEN && named.candidate_family_name === FAMILY
    && named.candidate_name_source === 'EOS_PROTECTED_APPLICANT_PROFILE'
    && named.reviewer_name_source === 'EOS_DURABLE_PRINCIPAL_PROFILE'
    && named.reviewer_principal_id === manager.principal_id && named.reviewer_display_name === 'Synthetic HRManager',
  'SCREENING_IDENTITY_UNVERIFIED');
  const finalPage = await get('hiring/candidates?limit=5&offset=0','FINAL_CANDIDATES');
  const offers = await get('hiring/offers?limit=5&offset=0','FINAL_OFFERS');
  requireThat(finalPage.total === 1 && finalPage.items?.length === 1
    && finalPage.items[0].candidate_id === id && finalPage.items[0].stage === 'SCREENING'
    && offers.total === 0 && offers.items?.length === 0,'FINAL_BOUNDARY_UNVERIFIED');
  return {candidate_id:id,requisition_id:req,stage:'SCREENING',revision:2,
    application_evidence_verified:true,protected_identity_verified:true,screening_decision_recorded:false};
}

// ARTIFACT: tests/e2e/engineering-hr-screening-fixture.mjs
// VERSION: v1.0.1-DURABLE-REVIEWER-NAME-READBACK
// AUTHORITY BOUNDARY: Synthetic EOS-authorized commands only.
// TENANT POSTURE: Fresh isolated runner-owned tenant.
// FAIL-CLOSED POSTURE: Missing source, scope, stage or evidence readback blocks readiness.
// FINANCIAL EXECUTION AUTHORITY: None.
// END OF WILSY OS SOVEREIGN ARTIFACT
