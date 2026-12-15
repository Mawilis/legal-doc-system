/**
 * COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2; ISO 27001.
 * SECURITY / PRIVACY POSTURE: No credentials or personal information exposed by this metadata repair.
 * TENANT BOUNDARY: Exact tenant scope, membership and entitlements remain server-governed.
 * AUTHORITY BOUNDARY: No new IAM, admission, session or business execution authority is created.
 * FINANCIAL AUTHORITY BOUNDARY: No financial execution; Kennel EOS remains exclusive.
 * TITLE: WILSY OS Workspace Sign-In
 * WILSY OS — AUTHENTICATED WORKSPACE SIGN-IN
 * VERSION: v3.12.0-CANDIDATE-CAPACITY-SIGNIN
 * CHANGELOG: v3.12.0-CANDIDATE-CAPACITY-SIGNIN Offers a separate candidate membership choice without merging workforce options.
 * AUTHORITY: Wilsy OS Core Governance
 * EPITOME: Collects primary credentials and routes only on the server-issued
 *          MFA state; it never creates identity, tenant, role, or enrollment truth.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/auth/SovereignLogin.jsx
 * COLLABORATION / OWNERSHIP: authContext transports credentials to Python EOS;
 *                            SovereignMfaPortal owns the challenge presentation.
 * CERTIFICATION / UPDATE DATE: 2026-12-15
 * HISTORICAL CHANGELOG: v3.11.0-GLOBAL-OWNER-CAPACITY-SIGNIN routes canonical WILSY Owner sign-in through EOS-listed selected membership and MFA so concurrent HR capacities cannot make required company-document reads ambiguous. No legacy fallback or grant; customer sign-in and separate HR choices retain their existing contracts.
 * CHANGELOG: v3.10.2-HR-SIGNIN-RECOVERY-AND-ERROR-STATE provides a deterministic exit to ordinary Owner login if EOS HR membership selection is denied, keeping errors visible in the mounted form without discarding credentials or altering IAM.
 * CHANGELOG: v3.10.1-CLOSED-HR-CAPACITY-SELECTOR-JSX repairs the parenthesized EOS capacity-choice/legacy sign-in JSX boundary caught by exact-head production build.
 * CHANGELOG: v3.10.0-EXPLICIT-FOUNDER-HR-CAPACITY-CHOICE adds a governed, opt-in HR login journey that offers only the canonical employer capacities returned by EOS, before MFA; legacy tenant sign-in stays intact.
 * CHANGELOG: v3.9.1-OFFICIAL-SQUARE-BRAND uses the same official
 * square platform mark. Credential, discovery, MFA and customer identity
 * contracts are preserved; no client-owned authentication authority is added.
 * CHANGELOG: v3.9.0-R10E12-RECOVERY-REQUEST-ENTRYPOINT — Routes the
 *            pre-authentication Forgot password? action to the governed
 *            recovery-request surface, forwarding only ephemeral selected
 *            workspace/email router state and making no reset or delivery call.
 *            v3.8.0-R10D9G-RESET-PARITY-LOGIN-ARCHITECTURE — Brings sign-in
 *            into the same institutional page grammar as password reset by
 *            promoting the page title above a balanced identity-and-credentials
 *            task grid, widening the tenant identity surface, and tightening
 *            the inter-column relationship without changing controls,
 *            authentication, MFA, recovery navigation, or tenant authority.
 *            v3.7.0-R10D9F-INSTITUTIONAL-LOGIN-COMPOSITION — Finalizes the
 *            institutional sign-in composition by removing the redundant
 *            workspace-identity eyebrow, top-aligning the tenant projection
 *            with the credential column, and anchoring tenant identity in a
 *            restrained presentation surface without changing authentication,
 *            recovery navigation, tenant authority, or control geometry.
 *            v3.6.2-R10D9D-VISIBLE-BOTTOM-GUTTER — Makes the lower brand
 *            gutter visible in the initial desktop viewport by compacting
 *            vertical shell chrome only; field sizing, recovery navigation,
 *            authentication, MFA, tenant authority, and responsive scrolling
 *            remain unchanged.
 *            v3.6.1-R10D9D-AUTH-SHELL-BREATHING-ROOM — Adds a deliberate
 *            viewport-safe lower brand gutter so the sign-in panel and trust
 *            boundary finish with clear visual breathing room without changing
 *            authentication, recovery navigation, or responsive flow.
 *            v3.6.0-R10D9C-AUTH-LAYOUT-CLOSURE — Places the pre-authentication
 *            recovery action beside the password label, preserves its
 *            keyboard/pointer target, and keeps the content-driven shell and
 *            footer in normal flow across short and narrow viewports.
 *            v3.5.1-R10D9A-FORGOT-PASSWORD-ENTRYPOINT — Adds one
 *            pre-authentication Forgot password? navigation action to the
 *            certified `/reset-password` route without sending form data or
 *            invoking reset authority.
 *            v3.5.0-FINAL-PIXEL-CLOSURE — Centers a bounded 1120px panel,
 *            balances the identity/form columns, and keeps the natural-flow
 *            auth surface visible on desktop, short, and mobile viewports.
 *            v3.4.0-VIEWPORT-SAFE-AUTH — Makes the page shell a natural-flow,
 *            `100dvh` scroll-safe container so short viewports never clip the
 *            panel or footer.
 *            v3.3.0-PUBLIC-IDENTITY-CONTRACT — Keeps public identity limited
 *            to legal/display name, alias, verified state, and governed mark;
 *            removes internal tenant identifiers from the login presentation.
 *            v3.2.0-INSTITUTIONAL-AUTH-BRAND — Recomposed sign-in as one
 *            responsive institutional panel with an integrated identity zone
 *            and the established WILSY brand asset.
 *            v3.1.0-PREMIUM-TENANT-IDENTITY — Added the permanent WILSY OS
 *            platform trust mark and bounded premium tenant identity card.
 *            v3.0.0-AUTHORITATIVE-MFA-ROUTING — Replaced founder/citadel
 *            presentation, fake telemetry, inline QR flow, and reload navigation
 *            with restrained institutional sign-in and explicit server state routing.
 * COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
 * SECURITY / PRIVACY POSTURE: No password or provisioning secret is rendered in copy.
 * TENANT BOUNDARY: Organization context is displayed only from authoritative discovery.
 * AUTHORITY BOUNDARY: Credential transport and state projection only.
 * FINANCIAL AUTHORITY BOUNDARY: None; Kennel EOS exclusively owns financial execution.
 */

