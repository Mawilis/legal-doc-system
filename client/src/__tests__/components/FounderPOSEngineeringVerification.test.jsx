/**
 * TITLE: WILSY Headquarters POS Engineering Verification Contract
 * VERSION: v1.0.0-POS-ALLOWLISTED-SOURCE-CHECK
 * AUTHORITY: UI contract only; EOS independently enforces local Founder IAM.
 * TENANT: Synthetic test doubles only; no live POS business records.
 * FINANCIAL AUTHORITY: Kennel EOS exclusively.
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
