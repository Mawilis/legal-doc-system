/**
 * CHANGELOG: v1.41.0-HR21-CANONICAL-CALENDAR-READ-ROUTE routes exact-tenant interview calendar GET readback through the read-only loopback sidecar; bearer authorization and strict EOS response validation remain intact.
 * CHANGELOG: v1.40.0-READ-ONLY-RECONCILIATION-DIAGNOSTICS adds the reasoned candidate-source rebind command and stale evidence response validation.
 * CHANGELOG: v1.38.0-CALENDAR-QUEUE-TRANSPORT restores exact-revision assigned-interviewer calendar queue transport and receipt checks.
 * CHANGELOG: v1.37.0-CANDIDATE-ENROLLMENT-READBACK reads the governed maker-checker enrollment projection for HR onboarding without granting identity, activation or consent authority.
 * HISTORICAL CHANGELOG: v1.36.0-INTERVIEWER-ROLE-CONTEXT validates optional source-backed workforce job titles on named panel options without exposing principal IDs or changing booking authority.
 * TITLE: WILSY OS Tenant-Scoped HR Client Transport
 * VERSION: v1.41.0-HR21-CANONICAL-CALENDAR-READ-ROUTE
CHANGELOG: v1.40.0-READ-ONLY-RECONCILIATION-DIAGNOSTICS exposes a tenant-scoped read-only interview reconciliation blocker projection with response scope validation; it grants no mutation capability.
 * CHANGELOG: v1.40.0-READ-ONLY-RECONCILIATION-DIAGNOSTICS Adds reasoned interview source reconciliation transport and validates stale invitation, portal and consent projections.
 * AUTHORITY: Wilsy OS Core Governance
 * EPITOME: Transports HR reads and commands while preserving unavailable-source
 *          failures as errors and reserving all business authority for Python EOS.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/services/hrService.js
 * COLLABORATION / OWNERSHIP: Consumed by HrDashboard; shared API, telemetry,
 *                            logger and retry/circuit utilities remain upstream.
 * CERTIFICATION / UPDATE DATE: 2026-12-18
 * CHANGELOG: v1.36.0-INTERVIEWER-ROLE-CONTEXT validates optional source-backed workforce job titles on named panel options without exposing principal IDs or changing booking authority.
 * CHANGELOG: v1.34.1-ISOLATED-APPLICANT-BRIDGE routes three synthetic applicant operations through an exact-scope loopback manifest.
 * CHANGELOG: v1.34.0-HR-CONSENT-READINESS-TRANSPORT validates exact candidate/interview/revision scope and a strict source-owned candidate opt-in/enrollment readiness enum before queueing invitations; does not create consent or infer provider delivery.
 * CHANGELOG: v1.34.0-HR-CONSENT-READINESS-TRANSPORT validates exact candidate/tenant/actor bounded name-only panel options and refuses stale or unscoped choices.\n * HISTORICAL CHANGELOG: v1.32.0-HR21-OWN-CALENDAR-DISCOVERY-TRANSPORT validates bounded own-principal calendar connection pages for durable status across sessions.\n * HISTORICAL CHANGELOG: v1.31.0-HR21-CALENDAR-OAUTH-TRANSPORT introduces exact-tenant self-enrollment start/complete/read/revoke calendar consent transport without sending tokens, tenant or actor in request body.\n * HISTORICAL CHANGELOG: v1.30.0-HR21-CALENDAR-EVENT-STATUS-TRANSPORT validates exact tenant/interview event-outbox status pages and rejects arbitrary provider-verified claims.
 * HISTORICAL CHANGELOG: v1.29.0-HR20-EVIDENCE-UPLOAD-OUTCOME preserves provisional HTTP 202 evidence-upload outcomes and sends explicit raw evidence media type, preventing them from becoming generic receipt errors.
 * HISTORICAL CHANGELOG: v1.28.0-HR20-CANDIDATE-ACTIVITY-TRANSPORT reads exact-tenant paginated immutable candidate event metadata with source validation and no applicant PII.
 * HISTORICAL CHANGELOG: v1.27.0-HR20-CANDIDATE-EXACT-SERVER-FACETS forwards only canonical exact candidate/requisition/stage facets to the authorized EOS candidate list reader.
 * HISTORICAL CHANGELOG: v1.26.1-HR19-NAMED-OFFER-READ-EXPORT exposes the existing exact-tenant offers reader to the onboarding preparation workspace, without changing EOS routes or IAM.
 * HISTORICAL CHANGELOG: v1.26.0-HR19-ROUND-SCORECARD-TRANSPORT adds exact interview-round scoring, sealed readback and page transport tied to approved plan and assigned reviewer.\n * CHANGELOG: v1.25.0-HR19-APPROVED-INTERVIEW-PLAN-TRANSPORT transports source-issued requisition interview plans, exact tenant plan readback and independent maker/checker commands.\n * CHANGELOG:
 *   v1.24.0-HR19-DISPATCH-LEASE-STATE includes source-verifiable IN_FLIGHT state without equating it with provider acceptance.\n *   v1.24.0-HR19-DISPATCH-LEASE-STATE exposes strict source-consent-gated intent and truthful not-queued/queued/proven provider state without fake delivery.\n *   v1.24.0-HR19-DISPATCH-LEASE-STATE binds independently authenticated panel self-confirmation and attendance to exact source revision/readback; never candidate RSVP.\n *   v1.24.0-HR19-DISPATCH-LEASE-STATE adds scorecard-linked reviewer recommendations, read-only panel evidence and separately authorized selection decision/readback transport.\n *   v1.24.0-HR19-DISPATCH-LEASE-STATE adds guarded create, state change, exact record and page reads without network command retry or invitation claims.
 *   HISTORICAL v1.19.0-HR18-ALWAYS-NETWORK-OFFERS-GET ensures every authenticated canonical offers-page GET is attempted against EOS even if the local operational circuit is open; other HR circuits and all server IAM/tenant checks remain intact, and failed source responses still reject.\n *   HISTORICAL v1.18.1-HR18-CANONICAL-SOURCE-RETRY-TRANSPORT disables redundant legacy Axios backoff only on authenticated canonical hiring Offers/Candidates GET; isolated hiring circuit and explicit operator retry continue to control request attempts without IAM, tenant, command or response-contract bypass.\n *   HISTORICAL v1.18.0-HR18-ISOLATED-HIRING-SOURCE-CIRCUITS keeps protected candidate and offers GET reads independently retryable from legacy HR source outages while the deliberate Offers recovery resets only hiring source backoffs.\n *   HISTORICAL v1.17.1-HR18-EXPLICIT-OFFERS-SOURCE-RETRY allows user-initiated retry after a local Offers read backoff, without changing unrelated HR transport or overriding EOS IAM/source truth.\n *   HISTORICAL v1.17.0-HR18-OFFER-READ-CIRCUIT-ISOLATION keeps canonical offers GET recovery independent of unrelated legacy HR transport outages, retaining exact tenant, HTTP denial and strict page validation.\n *   HISTORICAL v1.16.0-HR18-GOVERNED-BATCH-PREVIEW transports only a bounded, read-only exact-revision batch preflight to independently authorized EOS submit/decision/dispatch routes; no bulk command or grant.
 *   HISTORICAL v1.15.0-HR18-OFFERS-SOURCE-FACETS exposes source-only offer facets.\n *   HISTORICAL v1.14.0-HR18-OFFERS-QUERY-FILTERS supports status, offer/candidate identity and sorting.\n *   v1.13.1-STRICT-ONBOARDING-GATES rejects incomplete admission gate keys, task keys and source plan identities before treating EOS preparation readback as verified.
 *   v1.13.0-GOVERNED-ONBOARDING-TRANSPORT — Adds exact-tenant onboarding preparation, operational task CAS and source readback without employment/admission mutation.
 *   v1.12.0-EXACT-SCORECARD-READBACK adds direct immutable scorecard proof and bounded read envelopes with accurate total/hasMore metadata.
 *   v1.11.0-INTERVIEW-SCORECARD-TRANSPORT — Adds source-authorized interview rubric record/read commands with stable no-retry keys and exact-tenant bounded readback.
 *   v1.10.1-REQUISITION-BOUND-INTAKE-TRANSPORT documents the approved requisition identifier required for protected PII custody before candidate intake.
 *   v1.10.0-PROTECTED-APPLICANT-INTAKE-TRANSPORT — Adds explicit, no-retry transport for encrypted applicant custody and server-issued candidate intake without assigning source identity client-side.
 *   v1.9.0-CANDIDATE-EVIDENCE-CUSTODY-TRANSPORT — Adds authenticated raw-binary candidate-evidence upload and exact-version integrity-read adapters; callers must verify upload receipts by source readback.
 *   v1.8.0-EOS-HIRING-COMMAND-TRANSPORT — Adds exact-tenant, caller-idempotent adapters for existing EOS candidate and offer lifecycle commands without automatic mutation retries.
 *   v1.7.0-CANONICAL-HIRING-PAGE-READS — Adds read-only adapters for the canonical Python EOS candidate and offer pages.
 *   v1.6.0-STRICT-HR-PAGE-ENVELOPES — Requires all pagination metadata on object responses; incomplete pages reject instead of deriving an authoritative zero.
 *   v1.5.0-FAILURE-TRANSPARENT-READS — Requires explicit tenant scope, rejects
 *     unavailable/open-circuit/malformed reads instead of returning empty pages,
 *     and keeps business payloads out of failure telemetry.
 * COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2; ISO 27001.
 * SECURITY / PRIVACY POSTURE: Exact tenant is mandatory; errors and telemetry omit
 *                             search text, evidence bytes and HR payloads. Evidence
 *                             streams are never persisted or treated as verified until
 *                             the authenticated EOS exact-version read succeeds.
 * TENANT BOUNDARY: Every request carries one nonempty tenant identifier. Python EOS
 *                  independently authenticates and authorizes that exact tenant.
 * AUTHORITY BOUNDARY: Transport only; no HR, hiring, employment, IAM or payroll
 *                     business authority is created in this module.
 * FINANCIAL AUTHORITY BOUNDARY: No execution or settlement authority; Kennel EOS
 *                               remains exclusively responsible for financial execution.
 */
/* eslint-disable */
import api from './api';
import { broadcastTelemetry } from '../utils/telemetryHelper';
import logger from '../utils/logger';
import { TEL_EVENTS } from '../constants/telemetryConstants';
import {
  withBackoff,
  isTransient,
  createCircuitBreaker
} from '../utils/backoff';

/**
 * HR request circuit breaker shared across this legacy client transport.
 * An open circuit is unavailable source evidence and is always raised to callers.
 */
const hrCircuit = createCircuitBreaker({
  name: 'hr-api',
  failureThreshold: 2,
  coolDownMs: 60_000
});

// Offer reads must not inherit an unrelated HR legacy endpoint outage.
// This circuit never alters the authenticated EOS decision or source-contract gate.
const offerReadCircuit = createCircuitBreaker({
  name: 'hr-hiring-offers-read',
  failureThreshold: 2,
  coolDownMs: 60_000
});

const candidateReadCircuit = createCircuitBreaker({
  name: 'hr-hiring-candidates-read',
  failureThreshold: 2,
  coolDownMs: 60_000
});

/**
 * @description Requires an explicit exact tenant identifier for every HR request.
 * @collaboration All private GET and mutation transport helpers.
 * @institutional Prevents absent browser scope from becoming a root or default tenant.
 * @param {unknown} tenantId - Caller tenant candidate.
 * @returns {string} Validated nonempty exact tenant identifier.
 * @throws {Error} HR_TENANT_SCOPE_REQUIRED when scope is absent or malformed.
 */
const requireTenantScope = (tenantId) => {
  if (
    typeof tenantId !== 'string'
    || tenantId.length === 0
    || tenantId !== tenantId.trim()
  ) {
    const error = new Error('HR_TENANT_SCOPE_REQUIRED');
    error.code = 'HR_TENANT_SCOPE_REQUIRED';
    error.status = 403;
    throw error;
  }
  return tenantId;
};

/**
 * @description Creates a stable transport-contract error without including HR data.
 * @collaboration Read validation and circuit-open handling.
 * @institutional Callers need machine-readable failure truth to render unavailable state.
 * @param {string} code - Stable uppercase error code.
 * @param {number} status - HTTP-equivalent status for client handling.
 * @param {Error} [cause] - Original transport or response error.
 * @returns {Error} Structured client transport error.
 */
const createHrTransportError = (code, status, cause) => {
  const error = new Error(code);
  error.code = code;
  error.status = status;
  if (cause) error.cause = cause;
  return error;
};

/**
 * @description Copies a command body while removing prototype mutation keys.
 * @collaboration Private POST and PUT transport helpers.
 * @institutional Keeps caller data from altering object prototypes before transport.
 * @param {Object} payload - Caller-owned request body.
 * @returns {Object} Safe shallow copy with undefined values omitted.
 */
const sanitizePayload = (payload) => {
  if (!payload || typeof payload !== 'object') return payload;
  return Object.keys(payload).reduce((safe, key) => {
    if (key === '__proto__' || key === 'constructor') return safe;
    if (payload[key] !== undefined) safe[key] = payload[key];
    return safe;
  }, {});
};

/**
 * @description Emits best-effort telemetry after source results without changing command truth.
 * @collaboration HR transport reads and mutations.
 * @institutional A telemetry outage cannot turn a completed EOS command into a false failure.
 * @param {...any} args - Existing broadcastTelemetry arguments.
 * @returns {Promise<void>} Settled telemetry attempt.
 */
const emitTelemetry = async (...args) => {
  try {
    await broadcastTelemetry(...args);
  } catch {
    // Source response and durable command outcome remain authoritative.
  }
};

/**
 * @description Records only bounded source failure metadata and tenant-scoped telemetry.
 * @collaboration HR transport read and mutation error handlers.
 * @institutional Failure evidence must not copy candidate, employee, search or command payloads.
 * @param {Error} error - Source or transport failure.
 * @param {string} context - Endpoint operation label.
 * @param {string} tenantId - Exact requested tenant.
 * @param {string} failureEvent - HR failure event key.
 * @returns {Promise<void>} Settled diagnostic attempt.
 */
const softLogError = async (error, context, tenantId, failureEvent) => {
  const status = Number.isInteger(error?.response?.status)
    ? error.response.status
    : Number.isInteger(error?.status) ? error.status : undefined;
  const candidateCode = error?.code;
  const errorCode = typeof candidateCode === 'string'
    && /^[A-Z0-9_.-]{1,80}$/.test(candidateCode)
    ? candidateCode
    : status ? `HTTP_${status}` : 'HR_API_REQUEST_FAILED';

  if (import.meta.env.DEV) {
    try {
      logger.error?.('[hrService] source request failed', { context, status, errorCode });
    } catch {
      // Diagnostic output is optional and contains no business payload.
    }
  }

  await emitTelemetry(tenantId, failureEvent, 'FRACTURE', context, {
    errorCode,
    status,
    circuit: hrCircuit.getState()
  });
};

/**
 * @description Reads one bounded HR page and preserves HTTP, network and source-contract failures.
 * @collaboration HrDashboard read adapters and exact-tenant HR client consumers.
 * @institutional A real empty EOS result is distinct from unavailable, denied or malformed truth.
 * @param {string} endpoint - API path relative to the shared /api base URL.
 * @param {string} tenantId - Exact authenticated tenant supplied by the caller.
 * @param {Object} params - Bounded paging and search inputs.
 * @param {string} successEvent - Telemetry event for a verified response.
 * @param {string} failureEvent - Telemetry event for source failure.
 * @returns {Promise<Object>} Validated paginated source response, including genuine empty results.
 * @throws {Error} Tenant scope, circuit, authorization, transport or response-contract failure.
 */
