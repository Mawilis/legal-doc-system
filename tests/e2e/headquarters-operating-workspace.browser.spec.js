/**
 * FINANCIAL AUTHORITY BOUNDARY: No financial execution; Kennel EOS remains exclusive.
 * TITLE: WILSY OS Headquarters in-view operating workspace browser certificate
 * VERSION: v1.18.2-HQ-VIEWPORT-SCREENSHOT-EVIDENCE
 * AUTHORITY: Disposable browser evidence only; EOS owns all business truth.
 * EPITOME: Compare desktop/mobile Headquarters density and execute a real
 *          source-owned work command without leaving its operating workspace.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/e2e/headquarters-operating-workspace.browser.spec.js
 * COLLABORATION / OWNERSHIP: Existing browser runner/fixture, App, Headquarters,
 *                            canonical Operations registry and scoped verifier.
 * CERTIFICATION / UPDATE DATE: 2026-12-29
 * CHANGELOG: v1.18.2-HQ-VIEWPORT-SCREENSHOT-EVIDENCE restores MW-T12 headquarters, AI companion, record and readback PNG evidence at each verified viewport state.
 * CHANGELOG: v1.18.1-HQ-EVIDENCE-SCHEMA emits viewport, disposable fixture, non-Founder/MFA posture and browser error names in network evidence, and retains the authenticated My Work readback entry beyond the bounded network sample for MW-T12 validation.
 * CHANGELOG: v1.18.0-HQ-FILTER-RESTORE-DISMISSAL dismisses the intentionally opened search filter with Escape after restoring the queue, asserts closed state and reports the actual viewport width in click diagnostics.
 * CHANGELOG: v1.17.0-HQ-FILTER-POPOVER-ACTIONABILITY records source-select, filter-panel and parent geometry at 1440px, asserts zero row overlap and requires the row itself or its child to receive the click.
 * CHANGELOG: v1.16.0-CURRENT-OVERVIEW-REPORTING-TRUTH proves real synthetic paying tenant sees only its own Engineering delivery, never WILSY internal catalogue, CI commands or release authority, and enforces computed foreground contrast.
 * CHANGELOG: v1.16.0-CURRENT-OVERVIEW-REPORTING-TRUTH certifies actual task-first Headquarters heading instead of obsolete WILSY Headquarters page title, preserving all four viewport and Legal capacity assertions.
 * CHANGELOG: v1.16.0-CURRENT-OVERVIEW-REPORTING-TRUTH certifies eight current independently reauthorizing operating-workspace links with no retired placeholder count.
 * CHANGELOG: v1.16.0-CURRENT-OVERVIEW-REPORTING-TRUTH follows the actual Create or delegate work action into source-owned Operations execution without changing replay, readback or tenant denial checks.
 * CHANGELOG: v1.16.0-CURRENT-OVERVIEW-REPORTING-TRUTH asserts current Headquarters independently unauthorized company revenue and analytics state without mistaking separate Reports page text for overview.
 * HISTORICAL CHANGELOG: v1.15.0-CURRENT-WORK-CREATE-ACTION-CERT verified renamed work creation action.
 * HISTORICAL CHANGELOG: v1.14.0-ACTUAL-EIGHT-OPERATING-SOURCE-CERT checks eight source-rechecking module links.
 * HISTORICAL CHANGELOG: v1.13.0-TASK-FIRST-HQ-AUTHENTICATED-HEADING checks current task-first heading.
 * HISTORICAL CHANGELOG: v1.12.0-ENGINEERING-PAID-TENANT-BROWSER-BOUNDARY isolates internal engineering lab.
 * HISTORICAL CHANGELOG: v1.11.0-ENGINEERING-AUTHENTICATED-BROWSER-UX introduced browser computed-contrast verification.
 * HISTORICAL CHANGELOG: v1.10.0-CONDITIONAL-WIDE-VIEWPORT-SCROLL-CERT verifies independent viewport scrolling.
 * CHANGELOG: v1.16.0-CURRENT-OVERVIEW-REPORTING-TRUTH requires
 *          independently working scroll rails when content overflows,
 *          but permits verified no-overflow at 1760x1000; checks
 *          both the content and navigation scroll semantics without
 *          weakening layout, work command or persistence certification.
 * CHANGELOG: v1.9.0-GOVERNED-WORK-DETAIL-HANDOFF-CERT verifies
 *          Headquarters selection opens the canonical My Work details
 *          with source-owned completion, preserved AI draft, exact
 *          EOS readback and tenant isolation; DENIED is a valid
 *          Projects source state and never synthetic verified data.
 * CHANGELOG: v1.8.0-SOURCE-STATE-KPI-SEMANTICS-CERT verifies inert
 *          performance/reporting source panels and real source-state-bound
 *          KPI navigation, rather than requiring a removed placeholder class.
 *          All authenticated lifecycle and layout tests remain unchanged.
 * CHANGELOG: v1.7.0-COMPUTED-HQ-COLUMN-CERT proves desktop navigation can collapse/reopen while preserving independent scroll rails and the closed-by-default mobile menu.
 * CHANGELOG: v1.5.0-BOUNDED-HQ-SCROLL-CERT verifies viewport-bounded workspace scrolling, a separately scrollable desktop sidebar, a closed-by-default mobile menu, and collapsed nested groups, while retaining independent columns and source-owned lifecycle gates.
 * CHANGELOG: v1.4.0-INDEPENDENT-HQ-COLUMN-CERT verifies independently stacked work/performance, organisation/department, and calendar/report/action columns while retaining responsive widths, honest source states, and authenticated lifecycle gates.
 * CHANGELOG: v1.3.0-RESPONSIVE-HQ-GRID-CERT certifies desktop 12-column, tablet two-column and mobile single-column home composition, honest source states, work priority, and overflow at 1440, 1024 and 390 pixels. Existing authenticated source-owned create/read/complete gates remain.
 * CHANGELOG: v1.2.0-ENTERPRISE-MOVABLE-AI-WORK-CERT verifies the preserved corporate square identity, movable AI
 * companion, retained workspace drafts and responsive visual hierarchy while
 * preserving all real Operations commands and durable readback gates.
 * CHANGELOG: v1.1.0-OFFICIAL-SQUARE-BRAND-WORK-CERT verifies the approved vivid square
 * asset and 64px header mark, with unchanged source-command and tenant gates.
 * CHANGELOG: v1.0.2-RESTORED-FOUNDER-SUPPLIED-LOGO-CERT requires the selected square navy logo
 * and preserves every source-work and customer Legal capacity assertion.
 * CHANGELOG: v1.0.1-FOUNDER-SQUARE-LOGO-CERT requires the supplied square navy logo and retains all source-owned command, layout and durable readback gates.
 *            v1.0.0-DISPOSABLE-HEADQUARTERS-OPERATING-LOOP proves real UI create,
 *            idempotent replay, Headquarters record selection/completion,
 *            fresh aggregate readback, foreign-tenant denial and responsive UI.
 * COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
 * SECURITY / PRIVACY POSTURE: Synthetic fixture identities only; no credentials,
 *                             bearer values or personal records enter evidence.
 * TENANT BOUNDARY: One UUID-owned disposable tenant; foreign scope is denied.
 * AUTHORITY BOUNDARY: Fixture session evidence is never human Founder/MFA acceptance.
 * FINANCIAL AUTHORITY BOUNDARY: No financial command; Kennel EOS exclusively.
 */
