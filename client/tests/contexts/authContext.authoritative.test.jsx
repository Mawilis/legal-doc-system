/**
 * COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2; ISO 27001.
 * SECURITY / PRIVACY POSTURE: No credentials or personal information exposed by this metadata repair.
 * TENANT BOUNDARY: Exact tenant scope, membership and entitlements remain server-governed.
 * AUTHORITY BOUNDARY: No new IAM, admission, session or business execution authority is created.
 * FINANCIAL AUTHORITY BOUNDARY: No financial execution; Kennel EOS remains exclusive.
 * TITLE: Authoritative Browser Authentication State Certificate
 * VERSION: v1.14.0-MFA-PROVIDER-RECOVERY-CERT
 * CHANGELOG: v1.14.0-MFA-PROVIDER-RECOVERY-CERT verifies provider outage retains only the pending challenge without token or authenticated session; a user may submit a fresh factor after recovery.
 * AUTHORITY: Wilsy OS Core Governance
 * EPITOME: Proves exact discovery transport, MFA reconciliation projection,
 *          QR suppression, and durable-session transition in the browser.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/tests/contexts/authContext.authoritative.test.jsx
 * COLLABORATION / OWNERSHIP: AuthProvider and the Python EOS auth router.
 * CERTIFICATION / UPDATE DATE: 2026-11-27
 * CHANGELOG: v1.14.0-MFA-PROVIDER-RECOVERY-CERT certifies separately filtered Owner/HR options, exact MFA admission, full Owner-Director-Manager-Owner session turnover, no pre-MFA bearer and fail-closed missing Owner capacity.
 * CHANGELOG: 2026-11-27 v1.12.1-CROSS-TENANT-HR-PROMOTION-DENIAL tests both wrong-role and foreign-tenant EOS readbacks cannot promote an MFA candidate session.
 * CHANGELOG: 2026-11-27 v1.12.0-GLOBAL-HR-CAPACITY-SESSION-CERT certifies EOS-listed HR-capacity selection, MFA-bound admission, exact tenant/capacity readback and rejected role substitution.
 * CHANGELOG: 2026-11-15 v1.11.0-ACCOUNT-EMAIL-PROVENANCE-CERT proves account-only workspaceEmail is EOS sourced while legacy authenticated email compatibility remains unchanged.
 * CHANGELOG: 2026-11-15 v1.10.0-EOS-ONLY-ACCOUNT-EMAIL-CERT proves account menu identity cannot fall back to login or persisted email candidates when EOS omits email.
 * CHANGELOG: 2026-11-10 v1.9.0-LOGOUT-DISCOVERY-CONTINUITY-CERT
 *            confirms logout destroys bearer authority while retaining only
 *            the previously discovered tenant navigation context.
 *            2026-11-08 v1.7.0-WILSY-HEADQUARTERS-WORKSPACE-SESSION-CERT certifies that the exact WILSY_HEADQUARTERS
 * workspace identifier is accepted only from READY EOS workspace bootstrap.
 * Customer tenant owner routing remains unchanged and browser projections do
 * not create IAM authority.
 *            v1.7.0-WILSY-HEADQUARTERS-WORKSPACE-SESSION-CERT certifies that tenant branding enters authenticated browser state only from explicit READY workspace.branding, with null as authoritative absence and configured values constrained to the exact D21B6/D21B7 schema. It proves foreign/malformed/extra branding fails closed, legacy tenant aliases are stripped, and discovery/login/MFA/persisted branding candidates cannot override the server projection.
 *            v1.4.0-D24B-AUTHENTICATED-PRINCIPAL-NAME-PROJECTION-CERT certifies that firstName/lastName enter browser auth state only from READY workspace-bootstrap, overwrite forged login/MFA and persisted-browser name candidates, allow explicit null optional names without inference, and reject malformed server name values before session promotion. Person names remain descriptive and create no role, permission, tenant, entitlement, Legal command, billing, payment, execution or settlement authority.
 *            v1.3.0-D17-SERVER-LEGAL-PERMISSION-PROJECTION-CERT certifies bounded consumption of the server-owned
 *            workspace.legalPermissions projection: exact permissions and
 *            authoritative empty lists retain provenance, field absence preserves
 *            compatibility posture, and malformed/duplicate/unknown permissions
 *            fail session promotion closed without trusting login/JWT claims.
 *            v1.2.0-SERVER-REVALIDATED-SESSION-RESTORE-CERT certifies that a
 *            persisted bearer candidate survives browser remount only after
 *            workspace-bootstrap revalidates current server authority; forged,
 *            mismatched or rejected candidates fail closed while discovered
 *            tenant navigation context remains available.
 *            v1.1.0-R1D-B0F-B4-R3-CANONICAL-TRANSPORT-CERT certified synchronous
 *            bearer replacement and logout clearing.
 *            v1.0.0-AUTHORITATIVE-MFA-STATE-CERT — Initial focused certificate.
 * COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
 * SECURITY / PRIVACY POSTURE: Test fixtures contain synthetic identities and branding metadata only; no raw asset bytes or credentials.
 * TENANT BOUNDARY: Authenticated branding must match the exact server-revalidated workspace tenant.
 * AUTHORITY BOUNDARY: Browser projection only; Python EOS owns authentication and branding truth.
 * FINANCIAL AUTHORITY BOUNDARY: None; Kennel EOS remains exclusive.
 */

import React from 'react';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { beforeEach, describe, expect, it, vi } from 'vitest';

const { api } = vi.hoisted(() => ({
  api: {
    get: vi.fn(),
    post: vi.fn(),
    defaults: { headers: { common: {} } },
  },
}));

vi.mock('@/services/api', () => ({
  default: api,
  setActiveTenantTransportId: vi.fn(),
}));

import { AUTH_STATES, AuthProvider, useAuth } from '../../src/contexts/authContext.jsx';

const authoritativeUser = {
  id: 'WILSYAUTH-browser-user',
  email: 'person@example.com',
  firstName: 'FORGED LOGIN FIRST',
  lastName: 'FORGED LOGIN LAST',
  tenantId: 'TENANT-BROWSER',
  permissions: ['legal:read'],
  mfaRegistered: true,
};

const canonicalBranding = (tenantId = 'TENANT-BROWSER') => ({
  tenantId,
  profileId: 'profile-primary',
  profileFingerprint: 'a'.repeat(128),
  selectionId: 'selection-1',
  selectionRevision: 1,
  entitlementId: 'branding-entitlement-1',
  entitlementRevision: 1,
  entitlementFingerprint: 'b'.repeat(128),
  brandingTier: 'TENANT_BRANDING_INSTITUTIONAL',
  profileLabel: 'Primary institutional brand',
  primaryColor: '#112233',
  secondaryColor: '#445566',
  accentColor: '#AABBCC',
  emailDisplayName: 'Acme Legal',
  platformTrustMarkRequired: true,
  logo: {
    reference: `asset:${tenantId}:logo:primary`,
    contentFingerprint: 'c'.repeat(128),
    mediaType: 'image/png',
    kind: 'LOGO',
  },
  favicon: {
    reference: `asset:${tenantId}:favicon:primary`,
    contentFingerprint: 'd'.repeat(128),
    mediaType: 'image/x-icon',
    kind: 'FAVICON',
  },
});

const workspaceBootstrap = ({
  tenantId = 'TENANT-BROWSER',
  businessRole = 'tenant_auditor',
  workspaceId,
  legalPermissions,
  firstName = 'Canonical',
  lastName = 'Principal',
  email = 'person@example.com',
  branding = null,
  includeBranding = true,
  tenantOverrides = {},
} = {}) => ({
  data: {
    status: 'READY',
    user: {
      id: 'WILSYAUTH-browser-user',
      ...(email === undefined ? {} : { email }),
      firstName,
      lastName,
    },
    workspace: {
      tenantId,
      businessRole,
      workspaceId: workspaceId || (businessRole === 'tenant_owner'
        ? 'EXECUTIVE_COMMAND_CENTRE'
        : (businessRole === 'tenant_legal_partner' ? 'LEGAL_PRACTICE' : 'AUDIT_REPORTING')),
      workspaceContractVersion: 'v1.0.0-WILSY-EOS-WORKSPACE-RESOLUTION',
      membershipRevision: 7,
      businessRoleRevision: 11,
      ...(legalPermissions === undefined ? {} : { legalPermissions }),
      ...(includeBranding ? { branding } : {}),
      tenant: {
        tenantId,
        name: `Canonical ${tenantId}`,
        legalName: `Canonical ${tenantId} (Pty) Ltd`,
        status: 'ACTIVE',
        ...tenantOverrides,
      },
    },
  },
});