const getResource = async (endpoint, tenantId, params = {}, successEvent, failureEvent) => {
  const scopedTenantId = requireTenantScope(tenantId);
  const isCanonicalHiringRead = endpoint === '/hr/hiring/offers'
    || endpoint === '/hr/hiring/candidates';
  const sourceCircuit = endpoint === '/hr/hiring/offers' ? offerReadCircuit
    : endpoint === '/hr/hiring/candidates' ? candidateReadCircuit : hrCircuit;
  // Canonical Offers is a primary operating source, not a background feed.
  // It must always reach the EOS transport on an authenticated read attempt;
  // a locally tripped circuit must not silently hide the request from Network.
  // HTTP 401/403, server 404/503 and malformed source responses still reject.
  if (endpoint !== '/hr/hiring/offers' && !sourceCircuit.allow()) {
    const error = createHrTransportError('HR_API_CIRCUIT_OPEN', 503);
    await softLogError(error, `get${endpoint}`, scopedTenantId, failureEvent);
    throw error;
  }

  try {
    const response = await withBackoff(
      () => api.get(endpoint, {
        params: { tenantId: scopedTenantId, ...params },
        headers: { 'X-Tenant-ID': scopedTenantId },
        // The dedicated hiring read circuit already owns its backoff. The
        // legacy Axios cache otherwise blocks a deliberate retry from
        // reaching EOS for another 45 seconds after this circuit resets.
        // These are GETs only; tenant bearer, IAM and result checks remain.
        ...(isCanonicalHiringRead ? { disableSourceBackoff: true } : {})
      }),
      {
        maxAttempts: 3,
        baseMs: 300,
        maxMs: 8_000,
        retryIf: (error) => {
          const status = error?.response?.status;
          if (status === 404 || status === 401 || status === 403) return false;
          return isTransient(error);
        },
        onRetry: ({ attempt, delay }) => {
          if (import.meta.env.DEV) {
            console.debug(`[hrService] retry ${endpoint} attempt=${attempt + 1} delay=${delay}ms`);
          }
        }
      }
    );

    const data = response?.data;
    const items = Array.isArray(data)
      ? data
      : data && typeof data === 'object'
        ? (Array.isArray(data.items)
          ? data.items
          : Array.isArray(data.data) ? data.data : null)
        : null;
    if (!items) {
      throw createHrTransportError('HR_SOURCE_RESPONSE_INVALID', 502);
    }

    const total = Array.isArray(data) ? items.length : data.total;
    const limit = Array.isArray(data) ? (params.limit ?? 50) : data.limit;
    const offset = Array.isArray(data) ? (params.offset ?? 0) : data.offset;
    const hasMore = Array.isArray(data)
      ? offset + items.length < total
      : data.hasMore;
    if (
      !Number.isSafeInteger(total) || total < items.length
      || !Number.isSafeInteger(limit) || limit < 1
      || !Number.isSafeInteger(offset) || offset < 0
      || typeof hasMore !== 'boolean'
    ) {
      throw createHrTransportError('HR_SOURCE_RESPONSE_INVALID', 502);
    }

    sourceCircuit.success();
    await emitTelemetry(scopedTenantId, successEvent, 'SUCCESS', `get${endpoint}`, {
      count: items.length,
      total,
      hasMore
    });
    return { items, total, limit, offset, hasMore, skipped: false };
  } catch (error) {
    const status = Number.isInteger(error?.response?.status)
      ? error.response.status
      : Number.isInteger(error?.status) ? error.status : undefined;
    const reason = status ? `HTTP_${status}` : 'NETWORK_OR_SOURCE_FAILURE';

    if ([404, 502, 503].includes(status) || !status) {
      sourceCircuit.trip(60_000, reason);
    } else if (status === 401 || status === 403) {
      // Authentication denial is not a transport outage; leave the circuit usable.
      sourceCircuit.success();
    } else {
      sourceCircuit.failure(reason);
    }

    await softLogError(error, `get${endpoint}`, scopedTenantId, failureEvent);
    throw error;
  }
};

/**
 * @description Returns validated records from the shared tenant-scoped page contract.
 * @collaboration HR dropdown and list consumers.
 * @institutional Array convenience never converts a source failure to an empty list.
 * @param {string} endpoint - API path relative to the shared /api base URL.
 * @param {string} tenantId - Exact authenticated tenant.
 * @param {Object} params - Bounded request parameters.
 * @returns {Promise<Array>} Source-owned records, possibly genuinely empty.
 * @throws {Error} On absent scope or any unavailable/invalid source response.
 */
const getResourceArray = async (endpoint, tenantId, params = {}) => {
  const { items } = await getResource(
    endpoint,
    tenantId,
    params,
    TEL_EVENTS.HR.HYDRATION_SUCCESS,
    TEL_EVENTS.HR.HYDRATION_FRACTURE
  );
  return items;
};

/**
 * @description Sends one tenant-scoped HR create command through the shared API client.
 * @collaboration HR mutation forms; Python EOS must authorize and persist the command.
 * @institutional This transport owns no authorization, transaction or idempotency authority.
 * @param {string} endpoint - API path relative to the shared /api base URL.
 * @param {Object} data - Caller command body, prototype-pollution keys removed.
 * @param {string} tenantId - Exact authenticated tenant.
 * @param {string} successEvent - Post-response telemetry event.
 * @param {string} failureEvent - Failure telemetry event.
 * @returns {Promise<Object>} Source response body.
 * @throws {Error} Tenant, authorization, transport or source command failure.
 */
const postResource = async (endpoint, data, tenantId, successEvent, failureEvent) => {
  const scopedTenantId = requireTenantScope(tenantId);
  const sanitized = sanitizePayload(data);
  try {
    const response = await api.post(endpoint, sanitized, {
      headers: { 'X-Tenant-ID': scopedTenantId }
    });
    await emitTelemetry(scopedTenantId, successEvent, 'SUCCESS', 'HR_POST_COMPLETED', {});
    return response?.data;
  } catch (error) {
    await softLogError(error, 'HR_POST_FAILED', scopedTenantId, failureEvent);
    throw error;
  }
};

/**
 * @description Sends one tenant-scoped HR update command through the shared API client.
 * @collaboration HR mutation forms; Python EOS must authorize and persist the command.
 * @institutional This transport owns no authorization, transaction or idempotency authority.
 * @param {string} endpoint - API path relative to the shared /api base URL.
 * @param {Object} data - Caller command body, prototype-pollution keys removed.
 * @param {string} tenantId - Exact authenticated tenant.
 * @param {string} successEvent - Post-response telemetry event.
 * @param {string} failureEvent - Failure telemetry event.
 * @returns {Promise<Object>} Source response body.
 * @throws {Error} Tenant, authorization, transport or source command failure.
 */
const putResource = async (endpoint, data, tenantId, successEvent, failureEvent) => {
  const scopedTenantId = requireTenantScope(tenantId);
  const sanitized = sanitizePayload(data);
  try {
    const response = await api.put(endpoint, sanitized, {
      headers: { 'X-Tenant-ID': scopedTenantId }
    });
    await emitTelemetry(scopedTenantId, successEvent, 'SUCCESS', 'HR_PUT_COMPLETED', {});
    return response?.data;
  } catch (error) {
    await softLogError(error, 'HR_PUT_FAILED', scopedTenantId, failureEvent);
    throw error;
  }
};

/**
 * @description Sends one tenant-scoped HR delete command through the shared API client.
 * @collaboration HR list actions; Python EOS must authorize and persist the command.
 * @institutional This transport owns no authorization, transaction or idempotency authority.
 * @param {string} endpoint - API path relative to the shared /api base URL.
 * @param {string} tenantId - Exact authenticated tenant.
 * @param {string} successEvent - Post-response telemetry event.
 * @param {string} failureEvent - Failure telemetry event.
 * @returns {Promise<void>} Completion after source HTTP acknowledgement.
 * @throws {Error} Tenant, authorization, transport or source command failure.
 */
const deleteResource = async (endpoint, tenantId, successEvent, failureEvent) => {
  const scopedTenantId = requireTenantScope(tenantId);
  try {
    await api.delete(endpoint, { headers: { 'X-Tenant-ID': scopedTenantId } });
    await emitTelemetry(scopedTenantId, successEvent, 'SUCCESS', 'HR_DELETE_COMPLETED', {});
  } catch (error) {
    await softLogError(error, 'HR_DELETE_FAILED', scopedTenantId, failureEvent);
    throw error;
  }
};

// ─── Employees ───────────────────────────────────────────────────────────────
/**
 * @description Reads the tenant employee page.
 * @collaboration HrDashboard and explicitly registered HR client consumers.
 * @institutional Client transport creates no authorization, business truth, transaction or idempotency authority; Python EOS is authoritative.
 * @param {string} tenantId - Exact tenant-scoped request input.
 * @param {Object} params - Exact tenant-scoped request input.
 * @returns {Promise<Object>} Source-owned response or circuit state.
 * @throws {Error} Error when scope is absent, authorization denies, or the source is unavailable; mutations retain the source HTTP contract.
 */
export const getEmployees = (tenantId, params = {}) =>
  getResource('/hr/employees', tenantId, params, TEL_EVENTS.HR.HYDRATION_SUCCESS, TEL_EVENTS.HR.HYDRATION_FRACTURE);

/**
 * @description Reads tenant employee records as an array.
 * @collaboration HrDashboard and explicitly registered HR client consumers.
 * @institutional Client transport creates no authorization, business truth, transaction or idempotency authority; Python EOS is authoritative.
 * @param {string} tenantId - Exact tenant-scoped request input.
 * @param {Object} params - Exact tenant-scoped request input.
 * @returns {Promise<Array>} Source-owned response or circuit state.
 * @throws {Error} Error when scope is absent, authorization denies, or the source is unavailable; mutations retain the source HTTP contract.
 */
export const getEmployeesArray = (tenantId, params = {}) => getResourceArray('/hr/employees', tenantId, params);

/**
 * @description Submits an employee create command to the configured HR route.
 * @collaboration HrDashboard and explicitly registered HR client consumers.
 * @institutional Client transport creates no authorization, business truth, transaction or idempotency authority; Python EOS is authoritative.
 * @param {Object} data - Source command input.
 * @param {string} tenantId - Exact tenant-scoped request input.
 * @returns {Promise<Object>} Source-owned response or circuit state.
 * @throws {Error} Error when scope is absent, authorization denies, or the source is unavailable; mutations retain the source HTTP contract.
 */
export const createEmployee = (data, tenantId) =>
  postResource('/hr/employees', data, tenantId, TEL_EVENTS.HR.EMPLOYEE_CREATED, TEL_EVENTS.HR.ACTION_FRACTURE);

/**
 * @description Submits an employee update command to the configured HR route.
 * @collaboration HrDashboard and explicitly registered HR client consumers.
 * @institutional Client transport creates no authorization, business truth, transaction or idempotency authority; Python EOS is authoritative.
 * @param {string} id - Source command input.
 * @param {Object} data - Source command input.
 * @param {string} tenantId - Exact tenant-scoped request input.
 * @returns {Promise<Object>} Source-owned response or circuit state.
 * @throws {Error} Error when scope is absent, authorization denies, or the source is unavailable; mutations retain the source HTTP contract.
 */
export const updateEmployee = (id, data, tenantId) =>
  putResource(`/hr/employees/${id}`, data, tenantId, TEL_EVENTS.HR.EMPLOYEE_UPDATED, TEL_EVENTS.HR.ACTION_FRACTURE);

/**
 * @description Submits an employee delete command to the configured HR route.
 * @collaboration HrDashboard and explicitly registered HR client consumers.
 * @institutional Client transport creates no authorization, business truth, transaction or idempotency authority; Python EOS is authoritative.
 * @param {string} id - Source command input.
 * @param {string} tenantId - Exact tenant-scoped request input.
 * @returns {Promise<void>} Source-owned response or circuit state.
 * @throws {Error} Error when scope is absent, authorization denies, or the source is unavailable; mutations retain the source HTTP contract.
 */
export const deleteEmployee = (id, tenantId) =>
  deleteResource(`/hr/employees/${id}`, tenantId, TEL_EVENTS.HR.EMPLOYEE_DELETED, TEL_EVENTS.HR.ACTION_FRACTURE);

// ─── Recruitment ─────────────────────────────────────────────────────────────
/**
 * @description Reads the tenant recruitment candidate page.
 * @collaboration HrDashboard and explicitly registered HR client consumers.
 * @institutional Client transport creates no authorization, business truth, transaction or idempotency authority; Python EOS is authoritative.
 * @param {string} tenantId - Exact tenant-scoped request input.
 * @param {Object} params - Exact tenant-scoped request input.
 * @returns {Promise<Object>} Source-owned response or circuit state.
 * @throws {Error} Error when scope is absent, authorization denies, or the source is unavailable; mutations retain the source HTTP contract.
 */
export const getRecruitmentCandidates = (tenantId, params = {}) =>
  getResource('/hr/recruitment/candidates', tenantId, params, TEL_EVENTS.HR.HYDRATION_SUCCESS, TEL_EVENTS.HR.HYDRATION_FRACTURE);

/**
 * @description Reads a bounded candidate page from the canonical Python EOS hiring lifecycle.
 * @collaboration HrDashboard's candidate pipeline read adapter.
 * @institutional Uses existing exact-tenant HR hiring read authority; transport grants no capability.
 * @param {string} tenantId - Exact authenticated tenant.
 * @param {{limit?:number,offset?:number}} params - Bounded page coordinates.
 * @returns {Promise<Object>} Strictly validated source page, including verified empty pages.
 * @throws {Error} On missing scope, EOS denial, unavailable source, open circuit, or malformed response.
 */
export const getHiringCandidates = (tenantId, params = {}) =>
  getResource(
    '/hr/hiring/candidates',
    tenantId,
    {
      limit: params.limit, offset: params.offset,
      ...(params.candidate_id ? {candidate_id:params.candidate_id} : {}),
      ...(params.requisition_id ? {requisition_id:params.requisition_id} : {}),
      ...(params.stage ? {stage:params.stage} : {}),
    },
    TEL_EVENTS.HR.HYDRATION_SUCCESS,
    TEL_EVENTS.HR.HYDRATION_FRACTURE
  );

/**
 * @description Reads a bounded employment-offer page from the canonical Python EOS hiring lifecycle.
 * @collaboration HrDashboard's offer pipeline read adapter.
 * @institutional EOS independently enforces the existing offer-read capability for exact tenant scope.
 * @param {string} tenantId - Exact authenticated tenant.
 * @param {{limit?:number,offset?:number}} params - Bounded page coordinates.
 * @returns {Promise<Object>} Strictly validated source page, including verified empty pages.
 * @throws {Error} On missing scope, EOS denial, unavailable source, open circuit, or malformed response.
 */
export /**
 * @description Preview only a governed bundle of up to 25 current EOS offer revisions.
 * @collaboration HR18 Offers workbench and separately IAM-protected EOS preflight router.
 * @institutional A preflight snapshot is never a bulk approval, send command,
 * signing instruction or employment admission. Transport returns explicit
 * execution_authorized=false without claiming an executable permission grant.
 * @param {'SUBMIT'|'DECIDE'|'QUEUE_DISPATCH'} operation - Independently guarded action.
 * @param {Array<{offer_id:string,expected_revision:number}>} offers - Current exact source rows.
 * @param {string} tenantId - Exact authenticated HR tenant.
 * @returns {Promise<Object>} Non-executable EOS snapshot evidence.
 * @throws {Error} For invalid references, denied IAM, stale snapshot or source outage.
 */
const previewHiringOfferBatch = (operation, offers, tenantId) => {
  const route = {
    SUBMIT: 'submit', DECIDE: 'decision', QUEUE_DISPATCH: 'dispatch',
  }[operation];
  if (!route || !Array.isArray(offers) || offers.length < 1 || offers.length > 25
    || offers.some(row=>!row || typeof row.offer_id!=='string'
      || !/^[A-Za-z0-9][A-Za-z0-9._:-]{0,179}$/.test(row.offer_id)
      || !Number.isSafeInteger(row.expected_revision) || row.expected_revision < 1)
    || new Set(offers.map(row=>row.offer_id)).size !== offers.length) {
    throw createHrTransportError('HR18_BULK_PREFLIGHT_REQUEST_INVALID', 400);
  }
  return postResource(
    `/hr/hiring/offers/bulk/${route}/preflight`,
    {offers:offers.map(row=>({offer_id:row.offer_id,expected_revision:row.expected_revision}))},
    tenantId, TEL_EVENTS.HR.HYDRATION_SUCCESS, TEL_EVENTS.HR.ACTION_FRACTURE,
  );
};

/**
 * @description Fetch an immutable exact-tenant candidate activity page.
 * @param {string} candidateId - Exact source candidate ID.
 * @param {string} tenantId - Current authenticated tenant.
 * @param {{limit?:number,offset?:number}} params - Bounded source pagination.
 * @returns {Promise<object>} Validated event metadata only, never applicant identity or raw snapshots.
 * @throws {Error} Denied, unavailable or malformed source truth.
 */