import fs from 'node:fs';
import { execFileSync } from 'node:child_process';
import path from 'node:path';
import { randomUUID } from 'node:crypto';
import { expect, test } from '@playwright/test';

const state = JSON.parse(fs.readFileSync(process.env.BROWSER_CERT_STATE, 'utf8'));
if (!/^wilsy_l8_8m_r3_[a-zA-Z0-9_-]+$/.test(state.database_name || '')) {
  throw new Error('HEADQUARTERS_DISPOSABLE_DATABASE_REQUIRED');
}
const evidence = process.env.WILSY_HEADQUARTERS_EVIDENCE_DIR;
if (!evidence) throw new Error('HEADQUARTERS_EVIDENCE_DIRECTORY_REQUIRED');
fs.mkdirSync(evidence, { recursive: true, mode: 0o700 });

test.use({ video: 'off', trace: process.env.WILSY_HQ_TRACE === 'on' ? 'retain-on-failure' : 'off' });
const requestedViewports = (process.env.WILSY_HQ_VIEWPORTS || '').split(',').map(value => value.trim()).filter(Boolean);
const allViewports = [{ width: 1440, height: 900 }, { width: 1760, height: 1000 }, { width: 1024, height: 900 }, { width: 390, height: 844 }];
const selectedViewports = requestedViewports.length
  ? requestedViewports.map(value => allViewports.find(viewport => String(viewport.width) === value))
  : allViewports;
