/**
 * TITLE: WILSY OS Engineering Authenticated Tenant Boundary Browser Certificate
 * VERSION: v1.5.0-AUDITED-DEPARTMENT-BROWSER-CERT
 * AUTHORITY: Synthetic authenticated browser evidence; EOS retains business truth.
 * EPITOME: Verify WILSY internal engineering lab never leaks into a customer
 *   tenant, while source-owned delivery stays accessible and readable.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/e2e/engineering-tenant-isolation.browser.spec.js
 * COLLABORATION / OWNERSHIP: Canonical L8-8M EOS/Playwright browser fixture,
 *   Headquarters Engineering view and tenant authorization.
 * CERTIFICATION / UPDATE DATE: 2026-12-14
 * CHANGELOG: v1.5.0-AUDITED-DEPARTMENT-BROWSER-CERT verifies authenticated department ownership, independent purpose, named settings, canonical task navigation, refreshable filters, semantic foreground contrast, focus and compact control sizing without source mutations.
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

const state = JSON.parse(fs.readFileSync(process.env.BROWSER_CERT_STATE, 'utf8'));
if (!/^wilsy_l8_8m_r3_[a-zA-Z0-9_-]+$/.test(state.database_name || '')) {
  throw new Error('ENGINEERING_DISPOSABLE_DATABASE_REQUIRED');
}
const evidence = process.env.WILSY_HEADQUARTERS_EVIDENCE_DIR;
if (!evidence) throw new Error('ENGINEERING_EVIDENCE_DIRECTORY_REQUIRED');
fs.mkdirSync(evidence, { recursive: true, mode: 0o700 });

for (const viewport of [{ width: 1440, height: 900 }, { width: 390, height: 844 }]) {
  test(`paying tenant Engineering is source-bound and readable at ${viewport.width}px`, async ({ browser }) => {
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
      await expect(desk.getByText('Live release evidence not verified here')).toBeHidden();
      await desk.getByRole('button',{name:'Projects, Git & incidents'}).click();
      await expect(desk.getByRole('heading',{name:'Engineering delivery & knowledge'})).toBeVisible();
      await expect(desk.getByRole('heading',{name:"Today's assigned Engineering work"})).toHaveCount(0);
      await desk.getByRole('button',{name:'Release & recovery'}).click();
      await expect(desk.getByText('Live release evidence not verified here')).toBeVisible();
      await expect(page).toHaveURL(/engineeringView=release/);
      await page.reload();
      await expect(desk.getByRole('button',{name:'Release & recovery'})).toHaveAttribute('aria-pressed','true');
      await expect(desk.getByText('Live release evidence not verified here')).toBeVisible();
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
      await expect(page.getByText('WILSY',{exact:true}).first()).toBeVisible();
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

// ARTIFACT: tests/e2e/engineering-tenant-isolation.browser.spec.js
// VERSION: v1.5.0-AUDITED-DEPARTMENT-BROWSER-CERT
// AUTHORITY BOUNDARY: Isolated browser reads only, no business grants
// TENANT POSTURE: Exact ephemeral synthetic tenant
// FAIL-CLOSED POSTURE: Missing UI, contrast, isolation or browser error fails
// FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively
// END OF WILSY OS SOVEREIGN ARTIFACT
