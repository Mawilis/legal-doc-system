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

const ROOT = '/engineering/local-tests/pos-company';

const ready = {
  status: 'READY',
  scope: 'DISPOSABLE_POS_BUSINESS_ONLY',
  tenant_id: 'browser-tenant-' + 'a'.repeat(32),
  roles: ['tenant_owner', 'pos_operator'],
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

  it('opens the isolated POS workspace as the selected business-owner identity', async () => {
    api.get.mockImplementation((url) => {
      if (url === ROOT) return Promise.resolve({ data: ready });
      if (url === ROOT + '/session/tenant_owner') return Promise.resolve({ data: {
        role: 'tenant_owner', origin: ready.origin, tenant_id: ready.tenant_id,
        token: 'synthetic-pos-access-token-' + 'x'.repeat(64), production_certified: false,
      } });
      return Promise.resolve({ data: { catalog: [], job: { status: 'IDLE', results: [], production_certified: false }, production_certified: false } });
    });
    render(<FounderPOSPracticeEnvironment />);
    const frame = await screen.findByTitle('Disposable POS practice company · business owner workspace');
    await waitFor(() => expect(frame.getAttribute('src')).toBe(ready.origin + '/__wilsy_pos_practice'));
    window.dispatchEvent(new MessageEvent('message', {
      data: { type: 'WILSY_POS_PRACTICE_READY' },
      origin: ready.origin,
      source: frame.contentWindow,
    }));
    expect(await screen.findByText(/Synthetic business owner session handed off/)).toBeTruthy();
    expect(api.get).toHaveBeenCalledWith('/engineering/local-tests/pos-company/session/tenant_owner', expect.any(Object));
  });

  it('fails closed when EOS reports an invalid practice tenant', async () => {
    api.get.mockImplementation((url) => url === ROOT
      ? Promise.resolve({ data: { ...ready, tenant_id: 'real-tenant-id' } })
      : Promise.resolve({ data: { catalog: [], job: { status: 'IDLE', results: [], production_certified: false }, production_certified: false } }));
    render(<FounderPOSPracticeEnvironment />);
    expect(await screen.findByRole('alert')).toHaveTextContent(/could not be verified/);
    expect(screen.getByRole('button', { name: 'Start POS practice' })).toBeDisabled();
  });
});