if (selectedViewports.some(viewport => !viewport)) {
  throw new Error('HEADQUARTERS_VIEWPORT_SELECTION_INVALID');
}
const hqJourneyTest = process.env.WILSY_HQ_JOURNEY_ONLY === '1' ? test.only : test;
for (const [viewportIndex, viewport] of selectedViewports.entries()) {
  hqJourneyTest(`Headquarters executes real in-view work at ${viewport.width}px run ${viewportIndex + 1}`, async ({ browser }, testInfo) => {
    // The 390px journey exercises the same durable source workflow through
    // the mobile navigation and record-detail surfaces, which take longer
    // than the read-only desktop geometry checks.
    test.setTimeout(viewport.width < 768 ? 150000 : 90000);
    const t0 = Date.now();
    const step = (name) => console.log(`[HQ-STEP] ${viewport.width} ${Date.now() - t0}ms ${name}`);
    const actor = state.actors.tenant_owner;
    const context = await browser.newContext({ viewport, timezoneId: 'Africa/Johannesburg' });
    const page = await context.newPage();
    const errors = [];
    const network = [];
    const pending = new Map();
    page.on('pageerror', (error) => errors.push({ name: error.name, message: error.message, at_ms: Date.now() - t0 }));
    const failedRequests = [];
    let networkTotal = 0;
    let failedTotal = 0;
    page.on('request', (request) => {
      const url = new URL(request.url());
      pending.set(request, { method: request.method(), path: url.pathname, started_ms: Date.now() - t0 });
    });
    page.on('requestfinished', (request) => pending.delete(request));
    page.on('requestfailed', (request) => {
      const started = pending.get(request) || { method: request.method(), path: new URL(request.url()).pathname, started_ms: Date.now() - t0 };
      failedTotal += 1;
      failedRequests.push({
        method: started.method, path: started.path, status: null,
        duration_ms: Math.max(0, Date.now() - t0 - started.started_ms),
      });
      pending.delete(request);
    });
    page.on('response', (response) => {
      const request = response.request();
      const started = pending.get(request);
      const url = new URL(response.url());
      networkTotal += 1;
      network.push({
        method: request.method(), path: url.pathname, status: response.status(),
        duration_ms: Math.max(0, Date.now() - t0 - (started?.started_ms ?? Date.now() - t0)),
      });
    });
    const headers = { Authorization: `Bearer ${actor.access_token}`, 'X-Tenant-ID': state.tenant_id };
    const title = `Headquarters source work hq-browser-${randomUUID()}`;
    let createdWorkItemId = null;
    step(`start title=${title}`);
    const sourcePath = '/api/tenant-modules/operations/workspace/work-items';
    const openHeadquarters = async () => {
      const menu = page.getByRole('button', { name: 'WILSY Headquarters', exact: true });
      if (await menu.isVisible()) await menu.click({ timeout: 15000 });
      await page.getByRole('navigation', { name: 'Headquarters navigation' })
        .getByRole('button', { name: 'Headquarters', exact: true }).click({ timeout: 15000 });
    };
    try {
      await page.addInitScript(({ token }) => {
        localStorage.setItem('wilsy_auth_token', token);
        localStorage.setItem('token', token);
      }, { token: actor.access_token });
      await page.goto('/');
      await expect(page.getByRole('heading', { name: 'Your next action', exact: true })).toBeVisible();
      await expect(page.locator('.hq-work')).toBeVisible();
      await expect(page.locator('.hq-work')).not.toContainText('Loading the authorized My Work projection');
      step('hq_loaded');
      await page.screenshot({ path: path.join(evidence, `headquarters-${viewport.width}.png`), animations: 'disabled' });
      // The reporting disclosure is intentionally progressive and may be collapsed.
      // Certify the fail-closed content in its mounted source panel, not viewport visibility.
      const performance = page.locator('.hq-performance');
      await expect(performance).toContainText('Financial performance source unavailable');
      await expect(performance).toContainText('Revenue, customer growth and uptime are not inferred from work records.');
      await expect(page.locator('.hq-department-pending[aria-disabled="true"]')).toHaveCount(0);
      await expect(page.locator('.hq-department-grid > *')).toHaveCount(8);
      await expect(page.locator('.hq-department-grid > button')).toHaveCount(8);
      // The panel is unavailable for financial metrics, but it may expose
      // verified execution-workload source links that navigate to My Work.
      // Permit only those explicitly classified source links; reject any other action.
      await expect(page.locator('.hq-performance')).toHaveAttribute('data-source-state', 'UNAVAILABLE');
      await expect(page.locator('.hq-performance button:not(.hq-workload-source-link)')).toHaveCount(0);
      expect(await page.locator('.hq-performance .hq-workload-source-link').evaluateAll((links) =>
        links.every((link) => /open .* source-owned tasks in My Work/.test(link.getAttribute('aria-label') || ''))
      )).toBe(true);
      // Workforce execution is a progressive disclosure and is collapsed on entry.
      // Its child actions are intentionally not mounted until the user expands it.
      // Reporting truth is certified above by the always-mounted performance panel.
      await expect(page.locator('.hq-kpis > button.hq-kpi')).toHaveCount(4);
      await expect(page.locator('.hq-kpis > button.hq-kpi').nth(1)).toHaveAttribute('data-source-state', /^(LOADING|READY|UNAVAILABLE|DENIED)$/);
      const navigation = page.getByRole('navigation', { name: 'Headquarters navigation' });
      expect(await navigation.locator('.hq-nav-group-toggle').evaluateAll((buttons) =>
        buttons.every((button) => button.getAttribute('aria-expanded') === 'false'))).toBe(true);
      if (viewport.width < 768) {
        await expect(page.getByRole('button', { name: 'WILSY Headquarters' })).toHaveAttribute('aria-expanded', 'false');
        await page.getByRole('button', { name: 'WILSY Headquarters' }).click({ timeout: 15000 });
        await expect(navigation).toBeVisible();
      }
      const groupToggles = await navigation.locator('.hq-nav-group-toggle').all();
      for (const toggle of groupToggles) await toggle.click({ timeout: 15000 });
      const scrollProof = await page.evaluate((mobile) => {
        const content = document.querySelector('.hq-content');
        const sideRail = document.querySelector('.hq-sidebar');
        const scrollable = mobile ? document.querySelector('.hq-nav') : sideRail;
        const contentCanScroll = content.scrollHeight > content.clientHeight;
        const navigationCanScroll = scrollable.scrollHeight > scrollable.clientHeight;
        if (contentCanScroll) content.scrollTop = content.scrollHeight;
        if (navigationCanScroll) scrollable.scrollTop = scrollable.scrollHeight;
        const result = {
          contentOverflowY: getComputedStyle(content).overflowY,
          navigationOverflowY: getComputedStyle(scrollable).overflowY,
          contentCanScroll,
          navigationCanScroll,
          contentScrollTop: content.scrollTop,
          navigationScrollTop: scrollable.scrollTop,
        };
        content.scrollTop = 0;
        scrollable.scrollTop = 0;
        return result;
      }, viewport.width < 768);
      expect(scrollProof.contentOverflowY).toBe('auto');
      expect(scrollProof.navigationOverflowY).toBe('auto');
      // At 1760x1000 the whole content column may fit without overflow.
      // When an independent rail overflows, scrolling MUST work.
      // When it fits, the absence of scroll is correct, not a failed layout.
      if (scrollProof.contentCanScroll) {
        expect(scrollProof.contentScrollTop).toBeGreaterThan(0);
      } else {
        expect(scrollProof.contentScrollTop).toBe(0);
      }
      if (scrollProof.navigationCanScroll) {
        expect(scrollProof.navigationScrollTop).toBeGreaterThan(0);
      } else {
        expect(scrollProof.navigationScrollTop).toBe(0);
      }
      for (const toggle of groupToggles) await toggle.click({ timeout: 15000 });
      if (viewport.width < 768) await page.getByRole('button', { name: 'WILSY Headquarters' }).click({ timeout: 15000 });
      else {
        await page.getByRole('button', { name: 'Collapse Headquarters navigation' }).click({ timeout: 15000 });
        await expect(navigation).toBeHidden();
        await page.getByRole('button', { name: 'Open Headquarters navigation' }).click({ timeout: 15000 });
        await expect(navigation).toBeVisible();
      }
      const layout = await page.evaluate(() => {
        const rect = (selector) => {
          const { x, y, width, height } = document.querySelector(selector).getBoundingClientRect();
          return { x, y, width, height };
        };
        return {
          columns: getComputedStyle(document.querySelector('.hq-overview')).gridTemplateColumns.split(' ').length,
          viewport: document.documentElement.clientWidth,
          document: document.documentElement.scrollWidth,
          hero: rect('.hq-hero'), glance: rect('.hq-glance'), kpis: rect('.hq-kpis'),
          work: rect('.hq-work'),
          execution: rect('[data-hq-disclosure="execution-workload"]'),
          organisation: rect('[data-hq-disclosure="organisation"]'),
          departments: rect('[data-hq-disclosure="workspaces"]'),
          calendarDisclosure: rect('[data-hq-disclosure="calendar"]'),
          workforceDisclosure: rect('[data-hq-disclosure="workforce-execution"]'),
          release: rect('[data-hq-disclosure="runtime"]'),
          strategy: rect('[data-hq-disclosure="source-coverage"]'),
          actions: rect('[data-hq-disclosure="quick-actions"]'),
        };
      });
      expect(layout.document).toBeLessThanOrEqual(layout.viewport + 1);
      if (viewport.width >= 1200) {
        expect(layout.columns).toBe(12);
        expect(Math.abs(layout.hero.y - layout.glance.y)).toBeLessThanOrEqual(1);
        expect(layout.kpis.width).toBeGreaterThan(layout.hero.width + 10);
      } else if (viewport.width >= 768) {
        expect(layout.columns).toBe(2);
      } else {
        expect(layout.columns).toBe(1);
        expect(layout.hero.y).toBeLessThan(layout.work.y);
        expect(layout.glance.y).toBeLessThan(layout.kpis.y);
        expect(layout.kpis.y).toBeLessThan(layout.work.y);
      }
      if (viewport.width >= 768) {
        // Evolved operating canvas: My Work owns the full row, secondary
        // disclosures pair beneath it, Source coverage closes full width.
        expect(layout.actions.y + layout.actions.height).toBeLessThanOrEqual(layout.work.y + 1);
        expect(layout.execution.y).toBeGreaterThanOrEqual(layout.work.y + layout.work.height - 1);
        expect(Math.abs(layout.execution.y - layout.organisation.y)).toBeLessThanOrEqual(1);
        expect(layout.execution.x).toBeLessThan(layout.organisation.x);
        expect(Math.abs(layout.execution.width - layout.organisation.width)).toBeLessThanOrEqual(2);
        expect(Math.abs(layout.departments.y - layout.calendarDisclosure.y)).toBeLessThanOrEqual(1);
        expect(layout.departments.x).toBeLessThan(layout.calendarDisclosure.x);
        expect(layout.departments.y).toBeGreaterThanOrEqual(layout.execution.y + layout.execution.height - 1);
        expect(Math.abs(layout.workforceDisclosure.y - layout.release.y)).toBeLessThanOrEqual(1);
        expect(layout.workforceDisclosure.x).toBeLessThan(layout.release.x);
        expect(layout.workforceDisclosure.y).toBeGreaterThanOrEqual(layout.departments.y + layout.departments.height - 1);
        expect(layout.strategy.y).toBeGreaterThanOrEqual(layout.workforceDisclosure.y + layout.workforceDisclosure.height - 1);
        expect(Math.abs(layout.strategy.width - layout.work.width)).toBeLessThanOrEqual(2);
        expect(Math.abs(layout.strategy.x - layout.work.x)).toBeLessThanOrEqual(1);
      } else {
        const stacked = [layout.work, layout.execution, layout.organisation, layout.departments,
          layout.strategy, layout.calendarDisclosure, layout.workforceDisclosure, layout.release];
        for (let index = 1; index < stacked.length; index += 1) {
          expect(stacked[index].y).toBeGreaterThanOrEqual(stacked[index - 1].y + stacked[index - 1].height - 1);
          expect(Math.abs(stacked[index].x - layout.work.x)).toBeLessThanOrEqual(1);
          expect(Math.abs(stacked[index].width - layout.work.width)).toBeLessThanOrEqual(2);
        }
        expect(layout.work.width).toBeLessThanOrEqual(layout.viewport);
      }
      const brand = page.getByAltText('WILSY OS logo');
      await expect(brand).toHaveAttribute('src', '/brand/wilsy-os-official.png');
      const brandBox = await brand.boundingBox(); expect(brandBox.width).toBe(viewport.width >= 768 ? 64 : 56); expect(brandBox.height).toBe(viewport.width >= 768 ? 64 : 56);
      expect(await brand.evaluate((image) => image.complete && image.naturalWidth > 0)).toBe(true);
      expect(await page.locator('[data-eos-controller-product-navigation]').evaluateAll((nodes) =>
        nodes.every((node) => Boolean(node.closest('.hq-sidebar'))))).toBe(true);
      const companion = page.locator('[data-wilsy-intelligence-dock]');
      const move = page.getByRole('button', { name: 'Move WILSY OS AI', exact: true });
      const originalAI = await companion.boundingBox();
      await move.focus(); await page.keyboard.press('ArrowLeft');
      const movedAI = await companion.boundingBox(); expect(movedAI.x).toBeLessThan(originalAI.x);
      await page.keyboard.press('Home');
      const handle = await move.boundingBox();
      await page.mouse.move(handle.x + handle.width / 2, handle.y + handle.height / 2);
      await page.mouse.down(); await page.mouse.move(42, 130, { steps: 10 }); await page.mouse.up();
      const draggedAI = await companion.boundingBox();
      expect(draggedAI.x).toBeGreaterThanOrEqual(12); expect(draggedAI.y).toBeGreaterThanOrEqual(84);
      expect(draggedAI.y).toBeLessThan(originalAI.y);
      await move.focus(); await page.keyboard.press('Home');
      await page.getByTitle('Minimize AI launcher', { exact: true }).click({ timeout: 15000 });
      await expect(companion).toHaveAttribute('data-ai-layout', 'MINIMIZED');
      const miniAI = await companion.boundingBox(); expect(miniAI.width).toBeLessThan(originalAI.width);
      await page.locator('.hq-quick-actions').getByRole('button', { name: 'Create or delegate work', exact: true }).click({ timeout: 15000 });
      step('quick_action_open');
      const operations = page.getByRole('main', { name: 'Operations OS' });
      await expect(operations).toBeVisible();
      await operations.getByRole('textbox', { name: 'Action title' }).fill(title);
      await operations.getByRole('combobox', { name: 'Priority' }).selectOption('HIGH');
      step('create_filled');
      const postStarted = Date.now();
      const [created] = await Promise.all([
        page.waitForResponse((response) => new URL(response.url()).pathname === sourcePath && response.request().method() === 'POST'),
        operations.getByRole('button', { name: 'Create action', exact: true }).click({ timeout: 15000 }),
      ]);
      step(`post_response_${created.status()} duration=${Date.now() - postStarted}ms`);
      expect(created.status()).toBe(201);
      const item = await created.json();
      createdWorkItemId = item.work_item_id;
      step(`created_record title=${title} id=${createdWorkItemId}`);
      const command = created.request().postDataJSON();
      const key = (await created.request().allHeaders())['idempotency-key'];
      expect(key).toMatch(/^[a-f0-9-]{36}$/i);
      const replay = await context.request.post(sourcePath, { headers: { ...headers, 'Idempotency-Key': key }, data: command });
      expect(replay.status()).toBe(201);
      expect((await replay.json()).work_item_id).toBe(item.work_item_id);
      const divergent = await context.request.post(sourcePath, { headers: { ...headers, 'Idempotency-Key': key }, data: { ...command, title: title + ' divergent' } });
      expect(divergent.status()).toBe(409);
      await openHeadquarters();
      step('back_to_hq');
      const row = page.getByRole('button', { name: 'Open authorized record: ' + title, exact: true });
      const locatedCount = await row.count();
      step(`record_located count=${locatedCount}`);
      await expect(row).toBeVisible();
      await page.getByRole('button', { name: 'Open workspace navigation', exact: true }).click({ timeout: 15000 });
      const sourceSearch = page.getByRole('searchbox', { name: 'Search headquarters work' });
      await expect(sourceSearch).toBeFocused();
      await sourceSearch.fill('No matching authorized record in this fixture');
      await expect(row).toHaveCount(0);
      // Zero matching rows is the stable empty-filter contract; copy is not contractual.
      await sourceSearch.fill('');
      const restoredCount = await row.count();
      step(`nav_search_done restored_record_count=${restoredCount}`);
      await expect(row).toBeVisible();
      // The navigation shortcut intentionally opened the filter disclosure to focus Search.
      // Restore the queue, then dismiss the disclosure as a real user would before row action.
      await page.keyboard.press('Escape');
      const filterMenu = page.locator('.hq-work-filter-menu');
      await expect.poll(() => filterMenu.evaluate((element) => element.open)).toBe(false);
      step('filter_disclosure_closed_after_search_restore');
      const before = await context.request.get('/api/my-work', { headers });
      expect(before.status()).toBe(200);
      const beforeProjection = await before.json();
      expect(beforeProjection.items.some((work) => work.source_key === 'OPERATIONS:' + item.work_item_id)).toBe(true);
      const dimensions = await page.evaluate(() => ({ viewport: document.documentElement.clientWidth, document: document.documentElement.scrollWidth }));
      expect(dimensions.document).toBeLessThanOrEqual(dimensions.viewport + 1);
      if (viewport.width === 1440) {
        const queue = await page.locator('.hq-work').boundingBox();
        expect(queue).not.toBeNull();
        // Quick Actions and the executive indicators are intentionally promoted
        // above the operating columns; do not impose the superseded y<400 layout.
        expect(queue.y).toBeGreaterThanOrEqual(0);
        expect(queue.y).toBeLessThan(viewport.height);
        expect(queue.y + queue.height).toBeLessThan(viewport.height);
      }
      await expect(page.locator('.hq-glance h2')).toHaveCSS('color', 'rgb(16, 30, 66)');
      await expect(page.locator('.hq-kpi strong').first()).toHaveCSS('color', 'rgb(16, 30, 66)');
      await expect(row.locator('strong')).toHaveCSS('color', 'rgb(16, 30, 66)');
      const dock = page.getByTitle('Open Wilsy OS Intelligence Dock', { exact: true });
      await expect(dock).toBeVisible();
      const dockBox = await dock.boundingBox();
      const refreshBox = await page.getByRole('button', { name: 'Refresh snapshot', exact: true }).boundingBox();
      const overlapWidth = Math.max(0, Math.min(dockBox.x + dockBox.width, refreshBox.x + refreshBox.width) - Math.max(dockBox.x, refreshBox.x));
      const overlapHeight = Math.max(0, Math.min(dockBox.y + dockBox.height, refreshBox.y + refreshBox.height) - Math.max(dockBox.y, refreshBox.y));
      expect(overlapWidth * overlapHeight).toBe(0);
      step(`dock_checked overlap=${overlapWidth * overlapHeight}`);
      const preOpenCount = await row.count();
      step(`record_open_click count=${preOpenCount}`);
      const probeFirst = await row.boundingBox();
      await page.waitForTimeout(500);
      const probeSecond = await row.boundingBox();
      const clickProbe = await row.evaluate((element, boxes) => {
        const box = element.getBoundingClientRect();
        const centerX = box.left + box.width / 2;
        const centerY = box.top + box.height / 2;
        const hit = document.elementFromPoint(centerX, centerY);
        const style = getComputedStyle(element);
        const classify = (node) => {
          if (!node) return 'none';
          if (element === node) return 'row';
          if (element.contains(node)) return 'row-child';
          if (node.closest('[data-ai-layout], .hq-ai-dock, [role="dialog"], [aria-modal="true"]')) return 'dock-or-modal';
          if (node.closest('.hq-sidebar, header, nav')) return 'header-or-navigation';
          return 'other-overlay-or-page-element';
        };
        const select = document.querySelector('select[aria-label="Filter Headquarters work by source"]');
        const panel = select?.closest('.hq-work-filter-panel');
        const menu = select?.closest('.hq-work-filter-menu');
        const selectRect = select?.getBoundingClientRect();
        const panelRect = panel?.getBoundingClientRect();
        const menuRect = menu?.getBoundingClientRect();
        const selectStyle = select ? getComputedStyle(select) : null;
        const effectivelyVisible = Boolean(select && (
          typeof select.checkVisibility === 'function'
            ? select.checkVisibility({ checkOpacity: true, checkVisibilityCSS: true })
            : select.getClientRects().length > 0
        ));
        const ancestorChain = [];
        for (let node = select; node && node.nodeType === Node.ELEMENT_NODE; node = node.parentElement) {
          const style = getComputedStyle(node);
          ancestorChain.push({
            tag: node.tagName, className: typeof node.className === 'string' ? node.className : '',
            display: style.display, visibility: style.visibility, opacity: style.opacity,
            pointerEvents: style.pointerEvents, inert: Boolean(node.inert),
            hidden: Boolean(node.hidden), open: node instanceof HTMLDetailsElement ? node.open : null,
          });
        }
        const isKeyboardFocusable = (node) => Boolean(node && !node.disabled
          && node.tabIndex >= 0
          && !node.closest('[inert], [hidden], details:not([open])'));
        const savedDrafts = [...document.querySelectorAll('.hq-work-filter-panel button')]
          .find((button) => button.textContent?.trim().startsWith('Saved drafts')) || null;
        const overlapArea = effectivelyVisible && selectRect
          ? Math.max(0, Math.min(box.right, selectRect.right) - Math.max(box.left, selectRect.left))
            * Math.max(0, Math.min(box.bottom, selectRect.bottom) - Math.max(box.top, selectRect.top))
          : 0;
        const rect = (value) => value ? { x: value.x, y: value.y, width: value.width, height: value.height } : null;
        return {
          viewport: { width: innerWidth, height: innerHeight },
          box: { x: box.x, y: box.y, width: box.width, height: box.height },
          filter: {
            label: select?.parentElement?.innerText?.trim() || null,
            selectClass: select?.className || '',
            parentTag: select?.parentElement?.tagName || null,
            parentClass: select?.parentElement?.className || '',
            selectBox: rect(selectRect), panelBox: rect(panelRect), menuBox: rect(menuRect),
            menuOpen: menu?.open ?? false, effectivelyVisible,
            keyboardFocusable: {
              sourceSelect: isKeyboardFocusable(select),
              savedDraftsButton: isKeyboardFocusable(savedDrafts),
            },
            ancestorChain,
            display: selectStyle?.display || null, position: selectStyle?.position || null,
            zIndex: selectStyle?.zIndex || null, width: selectStyle?.width || null,
            height: selectStyle?.height || null, opacity: selectStyle?.opacity || null,
            pointerEvents: selectStyle?.pointerEvents || null, visibility: selectStyle?.visibility || null,
            overlapArea,
          },
          scroll: { x: scrollX, y: scrollY },
          hit: {
            tag: hit?.tagName || null, class: typeof hit?.className === 'string' ? hit.className : '',
            id: hit?.id || '', text: (hit?.innerText || hit?.textContent || '').trim().slice(0, 100),
            relation: classify(hit),
          },
          pointerEvents: style.pointerEvents, visibility: style.visibility,
          opacity: style.opacity, zIndex: style.zIndex,
          animation: style.animationName,
          delta: boxes.first && boxes.second ? {
            x: boxes.second.x - boxes.first.x, y: boxes.second.y - boxes.first.y,
            width: boxes.second.width - boxes.first.width, height: boxes.second.height - boxes.first.height,
          } : null,
        };
      }, { first: probeFirst, second: probeSecond });
      console.log(`[HQ-CLICK-PROBE] viewport=${viewport.width} box=${JSON.stringify(clickProbe.box)} hit=${JSON.stringify(clickProbe.hit)} pointerEvents=${clickProbe.pointerEvents} delta=${JSON.stringify(clickProbe.delta)} details=${JSON.stringify({ viewport: clickProbe.viewport, scroll: clickProbe.scroll, visibility: clickProbe.visibility, opacity: clickProbe.opacity, zIndex: clickProbe.zIndex, animation: clickProbe.animation, filter: clickProbe.filter })}`);
      try {
        await page.screenshot({
          path: path.join(evidence, `headquarters-${viewport.width}-before-record-click.jpeg`),
          type: 'jpeg', quality: 60, timeout: 5000,
        });
        step('before_record_click_screenshot_written');
      } catch (error) {
        console.error(`[HQ-EVIDENCE] before_click_screenshot_failed reason=${error.message}`);
      }
      expect(clickProbe.filter.menuOpen, 'The source filter disclosure must be closed before row action').toBe(false);
      expect(clickProbe.hit.relation, 'The My Work row or one of its children must receive the center-point hit').toMatch(/^(row|row-child)$/);
      expect(clickProbe.filter.overlapArea, 'A visible source filter must not overlap the My Work row').toBe(0);
      await row.click({ timeout: 15000 });
      await expect(page.getByRole('region', { name: 'Selected authorised work' })).toBeVisible();
      step('record_opened');
      await expect(page.getByRole('heading', { name: title, exact: true })).toBeVisible();
      await page.screenshot({ path: path.join(evidence, `headquarters-${viewport.width}-record.png`), animations: 'disabled' });
      await page.getByRole('textbox', { name: 'Completion note', exact: true }).fill('Headquarters source-owned completion evidence');
      const retainedUrl = page.url();
      await page.getByTitle('Open Wilsy OS Intelligence Dock', { exact: true }).click({ timeout: 15000 });
      const aiPanel = page.getByRole('region', { name: 'WILSY OS AI companion', exact: true });
      await expect(aiPanel).toBeVisible();
      await expect(aiPanel.getByAltText('Wilsy AI neural core')).toHaveAttribute('src', '/brand/wilsy-ai-emblem.svg');
      await page.getByPlaceholder('Ask Wilsy OS…', { exact: true }).fill('Keep my unsent AI draft');
      step('dock_interacted');
      await page.screenshot({ path: path.join(evidence, `headquarters-${viewport.width}-ai-companion.png`), animations: 'disabled' });
      await page.getByTitle('Minimize dock', { exact: true }).click({ timeout: 15000 });
      expect(page.url()).toBe(retainedUrl);
      await expect(page.getByRole('region', { name: 'Selected authorised work' })).toBeVisible();
      await expect(page.getByRole('textbox', { name: 'Completion note', exact: true })).toHaveValue('Headquarters source-owned completion evidence');
      await page.getByTitle('Open Wilsy OS Intelligence Dock', { exact: true }).click({ timeout: 15000 });
      await expect(page.getByPlaceholder('Ask Wilsy OS…', { exact: true })).toHaveValue('Keep my unsent AI draft');
      await aiPanel.press('Escape');
      await expect(companion).toHaveAttribute('data-ai-layout', 'MINIMIZED');
      const completeControl = page.getByRole('button', { name: 'Complete through Operations', exact: true });
      const completeBox = await completeControl.boundingBox();
      expect(completeBox.y).toBeGreaterThanOrEqual(64);
      expect(completeBox.y + completeBox.height).toBeLessThanOrEqual(viewport.height);
      step('completion_prepared');
      await completeControl.click({ timeout: 15000 });
      step('complete_clicked');
      // Canonical My Work closes detail only after EOS completion receipt
      // and fresh authenticated aggregate prove the source item disappeared.
      await expect(page.getByRole('region', { name: 'Selected authorised work' })).toHaveCount(0);
      const after = await context.request.get('/api/my-work', { headers });
      expect(after.status()).toBe(200);
      const afterProjection = await after.json();
      expect(afterProjection.tenant_id).toBe(state.tenant_id);
      expect(afterProjection.principal_id).toBe(actor.principal_id);
      expect(afterProjection.items.some((work) => work.work_item_id === item.work_item_id)).toBe(false);
      expect(afterProjection.summary.active_count).toBe(beforeProjection.summary.active_count - 1);
      step('readback_verified');
      await page.screenshot({ path: path.join(evidence, `headquarters-${viewport.width}-readback.png`), animations: 'disabled' });
      const completionReplay = await context.request.post(sourcePath + '/' + item.work_item_id + '/complete', { headers, data: { completion_note: 'Headquarters source-owned completion evidence' } });
      expect(completionReplay.status()).toBe(200);
      expect((await completionReplay.json()).status).toBe('COMPLETED');
      const foreign = await context.request.get('/api/my-work', { headers: { ...headers, 'X-Tenant-ID': state.foreign_tenant_id } });
      expect(foreign.status()).toBe(403);
      expect(await foreign.text()).not.toContain(title);
      step('tenant_denial_verified');
      await page.getByRole('button', { name: 'WILSY home', exact: true }).click({ timeout: 15000 });
      await expect(page.getByRole('heading', { name: 'Your next action', exact: true })).toBeVisible();
      const menu = page.getByRole('button', { name: 'WILSY Headquarters', exact: true });
      if (await menu.isVisible()) await menu.click({ timeout: 15000 });
      await expect(page.getByRole('navigation', { name: 'Available WILSY OS products' })).toBeVisible();
      if (await menu.isVisible()) await menu.click({ timeout: 15000 });
      step('home_verified');
      expect(errors).toEqual([]);
      step('evidence_written');
    } finally {
      const pendingAll = [...pending.values()].map(item => ({
        method: item.method, path: item.path, status: null,
        duration_ms: Math.max(0, Date.now() - t0 - item.started_ms),
      }));
      const networkSample = network.slice(0, 50);
      const myWorkRead = network.find((item) => item.method === 'GET' && item.path === '/api/my-work' && item.status === 200);
      if (myWorkRead && !networkSample.includes(myWorkRead)) networkSample.push(myWorkRead);
      const networkEvidence = {
        viewport: { width: viewport.width, height: viewport.height },
        fixture: 'DISPOSABLE_SYNTHETIC_SESSION',
        founderMfaAcceptance: false,
        browserErrors: errors.map((error) => error.name),
        network: networkSample, network_total: networkTotal,
        network_truncated: networkTotal > 50,
        failed_requests: failedRequests.slice(0, 50), failed_total: failedTotal,
        failed_truncated: failedTotal > 50,
        pending_requests: pendingAll.slice(0, 50), pending_total: pendingAll.length,
        pending_truncated: pendingAll.length > 50,
      };
      try {
        fs.writeFileSync(path.join(evidence, `headquarters-${viewport.width}-network.json`), JSON.stringify(networkEvidence, null, 2), { mode: 0o600 });
        step(`evidence_network_written network=${networkTotal} failed=${failedTotal} pending=${pendingAll.length}`);
      } catch (error) { console.error(`[HQ-EVIDENCE] network write failed: ${error.message}`); }
      try {
        fs.writeFileSync(path.join(evidence, `headquarters-${viewport.width}-errors.json`), JSON.stringify({
          errors, title, created_work_item_id: createdWorkItemId,
          failed_requests: failedRequests.slice(0, 50), failed_total: failedTotal, failed_truncated: failedTotal > 50,
          pending_requests: pendingAll.slice(0, 50), pending_total: pendingAll.length, pending_truncated: pendingAll.length > 50,
        }, null, 2), { mode: 0o600 });
      } catch (error) { console.error(`[HQ-EVIDENCE] errors write failed: ${error.message}`); }
      if (testInfo.status !== testInfo.expectedStatus) {
        try {
          await page.screenshot({
            path: path.join(evidence, 'test-failed-1-1440.jpeg'),
            type: 'jpeg', quality: 60, timeout: 5000,
          });
        } catch (error) { console.error(`[HQ-EVIDENCE] screenshot_failed reason=${error.message}`); }
      }
      await context.close().catch((error) => console.error(`[HQ-CLEANUP] context.close failed: ${error.message}`));
    }
  });
}