import { WILSY_PLATFORM_LOGO_SRC } from '../os/wilsyDashboardChromeConfig.js';
import React, { useState } from 'react';
import { AlertCircle, ArrowLeft, Eye, EyeOff, Loader2 } from 'lucide-react';
import { useLocation, useNavigate } from 'react-router-dom';
import { AUTH_STATES, useAuth } from '../../contexts/authContext.jsx';
import TenantIdentityCard from './TenantIdentityCard.jsx';

/**
 * @description Render the existing source-governed authentication surface.
 * @collaboration AuthProvider and Python EOS retain all discovery/session authority.
 * @institutional Branding is presentation only. No tenant, credential, permission,
 * transaction, idempotency or financial execution authority is created here.
 * @param {Object} props Existing server-state presentation callbacks.
 * @returns {JSX.Element} The original guarded interaction with official branding.
 */
export default function SovereignLogin({ onLoginSuccess }) {
  const navigate = useNavigate();
  const location = useLocation();
  const { login, beginGlobalCapacityLogin, selectGlobalCapacity, loading, error: authError, tenant, authStage } = useAuth();
  const params = new URLSearchParams(location.search);
  const candidateSignIn = params.get('capacity') === 'candidate';
  const hrCapacitySignIn = new URLSearchParams(location.search).get('capacity') === 'hr';
  const [verifiedOptions, setVerifiedOptions] = useState([]);
  const [selectedHrRole, setSelectedHrRole] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState('');

  const resolvedTenant = location.state?.tenant || tenant;
  // An activation link provides a locator only. EOS separately lists and verifies the membership.
  const targetTenant = candidateSignIn ? params.get('workspace') || resolvedTenant?.tenantId : 'WILSYTENANT-4CD2FZ4O';
  const ownerCapacitySignIn = !candidateSignIn && !hrCapacitySignIn
    && resolvedTenant?.tenantId === 'WILSYTENANT-4CD2FZ4O';

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError('');
    try {
      if (candidateSignIn || hrCapacitySignIn || ownerCapacitySignIn) {
        const result = await beginGlobalCapacityLogin(
          email.trim(), password, targetTenant,
          ...(candidateSignIn ? ['candidate'] : ownerCapacitySignIn ? ['owner'] : []),
        );
        if (result.status !== 'CAPACITY_SELECTION_REQUIRED' || !result.options?.length) {
          throw new Error('OPERATING_CAPACITY_SELECTION_NOT_VERIFIED');
        }
        setVerifiedOptions(result.options);
        setSelectedHrRole('');
        setPassword('');
        return;
      }
      const result = await login(email.trim(), password, resolvedTenant?.tenantId);
      if ([AUTH_STATES.MFA_SETUP, AUTH_STATES.MFA_RECONCILIATION_REQUIRED, AUTH_STATES.MFA_REQUIRED].includes(result.status)) {
        navigate('/mfa', { replace: true, state: { tenant: resolvedTenant } });
        return;
      }
      if (result.status === 'AUTHENTICATED') {
        onLoginSuccess?.(result.user);
        navigate('/', { replace: true });
      }
    } catch (loginError) {
      setError(loginError?.response?.data?.detail || loginError?.response?.data?.message || loginError.message || 'Authentication service unavailable.');
    }
  };

  const handleCapacityChoice = async (event) => {
    event.preventDefault();
    setError('');
    try {
      if (!verifiedOptions.some(option => option.tenantId === targetTenant && option.role === selectedHrRole)) {
        throw new Error('OPERATING_CAPACITY_NOT_VERIFIED');
      }
      const result = await selectGlobalCapacity(selectedHrRole);
      if (result.status !== AUTH_STATES.MFA_REQUIRED) throw new Error('OPERATING_MFA_CHALLENGE_NOT_VERIFIED');
      navigate('/mfa', { replace: true, state: { tenant: resolvedTenant, capacity: selectedHrRole } });
    } catch (selectionError) {
      setError(selectionError?.response?.data?.detail || selectionError.message || 'Capacity selection denied by EOS');
    }
  };

  return (
    <main style={pageStyle}>
      <section style={panelStyle} aria-labelledby="login-title" data-testid="login-panel" data-auth-stage={authStage}>
        <header style={brandRow}>
          <img src={WILSY_PLATFORM_LOGO_SRC} alt="WILSY OS platform mark" style={platformMarkStyle} />
          <div style={brandCopyStyle}><strong>WILSY OS</strong><span>Institutional access</span></div>
        </header>
        <div style={headingStyle} data-testid="login-page-heading">
          <h1 id="login-title" style={titleStyle}>{candidateSignIn ? 'Candidate sign in' : 'Sign in'}</h1>
          <p style={subtitleStyle}>Continue securely into your institution's workspace.</p>
        </div>
        <div style={contentGridStyle} data-testid="login-content-grid">
          <div style={identityZoneStyle}>
            {candidateSignIn && targetTenant !== resolvedTenant?.tenantId
              ? <p style={subtitleStyle}>Use the email address associated with your application.</p>
              : <TenantIdentityCard tenant={resolvedTenant} integrated />}
          </div>
          <div style={authZoneStyle}>
            {verifiedOptions.length ? (
              <form onSubmit={handleCapacityChoice} style={formStyle} aria-label={candidateSignIn ? 'Select candidate access' : hrCapacitySignIn ? 'Select verified HR capacity' : 'Select verified Owner capacity'}>
                <p style={subtitleStyle}>{candidateSignIn ? 'Continue with candidate access for this application.' : 'Choose the operating capacity independently verified by Python EOS. Your Founder designation and Owner capacity remain unchanged.'}</p>
                <label htmlFor="wilsy-hr-capacity" style={labelStyle}>Operating capacity</label>
                <select id="wilsy-hr-capacity" value={selectedHrRole}
                  onChange={event => setSelectedHrRole(event.target.value)}
                  style={inputStyle} required>
                  <option value="">Select a capacity</option>
                  {verifiedOptions.map(option => (
                    <option key={option.role} value={option.role}>
                      {option.role === 'CANDIDATE' ? 'Candidate' : option.role === 'tenant_owner' ? 'Tenant Owner' : option.role === 'tenant_hr_director' ? 'HR Director' : 'HR Manager'}
                    </option>
                  ))}
                </select>
                {(error || authError) && <div role="alert" style={errorStyle}><AlertCircle size={16}/><span>{error || authError}</span></div>}
                <button type="submit" disabled={loading || !selectedHrRole} style={buttonStyle}>
                  Continue to MFA
                </button>
              </form>
            ) : <form onSubmit={handleSubmit} style={formStyle}>
              <label htmlFor="work-email" style={labelStyle}>{candidateSignIn ? 'Application email' : 'Work email'}</label>
              <input id="work-email" type="email" autoComplete="username" value={email} onChange={(event) => setEmail(event.target.value)} style={inputStyle} required />
              <div style={passwordLabelRowStyle}>
                <label htmlFor="work-password" style={passwordLabelStyle}>Password</label>
                <button
                  type="button"
                  onClick={() => navigate('/forgot-password', {
                    state: {
                      tenant: resolvedTenant,
                      email: email.trim(),
                    },
                  })}
                  style={forgotPasswordButtonStyle}
                >
                  Forgot password?
                </button>
              </div>
              <div style={passwordInputWrapStyle}>
                <input
                  id="work-password"
                  type={showPassword ? 'text' : 'password'}
                  autoComplete="current-password"
                  value={password}
                  onChange={(event) => setPassword(event.target.value)}
                  style={passwordInputStyle}
                  required
                />
                <button
                  type="button"
                  aria-label={showPassword ? 'Hide password' : 'Show password'}
                  aria-pressed={showPassword}
                  aria-controls="work-password"
                  onClick={() => setShowPassword((visible) => !visible)}
                  style={passwordVisibilityButtonStyle}
                >
                  {showPassword
                    ? <EyeOff size={18} aria-hidden="true" />
                    : <Eye size={18} aria-hidden="true" />}
                </button>
              </div>
              {(error || authError) && <div role="alert" style={errorStyle}><AlertCircle size={16} /><span>{error || authError}</span></div>}
              <button type="submit" disabled={loading || !email.trim() || !password} style={buttonStyle}>
                {loading ? <Loader2 size={18} className="animate-spin" /> : null}<span>Continue securely</span>
              </button>
            </form>}
            {!candidateSignIn && resolvedTenant?.tenantId && !verifiedOptions.length &&
              <button type="button" style={backButtonStyle} onClick={()=>navigate('/login?capacity=candidate',
                {state:{tenant:resolvedTenant}})}>Candidate sign in</button>}
            {hrCapacitySignIn && (
              <button type="button" onClick={() => {
                setVerifiedOptions([]);
                setSelectedHrRole('');
                setError('');
                navigate('/login', { replace: true, state: { tenant: resolvedTenant } });
              }} style={backButtonStyle}>
                <ArrowLeft size={16} /> Return to normal Owner sign-in
              </button>
            )}
            <button type="button" onClick={() => navigate('/discovery', { replace: true })} style={backButtonStyle}><ArrowLeft size={16} /> Back to workspace discovery</button>
          </div>
        </div>
        <footer style={footerStyle}><span>Private workspace access</span><span>WILSY OS trust boundary</span></footer>
      </section>
    </main>
  );
}