export const getHiringCandidateActivity = async (candidateId,tenantId,params={}) => {
  const tenant=requireTenantScope(tenantId);
  if(typeof candidateId!=='string'||!candidateId||candidateId.length>180){
    throw createHrTransportError('HR_CANDIDATE_ID_INVALID',400);
  }
  const limit=params.limit??20,offset=params.offset??0;
  if(!Number.isSafeInteger(limit)||limit<1||limit>100||
     !Number.isSafeInteger(offset)||offset<0||offset>1000000){
    throw createHrTransportError('HR_CANDIDATE_ACTIVITY_PAGE_INVALID',400);
  }
  const response=await api.get(
    `/hr/hiring/candidates/${encodeURIComponent(candidateId)}/activity`,
    {headers:{'X-Tenant-ID':tenant},params:{limit,offset}},
  );
  const page=response?.data;
  if(!page||page.tenant_id!==tenant||page.candidate_id!==candidateId||
     !Array.isArray(page.items)||page.limit!==limit||page.offset!==offset||
     !Number.isSafeInteger(page.total)||page.total<page.items.length||
     typeof page.hasMore!=='boolean'||
     page.hasMore!==(offset+page.items.length<page.total)||
     page.items.some(row=>!row||!Number.isSafeInteger(row.revision)||row.revision<1||
       typeof row.action!=='string'||typeof row.event_id!=='string'||
       !row.event_id.startsWith('CANDIDATE:'+candidateId+':')||
       Object.keys(row).some(key=>!['event_id','action','revision','occurred_at','fingerprint'].includes(key)))){
    throw createHrTransportError('HR_CANDIDATE_ACTIVITY_SOURCE_INVALID',502);
  }
  return page;
};

export const getHiringOffers = (tenantId, params = {}) =>
  getResource(
    '/hr/hiring/offers',
    tenantId,
    {
      limit: params.limit, offset: params.offset,
      ...(params.status ? {status:params.status} : {}),
      ...(params.offer_id ? {offer_id:params.offer_id} : {}),
      ...(params.candidate_id ? {candidate_id:params.candidate_id} : {}),
      ...(params.requisition_id ? {requisition_id:params.requisition_id} : {}),
      ...(params.position_title ? {position_title:params.position_title} : {}),
      ...(params.work_location ? {work_location:params.work_location} : {}),
      ...(params.employment_type ? {employment_type:params.employment_type} : {}),
      sort:params.sort || 'newest',
    },
    TEL_EVENTS.HR.HYDRATION_SUCCESS,
    TEL_EVENTS.HR.HYDRATION_FRACTURE
  );

/**
 * @description Validates a caller-owned idempotency key for an EOS hiring mutation.
 * @collaboration Canonical candidate and offer command adapters.
 * @institutional Stable retries are explicit caller behavior; transport never resends a mutation automatically.
 * @param {unknown} value - Caller generated opaque command key.
 * @returns {string} Validated idempotency key.
 * @throws {Error} HR_HIRING_IDEMPOTENCY_KEY_REQUIRED when the key is absent or invalid.
 */
const requireHiringIdempotencyKey = (value) => {
  if (
    typeof value !== 'string' || value.length < 1 || value.length > 160
    || value !== value.trim() || /[\u0000-\u001f\u007f]/.test(value)
  ) {
    const error = createHrTransportError('HR_HIRING_IDEMPOTENCY_KEY_REQUIRED', 400);
    throw error;
  }
  return value;
};

/**
 * @description Sends one canonical EOS hiring command with exact tenant and idempotency headers.
 * @collaboration Exported candidate and offer lifecycle mutation adapters.
 * @institutional EOS owns capability checks, validation, transactions, durable replay and business truth; this transport deliberately does not retry mutations.
 * @param {string} endpoint - Existing Python EOS path relative to the shared /api base URL.
 * @param {Object} payload - Strict EOS command body with prototype mutation keys removed.
 * @param {string} tenantId - Exact authenticated tenant supplied by the caller.
 * @param {string} idempotencyKey - Stable key reused only for an exact same-command retry.
 * @param {Object} [headers] - Additional source-defined command headers such as Expected-Revision.
 * @returns {Promise<Object>} Source acknowledgement; callers must independently read back durable state.
 * @throws {Error} On missing scope/key, EOS denial, network failure or source rejection.
 */
const resolveApplicantSidecar = async (tenantId) => {
  if (typeof window === 'undefined' || window.location.protocol !== 'http:' ||
      !['127.0.0.1','localhost'].includes(window.location.hostname) ||
      !/^browser-tenant-[a-f0-9]{32}$/.test(tenantId)) return {};
  const response = await fetch('/wilsy-isolated-applicant-bridge.json', {cache:'no-store',credentials:'omit',redirect:'error'});
  if (response.status === 404 || (response.ok && !(response.headers.get('content-type')||'').includes('application/json'))) return {};
  if (!response.ok) throw new Error('APPLICANT_SIDECAR_MANIFEST_UNAVAILABLE');
  const m = await response.json();
  if (m.tenant_id !== tenantId) return {};
  const url = new URL(m.origin);
  if (m.schema !== 'WILSY-ISOLATED-APPLICANT-BRIDGE/V1' || m.vite_origin !== window.location.origin ||
      url.protocol !== 'http:' || url.hostname !== '127.0.0.1' || Number(url.port)<1024 ||
      url.origin !== m.origin || url.username || url.password || url.pathname !== '/' || url.search || url.hash)
    throw new Error('APPLICANT_SIDECAR_SCOPE_DENIED');
  return {baseURL:url.origin+'/api',withCredentials:false};
};

const postHiringCommand = async (
  endpoint, payload, tenantId, idempotencyKey, headers = {},
) => {
  const scopedTenantId = requireTenantScope(tenantId);
  const commandKey = requireHiringIdempotencyKey(idempotencyKey);
  try {
    const sidecar = ['/hr/hiring/profiles','/hr/hiring/candidates/intake'].includes(endpoint) ? await resolveApplicantSidecar(scopedTenantId) : {};
    const response = await api.post(endpoint, sanitizePayload(payload || {}), {
      ...sidecar,
      headers: {
        'X-Tenant-ID': scopedTenantId,
        'Idempotency-Key': commandKey,
        ...headers,
      },
    });
    // An HTTP acknowledgement is not durable lifecycle readback; do not emit a success event here.
    return response?.data;
  } catch (error) {
    await softLogError(error, 'EOS_HIRING_COMMAND_FAILED', scopedTenantId, TEL_EVENTS.HR.ACTION_FRACTURE);
    throw error;
  }
};

/**
 * @description Creates an EOS candidate application using an opaque profile reference.
 * @collaboration HR hiring candidate intake.
 * @institutional The exact tenant and actor are derived again by EOS; no applicant PII or tenant authority is inferred here.
 * @param {Object} data - Canonical candidate_id, requisition_id, candidate_profile_reference and source command.
 * @param {string} tenantId - Exact authenticated tenant.
 * @param {string} idempotencyKey - Stable exact-command retry key.
 * @returns {Promise<Object>} EOS acknowledgement requiring tenant-scoped durable readback.
 * @throws {Error} On scope, key, network, EOS authorization or source failure.
 */
/**
 * @description Submit applicant contact fields exclusively to the KMS-backed EOS
 * profile-custody route, which returns only an opaque source reference.
 * @param {Object} data - Approved requisition ID, legal given/family names and contact channels.
 * @param {string} tenantId - Exact authenticated tenant scope.
 * @param {string} idempotencyKey - Stable per-profile creation command key.
 * @returns {Promise<Object>} Opaque protected-profile reference, not proof of identity.
 * @throws {Error} Any authorization, KMS, network or custody failure.
 */
/** Authorized preflight: configuration only, not a successful KMS encryption test. */
export const getHiringApplicantProfileReadiness = async (tenantId) => {
  const response = await api.get('/hr/hiring/profiles/readiness', {
    ...await resolveApplicantSidecar(requireTenantScope(tenantId)),
    headers: {'X-Tenant-ID': requireTenantScope(tenantId)},
  });
  return response?.data;
};

export const createHiringApplicantProfile = (data, tenantId, idempotencyKey) =>
  postHiringCommand('/hr/hiring/profiles', data, tenantId, idempotencyKey);

/**
 * @description Create a candidate with an ID issued by Python EOS rather than
 * caller-generated identity; requires a durable encrypted profile reference.
 * @param {Object} data - Approved requisition, protected profile reference and source.
 * @param {string} tenantId - Exact authenticated tenant.
 * @param {string} idempotencyKey - Stable candidate command key.
 * @returns {Promise<Object>} Candidate lifecycle acknowledgement requiring readback.
 * @throws {Error} Any source denial or unavailable authoritative custody.
 */
export const intakeHiringCandidate = (data, tenantId, idempotencyKey) =>
  postHiringCommand('/hr/hiring/candidates/intake', data, tenantId, idempotencyKey);

export const createHiringCandidate = (data, tenantId, idempotencyKey) =>
  postHiringCommand('/hr/hiring/candidates', data, tenantId, idempotencyKey);

/**
 * @description Advances one candidate using evidence and expected-revision control.
 * @collaboration HR candidate pipeline command surface.
 * @institutional EOS validates candidate state, evidence, actor capability, revision and durable replay.
 * @param {string} candidateId - Exact candidate identifier from the current tenant source page.
 * @param {Object} data - expected_revision, target_stage, reason, evidence_reference and evidence_fingerprint.
 * @param {string} tenantId - Exact authenticated tenant.
 * @param {string} idempotencyKey - Stable exact-command retry key.
 * @returns {Promise<Object>} EOS acknowledgement requiring tenant-scoped durable readback.
 * @throws {Error} On invalid inputs, denial, network failure or source rejection.
 */
/**
 * @description Record a candidate-stage-gated, evidence-backed numeric interview
 * assessment under Python EOS existing candidate-transition authorization.
 * @param {string} candidateId - Source-issued candidate identifier.
 * @param {Object} data - Candidate revision, four rubric scores, custody reference/digest.
 * @param {string} tenantId - Authenticated exact tenant.
 * @param {string} idempotencyKey - Stable retry key for the exact review content.
 * @returns {Promise<Object>} Acknowledgement requiring independently verified readback.
 */
export const recordHiringInterviewScorecard = (candidateId, data, tenantId, idempotencyKey) =>
  postHiringCommand(
    `/hr/hiring/candidates/${encodeURIComponent(candidateId)}/interview-scorecards`,
    data, tenantId, idempotencyKey,
  );

/**
 * @description Read exact-tenant immutable scorecards for an authorized candidate.
 * @param {string} candidateId - Exact source candidate.
 * @param {string} tenantId - Authenticated tenant.
 * @returns {Promise<Object>} Source-owned bounded scorecard page.
 */
export const getHiringInterviewScorecard = async (candidateId, scorecardId, tenantId) => {
  const tenant = requireTenantScope(tenantId);
  const response = await api.get(
    `/hr/hiring/candidates/${encodeURIComponent(candidateId)}/interview-scorecards/${encodeURIComponent(scorecardId)}`,
    { headers: { 'X-Tenant-ID': tenant } },
  );
  const source = response?.data;
  if (!source || source.tenant_id !== tenant || source.candidate_id !== candidateId
      || source.scorecard_id !== scorecardId || !/^[a-f0-9]{128}$/.test(source.fingerprint || '')) {
    throw createHrTransportError('HR_INTERVIEW_SCORECARD_READBACK_INVALID',502);
  }
  return source;
};

export const getHiringInterviewScorecards = async (candidateId, tenantId, params = {}) => {
  const tenant = requireTenantScope(tenantId);
  const response = await api.get(
    `/hr/hiring/candidates/${encodeURIComponent(candidateId)}/interview-scorecards`,
    { headers: { 'X-Tenant-ID': tenant }, params: {limit:params.limit??50,offset:params.offset??0} },
  );
  const data = response?.data;
  if (!data || data.tenant_id !== tenant || data.candidate_id !== candidateId
      || !Array.isArray(data.items) || !Number.isSafeInteger(data.total)
      || !Number.isSafeInteger(data.limit) || !Number.isSafeInteger(data.offset)
      || typeof data.hasMore !== 'boolean'
      || data.hasMore !== (data.offset + data.items.length < data.total)) {
    throw createHrTransportError('HR_INTERVIEW_SCORECARD_READBACK_INVALID', 502);
  }
  return data;
};

/**
 * @description Admit one scheduled interview DRAFT only through exact-tenant
 * authoritative candidate and approved requisition checks.
 * @param {string} candidateId - Source verified candidate identifier.
 * @param {Object} body - Approved source-revision and panel booking proposal.
 * @param {string} tenantId - Exact authenticated tenant scope.
 * @param {string} idempotencyKey - Stable retry identity, never auto-regenerated.
 * @returns {Promise<Object>} Source acknowledgement, not verified delivery.
 */
/**
 * @description Read real requisition-specific assessment plans, with no invented approvals.
 * @param {string} requisitionId - Exact authorized approved requisition.
 * @param {string} tenantId - Exact authenticated tenant.
 * @returns {Promise<Array>} Source-verified plan records and statuses.
 */
/**
 * @description Record an approved-plan assessment in the exact active interview.
 * @param {string} candidateId - Current candidate.
 * @param {string} interviewId - Source-issued interview session.
 * @param {object} body - Exact source plan/revisions, scores and custody proof.
 * @param {string} tenantId - Authenticated exact tenant.
 * @param {string} idempotencyKey - Stable command key.
 * @returns {Promise<object>} Immutable scorecard receipt subject to readback.
 */
export const recordHiringInterviewRoundScorecard = (
  candidateId,interviewId,body,tenantId,idempotencyKey,
) => postHiringCommand(
  `/hr/hiring/candidates/${encodeURIComponent(candidateId)}/interviews/${encodeURIComponent(interviewId)}/round-scorecards`,
  body,tenantId,idempotencyKey,
);

/**
 * @description Fetch the exact sealed round scorecard after a write.
 * @param {string} candidateId - Authorized candidate identity.
 * @param {string} scorecardId - Exact source-issued round scorecard.
 * @param {string} tenantId - Authenticated tenant.
 * @returns {Promise<object>} Immutable round evidence.
 */
export const getHiringInterviewRoundScorecard = async (candidateId,scorecardId,tenantId)=>{
  const tenant=requireTenantScope(tenantId);
  const response=await api.get(
    `/hr/hiring/candidates/${encodeURIComponent(candidateId)}/interview-round-scorecards/${encodeURIComponent(scorecardId)}`,
    {headers:{'X-Tenant-ID':tenant}},
  );
  const row=response?.data;
  if (!row||row.tenant_id!==tenant||row.candidate_id!==candidateId
    ||row.scorecard_id!==scorecardId||!/^IRS-[A-F0-9]{32}$/.test(row.scorecard_id)
    ||!/^IAP-[A-F0-9]{32}$/.test(row.plan_id||'')
    ||!/^[a-f0-9]{128}$/.test(row.fingerprint||'')
    ||!Number.isSafeInteger(row.interview_revision)) {
    throw createHrTransportError('HR_INTERVIEW_ROUND_READBACK_INVALID',502);
  }
  return row;
};

/**
 * @description Read paginated current and historical round-scorecard evidence.
 * @param {string} candidateId - Authorized candidate.
 * @param {string} tenantId - Exact current tenant.
 * @param {object} params - Bounded source pagination.
 * @returns {Promise<object>} Source verified exact-tenant page.
 */
export const getHiringInterviewRoundScorecards=async(candidateId,tenantId,params={})=>{
  const tenant=requireTenantScope(tenantId);
  const response=await api.get(
    `/hr/hiring/candidates/${encodeURIComponent(candidateId)}/interview-round-scorecards`,
    {headers:{'X-Tenant-ID':tenant},params:{limit:params.limit??100,offset:params.offset??0}},
  );
  const page=response?.data;
  if(!page||!Array.isArray(page.items)||!Number.isSafeInteger(page.total)
    ||!Number.isSafeInteger(page.limit)||!Number.isSafeInteger(page.offset)
    ||typeof page.hasMore!=='boolean'
    ||page.items.some(row=>row.tenant_id!==tenant||row.candidate_id!==candidateId
      ||!/^IRS-[A-F0-9]{32}$/.test(row.scorecard_id||'')
      ||!/^IVS-[A-F0-9]{32}$/.test(row.interview_id||''))){
    throw createHrTransportError('HR_INTERVIEW_ROUND_PAGE_INVALID',502);
  }
  return page;
};

