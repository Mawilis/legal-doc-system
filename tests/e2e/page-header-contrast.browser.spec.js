/**
 * TITLE: WILSY OS Page Header Chromium Contrast Certificate
 * VERSION: v1.0.3-FORENSIC-ALWAYS-ON
 * AUTHORITY: WILSY OS Core Governance; browser evidence only.
 * EPITOME: Verifies computed inverse/light page-header foregrounds survive late day-mode overrides and emits screenshot plus SHA-256 evidence.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/e2e/page-header-contrast.browser.spec.js
 * COLLABORATION / OWNERSHIP: Shared PageHeader CSS, account theme runtime and GitHub Actions browser certification.
 * CERTIFICATION / UPDATE DATE: 2026-12-27
 * CHANGELOG: v1.0.3-FORENSIC-ALWAYS-ON writes the measured contrast report and screenshot before assertions so failed checks also retain diagnostic evidence. adds real Chromium computed-style contrast checks and a hashed screenshot/report artifact.
 * COMPLIANCE: WCAG 2.2 AA; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
 * SECURITY / PRIVACY POSTURE: Synthetic static fixture only; no authenticated tenant data or production endpoint.
 * TENANT BOUNDARY: Synthetic theme tokens only.
 * AUTHORITY BOUNDARY: Browser test only; no application authority.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import { createHash } from 'node:crypto';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { expect, test } from '@playwright/test';

const cssPath = resolve(process.cwd(), 'client/src/components/chrome/PageHeader.css');
const css = readFileSync(cssPath, 'utf8');
const evidenceDirectory = resolve(process.cwd(), 'test-results/page-header-contrast');

const contrastRatio = (foreground, background) => {
  const luminance = color => {
    const channels = color.match(/[\d.]+/g).slice(0, 3).map(value => Number(value) / 255);
    const linear = channels.map(value => value <= 0.04045 ? value / 12.92 : ((value + 0.055) / 1.055) ** 2.4);
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2];
  };
  const values = [luminance(foreground), luminance(background)].sort((a, b) => b - a);
  return (values[0] + 0.05) / (values[1] + 0.05);
};

test('shared PageHeader keeps inverse and light headings readable under late tenant day-mode CSS', async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.setContent(`<!doctype html>
    <html data-wilsy-theme-resolved-mode="day">
      <body data-wilsy-theme-runtime="synthetic-tenant" data-wilsy-theme-resolved-mode="day">
        <div class="Workspace">
          <header class="wilsy-page-header peopleAppHeader" data-wilsy-page-header="true" data-wilsy-surface="inverse" aria-label="My Work page header">
            <div><small class="wilsy-page-header__eyebrow">WILSY OS / Daily execution</small><h1>My Work</h1></div>
          </header>
          <header class="wilsy-page-header wp-toolbar" data-wilsy-page-header="true" data-wilsy-surface="light" aria-label="Projects page header">
            <h1>Projects</h1>
          </header>
        </div>
      </body>
    </html>`);
  await page.addStyleTag({ content: css });
  await page.addStyleTag({ content: `
    body[data-wilsy-theme-runtime][data-wilsy-theme-resolved-mode="day"] h1 {
      color: #000000 !important;
      -webkit-text-fill-color: #000000 !important;
    }
    body[data-wilsy-theme-runtime] [class*="Header"],
    body[data-wilsy-theme-runtime] [class*="Top"],
    body[data-wilsy-theme-runtime] [class*="toolbar"] {
      background: #000000 !important;
      color: #000000 !important;
      -webkit-text-fill-color: #000000 !important;
    }
    body[data-wilsy-theme-runtime][data-wilsy-theme-resolved-mode="day"] .Workspace > :first-child * {
      color: #0F172A !important;
      -webkit-text-fill-color: #0F172A !important;
    }
  ` });

  const measured = await page.evaluate(() => {
    const header = document.querySelector('[data-wilsy-surface="inverse"]');
    const title = header.querySelector('h1');
    const eyebrow = header.querySelector('small');
    const lightHeader = document.querySelector('[data-wilsy-surface="light"]');
    const lightTitle = lightHeader.querySelector('h1');
    return {
      inverseSurface: getComputedStyle(header).getPropertyValue('--surface-inverse').trim(),
      inverseForeground: getComputedStyle(header).getPropertyValue('--on-inverse').trim(),
      inverseMuted: getComputedStyle(header).getPropertyValue('--on-inverse-muted').trim(),
      titleColor: getComputedStyle(title).color,
      titleTextFill: getComputedStyle(title).webkitTextFillColor,
      eyebrowColor: getComputedStyle(eyebrow).color,
      lightSurface: getComputedStyle(lightHeader).getPropertyValue('--surface-default').trim(),
      lightForeground: getComputedStyle(lightHeader).getPropertyValue('--on-surface').trim(),
      lightTitleColor: getComputedStyle(lightTitle).color,
      inverseBackgroundImage: getComputedStyle(header).backgroundImage,
      lightBackgroundColor: getComputedStyle(lightHeader).backgroundColor,
    };
  });

  const toRgb = hex => {
    const channels = hex.replace('#', '').match(/.{2}/g).map(value => parseInt(value, 16));
    return `rgb(${channels[0]}, ${channels[1]}, ${channels[2]})`;
  };
  const titleContrast = contrastRatio(measured.titleColor, toRgb(measured.inverseSurface));
  const eyebrowContrast = contrastRatio(measured.eyebrowColor, toRgb(measured.inverseSurface));
  const lightContrast = contrastRatio(measured.lightTitleColor, toRgb(measured.lightSurface));

  mkdirSync(evidenceDirectory, { recursive: true });
  const screenshotPath = resolve(evidenceDirectory, 'page-header-contrast.png');
  await page.screenshot({ path: screenshotPath, fullPage: true });
  const reportPath = resolve(evidenceDirectory, 'page-header-contrast.json');
  const report = {
    schema: 'WILSY-PAGE-HEADER-CHROMIUM-CONTRAST-CERTIFICATE/V1',
    result: 'MEASURED',
    viewport: '1440x900',
    simulatedLateDayModeOverride: true,
    measured,
    contrastRatios: {
      inverseTitle: Number(titleContrast.toFixed(3)),
      inverseEyebrow: Number(eyebrowContrast.toFixed(3)),
      lightTitle: Number(lightContrast.toFixed(3)),
    },
    cssSha256: createHash('sha256').update(css).digest('hex'),
    screenshotSha256: createHash('sha256').update(readFileSync(screenshotPath)).digest('hex'),
  };
  writeFileSync(reportPath, JSON.stringify(report, null, 2) + '\n');

  expect(measured.titleColor).toBe('rgb(255, 255, 255)');
  expect(measured.titleTextFill).toBe('rgb(255, 255, 255)');
  expect(measured.eyebrowColor).toBe('rgb(168, 182, 204)');
  expect(titleContrast).toBeGreaterThanOrEqual(4.5);
  expect(eyebrowContrast).toBeGreaterThanOrEqual(4.5);
  expect(measured.lightTitleColor).toBe('rgb(16, 42, 67)');
  expect(measured.lightBackgroundColor).toBe('rgb(255, 255, 255)');
  expect(measured.inverseBackgroundImage).toContain('rgb(10, 25, 49)');
  expect(lightContrast).toBeGreaterThanOrEqual(4.5);

  report.result = 'PASS';
  writeFileSync(reportPath, JSON.stringify(report, null, 2) + '\n');
});

/*
 * ARTIFACT: page-header-contrast.browser.spec.js
 * VERSION: v1.0.3-FORENSIC-ALWAYS-ON
 * AUTHORITY BOUNDARY: Browser-only visual certification.
 * TENANT POSTURE: Synthetic static theme fixture; no production tenant data.
 * FAIL-CLOSED POSTURE: Any computed foreground contrast below WCAG AA fails.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
