/**
 * TITLE: WILSY OS Page Header Surface Contract Tests
 * VERSION: v1.1.0-SINGULAR-ACTION-SLOT
 * AUTHORITY: WILSY OS Core Governance
 * EPITOME: Locks shared page-header surface semantics, token contrast and resistance to global theme regressions.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/PageHeader.test.jsx
 * COLLABORATION / OWNERSHIP: Shared PageHeader component, CSS tokens and frontend certification.
 * CERTIFICATION / UPDATE DATE: 2026-12-27
 * CHANGELOG: v1.1.0-SINGULAR-ACTION-SLOT certifies the public singular action slot while retaining legacy action rendering and contrast assertions.
 * CHANGELOG: v1.0.2-VITEST-CWD-CSS-RESOLUTION resolves the shared stylesheet from the client test working directory because Vitest import.meta.url is virtual, not a filesystem URL; all token and WCAG AA assertions remain active.
 * CHANGELOG: v1.0.1-READ-CSS-FILE-ON-DISK reads the actual shared PageHeader stylesheet from the source tree instead of relying on a Vitest CSS ?raw transform that returns an empty module; all token and WCAG AA assertions remain active.
 * CHANGELOG: v1.0.0-SURFACE-CONTRACT adds inverse/light rendering and WCAG AA token contrast assertions.
 * COMPLIANCE: WCAG 2.2 AA; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
 * SECURITY / PRIVACY POSTURE: Synthetic component fixtures only; no credentials or tenant data.
 * TENANT BOUNDARY: Tests visual token contracts only; no tenant identity or authorization state.
 * AUTHORITY BOUNDARY: Test-only; no application or EOS authority.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import React from 'react';
import fs from 'node:fs';
import path from 'node:path';
import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import PageHeader from '../../components/chrome/PageHeader.jsx';
const pageHeaderCss = fs.readFileSync(
  path.resolve(process.cwd(), 'src/components/chrome/PageHeader.css'),
  'utf8',
);

function luminance(hex) {
  const rgb = hex.replace('#', '').match(/.{2}/g).map(value => parseInt(value, 16) / 255);
  const linear = rgb.map(value => value <= 0.04045 ? value / 12.92 : ((value + 0.055) / 1.055) ** 2.4);
  return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2];
}

function contrastRatio(foreground, background) {
  const values = [luminance(foreground), luminance(background)].sort((a, b) => b - a);
  return (values[0] + 0.05) / (values[1] + 0.05);
}

function token(name) {
  const match = pageHeaderCss.match(new RegExp(name + ':\\s*(#[0-9A-Fa-f]{6})'));
  if (!match) throw new Error(`Missing page-header token: ${name}`);
  return match[1];
}

describe('WILSY OS shared PageHeader surface contract', () => {
  it('renders inverse titles and eyebrow through explicit semantic surface tokens', () => {
    render(<PageHeader title="My Work" eyebrow="WILSY OS / Daily execution" />);
    const header = screen.getByRole('banner', { name: 'My Work page header' });
    expect(header).toHaveAttribute('data-wilsy-page-header', 'true');
    expect(header).toHaveAttribute('data-wilsy-surface', 'inverse');
    expect(screen.getByRole('heading', { name: 'My Work' })).toHaveClass('wilsy-page-header__title');
    expect(pageHeaderCss).toContain('color: var(--on-inverse) !important');
    expect(pageHeaderCss).toContain('-webkit-text-fill-color: var(--on-inverse) !important');
    expect(pageHeaderCss).toContain('color: var(--on-inverse-muted) !important');

    const surface = token('--surface-inverse');
    const title = token('--on-inverse');
    const eyebrow = token('--on-inverse-muted');
    expect(contrastRatio(title, surface)).toBeGreaterThanOrEqual(4.5);
    expect(contrastRatio(eyebrow, surface)).toBeGreaterThanOrEqual(4.5);
  });

  it('keeps light-surface page headings on the on-surface token', () => {
    render(<PageHeader title="Projects" surface="light" />);
    const header = screen.getByRole('banner', { name: 'Projects page header' });
    expect(header).toHaveAttribute('data-wilsy-surface', 'light');
    expect(screen.getByRole('heading', { name: 'Projects' })).toHaveClass('wilsy-page-header__title');
    expect(contrastRatio(token('--on-surface'), token('--surface-default'))).toBeGreaterThanOrEqual(4.5);
  });

  it('renders the singular governed action slot without requiring legacy actions', () => {
    render(<PageHeader title="Headquarters" action={<button type="button">Open next action</button>} />);
    expect(screen.getByRole('button', { name: 'Open next action' })).toBeInTheDocument();
  });

  it('preserves the legacy actions slot when singular action is absent', () => {
    render(<PageHeader title="Projects" actions={<button type="button">View projects</button>} />);
    expect(screen.getByRole('button', { name: 'View projects' })).toBeInTheDocument();
  });

  it('preserves custom workspace layout while enforcing the shared header surface', () => {
    render(<PageHeader title="People"><div><h1>People</h1><span>Hire to Exit</span></div></PageHeader>);
    const header = screen.getByRole('banner', { name: 'People page header' });
    expect(header).toHaveAttribute('data-wilsy-surface', 'inverse');
    expect(screen.getByRole('heading', { name: 'People' })).toBeInTheDocument();
  });
});

/*
 * ARTIFACT: PageHeader.test.jsx
 * VERSION: v1.1.0-SINGULAR-ACTION-SLOT
 * AUTHORITY BOUNDARY: Test-only; no application or EOS authority.
 * TENANT POSTURE: Synthetic fixture scope only.
 * FAIL-CLOSED POSTURE: Missing token or contrast below WCAG AA fails the test.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
