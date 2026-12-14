/**
 * TITLE: WILSY isolated evidence and hiring process-restart certificate
 * VERSION: v1.0.0-PERSISTENT-CUSTODY-READBACK
 * AUTHORITY: Authenticated disposable EOS readback after owned process restart.
 * EPITOME: Verify the same bytes, custody and Screening state from independent HR identities after actual EOS and Vite replacement.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/e2e/engineering-persistence.browser.spec.js
 * COLLABORATION / OWNERSHIP: Engineering browser runner and canonical hiring/evidence source.
 * CERTIFICATION / UPDATE DATE: 2026-12-14
 * CHANGELOG: v1.0.0-PERSISTENT-CUSTODY-READBACK certifies exact-version persistent provider and role separation.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
 * SECURITY / PRIVACY POSTURE: Synthetic documents only; no tokens or protected profiles in evidence.
 * TENANT BOUNDARY: Exact disposable fixture; never restored HR data.
 * AUTHORITY BOUNDARY: Readback and denied commands only; no additional hiring decision.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import fs from 'node:fs';
import path from 'node:path';
import {createHash} from 'node:crypto';
import {test,expect} from '@playwright/test';
const state=JSON.parse(fs.readFileSync(process.env.BROWSER_CERT_STATE,'utf8'));
const evidence=process.env.WILSY_HEADQUARTERS_EVIDENCE_DIR;
if(!state.database_name?.startsWith('wilsy_l8_8m_r3_engineering_')||process.env.WILSY_ENGINEERING_MANAGED_HR==='1')throw Error('PERSISTENCE_DISPOSABLE_SCOPE_REQUIRED');
for(const role of ['hr_manager','hr_director']){
  test('same registered document and Screening survive EOS/Vite restart for '+role,async({browser,request})=>{
    const actor=state.actors[role],headers={Authorization:'Bearer '+actor.access_token,'X-Tenant-ID':state.tenant_id};
    for(let index=0;index<4;index++){
      const receipt=JSON.parse(fs.readFileSync(path.join(evidence,'hr-custody-'+index+'.json'),'utf8'));
      const candidate=await request.get('/api/hr/hiring/candidates/'+receipt.candidate_id,{headers});
      expect(candidate.status()).toBe(200);const current=await candidate.json();expect(current.stage).toBe('SCREENING');expect(current.revision).toBe(2);
      const route='/api/hr/hiring/candidates/'+receipt.candidate_id+'/evidence/'+receipt.evidence_id+'/'+receipt.evidence_version_id;
      const content=await request.get(route,{headers});expect(content.status()).toBe(200);const bytes=await content.body();
      expect(bytes.length).toBe(receipt.byte_length);expect(createHash('sha3-512').update(bytes).digest('hex')).toBe(receipt.content_digest_sha3_512);
      expect(content.headers()['x-content-digest-sha3-512']).toBe(receipt.content_digest_sha3_512);
      expect(current.history.at(-1).evidence_reference).toBe('candidate-evidence://'+receipt.evidence_id+'/'+receipt.evidence_version_id);
      if(role==='hr_director'){
        const denied=await request.put(route.replace(receipt.evidence_id,'EVD-DENIED'),{headers:{...headers,'X-Evidence-Media-Type':'application/pdf','X-Evidence-Filename':'synthetic.pdf','X-Evidence-Kind':'CANDIDATE_PROFILE'},data:bytes});
        expect(denied.status()).toBe(403);
      }
    }
    const context=await browser.newContext(),page=await context.newPage();
    try{
      await page.addInitScript(token=>{localStorage.setItem('wilsy_auth_token',token);localStorage.setItem('token',token);},actor.access_token);
      await page.goto('/people/hiring');
      await expect(page.getByRole('article',{name:'Application '+state.engineering_departments.hiring_candidates[0],exact:true})).toContainText('Screening');
      await page.screenshot({path:path.join(evidence,'hr-restarted-'+role+'.png')});
    }finally{await context.close();}
  });
}
// ARTIFACT: engineering-persistence.browser.spec.js
// VERSION: v1.0.0-PERSISTENT-CUSTODY-READBACK
// AUTHORITY BOUNDARY: Independent synthetic readback; no business or production grants.
// TENANT POSTURE: Exact disposable source tenant.
// FAIL-CLOSED POSTURE: Missing, changed or denied bytes never count as persistence.
// FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
// END OF WILSY OS SOVEREIGN ARTIFACT
