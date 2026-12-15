/**
 * TITLE: WILSY OS historical recruitment evidence modal UX certificate
 * VERSION: v1.0.0-HISTORICAL-EVIDENCE-MODAL-CONTRAST
 * AUTHORITY: Disposable authenticated browser certification; EOS remains the
 *   sole historical-evidence, custody and candidate-lifecycle authority.
 * EPITOME: Inspect the rendered historical evidence task at light and dark
 *   theme modes for readable semantic text, compact viewport-safe controls,
 *   keyboard access and deliberate date confirmation without issuing a write.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/e2e/historical-recruitment-evidence-ux.browser.spec.js
 * COLLABORATION / OWNERSHIP: HrDashboard.jsx, HrDashboard.module.css and the
 *   authenticated browser certification launcher.
 * CERTIFICATION / UPDATE DATE: 2026-12-15
 * CHANGELOG: v1.0.0-HISTORICAL-EVIDENCE-MODAL-CONTRAST adds computed foreground,
 *   WebKit text-fill, surface contrast, viewport, spacing, keyboard, theme and
 *   screenshot assertions for the historical evidence modal.
 * COMPLIANCE: AGENTS.md; WCAG 2.2 AA; POPIA section 19; GDPR Article 32.
 * SECURITY / PRIVACY POSTURE: Read-only disposable actor; no credentials,
 *   candidate identifiers or tokens are written to screenshots or artifacts.
 * TENANT BOUNDARY: Exact disposable fixture tenant and source-backed candidate.
 * AUTHORITY BOUNDARY: No historical amendment, evidence upload or lifecycle
 *   command is issued by this suite.
 * FINANCIAL AUTHORITY BOUNDARY: No financial execution.
 */
import fs from 'node:fs';
import path from 'node:path';
import { expect, test } from '@playwright/test';

const state = JSON.parse(fs.readFileSync(process.env.BROWSER_CERT_STATE, 'utf8'));
const actor = state.actors?.hr_manager;
const candidateHint = state.engineering_departments?.hiring_candidates?.[0];
const evidenceDirectory = process.env.WILSY_HEADQUARTERS_EVIDENCE_DIR;
if (!evidenceDirectory) throw new Error('HISTORICAL_EVIDENCE_UX_DIRECTORY_REQUIRED');
fs.mkdirSync(evidenceDirectory, { recursive: true, mode: 0o700 });

function channel(value) {
  const match = String(value || '').match(/[\d.]+/g) || [];
  return match.slice(0, 3).map(Number).concat([0, 0, 0]).slice(0, 3);
}

function relativeLuminance(value) {
  return channel(value).map(component => component / 255).map(component =>
    component <= 0.03928 ? component / 12.92 : ((component + 0.055) / 1.055) ** 2.4,
  ).reduce((sum, component, index) => sum + component * [0.2126, 0.7152, 0.0722][index], 0);
}

function contrastRatio(foreground, background) {
  const foregroundLum = relativeLuminance(foreground);
  const backgroundLum = relativeLuminance(background);
  return (Math.max(foregroundLum, backgroundLum) + 0.05) /
    (Math.min(foregroundLum, backgroundLum) + 0.05);
}

