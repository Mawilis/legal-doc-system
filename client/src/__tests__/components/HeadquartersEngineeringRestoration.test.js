import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';

const workspace = readFileSync(new URL('../../components/workspaces/WilsyHeadquartersWorkspace.jsx', import.meta.url), 'utf8');
const posVerification = readFileSync(new URL('../../components/engineering/FounderPOSEngineeringVerification.jsx', import.meta.url), 'utf8');

describe('Headquarters Engineering HR and POS restoration contract', () => {
  it('keeps the Owner-only Engineering views directly addressable by URL', () => {
    expect(workspace).toContain("params.set('engineeringView', view)");
    expect(workspace).toContain("['practice', 'HR practice testing']");
    expect(workspace).toContain("['pos', 'POS operations']");
    expect(workspace).toContain("['pos-verification', 'POS verification']");
    expect(workspace).toContain("['competition', 'Market comparison']");
    expect(workspace).toContain('if (!platformOwnerWorkspace || !engineeringViews.some');
  });

  it('mounts the existing HR practice console without auto-starting its company', () => {
    expect(workspace).toContain('data-engineering-surface="hr-practice"');
    expect(workspace).toContain('<FounderHrEngineeringTests />');
    expect(workspace).toContain('Opening this view does not start, stop or reset the practice company.');
  });

  it('mounts POS operations and the fixed allowlisted POS verification panel separately', () => {
    expect(workspace).toContain('data-engineering-surface="pos-operations"');
    expect(workspace).toContain('<POSExecutionWorkspace');
    expect(workspace).toContain('data-engineering-surface="pos-verification"');
    expect(workspace).toContain('<FounderPOSEngineeringVerification');
    expect(posVerification).toContain("const SUITE = 'pos-operations'");
    expect(posVerification).toContain("data?.production_certified !== false");
  });

  it('does not grant production, payment or employee-admission authority', () => {
    expect(posVerification).toContain('Allowlisted source tests only');
    expect(posVerification).toContain('payment execution or production readiness');
    expect(workspace).toContain('Use synthetic test records only.');
  });
});
