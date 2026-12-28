/**
 * TITLE: WILSY OS Shared Page Header Source and Token Guard
 * VERSION: v1.4.0-SHARED-EYEBROW-TOKEN-CHECK
 * AUTHORITY: WILSY OS Core Governance
 * EPITOME: Fails CI when critical page surfaces bypass PageHeader, heading classes regress to black/slate-900, or shared foreground/background tokens miss WCAG AA.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/scripts/verify-page-header-contract.mjs
 * COLLABORATION / OWNERSHIP: Client modules, shared PageHeader component, theme runtime and daily execution CI.
 * CERTIFICATION / UPDATE DATE: 2026-12-27
 * CHANGELOG: v1.4.0-SHARED-EYEBROW-TOKEN-CHECK verifies the My Work eyebrow against the shared inverse PageHeader CSS token contract instead of requiring a nonexistent consumer-local utility class; all five consumer, surface, contrast and runtime guards remain enforced.
 * COMPLIANCE: WCAG 2.2 AA; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
 * SECURITY / PRIVACY POSTURE: Read-only source inspection; no credentials, network calls, tenant data or runtime state.
 * TENANT BOUNDARY: Static code and theme-token contract only.
 * AUTHORITY BOUNDARY: CI guard only; no business or permission authority.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';

const componentRoot = resolve(process.cwd(), 'src/components');
const requiredConsumers = [
  'workspaces/MyWorkWorkspace.jsx',
  'crm/CRMDashboard.jsx',
  'hr/HrDashboard.jsx',
  'workspaces/ProjectsWorkspace.jsx',
  'os/WilsyOSDashboardChrome.jsx',
];
const failures = [];

function extractToken(css, name) {
  const match = css.match(new RegExp(name + ':\\s*(#[0-9A-Fa-f]{6})'));
  if (!match) {
    failures.push(`Missing semantic token ${name}`);
    return null;
  }
  return match[1];
}

function luminance(hex) {
  const channels = hex.replace('#', '').match(/.{2}/g).map(value => parseInt(value, 16) / 255);
  const linear = channels.map(value => value <= 0.04045 ? value / 12.92 : ((value + 0.055) / 1.055) ** 2.4);
  return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2];
}

function contrast(foreground, background) {
  const values = [luminance(foreground), luminance(background)].sort((a, b) => b - a);
  return (values[0] + 0.05) / (values[1] + 0.05);
}

for (const relativePath of requiredConsumers) {
  const file = resolve(componentRoot, relativePath);
  const source = readFileSync(file, 'utf8');
  if (!source.includes('PageHeader')) failures.push(`${relativePath} does not use shared PageHeader`);
  if (!/<PageHeader\b/.test(source)) failures.push(`${relativePath} has no PageHeader instance`);
  const pageHeaderTags = source.split('<PageHeader').slice(1).map(value => value.split('>')[0]);
  for (const tag of pageHeaderTags) {
    if (!tag.includes('title=')) failures.push(`${relativePath} PageHeader is missing its title prop`);
    if (!tag.includes('surface=')) failures.push(`${relativePath} PageHeader is missing its surface prop`);
  }
  if (relativePath === 'workspaces/MyWorkWorkspace.jsx') {
    const pageHeaderCss = readFileSync(resolve(componentRoot, 'chrome/PageHeader.css'), 'utf8');
    const mutedInverseEyebrow = pageHeaderCss.includes(
      '.wilsy-page-header[data-wilsy-surface="inverse"] :is(small, p, .wilsy-page-header__eyebrow, .wilsy-page-header__description)',
    ) && pageHeaderCss.includes('color: var(--on-inverse-muted) !important');
    if (!mutedInverseEyebrow) {
      failures.push('My Work breadcrumb must use the muted inverse eyebrow token');
    }
  }
  const headings = source.match(/<h1\b[^>]*>/gs) || [];
  for (const heading of headings) {
    if (/\btext-(?:black|slate-900)\b/.test(heading)) {
      failures.push(`${relativePath} uses forbidden dark ink on an h1`);
    }
  }
}
const cssPath = resolve(componentRoot, 'chrome/PageHeader.css');
const css = readFileSync(cssPath, 'utf8');
for (const required of [
  'data-wilsy-surface="inverse"',
  'data-wilsy-surface="light"',
  'var(--on-inverse) !important',
  '-webkit-text-fill-color: var(--on-inverse) !important',
  'body[data-wilsy-theme-runtime] .wilsy-page-header[data-wilsy-surface="inverse"]',
  'body[data-wilsy-theme-runtime] .wilsy-page-header[data-wilsy-surface="light"]',
]) {
  if (!css.includes(required)) failures.push(`PageHeader CSS is missing contract rule: ${required}`);
}

const inverseSurface = extractToken(css, '--surface-inverse');
const inverseForeground = extractToken(css, '--on-inverse');
const inverseMuted = extractToken(css, '--on-inverse-muted');
const lightSurface = extractToken(css, '--surface-default');
const lightForeground = extractToken(css, '--on-surface');
const ratios = {};
if (inverseSurface && inverseForeground) ratios.inverseTitle = contrast(inverseForeground, inverseSurface);
if (inverseSurface && inverseMuted) ratios.inverseEyebrow = contrast(inverseMuted, inverseSurface);
if (lightSurface && lightForeground) ratios.lightTitle = contrast(lightForeground, lightSurface);
for (const [name, value] of Object.entries(ratios)) {
  if (value < 4.5) failures.push(`${name} contrast ${value.toFixed(3)} is below WCAG AA 4.5:1`);
}

const myWorkSource = readFileSync(resolve(componentRoot, 'workspaces/MyWorkWorkspace.jsx'), 'utf8');
if (!myWorkSource.includes('background:var(--surface-inverse)!important;color:var(--on-inverse)!important')) {
  failures.push('My Work page header must bind both background and foreground to inverse surface tokens');
}

const styleContracts = [
  ['crm/CRMDashboard.module.css', 'background: var(--surface-inverse)'],
  ['hr/HrDashboard.module.css', 'background:var(--surface-inverse)'],
  ['os/WilsyOSDashboardChrome.module.css', 'background: var(--surface-inverse)'],
  ['workspaces/ProjectsWorkspace.css', 'background:var(--surface-default)'],
];
for (const [relativePath, required] of styleContracts) {
  const source = readFileSync(resolve(componentRoot, relativePath), 'utf8');
  if (!source.includes(required)) failures.push(`${relativePath} does not bind its page header to ${required}`);
}

const themeRuntime = readFileSync(resolve(componentRoot, 'account/wilsyAccountThemeTokens.js'), 'utf8');
for (const required of ["'--surface-inverse': inverseSurface", "'--on-inverse': inverseForeground", "'--surface-default': defaultSurface", "'--on-surface': defaultForeground"]) {
  if (!themeRuntime.includes(required)) failures.push(`Theme runtime does not publish ${required}`);
}

if (failures.length) {
  process.stderr.write(`WILSY_PAGE_HEADER_CONTRACT_FAIL\n- ${failures.join('\n- ')}\n`);
  process.exitCode = 1;
} else {
  process.stdout.write(`WILSY_PAGE_HEADER_CONTRACT_PASS files=${requiredConsumers.length} inverseTitle=${ratios.inverseTitle.toFixed(3)} inverseEyebrow=${ratios.inverseEyebrow.toFixed(3)} lightTitle=${ratios.lightTitle.toFixed(3)}\n`);
}

/*
 * ARTIFACT: verify-page-header-contract.mjs
 * VERSION: v1.4.0-SHARED-EYEBROW-TOKEN-CHECK
 * AUTHORITY BOUNDARY: Static CI guard only; no application or EOS authority.
 * TENANT POSTURE: Source and theme-token inspection only.
 * FAIL-CLOSED POSTURE: Missing consumers, tokens or WCAG contrast fail the guard.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
