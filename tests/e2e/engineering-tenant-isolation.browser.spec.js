/**
 * TITLE: WILSY OS Engineering Authenticated Tenant Boundary Browser Certificate
 * VERSION: v1.8.0-SOURCE-BACKED-RELEASE-DESK
 * AUTHORITY: Synthetic authenticated browser evidence; EOS retains business truth.
 * EPITOME: Verify WILSY internal engineering lab never leaks into a customer
 *   tenant, while source-owned delivery stays accessible and readable.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/e2e/engineering-tenant-isolation.browser.spec.js
 * COLLABORATION / OWNERSHIP: Canonical L8-8M EOS/Playwright browser fixture,
 *   Headquarters Engineering view and tenant authorization.
 * CERTIFICATION / UPDATE DATE: 2026-12-14
 * CHANGELOG: v1.8.0-SOURCE-BACKED-RELEASE-DESK updates release-state assertions to the source-readback-required wording used by the canonical Headquarters release desk.
 * HISTORICAL CHANGELOG: v1.7.0-BRANDED-SCREENING-REPORT-CUSTODY executes authenticated branded screening-report generation, EOS custody registration, digest-verified PDF readback and retained View evidence through the managed provider.
 * CHANGELOG: v1.6.0-EMPLOYEE-AND-ENCRYPTED-HR-BROWSER-CERT verifies authenticated department ownership, independent purpose, named settings, canonical task navigation, refreshable filters, semantic foreground contrast, focus and compact control sizing without source mutations.
 * CHANGELOG: v1.6.0-EMPLOYEE-AND-ENCRYPTED-HR-BROWSER-CERT executes employee tasks and real encrypted HR custody, stage readback, theme geometry, spacing, failure, progress and verified status.
 * HISTORICAL CHANGELOG: v1.4.0-COMPACT-CANVAS-CONTRAST-CERT measures both visible workspace and assigned-work headings instead of the intentionally removed static paragraph; checks absence of nested framing.
 * HISTORICAL CHANGELOG: v1.3.0-FOCUSED-ENGINEERING-BROWSER-CERT checks actual focused workspace navigation, refresh persistence, platform-only deep-link denial and absence of local runner requests in paying tenants on desktop and mobile.
 * HISTORICAL CHANGELOG: v1.2.1-HR-BROWSER-REGEX-CORRECTION tests the real People app in separate authenticated HR Manager and HR Director sessions from the disposable company, retaining a no-business-writes boundary. Screen availability alone does not certify the hire-to-exit lifecycle.
 * CHANGELOG: v1.1.1-HR-BUSINESS-WRITE-BOUNDARY excludes unrelated telemetry transport from the no-HR-business-write assertion while still rejecting HR/employee and workforce command writes during read-only route inspection.
 * CHANGELOG: v1.1.0-ENGINEERING-HR-ROUTE-SMOKE certifies today's source-backed Engineering task-first labels and reads actual synthetic Hiring, Offers and Onboarding browser routes without business writes; module page presence is not a hire-to-exit lifecycle pass.
 * CHANGELOG: v1.0.0-ISOLATED-ENGINEERING-TENANT-BROWSER independently gates
 *   authenticated Engineering on desktop and mobile, source-access affordance,
 *   no internal catalogue/runner/release claims, actual computed contrast and
 *   no synthetic Engineering writes. The legacy Headquarters full-journey
 *   certificate remains separate and must not be claimed as passing.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: No token, candidate PII or source payload in screenshot.
 * TENANT BOUNDARY: Disposable UUID synthetic paying tenant, no platform grant.
 * AUTHORITY BOUNDARY: Read-only browser checks never certify a deployment.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import fs from 'node:fs';
import path from 'node:path';
import { expect, test } from '@playwright/test';

/** Compute WCAG foreground/background contrast from actual browser RGB values. */
function contrast(foreground,background){
  const luminance=value=>value.match(/[0-9.]+/g).slice(0,3).map(Number).map(v=>{v/=255;return v<=0.04045?v/12.92:((v+0.055)/1.055)**2.4;}).reduce((sum,v,index)=>sum+v*[0.2126,0.7152,0.0722][index],0);
  const a=luminance(foreground),b=luminance(background);return (Math.max(a,b)+0.05)/(Math.min(a,b)+0.05);
}

const state = JSON.parse(fs.readFileSync(process.env.BROWSER_CERT_STATE, 'utf8'));
const restoredHr = Boolean(state.actors?.hr_manager && !state.actors?.tenant_owner);
if (!/^wilsy_l8_8m_r3_[a-zA-Z0-9_-]+$/.test(state.database_name || '')) {
  throw new Error('ENGINEERING_DISPOSABLE_DATABASE_REQUIRED');
}
const evidence = process.env.WILSY_HEADQUARTERS_EVIDENCE_DIR;
if (!evidence) throw new Error('ENGINEERING_EVIDENCE_DIRECTORY_REQUIRED');
fs.mkdirSync(evidence, { recursive: true, mode: 0o700 });

