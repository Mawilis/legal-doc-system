/**
 * COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2; ISO 27001.
 * SECURITY / PRIVACY POSTURE: No credentials or personal information exposed by this metadata repair.
 * TENANT BOUNDARY: Exact tenant scope, membership and entitlements remain server-governed.
 * AUTHORITY BOUNDARY: No new IAM, admission, session or business execution authority is created.
 * FINANCIAL AUTHORITY BOUNDARY: No financial execution; Kennel EOS remains exclusive.
 * WILSY OS — INSTITUTIONAL HTTP CLIENT
 * TITLE: Wilsy OS Diplomatic Bridge and Institutional HTTP Client
 * VERSION: v74.34.0-POS-STRICT-COMMAND-BODIES
 * CHANGELOG: v74.34.0-POS-STRICT-COMMAND-BODIES preserves all POS strict Pydantic mutation payloads exactly as supplied; forensic timestamp, nonce, trace and request seal remain transport headers.
 * HISTORICAL CHANGELOG: v74.33.0-HR21-CALENDAR-TENANT-INTERLOCK adds the dedicated read-only calendar sidecar path to the verified tenant transport interlock; it grants no browser or sidecar authority.
 * AUTHORITY: Wilsy OS Core Governance
 * EPITOME: Provides the governed browser HTTP transport seam while preserving
 *          server-owned authentication, recovery, tenant, credential, and
 *          financial authority.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/services/api.js
 * COLLABORATION / OWNERSHIP: React client callers supply presentation inputs;
 *                            Python EOS owns auth/recovery business truth and
 *                            server contracts; external HTTP is transport only.
 * HISTORICAL CHANGELOG: v74.31.0-ENROLLMENT-STRICT-COMMANDS v74.30.0-ENGINEERING-VERIFIED-TENANT-TRANSPORT requires revalidated tenant transport scope before calling local Engineering test commands, preserving EOS role and tenant authority.
 * CERTIFICATION / UPDATE DATE: 2026-12-18
 * CHANGELOG: v74.31.0-ENROLLMENT-STRICT-COMMANDS preserves signed issuer evidence and keeps tenant-scoped agreement preparation revisions exact and sends forensic timestamp/nonce only in headers to prevent strict Pydantic 422.
 * HISTORICAL CHANGELOG: v74.28.0-HR20-HIRING-STRICT-BODIES preserves strict Python EOS hiring mutations, including protected profiles, without adding forbidden body.timestamp while retaining signed forensic headers.
 * HISTORICAL CHANGELOG: v74.27.0-HR16-FOUNDER-DECLARATION-STRICT-BODY preserves the exact Owner CIPC Founder declaration POST JSON while forensic time, nonce and request seal remain in headers to avoid body.timestamp 422.\n * HISTORICAL CHANGELOG: v74.26.0-HR17-LIFECYCLE-STRICT-BODIES preserves the exact HR17 agreement-instruction POST JSON; `timestamp` remains a forensic transport header, preventing strict EOS body.timestamp 422 without weakening Pydantic or IAM.
 * HISTORICAL CHANGELOG: v74.24.0-FOUNDER-APPOINTMENT-STRICT-BODY keeps the Founder staffing-link POST body byte-field canonical; forensic timestamp remains in headers, never strict EOS request JSON.
 * CHANGELOG: v74.23.0-HR-HEADCOUNT-STRICT-COMMAND-BODIES preserves exact Python EOS headcount requisition create, submit and decision JSON bodies. Forensic timestamp, nonce, trace and SHA3 request seal remain in dedicated headers, without changing session, IAM or tenant authority.
 * CHANGELOG: v74.22.0-HR-ORGANIZATION-STRICT-COMMAND-BODIES preserves exact HR Organization structure and assignment command payloads; forensic timestamp remains a transport header and no EOS IAM or validation contract changes.
 * CHANGELOG: v74.21.0-RECOVERY-CONTACT-STATUS-READBACK preserves strict encrypted-history PUT payloads and adds Dock/history to the existing tenant transport interlock.
 * CHANGELOG: v74.21.0-RECOVERY-CONTACT-STATUS-READBACK extends the
 *            tenant-scope route boundary to query-string and fragment
 *            delimiters so /projects?limit=1 is guarded like /projects.
 *            Keeps the existing fail-closed regression assertion unchanged.
 * CHANGELOG: v74.19.0-VERIFIED-TENANT-TRANSPORT-INTERLOCK prevents
 *            Projects, My Work, attention and CRM tenant-bound operations
 *            from leaving the browser before the EOS bootstrap tenant is
 *            anchored; rejects reserved display aliases as selectors and
 *            binds every authenticated read to current verified scope.
 *            No browser IAM, tenant substitution or automatic cross-tenant retry.
 * CHANGELOG: v74.18.0-FOUNDER-STRATEGY-STRICT-COMMAND-BODIES
 *            preserves exact JSON for the authenticated Founder Strategy
 *            draft, submit, ratify and project-link POST commands. Forensic
 *            timestamp, nonce and request seals remain in transport headers;
 *            injecting timestamp into strict Pydantic bodies caused HTTP 422.
 * CHANGELOG: v74.17.0-NATIVE-MULTIPART-CONTENT-TYPE-BOUNDARY clears the global application/json Content-Type for native FormData uploads so Axios cannot transform the binary multipart form into JSON. The browser supplies its own boundary; existing bearer, exact tenant, forensic headers and command idempotency survive unchanged.
 * CHANGELOG: v74.16.0-STRICT-WILSY-AI-REASONING-REQUEST-BODY excludes the strict Python EOS WILSY AI reasoning command body from transport timestamp injection while retaining forensic timestamp, nonce, trace and request-seal headers; the Pydantic prompt-only contract and exact-tenant admission remain unchanged.
 * CHANGELOG: v74.15.0-ALL-STRICT-PROJECTS-MUTATION-BODIES preserves exact canonical JSON for all Python EOS Projects mutation routes (assignment, departments, task/note/comment/participant/approval commands) rather than injecting a forbidden body timestamp. Existing forensic timestamp and SHA3 request-seal headers remain unchanged.
 * CHANGELOG: v74.15.0-ALL-STRICT-PROJECTS-MUTATION-BODIES preserves EOS
 *            Projects POST/PATCH/Archive command payloads without inserting
 *            a forbidden timestamp field. Existing forensic timestamp,
 *            nonce, trace and request seal headers are unchanged.
 * CHANGELOG: v74.13.0-STRICT-CRM-STATUS-CANCEL-BODIES keeps
 *            EOS /status and /cancel commands free of injected timestamp
 *            JSON. Forensic time and seal remain in request headers, not
 *            strict Pydantic command payloads.
 * CHANGELOG: 2026-11-17 v74.12.0-CRM-AUDITED-EDIT-CANONICAL-BODY
 *            preserves strict CRM PATCH task-edit payloads as provided by
 *            the caller; forensic timestamps remain transport headers.
 *            Existing create/complete and all other request sealing remain.
 * CHANGELOG: 2026-11-14 v74.11.0-PROVIDER-OWNED-AUTHENTICATED-RETRY delegates
 *            one authenticated retry to the current AuthProvider refresh owner;
 *            exact reader-grant bodies survive sealing; missing company-route
 *            credentials fail before transport, and late
 *            old-session denials cannot rotate or invalidate a newer session.
 *            V74.10.0-COMPANY-DOCUMENT-CANONICAL-BODIES preserves exact
 *            Mission/Strategy draft, submit and publication bodies. Transport
 *            timestamps and seals remain headers; other routes are unchanged.
 * CHANGELOG: V74.9.0-SESSION-OWNED-BEARER-CURRENTNESS — Stops harvesting
 *            arbitrary response tokens; AuthProvider exclusively promotes EOS
 *            candidates. Missing-bearer legal reads fail locally, and a delayed
 *            old-session 401 cannot purge or redirect a newer session.
 *            V74.8.0-MFA-BOOTSTRAP-BACKOFF-EXEMPT — Excludes security-critical
 *            auth, system-services workspace-bootstrap and legal-acceptance
 *            status GETs from synthetic 503 source backoff. Such reads must
 *            reach EOS to obtain fresh authority or an authentic server error;
 *            routine dashboard reads retain the bounded backoff guard.
 *            V74.7.0-L10-P2C9-FAIL-CLOSED-SESSION-HEADERS — Rejects empty or malformed bearer headers as credentials, preserves valid explicit MFA candidate bearers, and removes fabricated tenant fallbacks while leaving authorization to Python EOS.
 *            V74.6.0-L10-P2C8-EXPLICIT-BEARER-PRESERVATION — Preserves an explicitly supplied Authorization header so the server revalidates the exact post-MFA candidate token rather than silently substituting stale browser storage.
 *            V74.5.0-L10-P2C7-MULTIPART-PRESERVATION — Preserves multipart
 *            upload bodies from JSON forensic-body mutation while retaining
 *            transport headers and request sealing.
 *            V74.4.0-R10E61-RECOVERY-PUBLIC-PATH-INTERLOCK — Adds public-path interlocks for password-recovery request
 *            and recovery-contact verification completion so strict Python
 *            request bodies are not mutated with forensic timestamp metadata.
 *            V74.3.0-R10E23-RECOVERY-CONTACT-VERIFICATION-API — Added authenticated recovery-contact verification and
 *            public verification-completion transport seams.
 *            V74.2.0-R10E9-RECOVERY-REQUEST-API — Added public recovery request.
 *            V74.1.0-R10D6-RESET-API-INTEGRATION — Added public reset transport.
 * COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2; ISO 27001.
 * SECURITY / PRIVACY POSTURE: Public recovery/reset payloads remain exact;
 *                             authenticated requests may carry transport-only
 *                             forensic metadata but no browser-owned authority.
 * TENANT BOUNDARY: Browser tenant values are transport selectors/projections;
 *                  server-side canonical tenant resolution remains sovereign.
 * AUTHORITY BOUNDARY: HTTP transport, bearer forwarding, and transport evidence
 *                     only; no recovery, identity, role, credential, MFA, or
 *                     settlement truth is created by this client.
 * FINANCIAL AUTHORITY BOUNDARY: None; Kennel EOS remains the exclusive
 *                               financial execution and settlement authority.
 */