export const getHiringInterviewPlans = async (requisitionId, tenantId) => {
  const tenant = requireTenantScope(tenantId);
  const response = await api.get(
    `/hr/hiring/requisitions/${encodeURIComponent(requisitionId)}/interview-plans`,
    {headers:{'X-Tenant-ID':tenant},params:{limit:100}},
  );
  const page = response?.data;
  if (!page || !Array.isArray(page.items) || page.items.some(row=>
    row.tenant_id!==tenant || row.requisition_id!==requisitionId
    || !/^IAP-[A-F0-9]{32}$/.test(row.plan_id||'')
    || !/^[a-f0-9]{128}$/.test(row.rubric_fingerprint||'')
    || !['DRAFT','SUBMITTED','APPROVED','REJECTED'].includes(row.status)
    || !Array.isArray(row.criteria)||row.criteria.length!==4)) {
    throw createHrTransportError('HR_INTERVIEW_PLAN_READBACK_INVALID',502);
  }
  return page.items;
};

/**
 * @description Prepare immutable role-specific questions under an approved requisition.
 * @param {string} requisitionId - Verified source requisition.
 * @param {object} body - Job-analysis reference and complete role-specific criteria.
 * @param {string} tenantId - Current authenticated tenant.
 * @param {string} idempotencyKey - Stable command replay identity.
 * @returns {Promise<object>} Source-issued draft only.
 */
export const createHiringInterviewPlan = (requisitionId, body, tenantId, idempotencyKey) =>
  postHiringCommand(
    `/hr/hiring/requisitions/${encodeURIComponent(requisitionId)}/interview-plans`,
    body,tenantId,idempotencyKey,
  );

/**
 * @description Submit or independently decide a role assessment plan.
 * @param {string} requisitionId - Exact requisition.
 * @param {string} planId - EOS-issued plan identity.
 * @param {object} body - Revision, action and explicit human reason code.
 * @param {string} tenantId - Exact current tenant.
 * @param {string} idempotencyKey - Stable command replay identity.
 * @returns {Promise<object>} Source-owned decision receipt.
 */
export const transitionHiringInterviewPlan = (
  requisitionId,planId,body,tenantId,idempotencyKey,
) => postHiringCommand(
  `/hr/hiring/requisitions/${encodeURIComponent(requisitionId)}/interview-plans/${encodeURIComponent(planId)}/${body.action==='SUBMIT'?'submit':'decision'}`,
  body,tenantId,idempotencyKey,
);

export const createHiringInterviewSession = (candidateId, body, tenantId, idempotencyKey) =>
  postHiringCommand(
    `/hr/hiring/candidates/${encodeURIComponent(candidateId)}/interviews`,
    body, tenantId, idempotencyKey,
  );

/**
 * @description Advance, cancel or reschedule a revision-controlled interview.
 * @param {string} candidateId - Exact authorized candidate ID.
 * @param {string} interviewId - Opaque EOS-issued interview ID.
 * @param {Object} body - Exact revision, requested state and reason.
 * @param {string} tenantId - Authenticated exact tenant.
 * @param {string} idempotencyKey - Stable command replay key.
 * @returns {Promise<Object>} Command receipt requiring exact readback.
 */
export const transitionHiringInterviewSession = (candidateId, interviewId, body, tenantId, idempotencyKey) =>
  postHiringCommand(
    `/hr/hiring/candidates/${encodeURIComponent(candidateId)}/interviews/${encodeURIComponent(interviewId)}/transition`,
    body, tenantId, idempotencyKey,
  );

/**
 * @description Reconcile one scheduled interview to its audited current candidate source.
 * @param {string} candidateId - Exact current candidate.
 * @param {string} interviewId - Exact scheduled interview.
 * @param {Object} body - Expected interview/candidate revisions and human reason.
 * @param {string} tenantId - Authenticated exact tenant.
 * @param {string} idempotencyKey - Stable command replay identity.
 * @returns {Promise<Object>} Immutable reconciliation receipt requiring readback.
 */
export const reconcileHiringInterviewCandidateSource = (
  candidateId, interviewId, body, tenantId, idempotencyKey,
) => postHiringCommand(
  `/hr/hiring/candidates/${encodeURIComponent(candidateId)}/interviews/${encodeURIComponent(interviewId)}/reconcile-candidate-source`,
  body, tenantId, idempotencyKey,
);

/**
 * @description Read one interview with exact source tenant/candidate/session scope.
 * @param {string} candidateId - Authorized candidate.
 * @param {string} interviewId - Source-issued interview.
 * @param {string} tenantId - Authenticated tenant.
 * @returns {Promise<Object>} Verified identity-scoped record, not external RSVP.
 */
/**
 * @description Start authenticated calendar OAuth using a browser-produced S256
 *   challenge, not the verifier. No calendar is connected by this request.
 */
export const beginHiringCalendarAuthorization = async (provider, challenge, tenantId) => {
  const tenant=requireTenantScope(tenantId);
  if(!['GOOGLE','MICROSOFT'].includes(provider)
    || !/^[A-Za-z0-9_-]{43}$/.test(challenge||'')) {
    throw createHrTransportError('HR_CALENDAR_OAUTH_START_INVALID',422);
  }
  const response=await api.post('/hr/hiring/calendar-connections/authorization',
    {provider,code_challenge:challenge},{headers:{'X-Tenant-ID':tenant}});
  const result=response?.data;
  if(!result || result.provider!==provider || result.status!=='AUTHORIZATION_PENDING'
    || typeof result.expires_at!=='string' || typeof result.authorization_url!=='string') {
    throw createHrTransportError('HR_CALENDAR_OAUTH_START_UNVERIFIED',502);
  }
  const target=new URL(result.authorization_url);
  const host=provider==='GOOGLE'?'accounts.google.com':'login.microsoftonline.com';
  if(target.protocol!=='https:' || target.hostname!==host
    || target.username || target.password || target.hash
    || target.searchParams.get('code_challenge')!==challenge
    || !/^[A-Za-z0-9_-]{40,256}$/.test(target.searchParams.get('state')||'')) {
    throw createHrTransportError('HR_CALENDAR_OAUTH_PROVIDER_URL_UNVERIFIED',502);
  }
  return {...result,state:target.searchParams.get('state')};
};

/**
 * @description Submit a one-use returned authorization code under the current
 *   authenticated principal with browser-held PKCE; never expose tokens.
 */
export const completeHiringCalendarAuthorization = async (
  provider,state,code,verifier,tenantId,principalId,
) => {
  const tenant=requireTenantScope(tenantId);
  if(!['GOOGLE','MICROSOFT'].includes(provider)
    || !/^[A-Za-z0-9_-]{40,256}$/.test(state||'')
    || !/^[A-Za-z0-9._~-]{43,128}$/.test(verifier||'')
    || typeof code!=='string' || code.length<8 || code.length>4096) {
    throw createHrTransportError('HR_CALENDAR_OAUTH_CALLBACK_INVALID',422);
  }
  const response=await api.post('/hr/hiring/calendar-connections/authorization/complete',
    {provider,state,code,code_verifier:verifier},{headers:{'X-Tenant-ID':tenant}});
  const row=response?.data;
  if(!row || row.tenant_id!==tenant || row.principal_id!==principalId
    || row.status!=='ACTIVE' || !/^CCN-[A-F0-9]{32}$/.test(row.connection_id||'')
    || row.revision!==1 || !['GOOGLE','MICROSOFT'].includes(row.provider)
    || row.provider!==provider || row.ciphertext || row.access_token || row.refresh_token) {
    throw createHrTransportError('HR_CALENDAR_OAUTH_CONNECTION_UNVERIFIED',502);
  }
  return row;
};

/**
 * @description Read one exact own-principal connection without token disclosure.
 */
/**
 * @description Discover only EOS-authorized own-principal calendar connections.
 */
export const listHiringCalendarConnections = async (tenantId,principalId) => {
  const tenant=requireTenantScope(tenantId);
  const response=await api.get('/hr/hiring/calendar-connections',
    {headers:{'X-Tenant-ID':tenant}});
  const page=response?.data;
  if(!page || page.scope!=='OWN_CURRENT_TENANT_CALENDARS'
    || page.limit!==20 || typeof page.has_more!=='boolean'
    || !Array.isArray(page.items) || page.items.length>20
    || page.items.some(row=>row.tenant_id!==tenant
      || row.principal_id!==principalId
      || !/^CCN-[A-F0-9]{32}$/.test(row.connection_id||'')
      || !['GOOGLE','MICROSOFT'].includes(row.provider)
      || !['ACTIVE','REVOKED'].includes(row.status)
      || !Number.isSafeInteger(row.revision) || row.revision<1
      || row.access_token || row.refresh_token || row.ciphertext)) {
    throw createHrTransportError('HR_CALENDAR_CONNECTIONS_PAGE_INVALID',502);
  }
  return page;
};

export const getHiringCalendarConnection = async (
  connectionId,tenantId,principalId,
) => {
  const tenant=requireTenantScope(tenantId);
  if(!/^CCN-[A-F0-9]{32}$/.test(connectionId||'')) {
    throw createHrTransportError('HR_CALENDAR_CONNECTION_ID_INVALID',422);
  }
  const response=await api.get('/hr/hiring/calendar-connections/'+encodeURIComponent(connectionId),
    {headers:{'X-Tenant-ID':tenant}});
  const row=response?.data;
  if(!row || row.tenant_id!==tenant || row.principal_id!==principalId
    || row.connection_id!==connectionId || !['ACTIVE','REVOKED'].includes(row.status)
    || !Number.isSafeInteger(row.revision) || row.revision<1) {
    throw createHrTransportError('HR_CALENDAR_CONNECTION_READBACK_INVALID',502);
  }
  return row;
};

/**
 * @description Revoke only own current calendar connection by EOS revision.
 */
export const revokeHiringCalendarConnection = async (
  connectionId,revision,tenantId,principalId,
) => {
  const tenant=requireTenantScope(tenantId);
  if(!/^CCN-[A-F0-9]{32}$/.test(connectionId||'')
    || !Number.isSafeInteger(revision) || revision<1) {
    throw createHrTransportError('HR_CALENDAR_REVOKE_INVALID',422);
  }
  const response=await api.post(
    '/hr/hiring/calendar-connections/'+encodeURIComponent(connectionId)+'/revoke',
    {expected_revision:revision},{headers:{'X-Tenant-ID':tenant}});
  const row=response?.data;
  if(!row || row.tenant_id!==tenant || row.principal_id!==principalId
    || row.connection_id!==connectionId || row.status!=='REVOKED'
    || row.revision!==revision+1) {
    throw createHrTransportError('HR_CALENDAR_REVOKE_READBACK_INVALID',502);
  }
  return row;
};

// Queue an organizer-only event; a receipt is not provider verification.
export const queueHiringInterviewCalendarEvent = async (candidateId, interview, connection, tenantId, principalId) => {
  const tenant = requireTenantScope(tenantId);
  const id = interview?.interview_id;
  const rev = interview?.revision;
  if (!candidateId || !/^IVS-[A-F0-9]{32}$/.test(id || '') ||
      interview.status !== 'SCHEDULED' || !Number.isSafeInteger(rev) || rev < 1 ||
      !interview.booking?.panel_principal_ids?.includes(principalId) ||
      connection?.tenant_id !== tenant || connection?.principal_id !== principalId ||
      connection.status !== 'ACTIVE' || !/^CCN-[A-F0-9]{32}$/.test(connection.connection_id || '') ||
      !Number.isSafeInteger(connection.revision) || connection.revision < 1) {
    throw createHrTransportError('HR_CALENDAR_QUEUE_SOURCE_INVALID', 422);
  }
  const key = ['calendar-create', id, rev, connection.connection_id, connection.revision].join(':');
  const response = await api.post(
    '/hr/hiring/candidates/'+encodeURIComponent(candidateId)+'/interviews/'+encodeURIComponent(id)+'/calendar-events',
    {expected_interview_revision:rev, connection_id:connection.connection_id, connection_revision:connection.revision},
    {headers:{'X-Tenant-ID':tenant,'Idempotency-Key':key}},
  );
  const row = response?.data;
  if (!row || row.tenant_id !== tenant || row.interview_id !== id || row.interview_revision !== rev ||
      row.connection_id !== connection.connection_id || row.connection_revision !== connection.revision ||
      row.provider !== connection.provider || !/^CJ-[A-F0-9]{32}$/.test(row.job_id || '') ||
      !['QUEUED','IN_FLIGHT','PROVIDER_VERIFIED','UNCERTAIN'].includes(row.status)) {
    throw createHrTransportError('HR_CALENDAR_QUEUE_RECEIPT_INVALID',502);
  }
  return row;
};

/**
 * @description Read exact-tenant interview calendar event-job status through the
 *   dedicated read-only loopback sidecar, which forwards the current bearer and
 *   tenant context to canonical EOS. This method never queues or mutates events.
 * @param {string} candidateId - Exact EOS candidate identifier.
 * @param {string} interviewId - Exact EOS interview identifier.
 * @param {string} tenantId - Current authenticated tenant selector.
 * @returns {Promise<Object>} Canonical EOS bounded event-job readback.
 * @throws {Error} Invalid scope/IDs, EOS denial, transport failure or malformed source page.
 * @institutional The sidecar has no database, session or business authority; EOS reauthorizes.
 */
export const getHiringInterviewCalendarEvents = async (candidateId, interviewId, tenantId) => {
  const tenant = requireTenantScope(tenantId);
  if (!/^CND-[A-F0-9]{32}$/.test(candidateId || '')
      || !/^IVS-[A-F0-9]{32}$/.test(interviewId || '')) {
    throw createHrTransportError('HR_CALENDAR_SOURCE_ID_INVALID', 422);
  }
  const response = await api.get(
    `/__hr_calendar_sidecar/hr/hiring/candidates/${encodeURIComponent(candidateId)}/interviews/${encodeURIComponent(interviewId)}/calendar-events`,
    {headers:{'X-Tenant-ID':tenant},withCredentials:false},
  );
  const page = response?.data;
  const allowedStatuses = ['QUEUED','IN_FLIGHT','PROVIDER_VERIFIED','UNCERTAIN'];
  if (!page || page.scope !== 'CURRENT_INTERVIEW_EVENT_JOBS'
      || !Array.isArray(page.items) || page.items.length > 20
      || typeof page.has_more !== 'boolean' || page.has_more && page.items.length !== 20
      || !Number.isSafeInteger(page.limit) || page.limit !== 20
      || page.items.some(row => row.tenant_id !== tenant || row.interview_id !== interviewId
        || !Number.isSafeInteger(row.interview_revision) || row.interview_revision < 1
        || !Number.isSafeInteger(row.revision) || row.revision < 1
        || typeof row.job_id !== 'string' || !row.job_id
        || !['GOOGLE','MICROSOFT'].includes(row.provider)
        || !allowedStatuses.includes(row.status)
        || (row.status === 'PROVIDER_VERIFIED' && !row.provider_event_id))) {
    throw createHrTransportError('HR_CALENDAR_EVENT_READBACK_INVALID', 502);
  }
  return page;
};

/**
 * @description Read one interview with exact source tenant/candidate/session scope.
 * @param {string} candidateId - Authorized candidate.
 * @param {string} interviewId - Source-issued interview.
 * @param {string} tenantId - Authenticated tenant.
 * @returns {Promise<Object>} Verified identity-scoped record, not external RSVP.
 */
export const getHiringInterviewSession = async (candidateId, interviewId, tenantId) => {
  const tenant = requireTenantScope(tenantId);
  const response = await api.get(
    `/hr/hiring/candidates/${encodeURIComponent(candidateId)}/interviews/${encodeURIComponent(interviewId)}`,
    { headers: { 'X-Tenant-ID': tenant } },
  );
  const source = response?.data;
  if (!source || source.tenant_id !== tenant || source.candidate_id !== candidateId
      || source.interview_id !== interviewId || !/^IVS-[A-F0-9]{32}$/.test(source.interview_id)
      || !Number.isSafeInteger(source.revision) || source.revision < 1
      || !source.booking || !Array.isArray(source.booking.panel_principal_ids)) {
    throw createHrTransportError('HR_INTERVIEW_SESSION_READBACK_INVALID', 502);
  }
  return source;
};

/**
 * @description Read a bounded source-verified session page for one candidate.
 * @param {string} candidateId - Authorized candidate.
 * @param {string} tenantId - Exact authenticated tenant.
 * @param {Object} params - Safe bounded pagination.
 * @returns {Promise<Object>} Verified exact-tenant page.
 */