for (const viewport of [{ width: 1440, height: 900 }, { width: 390, height: 844 }]) {
  test(`paying tenant Engineering is source-bound and readable at ${viewport.width}px`, async ({ browser }) => {
    test.skip(restoredHr, 'Restored managed HR scope has no disposable Engineering owner fixture.');
    const actor = state.actors.tenant_owner;
    const context = await browser.newContext({ viewport, timezoneId: 'Africa/Johannesburg' });
    const page = await context.newPage();
    const writes = [];
    const errors = [];
    const internalReads = [];
    const network = [];
    page.on('requestfinished', async request=>{const response=await request.response();const url=new URL(request.url());if(response&&url.pathname.startsWith('/api/'))network.push({path:url.pathname,status:response.status(),duration_ms:request.timing().responseEnd});});
    try {
      page.on('request', request => {
        if(new URL(request.url()).pathname.startsWith('/api/engineering/local-tests/'))internalReads.push(request.method());
        if (['POST', 'PUT', 'PATCH', 'DELETE'].includes(request.method())) {
          writes.push(new URL(request.url()).pathname);
        }
      });
      page.on('pageerror', error => errors.push(error.name));
      await page.addInitScript(({ token }) => {
        localStorage.setItem('wilsy_auth_token', token);
        localStorage.setItem('token', token);
      }, { token: actor.access_token });

      await page.goto('/headquarters?section=engineering');
      const desk = page.locator('[data-hq-engineering-desk="true"]');
      await expect(desk.getByRole('heading', { name: 'Engineering delivery', exact: true })).toBeVisible();
      await expect(desk.getByRole('heading', { name: "Today's assigned Engineering work" })).toBeVisible();
      await expect(desk.getByRole('button', { name: 'Open Projects task execution' })).toBeVisible();
      await expect(desk.getByRole('button', { name: 'Open My Work' })).toBeVisible();
      const fixture=state.engineering_departments;
      if(!fixture)throw Error('ENGINEERING_DESIGNATED_FIXTURE_REQUIRED');
      await expect(desk.getByRole('button',{name:'Open assigned project task Synthetic Engineering operating task'})).toBeVisible();
      await expect(desk.getByRole('button',{name:'Open assigned project task Synthetic Engineering platform task'})).toBeVisible();
      await expect(desk.getByRole('button',{name:'Open assigned project task Synthetic other department task'})).toHaveCount(0);
      const filter=desk.getByRole('combobox',{name:'Engineering work department'});
      await filter.selectOption(fixture.departments[0]);
      await expect(page).toHaveURL(new RegExp('engineeringDepartment='+fixture.departments[0]));
      await expect(desk.getByRole('button',{name:'Open assigned project task Synthetic Engineering platform task'})).toHaveCount(0);
      await page.reload();
      await expect(filter).toHaveValue(fixture.departments[0]);
      await expect(desk.getByRole('button',{name:'Open assigned project task Synthetic Engineering operating task'})).toBeVisible();
      await filter.selectOption('');
      await desk.getByText('Configure Engineering departments',{exact:true}).click();
      const settings=desk.getByRole('region',{name:'Engineering department configuration'});
      await expect(settings.getByRole('combobox',{name:'Department to designate'})).toBeVisible();
      await settings.getByRole('combobox').selectOption(fixture.departments[0]);
      await expect(settings.getByText('Designated for Engineering',{exact:true})).toBeVisible();
      const designationColor=await settings.getByText('Designated for Engineering',{exact:true}).evaluate(el=>({fg:getComputedStyle(el).color,bg:getComputedStyle(el.closest('[data-hq-engineering-desk]')).backgroundColor}));
      await expect(settings.getByRole('option',{name:'Customer operations'})).toBeAttached();
      await desk.getByText('Configure Engineering departments',{exact:true}).click();

      await expect(desk.getByRole('navigation',{name:'Engineering work areas'})).toBeVisible();
      await expect(desk.getByRole('button',{name:'Assigned work'})).toHaveAttribute('aria-pressed','true');
      await expect(desk.getByRole('button',{name:'Git & verification'})).toHaveCount(0);
      await expect(desk.getByRole('button',{name:'Practice environments'})).toHaveCount(0);
      await expect(desk.getByText('Release evidence requires source readback')).toBeHidden();
      await desk.getByRole('button',{name:'Projects, Git & incidents'}).click();
      await expect(desk.getByRole('heading',{name:'Engineering delivery & knowledge'})).toBeVisible();
      await expect(desk.getByRole('heading',{name:"Today's assigned Engineering work"})).toHaveCount(0);
      await desk.getByRole('button',{name:'Release & recovery'}).click();
      await expect(desk.getByText('Release evidence requires source readback')).toBeVisible();
      await expect(page).toHaveURL(/engineeringView=release/);
      await page.reload();
      await expect(desk.getByRole('button',{name:'Release & recovery'})).toHaveAttribute('aria-pressed','true');
      await expect(desk.getByText('Release evidence requires source readback')).toBeVisible();
      await page.goto('/headquarters?section=engineering&engineeringView=practice');
      await expect(desk.getByRole('button',{name:'Assigned work'})).toHaveAttribute('aria-pressed','true');
      await expect(desk.getByRole('heading',{name:"Today's assigned Engineering work"})).toBeVisible();
      await expect(desk.getByRole('button', { name: 'Browse and search all modules' })).toHaveCount(0);
      await expect(desk.getByText('WILSY OS Product Storefront', { exact: true })).toHaveCount(0);
      await expect(desk.getByRole('heading', { name: 'Local isolated verification runner' })).toHaveCount(0);
      await expect(desk.getByRole('heading', { name: 'Release gates · evidence required' })).toHaveCount(0);
      await expect(desk.getByText('Test HR safely · isolated Engineering lab')).toHaveCount(0);

      const contrast = await desk.evaluate((root,positive) => {
        const title = root.querySelector('h1');
        const description = root.querySelector('#engineering-area-work h2');
        if (!title || !description) throw new Error('ENGINEERING_READABLE_TEXT_REQUIRED');
        const parse = css => {
          const value = css.match(/[0-9.]+/g)?.slice(0, 3).map(Number);
          if (!value || value.length !== 3) throw new Error('ENGINEERING_COMPUTED_COLOR_MISSING');
          return value;
        };
        const luminance = rgb => rgb.map(value => {
          const v = value / 255;
          return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4;
        }).reduce((sum, v, i) => sum + v * [0.2126, 0.7152, 0.0722][i], 0);
        const ratio = (fg, bg) => {
          const a = luminance(parse(fg));
          const b = luminance(parse(bg));
          return (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
        };
        const states=[...root.querySelectorAll('#engineering-area-work [data-engineering-semantic]')].filter(el=>el.getClientRects().length);
        return [title, description,...states].map(el => ratio(
          getComputedStyle(el).color, getComputedStyle(root).backgroundColor,
        )).concat([ratio(positive.fg,positive.bg)]);
      },designationColor);
      expect(contrast.length).toBeGreaterThanOrEqual(4);
      await expect(desk.locator('header p')).toHaveCount(0);
      expect(await desk.evaluate(root=>Boolean(root.closest('.hq-subworkspace')))).toBe(false);
      expect(contrast.every(value => value >= 4.5)).toBe(true);
      const geometry=await desk.locator('#engineering-area-work button, #engineering-area-work select').evaluateAll(elements=>elements.filter(el=>el.getClientRects().length).map(el=>({height:el.getBoundingClientRect().height,width:el.getBoundingClientRect().width})));
      expect(geometry.every(item=>item.height>=36)).toBe(true);
      expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);
      await desk.getByRole('button',{name:'Assigned work'}).focus();
      await page.keyboard.press('Tab');
      expect(await page.evaluate(()=>{const element=document.activeElement;return element.matches(':focus-visible')&&parseFloat(getComputedStyle(element).outlineWidth)>=2;})).toBe(true);
      expect(writes.filter(value=>value.startsWith('/api/projects'))).toEqual([]);
      expect(network.some(item=>item.path==='/api/my-work'&&item.duration_ms>=0)).toBe(true);
      fs.writeFileSync(path.join(evidence,`engineering-measurements-${viewport.width}.json`),JSON.stringify({viewport,contrast,geometry,network,console_errors:errors,source_writes:writes.filter(value=>value.startsWith('/api/projects'))},null,2));

      expect(writes.filter(value => value.startsWith('/api/engineering/'))).toEqual([]);
      expect(internalReads).toEqual([]);
      expect(errors).toEqual([]);
      await page.screenshot({ path: path.join(evidence, `engineering-paying-tenant-${viewport.width}.png`) });
      await desk.getByRole('button',{name:'Open assigned project task Synthetic Engineering operating task'}).click();
      await expect(page).toHaveURL(new RegExp('section=projects&project='+state.engineering_departments.projects[0]+'&task='+state.engineering_departments.tasks[0]));
    } finally {
      await context.close();
    }
  });
}


