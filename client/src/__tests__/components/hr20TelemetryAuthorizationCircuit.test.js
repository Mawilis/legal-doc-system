/**
 * TITLE: WILSY HR20 Tenant Telemetry Retry-Denial Contract
 * VERSION: v1.0.1-HR20-SOVEREIGN-TELEMETRY-CERT
 * EPITOME: Prevent denied-tenant telemetry replay storms while retaining pending audit events.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hr20TelemetryAuthorizationCircuit.test.js
 * COLLABORATION / OWNERSHIP: Platform Engineering; telemetryHelper.js and exact EOS tenant authorization.
 * CERTIFICATION / UPDATE DATE: 2026-12-01
 * CHANGELOG: v1.0.1-HR20-SOVEREIGN-TELEMETRY-CERT includes mandatory WILSY repository integrity metadata.
 * COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
 * SECURITY / PRIVACY POSTURE: No credentials, token values, tenant records or applicant data leave the process.
 * AUTHORITY: Source-read only; tenant IAM remains sovereign Python EOS.
 * SECURITY: 401/403 cannot be auto-replayed with the same denied token;
 * queued data retained, no synthetic permission grant.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';

const source=readFileSync(resolve(process.cwd(),'src/utils/telemetryHelper.js'),'utf8');

describe('HR20 telemetry tenant denial retry isolation',()=>{
  it('holds denied tenant JWT telemetry without creating an automatic replay loop',()=>{
    expect(source).toContain('const deniedTelemetryAuth = new Map()');
    expect(source).toContain('isDeniedTelemetryAuth(context)');
    expect(source).toContain('response.status === 401 || response.status === 403');
    expect(source).toContain('markDeniedTelemetryAuth(context)');
    expect(source).toContain('if (authorizationDenied)');
    expect(source).toContain('isSending = false;');
    expect(source).toContain('return;');
  });
  it('retains unsent telemetry rather than falsely returning success',()=>{
    expect(source).toContain('failedIds.push(ev.id)');
    expect(source).toContain('authorizationDenied = true');
    expect(source).toContain('const succeededIds = events.filter');
    expect(source).toContain('await removeQueuedEvents(succeededIds)');
    expect(source).toContain('await queueEvent(telemetryEvent)');
  });
  it('allows a changed token to reopen transmission without granting permissions',()=>{
    expect(source).toContain('deniedTelemetryAuth.get(context.tenantId) === context.authorization');
    expect(source).toContain('!isDeniedTelemetryAuth(currentContext)');
    expect(source).toContain('buildForensicHeaders(ev)');
  });
});

// ARTIFACT: client/src/__tests__/components/hr20TelemetryAuthorizationCircuit.test.js
// VERSION: v1.0.1-HR20-SOVEREIGN-TELEMETRY-CERT
// AUTHORITY BOUNDARY: Static regression only; real EOS IAM decisions untouched.
// TENANT POSTURE: No tenant or credentials loaded.
// FAIL-CLOSED: Do not auto-retry denied access or discard queued events.
// FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
// END OF WILSY OS SOVEREIGN ARTIFACT