/**
 * @description Read bounded, IAM-verified named reviewer options from the
 *   exact candidate's own HR source. Names are display labels only: EOS must
 *   reauthorize every submitted principal during the booking transaction.
 */
export const listHiringInterviewPanelOptions = async (
  candidateId, tenantId, principalId, params = {},
) => {
  const tenant = requireTenantScope(tenantId);
  const limit = params.limit ?? 50;
  const offset = params.offset ?? 0;
  if (typeof candidateId !== 'string' || !candidateId.trim()
      || !Number.isInteger(limit) || limit < 1 || limit > 50
      || !Number.isInteger(offset) || offset < 0 || offset > 100000
      || typeof principalId !== 'string' || !principalId.trim()) {
    throw createHrTransportError('HR_INTERVIEW_PANEL_OPTIONS_REQUEST_INVALID', 422);
  }
  const response = await api.get(
    `/hr/hiring/candidates/${encodeURIComponent(candidateId)}/interview-panel-options`,
    {headers:{'X-Tenant-ID':tenant},params:{limit,offset}},
  );
  const page = response?.data;
  if (!page || page.schema !== 'WILSY-HR-INTERVIEW-PANEL-OPTIONS/V1'
      || page.tenant_id !== tenant || page.candidate_id !== candidateId
      || page.principal_id !== principalId
      || page.limit !== limit || page.offset !== offset
      || !Array.isArray(page.items) || page.items.length > limit
      || typeof page.has_more !== 'boolean'
      || (page.has_more && page.next_offset !== offset + limit)
      || (!page.has_more && page.next_offset !== null)
      || page.items.some(row =>
        typeof row.principal_id !== 'string' || !row.principal_id.trim()
        || typeof row.first_name !== 'string' || !row.first_name.trim()
        || typeof row.last_name !== 'string' || !row.last_name.trim()
      || (row.job_title !== null && row.job_title !== undefined
        && (typeof row.job_title !== 'string' || !row.job_title.trim() || row.job_title.length > 180))
        || row.first_name.length > 100 || row.last_name.length > 100)
      || new Set(page.items.map(row=>row.principal_id)).size !== page.items.length) {
    throw createHrTransportError('HR_INTERVIEW_PANEL_OPTIONS_UNVERIFIED', 502);
  }
  return page;
};

/**
 * @description Read exact-tenant, read-only blockers for interview source reconciliation.
 * @param {string} candidateId - Authorized candidate.
 * @param {string} interviewId - Exact source interview.
 * @param {string} tenantId - Authenticated tenant.
 * @returns {Promise<Object>} Bounded evidence categories, revisions and read-only attendance records.
 */
export const getHiringInterviewReconciliationDiagnostics = async (
  candidateId, interviewId, tenantId,
) => {
  const tenant = requireTenantScope(tenantId);
  const response = await api.get(
    `/hr/hiring/candidates/${encodeURIComponent(candidateId)}/interviews/${encodeURIComponent(interviewId)}/reconciliation-diagnostics`,
    { headers: { 'X-Tenant-ID': tenant } },
  );
  const source = response?.data;
  if (!source || source.tenant_id !== tenant || source.candidate_id !== candidateId
      || source.interview_id !== interviewId
      || !Array.isArray(source.blockers)
      || !Array.isArray(source.attendance_records)
      || typeof source.downstream_evidence_exists !== 'boolean'
      || typeof source.automatic_reconciliation_allowed !== 'boolean') {
    throw createHrTransportError('HR_INTERVIEW_RECONCILIATION_DIAGNOSTICS_INVALID', 502);
  }
  if (source.attendance_records.some(record =>
    !record || typeof record.reviewer_principal_id !== 'string'
      || !record.reviewer_principal_id.trim()
      || !['CONFIRMED', 'DECLINED', 'ATTENDED', 'NO_SHOW'].includes(record.status)
      || !Number.isSafeInteger(record.interview_revision) || record.interview_revision < 1
      || typeof record.recorded_at !== 'string')) {
    throw createHrTransportError('HR_INTERVIEW_ATTENDANCE_EVIDENCE_INVALID', 502);
  }
  return source;
};

export const getHiringInterviewSessions = async (candidateId, tenantId, params = {}) => {
  const tenant = requireTenantScope(tenantId);
  const response = await api.get(
    `/hr/hiring/candidates/${encodeURIComponent(candidateId)}/interviews`,
    { headers: { 'X-Tenant-ID': tenant }, params: {limit:params.limit??20,offset:params.offset??0} },
  );
  const page = response?.data;
  if (!page || !Array.isArray(page.items) || !Number.isSafeInteger(page.total)
      || !Number.isSafeInteger(page.limit) || !Number.isSafeInteger(page.offset)
      || typeof page.hasMore !== 'boolean'
      || page.hasMore !== (page.offset + page.items.length < page.total)
      || page.items.some(row => row.tenant_id !== tenant || row.candidate_id !== candidateId
        || !/^IVS-[A-F0-9]{32}$/.test(row.interview_id || ''))) {
    throw createHrTransportError('HR_INTERVIEW_SESSION_PAGE_INVALID', 502);
  }
  return page;
};

/**
 * @description Submit an independently scored, current candidate reviewer verdict.
 * @param {string} candidateId - Exact source candidate identity.
 * @param {string} interviewId - Exact source session.
 * @param {Object} body - Scorecard ID, choice and bounded rationale code.
 * @param {string} tenantId - Authenticated exact tenant.
 * @param {string} key - Stable idempotency key.
 * @returns {Promise<Object>} EOS receipt requiring evidence readback.
 */
export const recordHiringInterviewRecommendation = (
  candidateId, interviewId, body, tenantId, key,
) => postHiringCommand(
  `/hr/hiring/candidates/${encodeURIComponent(candidateId)}/interviews/${encodeURIComponent(interviewId)}/recommendations`,
  body, tenantId, key,
);

/**
 * @description Read immutable recommendations for one current interview source.
 * @param {string} candidateId - Exact source candidate.
 * @param {string} interviewId - Exact EOS interview.
 * @param {string} tenantId - Current authenticated tenant.
 * @returns {Promise<Object>} Strict source-bound records, never inferred consensus.
 */
export const getHiringInterviewRecommendations = async (candidateId, interviewId, tenantId) => {
  const tenant = requireTenantScope(tenantId);
  const response = await api.get(
    `/hr/hiring/candidates/${encodeURIComponent(candidateId)}/interviews/${encodeURIComponent(interviewId)}/recommendations`,
    {headers: {'X-Tenant-ID': tenant}},
  );
  const source = response?.data;
  if (!source || !Array.isArray(source.items) || source.items.some(
    row => row.tenant_id !== tenant || row.candidate_id !== candidateId
      || row.interview_id !== interviewId
      || !/^[0-9a-f]{128}$/.test(row.fingerprint || '')
      || !['ADVANCE','HOLD','DECLINE'].includes(row.recommendation),
  )) throw createHrTransportError('HR_INTERVIEW_RECOMMENDATIONS_INVALID', 502);
  return source;
};

/**
 * @description Submit one independently authorized HR Director interview selection.
 * @param {string} candidateId - Current source candidate.
 * @param {string} interviewId - Completed source interview.
 * @param {Object} body - Candidate revision, checker verdict and reason.
 * @param {string} tenantId - Authenticated exact tenant.
 * @param {string} key - Stable command replay identity.
 * @returns {Promise<Object>} Decision receipt requiring exact independent readback.
 */
export const decideHiringInterviewSelection = (
  candidateId, interviewId, body, tenantId, key,
) => postHiringCommand(
  `/hr/hiring/candidates/${encodeURIComponent(candidateId)}/interviews/${encodeURIComponent(interviewId)}/selection`,
  body, tenantId, key,
);

/**
 * @description Read the exact immutable selection from EOS, not the candidate stage.
 * @param {string} candidateId - Exact source candidate.
 * @param {string} interviewId - Exact source interview.
 * @param {string} tenantId - Current authenticated tenant.
 * @returns {Promise<Object>} Selection with evidence-bound fingerprint.
 */
export const getHiringInterviewSelection = async (candidateId, interviewId, tenantId) => {
  const tenant = requireTenantScope(tenantId);
  const response = await api.get(
    `/hr/hiring/candidates/${encodeURIComponent(candidateId)}/interviews/${encodeURIComponent(interviewId)}/selection`,
    {headers: {'X-Tenant-ID': tenant}},
  );
  const row = response?.data;
  if (!row || row.tenant_id !== tenant || row.candidate_id !== candidateId
      || row.interview_id !== interviewId
      || !/^[0-9a-f]{128}$/.test(row.fingerprint || '')
      || !['APPROVE','REJECT'].includes(row.decision)
      || !Number.isSafeInteger(row.candidate_revision)) {
    throw createHrTransportError('HR_INTERVIEW_SELECTION_READBACK_INVALID', 502);
  }
  return row;
};

/**
 * @description Post one current interview panel member's own attendance response.
 * @param {string} candidateId - Exact candidate source ID.
 * @param {string} interviewId - Exact interview source ID.
 * @param {object} body - Current interview and attendance revisions and action.
 * @param {string} tenantId - Authenticated exact tenant.
 * @param {string} idempotencyKey - Immutable request replay key.
 * @returns {Promise<object>} Authenticated EOS receipt, pending source readback.
 */
export const acknowledgeHiringInterviewPanelAttendance = (
  candidateId, interviewId, body, tenantId, idempotencyKey,
) => postHiringCommand(
  `/hr/hiring/candidates/${encodeURIComponent(candidateId)}/interviews/${encodeURIComponent(interviewId)}/panel-attendance`,
  body, tenantId, idempotencyKey,
);

/**
 * @description Read exact-tenant panel self-attested attendance for current revision.
 * @param {string} candidateId - Exact candidate ID.
 * @param {string} interviewId - Exact interview ID.
 * @param {string} tenantId - Authenticated exact tenant.
 * @returns {Promise<object>} Validated source response, never candidate RSVP.
 */
export const getHiringInterviewPanelAttendance = async (candidateId, interviewId, tenantId) => {
  const tenant = requireTenantScope(tenantId);
  const response = await api.get(
    `/hr/hiring/candidates/${encodeURIComponent(candidateId)}/interviews/${encodeURIComponent(interviewId)}/panel-attendance`,
    {headers:{'X-Tenant-ID':tenant}},
  );
  const source = response?.data;
  if (!source || !Number.isSafeInteger(source.interview_revision)
    || source.interview_revision < 1 || !Array.isArray(source.items)
    || source.items.some(row => row.tenant_id !== tenant
      || row.candidate_id !== candidateId || row.interview_id !== interviewId
      || row.interview_revision !== source.interview_revision
      || !['CONFIRMED','DECLINED','ATTENDED','NO_SHOW'].includes(row.status)
      || !Number.isSafeInteger(row.revision) || row.revision < 1)) {
    throw createHrTransportError('HR_INTERVIEW_PANEL_ATTENDANCE_READBACK_INVALID', 502);
  }
  return source;
};

/**
 * @description Queue an interview notice only after EOS verifies candidate opt-in.
 * @param {string} candidateId - Exact source candidate.
 * @param {string} interviewId - Scheduled interview identifier.
 * @param {string} tenantId - Authenticated exact tenant.
 * @param {string} idempotencyKey - Stable command key.
 * @returns {Promise<object>} QUEUED intent, never delivery evidence.
 */
/**
 * @description Read independently sourced candidate onboarding request and
 *   enrollment state, without inferring activation email or consent.
 * @returns {Promise<object>} Exact interview revision, request and enrollment.
 */
export const getHiringCandidatePortalAccess = async (
  candidateId, interviewId, tenantId,
) => {
  const tenant=requireTenantScope(tenantId);
  const response=await api.get(
    `/hr/hiring/candidates/${encodeURIComponent(candidateId)}/interviews/${encodeURIComponent(interviewId)}/portal-access`,
    {headers:{'X-Tenant-ID':tenant}},
  );
  const row=response?.data;
  if (!row||row.tenant_id!==tenant||row.candidate_id!==candidateId
      ||row.interview_id!==interviewId||!Number.isSafeInteger(row.interview_revision)
      ||row.interview_revision<1||!['REQUESTED','STALE','NOT_REQUESTED'].includes(row.request_status)
      ||!['ENROLLED','NOT_VERIFIED'].includes(row.enrollment_status)
      ||row.activation_delivery_status!=='NOT_VERIFIED'
      ||row.activation_delivery_verified!==false
      ||typeof row.can_request!=='boolean'
      ||(row.request_status==='REQUESTED'&&!/^CPA-[A-F0-9]{32}$/.test(row.request_id||''))) {
    throw createHrTransportError('HR_CANDIDATE_ACCESS_READBACK_INVALID',502);
  }
  return row;
};

/**
 * @description Read the governed maker-checker candidate enrollment projection.
 * @param {string} candidateId - Exact source candidate ID.
 * @param {string} tenantId - Authenticated exact tenant.
 * @returns {Promise<object>} Bounded enrollment state and responsible actors.
 */
export const getHiringCandidateEnrollment = async (candidateId, tenantId) => {
  const tenant = requireTenantScope(tenantId);
  const {data:row} = await api.get(
    '/hr/candidate-enrollments/candidates/'+encodeURIComponent(candidateId)+'/workflow',
    {headers:{'X-Tenant-ID':tenant}},
  );
  if (row?.tenant_id !== tenant || row.candidate_id !== candidateId
      || !['PROPOSAL','REVIEW','PROVISION','ACTIVATION','ACTIVATED','STALE','EXPIRED','REJECTED','REVOKED'].includes(row.step)
      || typeof row.authorized !== 'boolean' || !Number.isSafeInteger(row.revision)
      || (row.step==='PROPOSAL' ? row.revision!==0 : row.revision<1
        || row.receipt?.revision!==row.revision || !/^[a-f0-9]{128}$/.test(row.receipt?.fingerprint))) {
    throw createHrTransportError('HR_CANDIDATE_ENROLLMENT_READBACK_INVALID',502);
  }
  return row;
};

/** @description Submit one explicit issuer-backed command. HR and My Work reconcile with a fresh workflow GET.
 * @institutional No principal assignment, activation secret or candidate consent is accepted from HR. */
export const submitCandidateEnrollment = async (candidateId,tenantId,step,body) => {
  const id=encodeURIComponent(candidateId);
  const route={PROPOSAL:'/hr/candidate-enrollments/candidates/'+id+'/proposals',
    REVIEW:'/hr/candidate-enrollments/candidates/'+id+'/decision',
    PROVISION:'/hr/candidate-principal-activation/candidates/'+id+'/provision'}[step];
  if(!route)throw createHrTransportError('HR_ENROLLMENT_ACTION_DENIED',403);
  const {data}=await api.post(route,body,{headers:{'X-Tenant-ID':requireTenantScope(tenantId)}});
  if(data?.candidate_id!==candidateId || (step!=='PROVISION' && data.tenant_id!==tenantId))
    throw createHrTransportError('HR_ENROLLMENT_RECEIPT_INVALID',502);
  return data;
};

/**
 * @description Record a governed HR onboarding work request; no activation link
 *   or email is generated and no consent/identity grant is inferred.
 */
export const requestHiringCandidatePortalAccess = (
  candidateId, interviewId, tenantId, idempotencyKey,
) => postHiringCommand(
  `/hr/hiring/candidates/${encodeURIComponent(candidateId)}/interviews/${encodeURIComponent(interviewId)}/portal-access`,
  {}, tenantId, idempotencyKey,
);

export const queueHiringInterviewInvitation = (
  candidateId, interviewId, tenantId, idempotencyKey,
) => postHiringCommand(
  `/hr/hiring/candidates/${encodeURIComponent(candidateId)}/interviews/${encodeURIComponent(interviewId)}/invitations`,
  {}, tenantId, idempotencyKey,
);

/**
 * @description Read exact-tenant current-revision invitation evidence.
 * @param {string} candidateId - Exact source candidate.
 * @param {string} interviewId - Exact scheduled interview.
 * @param {string} tenantId - Authenticated exact tenant.
 * @returns {Promise<object>} NOT_QUEUED or a source-issued invitation receipt.
 */
/**
 * @description Read separately verified consent and candidate-enrollment readiness
 *   before an HR actor attempts invitation queueing. This never creates consent.
 * @param {string} candidateId - Current exact-tenant candidate.
 * @param {string} interviewId - Current source-issued interview.
 * @param {string} tenantId - Authenticated tenant.
 * @returns {Promise<object>} Current interview revision and fail-closed readiness.
 */