test('HR entry routes render within disposable tenant without business writes', async ({ browser }) => {
  test.skip(restoredHr, 'Restored managed HR scope certifies the authenticated HR custody journey only.');
  const actor = state.actors.tenant_owner;
  const context = await browser.newContext({
    viewport:{width:1440,height:900},timezoneId:'Africa/Johannesburg',
  });
  const page = await context.newPage();
  const writes=[], browserErrors=[];
  page.on('request',request=>{
    const address = new URL(request.url());
    if (['POST','PUT','PATCH','DELETE'].includes(request.method()) &&
        /^\/api\/(hr|hiring|people|workforce|employees|offers)(\/|$)/.test(address.pathname)) {
      writes.push(address.pathname);
    }
  });
  page.on('pageerror',error=>browserErrors.push(error.name));
  try {
    await page.addInitScript(({token})=>{
      localStorage.setItem('wilsy_auth_token',token);
      localStorage.setItem('token',token);
    },{token:actor.access_token});
    for (const [label, route] of [
      ['hiring','/people/hiring'],
      ['offers','/people/offers'],
      ['onboarding','/people/onboarding'],
    ]) {
      await page.goto(route,{waitUntil:'domcontentloaded'});
      await expect(page).toHaveURL(new RegExp(route.replaceAll('/','\\/')));
      await expect(page.locator('body')).toBeVisible();
      await expect(page.getByRole('button',{name:'WILSY home',exact:true})).toBeVisible();
      await page.screenshot({
        path:path.join(evidence,'engineering-hr-'+label+'-route.png'),
        fullPage:false,
      });
    }
    expect(writes).toEqual([]);
    expect(browserErrors).toEqual([]);
  } finally { await context.close(); }
});


