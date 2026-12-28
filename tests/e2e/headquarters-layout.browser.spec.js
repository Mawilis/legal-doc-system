/**
 * TITLE: WILSY OS Headquarters unauthenticated privacy and redirect regression
 * VERSION: v1.1.0-PRIVATE-ROUTE-REDIRECT-CERT
 * AUTHORITY: Browser evidence only; Python EOS and the authenticated route guard retain all authority.
 * EPITOME: Prove unauthenticated Headquarters access cannot render private zones, tenant identity or work projections at desktop, tablet and mobile widths.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/e2e/headquarters-layout.browser.spec.js
 * COLLABORATION / OWNERSHIP: Playwright, authenticated application route, session guard and Headquarters client.
 * CERTIFICATION / UPDATE DATE: 2026-12-28
 * CHANGELOG: v1.1.0-PRIVATE-ROUTE-REDIRECT-CERT replaces retired overview-card geometry assertions with the locked private-route contract; unauthenticated requests must leave Headquarters and expose no tenant data.
 * COMPLIANCE: POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: No credentials, tenant records or business content; all API requests are denied.
 * TENANT BOUNDARY: No tenant session exists; no prior tenant state may be rendered.
 * AUTHORITY BOUNDARY: Browser route evidence only; this test grants no membership or business permission.
 * FINANCIAL AUTHORITY BOUNDARY: No financial commands or records.
 */
import { chromium, expect, test } from '@playwright/test';

const browserExecutable = process.env.WILSY_BROWSER_EXECUTABLE
  || (process.platform === 'darwin' ? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome' : undefined);

test('unauthenticated Headquarters redirects without rendering tenant-owned content at four viewports', async () => {
  const browser = await chromium.launch({
    headless: true,
    executablePath: browserExecutable,
    args: ['--no-sandbox', '--disable-gpu', '--disable-dev-shm-usage'],
  });
  try {
    const page = await browser.newPage({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 });
    await page.route('**/api/**', (route) => route.fulfill({
      status: 401,
      contentType: 'application/json',
      body: JSON.stringify({ detail: 'AUTHENTICATION_REQUIRED' }),
    }));

    for (const width of [1440, 1760, 1024, 390]) {
      await page.setViewportSize({ width, height: 900 });
      await page.goto('/headquarters', { waitUntil: 'networkidle' });
      const state = await page.evaluate(() => ({
        path: window.location.pathname,
        documentWidth: document.documentElement.scrollWidth,
        viewportWidth: document.documentElement.clientWidth,
        bodyText: document.body.innerText,
        privateZones: document.querySelectorAll(
          '.hq-five-zone-workspace,.hq-five-zone-hero,.hq-five-zone-queue,.hq-five-zone-rail,.hq-work-row',
        ).length,
        tenantIdentity: document.querySelector('[data-tenant-id], [data-tenant-name]') !== null,
      }));
      expect(state.path, 'unauthenticated route must leave Headquarters').not.toBe('/headquarters');
      expect(state.privateZones, 'no private Headquarters zones may render').toBe(0);
      expect(state.tenantIdentity, 'tenant identity must not be disclosed').toBe(false);
      expect(state.bodyText).not.toMatch(/WILSYTENANT-[A-Z0-9]+|Wilsy \(Pty\) Ltd|Your next action|Assigned to you/);
      expect(state.documentWidth, `horizontal overflow at ${width}px`).toBeLessThanOrEqual(state.viewportWidth + 1);
    }
    await browser.close();
  } finally {
    await browser.close().catch(() => {});
  }
});

// ARTIFACT: headquarters-layout.browser.spec.js
// VERSION: v1.1.0-PRIVATE-ROUTE-REDIRECT-CERT
// AUTHORITY BOUNDARY: Browser privacy evidence only; no source or command authority.
// TENANT POSTURE: Unauthenticated; no tenant data may survive or render.
// FAIL-CLOSED POSTURE: Any Headquarters content or missing redirect fails the test.
// FINANCIAL EXECUTION AUTHORITY: None.
// END OF WILSY OS SOVEREIGN ARTIFACT