export const getHiringInterviewInvitationReadiness = async (
  candidateId, interviewId, tenantId,
) => {
  const tenant=requireTenantScope(tenantId);
  const response=await api.get(
    `/hr/hiring/candidates/${encodeURIComponent(candidateId)}/interviews/${encodeURIComponent(interviewId)}/invitation-readiness`,
    {headers:{'X-Tenant-ID':tenant}},
  );
  const row=response?.data;
  if (!row || row.tenant_id!==tenant || row.candidate_id!==candidateId
      || row.interview_id!==interviewId || !Number.isSafeInteger(row.interview_revision)
      || row.interview_revision<1 || typeof row.can_queue!=='boolean'
      || !['READY','CANDIDATE_CONSENT_REQUIRED','CANDIDATE_CONSENT_STALE',
        'CANDIDATE_ENROLLMENT_REQUIRED','INTERVIEW_NOT_SCHEDULED'].includes(row.status)
      || row.can_queue!==(row.status==='READY')) {
    throw createHrTransportError('HR_INTERVIEW_INVITATION_READINESS_INVALID',502);
  }
  return row;
};

export const getHiringInterviewInvitation = async (candidateId, interviewId, tenantId) => {
  const tenant=requireTenantScope(tenantId);
  const response=await api.get(
    `/hr/hiring/candidates/${encodeURIComponent(candidateId)}/interviews/${encodeURIComponent(interviewId)}/invitations`,
    {headers:{'X-Tenant-ID':tenant}},
  );
  const row=response?.data;
  if (!row || row.tenant_id!==tenant || row.candidate_id!==candidateId
      || row.interview_id!==interviewId
      || !Number.isSafeInteger(row.interview_revision)
      || !['NOT_QUEUED','QUEUED','IN_FLIGHT','PROVIDER_ACCEPTED','RECIPIENT_DELIVERED',
        'DELIVERY_FAILED','CANDIDATE_CONFIRMED','CANDIDATE_DECLINED',
        'RECONCILIATION_REQUIRED','CANCELLED'].includes(row.status)
      || (row.status!=='NOT_QUEUED' && !/^IVI-[A-F0-9]{32}$/.test(row.invitation_id||''))
      || (row.stale_previous_invitation!==undefined
        && typeof row.stale_previous_invitation!=='boolean')) {
    throw createHrTransportError('HR_INTERVIEW_INVITATION_READBACK_INVALID', 502);
  }
  return row;
};

export const transitionHiringCandidate = (candidateId, data, tenantId, idempotencyKey) =>
  postHiringCommand(
    `/hr/hiring/candidates/${encodeURIComponent(candidateId)}/transition`,
    data, tenantId, idempotencyKey,
  );


/**
 * @description Reconciles one uncertain upload through current EOS upload IAM.
 * @collaboration Candidate evidence preparation; followed by exact byte GET.
 * @institutional Never sends bytes again, selects storage or grants custody in the client.
 * @param {string} candidateId Exact candidate from current authenticated source.
 * @param {string} evidenceId Original immutable evidence identity.
 * @param {string} evidenceVersionId Original immutable version.
 * @param {string} tenantId Exact current tenant.
 * @returns {Promise<Object>} Scoped recovery receipt; not verified document bytes.
 * @throws {Error} On authorization, scope, pending recovery or source failure.
 */
export const reconcileHiringCandidateEvidence = async (candidateId,evidenceId,evidenceVersionId,tenantId) => {
  const tenant=requireTenantScope(tenantId);
  for(const value of [candidateId,evidenceId,evidenceVersionId])if(typeof value!=='string'||!/^[A-Za-z0-9][A-Za-z0-9._:-]{0,255}$/.test(value))throw createHrTransportError('HR_EVIDENCE_SCOPE_INVALID',400);
  const response=await api.post(`/hr/hiring/candidates/${encodeURIComponent(candidateId)}/evidence/reconcile`,
    {evidence_id:evidenceId,evidence_version_id:evidenceVersionId},{headers:{'X-Tenant-ID':tenant}});
  const receipt=response?.data;
  if(receipt?.status!=='RECONCILED'||receipt.tenant_id!==tenant||receipt.candidate_id!==candidateId||receipt.evidence_id!==evidenceId||receipt.evidence_version_id!==evidenceVersionId)throw createHrTransportError('HR_EVIDENCE_RECONCILIATION_RECEIPT_INVALID',502);
  return receipt;
};

/**
 * @description Uploads one candidate evidence object to the authenticated EOS custody route.
 * @collaboration HR hiring evidence preparation and candidate-stage transition workflow.
 * @institutional The Python EOS provider inspector and custody registry own object verification; this adapter never retries an uncertain stream.
 * @param {string} candidateId - Exact candidate identity from the current tenant source page.
 * @param {string} evidenceId - Caller-selected opaque evidence identity.
 * @param {string} evidenceVersionId - Caller-selected immutable evidence version identity.
 * @param {Blob} file - In-memory binary object; it is streamed and never written to browser storage.
 * @param {{mediaType:string,originalFilename:string,evidenceKind?:string,offerId?:string}} metadata - Source-defined evidence metadata.
 * @param {string} tenantId - Exact authenticated tenant.
 * @returns {Promise<Object>} EOS custody receipt that remains unverified until exact-version readback.
 * @throws {Error} On invalid metadata, tenant denial, uncertain upload, provider failure or malformed receipt.
 */
export const uploadHiringCandidateEvidence = async (
  candidateId, evidenceId, evidenceVersionId, file, metadata, tenantId,
) => {
  const scopedTenantId = requireTenantScope(tenantId);
  const identityPattern = /^[A-Za-z0-9][A-Za-z0-9._:-]{0,255}$/;
  for (const [label, value] of Object.entries({ candidateId, evidenceId, evidenceVersionId })) {
    if (typeof value !== 'string' || !identityPattern.test(value)) {
      throw createHrTransportError(`HR_EVIDENCE_${label.toUpperCase()}_INVALID`, 400);
    }
  }
  const isBinary = typeof Blob !== 'undefined' && file instanceof Blob;
  if (!isBinary || file.size < 1 || file.size > 100 * 1024 * 1024) {
    throw createHrTransportError('HR_EVIDENCE_FILE_INVALID', 400);
  }
  const mediaType = metadata?.mediaType;
  const originalFilename = metadata?.originalFilename;
  const evidenceKind = metadata?.evidenceKind || 'CANDIDATE_PROFILE';
  const offerId = metadata?.offerId;
  if (
    typeof mediaType !== 'string' || !/^[A-Za-z0-9.+-]+[/][A-Za-z0-9.+-]+$/.test(mediaType)
    || typeof originalFilename !== 'string' || originalFilename.length < 1
    || originalFilename.length > 255 || !/^[ -~]+$/.test(originalFilename)
    || !['CANDIDATE_PROFILE', 'SCREENING_ASSESSMENT', 'SIGNED_OFFER'].includes(evidenceKind)
    || (evidenceKind === 'SIGNED_OFFER' && (typeof offerId !== 'string' || !identityPattern.test(offerId)))
    || (evidenceKind === 'CANDIDATE_PROFILE' && offerId !== undefined)
  ) {
    throw createHrTransportError('HR_EVIDENCE_METADATA_INVALID', 400);
  }
  const endpoint = `/hr/hiring/candidates/${encodeURIComponent(candidateId)}/evidence/${encodeURIComponent(evidenceId)}/${encodeURIComponent(evidenceVersionId)}`;
  try {
    const response = await api.put(endpoint, file, {
      headers: {
        'X-Tenant-ID': scopedTenantId,
        'Content-Type': mediaType,
        'X-Evidence-Media-Type': mediaType,
        'X-Evidence-Filename': originalFilename,
        'X-Evidence-Kind': evidenceKind,
        ...(offerId ? { 'X-Offer-Id': offerId } : {}),
      },
    });
    const receipt = response?.data;
    // EOS may respond 202 when S3 provider custody is uncertain. A provisional
    // write is not a successful upload receipt; preserve 202 so the caller
    // reconciles the *same* version instead of replacing this with a 502.
    if (response?.status === 202) {
      throw createHrTransportError(
        typeof receipt?.detail === 'string' ? receipt.detail : 'CANDIDATE_EVIDENCE_UPLOAD_UNCERTAIN',
        202,
      );
    }
    if (
      receipt?.status !== 'CUSTODY_REGISTERED' || receipt?.custody_registered !== true
      || receipt?.candidate_id !== candidateId || receipt?.evidence_id !== evidenceId
      || receipt?.evidence_version_id !== evidenceVersionId || receipt?.byte_length !== file.size
      || typeof receipt?.content_digest_sha3_512 !== 'string'
      || !/^[0-9a-f]{128}$/.test(receipt.content_digest_sha3_512)
    ) {
      throw createHrTransportError('HR_EVIDENCE_CUSTODY_RECEIPT_INVALID', 502);
    }
    return receipt;
  } catch (error) {
    await softLogError(error, 'EOS_CANDIDATE_EVIDENCE_UPLOAD_FAILED', scopedTenantId, TEL_EVENTS.HR.ACTION_FRACTURE);
    throw error;
  }
};

/**
 * @description Reads an exact candidate evidence version through EOS and validates source integrity metadata.
 * @collaboration Candidate evidence custody workflow before any stage transition.
 * @institutional EOS rechecks tenant custody and provider bytes; successful readback is required before the UI treats a receipt as verified.
 * @param {string} candidateId - Exact candidate identity.
 * @param {string} evidenceId - Exact immutable evidence identity.
 * @param {string} evidenceVersionId - Exact immutable evidence version.
 * @param {string} tenantId - Exact authenticated tenant.
 * @returns {Promise<{blob:Blob,contentDigestSha3_512:string,contentLength:number}>} Authenticated binary readback and EOS digest metadata.
 * @throws {Error} On denial, unavailable storage, malformed response, invalid digest or size mismatch.
 */
export const getHiringScreeningIdentity = async (candidateId, tenantId) => {
  const scopedTenantId = requireTenantScope(tenantId);
  if (typeof candidateId !== 'string' ||
      !/^[A-Za-z0-9][A-Za-z0-9._:-]{0,255}$/.test(candidateId)) {
    throw createHrTransportError('HR_SCREENING_CANDIDATE_ID_INVALID', 400);
  }
  const response = await api.get(
    `/hr/hiring/candidates/${encodeURIComponent(candidateId)}/screening-identity`,
    {...await resolveApplicantSidecar(scopedTenantId),headers:{'X-Tenant-ID':scopedTenantId},disableSourceBackoff:true},
  );
  const value=response?.data;
  if (!value || value.tenant_id!==scopedTenantId
      || value.candidate_id!==candidateId
      || value.candidate_name_source!=='EOS_PROTECTED_APPLICANT_PROFILE'
      || value.reviewer_name_source!=='EOS_DURABLE_PRINCIPAL_PROFILE'
      || typeof value.candidate_given_name!=='string' || !value.candidate_given_name.trim()
      || typeof value.candidate_family_name!=='string' || !value.candidate_family_name.trim()
      || typeof value.reviewer_display_name!=='string' || !value.reviewer_display_name.trim()
      || typeof value.reviewer_principal_id!=='string' || !value.reviewer_principal_id.trim()) {
    throw createHrTransportError('HR_SCREENING_IDENTITY_SOURCE_INVALID',502);
  }
  return value;
};

/**
 * @description Prepares a reason-bound historical recruitment evidence record.
 * @collaboration HrDashboard historical evidence supplementation workflow.
 * @institutional EOS pins the request to the current candidate revision and
 * returns server-issued immutable evidence coordinates; it never changes stage.
 */
export const prepareHistoricalRecruitmentEvidence = async (candidateId, data, tenantId, idempotencyKey) => {
  const tenant = requireTenantScope(tenantId);
  if (typeof candidateId !== 'string' || !/^[A-Za-z0-9][A-Za-z0-9._:-]{0,255}$/.test(candidateId)) {
    throw createHrTransportError('HR_HISTORICAL_EVIDENCE_CANDIDATE_INVALID', 400);
  }
  if (!data || !['SUPPLEMENT', 'CORRECT', 'SUPERSEDE'].includes(data.operation)
      || typeof data.reason !== 'string' || data.reason.trim().length < 20
      || typeof data.historical_assessment_date !== 'string') {
    throw createHrTransportError('HR_HISTORICAL_EVIDENCE_INPUT_INVALID', 400);
  }
  const response = await api.post(`/hr/hiring/candidates/${encodeURIComponent(candidateId)}/historical-evidence`, sanitizePayload(data), {
    headers: { 'X-Tenant-ID': tenant, 'Idempotency-Key': idempotencyKey },
  });
  const value = response?.data;
  if (!value || value.tenant_id !== tenant || value.candidate_id !== candidateId
      || !/^HRE-[A-F0-9]{32}$/.test(value.amendment_id || '')
      || !/^EVD-[A-F0-9]{32}$/.test(value.evidence_id || '')
      || !/^VER-[A-F0-9]{32}$/.test(value.evidence_version_id || '')
      || value.status !== 'DRAFT') {
    throw createHrTransportError('HR_HISTORICAL_EVIDENCE_RECEIPT_INVALID', 502);
  }
  return value;
};

/** @description Reads exact-tenant historical recruitment evidence workflow metadata. */
export const listHistoricalRecruitmentEvidence = async (candidateId, tenantId) => {
  const tenant = requireTenantScope(tenantId);
  const response = await api.get(`/hr/hiring/candidates/${encodeURIComponent(candidateId)}/historical-evidence`, { headers: { 'X-Tenant-ID': tenant } });
  const value = response?.data;
  if (!value || value.tenant_id !== tenant || value.candidate_id !== candidateId || !Array.isArray(value.items)) {
    throw createHrTransportError('HR_HISTORICAL_EVIDENCE_READBACK_INVALID', 502);
  }
  return value;
};

/** @description Reads immutable candidate evidence descriptors for historical correction selection. */
export const listHiringCandidateEvidence = async (candidateId, tenantId) => {
  const tenant = requireTenantScope(tenantId);
  const response = await api.get(`/hr/hiring/candidates/${encodeURIComponent(candidateId)}/evidence`, { headers: { 'X-Tenant-ID': tenant } });
  const value = response?.data;
  if (!value || value.tenant_id !== tenant || value.candidate_id !== candidateId || !Array.isArray(value.items)) {
    throw createHrTransportError('HR_CANDIDATE_EVIDENCE_LIST_INVALID', 502);
  }
  return value;
};

/** @description Reads protected names only for an existing historical draft. */
export const getHistoricalRecruitmentEvidenceIdentity = async (candidateId, amendmentId, tenantId) => {
  const tenant = requireTenantScope(tenantId);
  const response = await api.get(`/hr/hiring/candidates/${encodeURIComponent(candidateId)}/historical-evidence/${encodeURIComponent(amendmentId)}/identity`, { headers: { 'X-Tenant-ID': tenant }, disableSourceBackoff: true });
  const value = response?.data;
  if (!value || value.tenant_id !== tenant || value.candidate_id !== candidateId || value.amendment_id !== amendmentId
      || typeof value.candidate_given_name !== 'string' || typeof value.candidate_family_name !== 'string'
      || typeof value.reviewer_display_name !== 'string') {
    throw createHrTransportError('HR_HISTORICAL_EVIDENCE_IDENTITY_INVALID', 502);
  }
  return value;
};

const transitionHistoricalRecruitmentEvidence = async (candidateId, amendmentId, data, tenantId, idempotencyKey, action) => {
  const tenant = requireTenantScope(tenantId);
  if (!Number.isSafeInteger(data?.expected_revision) || data.expected_revision < 1 || typeof data.reason !== 'string' || data.reason.trim().length < 4 || (action === 'DECIDE' && !['APPROVE', 'REJECT'].includes(data.action))) {
    throw createHrTransportError('HR_HISTORICAL_EVIDENCE_ACTION_INVALID', 400);
  }
  const suffix = action === 'SUBMIT' ? 'submit' : 'decision';
  const response = await api.post(`/hr/hiring/candidates/${encodeURIComponent(candidateId)}/historical-evidence/${encodeURIComponent(amendmentId)}/${suffix}`, sanitizePayload(data), { headers: { 'X-Tenant-ID': tenant, 'Idempotency-Key': idempotencyKey } });
  const value = response?.data;
  if (!value || value.tenant_id !== tenant || value.candidate_id !== candidateId || value.amendment_id !== amendmentId || !['SUBMITTED', 'APPROVED', 'REJECTED'].includes(value.status)) {
    throw createHrTransportError('HR_HISTORICAL_EVIDENCE_ACTION_RECEIPT_INVALID', 502);
  }
  return value;
};