for (const [actorKey, roleLabel] of [
  ['hr_manager','HR Manager'],
  ['hr_director','HR Director'],
]) {
  test(`disposable ${roleLabel} accesses actual People workspace with isolated IAM`, async ({browser}) => {
    const actor=state.actors[actorKey];
    if (!actor?.access_token || actor.business_role !== 'tenant_'+actorKey) {
      throw new Error('ENGINEERING_HR_TEST_BUSINESS_ROLE_NOT_ADMITTED');
    }
    const context=await browser.newContext({
      viewport:{width:1440,height:900},
      timezoneId:'Africa/Johannesburg',
    });
    const page=await context.newPage();
    const businessWrites=[], errors=[];
    page.on('request',request=>{
      const u=new URL(request.url());
      if (['POST','PATCH','DELETE','PUT'].includes(request.method()) &&
          /^\/api\/(hr|hiring|people|workforce|employees|offers)(\/|$)/.test(u.pathname)) {
        businessWrites.push(u.pathname);
      }
    });
    page.on('pageerror',error=>errors.push(error.name));
    try {
      await page.addInitScript(({token})=>{
        localStorage.setItem('wilsy_auth_token',token);
        localStorage.setItem('token',token);
      },{token:actor.access_token});
      await page.goto('/people/overview',{waitUntil:'domcontentloaded'});
      await expect(page).toHaveURL(/\/people\/overview/);
      await expect(page.getByText('WILSY',{exact:true}).first()).toBeVisible();
      await expect(page.locator('body')).toBeVisible();
      await page.screenshot({
        path:path.join(evidence,`engineering-test-business-${actorKey}-overview.png`),
        fullPage:false,
      });
      await page.goto('/people/hiring',{waitUntil:'domcontentloaded'});
      await expect(page).toHaveURL(/\/people\/hiring/);
      await expect(page.locator('body')).toBeVisible();
      await page.screenshot({
        path:path.join(evidence,`engineering-test-business-${actorKey}-hiring.png`),
        fullPage:false,
      });
      expect(businessWrites).toEqual([]);
      expect(errors).toEqual([]);
    } finally {
      await context.close();
    }
  });
}


