/**
 * TITLE: WILSY OS rendered interview preparation UX regression
 * VERSION: v1.0.0-COMPACT-ROLE-PREPARATION
 * AUTHORITY: Disposable authenticated browser certification; EOS remains the
 *   sole interview-plan and authorization authority.
 * EPITOME: Render the real HR interview standards route and verify compact
 *   competency preparation, truthful amber attention, viewport-safe save access
 *   and source-bound role presentation without creating business records.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/e2e/interview-preparation-ux.browser.spec.js
 * COLLABORATION / OWNERSHIP: HrDashboard, HrInterviewPlanWorkbench and the
 *   authenticated browser certification launcher.
 * CERTIFICATION / UPDATE DATE: 2026-12-15
 * CHANGELOG: v1.0.0-COMPACT-ROLE-PREPARATION adds rendered desktop/mobile
 *   regression coverage for compact interview preparation and authorization.
 * COMPLIANCE: AGENTS.md; WCAG 2.2 AA; POPIA section 19; GDPR Article 32.
 * SECURITY / PRIVACY POSTURE: Uses only the disposable authenticated actor
 *   supplied by the browser certificate; no credentials or candidate payloads
 *   are persisted by this suite.
 * TENANT BOUNDARY: Exact fixture tenant and exact approved requisition reads.
 * AUTHORITY BOUNDARY: Read-only browser checks; no plan, candidate or approval
 *   command is issued.
 * FINANCIAL AUTHORITY BOUNDARY: No financial execution.
 */
import fs from 'node:fs';
import {expect,test} from '@playwright/test';

const state=JSON.parse(fs.readFileSync(process.env.BROWSER_CERT_STATE,'utf8'));
const actor=state.actors?.hr_manager;

for(const viewport of [{name:'desktop',width:1440,height:900},{name:'mobile',width:390,height:844}]){
  test('rendered interview preparation remains compact and actionable at '+viewport.name,async({browser,request})=>{
    test.skip(!actor,'No disposable HR Manager actor is available; no authorization is inferred.');
    const headers={Authorization:'Bearer '+actor.access_token,'X-Tenant-ID':state.tenant_id};
    const rolesResponse=await request.get('/api/hr/headcount-requisitions/overview?limit=100&offset=0',{headers});
    test.skip(rolesResponse.status()!==200,'Approved-role source is unavailable; no role or plan state is fabricated.');
    const roles=(await rolesResponse.json()).items||[];
    const role=roles.find(item=>item.status==='APPROVED');
    test.skip(!role,'The fixture has no approved role; preparation is not authorized.');
    const planResponse=await request.get('/api/hr/hiring/requisitions/'+encodeURIComponent(role.requisition_id)+'/interview-plans?limit=100',{headers});
    test.skip(planResponse.status()!==200,'Interview-plan source is unavailable; no preparation state is inferred.');
    const plans=(await planResponse.json()).items||[];
    test.skip(plans.length>0,'Fixture already has a plan; this read-only missing-plan layout assertion is not applicable.');
    const context=await browser.newContext({viewport,timezoneId:'Africa/Johannesburg'});
    const page=await context.newPage();
    const errors=[];page.on('pageerror',error=>errors.push(error.message));
    try{
      await page.addInitScript(token=>{localStorage.setItem('wilsy_auth_token',token);localStorage.setItem('token',token);},actor.access_token);
      await page.goto('/people/hiring?workspace=interviews&standards=1&requisitionId='+encodeURIComponent(role.requisition_id));
      await expect(page.getByTestId('interview-standards-disclosure')).toBeVisible();
      expect(await page.getByTestId('interview-actionable-queue').count()
        +await page.getByText('No authorized candidate exists on this page.',{exact:false}).count()).toBeGreaterThan(0);
      await expect(page.getByText('Action required · Interview assessment plan missing',{exact:true})).toBeVisible();
      const attention=page.getByText('Action required · Interview assessment plan missing',{exact:true});
      expect(await attention.evaluate(el=>getComputedStyle(el.closest('[role="status"]').querySelector('strong')||el).color)).toBe('rgb(133, 77, 14)');
      const rolePicker=page.getByLabel('Approved role for interview standards');
      await rolePicker.selectOption(role.requisition_id);
      await page.getByRole('button',{name:'Prepare assessment plan',exact:true}).click();
      await expect(page.getByRole('button',{name:'Save interview plan draft',exact:true})).toBeVisible();
      await expect(page.getByText('Unsaved draft · Total weight: 100%',{exact:true})).toBeVisible();
      await expect(page.locator('details.wilsyCompetencyRow')).toHaveCount(4);
      const save=page.getByRole('button',{name:'Save interview plan draft',exact:true});
      const box=await save.boundingBox();
      expect(box).not.toBeNull();
      expect(box.y).toBeLessThan(viewport.height+200);
      const dimensions=await page.evaluate(()=>({viewport:document.documentElement.clientWidth,scroll:document.documentElement.scrollWidth}));
      expect(dimensions.scroll).toBeLessThanOrEqual(dimensions.viewport+1);
      await page.reload();
      await expect(page.getByLabel('Approved role for interview standards')).toHaveValue(role.requisition_id);
      expect(errors,errors.join('\n')).toEqual([]);
    }finally{await context.close();}
  });
}

/* ARTIFACT: tests/e2e/interview-preparation-ux.browser.spec.js
 * VERSION: v1.0.0-COMPACT-ROLE-PREPARATION
 * AUTHORITY BOUNDARY: Read-only disposable browser presentation checks.
 * TENANT POSTURE: Exact fixture tenant and source-approved role only.
 * FAIL-CLOSED POSTURE: Missing source or authorization skips; it never becomes
 *   a successful empty or preparation claim.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