/** @description Submits custody-backed historical evidence for independent review. */
export const submitHistoricalRecruitmentEvidence = (candidateId, amendmentId, data, tenantId, idempotencyKey) => transitionHistoricalRecruitmentEvidence(candidateId, amendmentId, data, tenantId, idempotencyKey, 'SUBMIT');

/** @description Requests the existing independent HR checker decision. */
export const decideHistoricalRecruitmentEvidence = (candidateId, amendmentId, data, tenantId, idempotencyKey) => transitionHistoricalRecruitmentEvidence(candidateId, amendmentId, data, tenantId, idempotencyKey, 'DECIDE');

export const readHiringCandidateEvidence = async (
  candidateId, evidenceId, evidenceVersionId, tenantId,
) => {
  const scopedTenantId = requireTenantScope(tenantId);
  const identityPattern = /^[A-Za-z0-9][A-Za-z0-9._:-]{0,255}$/;
  for (const [label, value] of Object.entries({ candidateId, evidenceId, evidenceVersionId })) {
    if (typeof value !== 'string' || !identityPattern.test(value)) {
      throw createHrTransportError(`HR_EVIDENCE_${label.toUpperCase()}_INVALID`, 400);
    }
  }
  try {
    const response = await api.get(
      `/hr/hiring/candidates/${encodeURIComponent(candidateId)}/evidence/${encodeURIComponent(evidenceId)}/${encodeURIComponent(evidenceVersionId)}`,
      { responseType: 'blob', headers: { 'X-Tenant-ID': scopedTenantId } },
    );
    const blob = response?.data;
    const headers = response?.headers;
    const getHeader = (name) => typeof headers?.get === 'function'
      ? headers.get(name)
      : headers?.[name.toLowerCase()] ?? headers?.[name];
    const digest = getHeader('X-Content-Digest-SHA3-512');
    const contentLength = Number(getHeader('Content-Length'));
    if (
      typeof Blob === 'undefined' || !(blob instanceof Blob) || blob.size < 1
      || typeof digest !== 'string' || !/^[0-9a-f]{128}$/.test(digest)
      || !Number.isSafeInteger(contentLength) || contentLength !== blob.size
    ) {
      throw createHrTransportError('HR_EVIDENCE_READBACK_INVALID', 502);
    }
    return { blob, contentDigestSha3_512: digest, contentLength };
  } catch (error) {
    await softLogError(error, 'EOS_CANDIDATE_EVIDENCE_READBACK_FAILED', scopedTenantId, TEL_EVENTS.HR.ACTION_FRACTURE);
    throw error;
  }
};

/**
 * @description Creates an offer for an EOS-selected candidate within the exact tenant.
 * @collaboration HR employment-offer preparation.
 * @institutional EOS validates candidate stage and tenant before recording offer terms; client transport creates no offer authority.
 * @param {Object} data - Canonical offer identity, candidate/requisition links and terms.
 * @param {string} tenantId - Exact authenticated tenant.
 * @param {string} idempotencyKey - Stable exact-command retry key.
 * @returns {Promise<Object>} EOS acknowledgement requiring tenant-scoped durable readback.
 * @throws {Error} On scope, key, authorization, network or source failure.
 */
/**
 * @description Create non-admission onboarding preparation for a source-approved offer.
 * @param {string} offerId - Current authorized source offer identity.
 * @param {number} revision - Current source offer revision.
 * @param {string} tenantId - Exact authenticated tenant.
 * @param {string} key - Stable per-command idempotency key.
 * @returns {Promise<Object>} Preparation-only acknowledgement, never admitted employment.
 */
export const createHiringOnboardingPreparation = (offerId, revision, tenantId, key) =>
  postHiringCommand(
    `/hr/hiring/offers/${encodeURIComponent(offerId)}/onboarding-preparation`,
    {expected_offer_revision:revision}, tenantId, key,
  );

/**
 * @description Read current prepared-only plan with explicit blocked admission gates.
 * @param {string} offerId - Exact source offer.
 * @param {string} tenantId - Exact authenticated tenant.
 * @returns {Promise<Object>} Source-owned plan, or strict HTTP unavailable/denied/not-found.
 */
export const getHiringOnboardingPreparation = async (offerId, tenantId) => {
  const scope = requireTenantScope(tenantId);
  const response = await api.get(
    `/hr/hiring/offers/${encodeURIComponent(offerId)}/onboarding-preparation`,
    {headers:{'X-Tenant-ID':scope}},
  );
  const plan = response?.data;
  if (!plan || plan.tenant_id!==scope || plan.offer_id!==offerId
    || plan.status!=='PREPARATION_ONLY' || plan.admission_ready!==false
    || !/^[a-f0-9]{128}$/.test(plan.fingerprint||'')
    || !Number.isSafeInteger(plan.revision) || plan.revision<1
    || !/^ONB-[A-F0-9]{32}$/.test(plan.plan_id||'')
    || !plan.admission_gates || typeof plan.admission_gates!=='object'
    || Object.keys(plan.admission_gates).length!==3
    || ['CANDIDATE_IDENTITY_PROOF','SIGNED_OFFER_ACCEPTANCE','EMPLOYEE_ADMISSION_AUTHORITY'].some(gate=>plan.admission_gates[gate]!=='BLOCKED')
    || !plan.tasks || typeof plan.tasks!=='object'
    || Object.keys(plan.tasks).length!==3
    || ['WORKPLACE_READINESS','EQUIPMENT_READINESS','ORIENTATION_SCHEDULED'].some(task=>!['PENDING','CONFIRMED'].includes(plan.tasks[task]))) {
    throw createHrTransportError('HR_ONBOARDING_SOURCE_CONTRACT_INVALID',502);
  }
  return plan;
};

/**
 * @description Confirm an authorized non-admission task through revision CAS.
 * @param {string} offerId - Source offer.
 * @param {string} task - Source-defined operational preparation task.
 * @param {number} revision - Exact plan revision.
 * @param {string} reason - Operator's attestation, retained only as event digest.
 * @param {string} tenantId - Exact authenticated tenant.
 * @param {string} key - Stable command idempotency key.
 * @returns {Promise<Object>} Acknowledgement requiring source readback.
 */
export const confirmHiringOnboardingTask = (offerId,task,revision,reason,tenantId,key) =>
  postHiringCommand(
    `/hr/hiring/offers/${encodeURIComponent(offerId)}/onboarding-preparation/tasks/${encodeURIComponent(task)}/confirm`,
    {expected_plan_revision:revision,reason},tenantId,key,
  );

export const createHiringOffer = (data, tenantId, idempotencyKey) =>
  postHiringCommand('/hr/hiring/offers', data, tenantId, idempotencyKey);

/**
 * @description Submits a prepared offer for independent EOS approval.
 * @collaboration HR offer approval workflow.
 * @institutional The source checks expected revision and distinct submit capability.
 * @param {string} offerId - Exact offer identifier from the current tenant page.
 * @param {number} expectedRevision - Current verified source revision.
 * @param {string} tenantId - Exact authenticated tenant.
 * @param {string} idempotencyKey - Stable exact-command retry key.
 * @returns {Promise<Object>} EOS acknowledgement requiring tenant-scoped durable readback.
 * @throws {Error} On invalid inputs, denial, network failure or source rejection.
 */
export const submitHiringOffer = (offerId, expectedRevision, tenantId, idempotencyKey) => {
  if (!Number.isSafeInteger(expectedRevision) || expectedRevision < 1) {
    throw createHrTransportError('HR_HIRING_EXPECTED_REVISION_INVALID', 400);
  }
  return postHiringCommand(
    `/hr/hiring/offers/${encodeURIComponent(offerId)}/submit`, {}, tenantId, idempotencyKey,
    { 'Expected-Revision': String(expectedRevision) },
  );
};

/**
 * @description Records a separate EOS approval or rejection decision for one offer revision.
 * @collaboration HR offer maker-checker decision workflow.
 * @institutional EOS applies independent decision authority and durable audit evidence.
 * @param {string} offerId - Exact offer identifier from the current tenant page.
 * @param {Object} data - expected_revision, approved and decision reason.
 * @param {string} tenantId - Exact authenticated tenant.
 * @param {string} idempotencyKey - Stable exact-command retry key.
 * @returns {Promise<Object>} EOS acknowledgement requiring tenant-scoped durable readback.
 * @throws {Error} On invalid inputs, denial, network failure or source rejection.
 */
export const decideHiringOffer = (offerId, data, tenantId, idempotencyKey) =>
  postHiringCommand(
    `/hr/hiring/offers/${encodeURIComponent(offerId)}/decision`, data,
    tenantId, idempotencyKey,
  );

/**
 * @description Sends an independently approved offer at its verified current revision.
 * @collaboration HR offer delivery workflow.
 * @institutional EOS enforces offer state, revision and distinct send capability; this transport does not mark acceptance or employment.
 * @param {string} offerId - Exact offer identifier from the current tenant page.
 * @param {number} expectedRevision - Current verified source revision.
 * @param {string} tenantId - Exact authenticated tenant.
 * @param {string} idempotencyKey - Stable exact-command retry key.
 * @returns {Promise<Object>} EOS acknowledgement requiring tenant-scoped durable readback.
 * @throws {Error} On invalid inputs, denial, network failure or source rejection.
 */
export const sendHiringOffer = (offerId, expectedRevision, tenantId, idempotencyKey) => {
  if (!Number.isSafeInteger(expectedRevision) || expectedRevision < 1) {
    throw createHrTransportError('HR_HIRING_EXPECTED_REVISION_INVALID', 400);
  }
  return postHiringCommand(
    `/hr/hiring/offers/${encodeURIComponent(offerId)}/send`, {}, tenantId, idempotencyKey,
    { 'Expected-Revision': String(expectedRevision) },
  );
};

/**
 * @description Submits a candidate create command to the configured HR route.
 * @collaboration HrDashboard and explicitly registered HR client consumers.
 * @institutional Client transport creates no authorization, business truth, transaction or idempotency authority; Python EOS is authoritative.
 * @param {Object} data - Source command input.
 * @param {string} tenantId - Exact tenant-scoped request input.
 * @returns {Promise<Object>} Source-owned response or circuit state.
 * @throws {Error} Error when scope is absent, authorization denies, or the source is unavailable; mutations retain the source HTTP contract.
 */
export const createCandidate = (data, tenantId) =>
  postResource('/hr/recruitment/candidates', data, tenantId, TEL_EVENTS.HR.CANDIDATE_CREATED, TEL_EVENTS.HR.ACTION_FRACTURE);

/**
 * @description Submits a candidate stage transition to the configured HR route.
 * @collaboration HrDashboard and explicitly registered HR client consumers.
 * @institutional Client transport creates no authorization, business truth, transaction or idempotency authority; Python EOS is authoritative.
 * @param {string} id - Source command input.
 * @param {string} stage - Source command input.
 * @param {string} tenantId - Exact tenant-scoped request input.
 * @returns {Promise<Object>} Source-owned response or circuit state.
 * @throws {Error} Error when scope is absent, authorization denies, or the source is unavailable; mutations retain the source HTTP contract.
 */
export const updateCandidateStage = (id, stage, tenantId) =>
  putResource(`/hr/recruitment/candidates/${id}/stage`, { stage }, tenantId, TEL_EVENTS.HR.RECRUITMENT_STAGE_CHANGE, TEL_EVENTS.HR.ACTION_FRACTURE);

/**
 * @description Submits a candidate delete command to the configured HR route.
 * @collaboration HrDashboard and explicitly registered HR client consumers.
 * @institutional Client transport creates no authorization, business truth, transaction or idempotency authority; Python EOS is authoritative.
 * @param {string} id - Source command input.
 * @param {string} tenantId - Exact tenant-scoped request input.
 * @returns {Promise<void>} Source-owned response or circuit state.
 * @throws {Error} Error when scope is absent, authorization denies, or the source is unavailable; mutations retain the source HTTP contract.
 */
export const deleteCandidate = (id, tenantId) =>
  deleteResource(`/hr/recruitment/candidates/${id}`, tenantId, TEL_EVENTS.HR.CANDIDATE_DELETED, TEL_EVENTS.HR.ACTION_FRACTURE);

/**
 * @description Reads the tenant job-opening page.
 * @collaboration HrDashboard and explicitly registered HR client consumers.
 * @institutional Client transport creates no authorization, business truth, transaction or idempotency authority; Python EOS is authoritative.
 * @param {string} tenantId - Exact tenant-scoped request input.
 * @param {Object} params - Exact tenant-scoped request input.
 * @returns {Promise<Object>} Source-owned response or circuit state.
 * @throws {Error} Error when scope is absent, authorization denies, or the source is unavailable; mutations retain the source HTTP contract.
 */
export const getJobOpenings = (tenantId, params = {}) =>
  getResource('/hr/recruitment/openings', tenantId, params, TEL_EVENTS.HR.HYDRATION_SUCCESS, TEL_EVENTS.HR.HYDRATION_FRACTURE);

/**
 * @description Submits a job-opening create command to the configured HR route.
 * @collaboration HrDashboard and explicitly registered HR client consumers.
 * @institutional Client transport creates no authorization, business truth, transaction or idempotency authority; Python EOS is authoritative.
 * @param {Object} data - Source command input.
 * @param {string} tenantId - Exact tenant-scoped request input.
 * @returns {Promise<Object>} Source-owned response or circuit state.
 * @throws {Error} Error when scope is absent, authorization denies, or the source is unavailable; mutations retain the source HTTP contract.
 */
export const createJobOpening = (data, tenantId) =>
  postResource('/hr/recruitment/openings', data, tenantId, TEL_EVENTS.HR.JOB_OPENING_CREATED, TEL_EVENTS.HR.ACTION_FRACTURE);

/**
 * @description Submits a job-opening update command to the configured HR route.
 * @collaboration HrDashboard and explicitly registered HR client consumers.
 * @institutional Client transport creates no authorization, business truth, transaction or idempotency authority; Python EOS is authoritative.
 * @param {string} id - Source command input.
 * @param {Object} data - Source command input.
 * @param {string} tenantId - Exact tenant-scoped request input.
 * @returns {Promise<Object>} Source-owned response or circuit state.
 * @throws {Error} Error when scope is absent, authorization denies, or the source is unavailable; mutations retain the source HTTP contract.
 */
export const updateJobOpening = (id, data, tenantId) =>
  putResource(`/hr/recruitment/openings/${id}`, data, tenantId, TEL_EVENTS.HR.JOB_OPENING_UPDATED, TEL_EVENTS.HR.ACTION_FRACTURE);

/**
 * @description Submits a job-opening delete command to the configured HR route.
 * @collaboration HrDashboard and explicitly registered HR client consumers.
 * @institutional Client transport creates no authorization, business truth, transaction or idempotency authority; Python EOS is authoritative.
 * @param {string} id - Source command input.
 * @param {string} tenantId - Exact tenant-scoped request input.
 * @returns {Promise<void>} Source-owned response or circuit state.
 * @throws {Error} Error when scope is absent, authorization denies, or the source is unavailable; mutations retain the source HTTP contract.
 */
export const deleteJobOpening = (id, tenantId) =>
  deleteResource(`/hr/recruitment/openings/${id}`, tenantId, TEL_EVENTS.HR.JOB_OPENING_DELETED, TEL_EVENTS.HR.ACTION_FRACTURE);

// ─── Payroll ─────────────────────────────────────────────────────────────────
/**
 * @description Reads the tenant payroll summary.
 * @collaboration HrDashboard and explicitly registered HR client consumers.
 * @institutional Client transport creates no authorization, business truth, transaction or idempotency authority; Python EOS is authoritative.
 * @param {string} tenantId - Exact tenant-scoped request input.
 * @param {Object} params - Exact tenant-scoped request input.
 * @returns {Promise<Object>} Source-owned response or circuit state.
 * @throws {Error} Error when scope is absent, authorization denies, or the source is unavailable; mutations retain the source HTTP contract.
 */