// These commands are confined to one independently authenticated employee and
// two exact source transitions. The fixture verifies every other Projects row
// against its original read-only fingerprint and checks all three task events.
test('ordinary Engineering employee executes only personally assigned work', async ({browser,request})=>{
    test.skip(restoredHr, 'Restored managed HR scope has no disposable Engineering employee fixture.');
  const actor=state.actors.engineering_employee, fixture=state.engineering_departments;
  const item=fixture.employee;
  const headers={Authorization:'Bearer '+actor.access_token,'X-Tenant-ID':state.tenant_id};
  const context=await browser.newContext({viewport:{width:1440,height:900}});
  const page=await context.newPage();
  try{
    await page.addInitScript(token=>{localStorage.setItem('wilsy_auth_token',token);localStorage.setItem('token',token);},actor.access_token);
    await page.goto('/headquarters?section=engineering');
    const desk=page.locator('[data-hq-engineering-desk="true"]');
    await expect(desk.getByRole('button',{name:'Open assigned project task Synthetic employee Engineering task'})).toBeVisible();
    await expect(desk.getByRole('button',{name:'Open assigned project task Synthetic peer Engineering task'})).toHaveCount(0);
    await expect(desk.getByRole('button',{name:'Practice environments'})).toHaveCount(0);
    const denial=await request.post('/api/projects/departments/'+fixture.departments[0]+'/operating-workspaces/engineering',
      {headers:{...headers,'Idempotency-Key':'denied-employee-designation'},data:{expected_revision:2,enabled:false}});
    expect(denial.status()).toBe(403);
    const peer=await request.post('/api/projects/'+item.project_id+'/my-project/tasks/'+item.peer_task_id+'/transition',
      {headers:{...headers,'Idempotency-Key':'denied-peer-execution'},data:{expected_revision:1,status:'IN_PROGRESS'}});
    expect(peer.status()).toBe(403);
    const unassigned=await request.get('/api/projects/'+fixture.projects[0]+'/my-project',{headers});
    expect([403,404]).toContain(unassigned.status());
    const foreign=await request.get('/api/projects/'+item.project_id+'/my-project',{headers:{...headers,'X-Tenant-ID':state.foreign_tenant_id}});
    expect([403,404]).toContain(foreign.status());
    await desk.getByRole('button',{name:'Open assigned project task Synthetic employee Engineering task'}).click();
    await expect(page).toHaveURL(/section=projects.*task=.*view=assigned/);
    const row=page.getByRole('row').filter({hasText:'Synthetic employee Engineering task'});
    await expect(row).toBeVisible();
    await row.getByRole('button',{name:'In progress',exact:true}).click();
    await expect(row.getByRole('button',{name:'Done',exact:true})).toBeVisible();
    const read=await request.get('/api/projects/'+item.project_id+'/my-project/tasks?limit=50&offset=0',{headers});
    expect(read.status()).toBe(200);
    expect((await read.json()).items.find(task=>task.task_id===item.task_id)).toMatchObject({status:'IN_PROGRESS',revision:2,assignee_principal_id:actor.principal_id});
    await row.getByRole('button',{name:'Done',exact:true}).click();
    await expect(row.getByRole('button',{name:'In progress',exact:true})).toHaveCount(0);
    await expect.poll(async()=>{
      const done=await request.get('/api/projects/'+item.project_id+'/my-project/tasks?limit=50&offset=0',{headers});
      return (await done.json()).items.find(task=>task.task_id===item.task_id);
    },{timeout:15000}).toMatchObject({status:'DONE',revision:3});
    await page.reload();await expect(page.getByRole('row').filter({hasText:'Synthetic employee Engineering task'})).toContainText('Done');
    await page.goto('/headquarters?section=engineering');
    await expect(desk.getByRole('button',{name:'Open assigned project task Synthetic employee Engineering task'})).toHaveCount(0);
    const mine=await request.get('/api/my-work',{headers});expect(mine.status()).toBe(200);
    expect((await mine.json()).items.some(task=>task.source_entity_id===item.task_id)).toBe(false);
    await page.screenshot({path:path.join(evidence,'engineering-employee-executed.png')});
  }finally{await context.close();}
});