function Harness() {
  const auth = useAuth();
  return (
    <div>
      <span data-testid="stage">{auth.authStage}</span>
      <span data-testid="error">{auth.error || ""}</span>
      <span data-testid="authenticated">{String(auth.isAuthenticated)}</span>
      <span data-testid="qr">{auth.qrCodeData || ''}</span>
      <span data-testid="role">{auth.userRole || ''}</span>
      <button type="button" onClick={() => { void auth.beginGlobalCapacityLogin('person@example.com', 'password', 'WILSYTENANT-4CD2FZ4O', 'owner').catch(() => {}); }}>begin-owner</button>
      <button type="button" onClick={() => { void auth.selectGlobalCapacity('tenant_hr_manager').catch(() => {}); }}>select-hr-manager</button>
      <button type="button" onClick={() => { void auth.refreshWorkspace().catch(() => {}); }}>refresh-workspace</button>
      <span data-testid="hr-options">{(auth.globalCapacityOptions || []).map(x => x.role).join(',')}</span>
      <button type="button" onClick={() => { void auth.beginGlobalCapacityLogin('person@example.com', 'password', 'WILSYTENANT-4CD2FZ4O').catch(() => {}); }}>begin-hr</button>
      <button type="button" onClick={() => { void auth.selectGlobalCapacity('tenant_hr_director').catch(() => {}); }}>select-hr-director</button>
      <button type="button" onClick={() => { void auth.selectGlobalCapacity('tenant_owner').catch(() => {}); }}>select-owner-in-hr</button>
      <span data-testid="workspace-id">{auth.user?.workspaceId || ''}</span>
      <span data-testid="tenant-id">{auth.tenantId || ''}</span>
      <span data-testid="branding-tier">{
        auth.tenant?.branding === null
          ? 'NONE'
          : (auth.tenant?.branding?.brandingTier || '')
      }</span>
      <button type="button" onClick={() => auth.discoverTenant('Acme Law')}>discover</button>
      <button type="button" onClick={() => { void auth.login('person@example.com', 'password', 'TENANT-BROWSER').catch(() => {}); }}>login</button>
      <button type="button" onClick={() => { void auth.login('person@example.com', 'password').catch(() => {}); }}>login-without-discovery</button>
      <button type="button" onClick={() => { void auth.login('person@example.com', 'password', 'WILSYTENANT-4CD2FZ4O').catch(() => {}); }}>login-wilsy</button>
      <button type="button" onClick={() => { void auth.verifyOTP('person@example.com', '123456', null, null, false, 'WILSYTENANT-4CD2FZ4O').catch(() => {}); }}>verify-wilsy</button>
      <button type="button" onClick={() => { void auth.verifyOTP('person@example.com', '123456', null, null, false, 'TENANT-BROWSER').catch(() => {}); }}>verify</button>
      <button type="button" onClick={() => { void auth.logout(); }}>logout</button>
    </div>
  );
}

const renderHarness = () => render(<AuthProvider><Harness /></AuthProvider>);