/* eslint-disable */
import axios from 'axios';
import { sha3_512 } from 'js-sha3';
import { generateTraceAnchor, broadcastTelemetry } from '../utils/telemetryHelper.js';
import { bridgeLog } from '../utils/bridgeLog.js';

/**
 * @constant {axios.AxiosInstance} api
 * @description The primary sovereign HTTP client for Wilsy OS. Every request is
 * accompanied by deterministic SHA3-512 transport metadata and a bounded clock
 * observation. An unkeyed request digest is not authentication, PKI or legal proof.
 * @collaboration Wilson Khanyezi & AI Engineering — Designed the atomic queue and seal parity.
 * @epitome Canonical Python EOS HTTP transport; no browser authority is issued.
 * @institutional Tenant headers are selected only after EOS bootstrap. Server
 * authentication and authorization remain independent of browser digests.
 */
const api = axios.create({
  baseURL: '/api',
  withCredentials: true,
  headers: {
    'Content-Type': 'application/json',
    'X-Quantum-Verified': 'true',
  },
  timeout: 15000,
});

// Only business routes whose canonical Python EOS contract requires selected
// tenant scope are interlocked. Authentication/bootstrap, tenant discovery,
// SYSTEM bootstrap and public recovery remain unblocked.
const TENANT_SCOPED_SOURCE_ROUTE = /^\/(?:projects|my-work|attention|crm|engineering\/local-tests|__hr_calendar_sidecar\/hr|wilsy-ai\/(?:history|dock))(?:[/?#]|$)/i;

const SOURCE_BACKOFF_MS = Number(import.meta.env?.VITE_SOURCE_BACKOFF_MS || 45000);
const sourceBackoffUntil = new Map();

// Active tenant transport context is set only after EOS workspace-bootstrap
// revalidates the authenticated principal and its current tenant membership.
let activeTenantTransportId = null;
const MODEL_DEBUG = import.meta.env.VITE_WILSY_MODEL_DEBUG === '1';
const RESERVED_TENANT_SCOPE_VALUES = new Set([
  'DEFAULT', 'GLOBAL', 'GLOBAL_ROOT', 'MASTER', 'ROOT',
  'SOVEREIGN_ROOT', 'WILSY', 'WILSY_GLOBAL_ROOT', 'WILSY_SOVEREIGN_ROOT',
]);

/**
 * @description Validate transport identifier syntax only, never tenant admission.
 * @collaboration AuthProvider and source clients; EOS validates every tenant.
 * @returns {boolean} Whether the selector has canonical transport shape.
 * @institutional No persistence, transaction, IAM or financial authority.
 */
export const isCanonicalTenantTransportId = (tenantId) => (
  typeof tenantId === 'string'
  && tenantId === tenantId.trim()
  && tenantId.length > 0
  && !RESERVED_TENANT_SCOPE_VALUES.has(tenantId.toUpperCase())
  && /^[A-Za-z0-9][A-Za-z0-9._:-]{0,199}$/.test(tenantId)
);


/**
 * @description Anchor or clear the exact EOS-bootstrap tenant transport selector.
 * @collaboration AuthProvider owns promotion; projections consume this client.
 * @institutional Changes clear source backoff so one session's degraded reads
 * cannot mask another session's sources. This setter grants no membership/IAM.
 * @param {string|null} tenantId Revalidated tenant ID or explicit invalidation.
 * @returns {void}
 * @throws {Error} For a malformed or reserved selector.
 */
export const setActiveTenantTransportId = (tenantId) => {
  if (tenantId === null || tenantId === undefined || tenantId === '') {
    activeTenantTransportId = null;
    sourceBackoffUntil.clear();
    return;
  }
  if (!isCanonicalTenantTransportId(tenantId)) {
    throw new Error('ACTIVE_TENANT_TRANSPORT_CONTEXT_INVALID');
  }
  if (activeTenantTransportId !== tenantId) sourceBackoffUntil.clear();
  activeTenantTransportId = tenantId;
};

/**
 * @function getSourceBackoffKey
 * @description Builds a stable cache key for degraded GET sources so React development duplicate effects do not reflood 503 endpoints.
 * @param {Object} config - Axios request config.
 * @returns {string} Source backoff key.
 * @collaboration AI Engineering (2026-08-14) — Source backoff protection.
 * @epitome Prevents cascading failures during upstream service degradation.
 * @institutional Maintains stability during network anomalies.
 */
const getSourceBackoffKey = (config = {}) => {
  const method = String(config.method || 'get').toUpperCase();
  const url = String(config.url || '');
  const params = config.params ? JSON.stringify(sortKeys(config.params)) : '';
  return `${method}:${url}:${params}`;
};

/**
 * @function isSourceBackoffEligible
 * @description Determines whether a routine dashboard read may be suppressed.
 * Security-critical authentication and admission reads never enter this cache.
 * @param {Object} config - Axios request config.
 * @returns {boolean} True when the request is a safe source‑read GET.
 * @collaboration AI Engineering (2026-08-14) — Degradation detection.
 * @epitome Allows the cockpit to remain responsive even when upstream services are unreachable.
 * @institutional Critical for SOC2 §CC7.2 availability controls.
 */
/**
 * @function isIdentityContinuityRead
 * @description Security-critical reads are never replaced by a locally
 * fabricated 503. A fresh EOS response is required for session restoration,
 * MFA-to-session promotion, SYSTEM bootstrap and covenant admission.
 * @param {Object} config - HTTP request transport configuration.
 * @returns {boolean} True for the narrow fail-closed authority-read routes.
 * @authority Client routing only; server authorization always applies.
 * @tenant Exact current session context is still revalidated by Python EOS.
 * @idempotency GET only, never mutates server state.
 * @financial No execution or settlement authority.
 */
const isIdentityContinuityRead = (config = {}) => {
  const path = String(config.url || '')
    .split(/[?#]/, 1)[0]
    .replace(/^\/?(?:api\/)?/, '/');
  return (
    /^\/auth(?:\/|$)/i.test(path)
    || /^\/system-services\/workspace-bootstrap(?:\/|$)/i.test(path)
    || /^\/legal-acceptance\/status(?:\/|$)/i.test(path)
  );
};

const isSourceBackoffEligible = (config = {}) => (
  String(config.method || 'get').toLowerCase() === 'get'
  && !config.forceNetworkRetry
  && !config.disableSourceBackoff
  && !isIdentityContinuityRead(config)
);

/**
 * @function isDegradedSourceFailure
 * @description Treats 503 service unavailabilities and timeouts as source‑silent reads eligible for short local backoff.
 * @param {Error} error - Axios error object.
 * @returns {boolean} True when the source is degraded rather than operator‑auth failed.
 * @collaboration AI Engineering (2026-08-14) — Degradation classification.
 * @epitome Differentiates network degradation from authentication failures.
 * @institutional Prevents false security alerts during transient network issues.
 */
const isDegradedSourceFailure = (error = {}) => (
  error.response?.status === 503
  || error.code === 'ECONNABORTED'
  || String(error.message || '').toLowerCase().includes('timeout')
);

/**
 * @function buildSourceBackoffError
 * @description Constructs an axios‑shaped local rejection for a suppressed degraded source read.
 * @param {Object} config - Axios request config.
 * @returns {Error} Formatted backoff error.
 * @collaboration AI Engineering (2026-08-14) — Backoff error construction.
 * @epitome Provides a clean, non‑noisy rejection for suppressed requests.
 * @institutional Ensures console logs remain actionable.
 */
const buildSourceBackoffError = (config = {}) => {
  const error = new Error('SOURCE_BACKOFF_ACTIVE');
  error.config = config;
  error.isSourceBackoff = true;
  error.response = {
    status: 503,
    data: {
      success: false,
      code: 'SOURCE_BACKOFF_ACTIVE',
      message: 'Source recently returned 503. Local backoff is preserving the cockpit from duplicate degraded probes.',
      sourceStatus: 'SOURCE_SILENT'
    }
  };
  return error;
};

// ============================================================================
// 🔑 TOKEN STORAGE STANDARDISATION (Single Source of Truth)
// ============================================================================

const TOKEN_KEY = 'wilsy_auth_token';
const REFRESH_TOKEN_KEY = 'wilsy_refresh_token';

/**
 * @function getStoredToken
 * @description Retrieves the active sovereign authentication token from client storage, stripping extraneous JSON quotes.
 * @returns {string|null} Sanitized access token or null.
 * @collaboration AI Engineering (2026-08-14) — Token abstraction.
 * @epitome Guarantees consistent token retrieval across all storage layers.
 * @institutional Required for secure session management.
 */
const getStoredToken = () => {
  try {
    const raw = localStorage.getItem(TOKEN_KEY) || localStorage.getItem('token') || sessionStorage.getItem('token');
    if (!raw || raw === 'undefined' || raw === 'null') return null;
    return raw.replace(/^["']|["']$/g, '');
  } catch (err) {
    console.error('[BRIDGE] Error retrieving stored token:', err);
    return null;
  }
};

/**
 * @function getStoredRefreshToken
 * @description Retrieves the stored refresh token securely.
 * @returns {string|null} Sanitized refresh token or null.
 * @collaboration AI Engineering (2026-08-14) — Refresh token abstraction.
 * @epitome Enables token renewal without user re‑authentication (when implemented).
 * @institutional Supports GDPR §32 session continuity.
 */
const getStoredRefreshToken = () => {
  try {
    const raw = localStorage.getItem(REFRESH_TOKEN_KEY);
    if (!raw || raw === 'undefined' || raw === 'null') return null;
    return raw.replace(/^["']|["']$/g, '');
  } catch (err) {
    console.error('[BRIDGE] Error retrieving refresh token:', err);
    return null;
  }
};

/**
 * @function purgeTokens
 * @description Erases all authentication and session artifacts upon credential expiration or security violation.
 * @collaboration AI Engineering (2026-08-14) — Token cleanup.
 * @epitome Enforces immediate session invalidation during security events.
 * @institutional Complies with SOC2 §CC7.2 incident response.
 */
const purgeTokens = () => {
  try {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(REFRESH_TOKEN_KEY);
    localStorage.removeItem('token');
    localStorage.removeItem('accessToken');
    localStorage.removeItem('jwt');
    sessionStorage.removeItem('token');
  } catch (err) {
    console.error('[BRIDGE] Error purging tokens:', err);
  }
};

// ============================================================================
// ⏱️ SERVER‑TIME SYNCHRONISATION (Millisecond Precision)
// ============================================================================

let serverTimeOffset = 0;
const TIME_SYNC_INTERVAL = 5 * 60 * 1000;

/**
 * @function syncServerTime
 * @description Queries the kernel health endpoint to calculate the exact drift between local client time and the server master clock.
 * @returns {Promise<void>}
 * @collaboration AI Engineering (2026-08-14) — Time sync.
 * @epitome Enables cryptographic seal parity with backend.
 * @institutional Required for SHA3‑512 integrity verification.
 */
const syncServerTime = async () => {
  try {
    const start = Date.now();
    const response = await axios.get('/api/kernel', { timeout: 5000 });
    const serverTimestamp = response.data?.timestamp || response.headers['date'];
    if (serverTimestamp) {
      const serverTime = new Date(serverTimestamp).getTime();
      const roundTrip = Date.now() - start;
      serverTimeOffset = serverTime - (start + roundTrip / 2);
    }
  } catch (err) {
    if (MODEL_DEBUG) console.info('[TIME-SYNC] KERNEL_CLOCK_SOURCE_UNAVAILABLE');
  }
};

/**
 * @function getSyncedTimestamp
 * @description Returns an ISO timestamp adjusted by the server time offset.
 * @returns {string} Synchronized ISO timestamp.
 * @collaboration AI Engineering (2026-08-14) — Time offset application.
 * @epitome Provides a reliable timestamp for cryptographic signing.
 * @institutional Critical for audit trail integrity.
 */
const getSyncedTimestamp = () => {
  const now = Date.now() + serverTimeOffset;
  return new Date(now).toISOString();
};

syncServerTime();
setInterval(syncServerTime, TIME_SYNC_INTERVAL);

// AuthProvider remains the sole refresh/promotion owner. This registration is
// an in-memory callback, not a credential store or an alternate authority.
let sessionRefreshHandler = null;

/**
 * @description Register the active provider's refresh callback; return owner-safe cleanup.
 * @collaboration AuthProvider refreshes via EOS and revalidates the workspace.
 * @institutional Transport never issues/promotes credentials; stale owners cannot
 * unregister a newer callback. No IAM, transaction or financial authority exists here.
 * @param {Function} handler Current provider callback receiving the failed bearer.
 * @returns {Function} Unregister this exact callback only.
 * @throws {TypeError} If the supplied owner is not callable.
 */
api.registerSessionRefreshHandler = (handler) => {
  if (typeof handler !== 'function') throw new TypeError('SESSION_REFRESH_OWNER_REQUIRED');
  sessionRefreshHandler = handler;
  return () => { if (sessionRefreshHandler === handler) sessionRefreshHandler = null; };
};

// ============================================================================
// 🧹 DETERMINISTIC SORTING (For Seal Parity)
// ============================================================================

/**
 * @function sortKeys
 * @description Recursively sorts object keys alphabetically to guarantee deterministic cryptographic hashing parity with backend Python endpoints.
 * @param {Any} obj - Data payload.
 * @returns {Any} Key‑sorted payload.
 * @collaboration AI Engineering (2026-08-14) — Deterministic sorting.
 * @epitome Critical for seal consistency across frontend and backend.
 * @institutional Required for SHA3‑512 signature verification.
 */
const sortKeys = (obj) => {
  if (obj === null || typeof obj !== 'object') return obj;
  if (Array.isArray(obj)) return obj.map(sortKeys);
  return Object.keys(obj).sort().reduce((acc, key) => {
    acc[key] = sortKeys(obj[key]);
    return acc;
  }, {});
};

// ============================================================================
// 🛡️ INTERCEPTORS – FORENSIC SEALING & ROUTING
// ============================================================================

api.interceptors.request.use(
  async (config) => {
    config.metadata = { startTime: performance.now() };

    // Standardize URL formatting to match FastAPI router endpoints
    if (config.url) {
      config.url = config.url.replace(/^\/?api\//, '/');
      if (!config.url.startsWith('/')) config.url = '/' + config.url;
    }

    if (isSourceBackoffEligible(config)) {
      const backoffKey = getSourceBackoffKey(config);
      const blockedUntil = sourceBackoffUntil.get(backoffKey) || 0;
      if (Date.now() < blockedUntil) {
        return Promise.reject(buildSourceBackoffError(config));
      }
    }

    // A caller may supply a freshly verified candidate bearer during MFA-to-session
    // promotion. Preserve that explicit credential for server-side revalidation;
    // never silently replace its identity with a possibly stale browser-stored token.
    // This is transport preservation only: Python EOS remains the sole authority.
    const suppliedAuthorization = typeof config.headers?.get === 'function'
      ? config.headers.get('Authorization')
      : config.headers?.Authorization || config.headers?.authorization;
    const authorizationValue = (
      typeof suppliedAuthorization === 'string'
        ? suppliedAuthorization.trim()
        : ''
    );
    // Only a non-empty bearer credential is an explicit candidate. Malformed
    // values cannot suppress the current session bearer.
    const explicitBearer = /^Bearer\s+(\S+)$/i.exec(authorizationValue);
    const hasSuppliedAuthorization = Boolean(explicitBearer && !/^(undefined|null)$/i.test(explicitBearer[1]));
    const token = getStoredToken();
    const storedToken = typeof token === 'string' ? token.trim() : '';
    const hasStoredToken = (
      storedToken.length > 0
      && !/^(undefined|null)$/i.test(storedToken)
    );

    if (!config.skipAuth && !hasSuppliedAuthorization && hasStoredToken) {
      config.headers.Authorization = `Bearer ${storedToken}`;
    } else if (!hasSuppliedAuthorization) {
      if (typeof config.headers?.delete === 'function') {
        config.headers.delete('Authorization');
      } else {
        delete config.headers.Authorization;
        delete config.headers.authorization;
      }
    }

    if (
      /^\/(?:legal-acceptance|company-operating-documents)(?:\/|$)/i.test(config.url || '')
      && !hasSuppliedAuthorization && (!hasStoredToken || config.skipAuth)
    ) {
      const missing = new Error('AUTHENTICATION_REQUIRED');
      missing.code = 'AUTHENTICATION_REQUIRED';
      missing.config = config;
      missing.isClientAuthGuard = true;
      throw missing;
    }

    // Tenant-scoped business reads must never run with an absent or stale
    // selector while AuthProvider restores an EOS-issued session. The guard
    // prevents false HTTP 403 "connection lost" reports on navigation.
    // It cannot grant access; Python EOS independently authorizes every read.
    if (TENANT_SCOPED_SOURCE_ROUTE.test(config.url || '')
        && (!activeTenantTransportId || !isCanonicalTenantTransportId(activeTenantTransportId))) {
      const missingScope = new Error('VERIFIED_TENANT_CONTEXT_REQUIRED');
      missingScope.code = 'VERIFIED_TENANT_CONTEXT_REQUIRED';
      missingScope.config = config;
      missingScope.isClientAuthGuard = true;
      throw missingScope;
    }

    // Attach tenant scope only after EOS workspace-bootstrap revalidation.
    if (activeTenantTransportId) {
      config.headers['X-Tenant-ID'] = activeTenantTransportId;
    } else if (typeof config.headers?.delete === 'function') {
      config.headers.delete('X-Tenant-ID');
      config.headers.delete('x-tenant-id');
    } else {
      delete config.headers['X-Tenant-ID'];
      delete config.headers['x-tenant-id'];
    }

    // 🛡️ Expanded public paths to include all auth endpoints, including MFA/OTP.
    const isPublicPath = /^\/status$/i.test(config.url)
      || /^\/kernel$/i.test(config.url)
      || /^\/telemetry\/(pulse|event|error|boardroom)$/i.test(config.url)
      || /^\/auth\/verify-token$/i.test(config.url)
      || /^\/auth\/discover$/i.test(config.url)
      || /^\/auth\/login$/i.test(config.url)
      || /^\/auth\/global\/(?:login|verify-mfa|refresh)$/i.test(config.url)
      || /^\/auth\/sovereign-login$/i.test(config.url)
      || /^\/auth\/register$/i.test(config.url)
      || /^\/auth\/refresh$/i.test(config.url)
      || /^\/auth\/refresh-token$/i.test(config.url)
      || /^\/auth\/validate-mfa-setup$/i.test(config.url)
      || /^\/auth\/verify-otp$/i.test(config.url)
      || /^\/auth\/verify-3fa$/i.test(config.url)
      || /^\/auth\/otp\/verify$/i.test(config.url)
      || /^\/auth\/otp\/send$/i.test(config.url)
      || /^\/auth\/request-password-reset$/i.test(config.url)
      || /^\/auth\/recovery-contact\/verify$/i.test(config.url)
      || /^\/auth\/reset-password$/i.test(config.url);

    if (!isPublicPath) {
      const traceId = generateTraceAnchor ? generateTraceAnchor() : `TRC-${Date.now()}`;
      const timestamp = getSyncedTimestamp();
      const nonce = `NONCE-${Date.now()}-${Math.random().toString(36).substring(2, 8)}`;

      // Strict server-owned request contracts must retain the exact caller
      // payload. Forensic time remains transport evidence in the dedicated
      // x-forensic-timestamp header and request seal; it is not legal body truth.
      const preservesCanonicalRequestBody = (
        /^\/legal-acceptance\/accept$/i.test(config.url)
        || /^\/company-operating-documents\/(?:reader-grants|(?:MISSION|STRATEGY)\/(?:drafts|submit|publish)|STRATEGY\/(?:founder-drafts|founder-submit|founder-ratify|founder-project-links|project-links))$/i.test(config.url)
        || /^\/system-services\/security-incident-assignments\/[^/]+\/(?:accept|decline)$/i.test(config.url)
        || /^\/crm\/owner-workspace\/work-items(?:\/[^/]+(?:\/(?:complete|status|cancel))?)?$/i.test(config.url)
        // C1B reasoning accepts only prompt; forensic time remains in headers.
        // HR Organization commands are strict Pydantic models. No transport
        // timestamp belongs in request JSON; forensic evidence stays in headers.
        || (/^\/hr\/workforce\/(?:structure|assignments)(?:\/|$)/i.test(config.url)
          && ['POST', 'PATCH', 'PUT'].includes((config.method || '').toUpperCase()))
        // Hiring profile, candidate, assessment, interview and offer commands
        // have strict EOS body contracts. The forensic timestamp, nonce,
        // trace and request seal stay in headers; never append body.timestamp.
        || (/^\/hr\/(?:hiring|candidate-enrollments|candidate-principal-activation|candidate-capacity)(?:\/|$)/i.test(config.url)
          && ['POST', 'PATCH', 'PUT'].includes((config.method || '').toUpperCase()))
        // Engineering recovery uses an empty proposal body or an exact approval
        // command. Never turn proposal reads into mutations by adding timestamp.
        || (/^\/engineering\/local-tests\/hr-company\/applicant-profile-recovery\/?$/i.test(config.url)
          && (config.method || '').toUpperCase()==='POST')
        // Tenant agreement preparation is a strict revision-only Pydantic body.
        // Keep forensic clock and nonce in headers, not as JSON timestamp.
        || (/^\/hr\/employment-agreements\/offers\/[A-Za-z0-9._:-]+\/preparations\/?$/i.test(config.url)
          && (config.method || '').toUpperCase()==='POST')
        // Canonical HR headcount commands reject unknown Pydantic fields (including body.timestamp).
        // Preserve POST create, /submit and /decision caller bodies; forensic metadata remains headers.
        || (/^\/hr\/headcount-requisitions(?:\/(?:REQ-[A-F0-9]{24})\/(?:submit|decision))?\/?$/i.test(config.url)
          && ['POST', 'PATCH', 'PUT'].includes((config.method || '').toUpperCase()))
        // HR16 Owner Founder declaration accepts exactly four Pydantic fields.
        // Timestamp, nonce, trace and request seal remain signed headers, not JSON.
        || (/^\/hr\/founder\/corporate-evidence\/CEV-[A-F0-9]{32}\/founder-declaration\/?$/i.test(config.url)
          && (config.method || '').toUpperCase()==='POST')
        // Founder appointment-link POST has a strict extra=forbid Pydantic body.
        // Preserve exact source revisions, reason, acknowledgement and idempotency;
        // forensic timestamp/nonce/seal stay in transport headers.
        || (/^\/hr\/founder\/appointment-links\/?$/i.test(config.url)
          && ['POST', 'PATCH', 'PUT'].includes((config.method || '').toUpperCase()))
        // HR17 Founder employment agreement instruction is a strict Pydantic
        // command. Never append forensic body.timestamp: preserve the exact
        // caller payload and carry forensic time solely in signed headers.
        || (/^\/hr\/founder\/employment-instructions\/?$/i.test(config.url)
          && ['POST', 'PATCH', 'PUT'].includes((config.method || '').toUpperCase()))
        // Governed lifecycle commands also use exact strict Pydantic schemas.
        || (/^\/hr\/founder\/employment-instructions\/FEI-[A-F0-9]{32}\/(start-date|cancel)\/?$/i.test(config.url)
          && ['POST', 'PATCH'].includes((config.method || '').toUpperCase()))
        || /^\/wilsy-ai\/reasoning$/i.test(config.url)
        || /^\/wilsy-ai\/history\/session-[a-f0-9-]{36}$/i.test(config.url)
        || /^\/tenant-modules\/(?:operations|intelligence)\/workspace\/work-items(?:\/[^/]+\/complete)?$/i.test(config.url)
        // Python EOS Projects uses strict Pydantic command payloads. Keep
        // create/update/archive body exact; forensic time remains in headers.
        || (/^\/projects(?:\/|$)/i.test(config.url)
          && ['POST', 'PATCH', 'PUT'].includes((config.method || '').toUpperCase()))
        // POS uses extra=forbid Pydantic command contracts. Keep sale, tender,
        // cash, return, refund and assignment bodies canonical; transport
        // forensic evidence remains in the dedicated headers above.
        || (/^\\/pos(?:\\/|$)/i.test(config.url)
          && ['POST', 'PATCH', 'PUT'].includes((config.method || '').toUpperCase()))
      );
      const isMultipartBody = typeof FormData !== 'undefined'
        && config.data instanceof FormData;
      if (isMultipartBody) {
        // api instance defaults to application/json. Axios transforms FormData
        // into JSON if this header survives, causing EOS to see zero 'file'
        // multipart fields (PROJECT_ATTACHMENT_MULTIPART_FIELDS_INVALID).
        // Clearing the value allows the browser's XHR adapter to generate
        // multipart/form-data WITH its unique boundary. Never manufacture it.
        if (typeof config.headers?.setContentType === 'function') {
          config.headers.setContentType(undefined);
        } else if (config.headers) {
          delete config.headers['Content-Type'];
          delete config.headers['content-type'];
        }
      }


      if (
        !preservesCanonicalRequestBody
        && !isMultipartBody
        && config.data
        && typeof config.data === 'object'
      ) {
        config.data.timestamp = timestamp;
      }

      const sortedPayload = isMultipartBody ? {} : sortKeys(config.data || {});
      const payloadStr = ['GET', 'DELETE', 'HEAD', 'OPTIONS'].includes(config.method?.toUpperCase()) ? '{}' : JSON.stringify(sortedPayload);

      const message = `${traceId}|${timestamp}|${payloadStr}|${nonce}`;
      const calculatedSeal = sha3_512(message).toLowerCase();

      config.headers['x-trace-id'] = traceId;
      config.headers['x-forensic-timestamp'] = timestamp;
      config.headers['x-cryptographic-nonce'] = nonce;
      config.headers['x-request-seal'] = calculatedSeal;

      // Use throttled bridge logger instead of noisy console.log
      const method = config.method?.toUpperCase() || 'GET';
      bridgeLog(method, config.url);
    }

    return config;
  },
  (error) => Promise.reject(error)
);

// ============================================================================
// 🔄 RESPONSE INTERCEPTOR – 401 HANDLING (SIMPLIFIED – NO REFRESH LOOP)
// ============================================================================

api.interceptors.response.use(
  (response) => {
    // Only AuthProvider may promote an EOS-validated candidate. Other response
    // fields or headers must never replace browser session credentials.
    return response;
  },
  async (error) => {
    const originalRequest = error.config;
    const status = error.response ? error.response.status : null;
    const url = originalRequest?.url || '';

    if (error.isSourceBackoff) {
      return Promise.reject(error);
    }

    if (isDegradedSourceFailure(error) && originalRequest && isSourceBackoffEligible(originalRequest)) {
      sourceBackoffUntil.set(getSourceBackoffKey(originalRequest), Date.now() + SOURCE_BACKOFF_MS);
    }

    // A 401 proves browser-session expiry only when that failed request
    // actually participated in bearer authentication. Public/pre-auth/MFA
    // challenge requests can legitimately return 401 and must never erase a
    // concurrently established authenticated session.
    if (error.response?.status === 401) {
      if (originalRequest?.skipAuthRedirect) {
        return Promise.reject(error);
      }

      const challengePath = /^\/auth\/(?:login|sovereign-login|verify-otp|verify-3fa|validate-mfa-setup|otp\/verify|otp\/send|global\/(?:login|verify-mfa|memberships|select-membership))$/i.test(url);

      if (challengePath) {
        return Promise.reject(error);
      }

      const requestHeaders = originalRequest?.headers;
      const authorization = typeof requestHeaders?.get === 'function'
        ? requestHeaders.get('Authorization')
        : requestHeaders?.Authorization || requestHeaders?.authorization;

      const carriedBearer = (
        typeof authorization === 'string'
        && /^Bearer\s+\S+$/i.test(authorization.trim())
      );

      if (!carriedBearer) {
        return Promise.reject(error);
      }

      const canonical = api.defaults?.headers?.common?.Authorization;
      const stored = getStoredToken();
      const current = typeof canonical === 'string' && /^Bearer\s+\S+$/i.test(canonical)
        ? canonical : (stored ? 'Bearer ' + stored : null);
      // A late denial belongs to the request's credential, not automatically
      // to whichever principal/capacity is now active in the browser.
      if (
        !current || authorization.trim() !== current
        || (stored && authorization.trim() !== 'Bearer ' + stored)
      ) return Promise.reject(error);

      // Only the current session owner may rotate credentials. Explicit MFA
      // candidate reads opt out above; refresh failures never retry recursively.
      if (sessionRefreshHandler && !originalRequest._sessionRefreshRetried) {
        originalRequest._sessionRefreshRetried = true;
        const owner = sessionRefreshHandler;
        try {
          const renewed = await owner(authorization.trim());
          const anchored = api.defaults?.headers?.common?.Authorization;
          if (owner !== sessionRefreshHandler || typeof renewed !== 'string'
              || !renewed || anchored !== 'Bearer ' + renewed
              || getStoredToken() !== renewed || originalRequest.signal?.aborted) {
            return Promise.reject(error);
          }
          if (typeof originalRequest.headers?.set === 'function') {
            originalRequest.headers.set('Authorization', anchored);
          } else {
            originalRequest.headers.Authorization = anchored;
          }
          return api(originalRequest);
        } catch {
          // Provider owns fail-closed invalidation; do not purge a newer session
          // after logout/login, capacity switch or refresh failure.
          return Promise.reject(error);
        }
      }

      purgeTokens();
      if (api.defaults?.headers?.common) delete api.defaults.headers.common.Authorization;
      setActiveTenantTransportId(null);
      window.dispatchEvent(new CustomEvent('wilsy:session-invalidated'));

      return Promise.reject(error);
    }

    return Promise.reject(error);
  }
);

// ============================================================================
// 📊 STATEMENT API FUNCTIONS
// ============================================================================

/**
 * @function requestPasswordRecovery
 * @description Submits the exact unauthenticated recovery-request payload to the
 *     canonical Python request endpoint. The server response is intentionally
 *     generic and does not reveal account, verified-contact, issuance, or
 *     delivery truth.
 * @param {Object} input - Transport-only recovery request inputs.
 * @param {string} input.tenantId - Selected workspace identifier forwarded as tenant_id.
 * @param {string} input.email - Work email forwarded as the lookup value.
 * @returns {Promise<Object>} Axios response; successful status is 202 with generic copy.
 * @collaboration R10E9 — Consumed only by the governed recovery-request UI.
 * @institutional This method owns transport only; it never creates recovery,
 *     identity, session, role, MFA, tenant, or financial authority.
 */
const requestPasswordRecovery = ({ tenantId, email }) => api.post(
  '/auth/request-password-reset',
  {
    tenant_id: tenantId,
    email,
  },
  { skipAuth: true },
);

/**
 * @function requestRecoveryContactVerification
 * @description Requests email-control verification for the current authenticated
 *     principal. The browser supplies no email, tenant, principal, or token body;
 *     Python EOS derives durable principal/email authority from ACCESS identity.
 * @returns {Promise<Object>} Axios response with bounded verification status.
 * @institutional Transport only; requires the existing authenticated bearer and
 *     cannot create verified-contact authority by itself.
 */
/** SMTP-independent current-principal recovery-contact evidence readback. */
const getRecoveryContactStatus = () => api.get('/auth/recovery-contact/status');

const requestRecoveryContactVerification = () => api.post(
  '/auth/recovery-contact/request-verification',
  {},
);

/**
 * @function completeRecoveryContactVerification
 * @description Submits one public tenant selector and transient verification
 *     capability from the governed email link. Successful completion is bodyless
 *     HTTP 204 and creates no authenticated browser session.
 * @param {Object} input - Verification completion transport values.
 * @param {string} input.tenantId - Tenant lookup selector.
 * @param {string} input.verificationToken - Single-use email-control capability.
 * @returns {Promise<Object>} Axios response; success contains no authority body.
 * @institutional Transport only; Python EOS owns verification/contact truth.
 */
const completeRecoveryContactVerification = ({ tenantId, verificationToken }) => api.post(
  '/auth/recovery-contact/verify',
  {
    tenant_id: tenantId,
    verification_token: verificationToken,
  },
  { skipAuth: true },
);

/**
 * @function resetPassword
 * @description Submits the exact unauthenticated recovery completion payload to
 *     the canonical Python reset endpoint and accepts its bodyless 204 result.
 * @param {Object} input - Transport-only reset inputs.
 * @param {string} input.tenantId - Tenant selector forwarded as tenant_id.
 * @param {string} input.recoveryToken - Single-use capability forwarded unchanged.
 * @param {string} input.newPassword - Proposed password forwarded unchanged.
 * @returns {Promise<Object>} Axios response; successful responses contain no body.
 * @collaboration R10D6 — Consumed by the future reset UI; the server owns
 *     recovery lifecycle, password policy, hashing, revision, and revocation.
 * @institutional This method owns transport only and never grants identity,
 *     session, role, MFA, financial, or other authority.
 */
const resetPassword = ({ tenantId, recoveryToken, newPassword }) => api.post(
  '/auth/reset-password',
  {
    tenant_id: tenantId,
    recovery_token: recoveryToken,
    new_password: newPassword,
  },
  { skipAuth: true },
);

/**
 * @function getStatements
 * @description Retrieves a list of statements with optional filters.
 * @param {Object} params - Query parameters (tenantId, clientId, period, startDate, endDate, limit, skip)
 * @returns {Promise} Axios response with statement list.
 * @collaboration Wilsy OS Core (2026-07-30)
 * @epitome Enables investor‑ready statement retrieval.
 * @institutional Required for SOC2 §CC7.2 reporting.
 */
const getStatements = (params = {}) => {
  return api.get('/statements', { params });
};

/**
 * @function generateStatement
 * @description Generates a new statement for a given tenant/client/period.
 * @param {Object} data - { clientId, period, startDate, endDate, currency }
 * @returns {Promise} Axios response with the created statement.
 * @collaboration Wilsy OS Core (2026-07-30)
 * @epitome Provides on‑demand statement generation for billing/finance.
 * @institutional Supports regulatory reporting.
 */
const generateStatement = (data) => {
  return api.post('/statements/generate', data);
};

/**
 * @function sealStatement
 * @description Seals an existing statement with cryptographic finality.
 * @param {string} statementId - ID of the statement to seal.
 * @param {Object} options - { jurisdiction, anchorExternally }
 * @returns {Promise} Axios response with the sealed statement.
 * @collaboration Wilsy OS Core (2026-07-30)
 * @epitome Provides irreversible cryptographic finality to statements.
 * @institutional Meets GDPR §32 data integrity requirements.
 */
const sealStatement = (statementId, options = {}) => {
  return api.post(`/statements/${statementId}/seal`, options);
};

/**
 * @function exportStatement
 * @description Exports a statement in the specified format (json, xml). For PDF, use exportStatementPdf.
 * @param {string} statementId - ID of the statement to export.
 * @param {string} format - 'json' | 'xml'
 * @returns {Promise} Axios response with export result (file path or data).
 * @collaboration Wilsy OS Core (2026-07-30)
 * @epitome Enables multi‑format statement export for regulatory compliance.
 * @institutional Supports various audit formats.
 */
const exportStatement = (statementId, format = 'json') => {
  return api.get(`/statements/${statementId}/export`, { params: { format } });
};

/**
 * @function exportStatementPdf
 * @description Exports a statement as a PDF using the enterprise PDF engine.
 * @param {string} statementId - ID of the statement to export.
 * @returns {Promise} Axios response with blob data (application/pdf).
 * @collaboration Wilsy OS Core (2026-07-30)
 * @epitome Provides enterprise‑grade PDF generation for investor/regulator delivery.
 * @institutional Essential for investor‑ready documentation.
 */
const exportStatementPdf = (statementId) => {
  return api.get(`/statements/${statementId}/export-pdf`, {
    responseType: 'blob',
  });
};

/**
 * @function verifyStatementSeal
 * @description Verifies the cryptographic integrity of a statement's seal.
 * @param {string} statementId - ID of the statement to verify.
 * @returns {Promise} Axios response with { valid: boolean }.
 * @collaboration Wilsy OS Core (2026-07-30)
 * @epitome Allows independent verification of statement authenticity.
 * @institutional Supports audit and regulatory reviews.
 */
const verifyStatementSeal = (statementId) => {
  return api.post(`/statements/${statementId}/verify`);
};

// ============================================================================
// 🚀 EXPORTS
// ============================================================================

export default api;
export {
  requestPasswordRecovery,
  requestRecoveryContactVerification,
  getRecoveryContactStatus,
  completeRecoveryContactVerification,
  resetPassword,
  getStatements,
  generateStatement,
  sealStatement,
  exportStatement,
  exportStatementPdf,
  verifyStatementSeal
};

/**
 * ARTIFACT: client/src/services/api.js
 * VERSION: v74.34.0-POS-STRICT-COMMAND-BODIES
 * AUTHORITY BOUNDARY: browser HTTP transport and transport evidence only
 * TENANT POSTURE: client tenant values remain selectors/projections; server truth is sovereign
 * FAIL-CLOSED POSTURE: strict public recovery/reset bodies are never mutated by forensic metadata
 * FINANCIAL EXECUTION AUTHORITY: none; Kennel EOS remains exclusive
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */


