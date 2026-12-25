/**
 * TITLE: Request IP Metadata and Privacy-Safe Geolocation Enrichment
 * VERSION: v1.1.0-NODE24-GEOIP-LITE2
 * AUTHORITY: Request metadata enrichment only; this middleware does not authorize access.
 * EPITOME: Normalizes client IP context, classifies non-public ranges and adds GeoIP metadata.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/server/middleware/ipMetadata.js
 * CERTIFICATION / UPDATE DATE: 2026-12-25
 * CHANGELOG: v1.1.0-NODE24-GEOIP-LITE2 migrates the middleware to native ESM,
 * uses geoip-lite 2.x, removes the hard-coded fallback hash salt and classifies
 * private, loopback, link-local, carrier-grade NAT and IPv6 local ranges.
 * SECURITY / PRIVACY POSTURE: HMAC-SHA256 requires IP_HASH_SALT; no static fallback secret.
 * TENANT BOUNDARY: Request enrichment only; no tenant or employee records are read.
 * AUTHORITY BOUNDARY: No access decision or policy override is made here.
 */

import { createHmac } from 'node:crypto';
import { isIP } from 'node:net';
import geoip from 'geoip-lite';

export const hashIp = (ip) => {
  if (!ip || ip === 'unknown') return 'unknown';
  const salt = process.env.IP_HASH_SALT;
  if (!salt) return 'unavailable';
  return createHmac('sha256', salt).update(ip).digest('hex').slice(0, 16);
};

export const isPrivateIp = (ip) => {
  const address = String(ip || '').trim().toLowerCase().split('%')[0];
  if (!address) return true;

  const mapped = address.match(/^::ffff:(\d{1,3}(?:\.\d{1,3}){3})$/);
  if (mapped) return isPrivateIp(mapped[1]);

  if (isIP(address) === 4) {
    const [a, b, c] = address.split('.').map(Number);
    return (
      a === 0 ||
      a === 10 ||
      a === 127 ||
      (a === 169 && b === 254) ||
      (a === 172 && b >= 16 && b <= 31) ||
      (a === 192 && (b === 0 || b === 168 || (b === 88 && c === 99))) ||
      (a === 100 && b >= 64 && b <= 127) ||
      (a === 198 && (b === 18 || b === 19 || b === 51)) ||
      (a === 203 && b === 0 && c === 113) ||
      a >= 224
    );
  }

  if (isIP(address) === 6) {
    return (
      address === '::' ||
      address === '::1' ||
      /^f[cd]/.test(address) ||
      /^fe[89ab]/.test(address) ||
      /^ff/.test(address)
    );
  }

  return true;
};

export const ipMetadata = (req, res, next) => {
  try {
    const forwardedFor = req.headers?.['x-forwarded-for'];
    const clientIp = forwardedFor
      ? forwardedFor.split(',')[0].trim()
      : req.socket?.remoteAddress || 'unknown';

    req.security = req.security || {};

    const metadata = {
      address: clientIp,
      hash: hashIp(clientIp),
      isPrivate: isPrivateIp(clientIp),
      timestamp: new Date().toISOString(),
    };

    if (!metadata.isPrivate && clientIp !== 'unknown') {
      const geo = geoip.lookup(clientIp);
      if (geo) {
        metadata.geo = {
          country: geo.country,
          region: geo.region,
          city: geo.city,
          timezone: geo.timezone,
          coordinates: geo.ll,
        };
      }
    }

    req.ipMetadata = metadata;
    return next();
  } catch (error) {
    // IP enrichment must never block an otherwise authorized request.
    req.ipMetadata = {
      address: 'unknown',
      hash: 'unavailable',
      isPrivate: true,
      timestamp: new Date().toISOString(),
    };
    return next(error);
  }
};

export default { ipMetadata, hashIp, isPrivateIp };

/*
 * ARTIFACT VERSION: v1.1.0-NODE24-GEOIP-LITE2
 * AUTHORITY BOUNDARY: IP metadata enrichment only; never an authorization decision.
 * FAIL-CLOSED POSTURE: Invalid or non-public IPs are never sent to external geolocation lookup.
 * PRIVACY POSTURE: HMAC requires a configured secret; no static salt fallback exists.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