const pageStyle = { minHeight: '100dvh', width: '100%', boxSizing: 'border-box', display: 'grid', justifyItems: 'center', alignItems: 'start', padding: 'clamp(24px, 3.2vh, 32px) clamp(20px, 3vw, 48px) max(clamp(48px, 7vh, 80px), calc(env(safe-area-inset-bottom) + 28px))', overflowX: 'hidden', overflowY: 'auto', background: '#101112', color: '#f5f1e8', fontFamily: 'Inter, system-ui, sans-serif' };
const panelStyle = { width: 'min(1080px, 100%)', minHeight: 0, height: 'auto', boxSizing: 'border-box', padding: 'clamp(24px, 3vh, 30px) clamp(24px, 4vh, 38px) 24px', background: 'linear-gradient(145deg, #1c1e20, #141617)', border: '1px solid rgba(213,176,79,.3)', borderRadius: '16px', boxShadow: '0 30px 90px rgba(0,0,0,.42)' };
const brandRow = { display: 'flex', alignItems: 'center', gap: '14px', paddingBottom: '14px', borderBottom: '1px solid rgba(245,241,232,.1)', color: '#d5b04f' };
const platformMarkStyle = { width: '64px', height: '64px', objectFit: 'contain', borderRadius: '8px', background: '#06152b' };
const brandCopyStyle = { display: 'grid', gap: '3px' };
const contentGridStyle = { display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(min(100%, 320px), 1fr))', alignItems: 'start', columnGap: 'clamp(36px, 5vw, 64px)', rowGap: 'clamp(28px, 5vw, 48px)', padding: '22px 0 20px' };
const identityZoneStyle = { display: 'grid', alignContent: 'start', width: '100%', boxSizing: 'border-box', padding: '22px 24px 20px', border: '1px solid rgba(213,176,79,.18)', borderRadius: '12px', background: 'linear-gradient(145deg, rgba(37,38,38,.34), rgba(19,21,22,.18))', alignSelf: 'start' };
const authZoneStyle = { minWidth: 0, width: '100%' };
const headingStyle = { paddingTop: '22px' };
const titleStyle = { margin: '0 0 8px', fontSize: 'clamp(28px, 4vh, 36px)', lineHeight: 1.04, fontWeight: 720, letterSpacing: '-.035em' };
const subtitleStyle = { margin: 0, color: '#a5a7a2', lineHeight: 1.55, fontSize: '13px' };
const formStyle = { display: 'grid', gap: '10px' };
const labelStyle = { marginTop: '7px', color: '#d8d4c9', fontSize: '14px', fontWeight: 600 };
const passwordLabelRowStyle = { display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '14px', minHeight: '44px' };
const passwordLabelStyle = { ...labelStyle, marginTop: 0 };
const inputStyle = { width: '100%', boxSizing: 'border-box', padding: '14px 15px', borderRadius: '7px', border: '1px solid #4d4f51', background: '#0f1011', color: '#fff', fontSize: '16px', outlineColor: '#d5b04f' };
const passwordInputWrapStyle = { position: 'relative', width: '100%' };
const passwordInputStyle = { ...inputStyle, paddingRight: '52px' };
const passwordVisibilityButtonStyle = { position: 'absolute', top: '50%', right: '8px', transform: 'translateY(-50%)', display: 'inline-flex', alignItems: 'center', justifyContent: 'center', width: '40px', height: '40px', padding: 0, border: 0, borderRadius: '6px', background: 'transparent', color: '#bbb8ae', cursor: 'pointer' };
const buttonStyle = { display: 'inline-flex', justifyContent: 'center', alignItems: 'center', gap: '9px', marginTop: '14px', padding: '14px 18px', border: 0, borderRadius: '7px', background: '#d5b04f', color: '#141414', fontWeight: 700, fontSize: '15px', cursor: 'pointer' };
const forgotPasswordButtonStyle = { display: 'inline-flex', alignItems: 'center', justifyContent: 'center', minHeight: '44px', margin: 0, padding: '10px 0', border: 0, background: 'none', color: '#d5b04f', fontSize: '13px', fontWeight: 650, textDecoration: 'underline', textUnderlineOffset: '3px', cursor: 'pointer' };
const backButtonStyle = { display: 'inline-flex', alignItems: 'center', gap: '7px', marginTop: '18px', padding: 0, border: 0, background: 'none', color: '#bbb8ae', cursor: 'pointer' };
const errorStyle = { display: 'flex', gap: '8px', alignItems: 'flex-start', marginTop: '8px', color: '#ffb5b5', fontSize: '14px' };
const footerStyle = { display: 'flex', justifyContent: 'space-between', gap: '16px', paddingTop: '14px', borderTop: '1px solid rgba(245,241,232,.1)', color: '#777873', fontSize: '10px', letterSpacing: '.1em', textTransform: 'uppercase' };

/**
 * ARTIFACT: client/src/components/auth/SovereignLogin.jsx
 * VERSION: v3.12.0-CANDIDATE-CAPACITY-SIGNIN
 * AUTHORITY BOUNDARY: credential transport and server-state routing only
 * TENANT POSTURE: no client tenant, role, or Founder fallback
 * FAIL-CLOSED POSTURE: incomplete auth responses remain unauthenticated
 * FINANCIAL EXECUTION AUTHORITY: none; Kennel EOS remains exclusive
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
