/**
 * TITLE: GeoIP Lite 2 Node 24 Runtime Compatibility Certification
 * VERSION: v1.0.0-GEOIP-LITE2-NODE24-CERT
 * AUTHORITY: Synthetic middleware and local database lookup only.
 * EPITOME: Certifies the supported GeoIP v2 API and ESM middleware imports.
 * TENANT BOUNDARY: No tenant records or network lookups.
 * AUTHORITY BOUNDARY: Lookup enrichment only; no access policy is changed.
 */
import assert from 'node:assert/strict';
import { test } from 'node:test';
import geoip from 'geoip-lite';
import ipMetadataModule from '../../middleware/ipMetadata.js';
import geoBlockModule from '../../middleware/geoBlock.js';

test('GeoIP Lite 2 reload and public IPv4 lookup retain the expected API', () => {
  assert.equal(typeof geoip.lookup, 'function');
  assert.equal(typeof geoip.reloadDataSync, 'function');
  geoip.reloadDataSync();

  const result = geoip.lookup('8.8.8.8');
  assert.ok(result);
  assert.equal(typeof result.country, 'string');
  assert.equal(result.country.length, 2);

  const geoBlockResult = geoBlockModule.getGeoData('8.8.8.8');
  assert.equal(geoBlockResult.country, result.country);
});

test('IP metadata middleware imports under ESM and preserves private-IP handling', () => {
  const request = {
    headers: { 'x-forwarded-for': '127.0.0.1' },
    socket: { remoteAddress: '127.0.0.1' },
  };
  let nextCalls = 0;

  ipMetadataModule.ipMetadata(request, {}, () => { nextCalls += 1; });

  assert.equal(nextCalls, 1);
  assert.equal(request.ipMetadata.address, '127.0.0.1');
  assert.equal(request.ipMetadata.isPrivate, true);
  assert.equal(typeof request.ipMetadata.hash, 'string');
  assert.equal(request.ipMetadata.geo, undefined);
});

/*
 * ARTIFACT VERSION: v1.0.0-GEOIP-LITE2-NODE24-CERT
 * FAIL-CLOSED POSTURE: API drift, failed local database reload or lookup failure fails certification.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
