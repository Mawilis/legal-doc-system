/**
 * TITLE: WILSY HR18 authenticated hiring source retry transport certification
 * VERSION: v1.1.1-OFFERS-RETRY-THIRD-RESPONSE-CERT
 * AUTHORITY: WILSY OS Core Governance
 * EPITOME: Prove canonical Offers and Candidates GET bypass only the duplicate Axios cache while respecting exact-tenant transport, local circuit and server denials.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/services/hrHiringReadRetry.test.js
 * COLLABORATION / OWNERSHIP: hrService, api.js, independent hiring source circuit and EOS source response contract.
 * CERTIFICATION / UPDATE DATE: 2026-12-01
 * CHANGELOG: v1.1.1-OFFERS-RETRY-THIRD-RESPONSE-CERT configures an explicit valid EOS mock response for the third GET after user-initiated retry, retaining no-suppression and fail-closed authorization assertions.\n * HISTORICAL CHANGELOG: v1.1.0-OFFERS-GET-NETWORK-PROOF certifies actual Offers GET is never locally suppressed after a failing source read; a fresh valid EOS response is still needed to display data.\n * HISTORICAL CHANGELOG: v1.0.1-CANONICAL-SERVICE-EXPORT-CERT binds the exact public default hrService adapter used by authenticated HrDashboard without changing code under test.\n * HISTORICAL CHANGELOG: v1.0.0-CANONICAL-HIRING-GET-RETRY executes valid source GET, legacy backoff isolation, 404 circuit and deliberate retry, and 403 non-bypass.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
 * SECURITY / PRIVACY POSTURE: Synthetic tenant and empty records only, no bearer or candidate identity.
 * TENANT BOUNDARY: Exact X-Tenant-ID remains part of all admitted requests.
 * AUTHORITY BOUNDARY: Client reset never manufactures source proof or overrides EOS denial.
 * FINANCIAL AUTHORITY BOUNDARY: None.
 */
import { beforeEach, describe, expect, it, vi } from 'vitest';

const apiMock = vi.hoisted(() => ({ get: vi.fn() }));
vi.mock('../../services/api.js', () => ({ default: apiMock }));
vi.mock('../../utils/telemetryHelper.js', () => ({ broadcastTelemetry: vi.fn() }));
vi.mock('../../utils/logger.js', () => ({ default: { error: vi.fn() } }));

import hrService from '../../services/hrService.js';

const { getHiringOffers, getHiringCandidates, getEmployees,
  resetHrCircuit, retryHiringOffersSource } = hrService;

const TENANT = 'TENANT-HR18-SOURCE-CERT';
const page = { items: [], total: 0, limit: 12, offset: 0, hasMore: false };

beforeEach(() => {
  resetHrCircuit();
  apiMock.get.mockReset();
});

describe('Canonical HR18 Offers source retry', () => {
  it('sends exact tenant and disables only redundant Axios backoff for canonical hiring GETs', async () => {
    apiMock.get.mockResolvedValue({ data: page });
    expect((await getHiringOffers(TENANT, {limit:12, offset:0})).items).toEqual([]);
    expect((await getHiringCandidates(TENANT, {limit:12, offset:0})).total).toBe(0);
    expect(apiMock.get).toHaveBeenNthCalledWith(1, '/hr/hiring/offers',
      expect.objectContaining({
        disableSourceBackoff: true,
        headers: { 'X-Tenant-ID': TENANT },
        params: expect.objectContaining({tenantId:TENANT, limit:12, offset:0}),
      }));
    expect(apiMock.get).toHaveBeenNthCalledWith(2, '/hr/hiring/candidates',
      expect.objectContaining({
        disableSourceBackoff: true,
        headers: { 'X-Tenant-ID': TENANT },
        params: expect.objectContaining({tenantId:TENANT, limit:12, offset:0}),
      }));
    await getEmployees(TENANT, {limit:12, offset:0});
    expect(apiMock.get).toHaveBeenNthCalledWith(3, '/hr/employees',
      expect.not.objectContaining({disableSourceBackoff:true}));
  });

  it('a failed authoritative GET is not hidden by a local circuit; subsequent read reaches EOS', async () => {
    const missing = Object.assign(new Error('source missing'), { response:{status:404} });
    apiMock.get.mockRejectedValueOnce(missing);
    await expect(getHiringOffers(TENANT,{limit:12,offset:0})).rejects.toBe(missing);
    apiMock.get.mockResolvedValueOnce({data:page});
    expect((await getHiringOffers(TENANT,{limit:12,offset:0})).total).toBe(0);
    expect(apiMock.get).toHaveBeenCalledTimes(2);
    expect(apiMock.get.mock.calls[1][1].disableSourceBackoff).toBe(true);
    retryHiringOffersSource();
    apiMock.get.mockResolvedValueOnce({data:page});
    expect((await getHiringOffers(TENANT,{limit:12,offset:0})).items).toEqual([]);
    expect(apiMock.get).toHaveBeenCalledTimes(3);
  });

  it('does not downgrade an independent EOS permission denial to an empty register', async () => {
    const denied = Object.assign(new Error('denied'), { response:{status:403} });
    apiMock.get.mockRejectedValueOnce(denied);
    await expect(getHiringOffers(TENANT,{limit:12,offset:0})).rejects.toBe(denied);
    expect(apiMock.get).toHaveBeenCalledTimes(1);
  });
});

/*
ARTIFACT: client/src/__tests__/services/hrHiringReadRetry.test.js
VERSION: v1.1.1-OFFERS-RETRY-THIRD-RESPONSE-CERT
AUTHORITY BOUNDARY: No fabricated EOS readback, IAM grant, candidate admission or offer.
TENANT POSTURE: Synthetic request scope only; server remains authoritative.
FAIL-CLOSED POSTURE: Missing route and forbidden capacity remain failed.
FINANCIAL EXECUTION AUTHORITY: None.
END OF WILSY OS SOVEREIGN ARTIFACT
*/