describe('authoritative authentication state machine', () => {
  beforeEach(() => {
    const values = new Map();
    const storage = {
      getItem: (key) => values.get(key) || null,
      setItem: (key, value) => values.set(key, String(value)),
      removeItem: (key) => values.delete(key),
      clear: () => values.clear(),
    };
    Object.defineProperty(window, 'localStorage', { configurable: true, value: storage });
    Object.defineProperty(globalThis, 'localStorage', { configurable: true, value: storage });
    storage.clear();
    api.get.mockReset();
    api.post.mockReset();
    delete api.defaults.headers.common.Authorization;
    delete api.defaults.headers.common['x-tenant-id'];
    global.fetch = vi.fn();
  });

  it('uses exact bounded server discovery and never fabricates a tenant', async () => {
    global.fetch.mockResolvedValue(new Response(JSON.stringify({
      success: true,
      tenant: { tenantId: 'TENANT-ACME', alias: 'acme-law', name: 'Acme Law' },
    }), { status: 200, headers: { 'Content-Type': 'application/json' } }));
    renderHarness();

    fireEvent.click(screen.getByRole('button', { name: 'discover' }));

    await waitFor(() => expect(screen.getByTestId('stage')).toHaveTextContent(AUTH_STATES.IDLE));
    expect(global.fetch).toHaveBeenCalledWith('/api/auth/discover', expect.objectContaining({
      method: 'POST',
      body: JSON.stringify({ alias: 'acme law' }),
    }));
    expect(window.localStorage.getItem('discoveredTenant')).toContain('TENANT-ACME');
  });

  it('selects only EOS-listed canonical HR capacity and promotes only after MFA and workspace readback', async () => {
    api.post.mockResolvedValueOnce({ data: {
      status: 'MEMBERSHIP_SELECTION_REQUIRED',
      selection_challenge: 'selection-challenge-verified-001',
      memberships: [
        { tenant_id: 'CUSTOMER-TENANT', capacities: [{ business_role: 'tenant_hr_director', workspace_id: 'PEOPLE_OPERATIONS', capacity_revision: 1 }] },
        { tenant_id: 'WILSYTENANT-4CD2FZ4O', capacities: [
          { business_role: 'tenant_owner', workspace_id: 'WILSY_HEADQUARTERS', capacity_revision: 1 },
          { business_role: 'tenant_hr_director', workspace_id: 'PEOPLE_OPERATIONS', capacity_revision: 2 },
        ] },
      ], next_cursor: null,
    } }).mockResolvedValueOnce({ data: {
      status: AUTH_STATES.MFA_REQUIRED,
      mfa_challenge: 'tenant-mfa-challenge-verified',
      tenant_id: 'WILSYTENANT-4CD2FZ4O',
      business_role: 'tenant_hr_director',
      workspace_id: 'PEOPLE_OPERATIONS',
    } }).mockResolvedValueOnce({ data: {
      status: 'AUTHENTICATED',
      tenant_id: 'WILSYTENANT-4CD2FZ4O',
      business_role: 'tenant_hr_director',
      principal_id: 'WILSYAUTH-browser-user',
      access_token: 'hr-global-access-token',
      refresh_token: 'hr-global-refresh-token',
    } });
    api.get.mockResolvedValueOnce(workspaceBootstrap({
      tenantId: 'WILSYTENANT-4CD2FZ4O',
      businessRole: 'tenant_hr_director', workspaceId: 'PEOPLE_OPERATIONS',
    }));
    renderHarness();
    fireEvent.click(screen.getByRole('button', { name: 'begin-hr' }));
    await waitFor(() => expect(screen.getByTestId('hr-options')).toHaveTextContent('tenant_hr_director'));
    expect(screen.getByTestId('hr-options')).not.toHaveTextContent('tenant_owner');
    expect(screen.getByTestId('authenticated')).toHaveTextContent('false');
    fireEvent.click(screen.getByRole('button', { name: 'select-owner-in-hr' }));
    expect(api.post).toHaveBeenCalledTimes(1);
    fireEvent.click(screen.getByRole('button', { name: 'select-hr-director' }));
    await waitFor(() => expect(screen.getByTestId('stage')).toHaveTextContent(AUTH_STATES.MFA_REQUIRED));
    expect(api.post).toHaveBeenNthCalledWith(2, '/auth/global/select-membership', {
      selection_challenge: 'selection-challenge-verified-001',
      tenant_id: 'WILSYTENANT-4CD2FZ4O',
      business_role: 'tenant_hr_director',
    }, expect.any(Object));
    fireEvent.click(screen.getByRole('button', { name: 'verify-wilsy' }));
    await waitFor(() => expect(screen.getByTestId('authenticated')).toHaveTextContent('true'));
    expect(screen.getByTestId('role')).toHaveTextContent('tenant_hr_director');
    expect(screen.getByTestId('workspace-id')).toHaveTextContent('PEOPLE_OPERATIONS');
    expect(api.get).toHaveBeenCalledWith('/auth/workspace-bootstrap', expect.objectContaining({
      headers: { Authorization: 'Bearer hr-global-access-token' },
    }));
    expect(window.localStorage.getItem('wilsy_auth_token')).toBe('hr-global-access-token');
  });

  it.each([
    ['wrong role', 'WILSYTENANT-4CD2FZ4O', 'tenant_owner', 'WILSY_HEADQUARTERS'],
    ['foreign tenant', 'FOREIGN-TENANT', 'tenant_hr_director', 'PEOPLE_OPERATIONS'],
  ])('rejects a mismatched EOS workspace (%s) before persisting credentials', async (_case, tenantId, businessRole, workspaceId) => {
    api.post.mockResolvedValueOnce({ data: {
      status: 'MEMBERSHIP_SELECTION_REQUIRED',
      selection_challenge: 'selection-challenge-verified-002',
      memberships: [{ tenant_id: 'WILSYTENANT-4CD2FZ4O', capacities: [
        { business_role: 'tenant_hr_director', workspace_id: 'PEOPLE_OPERATIONS', capacity_revision: 2 },
      ] }], next_cursor: null,
    } }).mockResolvedValueOnce({ data: {
      status: AUTH_STATES.MFA_REQUIRED,
      mfa_challenge: 'tenant-mfa-challenge-verified',
      tenant_id: 'WILSYTENANT-4CD2FZ4O',
      business_role: 'tenant_hr_director',
    } }).mockResolvedValueOnce({ data: {
      status: 'AUTHENTICATED',
      tenant_id: 'WILSYTENANT-4CD2FZ4O',
      business_role: 'tenant_hr_director',
      principal_id: 'WILSYAUTH-browser-user',
      access_token: 'cannot-promote-foreign-capacity',
      refresh_token: 'refresh-candidate',
    } });
    api.get.mockResolvedValueOnce(workspaceBootstrap({
      tenantId, businessRole, workspaceId,
    }));
    renderHarness();
    fireEvent.click(screen.getByRole('button', { name: 'begin-hr' }));
    await waitFor(() => expect(screen.getByTestId('hr-options')).toHaveTextContent('tenant_hr_director'));
    fireEvent.click(screen.getByRole('button', { name: 'select-hr-director' }));
    await waitFor(() => expect(screen.getByTestId('stage')).toHaveTextContent(AUTH_STATES.MFA_REQUIRED));
    fireEvent.click(screen.getByRole('button', { name: 'verify-wilsy' }));
    await waitFor(() => expect(screen.getByTestId('stage')).toHaveTextContent(AUTH_STATES.FAILED));
    expect(window.localStorage.getItem('wilsy_auth_token')).toBeNull();
    expect(screen.getByTestId('authenticated')).toHaveTextContent('false');
  });

  it('switches Owner to Director to Manager to Owner with separately issued and revalidated sessions', async () => {
    const tenantId = 'WILSYTENANT-4CD2FZ4O';
    const capacities = [
      { business_role: 'tenant_owner', workspace_id: 'WILSY_HEADQUARTERS', capacity_revision: 11 },
      { business_role: 'tenant_hr_director', workspace_id: 'PEOPLE_OPERATIONS', capacity_revision: 11 },
      { business_role: 'tenant_hr_manager', workspace_id: 'PEOPLE_OPERATIONS', capacity_revision: 11 },
    ];
    renderHarness();
    for (const [step, role] of ['tenant_owner', 'tenant_hr_director', 'tenant_hr_manager', 'tenant_owner'].entries()) {
      const workspaceId = role === 'tenant_owner' ? 'WILSY_HEADQUARTERS' : 'PEOPLE_OPERATIONS';
      api.post.mockResolvedValueOnce({ data: {
        status: 'MEMBERSHIP_SELECTION_REQUIRED', selection_challenge: 'selection-challenge-' + step,
        memberships: [{ tenant_id: tenantId, capacities }], next_cursor: null,
      } }).mockResolvedValueOnce({ data: {
        status: AUTH_STATES.MFA_REQUIRED, mfa_challenge: 'mfa-challenge-' + step,
        tenant_id: tenantId, business_role: role, workspace_id: workspaceId,
      } }).mockResolvedValueOnce({ data: {
        status: 'AUTHENTICATED', tenant_id: tenantId, business_role: role,
        principal_id: 'WILSYAUTH-browser-user', access_token: 'profile-access-' + step,
        refresh_token: 'profile-refresh-' + step,
      } });
      api.get.mockResolvedValueOnce(workspaceBootstrap({ tenantId, businessRole: role, workspaceId }));
      fireEvent.click(screen.getByRole('button', { name: role === 'tenant_owner' ? 'begin-owner' : 'begin-hr' }));
      await waitFor(() => expect(screen.getByTestId('hr-options')).toHaveTextContent(role));
      expect(window.localStorage.getItem('wilsy_auth_token')).toBeNull();
      expect(screen.getByTestId('authenticated')).toHaveTextContent('false');
      if (role === 'tenant_owner') expect(screen.getByTestId('hr-options')).not.toHaveTextContent('tenant_hr_');
      else expect(screen.getByTestId('hr-options')).not.toHaveTextContent('tenant_owner');
      fireEvent.click(screen.getByRole('button', { name: role === 'tenant_owner' ? 'select-owner-in-hr' : role === 'tenant_hr_director' ? 'select-hr-director' : 'select-hr-manager' }));
      await waitFor(() => expect(screen.getByTestId('stage')).toHaveTextContent(AUTH_STATES.MFA_REQUIRED));
      expect(api.post).toHaveBeenLastCalledWith('/auth/global/select-membership', {
        selection_challenge: 'selection-challenge-' + step, tenant_id: tenantId, business_role: role,
      }, expect.any(Object));
      fireEvent.click(screen.getByRole('button', { name: 'verify-wilsy' }));
      await waitFor(() => expect(screen.getByTestId('authenticated')).toHaveTextContent('true'));
      expect(screen.getByTestId('role')).toHaveTextContent(role);
      expect(screen.getByTestId('tenant-id')).toHaveTextContent(tenantId);
      expect(screen.getByTestId('workspace-id')).toHaveTextContent(workspaceId);
      expect(window.localStorage.getItem('wilsy_auth_token')).toBe('profile-access-' + step);
      api.get.mockResolvedValueOnce(workspaceBootstrap({ tenantId, businessRole: role, workspaceId }));
      fireEvent.click(screen.getByRole('button', { name: 'refresh-workspace' }));
      await waitFor(() => expect(api.get).toHaveBeenLastCalledWith('/auth/workspace-bootstrap', expect.objectContaining({
        headers: { Authorization: 'Bearer profile-access-' + step },
      })));
      await waitFor(() => expect(screen.getByTestId('stage')).toHaveTextContent('AUTHENTICATED'));
      api.post.mockResolvedValueOnce({ data: { status: 'SIGNED_OUT' } });
      fireEvent.click(screen.getByRole('button', { name: 'logout' }));
      await waitFor(() => expect(api.post).toHaveBeenLastCalledWith('/auth/global/logout', {}, expect.objectContaining({
        headers: { Authorization: 'Bearer profile-access-' + step },
      })));
      expect(screen.getByTestId('authenticated')).toHaveTextContent('false');
    }
    expect(api.post.mock.calls.some(([path]) => path === '/auth/login')).toBe(false);
  });

  it.each([
    ['missing', []],
    ['wrong workspace', [{ business_role: 'tenant_owner', workspace_id: 'PEOPLE_OPERATIONS', capacity_revision: 1 }]],
    ['negative revision', [{ business_role: 'tenant_owner', workspace_id: 'WILSY_HEADQUARTERS', capacity_revision: -1 }]],
    ['HR only', [{ business_role: 'tenant_hr_director', workspace_id: 'PEOPLE_OPERATIONS', capacity_revision: 1 }]],
  ])('does not manufacture Owner capacity when EOS lists %s evidence', async (_case, capacities) => {
    api.post.mockResolvedValueOnce({ data: {
      status: 'MEMBERSHIP_SELECTION_REQUIRED', selection_challenge: 'selection-challenge-owner-denied',
      memberships: [{ tenant_id: 'WILSYTENANT-4CD2FZ4O', capacities }], next_cursor: null,
    } });
    renderHarness();
    fireEvent.click(screen.getByRole('button', { name: 'begin-owner' }));
    await waitFor(() => expect(screen.getByTestId('error')).toHaveTextContent('NO_ACTIVE_OWNER_CAPACITY_IN_EOS'));
    expect(screen.getByTestId('authenticated')).toHaveTextContent('false');
    expect(window.localStorage.getItem('wilsy_auth_token')).toBeNull();
    expect(api.post).toHaveBeenCalledTimes(1);
  });

  it('starts tenant-neutral global authentication when no tenant is selected', async () => {
    api.post.mockResolvedValueOnce({
      data: {
        status: AUTH_STATES.MFA_REQUIRED,
        scope: 'SYSTEM',
        mfa_challenge: 'sysmfa_one-time-challenge',
        workspace_id: 'SYSTEM_SERVICES',
      },
    });
    renderHarness();

    fireEvent.click(screen.getByRole('button', { name: 'login-without-discovery' }));

    await waitFor(() => {
      expect(screen.getByTestId('stage')).toHaveTextContent(AUTH_STATES.MFA_REQUIRED);
    });
    expect(api.post).toHaveBeenCalledWith('/auth/global/login', {
      email: 'person@example.com',
      password: 'password',
    });
    expect(screen.getByTestId('authenticated')).toHaveTextContent('false');
    expect(window.localStorage.getItem('wilsy_auth_token')).toBeNull();
  });

  it('retains an unconsumed MFA challenge on explicit provider outage without authenticating', async () => {
    const unavailable = Object.assign(new Error('provider unavailable'), {
      response: {status:503,data:{detail:'GLOBAL_MFA_PROVIDER_CREDENTIALS_UNAVAILABLE'}},
    });
    api.post.mockResolvedValueOnce({data:{
      status:AUTH_STATES.MFA_REQUIRED, scope:'SYSTEM',
      mfa_challenge:'sysmfa_pending-provider-recovery', workspace_id:'SYSTEM_SERVICES',
    }}).mockRejectedValueOnce(unavailable).mockRejectedValueOnce(unavailable);
    renderHarness();
    fireEvent.click(screen.getByRole('button',{name:'login-without-discovery'}));
    await waitFor(()=>expect(screen.getByTestId('stage')).toHaveTextContent(AUTH_STATES.MFA_REQUIRED));
    fireEvent.click(screen.getByRole('button',{name:'verify'}));
    await waitFor(()=>expect(screen.getByTestId('error')).toHaveTextContent('Identity verification service unavailable'));
    expect(screen.getByTestId('stage')).toHaveTextContent(AUTH_STATES.MFA_REQUIRED);
    expect(screen.getByTestId('authenticated')).toHaveTextContent('false');
    expect(window.localStorage.getItem('wilsy_auth_token')).toBeNull();
    fireEvent.click(screen.getByRole('button',{name:'verify'}));
    await waitFor(()=>expect(api.post).toHaveBeenCalledTimes(3));
    expect(api.post).toHaveBeenNthCalledWith(3,'/auth/global/verify-mfa',{
      mfa_challenge:'sysmfa_pending-provider-recovery',code:'123456',
    });
    expect(api.get).not.toHaveBeenCalled();
  });

  it('promotes a membership-free SYSTEM principal only after global MFA and EOS workspace revalidation', async () => {
    api.post
      .mockResolvedValueOnce({
        data: {
          status: AUTH_STATES.MFA_REQUIRED,
          scope: 'SYSTEM',
          mfa_challenge: 'sysmfa_one-time-challenge',
          workspace_id: 'SYSTEM_SERVICES',
        },
      })
      .mockResolvedValueOnce({
        data: {
          status: 'AUTHENTICATED',
          scope: 'SYSTEM',
          access_token: 'system-access-token',
          refresh_token: 'sysrefresh_test-token',
          principal_id: 'WILSYAUTH-system-responder',
          workspace_id: 'SYSTEM_SERVICES',
        },
      });
    api.get.mockResolvedValueOnce({
      data: {
        status: 'READY',
        authority: 'EOS_SYSTEM_SERVICES',
        principalId: 'WILSYAUTH-system-responder',
        scope: 'SYSTEM',
        capabilities: ['system_services:queue:read', 'system_services:incident:escalate'],
        summary: { openCases: 2, securityEscalations: 1 },
        cases: [{
          caseId: 'CASE-SYSTEM-1',
          reference: 'CASE-SYSTEM-1',
          category: 'ACCOUNT_ACCESS',
          status: 'OPEN',
        }],
      },
    });
    renderHarness();

    fireEvent.click(screen.getByRole('button', { name: 'login-without-discovery' }));
    await waitFor(() => expect(screen.getByTestId('stage')).toHaveTextContent(AUTH_STATES.MFA_REQUIRED));
    fireEvent.click(screen.getByRole('button', { name: 'verify' }));

    await waitFor(() => {
      expect(screen.getByTestId('authenticated')).toHaveTextContent('true');
      expect(screen.getByTestId('role')).toHaveTextContent('SYSTEM_SERVICES');
    });
    expect(api.post).toHaveBeenNthCalledWith(1, '/auth/global/login', {
      email: 'person@example.com',
      password: 'password',
    });
    expect(api.post).toHaveBeenNthCalledWith(2, '/auth/global/verify-mfa', {
      mfa_challenge: 'sysmfa_one-time-challenge',
      code: '123456',
    });
    expect(api.get).toHaveBeenCalledWith('/system-services/workspace-bootstrap', expect.objectContaining({
      headers: { Authorization: 'Bearer system-access-token' },
      skipAuthRedirect: true, signal: expect.any(AbortSignal),
    }));
    expect(api.defaults.headers.common.Authorization).toBe('Bearer system-access-token');
    expect(screen.getByTestId('tenant-id')).toBeEmptyDOMElement();
    const projected = JSON.parse(window.localStorage.getItem('wilsy_sovereign_user'));
    expect(projected).toMatchObject({
      id: 'WILSYAUTH-system-responder',
      role: 'SYSTEM_SERVICES',
      workspaceId: 'SYSTEM_SERVICES',
      systemServicesWorkspace: {
        authority: 'EOS_SYSTEM_SERVICES',
        scope: 'SYSTEM',
        principalId: 'WILSYAUTH-system-responder',
      },
    });
    expect(window.localStorage.getItem('wilsy_refresh_token')).toBe('sysrefresh_test-token');
    expect(window.localStorage.getItem('wilsy_active_tenant')).toBeNull();
    expect(window.localStorage.getItem('tenantId')).toBeNull();
  });

  it('projects reconciliation without QR and persists only authenticated response', async () => {
    api.post
      .mockResolvedValueOnce({ data: { status: AUTH_STATES.MFA_RECONCILIATION_REQUIRED, tempToken: 'temp' } })
      .mockResolvedValueOnce({ data: { status: AUTH_STATES.AUTHENTICATED, token: 'session', user: authoritativeUser } });
    api.get.mockResolvedValueOnce(workspaceBootstrap());
    renderHarness();

    fireEvent.click(screen.getByRole('button', { name: 'login' }));
    await waitFor(() => expect(screen.getByTestId('stage')).toHaveTextContent(AUTH_STATES.MFA_RECONCILIATION_REQUIRED));
    expect(screen.getByTestId('qr')).toHaveTextContent('');
    expect(screen.getByTestId('authenticated')).toHaveTextContent('false');

    fireEvent.click(screen.getByRole('button', { name: 'verify' }));
    await waitFor(() => expect(screen.getByTestId('stage')).toHaveTextContent(AUTH_STATES.AUTHENTICATED));
    expect(screen.getByTestId('authenticated')).toHaveTextContent('true');
    expect(api.defaults.headers.common.Authorization).toBe('Bearer session');
    expect(window.localStorage.getItem('wilsy_refresh_token')).toBeNull();
    const promotedUser = JSON.parse(
      window.localStorage.getItem('wilsy_sovereign_user'),
    );
    expect(promotedUser.firstName).toBe('Canonical');
    expect(promotedUser.lastName).toBe('Principal');
    expect(promotedUser.firstName).not.toBe('FORGED LOGIN FIRST');
    expect(promotedUser.lastName).not.toBe('FORGED LOGIN LAST');
    expect(api.post).toHaveBeenNthCalledWith(1, '/auth/login', { email: 'person@example.com', password: 'password', tenant_id: 'TENANT-BROWSER' });
    expect(api.post).toHaveBeenNthCalledWith(2, '/auth/verify-otp', { email: 'person@example.com', code: '123456', tenant_id: 'TENANT-BROWSER' });
  });

  it('promotes WILSY Headquarters only from the exact READY EOS workspace projection', async () => {
    api.post
      .mockResolvedValueOnce({ data: { status: AUTH_STATES.MFA_RECONCILIATION_REQUIRED, tempToken: 'temp-wilsy' } })
      .mockResolvedValueOnce({ data: { status: AUTH_STATES.AUTHENTICATED, token: 'wilsy-session', user: authoritativeUser } });
    api.get.mockResolvedValueOnce(workspaceBootstrap({
      tenantId: 'WILSYTENANT-4CD2FZ4O',
      businessRole: 'tenant_owner',
      workspaceId: 'WILSY_HEADQUARTERS',
    }));
    renderHarness();

    fireEvent.click(screen.getByRole('button', { name: 'login-wilsy' }));
    await waitFor(() => expect(screen.getByTestId('stage')).toHaveTextContent(AUTH_STATES.MFA_RECONCILIATION_REQUIRED));
    fireEvent.click(screen.getByRole('button', { name: 'verify-wilsy' }));

    await waitFor(() => {
      expect(screen.getByTestId('authenticated')).toHaveTextContent('true');
      expect(screen.getByTestId('workspace-id')).toHaveTextContent('WILSY_HEADQUARTERS');
    });
  });

  it('promotes the server-authorized POS operator workspace into authenticated browser state', async () => {
    api.post
      .mockResolvedValueOnce({ data: { status: AUTH_STATES.MFA_RECONCILIATION_REQUIRED, tempToken: 'temp-pos' } })
      .mockResolvedValueOnce({ data: { status: AUTH_STATES.AUTHENTICATED, token: 'pos-session', user: authoritativeUser } });
    api.get.mockResolvedValueOnce(workspaceBootstrap({
      businessRole: 'tenant_pos_operator',
      workspaceId: 'POINT_OF_SALE',
    }));
    renderHarness();

    fireEvent.click(screen.getByRole('button', { name: 'login' }));
    await waitFor(() => expect(screen.getByTestId('stage')).toHaveTextContent(AUTH_STATES.MFA_RECONCILIATION_REQUIRED));
    fireEvent.click(screen.getByRole('button', { name: 'verify' }));

    await waitFor(() => {
      expect(screen.getByTestId('authenticated')).toHaveTextContent('true');
      expect(screen.getByTestId('role')).toHaveTextContent('tenant_pos_operator');
      expect(screen.getByTestId('workspace-id')).toHaveTextContent('POINT_OF_SALE');
    });
    expect(JSON.parse(window.localStorage.getItem('wilsy_sovereign_user'))).toMatchObject({
      role: 'tenant_pos_operator',
      workspaceId: 'POINT_OF_SALE',
    });
  });

  it('fails closed when discovered and authenticated tenant identities diverge', async () => {
    global.fetch.mockResolvedValue(new Response(JSON.stringify({
      success: true,
      tenant: { tenantId: 'TENANT-DISCOVERED', alias: 'acme-law', name: 'Acme Law' },
    }), { status: 200, headers: { 'Content-Type': 'application/json' } }));
    api.post.mockResolvedValueOnce({ data: {
      status: AUTH_STATES.AUTHENTICATED,
      token: 'mismatched-token',
      user: { ...authoritativeUser, tenantId: 'TENANT-AUTHENTICATED' },
    } });
    api.get.mockResolvedValueOnce(workspaceBootstrap({
      tenantId: 'TENANT-AUTHENTICATED',
    }));
    renderHarness();

    fireEvent.click(screen.getByRole('button', { name: 'discover' }));
    await waitFor(() => expect(window.localStorage.getItem('discoveredTenant')).toContain('TENANT-DISCOVERED'));
    fireEvent.click(screen.getByRole('button', { name: 'login' }));

    await waitFor(() => expect(screen.getByTestId('stage')).toHaveTextContent(AUTH_STATES.FAILED));
    expect(window.localStorage.getItem('wilsy_auth_token')).toBeNull();
    expect(window.localStorage.getItem('wilsy_sovereign_user')).toBeNull();
  });

  it('restores a persisted session only after server workspace revalidation', async () => {
    window.localStorage.setItem('wilsy_auth_token', 'stored-token');
    window.localStorage.setItem('token', 'stored-token');
    window.localStorage.setItem('discoveredTenant', JSON.stringify({
      tenantId: 'TENANT-BROWSER',
      alias: 'browser',
      name: 'Browser Tenant',
    }));
    window.localStorage.setItem('wilsy_sovereign_user', JSON.stringify({
      id: 'WILSYAUTH-browser-user',
      email: 'person@example.com',
      firstName: 'FORGED STORED FIRST',
      lastName: 'FORGED STORED LAST',
      tenantId: 'TENANT-BROWSER',
      role: 'forged-browser-role',
      permissions: ['*'],
      mfaRegistered: true,
    }));
    api.get.mockResolvedValueOnce(workspaceBootstrap({
      email: null,
      businessRole: 'tenant_legal_partner',
      legalPermissions: [
        'legal_operations:instruction:write',
        'legal_operations:return:write',
        'legal_operations:matter_deadline:read',
        'legal_operations:matter_deadline:write',
        'legal_operations:productive_work:read',
      ],
    }));

    renderHarness();

    expect(screen.getByTestId('authenticated')).toHaveTextContent('false');

    await waitFor(() => {
      expect(screen.getByTestId('authenticated')).toHaveTextContent('true');
    });

    expect(api.get).toHaveBeenCalledWith(
      '/auth/workspace-bootstrap',
      expect.objectContaining({
        headers: { Authorization: 'Bearer stored-token' },
        skipAuthRedirect: true, signal: expect.any(AbortSignal),
      }),
    );
    expect(api.defaults.headers.common.Authorization).toBe('Bearer stored-token');
    expect(screen.getByTestId('role')).toHaveTextContent('tenant_legal_partner');
    expect(screen.getByTestId('tenant-id')).toHaveTextContent('TENANT-BROWSER');

    const persistedUser = JSON.parse(
      window.localStorage.getItem('wilsy_sovereign_user'),
    );
    expect(persistedUser).toMatchObject({
      id: 'WILSYAUTH-browser-user',
      firstName: 'Canonical',
      lastName: 'Principal',
      tenantId: 'TENANT-BROWSER',
      role: 'tenant_legal_partner',
    });
    expect(persistedUser.email).toBe('person@example.com');
    expect(persistedUser.workspaceEmail).toBeNull();
    expect(persistedUser.firstName).not.toBe('FORGED STORED FIRST');
    expect(persistedUser.lastName).not.toBe('FORGED STORED LAST');
    expect(persistedUser.permissions).toEqual([
      'legal_operations:instruction:write',
      'legal_operations:return:write',
      'legal_operations:matter_deadline:read',
      'legal_operations:matter_deadline:write',
      'legal_operations:productive_work:read',
    ]);
    expect(persistedUser.legalPermissionsAuthoritative).toBe(true);
  });

  it('restores a SYSTEM principal only through the exact EOS System Services projection', async () => {
    window.localStorage.setItem('wilsy_auth_token', 'stored-system-token');
    window.localStorage.setItem('token', 'stored-system-token');
    window.localStorage.setItem('wilsy_sovereign_user', JSON.stringify({
      id: 'WILSYAUTH-system-responder',
      email: 'responder@example.com',
      role: 'FORGED_TENANT_OWNER',
      tenantId: 'FORGED-TENANT',
      permissions: ['*'],
    }));
    api.get
      .mockRejectedValueOnce(new Error('tenant workspace unavailable'))
      .mockResolvedValueOnce({
        data: {
          status: 'READY',
          authority: 'EOS_SYSTEM_SERVICES',
          principalId: 'WILSYAUTH-system-responder',
          scope: 'SYSTEM',
          capabilities: [
            'system_services:queue:read',
            'system_services:incident:escalate',
          ],
          summary: { openCases: 2, securityEscalations: 1 },
          cases: [{
            caseId: 'CASE-1',
            reference: 'CASE-1',
            category: 'ACCOUNT_ACCESS',
            status: 'OPEN',
          }],
        },
      });

    renderHarness();

    await waitFor(() => {
      expect(screen.getByTestId('authenticated')).toHaveTextContent('true');
    });
    expect(api.get).toHaveBeenNthCalledWith(1, '/auth/workspace-bootstrap', expect.objectContaining({
      headers: { Authorization: 'Bearer stored-system-token' },
      skipAuthRedirect: true, signal: expect.any(AbortSignal),
    }));
    expect(api.get).toHaveBeenNthCalledWith(2, '/system-services/workspace-bootstrap', expect.objectContaining({
      headers: { Authorization: 'Bearer stored-system-token' },
      skipAuthRedirect: true, signal: expect.any(AbortSignal),
    }));
    expect(screen.getByTestId('role')).toHaveTextContent('SYSTEM_SERVICES');
    expect(screen.getByTestId('tenant-id')).toBeEmptyDOMElement();
    expect(api.defaults.headers.common.Authorization).toBe('Bearer stored-system-token');
    expect(window.localStorage.getItem('wilsy_active_tenant')).toBeNull();
    expect(window.localStorage.getItem('tenantId')).toBeNull();
    expect(JSON.parse(window.localStorage.getItem('wilsy_sovereign_user'))).toMatchObject({
      id: 'WILSYAUTH-system-responder',
      role: 'SYSTEM_SERVICES',
      workspaceId: 'SYSTEM_SERVICES',
      systemServicesWorkspace: {
        status: 'READY',
        authority: 'EOS_SYSTEM_SERVICES',
        scope: 'SYSTEM',
        capabilities: ['system_services:queue:read', 'system_services:incident:escalate'],
      },
    });
    expect(JSON.parse(window.localStorage.getItem('wilsy_sovereign_user')).permissions).toBeUndefined();
  });

  it('does not use SYSTEM workspace fallback when a tenant selection is present', async () => {
    window.localStorage.setItem('wilsy_auth_token', 'stored-system-token');
    window.localStorage.setItem('token', 'stored-system-token');
    window.localStorage.setItem('discoveredTenant', JSON.stringify({
      tenantId: 'TENANT-SELECTED',
      alias: 'selected',
      name: 'Selected Tenant',
    }));
    window.localStorage.setItem('wilsy_sovereign_user', JSON.stringify({
      id: 'WILSYAUTH-system-responder',
      email: 'responder@example.com',
    }));
    api.get
      .mockRejectedValueOnce(new Error('tenant workspace unavailable'));

    renderHarness();

    await waitFor(() => {
      expect(screen.getByTestId('authenticated')).toHaveTextContent('false');
    });
    expect(api.get).toHaveBeenCalledTimes(1);
    expect(window.localStorage.getItem('wilsy_auth_token')).toBeNull();
    expect(window.localStorage.getItem('discoveredTenant')).not.toBeNull();
  });

  it('projects only exact workspace branding and strips every legacy branding alias', async () => {
    const forgedBranding = {
      tenantId: 'TENANT-BROWSER',
      brandingTier: 'TENANT_BRANDING_ENTERPRISE',
      logoUrl: 'https://forged.example/logo.png',
    };
    window.localStorage.setItem('wilsy_auth_token', 'stored-token');
    window.localStorage.setItem('token', 'stored-token');
    window.localStorage.setItem('discoveredTenant', JSON.stringify({
      tenantId: 'TENANT-BROWSER',
      alias: 'browser',
      name: 'Browser Tenant',
      branding: forgedBranding,
      brandingNexus: forgedBranding,
      theme: forgedBranding,
      logoUrl: 'https://forged.example/discovered.png',
    }));
    window.localStorage.setItem('wilsy_active_tenant', JSON.stringify({
      tenantId: 'TENANT-BROWSER',
      branding: forgedBranding,
      theme: forgedBranding,
    }));
    const branding = canonicalBranding();
    api.get.mockResolvedValueOnce(workspaceBootstrap({
      branding,
      tenantOverrides: {
        branding: forgedBranding,
        brandingNexus: forgedBranding,
        theme: forgedBranding,
        logo: 'https://forged.example/logo.png',
        logoUrl: 'https://forged.example/logo.png',
        brandLogo: 'data:image/png;base64,forged',
        primaryColor: '#FFFFFF',
      },
    }));

    renderHarness();

    await waitFor(() => {
      expect(screen.getByTestId('authenticated')).toHaveTextContent('true');
    });

    expect(screen.getByTestId('branding-tier')).toHaveTextContent(
      'TENANT_BRANDING_INSTITUTIONAL',
    );
    const activeTenant = JSON.parse(
      window.localStorage.getItem('wilsy_active_tenant'),
    );
    expect(activeTenant.branding).toEqual(branding);
    expect(activeTenant).not.toHaveProperty('brandingNexus');
    expect(activeTenant).not.toHaveProperty('theme');
    expect(activeTenant).not.toHaveProperty('logo');
    expect(activeTenant).not.toHaveProperty('logoUrl');
    expect(activeTenant).not.toHaveProperty('brandLogo');
    expect(activeTenant).not.toHaveProperty('primaryColor');
    expect(JSON.stringify(activeTenant)).not.toContain('forged.example');
    expect(JSON.stringify(activeTenant)).not.toContain('data:image');
  });

  it('treats explicit null branding as authoritative absence and removes legacy aliases', async () => {
    window.localStorage.setItem('wilsy_auth_token', 'stored-token');
    window.localStorage.setItem('token', 'stored-token');
    window.localStorage.setItem('discoveredTenant', JSON.stringify({
      tenantId: 'TENANT-BROWSER',
      branding: canonicalBranding(),
      theme: { primaryColor: '#FFFFFF' },
    }));
    api.get.mockResolvedValueOnce(workspaceBootstrap({
      branding: null,
      tenantOverrides: {
        branding: canonicalBranding(),
        brandingNexus: canonicalBranding(),
        theme: canonicalBranding(),
        logoUrl: 'https://forged.example/logo.png',
      },
    }));

    renderHarness();

    await waitFor(() => {
      expect(screen.getByTestId('authenticated')).toHaveTextContent('true');
    });

    expect(screen.getByTestId('branding-tier')).toHaveTextContent('NONE');
    const activeTenant = JSON.parse(
      window.localStorage.getItem('wilsy_active_tenant'),
    );
    expect(activeTenant).toHaveProperty('branding', null);
    expect(activeTenant).not.toHaveProperty('brandingNexus');
    expect(activeTenant).not.toHaveProperty('theme');
    expect(activeTenant).not.toHaveProperty('logoUrl');
  });

  it('fails session promotion closed when READY workspace omits branding provenance', async () => {
    window.localStorage.setItem('wilsy_auth_token', 'stored-token');
    window.localStorage.setItem('token', 'stored-token');
    window.localStorage.setItem('discoveredTenant', JSON.stringify({
      tenantId: 'TENANT-BROWSER',
      branding: canonicalBranding(),
    }));
    api.get.mockResolvedValueOnce(workspaceBootstrap({
      includeBranding: false,
      tenantOverrides: {
        branding: canonicalBranding(),
      },
    }));

    renderHarness();

    await waitFor(() => {
      expect(screen.getByTestId('stage')).toHaveTextContent(AUTH_STATES.IDLE);
    });

    expect(screen.getByTestId('authenticated')).toHaveTextContent('false');
    expect(window.localStorage.getItem('wilsy_auth_token')).toBeNull();
    expect(window.localStorage.getItem('wilsy_active_tenant')).toBeNull();
  });

  it.each([
    {
      label: 'foreign branding tenant',
      branding: { ...canonicalBranding(), tenantId: 'TENANT-FOREIGN' },
    },
    {
      label: 'unknown branding tier',
      branding: { ...canonicalBranding(), brandingTier: 'TENANT_BRANDING_ULTRA' },
    },
    {
      label: 'missing platform trust mark',
      branding: { ...canonicalBranding(), platformTrustMarkRequired: false },
    },
    {
      label: 'noncanonical profile fingerprint',
      branding: { ...canonicalBranding(), profileFingerprint: 'A'.repeat(128) },
    },
    {
      label: 'noncanonical colour',
      branding: { ...canonicalBranding(), accentColor: '#aabbcc' },
    },
    {
      label: 'invalid selection revision',
      branding: { ...canonicalBranding(), selectionRevision: 0 },
    },
    {
      label: 'unexpected projection field',
      branding: { ...canonicalBranding(), legacyLogoUrl: 'https://forged.example/logo.png' },
    },
    {
      label: 'wrong logo kind',
      branding: {
        ...canonicalBranding(),
        logo: { ...canonicalBranding().logo, kind: 'FAVICON' },
      },
    },
    {
      label: 'unsupported logo media type',
      branding: {
        ...canonicalBranding(),
        logo: { ...canonicalBranding().logo, mediaType: 'image/svg+xml' },
      },
    },
    {
      label: 'foreign logo reference',
      branding: {
        ...canonicalBranding(),
        logo: {
          ...canonicalBranding().logo,
          reference: 'asset:TENANT-FOREIGN:logo:primary',
        },
      },
    },
    {
      label: 'asset descriptor extra URL',
      branding: {
        ...canonicalBranding(),
        logo: {
          ...canonicalBranding().logo,
          url: 'https://forged.example/logo.png',
        },
      },
    },
  ])('fails session promotion closed for $label', async ({ branding }) => {
    window.localStorage.setItem('wilsy_auth_token', 'stored-token');
    window.localStorage.setItem('token', 'stored-token');
    window.localStorage.setItem('discoveredTenant', JSON.stringify({
      tenantId: 'TENANT-BROWSER',
      branding: canonicalBranding(),
    }));
    api.get.mockResolvedValueOnce(workspaceBootstrap({ branding }));

    renderHarness();

    await waitFor(() => {
      expect(screen.getByTestId('stage')).toHaveTextContent(AUTH_STATES.IDLE);
    });

    expect(screen.getByTestId('authenticated')).toHaveTextContent('false');
    expect(window.localStorage.getItem('wilsy_auth_token')).toBeNull();
    expect(window.localStorage.getItem('wilsy_active_tenant')).toBeNull();
  });

  it('preserves an authoritative empty Legal permission projection distinctly from absence', async () => {
    window.localStorage.setItem('wilsy_auth_token', 'stored-token');
    window.localStorage.setItem('token', 'stored-token');
    window.localStorage.setItem('discoveredTenant', JSON.stringify({
      tenantId: 'TENANT-BROWSER',
      alias: 'browser',
      name: 'Browser Tenant',
    }));
    api.get.mockResolvedValueOnce(workspaceBootstrap({
      businessRole: 'tenant_legal_partner',
      legalPermissions: [],
    }));

    renderHarness();

    await waitFor(() => {
      expect(screen.getByTestId('authenticated')).toHaveTextContent('true');
    });

    const persistedUser = JSON.parse(
      window.localStorage.getItem('wilsy_sovereign_user'),
    );
    expect(persistedUser.permissions).toEqual([]);
    expect(persistedUser.legalPermissionsAuthoritative).toBe(true);
  });

  it('preserves legacy compatibility provenance when Legal permissions are absent', async () => {
    window.localStorage.setItem('wilsy_auth_token', 'stored-token');
    window.localStorage.setItem('token', 'stored-token');
    window.localStorage.setItem('discoveredTenant', JSON.stringify({
      tenantId: 'TENANT-BROWSER',
      alias: 'browser',
      name: 'Browser Tenant',
    }));
    api.get.mockResolvedValueOnce(workspaceBootstrap({
      businessRole: 'tenant_legal_partner',
    }));

    renderHarness();

    await waitFor(() => {
      expect(screen.getByTestId('authenticated')).toHaveTextContent('true');
    });

    const persistedUser = JSON.parse(
      window.localStorage.getItem('wilsy_sovereign_user'),
    );
    expect(persistedUser.permissions).toEqual([]);
    expect(persistedUser.legalPermissionsAuthoritative).toBe(false);
  });

  it('preserves explicit null optional names without inventing identity text', async () => {
    window.localStorage.setItem('wilsy_auth_token', 'stored-token');
    window.localStorage.setItem('token', 'stored-token');
    window.localStorage.setItem('discoveredTenant', JSON.stringify({
      tenantId: 'TENANT-BROWSER',
      alias: 'browser',
      name: 'Browser Tenant',
    }));
    api.get.mockResolvedValueOnce(workspaceBootstrap({
      firstName: null,
      lastName: null,
    }));

    renderHarness();

    await waitFor(() => {
      expect(screen.getByTestId('authenticated')).toHaveTextContent('true');
    });

    const persistedUser = JSON.parse(
      window.localStorage.getItem('wilsy_sovereign_user'),
    );
    expect(persistedUser.firstName).toBeNull();
    expect(persistedUser.lastName).toBeNull();
    expect(persistedUser).not.toHaveProperty('name');
    expect(persistedUser).not.toHaveProperty('displayName');
  });

  it.each([
    {
      label: 'whitespace-mutated first name',
      bootstrap: workspaceBootstrap({ firstName: ' Canonical ' }),
    },
    {
      label: 'empty last name',
      bootstrap: workspaceBootstrap({ lastName: '' }),
    },
    {
      label: 'non-string first name',
      bootstrap: workspaceBootstrap({ firstName: 42 }),
    },
  ])('fails session promotion closed for $label', async ({ bootstrap }) => {
    window.localStorage.setItem('wilsy_auth_token', 'stored-token');
    window.localStorage.setItem('token', 'stored-token');
    window.localStorage.setItem('discoveredTenant', JSON.stringify({
      tenantId: 'TENANT-BROWSER',
      alias: 'browser',
      name: 'Browser Tenant',
    }));
    api.get.mockResolvedValueOnce(bootstrap);

    renderHarness();

    await waitFor(() => {
      expect(screen.getByTestId('stage')).toHaveTextContent(AUTH_STATES.IDLE);
    });

    expect(screen.getByTestId('authenticated')).toHaveTextContent('false');
    expect(window.localStorage.getItem('wilsy_auth_token')).toBeNull();
    expect(window.localStorage.getItem('wilsy_sovereign_user')).toBeNull();
  });

  it.each([
    {
      label: 'unknown permission',
      legalPermissions: ['legal_operations:unknown:write'],
    },
    {
      label: 'duplicate permission',
      legalPermissions: [
        'legal_operations:instruction:write',
        'legal_operations:instruction:write',
      ],
    },
    {
      label: 'non-array permission projection',
      legalPermissions: 'legal_operations:instruction:write',
    },
  ])('fails session promotion closed for $label', async ({ legalPermissions }) => {
    window.localStorage.setItem('wilsy_auth_token', 'stored-token');
    window.localStorage.setItem('token', 'stored-token');
    window.localStorage.setItem('discoveredTenant', JSON.stringify({
      tenantId: 'TENANT-BROWSER',
      alias: 'browser',
      name: 'Browser Tenant',
    }));
    api.get.mockResolvedValueOnce(workspaceBootstrap({
      businessRole: 'tenant_legal_partner',
      legalPermissions,
    }));

    renderHarness();

    await waitFor(() => {
      expect(screen.getByTestId('stage')).toHaveTextContent(AUTH_STATES.IDLE);
    });

    expect(screen.getByTestId('authenticated')).toHaveTextContent('false');
    expect(window.localStorage.getItem('wilsy_auth_token')).toBeNull();
    expect(window.localStorage.getItem('wilsy_sovereign_user')).toBeNull();
  });

  it('purges a mismatched restored identity but retains discovered tenant context', async () => {
    const discovered = {
      tenantId: 'TENANT-BROWSER',
      alias: 'browser',
      name: 'Browser Tenant',
    };
    window.localStorage.setItem('wilsy_auth_token', 'stored-token');
    window.localStorage.setItem('token', 'stored-token');
    window.localStorage.setItem('discoveredTenant', JSON.stringify(discovered));
    window.localStorage.setItem('wilsy_active_tenant', JSON.stringify(discovered));
    window.localStorage.setItem('wilsy_sovereign_user', JSON.stringify({
      id: 'forged-browser-user',
      email: 'forged@example.com',
      tenantId: 'TENANT-BROWSER',
      role: 'OWNER',
      permissions: ['*'],
      mfaRegistered: true,
    }));
    api.get.mockResolvedValueOnce(workspaceBootstrap());

    renderHarness();

    await waitFor(() => {
      expect(api.get).toHaveBeenCalledTimes(1);
      expect(screen.getByTestId('stage')).toHaveTextContent(AUTH_STATES.IDLE);
    });

    expect(screen.getByTestId('authenticated')).toHaveTextContent('false');
    expect(window.localStorage.getItem('wilsy_auth_token')).toBeNull();
    expect(window.localStorage.getItem('token')).toBeNull();
    expect(window.localStorage.getItem('wilsy_sovereign_user')).toBeNull();
    expect(window.localStorage.getItem('wilsy_active_tenant')).toBeNull();
    expect(JSON.parse(window.localStorage.getItem('discoveredTenant'))).toEqual(discovered);
    expect(screen.getByTestId('tenant-id')).toHaveTextContent('TENANT-BROWSER');
    expect(api.defaults.headers.common.Authorization).toBeUndefined();
  });

  it('retains discovered tenant navigation context when persisted bearer is rejected', async () => {
    const discovered = {
      tenantId: 'TENANT-BROWSER',
      alias: 'browser',
      name: 'Browser Tenant',
    };
    window.localStorage.setItem('wilsy_auth_token', 'expired-token');
    window.localStorage.setItem('discoveredTenant', JSON.stringify(discovered));
    api.get.mockRejectedValueOnce({
      response: { status: 401, data: { detail: 'Invalid authentication credentials.' } },
    });

    renderHarness();

    await waitFor(() => {
      expect(api.get).toHaveBeenCalledTimes(1);
      expect(screen.getByTestId('stage')).toHaveTextContent(AUTH_STATES.IDLE);
    });

    expect(screen.getByTestId('authenticated')).toHaveTextContent('false');
    expect(window.localStorage.getItem('wilsy_auth_token')).toBeNull();
    expect(JSON.parse(window.localStorage.getItem('discoveredTenant'))).toEqual(discovered);
    expect(screen.getByTestId('tenant-id')).toHaveTextContent('TENANT-BROWSER');
  });

  it('updates and clears the canonical bearer synchronously at session boundaries', async () => {
    api.post
      .mockResolvedValueOnce({ data: { status: AUTH_STATES.AUTHENTICATED, token: 'first-token', user: authoritativeUser } })
      .mockResolvedValueOnce({ data: { status: AUTH_STATES.AUTHENTICATED, token: 'replacement-token', user: authoritativeUser } });
    api.get
      .mockResolvedValueOnce(workspaceBootstrap())
      .mockResolvedValueOnce(workspaceBootstrap());
    renderHarness();

    fireEvent.click(screen.getByRole('button', { name: 'login' }));
    await waitFor(() => expect(api.defaults.headers.common.Authorization).toBe('Bearer first-token'));
    fireEvent.click(screen.getByRole('button', { name: 'login' }));
    await waitFor(() => expect(api.defaults.headers.common.Authorization).toBe('Bearer replacement-token'));

    fireEvent.click(screen.getByRole('button', { name: 'logout' }));
    await waitFor(() => expect(screen.getByTestId('stage')).toHaveTextContent(AUTH_STATES.IDLE));
    expect(api.defaults.headers.common.Authorization).toBeUndefined();
  });

  it('preserves discovered tenant navigation after logout but revokes every bearer', async () => {
    const discovered = {
      tenantId: 'TENANT-BROWSER', alias: 'browser', name: 'Browser Tenant',
    };
    window.localStorage.setItem('discoveredTenant', JSON.stringify(discovered));
    api.post.mockResolvedValueOnce({
      data: { status: AUTH_STATES.AUTHENTICATED, token: 'logout-candidate-token', user: authoritativeUser },
    });
    api.get.mockResolvedValueOnce(workspaceBootstrap());
    renderHarness();
    fireEvent.click(screen.getByRole('button', { name: 'login' }));
    await waitFor(() => expect(screen.getByTestId('authenticated')).toHaveTextContent('true'));
    expect(api.defaults.headers.common.Authorization).toBe('Bearer logout-candidate-token');

    fireEvent.click(screen.getByRole('button', { name: 'logout' }));
    await waitFor(() => expect(screen.getByTestId('stage')).toHaveTextContent(AUTH_STATES.IDLE));
    expect(screen.getByTestId('authenticated')).toHaveTextContent('false');
    expect(screen.getByTestId('tenant-id')).toHaveTextContent('TENANT-BROWSER');
    expect(window.localStorage.getItem('wilsy_auth_token')).toBeNull();
    expect(window.localStorage.getItem('token')).toBeNull();
    expect(window.localStorage.getItem('wilsy_sovereign_user')).toBeNull();
    expect(JSON.parse(window.localStorage.getItem('discoveredTenant'))).toEqual(discovered);
    expect(api.defaults.headers.common.Authorization).toBeUndefined();
  });

  it('requires server SYSTEM workspace bootstrap before elevating an MFA session', async () => {
    let resolveBootstrap;
    const bootstrapPending = new Promise((resolve) => {
      resolveBootstrap = resolve;
    });

    api.post
      .mockResolvedValueOnce({
        data: {
          status: AUTH_STATES.MFA_REQUIRED,
          scope: 'SYSTEM',
          mfa_challenge: 'sysmfa_browser_candidate',
        },
      })
      .mockResolvedValueOnce({
        data: {
          status: AUTH_STATES.AUTHENTICATED,
          scope: 'SYSTEM',
          access_token: 'candidate-session-token',
          refresh_token: 'sysrefresh_browser_candidate',
          principal_id: 'WILSYAUTH-browser-user',
          workspace_id: 'SYSTEM_SERVICES',
        },
      });

    api.get.mockReturnValueOnce(bootstrapPending);

    renderHarness();

    fireEvent.click(screen.getByRole('button', { name: 'login-without-discovery' }));
    await waitFor(() => {
      expect(screen.getByTestId('stage')).toHaveTextContent(
        AUTH_STATES.MFA_REQUIRED,
      );
    });

    fireEvent.click(screen.getByRole('button', { name: 'verify' }));

    await waitFor(() => {
      expect(api.get).toHaveBeenCalledWith('/system-services/workspace-bootstrap', expect.objectContaining({
        headers: { Authorization: 'Bearer candidate-session-token' },
        skipAuthRedirect: true, signal: expect.any(AbortSignal),
      }));
    });

    // The MFA response and candidate bearer alone are never browser authority.
    expect(api.defaults.headers.common.Authorization).toBeUndefined();
    expect(screen.getByTestId('authenticated')).toHaveTextContent('false');
    expect(screen.getByTestId('stage')).not.toHaveTextContent(
      AUTH_STATES.AUTHENTICATED,
    );
    expect(window.localStorage.getItem('wilsy_auth_token')).toBeNull();
    expect(window.localStorage.getItem('wilsy_sovereign_user')).toBeNull();

    resolveBootstrap({
      data: {
        status: 'READY',
        authority: 'EOS_SYSTEM_SERVICES',
        scope: 'SYSTEM',
        principalId: 'WILSYAUTH-browser-user',
        capabilities: ['system_services:queue:read'],
        summary: {
          openCases: 0,
          securityEscalations: 0,
        },
        cases: [],
      },
    });

    await waitFor(() => {
      expect(screen.getByTestId('authenticated')).toHaveTextContent('true');
    });

    expect(screen.getByTestId('role')).toHaveTextContent('SYSTEM_SERVICES');
    expect(screen.getByTestId('tenant-id')).toHaveTextContent('');
    const persistedUser = JSON.parse(
      window.localStorage.getItem('wilsy_sovereign_user'),
    );
    expect(persistedUser).toMatchObject({
      id: 'WILSYAUTH-browser-user',
      role: 'SYSTEM_SERVICES',
      workspaceId: 'SYSTEM_SERVICES',
    });
    expect(persistedUser.email).toBe('person@example.com');
    expect(persistedUser.workspaceEmail).toBeUndefined();
    expect(persistedUser.tenantId).toBeUndefined();
    expect(persistedUser.permissions || []).not.toContain('*');
  });

});