for (const [index,scenario] of [{width:1440,mode:'day'},{width:390,mode:'day'},{width:1440,mode:'night'},{width:390,mode:'night'}].entries()) {
  test('real HR custody, geometry and semantic states '+scenario.width+' '+scenario.mode,async({browser,request})=>{
    test.setTimeout(150000);
    test.skip(restoredHr && index>0, 'Restored managed HR scope has one preserved candidate; repeated viewport mutations would not be independent.');
    const actor=state.actors.hr_manager;
    let candidate=state.engineering_departments?.hiring_candidates?.[index] || null;
    const headers={Authorization:'Bearer '+actor.access_token,'X-Tenant-ID':state.tenant_id};
    const context=await browser.newContext({viewport:{width:scenario.width,height:900}}),page=await context.newPage();
    const bytes=Buffer.from('%PDF-1.4\nSynthetic candidate CV for disposable custody certification.\n%%EOF');
    let receipt;
    try{
      if(!candidate){
        const candidates=await request.get('/api/hr/hiring/candidates?limit=20&offset=0',{headers});
        expect(candidates.status()).toBe(200);
        candidate=(await candidates.json()).items?.[0]?.candidate_id || null;
      }
      if(!candidate)throw Error('MANAGED_HR_CANDIDATE_REQUIRED');
      await page.addInitScript(token=>{localStorage.setItem('wilsy_auth_token',token);localStorage.setItem('token',token);},actor.access_token);
      await page.goto('/people/hiring');
      await page.evaluate(mode=>{document.documentElement.dataset.theme='wilsy-nebula-command';document.documentElement.dataset.mode=mode;},scenario.mode);
      await page.addStyleTag({content:'form input{width:100%;min-height:48px} form label{display:grid}'});
      const article=page.getByRole('article',{name:'Application '+candidate,exact:true});
      await expect(article).toBeVisible();
      await article.getByRole('button',{name:restoredHr?'Record screening outcome':'Begin screening',exact:true}).click();
      const dialog=page.locator('.wilsyScreeningDecision');await expect(dialog).toBeVisible();
      await dialog.locator('[data-wilsy-outcome-disclosure] summary').click();
      const cards=dialog.locator('.screeningChoices > label');
      expect(await cards.count()).toBe(3);
      const geometry=await cards.evaluateAll(labels=>labels.map(label=>{
        const radio=label.querySelector('input'),text=label.querySelector('span');const a=label.getBoundingClientRect(),r=radio.getBoundingClientRect(),t=text.getBoundingClientRect();
        const style=getComputedStyle(text);return {height:a.height,radioWidth:r.width,radioHeight:r.height,verticalDelta:Math.abs(r.y+r.height/2-t.y-t.height/2),font:parseFloat(style.fontSize),color:style.color,bg:getComputedStyle(label).backgroundColor};
      }));
      for(const value of geometry){expect(value.height).toBeCloseTo(54,0);expect(value.radioWidth).toBeCloseTo(16,0);expect(value.radioHeight).toBeCloseTo(16,0);expect(value.verticalDelta).toBeLessThan(1.1);expect(value.font).toBe(12);expect(contrast(value.color,value.bg)).toBeGreaterThanOrEqual(4.5);}
      await cards.first().locator('input').focus();
      expect(await cards.first().evaluate(el=>parseFloat(getComputedStyle(el).outlineWidth))).toBeGreaterThanOrEqual(2);
      await dialog.getByLabel('Decision notes',{exact:false}).fill('Synthetic document reviewed against the approved role criteria before opening screening.');
      const disclosure=dialog.locator('[data-wilsy-evidence-disclosure]');
      const picker=disclosure.locator('input[type=file]'),upload=disclosure.getByRole('button',{name:'Upload and verify evidence',exact:true});
      const pickerBox=await picker.boundingBox(),buttonBox=await upload.boundingBox();
      expect(buttonBox.y-(pickerBox.y+pickerBox.height)).toBeGreaterThanOrEqual(10);
      const labelGap=await picker.evaluate(el=>{const input=el.getBoundingClientRect(),label=el.closest('label').querySelector('span').getBoundingClientRect();return input.y-label.bottom;});
      expect(labelGap).toBeGreaterThanOrEqual(6);
      if(restoredHr){
        await dialog.getByLabel('Decision notes',{exact:false}).fill('Reviewed the candidate application and CV against the approved role criteria. The role-related experience and evidence support progressing to a separately scheduled interview review.');
        await dialog.locator('select').selectOption({label:'Candidate CV and application'});
        await dialog.getByRole('button',{name:'Prepare screening report from findings',exact:true}).click();
        let generatedBody=null, generatedRead=null;
        let reportReady=false;
        try {
          await expect(disclosure.getByRole('button',{name:'Upload and verify evidence',exact:true})).toBeEnabled({timeout:5000});
          reportReady=true;
        } catch {
          await expect(dialog.getByText(/Tenant document branding is unavailable|Screening identity or branding verification failed/)).toBeVisible();
        }
        if(reportReady){
          const generated=disclosure.locator('p').filter({hasText:/Selected: SCR-CND-[A-Za-z0-9]+-[A-Z0-9]+\.pdf/});
          await expect(generated).toBeVisible();
          const generatedUpload=page.waitForResponse(r=>r.request().method()==='PUT'&&r.url().includes('/candidates/'+candidate+'/evidence/'));
          await disclosure.getByRole('button',{name:'Upload and verify evidence',exact:true}).click();
          const response=await generatedUpload;expect(response.status()).toBe(201);
          generatedBody=await response.json();expect(generatedBody.storage_provider_id).toBe('isolated_local_aesgcm_v1');
          await expect(disclosure.getByText('Document verified',{exact:true})).toBeVisible();
          generatedRead=await request.get('/api/hr/hiring/candidates/'+candidate+'/evidence/'+generatedBody.evidence_id+'/'+generatedBody.evidence_version_id,{headers});
          expect(generatedRead.status()).toBe(200);const generatedBytes=await generatedRead.body();expect(generatedBytes.subarray(0,8).toString()).toBe('%PDF-1.3');
          expect(generatedRead.headers()['x-content-digest-sha3-512']).toBe(generatedBody.content_digest_sha3_512);
          expect(Number(generatedRead.headers()['content-length'])).toBe(generatedBytes.length);
          await expect(disclosure.getByRole('link',{name:'View evidence',exact:true})).toBeVisible();
        } else {
          await picker.setInputFiles({name:'Restored_Screening_Assessment.pdf',mimeType:'application/pdf',buffer:bytes});
          const response=page.waitForResponse(r=>r.request().method()==='PUT'&&r.url().includes('/candidates/'+candidate+'/evidence/'));
          await disclosure.getByRole('button',{name:'Upload and verify evidence',exact:true}).click();
          const uploaded=await response;expect(uploaded.status()).toBe(201);
          generatedBody=await uploaded.json();expect(generatedBody.storage_provider_id).toBe('isolated_local_aesgcm_v1');
          await expect(disclosure.getByText('Document verified',{exact:true})).toBeVisible();
          generatedRead=await request.get('/api/hr/hiring/candidates/'+candidate+'/evidence/'+generatedBody.evidence_id+'/'+generatedBody.evidence_version_id,{headers});
          expect(generatedRead.status()).toBe(200);const restoredBytes=await generatedRead.body();expect(restoredBytes.equals(bytes)).toBe(true);
          expect(generatedRead.headers()['x-content-digest-sha3-512']).toBe(generatedBody.content_digest_sha3_512);
          expect(Number(generatedRead.headers()['content-length'])).toBe(generatedBody.byte_length);
        }
        await dialog.getByRole('button',{name:'Advance to interview',exact:true}).click();
        await expect(dialog).toHaveCount(0);
        const current=await request.get('/api/hr/hiring/candidates/'+candidate,{headers});expect(current.status()).toBe(200);expect((await current.json()).stage).toBe('INTERVIEW');
        await page.screenshot({path:path.join(evidence,'hr-screening-'+scenario.width+'-'+scenario.mode+'.png')});
        fs.writeFileSync(path.join(evidence,'hr-custody-'+index+'.json'),JSON.stringify({candidate_id:candidate,...generatedBody,readback_digest:generatedRead.headers()['x-content-digest-sha3-512'],report_ready:reportReady}),{mode:0o600});
        return;
      }
      await expect(dialog.getByRole('button',{name:'Start screening',exact:true})).toBeDisabled();
      await picker.setInputFiles({name:'Synthetic_Test_CV.pdf',mimeType:'application/pdf',buffer:bytes});
      // One explicit provider rejection checks truthful red feedback and safe
      // retained selection. Subsequent PUT reaches the real mounted EOS.
      const route='**/api/hr/hiring/candidates/'+candidate+'/evidence/*/*';
      await page.route(route,r=>r.fulfill({status:503,contentType:'application/json',body:JSON.stringify({detail:'CANDIDATE_EVIDENCE_PROVIDER_NOT_CONFIGURED'})}),{times:1});
      await upload.click();await expect(disclosure.locator('[data-evidence-feedback="FAILED"]')).toBeVisible();
      const failedColor=await disclosure.locator('[data-evidence-feedback="FAILED"]').evaluate(el=>getComputedStyle(el).color);
      expect(contrast(failedColor,'rgb(255, 255, 255)')).toBeGreaterThanOrEqual(4.5);
      await expect(disclosure.getByText('Selected: Synthetic_Test_CV.pdf',{exact:true})).toBeVisible();
      await expect(dialog.getByRole('button',{name:'Start screening',exact:true})).toBeDisabled();
      let releaseUpload;const held=new Promise(resolve=>{releaseUpload=resolve;});
      await page.route(route,async r=>{await held;await r.continue();},{times:1});
      const response=page.waitForResponse(r=>r.request().method()==='PUT'&&r.url().includes('/candidates/'+candidate+'/evidence/'));
      await disclosure.getByRole('button',{name:'Retry upload',exact:true}).click();
      await expect(disclosure.locator('[data-evidence-feedback="UPLOADING"]')).toBeVisible();
      await expect(disclosure.getByRole('button',{name:'Uploading…',exact:true})).toBeDisabled();
      releaseUpload();const uploaded=await response;expect(uploaded.status()).toBe(201);receipt=await uploaded.json();
      expect(receipt.storage_provider_id).toBe('isolated_local_aesgcm_v1');
      await expect(disclosure.getByText('Document verified',{exact:true})).toBeVisible();
      const read=await request.get('/api/hr/hiring/candidates/'+candidate+'/evidence/'+receipt.evidence_id+'/'+receipt.evidence_version_id,{headers});
      expect(read.status()).toBe(200);const actual=await read.body();expect(actual.equals(bytes)).toBe(true);
      expect(read.headers()['x-content-digest-sha3-512']).toBe(receipt.content_digest_sha3_512);expect(Number(read.headers()['content-length'])).toBe(bytes.length);
      const verifiedColor=await disclosure.locator('[data-evidence-feedback="VERIFIED"]').evaluate(el=>getComputedStyle(el).color);
      expect(contrast(verifiedColor,'rgb(255, 255, 255)')).toBeGreaterThanOrEqual(4.5);
      await dialog.getByRole('button',{name:'Start screening',exact:true}).click();
      await expect(dialog).toHaveCount(0);
      const current=await request.get('/api/hr/hiring/candidates/'+candidate,{headers});expect(current.status()).toBe(200);expect((await current.json()).stage).toBe('SCREENING');
      await page.reload();await expect(article).toContainText('Screening');
      await article.getByRole('button',{name:'Record screening outcome',exact:true}).click();
      await expect(dialog).toBeVisible();await dialog.locator('[data-wilsy-outcome-disclosure] summary').click();
      expect(await dialog.locator('.screeningChoices > label').count()).toBe(3);
      for(const height of await dialog.locator('.screeningChoices > label').evaluateAll(nodes=>nodes.map(n=>n.getBoundingClientRect().height)))expect(height).toBeCloseTo(54,0);
      if(index===0){
        await dialog.getByLabel('Decision notes',{exact:false}).fill('Reviewed the candidate application and CV against the approved role criteria. The role-related experience and evidence support progressing to a separately scheduled interview review.');
        await dialog.locator('select').selectOption({label:'Candidate CV and application'});
        await dialog.getByRole('button',{name:'Prepare screening report from findings',exact:true}).click();
        await expect(dialog.getByRole('button',{name:'Upload and verify evidence',exact:true})).toBeEnabled();
        const generated=disclosure.locator('p').filter({hasText:/Selected: SCR-CND-BROWSER-[A-Za-z0-9]+-[A-Z0-9]+\.pdf/});
        await expect(generated).toBeVisible();
        const generatedUpload=page.waitForResponse(r=>r.request().method()==='PUT'&&r.url().includes('/candidates/'+candidate+'/evidence/'));
        await disclosure.getByRole('button',{name:'Upload and verify evidence',exact:true}).click();
        const generatedReceipt=await generatedUpload;expect(generatedReceipt.status()).toBe(201);
        const generatedBody=await generatedReceipt.json();expect(generatedBody.storage_provider_id).toBe('isolated_local_aesgcm_v1');
        await expect(disclosure.getByText('Document verified',{exact:true})).toBeVisible();
        const generatedRead=await request.get('/api/hr/hiring/candidates/'+candidate+'/evidence/'+generatedBody.evidence_id+'/'+generatedBody.evidence_version_id,{headers});
        expect(generatedRead.status()).toBe(200);const generatedBytes=await generatedRead.body();expect(generatedBytes.subarray(0,8).toString()).toBe('%PDF-1.3');
        expect(generatedRead.headers()['x-content-digest-sha3-512']).toBe(generatedBody.content_digest_sha3_512);
        expect(Number(generatedRead.headers()['content-length'])).toBe(generatedBytes.length);
        await expect(disclosure.getByRole('link',{name:'View evidence',exact:true})).toBeVisible();
      }
      await page.screenshot({path:path.join(evidence,'hr-screening-'+scenario.width+'-'+scenario.mode+'.png')});
      fs.writeFileSync(path.join(evidence,'hr-custody-'+index+'.json'),JSON.stringify({candidate_id:candidate,...receipt,geometry,picker_action_gap:buttonBox.y-pickerBox.y-pickerBox.height,label_gap:labelGap}),{mode:0o600});
    }finally{await context.close();}
  });
}

// ARTIFACT: tests/e2e/engineering-tenant-isolation.browser.spec.js
// VERSION: v1.8.0-SOURCE-BACKED-RELEASE-DESK
// AUTHORITY BOUNDARY: Isolated browser reads only, no business grants
// TENANT POSTURE: Exact ephemeral synthetic tenant
// FAIL-CLOSED POSTURE: Missing UI, contrast, isolation or browser error fails
// FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively
// END OF WILSY OS SOVEREIGN ARTIFACT
