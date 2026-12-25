/**
 * TITLE: GeoIP Lite 2 Runtime and Middleware Certification
 * VERSION: v1.0.1-GEOIP-LITE2-TRUSTED-IP-CERT
 * AUTHORITY: Synthetic GeoIP lookup and request enrichment only.
 * EPITOME: Certifies the Node 24 GeoIP 2.x runtime and privacy-safe middleware boundary.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/server/tests/unit/geoipLiteV2Runtime.test.mjs
 * CERTIFICATION / UPDATE DATE: 2026-12-25
 * CHANGELOG: v1.0.1-GEOIP-LITE2-TRUSTED-IP-CERT verifies IPv4/IPv6 lookup,
 * trusted req.ip resolution, non-public address classification and HMAC salt handling.
 * TENANT BOUNDARY: Synthetic request context only.
 * AUTHORITY BOUNDARY: Geolocation is enrichment; it does not grant access.
 */
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { createRequire } from 'node:module';
import geoip from 'geoip-lite';
import geoBlock from '../../middleware/geoBlock.js';
import ipMetadata from '../../middleware/ipMetadata.js';

const require = createRequire(import.meta.url);
const { Address4, Address6 } = require('ip-address');

test('geoip-lite 2 resolves IPv4 and IPv6 using the installed database', () => {
  const ipv4 = geoip.lookup('8.8.4.4');
  const ipv6 = geoip.lookup('2001:4860:b002::68');

  assert.ok(ipv4);
  assert.ok(ipv6);
  assert.equal(typeof ipv4.country, 'string');
  assert.equal(typeof ipv6.country, 'string');
  assert.ok(Array.isArray(ipv4.ll));
  assert.ok(Array.isArray(ipv6.ll));
});


test('GeoIP v2 database updater retains the ip-address 10 parser API', () => {
  const ipv4Start = new Address4('8.8.4.4/24').startAddress();
  const ipv6Start = new Address6('2001:4860:b002::68/64').startAddress();

  assert.equal(typeof ipv4Start.bigInt, 'function');
  assert.equal(typeof ipv4Start.bigInt(), 'bigint');
  assert.equal(typeof ipv6Start.correctForm, 'function');
  assert.equal(typeof ipv6Start.correctForm(), 'string');
});

test('GeoBlock returns structured location without asserting identity', () => {
  const result = geoBlock.getGeoData('8.8.4.4');
  assert.ok(result);
  assert.equal(typeof result.country, 'string');
  assert.ok(Object.hasOwn(result, 'region'));
  assert.ok(Object.hasOwn(result, 'city'));
});

test('IP metadata skips private IPv4 and IPv6 addresses and uses a configured HMAC salt', () => {
  const previousSalt = process.env.IP_HASH_SALT;
  process.env.IP_HASH_SALT = 'synthetic-ip-hash-secret';
  const req = {
    headers: { 'x-forwarded-for': '8.8.8.8' },
    ip: '127.0.0.1',
    socket: { remoteAddress: '127.0.0.1' },
  };
  let nextCalls = 0;

  try {
    ipMetadata.ipMetadata(req, {}, () => { nextCalls += 1; });
    assert.equal(nextCalls, 1);
    assert.equal(req.ipMetadata.address, '127.0.0.1');
    assert.equal(req.ipMetadata.isPrivate, true);
    assert.equal(req.ipMetadata.geo, undefined);
    assert.match(req.ipMetadata.hash, /^[a-f0-9]{16}$/);

    assert.equal(ipMetadata.isPrivateIp('::1'), true);
    assert.equal(ipMetadata.isPrivateIp('fd00::1'), true);
    assert.equal(ipMetadata.isPrivateIp('fe80::1'), true);
    assert.equal(ipMetadata.isPrivateIp('169.254.1.1'), true);
    assert.equal(ipMetadata.isPrivateIp('100.64.0.1'), true);
    assert.equal(ipMetadata.isPrivateIp('::ffff:10.0.0.7'), true);
    assert.equal(ipMetadata.isPrivateIp('8.8.8.8'), false);
  } finally {
    if (previousSalt === undefined) delete process.env.IP_HASH_SALT;
    else process.env.IP_HASH_SALT = previousSalt;
  }
});

test('IP hashing fails closed when no secret is configured', () => {
  const previousSalt = process.env.IP_HASH_SALT;
  delete process.env.IP_HASH_SALT;
  try {
    assert.equal(ipMetadata.hashIp('8.8.8.8'), 'unavailable');
  } finally {
    if (previousSalt !== undefined) process.env.IP_HASH_SALT = previousSalt;
  }
});

/*
 * ARTIFACT VERSION: v1.0.1-GEOIP-LITE2-TRUSTED-IP-CERT
 * AUTHORITY BOUNDARY: GeoIP enrichment only; no tenant IAM or identity proof.
 * FAIL-CLOSED POSTURE: Private/invalid addresses are not sent to GeoIP lookup.
 * PRIVACY POSTURE: No static hash salt; HMAC requires IP_HASH_SALT.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