export const getPayrollSummary = (tenantId, params = {}) =>
  getResource('/hr/payroll/summary', tenantId, params, TEL_EVENTS.HR.PAYROLL_SYNC_SUCCESS, TEL_EVENTS.HR.PAYROLL_SYNC_FRACTURE);

/**
 * @description Submits the configured tenant payroll synchronization command.
 * @collaboration HrDashboard and explicitly registered HR client consumers.
 * @institutional Client transport creates no authorization, business truth, transaction or idempotency authority; Python EOS is authoritative.
 * @param {string} tenantId - Exact tenant-scoped request input.
 * @returns {Promise<Object>} Source-owned response or circuit state.
 * @throws {Error} Error when scope is absent, authorization denies, or the source is unavailable; mutations retain the source HTTP contract.
 */
export const syncPayroll = (tenantId) =>
  postResource('/hr/payroll/sync', {}, tenantId, TEL_EVENTS.HR.PAYROLL_SYNC_SUCCESS, TEL_EVENTS.HR.PAYROLL_SYNC_FRACTURE);

// ─── Benefits ─────────────────────────────────────────────────────────────────
/**
 * @description Reads the tenant benefits page.
 * @collaboration HrDashboard and explicitly registered HR client consumers.
 * @institutional Client transport creates no authorization, business truth, transaction or idempotency authority; Python EOS is authoritative.
 * @param {string} tenantId - Exact tenant-scoped request input.
 * @param {Object} params - Exact tenant-scoped request input.
 * @returns {Promise<Object>} Source-owned response or circuit state.
 * @throws {Error} Error when scope is absent, authorization denies, or the source is unavailable; mutations retain the source HTTP contract.
 */
export const getBenefits = (tenantId, params = {}) =>
  getResource('/hr/benefits', tenantId, params, TEL_EVENTS.HR.HYDRATION_SUCCESS, TEL_EVENTS.HR.HYDRATION_FRACTURE);

/**
 * @description Submits a tenant benefit create command.
 * @collaboration HrDashboard and explicitly registered HR client consumers.
 * @institutional Client transport creates no authorization, business truth, transaction or idempotency authority; Python EOS is authoritative.
 * @param {Object} data - Source command input.
 * @param {string} tenantId - Exact tenant-scoped request input.
 * @returns {Promise<Object>} Source-owned response or circuit state.
 * @throws {Error} Error when scope is absent, authorization denies, or the source is unavailable; mutations retain the source HTTP contract.
 */
export const createBenefit = (data, tenantId) =>
  postResource('/hr/benefits', data, tenantId, TEL_EVENTS.HR.BENEFIT_CREATED, TEL_EVENTS.HR.ACTION_FRACTURE);

/**
 * @description Submits a tenant benefit update command.
 * @collaboration HrDashboard and explicitly registered HR client consumers.
 * @institutional Client transport creates no authorization, business truth, transaction or idempotency authority; Python EOS is authoritative.
 * @param {string} id - Source command input.
 * @param {Object} data - Source command input.
 * @param {string} tenantId - Exact tenant-scoped request input.
 * @returns {Promise<Object>} Source-owned response or circuit state.
 * @throws {Error} Error when scope is absent, authorization denies, or the source is unavailable; mutations retain the source HTTP contract.
 */
export const updateBenefit = (id, data, tenantId) =>
  putResource(`/hr/benefits/${id}`, data, tenantId, TEL_EVENTS.HR.BENEFIT_UPDATED, TEL_EVENTS.HR.ACTION_FRACTURE);

/**
 * @description Submits a tenant benefit delete command.
 * @collaboration HrDashboard and explicitly registered HR client consumers.
 * @institutional Client transport creates no authorization, business truth, transaction or idempotency authority; Python EOS is authoritative.
 * @param {string} id - Source command input.
 * @param {string} tenantId - Exact tenant-scoped request input.
 * @returns {Promise<void>} Source-owned response or circuit state.
 * @throws {Error} Error when scope is absent, authorization denies, or the source is unavailable; mutations retain the source HTTP contract.
 */
export const deleteBenefit = (id, tenantId) =>
  deleteResource(`/hr/benefits/${id}`, tenantId, TEL_EVENTS.HR.BENEFIT_DELETED, TEL_EVENTS.HR.ACTION_FRACTURE);

// ─── Performance ─────────────────────────────────────────────────────────────
/**
 * @description Reads the tenant performance-review page.
 * @collaboration HrDashboard and explicitly registered HR client consumers.
 * @institutional Client transport creates no authorization, business truth, transaction or idempotency authority; Python EOS is authoritative.
 * @param {string} tenantId - Exact tenant-scoped request input.
 * @param {Object} params - Exact tenant-scoped request input.
 * @returns {Promise<Object>} Source-owned response or circuit state.
 * @throws {Error} Error when scope is absent, authorization denies, or the source is unavailable; mutations retain the source HTTP contract.
 */
export const getPerformanceReviews = (tenantId, params = {}) =>
  getResource('/hr/performance', tenantId, params, TEL_EVENTS.HR.HYDRATION_SUCCESS, TEL_EVENTS.HR.HYDRATION_FRACTURE);

/**
 * @description Submits a performance-review create command.
 * @collaboration HrDashboard and explicitly registered HR client consumers.
 * @institutional Client transport creates no authorization, business truth, transaction or idempotency authority; Python EOS is authoritative.
 * @param {Object} data - Source command input.
 * @param {string} tenantId - Exact tenant-scoped request input.
 * @returns {Promise<Object>} Source-owned response or circuit state.
 * @throws {Error} Error when scope is absent, authorization denies, or the source is unavailable; mutations retain the source HTTP contract.
 */
export const createPerformanceReview = (data, tenantId) =>
  postResource('/hr/performance', data, tenantId, TEL_EVENTS.HR.PERFORMANCE_REVIEW_CREATED, TEL_EVENTS.HR.ACTION_FRACTURE);

/**
 * @description Submits a performance-review update command.
 * @collaboration HrDashboard and explicitly registered HR client consumers.
 * @institutional Client transport creates no authorization, business truth, transaction or idempotency authority; Python EOS is authoritative.
 * @param {string} id - Source command input.
 * @param {Object} data - Source command input.
 * @param {string} tenantId - Exact tenant-scoped request input.
 * @returns {Promise<Object>} Source-owned response or circuit state.
 * @throws {Error} Error when scope is absent, authorization denies, or the source is unavailable; mutations retain the source HTTP contract.
 */
export const updatePerformanceReview = (id, data, tenantId) =>
  putResource(`/hr/performance/${id}`, data, tenantId, TEL_EVENTS.HR.PERFORMANCE_REVIEW_UPDATED, TEL_EVENTS.HR.ACTION_FRACTURE);

/**
 * @description Submits a performance-review delete command.
 * @collaboration HrDashboard and explicitly registered HR client consumers.
 * @institutional Client transport creates no authorization, business truth, transaction or idempotency authority; Python EOS is authoritative.
 * @param {string} id - Source command input.
 * @param {string} tenantId - Exact tenant-scoped request input.
 * @returns {Promise<void>} Source-owned response or circuit state.
 * @throws {Error} Error when scope is absent, authorization denies, or the source is unavailable; mutations retain the source HTTP contract.
 */
export const deletePerformanceReview = (id, tenantId) =>
  deleteResource(`/hr/performance/${id}`, tenantId, TEL_EVENTS.HR.PERFORMANCE_REVIEW_DELETED, TEL_EVENTS.HR.ACTION_FRACTURE);

// ─── Time-off ─────────────────────────────────────────────────────────────────
/**
 * @description Reads the tenant time-off request page.
 * @collaboration HrDashboard and explicitly registered HR client consumers.
 * @institutional Client transport creates no authorization, business truth, transaction or idempotency authority; Python EOS is authoritative.
 * @param {string} tenantId - Exact tenant-scoped request input.
 * @param {Object} params - Exact tenant-scoped request input.
 * @returns {Promise<Object>} Source-owned response or circuit state.
 * @throws {Error} Error when scope is absent, authorization denies, or the source is unavailable; mutations retain the source HTTP contract.
 */
export const getTimeOffRequests = (tenantId, params = {}) =>
  getResource('/hr/timeoff', tenantId, params, TEL_EVENTS.HR.HYDRATION_SUCCESS, TEL_EVENTS.HR.HYDRATION_FRACTURE);

/**
 * @description Submits a tenant time-off request command.
 * @collaboration HrDashboard and explicitly registered HR client consumers.
 * @institutional Client transport creates no authorization, business truth, transaction or idempotency authority; Python EOS is authoritative.
 * @param {Object} data - Source command input.
 * @param {string} tenantId - Exact tenant-scoped request input.
 * @returns {Promise<Object>} Source-owned response or circuit state.
 * @throws {Error} Error when scope is absent, authorization denies, or the source is unavailable; mutations retain the source HTTP contract.
 */
export const createTimeOffRequest = (data, tenantId) =>
  postResource('/hr/timeoff', data, tenantId, TEL_EVENTS.HR.TIME_OFF_REQUESTED, TEL_EVENTS.HR.ACTION_FRACTURE);

/**
 * @description Submits a tenant time-off update command.
 * @collaboration HrDashboard and explicitly registered HR client consumers.
 * @institutional Client transport creates no authorization, business truth, transaction or idempotency authority; Python EOS is authoritative.
 * @param {string} id - Source command input.
 * @param {Object} data - Source command input.
 * @param {string} tenantId - Exact tenant-scoped request input.
 * @returns {Promise<Object>} Source-owned response or circuit state.
 * @throws {Error} Error when scope is absent, authorization denies, or the source is unavailable; mutations retain the source HTTP contract.
 */
export const updateTimeOffRequest = (id, data, tenantId) =>
  putResource(`/hr/timeoff/${id}`, data, tenantId, TEL_EVENTS.HR.HYDRATION_SUCCESS, TEL_EVENTS.HR.ACTION_FRACTURE);

/**
 * @description Submits a tenant time-off approval command.
 * @collaboration HrDashboard and explicitly registered HR client consumers.
 * @institutional Client transport creates no authorization, business truth, transaction or idempotency authority; Python EOS is authoritative.
 * @param {string} id - Source command input.
 * @param {string} tenantId - Exact tenant-scoped request input.
 * @returns {Promise<Object>} Source-owned response or circuit state.
 * @throws {Error} Error when scope is absent, authorization denies, or the source is unavailable; mutations retain the source HTTP contract.
 */
export const approveTimeOff = (id, tenantId) =>
  putResource(`/hr/timeoff/${id}/approve`, {}, tenantId, TEL_EVENTS.HR.TIME_OFF_APPROVED, TEL_EVENTS.HR.ACTION_FRACTURE);

/**
 * @description Submits a tenant time-off denial command.
 * @collaboration HrDashboard and explicitly registered HR client consumers.
 * @institutional Client transport creates no authorization, business truth, transaction or idempotency authority; Python EOS is authoritative.
 * @param {string} id - Source command input.
 * @param {string} tenantId - Exact tenant-scoped request input.
 * @returns {Promise<Object>} Source-owned response or circuit state.
 * @throws {Error} Error when scope is absent, authorization denies, or the source is unavailable; mutations retain the source HTTP contract.
 */
export const denyTimeOff = (id, tenantId) =>
  putResource(`/hr/timeoff/${id}/deny`, {}, tenantId, TEL_EVENTS.HR.TIME_OFF_DENIED, TEL_EVENTS.HR.ACTION_FRACTURE);

/**
 * @description Submits a tenant time-off delete command.
 * @collaboration HrDashboard and explicitly registered HR client consumers.
 * @institutional Client transport creates no authorization, business truth, transaction or idempotency authority; Python EOS is authoritative.
 * @param {string} id - Source command input.
 * @param {string} tenantId - Exact tenant-scoped request input.
 * @returns {Promise<void>} Source-owned response or circuit state.
 * @throws {Error} Error when scope is absent, authorization denies, or the source is unavailable; mutations retain the source HTTP contract.
 */
export const deleteTimeOffRequest = (id, tenantId) =>
  deleteResource(`/hr/timeoff/${id}`, tenantId, TEL_EVENTS.HR.TIME_OFF_DELETED, TEL_EVENTS.HR.ACTION_FRACTURE);

// ─── Circuit Management ──────────────────────────────────────────────────────
/**
 * @description Resets this module-local transport breaker without changing source records.
 * @collaboration Local client transport recovery and focused tests.
 * @institutional A transport circuit reset grants no HR or tenant authority.
 * @returns {void} Completion of the local breaker reset.
 */
export const resetHrCircuit = () => { hrCircuit.reset(); offerReadCircuit.reset(); candidateReadCircuit.reset(); };
/**
 * @description Explicitly permit one new canonical Offers GET after user-initiated retry.
 * @collaboration Employment Offers source recovery; other HR circuits remain unchanged.
 * @institutional Clears only local transport backoff; EOS IAM, tenant checks and strict readback still govern.
 * @returns {void} No business source or authority is changed.
 */
export const retryHiringOffersSource = () => { offerReadCircuit.reset(); candidateReadCircuit.reset(); };
/**
 * @description Returns the module-local transport circuit snapshot.
 * @collaboration Local client diagnostics and focused tests.
 * @institutional Circuit posture is operational metadata, not source or authorization truth.
 * @returns {Object} Current breaker snapshot.
 */
export const getHrCircuitState = () => ({ ...hrCircuit.snapshot(), offersRead: offerReadCircuit.snapshot(), candidatesRead: candidateReadCircuit.snapshot() });

export default {
  getEmployees,
  getEmployeesArray,
  createEmployee,
  updateEmployee,
  deleteEmployee,
  getRecruitmentCandidates,
  getHiringCandidates,
  getHiringCandidateActivity,
  getHiringOffers,
  previewHiringOfferBatch,
  createHiringApplicantProfile,
  intakeHiringCandidate,
  createHiringCandidate,
  recordHiringInterviewScorecard,
  recordHiringInterviewRoundScorecard,
  getHiringInterviewRoundScorecard,
  getHiringInterviewRoundScorecards,
  getHiringInterviewPlans,
  createHiringInterviewPlan,
  transitionHiringInterviewPlan,
  createHiringInterviewSession,
  transitionHiringInterviewSession,
  reconcileHiringInterviewCandidateSource,
  getHiringInterviewSession,
  getHiringInterviewReconciliationDiagnostics,
  getHiringInterviewSessions,
  recordHiringInterviewRecommendation,
  getHiringInterviewRecommendations,
  decideHiringInterviewSelection,
  getHiringInterviewSelection,
  acknowledgeHiringInterviewPanelAttendance,
  getHiringInterviewPanelAttendance,
  queueHiringInterviewInvitation,
  getHiringInterviewInvitation,
  getHiringCandidatePortalAccess,
  requestHiringCandidatePortalAccess,
  getHiringCandidateEnrollment,
  submitCandidateEnrollment,
  getHiringInterviewScorecards,
  getHiringInterviewScorecard,
  transitionHiringCandidate,
  uploadHiringCandidateEvidence,
  reconcileHiringCandidateEvidence,
  getHiringScreeningIdentity,
  readHiringCandidateEvidence,
  createHiringOnboardingPreparation,
  getHiringOnboardingPreparation,
  confirmHiringOnboardingTask,
  createHiringOffer,
  submitHiringOffer,
  decideHiringOffer,
  sendHiringOffer,
  createCandidate,
  updateCandidateStage,
  deleteCandidate,
  getJobOpenings,
  createJobOpening,
  updateJobOpening,
  deleteJobOpening,
  getPayrollSummary,
  syncPayroll,
  getBenefits,
  createBenefit,
  updateBenefit,
  deleteBenefit,
  getPerformanceReviews,
  createPerformanceReview,
  updatePerformanceReview,
  deletePerformanceReview,
  getTimeOffRequests,
  createTimeOffRequest,
  updateTimeOffRequest,
  approveTimeOff,
  denyTimeOff,
  deleteTimeOffRequest,
  resetHrCircuit,
  retryHiringOffersSource,
  getHrCircuitState
};

/**
 * ARTIFACT: client/src/services/hrService.js
 * VERSION: v1.41.0-HR21-CANONICAL-CALENDAR-READ-ROUTE
 * AUTHORITY BOUNDARY: Transport only; Python EOS owns all HR authorization and business truth.
 * TENANT POSTURE: Exact nonempty tenant scope is required for every API operation.
 * FAIL-CLOSED POSTURE: Network, authorization, source, circuit and response-contract failures reject; verified empty pages remain empty.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; this module cannot execute or settle funds.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