test('HEADQUARTERS_AUTHENTICATED_1440_VISUAL_ACCEPTANCE captures the fully hydrated approved overview', async ({ browser }) => {
  const actor = state.actors.tenant_owner;
  const context = await browser.newContext({
    viewport: { width: 1440, height: 1000 },
    deviceScaleFactor: 1,
    timezoneId: 'Africa/Johannesburg',
  });
  const page = await context.newPage();
  const errors = [];
  const writes = [];
  let myWorkReadStatus = null;
  page.on('pageerror', (error) => errors.push(error.name));
  page.on('request', (request) => {
    if (['POST', 'PUT', 'PATCH', 'DELETE'].includes(request.method())) {
      writes.push(new URL(request.url()).pathname);
    }
  });
  page.on('response', (response) => {
    if (new URL(response.url()).pathname === '/api/my-work') {
      myWorkReadStatus = response.status();
    }
  });
  const commitSha = process.env.GITHUB_SHA
    || execFileSync('git', ['rev-parse', 'HEAD'], { encoding: 'utf8' }).trim();
  if (!/^[a-f0-9]{40}$/i.test(commitSha)) throw new Error('HEADQUARTERS_EXACT_COMMIT_SHA_REQUIRED');
  const screenshotPath = path.join(evidence, `headquarters-approved-layout-1440-${commitSha}.jpeg`);
  const metadataPath = path.join(evidence, `headquarters-approved-layout-1440-${commitSha}.json`);
  try {
    await page.addInitScript(({ token }) => {
      localStorage.setItem('wilsy_auth_token', token);
      localStorage.setItem('token', token);
    }, { token: actor.access_token });
    await page.goto('/headquarters');
    await expect(page.getByRole('heading', { name: 'Your next action', exact: true })).toBeVisible();

    // The real authenticated EOS projection must finish before layout is judged.
    const work = page.locator('.hq-work');
    await expect(work).toBeVisible();
    await expect(work).not.toContainText('Loading the authorized My Work projection');
    await expect(work.locator('.hq-work-list')).toBeVisible({ timeout: 30000 });
    await expect(work.locator('.hq-work-status[role="alert"]')).toHaveCount(0);
    await expect.poll(() => myWorkReadStatus, {
      message: 'Authenticated /api/my-work projection must complete successfully before capture',
      timeout: 30000,
    }).toBe(200);
    // The separate People workforce aggregate must also leave its loading state.
    const organisation = page.locator('.hq-organisation');
    await expect(organisation).toContainText(/Checking exact-tenant active workforce aggregate|Verified active employees|People data unavailable|Authentication required|Access denied|Unavailable|Not yet verified/, { timeout: 30000 });
    await expect(organisation).not.toContainText('Checking exact-tenant active workforce aggregate', { timeout: 30000 });
    await expect(page.getByText(/Hydrating people operating ledger/i)).toHaveCount(0);

    const quickActions = page.locator('section[data-hq-disclosure="quick-actions"]');
    await expect(quickActions).toBeVisible();
    await expect(quickActions.getByRole('button', { name: /Quick actions/i })).toHaveAttribute('aria-expanded', 'true');
    const quickActionsPanel = quickActions.locator('.hq-quick-actions-panel');
    await expect(quickActionsPanel).toBeVisible();
    await expect(quickActionsPanel.locator('.hq-quick-actions button')).toHaveCount(4);
    await expect(quickActionsPanel.getByRole('button', { name: 'Review headcount', exact: true })).toBeVisible();
    await expect(quickActionsPanel.getByRole('button', { name: 'Create or delegate work', exact: true })).toBeVisible();
    await expect(quickActionsPanel.getByRole('button', { name: 'View more', exact: true })).toBeVisible();

    const kpis = page.locator('.hq-kpis');
    const operatingGrid = page.locator('.hq-operating-grid[data-hq-layout="explicit-column-stacks"]');
    await expect(kpis).toBeVisible();
    await expect(operatingGrid).toBeVisible();
    const actionsBox = await quickActions.boundingBox();
    const kpisBox = await kpis.boundingBox();
    const gridBox = await operatingGrid.boundingBox();
    expect(actionsBox, 'Quick Actions must have measurable rendered geometry').not.toBeNull();
    expect(kpisBox, 'Executive indicators must have measurable rendered geometry').not.toBeNull();
    expect(gridBox, 'Operating canvas must have measurable rendered geometry').not.toBeNull();
    expect(actionsBox.y).toBeGreaterThanOrEqual(kpisBox.y + kpisBox.height - 1);
    expect(gridBox.y).toBeGreaterThanOrEqual(actionsBox.y + actionsBox.height - 1);

    const workColumn = page.locator('[data-hq-column="work"]');
    const organisationColumn = page.locator('[data-hq-column="organisation"]');
    const reportingColumn = page.locator('[data-hq-column="reporting"]');
    const workBox = await page.locator('.hq-work').boundingBox();
    const executionBox = await page.locator('[data-hq-disclosure="execution-workload"]').boundingBox();
    const organisationBox = await page.locator('[data-hq-disclosure="organisation"]').boundingBox();
    for (const box of [workBox, executionBox, organisationBox]) {
      expect(box, 'Evolved operating canvas surfaces must have measurable rendered geometry').not.toBeNull();
    }
    expect(Math.abs(workBox.width - gridBox.width)).toBeLessThanOrEqual(2);
    expect(executionBox.y).toBeGreaterThanOrEqual(workBox.y + workBox.height - 1);
    expect(Math.abs(executionBox.y - organisationBox.y)).toBeLessThanOrEqual(1);
    expect(executionBox.x).toBeLessThan(organisationBox.x);
    expect(Math.abs(executionBox.width - organisationBox.width)).toBeLessThanOrEqual(2);
    const workColumn = page.locator('[data-hq-column="work"]');
    const organisationColumn = page.locator('[data-hq-column="organisation"]');
    const reportingColumn = page.locator('[data-hq-column="reporting"]');
    for (const column of [workColumn, organisationColumn, reportingColumn]) await expect(column).toBeVisible();
    const [workBox, organisationBox, reportingBox] = await Promise.all([
      workColumn.boundingBox(), organisationColumn.boundingBox(), reportingColumn.boundingBox(),
    ]);
    expect(workBox.width).toBeGreaterThan(organisationBox.width);
    expect(organisationBox.width).toBeGreaterThan(reportingBox.width);
    expect(workBox.x).toBeLessThan(organisationBox.x);
    expect(organisationBox.x).toBeLessThan(reportingBox.x);

    await expect(work.locator('.hq-work-list')).toBeVisible();
    // Lower disclosures intentionally remain progressive; certify their order
    // and mounted panels without forcing them open or changing their behavior.
    const disclosureOrder = await Promise.all([
      workColumn.locator('[data-hq-disclosure]').evaluateAll(nodes => nodes.map(node => node.getAttribute('data-hq-disclosure'))),
      organisationColumn.locator('[data-hq-disclosure]').evaluateAll(nodes => nodes.map(node => node.getAttribute('data-hq-disclosure'))),
      reportingColumn.locator('[data-hq-disclosure]').evaluateAll(nodes => nodes.map(node => node.getAttribute('data-hq-disclosure'))),
    ]);
    expect(disclosureOrder).toEqual([
      ['execution-workload'],
      ['organisation', 'workspaces', 'source-coverage'],
      ['calendar', 'workforce-execution', 'runtime'],
    ]);
    for (const selector of ['.hq-performance', '.hq-organisation', '.hq-departments', '.hq-strategy', '.hq-calendar-panel', '.hq-reports', '.hq-release-panel']) {
      await expect(page.locator(selector)).toHaveCount(1);
    }

    const dimensions = await page.evaluate(() => ({
      viewportWidth: document.documentElement.clientWidth,
      documentWidth: document.documentElement.scrollWidth,
      viewportHeight: document.documentElement.clientHeight,
    }));
    expect(dimensions.viewportWidth).toBe(1440);
    expect(dimensions.documentWidth).toBeLessThanOrEqual(dimensions.viewportWidth + 1);
    expect(writes, 'Headquarters visual acceptance must remain read-only').toEqual([]);
    expect(errors, 'Authenticated Headquarters must render without browser exceptions').toEqual([]);

    await page.screenshot({ path: screenshotPath, fullPage: true, animations: 'disabled', type: 'jpeg', quality: 60 });
    fs.writeFileSync(metadataPath, JSON.stringify({
      schema: 'WILSY-HEADQUARTERS-AUTHENTICATED-VISUAL-ACCEPTANCE/V1',
      commit_sha: commitSha,
      route: '/headquarters',
      viewport: { width: 1440, height: 1000 },
      fixture: 'DISPOSABLE_SYNTHETIC_TENANT_OWNER',
      my_work_read_status: myWorkReadStatus,
      quick_actions_expanded: true,
      quick_action_tiles_visible: 4,
      operating_canvas: 'evolved-paired-disclosures',
      horizontal_overflow: false,
      browser_errors: errors,
      writes: writes,
      screenshot: path.basename(screenshotPath),
    }, null, 2) + '\n', { mode: 0o600 });
    console.info('HEADQUARTERS_AUTHENTICATED_1440_VISUAL_ACCEPTANCE=' + JSON.stringify({
      commit_sha: commitSha, screenshot: screenshotPath, metadata: metadataPath,
      viewport: dimensions, my_work_read_status: myWorkReadStatus,
    }));
  } finally {
    await context.close();
  }
});


