import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';

const headquarters = readFileSync(
  resolve(process.cwd(), 'src/components/workspaces/WilsyHeadquartersWorkspace.jsx'),
  'utf8',
);

describe('Headquarters Owner workforce aggregate routing', () => {
  it('uses the aggregate-only Owner read instead of the HR directory route', () => {
    expect(headquarters).toContain("'/hr/workforce/owner-overview'");
    expect(headquarters).toContain("'/hr/workforce/overview'");
    expect(headquarters).toContain('workforceOverviewMetricValue(currentWorkforceOverview');
    expect(headquarters).toContain('People governance');
    expect(headquarters).toContain('Active departments');
    expect(headquarters).not.toContain("onClick={() => navigateSection('people')}>View directory");
  });

  it('keeps POS operations and disposable POS practice inside Engineering', () => {
    expect(headquarters).toContain("['pos','POS operations']");
    expect(headquarters).toContain('id="engineering-area-pos"');
    expect(headquarters).toContain('<POSWorkspace />');
    expect(headquarters).toContain('<FounderPOSEngineeringVerification');
    expect(headquarters).toContain('<FounderPOSPracticeEnvironment');
  });
});
