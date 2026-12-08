/**
 * TITLE: WILSY OS Tenant Security Incident Source and Replay Tests
 * VERSION: v1.0.0-P0-SECURITY-INCIDENT-REPLAY-TEST
 * AUTHORITY: Wilsy OS Core Governance
 * EPITOME: Certifies bounded tenant-owned incident intake and immutable source readback semantics.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/TenantSecurityIncidentWorkspace.test.jsx
 * COLLABORATION / OWNERSHIP: TenantSecurityIncidentWorkspace and EOS system_services_router.
 * CERTIFICATION / UPDATE DATE: 2026-12-04
 * CHANGELOG: v1.0.0-P0-SECURITY-INCIDENT-REPLAY-TEST checks authenticated readback, permanent source unavailability and same-key replay after an unconfirmed receipt.
 * COMPLIANCE: AGENTS.md; POPIA section 19; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: Synthetic incident IDs and mocked transport; no real customer data.
 * TENANT BOUNDARY: Current authenticated tenant header and principal scope are enforced by the service.
 * AUTHORITY BOUNDARY: Test grants no SYSTEM incident response or remediation permissions.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import AuthContext from '../../contexts/authContext.jsx';
import api from '../../services/api.js';
import TenantSecurityIncidentWorkspace from '../../components/workspaces/TenantSecurityIncidentWorkspace.jsx';

vi.mock('../../services/api.js', () => ({
  default: { get: vi.fn(), post: vi.fn() },
}));
const record = {
  incidentId: 'incident-' + 'a'.repeat(64),
  category: 'UNRECOGNIZED_SIGN_IN', status: 'RECEIVED', revision: 0,
  observedAt: '2026-12-04T03:00:00Z',
  receivedAt: '2026-12-04T03:01:00Z',
};
const mount = () => render(
  <AuthContext.Provider value={{
    user: { id: 'principal-security', tenantId: 'TENANT-SECURITY',
      membershipRevision: 2, businessRoleRevision: 1 },
    sessionGeneration: 31,
  }}>
    <TenantSecurityIncidentWorkspace />
  </AuthContext.Provider>,
);

describe('tenant-owned security intake and readback', () => {
  beforeEach(() => { vi.clearAllMocks(); });
  it('renders only verified current-tenant incident receipts, without SYSTEM responder controls', async () => {
    api.get.mockResolvedValue({ data: [record] });
    mount();
    expect(await screen.findByText('Received · response not inferred')).toBeTruthy();
    expect(api.get).toHaveBeenCalledWith(
      '/system-services/self-service/security-incidents',
      expect.objectContaining({ headers: { 'X-Tenant-ID': 'TENANT-SECURITY' } }),
    );
    expect(screen.queryByRole('button', { name: /Revoke permission|Contain incident/ })).toBeNull();
    expect(api.post).not.toHaveBeenCalled();
  });

  it('does not infer an empty queue from a denied or malformed source', async () => {
    api.get.mockRejectedValue({ response: { status: 403 } });
    mount();
    expect(await screen.findByText('Current tenant membership was denied.')).toBeTruthy();
    expect(screen.queryByText('No incidents in your EOS-verified reporter history.')).toBeNull();
  });

  it('retries an uncertain acknowledgement with the same idempotency key and only claims verified readback', async () => {
    api.get.mockResolvedValue({ data: [] });
    api.post.mockResolvedValue({ data: record });
    mount();
    await screen.findByText('No incidents in your EOS-verified reporter history.');
    const report = screen.getByRole('button', { name: 'Report security incident' });
    fireEvent.click(report);
    expect(await screen.findByText('Incident submission or independent readback could not be verified. No incident resolution is claimed.')).toBeTruthy();
    expect(api.post).toHaveBeenCalledTimes(1);
    const first = api.post.mock.calls[0];
    expect(first[0]).toBe('/system-services/self-service/security-incidents');
    expect(first[1].category).toBe('UNRECOGNIZED_SIGN_IN');
    expect(Object.keys(first[1]).sort()).toEqual(['category', 'observed_at']);
    const key = first[2].headers['Idempotency-Key'];
    expect(typeof key).toBe('string');
    api.get.mockResolvedValue({ data: [record] });
    fireEvent.click(screen.getByRole('button', { name: 'Report security incident' }));
    await waitFor(() => expect(screen.getByText('Incident receipt verified in EOS. This does not confirm containment or remediation.')).toBeTruthy());
    expect(api.post).toHaveBeenCalledTimes(2);
    expect(api.post.mock.calls[1][2].headers['Idempotency-Key']).toBe(key);
    expect(api.post.mock.calls[1][1].observed_at).toBe(first[1].observed_at);
  });
});
/*
 * ARTIFACT: TenantSecurityIncidentWorkspace.test.jsx
 * VERSION: v1.0.0-P0-SECURITY-INCIDENT-REPLAY-TEST
 * AUTHORITY BOUNDARY: Synthetic tests certify only tenant self-service incidents.
 * TENANT POSTURE: EOS validates tenant membership; client never grants it.
 * FAIL-CLOSED POSTURE: Unverified receipts remain unverified without synthetic success.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