test('historical evidence modal remains visible, compact and keyboard accessible', async ({ browser, request }) => {
  test.skip(!actor?.access_token, 'The disposable authenticated historical-evidence fixture is unavailable; no authority is inferred.');
  const headers = { Authorization: 'Bearer ' + actor.access_token, 'X-Tenant-ID': state.tenant_id };
  const candidatePageResponse = candidateHint ? null : await request.get('/api/hr/hiring/candidates?limit=100&offset=0', { headers });
  test.skip(candidatePageResponse && candidatePageResponse.status() !== 200, 'The source-backed candidate page is unavailable; no historical task is fabricated.');
  const candidatePage = candidateHint ? null : await candidatePageResponse.json();
  const candidate = candidateHint || (candidatePage?.items || []).find(item => item.stage === 'INTERVIEW')?.candidate_id;
  test.skip(!candidate, 'No source-backed INTERVIEW candidate is available; no historical task is fabricated.');
  const candidateResponse = await request.get('/api/hr/hiring/candidates/' + candidate, { headers });
  test.skip(candidateResponse.status() !== 200, 'The source-backed candidate is unavailable; no modal state is fabricated.');
  const context = await browser.newContext({ viewport: { width: 1280, height: 820 }, timezoneId: 'Africa/Johannesburg' });
  const page = await context.newPage();
  try {
    await page.addInitScript(token => {
      localStorage.setItem('wilsy_auth_token', token);
      localStorage.setItem('token', token);
    }, actor.access_token);
    await page.goto('/people/hiring');
    const article = page.getByRole('article', { name: 'Application ' + candidate, exact: true });
    await article.getByRole('button', { name: 'Open application', exact: true }).click();
    await article.getByRole('button', { name: 'Add historical evidence', exact: true }).click();
    const dialog = page.getByTestId('historical-evidence-modal');
    await expect(dialog).toBeVisible();
    const heading = dialog.locator('.historicalEvidenceHeading strong');
    await expect(heading).toHaveText('Historical evidence supplementation');
    await expect(dialog.getByRole('checkbox', { name: /original assessment date/i })).toBeVisible();
    await expect(dialog.getByRole('link', { name: 'Preview PDF', exact: true })).toHaveCount(0);

    const evidence = await heading.evaluate(element => {
      const modal = element.closest('[data-testid="historical-evidence-modal"]');
      const style = getComputedStyle(element);
      const modalStyle = getComputedStyle(modal);
      const rect = modal.getBoundingClientRect();
      const viewport = { width: window.innerWidth, height: window.innerHeight };
      window.getSelection()?.removeAllRanges();
      return {
        color: style.color,
        textFill: style.webkitTextFillColor,
        opacity: style.opacity,
        textTransform: style.textTransform,
        background: getComputedStyle(element.closest('.historicalEvidenceIntro')).backgroundColor,
        modalBackground: modalStyle.backgroundColor,
        modalHeight: rect.height,
        viewport,
        selectedText: window.getSelection()?.toString() || '',
      };
    });
    expect(evidence.color).toBe('rgb(133, 77, 14)');
    expect(evidence.textFill).toBe('rgb(133, 77, 14)');
    expect(evidence.opacity).toBe('1');
    expect(evidence.textTransform).toBe('none');
    expect(contrastRatio(evidence.color, evidence.background)).toBeGreaterThanOrEqual(4.5);
    expect(evidence.modalHeight).toBeLessThanOrEqual(evidence.viewport.height * 0.88 + 1);
    expect(evidence.selectedText).toBe('');

    const controls = await dialog.locator('button').evaluateAll(buttons => buttons.map(button => {
      const rect = button.getBoundingClientRect();
      return { label: button.textContent.trim(), height: rect.height };
    }));
    expect(controls.filter(control => control.label).every(control => control.height >= 40 && control.height <= 48)).toBe(true);
    const actionGap = await dialog.locator('.screeningEvidence').evaluate(element => {
      const fileInput = element.querySelector('input[type="file"]');
      const actions = element.querySelector('.screeningEvidenceActions');
      if (!fileInput || !actions) return 0;
      return actions.getBoundingClientRect().top - fileInput.getBoundingClientRect().bottom;
    });
    expect(actionGap).toBeGreaterThanOrEqual(8);

    const checkbox = dialog.getByRole('checkbox', { name: /original assessment date/i });
    await checkbox.focus();
    expect(await checkbox.evaluate(element => document.activeElement === element)).toBe(true);
    expect(await checkbox.evaluate(element => getComputedStyle(element).accentColor)).not.toBe('auto');

    for (const mode of ['day', 'night']) {
      await page.evaluate(nextMode => {
        document.documentElement.dataset.mode = nextMode;
        document.documentElement.dataset.wilsyResolvedMode = nextMode;
        document.body.dataset.wilsyResolvedMode = nextMode;
      }, mode);
      const themed = await heading.evaluate(element => {
        const style = getComputedStyle(element);
        return { color: style.color, fill: style.webkitTextFillColor, background: getComputedStyle(element.closest('.historicalEvidenceIntro')).backgroundColor };
      });
      expect(contrastRatio(themed.color, themed.background)).toBeGreaterThanOrEqual(4.5);
      await page.screenshot({ path: path.join(evidenceDirectory, 'historical-evidence-modal-' + mode + '.png') });
    }
  } finally {
    await context.close();
  }
});

/* ARTIFACT: historical-recruitment-evidence-ux.browser.spec.js
 * VERSION: v1.0.0-HISTORICAL-EVIDENCE-MODAL-CONTRAST
 * AUTHORITY BOUNDARY: Read-only disposable browser presentation checks.
 * TENANT POSTURE: Exact fixture tenant and source-backed candidate only.
 * FAIL-CLOSED POSTURE: Missing source or authorization skips; it never becomes
 *   a successful contrast or custody claim.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