/**
 * ARTIFACT: client/tests/contexts/authContext.authoritative.test.jsx
 * VERSION: v1.14.0-MFA-PROVIDER-RECOVERY-CERT
 * AUTHORITY BOUNDARY: deterministic browser projection certificate only; D21B8 branding, workspace principal names and Legal permission provenance are presentation-only and never browser authorization authority
 * CHANGELOG: v1.8.0-CURRENT-CANDIDATE-BEARER-CERT proves explicit bearer routing and
 * abort/currentness while rejecting an unverified MFA candidate as browser
 * authority. This retains all anti-forgery and tenant isolation cases.
 *            v1.7.0-WILSY-HEADQUARTERS-WORKSPACE-SESSION-CERT — Added exact configured/null branding projection, anti-discovery/login/persisted override, legacy-alias stripping, mandatory provenance, cross-tenant and malformed-schema fail-closed evidence.
 *            v1.4.0-D24B-AUTHENTICATED-PRINCIPAL-NAME-PROJECTION-CERT — Added server-only person-name projection, anti-login/persisted-name authority proofs, explicit null-name preservation, and malformed-name fail-closed evidence.
 *            v1.3.0-D17-SERVER-LEGAL-PERMISSION-PROJECTION-CERT — Added exact, empty, absent and malformed Legal
 * permission-projection evidence while retaining anti-JWT/browser-authority proofs.
 *            v1.2.0-SERVER-REVALIDATED-SESSION-RESTORE-CERT — Added valid restore, principal-mismatch denial,
 * rejected-bearer purge, discovered-tenant continuity, canonical bearer restoration
 * and server projection evidence.
 * TENANT POSTURE: authenticated tenant must match the discovered server-issued tenant and configured branding must match that exact tenant
 * FAIL-CLOSED POSTURE: session exists only after bounded authenticated response; absent/malformed/foreign branding and malformed/duplicate/unknown Legal permission projections prevent promotion
 * FINANCIAL EXECUTION AUTHORITY: none; Kennel EOS remains exclusive
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
