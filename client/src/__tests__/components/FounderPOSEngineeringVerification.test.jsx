/**
 * TITLE: WILSY Headquarters POS Engineering Verification Contract
 * VERSION: v1.0.1-POS-ALLOWLISTED-SOURCE-CHECK
 * AUTHORITY: UI contract only; EOS independently enforces local Founder IAM.
 * EPITOME: Verify the POS source-check catalogue, run controls, evidence readback and fail-closed missing-suite state.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/FounderPOSEngineeringVerification.test.jsx
 * COLLABORATION / OWNERSHIP: Headquarters Engineering verification UI and isolated EOS local-test router.
 * CERTIFICATION / UPDATE DATE: 2026-12-26
 * CHANGELOG: v1.0.1-POS-ALLOWLISTED-SOURCE-CHECK adds complete sovereign test metadata required by repository integrity; assertions and runtime behaviour are unchanged.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
 * SECURITY / PRIVACY POSTURE: Synthetic test doubles only; no credentials, live tenant records or production service access.
 * TENANT BOUNDARY: Synthetic test doubles only; no live POS business records.
 * AUTHORITY BOUNDARY: UI contract only; EOS independently enforces local Founder IAM. Tests grant no permissions.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively; no payment or settlement execution.
 */
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import FounderPOSEngineeringVerification from '../../components/engineering/FounderPOSEngineeringVerification.jsx';
import api from '../../services/api.js';

vi.mock('../../services/api.js', () => ({ default: { get: vi.fn(), post: vi.fn() } }));

describe('Headquarters POS Engineering verification', () => {
  beforeEach(() => {
    api.get.mockResolvedValue({ data: {
      catalog: [{ id: 'pos-operations', label: 'POS operations', kind: 'SOURCE' }],
      job: { status: 'IDLE', results: [], production_certified: false },
      scope: 'LOCAL_PLATFORM_SYNTHETIC_TESTS_ONLY',
      production_certified: false,
    } });
    api.post.mockResolvedValue({ data: { production_certified: false, job: {
      id: 'ENG-PLATFORM-example', status: 'RUNNING', suite: 'pos-operations',
      source_revision: 'a'.repeat(40), results: [], production_certified: false,
    } } });
  });

  it('runs only the allowlisted POS source suite and reports EOS readback', async () => {
    render(<FounderPOSEngineeringVerification />);
    const run = await screen.findByRole('button', { name: 'Run POS source checks' });
    await waitFor(() => expect(run).toBeEnabled());
    fireEvent.click(run);
    await waitFor(() => expect(api.post).toHaveBeenCalledWith('/engineering/local-tests/verification?suite=pos-operations', {}));
    expect(await screen.findByText(/POS source checks accepted by EOS/)).toBeTruthy();
    expect(screen.getByText('RUNNING')).toBeTruthy();
  });

  it('fails closed when the POS suite is absent from the source catalogue', async () => {
    api.get.mockResolvedValueOnce({ data: {
      catalog: [], job: { status: 'IDLE', results: [], production_certified: false },
      scope: 'LOCAL_PLATFORM_SYNTHETIC_TESTS_ONLY', production_certified: false,
    } });
    render(<FounderPOSEngineeringVerification />);
    expect(await screen.findByText(/POS verification source is unavailable/)).toBeTruthy();
    expect(screen.getByRole('button', { name: 'Run POS source checks' })).toBeDisabled();
  });
});

/* ARTIFACT: FounderPOSEngineeringVerification.test.jsx
 * VERSION: v1.0.1-POS-ALLOWLISTED-SOURCE-CHECK
 * AUTHORITY BOUNDARY: Regression evidence only; no IAM authority.
 * TENANT POSTURE: Synthetic test doubles only.
 * FAIL-CLOSED POSTURE: Missing source suite disables execution controls.
 * FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS exclusively owns execution.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