test('explicit Headquarters preserves an authenticated Legal capacity without changing its source authority', async ({ browser }) => {
  const actor = state.actors.partner;
  const context = await browser.newContext({ viewport: { width: 1440, height: 900 } });
  const page = await context.newPage();
  try {
    await page.addInitScript(({ token }) => {
      localStorage.setItem('wilsy_auth_token', token);
      localStorage.setItem('token', token);
    }, { token: actor.access_token });
    await page.goto('/headquarters');
    await expect(page.getByRole('heading', { name: 'Your next action', exact: true })).toBeVisible();
    await expect(page.getByRole('navigation', { name: 'Available WILSY OS products' })).toBeVisible();
    await expect(page.locator('[data-wilsy-module-entry="LEGAL_OS"]')).toBeVisible();
    const bootstrap = await context.request.get('/api/auth/workspace-bootstrap', {
      headers: { Authorization: `Bearer ${actor.access_token}`, 'X-Tenant-ID': state.tenant_id },
    });
    expect(bootstrap.status()).toBe(200);
    expect((await bootstrap.json()).workspace.workspaceId).toBe('LEGAL_PRACTICE');
  } finally { await context.close(); }
});

test('paying tenant Engineering preserves source work but never exposes platform test lab', async ({ browser }) => {
  const actor = state.actors.tenant_owner;
  const context = await browser.newContext({ viewport: { width: 1440, height: 900 } });
  const page = await context.newPage();
  const writes = [];
  try {
    page.on('request', (request) => {
      if (['POST', 'PUT', 'PATCH', 'DELETE'].includes(request.method())) {
        writes.push(new URL(request.url()).pathname);
      }
    });
    await page.addInitScript(({ token }) => {
      localStorage.setItem('wilsy_auth_token', token);
      localStorage.setItem('token', token);
    }, { token: actor.access_token });
    await page.goto('/headquarters?section=engineering');
    const desk = page.locator('[data-hq-engineering-desk="true"]');
    await expect(desk.getByRole('heading', { name: 'Engineering delivery', exact: true })).toBeVisible();
    await expect(desk.getByRole('heading', { name: "Today's assigned Engineering work", exact: true })).toBeVisible();
    await expect(desk.getByRole('button', { name: 'Open My Work', exact: true })).toBeVisible();
    await expect(desk.getByRole('button', { name: 'Open Projects task execution', exact: true })).toBeVisible();
    await expect(desk.getByRole('button', { name: 'Browse and search all modules' })).toHaveCount(0);
    await expect(desk.getByText('WILSY OS Product Storefront', { exact: true })).toHaveCount(0);
    await expect(desk.getByRole('heading', { name: 'Local isolated verification runner' })).toHaveCount(0);
    await expect(desk.getByRole('heading', { name: 'Release gates · evidence required' })).toHaveCount(0);
    await expect(desk.getByText('Test environment not certified.')).toHaveCount(0);

    const contrast = await desk.evaluate((root) => {
      const title = root.querySelector('h1');
      const description = root.querySelector('header p');
      const parse = (css) => {
        const parts = css.match(/[0-9.]+/g)?.slice(0, 3).map(Number);
        if (!parts || parts.length !== 3) throw new Error('ENGINEERING_COMPUTED_COLOR_MISSING');
        return parts;
      };
      const luminance = (rgb) => rgb.map(value => {
        const v = value / 255;
        return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4;
      }).reduce((total, v, i) => total + v * [0.2126, 0.7152, 0.0722][i], 0);
      const ratio = (fg, bg) => {
        const a = luminance(parse(fg)), b = luminance(parse(bg));
        return (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
      };
      return [title, description].map(el => ratio(
        getComputedStyle(el).color, getComputedStyle(root).backgroundColor,
      ));
    });
    expect(contrast.every(value => value >= 4.5)).toBe(true);
    // Merely viewing a paying-tenant Engineering workspace must not issue
    // mutations to any service, not just the platform verification API.
    expect(writes).toEqual([]);
    await page.screenshot({ path: path.join(evidence, 'engineering-tenant-isolated-source-work.png') });
  } finally { await context.close(); }
});

// ARTIFACT: headquarters-operating-workspace.browser.spec.js
// VERSION: v1.18.2-HQ-VIEWPORT-SCREENSHOT-EVIDENCE
// AUTHORITY BOUNDARY: Test-only authenticated UI evidence, not Founder acceptance.
// TENANT POSTURE: Exact disposable synthetic tenant; foreign query denied.
// FAIL-CLOSED POSTURE: Any missing command, readback, image or layout proof fails.
// FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
// END OF WILSY OS SOVEREIGN ARTIFACT
