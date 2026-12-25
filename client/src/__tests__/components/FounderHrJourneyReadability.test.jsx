import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';

const source = readFileSync(
  resolve(process.cwd(), 'src/components/engineering/FounderHrEngineeringTests.jsx'),
  'utf8',
);

describe('HR practice hire-to-exit journey readability', () => {
  it('keeps all nine evidence stages visibly labelled', () => {
    for (const stage of [
      'Organise department & position',
      'Request & approve headcount',
      'Recruit & screen applicants',
      'Interview & decide',
      'Offer & candidate acceptance',
      'Contract execution & admission',
      'Assign work & employee self-service',
      'Leave, performance & changes',
      'Exit, revoke access & close evidence',
    ]) {
      expect(source).toContain(stage);
    }
    expect(source).toContain('WebkitTextFillColor');
    expect(source).toContain('EXPLICIT-HIRE-TO-EXIT-JOURNEY-LABELS');
    expect(source).toContain('Existing practice state is not reset or replaced');
    expect(source).toContain("'FAILED','SOURCE_CHANGED','SOURCE_UNVERIFIED'");
  });
});
