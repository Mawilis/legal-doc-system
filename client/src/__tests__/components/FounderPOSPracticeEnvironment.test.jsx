/**
 * TITLE: POS practice company Founder HQ UI contract
 * VERSION: v1.0.0-ISOLATED-POS-PRACTICE
 * AUTHORITY: EOS controls lifecycle and synthetic operator session.
 * TENANT: Disposable UUID fixture only.
 */
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import FounderPOSPracticeEnvironment from '../../components/engineering/FounderPOSPracticeEnvironment.jsx';
import api from '../../services/api.js';

vi.mock('../../services/api.js', () => ({ default: { get: vi.fn(), post: vi.fn() } }));

const ready = {
  status: 'READY',
  scope: 'DISPOSABLE_POS_BUSINESS_ONLY',
  tenant_id: 'browser-tenant-' + 'a'.repeat(32),
  roles: ['pos_operator'],
  location_id: 'browser-cert-store-01',
  origin: 'http://127.0.0.1:43123',
  source_revision: 'b'.repeat(40),
  production_certified: false,
};

describe('Founder POS practice company', () => {
  beforeEach(() => {
    api.get.mockResolvedValue({ data: { status: 'STOPPED', production_certified: false } });
    api.post.mockResolvedValue({ data: { status: 'STARTING', production_certified: false } });
  });

  it('starts only the separate disposable POS company from Practice environments', async () => {
    render(<FounderPOSPracticeEnvironment />);
    const start = await screen.findByRole('button', { name: 'Start POS practice' });
    fireEvent.click(start);
    await waitFor(() => expect(api.post).toHaveBeenCalledWith('/engineering/local-tests/pos-company', {}));
    expect(await screen.findByText('Practice company: Starting')).toBeTruthy();
    expect(screen.getByText(/does not use the authenticated live tenant's POS data/)).toBeTruthy();
  });

  it('opens the isolated POS workspace only after EOS returns a verified synthetic operator session', async () => {
    api.get
      .mockResolvedValueOnce({ data: ready })
      .mockResolvedValueOnce({ data: {
        role: 'pos_operator', origin: ready.origin, tenant_id: ready.tenant_id,
        token: 'synthetic-pos-access-token-' + 'x'.repeat(64), production_certified: false,
      } });
    render(<FounderPOSPracticeEnvironment />);
    const frame = await screen.findByTitle('Disposable POS practice company · authenticated cashier workspace');
    await waitFor(() => expect(frame.getAttribute('src')).toBe(ready.origin + '/__wilsy_pos_practice'));
    window.dispatchEvent(new MessageEvent('message', {
      data: { type: 'WILSY_POS_PRACTICE_READY' },
      origin: ready.origin,
      source: frame.contentWindow,
    }));
    expect(await screen.findByText(/Synthetic POS operator session handed off/)).toBeTruthy();
    expect(api.get).toHaveBeenCalledWith('/engineering/local-tests/pos-company/session/pos_operator', expect.any(Object));
  });

  it('fails closed when EOS reports an invalid practice tenant', async () => {
    api.get.mockResolvedValueOnce({ data: {
      ...ready, tenant_id: 'real-tenant-id',
    } });
    render(<FounderPOSPracticeEnvironment />);
    expect(await screen.findByRole('alert')).toHaveTextContent(/could not be verified/);
    expect(screen.getByRole('button', { name: 'Start POS practice' })).toBeDisabled();
  });
});
